"""
TestPluginA - Minimal test plugin for core infrastructure testing
No file I/O, no complex dependencies - just tests the plugin system
"""
from typing import List, Dict, Any, Optional
from core.plugin_interface import PluginInterface
from core.data_engine import DataEngine
from core.event_bus import EventBus


class TestPluginA(PluginInterface):
    """Minimal plugin for testing - no file I/O"""
    
    @property
    def name(self) -> str:
        return "test_plugin_a"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    @property
    def required_events(self) -> List[str]:
        return ["test.event.*", "test.plugin_b.ready"]
    
    @property
    def provides_events(self) -> List[str]:
        return ["test.plugin_a.ready", "test.plugin_a.data_created"]
    
    @property
    def schema_requirements(self) -> Dict:
        return {
            "test_entity": {
                "fields": {
                    "name": {"type": "string", "required": True},
                    "data": {"type": "string", "default": "test"},
                    "value": {"type": "integer", "default": 0}
                }
            }
        }
    
    @property
    def priority(self) -> int:
        return 1  # Load early
    
    def initialize(self, engine: DataEngine, event_bus: EventBus) -> bool:
        """Initialize the test plugin"""
        try:
            self.engine = engine
            self.event_bus = event_bus
            self.data_store = {}
            self.events_received = []
            
            # Register schema with engine
            self.engine.register_schema("test_entity", self.schema_requirements["test_entity"])
            
            # Subscribe to events
            self.event_bus.subscribe_pattern("test.event.*", self)
            self.event_bus.subscribe("test.plugin_b.ready", self)
            
            # Publish ready event
            self.event_bus.publish("test.plugin_a.ready", plugin_name="test_plugin_a")
            
            return True
            
        except Exception as e:
            print(f"Error initializing test_plugin_a: {e}")
            return False
    
    def shutdown(self) -> bool:
        """Shutdown the test plugin"""
        try:
            self.data_store.clear()
            self.events_received.clear()
            return True
        except Exception as e:
            print(f"Error shutting down test_plugin_a: {e}")
            return False
    
    def __call__(self, data):
        """Handle events (make plugin callable)"""
        event_name = data.get('event_name', '')
        self.events_received.append({
            'event_name': event_name,
            'data': data,
            'timestamp': data.get('timestamp', 0)
        })
        
        # Store some data based on event
        if 'test.event' in event_name:
            self.data_store['last_test_event'] = data
        elif 'plugin_b.ready' in event_name:
            self.data_store['plugin_b_ready'] = True
    
    def create_test_entity(self, name: str, data: str = "test", value: int = 0) -> Optional[str]:
        """Test DataEngine create functionality"""
        try:
            payload = {
                "name": name,
                "data": data,
                "value": value
            }
            
            entity_uuid = self.engine.create("test_entity", payload)
            
            if entity_uuid:
                # Publish domain event
                self.event_bus.publish("test.plugin_a.data_created", 
                                    entity_uuid=entity_uuid,
                                    name=name,
                                    data=data)
            
            return entity_uuid
            
        except Exception as e:
            print(f"Error creating test entity: {e}")
            return None
    
    def get_test_entity(self, entity_uuid: str) -> Optional[Dict]:
        """Test DataEngine read functionality"""
        try:
            return self.engine.get_entity(entity_uuid)
        except Exception as e:
            print(f"Error getting test entity: {e}")
            return None
    
    def update_test_entity(self, entity_uuid: str, data: Dict) -> bool:
        """Test DataEngine update functionality"""
        try:
            return self.engine.update(entity_uuid, data)
        except Exception as e:
            print(f"Error updating test entity: {e}")
            return False
    
    def delete_test_entity(self, entity_uuid: str) -> bool:
        """Test DataEngine delete functionality"""
        try:
            return self.engine.delete(entity_uuid)
        except Exception as e:
            print(f"Error deleting test entity: {e}")
            return False
    
    def query_test_entities(self, filters: Dict = None) -> List[Dict]:
        """Test DataEngine query functionality"""
        try:
            return self.engine.query("test_entity", filters)
        except Exception as e:
            print(f"Error querying test entities: {e}")
            return []
    
    def set_plugin_data(self, key: str, value: Any) -> bool:
        """Test plugin data storage"""
        try:
            return self.engine.set_plugin_data("test_plugin_a", key, value, None)
        except Exception as e:
            print(f"Error setting plugin data: {e}")
            return False
    
    def get_plugin_data(self, key: str) -> Any:
        """Test plugin data retrieval"""
        try:
            return self.engine.get_plugin_data("test_plugin_a", key, None)
        except Exception as e:
            print(f"Error getting plugin data: {e}")
            return None
    
    def get_events_received(self) -> List[Dict]:
        """Get list of events received by this plugin"""
        return self.events_received.copy()
    
    def get_data_store(self) -> Dict:
        """Get plugin's data store"""
        return self.data_store.copy()
    
    def clear_data(self):
        """Clear plugin data for testing"""
        self.data_store.clear()
        self.events_received.clear()
