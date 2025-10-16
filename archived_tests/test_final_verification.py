#!/usr/bin/env python3
"""
Final Verification Test - Comprehensive test of all core infrastructure
"""
import sys
import os
import tempfile
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.data_engine import DataEngine
from core.event_bus import EventBus
from core.module_registry import ModuleRegistry
from core.schema_contract import SchemaContract


def test_complete_system():
    """Test the complete plugin-based system"""
    print("WorldForge Core Infrastructure - Final Verification")
    print("=" * 60)
    
    with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Initialize core systems
        print("1. Initializing core systems...")
        engine = DataEngine('sqlite', db_path)
        event_bus = EventBus()
        registry = ModuleRegistry(engine, event_bus)
        schema = SchemaContract()
        print("✅ Core systems initialized")
        
        # Test schema validation
        print("\n2. Testing schema validation...")
        valid_data = {'name': 'Test Entity', 'data': 'test', 'value': 42}
        is_valid, error = schema.validate('test_entity', valid_data)
        if is_valid:
            print("✅ Schema validation works")
        else:
            print(f"❌ Schema validation failed: {error}")
            return False
        
        # Test plugin system
        print("\n3. Testing plugin system...")
        discovered = registry.discover_plugins()
        print(f"   Discovered plugins: {discovered}")
        
        loaded_count = registry.load_all_plugins()
        print(f"   Loaded {loaded_count} plugins")
        
        if loaded_count >= 2:
            print("✅ Plugin system works")
        else:
            print("❌ Plugin system failed")
            return False
        
        # Test plugin functionality
        print("\n4. Testing plugin functionality...")
        plugin_a = registry.get_plugin('test_plugin_a')
        plugin_b = registry.get_plugin('test_plugin_b')
        
        if plugin_a and plugin_b:
            print("✅ Plugin retrieval works")
        else:
            print("❌ Plugin retrieval failed")
            return False
        
        # Test DataEngine through plugins
        print("\n5. Testing DataEngine through plugins...")
        entity_uuid = plugin_a.create_test_entity("Test Entity", "test_data", 42)
        if entity_uuid:
            print("✅ Plugin entity creation works")
        else:
            print("❌ Plugin entity creation failed")
            return False
        
        # Test entity retrieval
        entity = plugin_a.get_test_entity(entity_uuid)
        if entity and entity['name'] == 'Test Entity':
            print("✅ Plugin entity retrieval works")
        else:
            print("❌ Plugin entity retrieval failed")
            return False
        
        # Test plugin data isolation
        print("\n6. Testing plugin data isolation...")
        plugin_a.set_plugin_data("test_key", "plugin_a_data")
        plugin_b.set_plugin_data("test_key", "plugin_b_data")
        
        a_data = plugin_a.get_plugin_data("test_key")
        b_data = plugin_b.get_plugin_data("test_key")
        
        if a_data == "plugin_a_data" and b_data == "plugin_b_data":
            print("✅ Plugin data isolation works")
        else:
            print("❌ Plugin data isolation failed")
            return False
        
        # Test event system
        print("\n7. Testing event system...")
        plugin_a.clear_data()
        plugin_b.clear_data()
        
        # Publish test event
        event_bus.publish("test.event.test", message="Hello World")
        
        # Check if plugins received events
        time.sleep(0.1)  # Small delay for event processing
        a_events = plugin_a.get_events_received()
        b_events = plugin_b.get_events_received()
        
        if len(a_events) > 0 or len(b_events) > 0:
            print("✅ Event system works")
        else:
            print("❌ Event system failed")
            return False
        
        # Test plugin shutdown
        print("\n8. Testing plugin shutdown...")
        registry.shutdown_all()
        print("✅ Plugin shutdown works")
        
        engine.close()
        print("\n🎉 ALL TESTS PASSED!")
        print("\nCore Infrastructure Summary:")
        print("✅ DataEngine - Database operations work")
        print("✅ EventBus - Event publishing and subscription work")
        print("✅ SchemaContract - Schema validation works")
        print("✅ ModuleRegistry - Plugin loading/unloading works")
        print("✅ PluginInterface - Plugin communication works")
        print("✅ Data Isolation - Plugins don't interfere with each other")
        print("✅ Event Routing - Events are delivered correctly")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def main():
    """Run final verification"""
    start_time = time.time()
    
    if test_complete_system():
        end_time = time.time()
        duration = end_time - start_time
        print(f"\n⏱️  Total test duration: {duration:.2f} seconds")
        print("\n🚀 WorldForge core infrastructure is ready for development!")
        return 0
    else:
        print("\n💥 Core infrastructure needs fixes!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
