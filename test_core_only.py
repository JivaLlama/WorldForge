#!/usr/bin/env python3
"""
Core Components Test - Minimal test for DataEngine, EventBus, and SchemaContract
No plugins, no complex interactions - just the three core components
"""
import sys
import os
import tempfile
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.data_engine import DataEngine
from core.event_bus import EventBus
from core.schema_contract import SchemaContract


def test_data_engine_basic():
    """Test DataEngine basic functionality"""
    print("Testing DataEngine...")
    
    with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Create engine
        engine = DataEngine('sqlite', db_path)
        
        # Test create
        entity_uuid = engine.create('test_entity', {
            'name': 'Test Entity',
            'data': 'test_data'
        })
        
        if not entity_uuid:
            print("❌ Create failed")
            return False
        
        # Test read
        entity = engine.get_entity(entity_uuid)
        if not entity or entity['name'] != 'Test Entity':
            print("❌ Read failed")
            return False
        
        # Test update
        success = engine.update(entity_uuid, {'name': 'Updated Entity'})
        if not success:
            print("❌ Update failed")
            return False
        
        # Test delete
        success = engine.delete(entity_uuid)
        if not success:
            print("❌ Delete failed")
            return False
        
        # Test plugin data
        engine.set_plugin_data('test_plugin', 'test_key', 'test_value', None)
        value = engine.get_plugin_data('test_plugin', 'test_key', None)
        if value != 'test_value':
            print("❌ Plugin data failed")
            return False
        
        engine.close()
        print("✅ DataEngine works")
        return True
        
    except Exception as e:
        print(f"❌ DataEngine failed: {e}")
        return False
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_event_bus_basic():
    """Test EventBus basic functionality"""
    print("Testing EventBus...")
    
    try:
        event_bus = EventBus()
        
        # Test basic event
        received = []
        def handler(data):
            received.append(data)
        
        event_bus.subscribe('test.event', handler)
        event_bus.publish('test.event', message='Hello')
        
        if len(received) != 1 or received[0]['message'] != 'Hello':
            print("❌ Basic event failed")
            return False
        
        # Test pattern subscription
        pattern_received = []
        def pattern_handler(data):
            pattern_received.append(data)
        
        event_bus.subscribe_pattern('test.*', pattern_handler)
        event_bus.publish('test.event1', data='data1')
        event_bus.publish('test.event2', data='data2')
        event_bus.publish('other.event', data='data3')
        
        if len(pattern_received) != 2:
            print("❌ Pattern subscription failed")
            return False
        
        print("✅ EventBus works")
        return True
        
    except Exception as e:
        print(f"❌ EventBus failed: {e}")
        return False


def test_schema_contract_basic():
    """Test SchemaContract basic functionality"""
    print("Testing SchemaContract...")
    
    try:
        contract = SchemaContract()
        
        # Test valid data
        valid_data = {
            'name': 'Test Entity',
            'data': 'test_data',
            'value': 42
        }
        
        is_valid, error = contract.validate('test_entity', valid_data)
        if not is_valid:
            print(f"❌ Valid data rejected: {error}")
            return False
        
        # Test invalid data
        invalid_data = {
            'name': 'Test Entity',
            'data': 'test_data',
            'value': 'not_a_number'
        }
        
        is_valid, error = contract.validate('test_entity', invalid_data)
        if is_valid:
            print("❌ Invalid data accepted")
            return False
        
        print("✅ SchemaContract works")
        return True
        
    except Exception as e:
        print(f"❌ SchemaContract failed: {e}")
        return False


def main():
    """Run basic core tests"""
    print("Core Components Test")
    print("=" * 30)
    
    start_time = time.time()
    
    tests = [
        test_data_engine_basic,
        test_event_bus_basic,
        test_schema_contract_basic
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
    
    print(f"\n{'='*30}")
    print(f"Results: {passed} passed, {failed} failed")
    print(f"Duration: {duration:.2f}s")
    
    if failed == 0:
        print("✅ All core components work!")
        return 0
    else:
        print("❌ Some core components failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
