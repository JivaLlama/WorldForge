"""
World container class for managing world data and directory structure
"""
import os
import shutil
import yaml
from pathlib import Path
from typing import Dict, Optional, Any
from datetime import datetime

from .database import Database
from .event_bus import event_bus, Events


class World:
    """Container for a WorldForge world with directory structure and data management"""
    
    def __init__(self, world_path: str):
        self.world_path = Path(world_path)
        self.config_path = self.world_path / "config.yaml"
        self.assets_path = self.world_path / "assets"
        self.data_path = self.world_path / "data"
        self.characters_path = self.data_path / "characters"
        self.locations_path = self.data_path / "locations"
        self.events_path = self.data_path / "events"
        self.maps_path = self.assets_path / "maps"
        
        self.db_path = self.world_path / "db.sqlite"
        self.database = None
        self.config = {}
        self.is_loaded = False
    
    @classmethod
    def create(cls, world_path: str, name: str, config: Optional[Dict] = None) -> 'World':
        """Create a new world with directory structure"""
        world_path = Path(world_path)
        
        if world_path.exists():
            raise ValueError(f"World path already exists: {world_path}")
        
        # Create directory structure
        world_path.mkdir(parents=True, exist_ok=True)
        (world_path / "assets").mkdir(exist_ok=True)
        (world_path / "assets" / "maps").mkdir(exist_ok=True)
        (world_path / "assets" / "images").mkdir(exist_ok=True)
        (world_path / "data").mkdir(exist_ok=True)
        (world_path / "data" / "characters").mkdir(exist_ok=True)
        (world_path / "data" / "locations").mkdir(exist_ok=True)
        (world_path / "data" / "events").mkdir(exist_ok=True)
        
        # Create default config
        default_config = {
            "name": name,
            "calendar_type": "Gregorian",
            "magic_system": "Generic",
            "default_scale": "miles",
            "time_period": "Medieval Fantasy",
            "description": "",
            "created_at": datetime.now().isoformat(),
            "modified_at": datetime.now().isoformat()
        }
        
        if config:
            default_config.update(config)
        
        # Save config
        config_path = world_path / "config.yaml"
        with open(config_path, 'w') as f:
            yaml.dump(default_config, f, default_flow_style=False)
        
        # Initialize database
        world = cls(str(world_path))
        world.database = Database(str(world.db_path))
        world.database.create_world(name, str(world_path))
        
        # Copy default templates
        world._copy_default_templates()
        
        world.config = default_config
        world.is_loaded = True
        
        # Publish world created event
        event_bus.publish(Events.WORLD_CREATED, world=world, name=name)
        
        return world
    
    def load(self) -> bool:
        """Load an existing world"""
        try:
            if not self.config_path.exists():
                return False
            
            # Load config
            with open(self.config_path, 'r') as f:
                self.config = yaml.safe_load(f) or {}
            
            # Initialize database
            if self.db_path.exists():
                self.database = Database(str(self.db_path))
            else:
                # Create database if it doesn't exist
                self.database = Database(str(self.db_path))
                self.database.create_world(self.config.get('name', 'Unknown World'), str(self.world_path))
            
            self.is_loaded = True
            
            # Publish world loaded event
            event_bus.publish(Events.WORLD_LOADED, world=self, name=self.config.get('name', 'Unknown World'))
            
            return True
            
        except Exception as e:
            print(f"Error loading world: {e}")
            return False
    
    def save(self) -> bool:
        """Save world configuration"""
        try:
            if not self.is_loaded:
                return False
            
            # Update modified timestamp
            self.config['modified_at'] = datetime.now().isoformat()
            
            # Save config
            with open(self.config_path, 'w') as f:
                yaml.dump(self.config, f, default_flow_style=False)
            
            # Publish world saved event
            event_bus.publish(Events.WORLD_SAVED, world=self)
            
            return True
            
        except Exception as e:
            print(f"Error saving world: {e}")
            return False
    
    def close(self):
        """Close the world and cleanup resources"""
        if self.database:
            self.database.close()
            self.database = None
        
        self.is_loaded = False
        
        # Publish world closed event
        event_bus.publish(Events.WORLD_CLOSED, world=self)
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """Get a configuration value"""
        return self.config.get(key, default)
    
    def set_config(self, key: str, value: Any):
        """Set a configuration value"""
        self.config[key] = value
        self.config['modified_at'] = datetime.now().isoformat()
    
    def get_asset_path(self, filename: str) -> Path:
        """Get full path to an asset file"""
        return self.assets_path / filename
    
    def get_map_path(self, filename: str) -> Path:
        """Get full path to a map file"""
        return self.maps_path / filename
    
    def get_character_path(self, character_id: str) -> Path:
        """Get full path to a character file"""
        return self.characters_path / f"{character_id}.md"
    
    def get_location_path(self, location_id: str) -> Path:
        """Get full path to a location file"""
        return self.locations_path / f"{location_id}.md"
    
    def get_event_path(self, event_id: str) -> Path:
        """Get full path to an event file"""
        return self.events_path / f"{event_id}.md"
    
    def copy_asset(self, source_path: str, filename: str = None) -> Path:
        """Copy an external file to the world's assets directory"""
        source_path = Path(source_path)
        
        if filename is None:
            filename = source_path.name
        
        dest_path = self.assets_path / filename
        
        # Handle filename conflicts
        counter = 1
        original_dest = dest_path
        while dest_path.exists():
            stem = original_dest.stem
            suffix = original_dest.suffix
            dest_path = self.assets_path / f"{stem}_{counter}{suffix}"
            counter += 1
        
        shutil.copy2(source_path, dest_path)
        return dest_path
    
    def _copy_default_templates(self):
        """Copy default templates to the world directory"""
        # This would copy templates from the application's template directory
        # For now, we'll just ensure the directories exist
        pass
    
    def get_all_maps(self) -> list:
        """Get list of all map files in the world"""
        if not self.maps_path.exists():
            return []
        
        maps = []
        for file_path in self.maps_path.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.bmp', '.gif']:
                maps.append({
                    'name': file_path.stem,
                    'path': str(file_path),
                    'filename': file_path.name,
                    'modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                })
        
        return sorted(maps, key=lambda x: x['name'])
    
    def get_all_characters(self) -> list:
        """Get list of all character files in the world"""
        if not self.characters_path.exists():
            return []
        
        characters = []
        for file_path in self.characters_path.iterdir():
            if file_path.is_file() and file_path.suffix == '.md':
                characters.append({
                    'id': file_path.stem,
                    'path': str(file_path),
                    'modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                })
        
        return sorted(characters, key=lambda x: x['id'])
    
    def get_all_locations(self) -> list:
        """Get list of all location files in the world"""
        if not self.locations_path.exists():
            return []
        
        locations = []
        for file_path in self.locations_path.iterdir():
            if file_path.is_file() and file_path.suffix == '.md':
                locations.append({
                    'id': file_path.stem,
                    'path': str(file_path),
                    'modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                })
        
        return sorted(locations, key=lambda x: x['id'])
    
    def __str__(self):
        return f"World({self.config.get('name', 'Unknown')})"
    
    def __repr__(self):
        return f"World(path='{self.world_path}', loaded={self.is_loaded})"
