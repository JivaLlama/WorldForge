#!/usr/bin/env python3
"""
Simple Plugin System Test Suite
Tests core infrastructure: DataEngine, EventBus, and Plugin System
No file I/O, no complex dependencies - just core functionality
"""
import sys
import os
import tempfile
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.data_engine import DataEngine
from core.event_bus import EventBus, Events
from core.module_registry import ModuleRegistry
from core.schema_contract import SchemaContract


def test_data_engine():
    """Test DataEngine core functionality"""
    print("\n=== Testing DataEngine ===")
    
    with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Test 1: Basic DataEngine creation
        print("1. Testing DataEngine creation...")
        engine = DataEngine('sqlite', db_path)
        print("✅ DataEngine created successfully")
        
        # Test 2: Entity CRUD operations
        print("2. Testing entity CRUD...")
        
        # Create
        entity_uuid = engine.create('test_entity', {
            'name': 'Test Entity',
            'data': 'test_data',
            'value': 42
        })
        if entity_uuid:
            print("✅ Entity creation works")
        else:
            print("❌ Entity creation failed")
            return False
        
        # Read
        entity = engine.get_entity(entity_uuid)
        if entity and entity['name'] == 'Test Entity':
            print("✅ Entity retrieval works")
        else:
            print("❌ Entity retrieval failed")
            return False
        
        # Update
        success = engine.update(entity_uuid, {'name': 'Updated Entity', 'metadata': {'value': 100}})
        if success:
            updated_entity = engine.get_entity(entity_uuid)
            if updated_entity and updated_entity['name'] == 'Updated Entity':
                print("✅ Entity update works")
            else:
                print("❌ Entity update failed")
                return False
        else:
            print("❌ Entity update failed")
            return False
        
        # Delete
        success = engine.delete(entity_uuid)
        if success:
            deleted_entity = engine.get_entity(entity_uuid)
            if deleted_entity is None:
                print("✅ Entity deletion works")
            else:
                print("❌ Entity deletion failed")
                return False
        else:
            print("❌ Entity deletion failed")
            return False
        
        # Test 3: Plugin data storage
        print("3. Testing plugin data storage...")
        success = engine.set_plugin_data('test_plugin', 'test_key', 'test_value', None)
        if success:
            value = engine.get_plugin_data('test_plugin', 'test_key', None)
            if value == 'test_value':
                print("✅ Plugin data storage works")
            else:
                print("❌ Plugin data retrieval failed")
                return False
        else:
            print("❌ Plugin data storage failed")
            return False
        
        # Test 4: Query functionality
        print("4. Testing query functionality...")
        # Create multiple entities
        uuids = []
        for i in range(3):
            uuid = engine.create('test_entity', {
                'name': f'Test Entity {i}',
                'data': f'data_{i}',
                'value': i * 10
            })
            uuids.append(uuid)
        
        # Query all
        entities = engine.query('test_entity')
        if len(entities) == 3:
            print("✅ Query functionality works")
        else:
            print(f"❌ Query failed - expected 3 entities, got {len(entities)}")
            return False
        
        # Cleanup
        for uuid in uuids:
            engine.delete(uuid)
        
        engine.close()
        print("✅ DataEngine tests passed")
        return True
        
    except Exception as e:
        print(f"❌ DataEngine test failed: {e}")
        return False
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_event_bus():
    """Test EventBus core functionality"""
    print("\n=== Testing EventBus ===")
    
    try:
        # Test 1: Basic event publishing
        print("1. Testing basic event publishing...")
        event_bus = EventBus()
        
        events_received = []
        def test_handler(data):
            events_received.append(data)
        
        event_bus.subscribe('test.event', test_handler)
        event_bus.publish('test.event', message='Hello World')
        
        if len(events_received) == 1 and events_received[0]['message'] == 'Hello World':
            print("✅ Basic event publishing works")
        else:
            print("❌ Basic event publishing failed")
            return False
        
        # Test 2: Pattern-based subscriptions
        print("2. Testing pattern-based subscriptions...")
        pattern_events = []
        def pattern_handler(data):
            pattern_events.append(data)
        
        event_bus.subscribe_pattern('test.*', pattern_handler)
        event_bus.publish('test.event1', data='data1')
        event_bus.publish('test.event2', data='data2')
        event_bus.publish('other.event', data='data3')  # Should not match
        
        if len(pattern_events) == 2:
            print("✅ Pattern-based subscriptions work")
        else:
            print(f"❌ Pattern subscription failed - expected 2 events, got {len(pattern_events)}")
            return False
        
        # Test 3: Multiple subscribers
        print("3. Testing multiple subscribers...")
        handler1_events = []
        handler2_events = []
        
        def handler1(data):
            handler1_events.append(data)
        
        def handler2(data):
            handler2_events.append(data)
        
        event_bus.subscribe('multi.test', handler1)
        event_bus.subscribe('multi.test', handler2)
        event_bus.publish('multi.test', message='Multi test')
        
        if len(handler1_events) == 1 and len(handler2_events) == 1:
            print("✅ Multiple subscribers work")
        else:
            print("❌ Multiple subscribers failed")
            return False
        
        print("✅ EventBus tests passed")
        return True
        
    except Exception as e:
        print(f"❌ EventBus test failed: {e}")
        return False


def test_plugin_system():
    """Test plugin system functionality"""
    print("\n=== Testing Plugin System ===")
    
    with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Test 1: Plugin discovery and loading
        print("1. Testing plugin discovery and loading...")
        engine = DataEngine('sqlite', db_path)
        event_bus = EventBus()
        registry = ModuleRegistry(engine, event_bus)
        
        # Discover plugins
        discovered = registry.discover_plugins()
        if 'test_plugin_a' in discovered and 'test_plugin_b' in discovered:
            print("✅ Plugin discovery works")
        else:
            print(f"❌ Plugin discovery failed - found: {discovered}")
            return False
        
        # Load plugins
        loaded_count = registry.load_all_plugins()
        if loaded_count >= 2:
            print("✅ Plugin loading works")
        else:
            print(f"❌ Plugin loading failed - loaded {loaded_count} plugins")
            return False
        
        # Test 2: Plugin functionality
        print("2. Testing plugin functionality...")
        plugin_a = registry.get_plugin('test_plugin_a')
        plugin_b = registry.get_plugin('test_plugin_b')
        
        if plugin_a and plugin_b:
            print("✅ Plugin retrieval works")
        else:
            print("❌ Plugin retrieval failed")
            return False
        
        # Test 3: Plugin data operations
        print("3. Testing plugin data operations...")
        # Create test entity through plugin A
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
        
        # Test 4: Plugin isolation
        print("4. Testing plugin isolation...")
        isolation_result = plugin_b.test_plugin_isolation()
        if isolation_result.get('isolation_working', False):
            print("✅ Plugin isolation works")
        else:
            print(f"❌ Plugin isolation failed: {isolation_result}")
            return False
        
        # Test 5: Event routing between plugins
        print("5. Testing event routing between plugins...")
        # Clear previous events
        plugin_a.clear_data()
        plugin_b.clear_data()
        
        # Create entity to trigger events
        entity_uuid = plugin_a.create_test_entity("Event Test Entity")
        
        # Check if plugin B received the event
        time.sleep(0.1)  # Small delay for event processing
        events_b = plugin_b.get_events_received()
        if any('plugin_a.data_created' in event['event_name'] for event in events_b):
            print("✅ Event routing between plugins works")
        else:
            print("❌ Event routing between plugins failed")
            return False
        
        # Test 6: Plugin reload
        print("6. Testing plugin reload...")
        if registry.reload_plugin('test_plugin_a'):
            print("✅ Plugin reload works")
        else:
            print("❌ Plugin reload failed")
            return False
        
        # Test 7: Plugin shutdown
        print("7. Testing plugin shutdown...")
        registry.shutdown_all()
        print("✅ Plugin shutdown works")
        
        engine.close()
        print("✅ Plugin system tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Plugin system test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_schema_contract():
    """Test schema contract functionality"""
    print("\n=== Testing Schema Contract ===")
    
    try:
        # Test 1: Schema loading
        print("1. Testing schema loading...")
        contract = SchemaContract()
        
        # Test validation
        valid_payload = {
            'name': 'Test Entity',
            'data': 'test_data',
            'value': 42
        }
        
        is_valid, error = contract.validate('test_entity', valid_payload)
        if is_valid:
            print("✅ Schema validation works")
        else:
            print(f"❌ Schema validation failed: {error}")
            return False
        
        # Test 2: Invalid payload
        print("2. Testing invalid payload...")
        invalid_payload = {
            'name': 'Test Entity',
            'data': 'test_data',
            'value': 'not_a_number'  # Should be integer
        }
        
        is_valid, error = contract.validate('test_entity', invalid_payload)
        if not is_valid:
            print("✅ Schema validation catches invalid data")
        else:
            print("❌ Schema validation should have failed")
            return False
        
        # Test 3: Missing required field
        print("3. Testing missing required field...")
        incomplete_payload = {
            'data': 'test_data',
            'value': 42
            # Missing 'name' field
        }
        
        is_valid, error = contract.validate('test_entity', incomplete_payload)
        if not is_valid and 'name' in error:
            print("✅ Schema validation catches missing required fields")
        else:
            print("❌ Schema validation should have caught missing field")
            return False
        
        print("✅ Schema contract tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Schema contract test failed: {e}")
        return False


def main():
    """Run all tests"""
    print("WorldForge Core Infrastructure Test Suite")
    print("=" * 50)
    
    start_time = time.time()
    
    # Run all tests
    tests = [
        test_data_engine,
        test_event_bus,
        test_schema_contract,
        test_plugin_system
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
            failed += 1
    
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"\n{'='*50}")
    print(f"Test Results:")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"⏱️  Duration: {duration:.2f} seconds")
    
    if failed == 0:
        print("\n🎉 All tests passed! Core infrastructure is working correctly.")
        return 0
    else:
        print(f"\n💥 {failed} test(s) failed. Core infrastructure needs fixes.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
