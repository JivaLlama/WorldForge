"""
TestPluginB - Minimal test plugin for core infrastructure testing
Tests plugin isolation and cross-plugin communication
"""
from typing import List, Dict, Any, Optional
from core.plugin_interface import PluginInterface
from core.data_engine import DataEngine
from core.event_bus import EventBus


class TestPluginB(PluginInterface):
    """Minimal plugin for testing plugin isolation"""
    
    @property
    def name(self) -> str:
        return "test_plugin_b"
    
    @property
    def version(self) -> str:
        return "1.0.0"
    
    @property
    def required_events(self) -> List[str]:
        return ["test.plugin_a.ready", "test.plugin_a.data_created"]
    
    @property
    def provides_events(self) -> List[str]:
        return ["test.plugin_b.ready", "test.plugin_b.data_processed"]
    
    @property
    def schema_requirements(self) -> Dict:
        return {}  # No schema requirements for this plugin
    
    @property
    def priority(self) -> int:
        return 2  # Load after plugin A
    
    def initialize(self, engine: DataEngine, event_bus: EventBus) -> bool:
        """Initialize the test plugin"""
        try:
            self.engine = engine
            self.event_bus = event_bus
            self.processed_data = []
            self.events_received = []
            
            # Subscribe to events from plugin A
            self.event_bus.subscribe("test.plugin_a.ready", self)
            self.event_bus.subscribe("test.plugin_a.data_created", self)
            
            # Publish ready event
            self.event_bus.publish("test.plugin_b.ready", plugin_name="test_plugin_b")
            
            return True
            
        except Exception as e:
            print(f"Error initializing test_plugin_b: {e}")
            return False
    
    def shutdown(self) -> bool:
        """Shutdown the test plugin"""
        try:
            self.processed_data.clear()
            self.events_received.clear()
            return True
        except Exception as e:
            print(f"Error shutting down test_plugin_b: {e}")
            return False
    
    def __call__(self, data):
        """Handle events (make plugin callable)"""
        event_name = data.get('event_name', '')
        self.events_received.append({
            'event_name': event_name,
            'data': data,
            'timestamp': data.get('timestamp', 0)
        })
        
        # Process data from plugin A
        if 'plugin_a.data_created' in event_name:
            processed = {
                'original_entity_uuid': data.get('entity_uuid'),
                'original_name': data.get('name'),
                'processed_at': data.get('timestamp', 0),
                'processed_by': 'test_plugin_b'
            }
            self.processed_data.append(processed)
            
            # Publish processed event
            self.event_bus.publish("test.plugin_b.data_processed",
                                 entity_uuid=data.get('entity_uuid'),
                                 processed_data=processed)
    
    def get_processed_data(self) -> List[Dict]:
        """Get list of data processed by this plugin"""
        return self.processed_data.copy()
    
    def get_events_received(self) -> List[Dict]:
        """Get list of events received by this plugin"""
        return self.events_received.copy()
    
    def set_plugin_data(self, key: str, value: Any) -> bool:
        """Test plugin data storage"""
        try:
            return self.engine.set_plugin_data("test_plugin_b", key, value, None)
        except Exception as e:
            print(f"Error setting plugin data: {e}")
            return False
    
    def get_plugin_data(self, key: str) -> Any:
        """Test plugin data retrieval"""
        try:
            return self.engine.get_plugin_data("test_plugin_b", key, None)
        except Exception as e:
            print(f"Error getting plugin data: {e}")
            return None
    
    def clear_data(self):
        """Clear plugin data for testing"""
        self.processed_data.clear()
        self.events_received.clear()
    
    def test_plugin_isolation(self) -> Dict:
        """Test that this plugin's data is isolated from plugin A"""
        try:
            # Try to access plugin A's data (should fail or return None)
            plugin_a_data = self.engine.get_plugin_data("test_plugin_a", "test_key", None)
            
            # Store our own data
            self.engine.set_plugin_data("test_plugin_b", "isolation_test", "plugin_b_data", None)
            our_data = self.engine.get_plugin_data("test_plugin_b", "isolation_test", None)
            
            return {
                'plugin_a_data_accessible': plugin_a_data is not None,
                'our_data_accessible': our_data == "plugin_b_data",
                'isolation_working': plugin_a_data is None and our_data == "plugin_b_data"
            }
            
        except Exception as e:
            print(f"Error testing plugin isolation: {e}")
            return {'error': str(e)}
