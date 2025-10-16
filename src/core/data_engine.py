"""
DataEngine - Adapter layer between modules and database backend
Provides database-agnostic interface with factory methods and schema validation
"""
import threading
from typing import Dict, List, Optional, Any, Type
from pathlib import Path

from .database import Database
from .event_bus import event_bus, Events


class DataEngine:
    """Adapter layer between modules and database backend"""
    
    def __init__(self, backend_type: str = 'sqlite', conn_str: str = None):
        self.backend_type = backend_type
        self._database = self._make_backend(backend_type, conn_str)
        self._write_queue = []
        self._lock = threading.Lock()
        self._plugin_schemas = {}
    
    def _make_backend(self, backend_type: str, conn_str: str):
        """Swap database backend at runtime"""
        if backend_type == 'sqlite':
            return Database(conn_str or 'db.sqlite')
        elif backend_type == 'mysql':
            # Future: MySQLAdapter(conn_str)
            raise NotImplementedError("MySQL backend not yet implemented")
        elif backend_type == 'json':
            # Future: JSONAdapter(conn_str)
            raise NotImplementedError("JSON backend not yet implemented")
        else:
            raise ValueError(f"Unknown backend type: {backend_type}")
    
    def register_schema(self, plugin_name: str, schema: Dict) -> bool:
        """Register plugin schema for validation"""
        try:
            self._plugin_schemas[plugin_name] = schema
            return True
        except Exception as e:
            print(f"Error registering schema for {plugin_name}: {e}")
            return False
    
    def get_schema(self, plugin_name: str) -> Optional[Dict]:
        """Get registered schema for plugin"""
        return self._plugin_schemas.get(plugin_name)
    
    # Factory methods (no raw SQL exposed)
    def create(self, entity_type: str, payload: Dict) -> str:
        """Create entity via factory (validates against schema)"""
        with self._lock:
            try:
                # Validate payload against schema if available
                if entity_type in self._plugin_schemas:
                    schema = self._plugin_schemas[entity_type]
                    is_valid, error = self._validate_payload(payload, schema)
                    if not is_valid:
                        raise ValueError(f"Schema validation failed: {error}")
                
                # Create entity through database
                entity_uuid = self._database.create_entity(
                    entity_type=entity_type,
                    name=payload.get('name', ''),
                    file_path=payload.get('file_path', ''),
                    metadata=payload.get('metadata', {})
                )
                
                return entity_uuid
                
            except Exception as e:
                print(f"Error creating {entity_type}: {e}")
                raise
    
    def update(self, entity_uuid: str, payload: Dict) -> bool:
        """Update entity via factory"""
        with self._lock:
            try:
                # Validate payload if schema exists
                entity = self._database.get_entity(entity_uuid)
                if not entity:
                    return False
                
                entity_type = entity.get('type')
                if entity_type in self._plugin_schemas:
                    schema = self._plugin_schemas[entity_type]
                    is_valid, error = self._validate_payload(payload, schema)
                    if not is_valid:
                        raise ValueError(f"Schema validation failed: {error}")
                
                # Update entity through database
                success = self._database.update_entity(
                    entity_uuid=entity_uuid,
                    name=payload.get('name'),
                    metadata=payload.get('metadata', entity.get('metadata', {}))
                )
                
                return success
                
            except Exception as e:
                print(f"Error updating {entity_uuid}: {e}")
                return False
    
    def delete(self, entity_uuid: str) -> bool:
        """Delete entity via factory"""
        with self._lock:
            try:
                return self._database.delete_entity(entity_uuid)
            except Exception as e:
                print(f"Error deleting {entity_uuid}: {e}")
                return False
    
    def query(self, entity_type: str, filters: Dict = None) -> List[Dict]:
        """Query entities (no raw SQL)"""
        try:
            if filters and 'name' in filters:
                # Use search if name filter provided
                return self._database.search_entities(filters['name'], entity_type)
            else:
                # Get all entities of type
                return self._database.get_entities_by_type(entity_type)
        except Exception as e:
            print(f"Error querying {entity_type}: {e}")
            return []
    
    def get_entity(self, entity_uuid: str) -> Optional[Dict]:
        """Get single entity by UUID"""
        try:
            return self._database.get_entity(entity_uuid)
        except Exception as e:
            print(f"Error getting entity {entity_uuid}: {e}")
            return None
    
    # Module data methods
    def set_plugin_data(self, plugin_name: str, key: str, value: Any, 
                        entity_uuid: Optional[str] = None) -> bool:
        """Store plugin-specific data"""
        try:
            return self._database.set_module_data(plugin_name, key, value, entity_uuid)
        except Exception as e:
            print(f"Error setting plugin data for {plugin_name}: {e}")
            return False
    
    def get_plugin_data(self, plugin_name: str, key: str, 
                       entity_uuid: Optional[str] = None) -> Any:
        """Retrieve plugin data"""
        try:
            return self._database.get_module_data(plugin_name, key, entity_uuid)
        except Exception as e:
            print(f"Error getting plugin data for {plugin_name}: {e}")
            return None
    
    def get_all_plugin_data(self, plugin_name: str, 
                           entity_uuid: Optional[str] = None) -> Dict:
        """Get all plugin data"""
        try:
            return self._database.get_all_module_data(plugin_name, entity_uuid)
        except Exception as e:
            print(f"Error getting all plugin data for {plugin_name}: {e}")
            return {}
    
    def delete_plugin_data(self, plugin_name: str, key: str = None,
                          entity_uuid: Optional[str] = None) -> bool:
        """Delete plugin data"""
        try:
            return self._database.delete_module_data(plugin_name, key, entity_uuid)
        except Exception as e:
            print(f"Error deleting plugin data for {plugin_name}: {e}")
            return False
    
    # Map pin methods
    def create_pin(self, map_id: str, x: float, y: float, 
                   entity_uuid: Optional[str] = None, color: str = "#FF0000",
                   icon_type: str = "circle", label: str = "",
                   metadata: Optional[Dict] = None) -> Optional[int]:
        """Create map pin"""
        try:
            return self._database.create_map_pin(
                map_id=map_id, x=x, y=y, entity_uuid=entity_uuid,
                color=color, icon_type=icon_type, label=label, metadata=metadata
            )
        except Exception as e:
            print(f"Error creating pin: {e}")
            return None
    
    def update_pin(self, pin_id: int, x: float = None, y: float = None,
                   entity_uuid: Optional[str] = None, color: str = None,
                   label: str = None) -> bool:
        """Update map pin"""
        try:
            return self._database.update_map_pin(
                pin_id=pin_id, x=x, y=y, entity_uuid=entity_uuid,
                color=color, label=label
            )
        except Exception as e:
            print(f"Error updating pin: {e}")
            return False
    
    def delete_pin(self, pin_id: int) -> bool:
        """Delete map pin"""
        try:
            return self._database.delete_map_pin(pin_id)
        except Exception as e:
            print(f"Error deleting pin: {e}")
            return False
    
    def get_pins(self, map_id: str) -> List[Dict]:
        """Get all pins for a map"""
        try:
            return self._database.get_map_pins(map_id)
        except Exception as e:
            print(f"Error getting pins: {e}")
            return []
    
    # Relationship methods
    def create_relationship(self, from_uuid: str, to_uuid: str, 
                          rel_type: str, metadata: Optional[Dict] = None) -> Optional[int]:
        """Create relationship between entities"""
        try:
            return self._database.create_relationship(from_uuid, to_uuid, rel_type, metadata)
        except Exception as e:
            print(f"Error creating relationship: {e}")
            return None
    
    def get_relationships(self, entity_uuid: str) -> List[Dict]:
        """Get relationships for entity"""
        try:
            return self._database.get_relationships(entity_uuid)
        except Exception as e:
            print(f"Error getting relationships: {e}")
            return []
    
    def delete_relationship(self, relationship_id: int) -> bool:
        """Delete relationship"""
        try:
            return self._database.delete_relationship(relationship_id)
        except Exception as e:
            print(f"Error deleting relationship: {e}")
            return False
    
    def _validate_payload(self, payload: Dict, schema: Dict) -> tuple[bool, str]:
        """Validate payload against schema"""
        try:
            fields = schema.get('fields', {})
            
            # Check required fields
            required = [k for k, v in fields.items() if v.get('required', False)]
            for field in required:
                if field not in payload:
                    return False, f"Missing required field: {field}"
            
            # Check field types
            for field, value in payload.items():
                if field not in fields:
                    return False, f"Extra field not in schema: {field}"
                
                expected_type = fields[field].get('type')
                if expected_type and not self._check_type(value, expected_type):
                    return False, f"Wrong type for {field}: expected {expected_type}"
            
            return True, ""
            
        except Exception as e:
            return False, f"Validation error: {e}"
    
    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Check if value matches expected type"""
        type_map = {
            'string': str,
            'integer': int,
            'float': float,
            'boolean': bool,
            'object': dict,
            'array': list
        }
        
        if expected_type not in type_map:
            return True  # Unknown type, skip validation
        
        expected_python_type = type_map[expected_type]
        return isinstance(value, expected_python_type)
    
    def close(self):
        """Close database connection"""
        if self._database:
            self._database.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
