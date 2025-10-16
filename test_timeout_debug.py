#!/usr/bin/env python3
"""
Timeout Debug Test - Find exactly where the hang occurs
"""
import sys
import os
import tempfile
import signal
import time

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def timeout_handler(signum, frame):
    raise TimeoutError("Test timed out!")

def test_step_by_step():
    """Test each step with timeout to find the hang"""
    
    print("Step-by-step timeout debugging...")
    
    # Test 1: Basic setup (5s timeout)
    print("\n1. Testing basic setup (5s timeout)...")
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(5)
    
    try:
        from core.data_engine import DataEngine
        from core.event_bus import EventBus
        from core.module_registry import ModuleRegistry
        
        with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
            db_path = tmp.name
        
        engine = DataEngine('sqlite', db_path)
        event_bus = EventBus()
        registry = ModuleRegistry(engine, event_bus)
        print("✅ Basic setup works")
        signal.alarm(0)
    except TimeoutError:
        print("❌ Basic setup TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Basic setup failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 2: Plugin loading (10s timeout)
    print("\n2. Testing plugin loading (10s timeout)...")
    signal.alarm(10)
    
    try:
        loaded_count = registry.load_all_plugins()
        print(f"✅ Plugin loading works: {loaded_count} plugins")
        signal.alarm(0)
    except TimeoutError:
        print("❌ Plugin loading TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Plugin loading failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 3: Plugin retrieval (5s timeout)
    print("\n3. Testing plugin retrieval (5s timeout)...")
    signal.alarm(5)
    
    try:
        plugin_a = registry.get_plugin('test_plugin_a')
        plugin_b = registry.get_plugin('test_plugin_b')
        print("✅ Plugin retrieval works")
        signal.alarm(0)
    except TimeoutError:
        print("❌ Plugin retrieval TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Plugin retrieval failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 4: Plugin entity creation (5s timeout)
    print("\n4. Testing plugin entity creation (5s timeout)...")
    signal.alarm(5)
    
    try:
        entity_uuid = plugin_a.create_test_entity("Test Entity", "test_data", 42)
        print(f"✅ Plugin entity creation works: {entity_uuid}")
        signal.alarm(0)
    except TimeoutError:
        print("❌ Plugin entity creation TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Plugin entity creation failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 5: Plugin data operations (5s timeout)
    print("\n5. Testing plugin data operations (5s timeout)...")
    signal.alarm(5)
    
    try:
        plugin_a.set_plugin_data("test_key", "plugin_a_data")
        plugin_b.set_plugin_data("test_key", "plugin_b_data")
        print("✅ Plugin data operations work")
        signal.alarm(0)
    except TimeoutError:
        print("❌ Plugin data operations TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Plugin data operations failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 6: Event system (5s timeout)
    print("\n6. Testing event system (5s timeout)...")
    signal.alarm(5)
    
    try:
        plugin_a.clear_data()
        plugin_b.clear_data()
        event_bus.publish("test.event.test", message="Hello World")
        time.sleep(0.1)  # Small delay
        print("✅ Event system works")
        signal.alarm(0)
    except TimeoutError:
        print("❌ Event system TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Event system failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 7: Plugin shutdown (5s timeout)
    print("\n7. Testing plugin shutdown (5s timeout)...")
    signal.alarm(5)
    
    try:
        registry.shutdown_all()
        engine.close()
        os.unlink(db_path)
        print("✅ Plugin shutdown works")
        signal.alarm(0)
    except TimeoutError:
        print("❌ Plugin shutdown TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Plugin shutdown failed: {e}")
        signal.alarm(0)
        return False
    
    print("\n✅ All steps completed without hanging!")
    return True

def main():
    """Run timeout debug test"""
    print("Timeout Debug Test")
    print("=" * 40)
    
    if test_step_by_step():
        print("\n🎉 No hangs detected!")
        return 0
    else:
        print("\n💥 Hang detected in one of the steps!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
