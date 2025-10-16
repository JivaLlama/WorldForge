"""
SchemaContract - Defines and validates data schemas for plugins
Provides schema validation and default value management
"""
import yaml
from typing import Dict, List, Tuple, Any, Optional
from pathlib import Path


class SchemaContract:
    """Defines and validates data schemas for plugins"""
    
    def __init__(self, schema_file: str = 'schema.yaml'):
        self.schema_file = Path(schema_file)
        self.schemas = {}
        self.version = "1.0.0"
        self._load_schemas()
    
    def _load_schemas(self):
        """Load schemas from YAML file"""
        try:
            if self.schema_file.exists():
                with open(self.schema_file, 'r') as f:
                    data = yaml.safe_load(f)
                    self.schemas = data.get('entities', {})
                    self.version = data.get('version', '1.0.0')
            else:
                # Create default schema if file doesn't exist
                self._create_default_schema()
        except Exception as e:
            print(f"Error loading schemas: {e}")
            self.schemas = {}
    
    def _create_default_schema(self):
        """Create default schema file"""
        default_schema = {
            'version': '1.0.0',
            'entities': {
                'character': {
                    'fields': {
                        'name': {'type': 'string', 'required': True},
                        'race': {'type': 'string', 'default': 'Human'},
                        'class': {'type': 'string', 'default': 'Fighter'},
                        'level': {'type': 'integer', 'default': 1},
                        'hp': {'type': 'integer', 'default': 10},
                        'stats': {'type': 'object', 'default': {}}
                    },
                    'indexes': ['name']
                },
                'location': {
                    'fields': {
                        'name': {'type': 'string', 'required': True},
                        'description': {'type': 'string', 'default': ''},
                        'coordinates': {'type': 'object', 'default': {}}
                    },
                    'indexes': ['name']
                },
                'map_pin': {
                    'fields': {
                        'map_id': {'type': 'string', 'required': True},
                        'x': {'type': 'float', 'required': True},
                        'y': {'type': 'float', 'required': True},
                        'label': {'type': 'string', 'default': ''},
                        'color': {'type': 'string', 'default': '#FF0000'}
                    },
                    'indexes': ['map_id']
                }
            },
            'plugin_schemas': {}
        }
        
        try:
            with open(self.schema_file, 'w') as f:
                yaml.dump(default_schema, f, default_flow_style=False)
            self.schemas = default_schema['entities']
        except Exception as e:
            print(f"Error creating default schema: {e}")
    
    def validate(self, entity_type: str, payload: Dict) -> Tuple[bool, str]:
        """Validate payload against schema"""
        schema = self.schemas.get(entity_type)
        if not schema:
            return False, f"Unknown entity type: {entity_type}"
        
        fields = schema.get('fields', {})
        
        # Check required fields
        for field, config in fields.items():
            if config.get('required', False) and field not in payload:
                return False, f"Missing required field: {field}"
        
        # Check field types and extra fields
        for field, value in payload.items():
            if field not in fields:
                return False, f"Extra field not in schema: {field}"
            
            field_config = fields[field]
            expected_type = field_config.get('type')
            if expected_type and not self._check_type(value, expected_type):
                return False, f"Wrong type for {field}: expected {expected_type}, got {type(value).__name__}"
        
        return True, ""
    
    def get_default_values(self, entity_type: str) -> Dict:
        """Get default values for an entity type"""
        schema = self.schemas.get(entity_type)
        if not schema:
            return {}
        
        defaults = {}
        fields = schema.get('fields', {})
        for field, config in fields.items():
            if 'default' in config:
                defaults[field] = config['default']
        
        return defaults
    
    def get_schema(self, entity_type: str) -> Optional[Dict]:
        """Get schema for entity type"""
        return self.schemas.get(entity_type)
    
    def register_plugin_schema(self, plugin_name: str, schema: Dict) -> bool:
        """Register schema for a plugin"""
        try:
            if 'plugin_schemas' not in self.schemas:
                self.schemas['plugin_schemas'] = {}
            
            self.schemas['plugin_schemas'][plugin_name] = schema
            return True
        except Exception as e:
            print(f"Error registering plugin schema: {e}")
            return False
    
    def get_plugin_schema(self, plugin_name: str) -> Optional[Dict]:
        """Get schema for plugin"""
        plugin_schemas = self.schemas.get('plugin_schemas', {})
        return plugin_schemas.get(plugin_name)
    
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
    
    def save_schemas(self) -> bool:
        """Save schemas back to file"""
        try:
            data = {
                'version': self.version,
                'entities': self.schemas,
                'plugin_schemas': self.schemas.get('plugin_schemas', {})
            }
            
            with open(self.schema_file, 'w') as f:
                yaml.dump(data, f, default_flow_style=False)
            return True
        except Exception as e:
            print(f"Error saving schemas: {e}")
            return False
    
    def get_version(self) -> str:
        """Get current schema version"""
        return self.version
    
    def set_version(self, version: str):
        """Set schema version"""
        self.version = version
