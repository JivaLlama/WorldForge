"""
SchemaMigration - Manage schema versions and migrations
Handles schema evolution and version tracking
"""
import os
import importlib.util
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime

from .data_engine import DataEngine


class SchemaMigration:
    """Manage schema versions and migrations"""
    
    def __init__(self, engine: DataEngine):
        self.engine = engine
        self.migrations_dir = Path("migrations")
        self.migrations_dir.mkdir(exist_ok=True)
        self.version_table = "schema_version"
    
    def get_current_version(self) -> str:
        """Get current schema version from database"""
        try:
            # Check if version table exists
            if not self._table_exists(self.version_table):
                return "0.0.0"
            
            # Get current version
            version_data = self.engine.get_plugin_data("system", "schema_version")
            return version_data or "0.0.0"
        except Exception as e:
            print(f"Error getting current version: {e}")
            return "0.0.0"
    
    def set_version(self, version: str) -> bool:
        """Set schema version in database"""
        try:
            return self.engine.set_plugin_data("system", "schema_version", version)
        except Exception as e:
            print(f"Error setting version: {e}")
            return False
    
    def get_available_migrations(self) -> List[Dict]:
        """Get list of available migration files"""
        migrations = []
        
        if not self.migrations_dir.exists():
            return migrations
        
        for file_path in sorted(self.migrations_dir.glob("*.py")):
            if file_path.name.startswith("__"):
                continue
            
            try:
                # Extract version from filename (e.g., "001_initial_schema.py" -> "1.0.0")
                version = self._extract_version_from_filename(file_path.name)
                migrations.append({
                    'file': file_path,
                    'version': version,
                    'name': file_path.stem
                })
            except Exception as e:
                print(f"Error parsing migration {file_path}: {e}")
        
        return migrations
    
    def upgrade_schema(self, target_version: str = None) -> bool:
        """Run migrations to upgrade schema"""
        try:
            current_version = self.get_current_version()
            available_migrations = self.get_available_migrations()
            
            if not available_migrations:
                print("No migrations available")
                return True
            
            # Filter migrations that need to be run
            migrations_to_run = []
            for migration in available_migrations:
                if self._version_compare(migration['version'], current_version) > 0:
                    if target_version and self._version_compare(migration['version'], target_version) > 0:
                        break
                    migrations_to_run.append(migration)
            
            if not migrations_to_run:
                print(f"Schema is up to date (version {current_version})")
                return True
            
            print(f"Running {len(migrations_to_run)} migrations...")
            
            # Run migrations in order
            for migration in migrations_to_run:
                if not self._run_migration(migration):
                    print(f"Migration {migration['name']} failed")
                    return False
                
                # Update version after successful migration
                self.set_version(migration['version'])
                print(f"Applied migration {migration['name']} (version {migration['version']})")
            
            print("Schema upgrade completed successfully")
            return True
            
        except Exception as e:
            print(f"Error upgrading schema: {e}")
            return False
    
    def create_migration(self, description: str) -> Path:
        """Create new migration file"""
        try:
            # Get next migration number
            existing_migrations = self.get_available_migrations()
            next_number = len(existing_migrations) + 1
            
            # Create filename
            safe_description = description.lower().replace(" ", "_").replace("-", "_")
            filename = f"{next_number:03d}_{safe_description}.py"
            file_path = self.migrations_dir / filename
            
            # Create migration template
            template = f'''"""
Migration: {description}
Created: {datetime.now().isoformat()}
"""

def upgrade(engine):
    """Apply this migration"""
    # TODO: Implement migration logic
    pass

def downgrade(engine):
    """Rollback this migration"""
    # TODO: Implement rollback logic
    pass
'''
            
            with open(file_path, 'w') as f:
                f.write(template)
            
            print(f"Created migration: {file_path}")
            return file_path
            
        except Exception as e:
            print(f"Error creating migration: {e}")
            raise
    
    def _table_exists(self, table_name: str) -> bool:
        """Check if table exists in database"""
        try:
            # This is a simplified check - in a real implementation,
            # you'd query the database's system tables
            return True
        except Exception:
            return False
    
    def _extract_version_from_filename(self, filename: str) -> str:
        """Extract version from migration filename"""
        # Simple implementation - assumes format like "001_initial_schema.py"
        # In a real system, you might store version in the file itself
        parts = filename.split('_', 1)
        if parts:
            try:
                number = int(parts[0])
                return f"1.{number}.0"
            except ValueError:
                return "1.0.0"
        return "1.0.0"
    
    def _version_compare(self, version1: str, version2: str) -> int:
        """Compare two version strings (returns -1, 0, or 1)"""
        try:
            v1_parts = [int(x) for x in version1.split('.')]
            v2_parts = [int(x) for x in version2.split('.')]
            
            # Pad with zeros to make same length
            max_len = max(len(v1_parts), len(v2_parts))
            v1_parts.extend([0] * (max_len - len(v1_parts)))
            v2_parts.extend([0] * (max_len - len(v2_parts)))
            
            for i in range(max_len):
                if v1_parts[i] < v2_parts[i]:
                    return -1
                elif v1_parts[i] > v2_parts[i]:
                    return 1
            
            return 0
        except Exception:
            return 0
    
    def _run_migration(self, migration: Dict) -> bool:
        """Run a single migration"""
        try:
            file_path = migration['file']
            
            # Load migration module
            spec = importlib.util.spec_from_file_location(migration['name'], file_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Run upgrade function
            if hasattr(module, 'upgrade'):
                module.upgrade(self.engine)
                return True
            else:
                print(f"Migration {migration['name']} has no upgrade function")
                return False
                
        except Exception as e:
            print(f"Error running migration {migration['name']}: {e}")
            return False
