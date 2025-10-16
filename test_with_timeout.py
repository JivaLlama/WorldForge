#!/usr/bin/env python3
"""
Timeout Test - Find exactly where the plugin system hangs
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

def test_with_timeout():
    """Test each component with timeout to find the hang"""
    
    print("Testing core components with timeout...")
    
    # Test 1: DataEngine only
    print("\n1. Testing DataEngine (5s timeout)...")
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(5)
    
    try:
        from core.data_engine import DataEngine
        with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
            db_path = tmp.name
        
        engine = DataEngine('sqlite', db_path)
        entity_uuid = engine.create('test_entity', {'name': 'Test'})
        engine.close()
        os.unlink(db_path)
        print("✅ DataEngine works")
        signal.alarm(0)
    except TimeoutError:
        print("❌ DataEngine TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ DataEngine failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 2: EventBus only
    print("\n2. Testing EventBus (5s timeout)...")
    signal.alarm(5)
    
    try:
        from core.event_bus import EventBus
        event_bus = EventBus()
        event_bus.publish('test.event', message='Hello')
        print("✅ EventBus works")
        signal.alarm(0)
    except TimeoutError:
        print("❌ EventBus TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ EventBus failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 3: ModuleRegistry creation only
    print("\n3. Testing ModuleRegistry creation (5s timeout)...")
    signal.alarm(5)
    
    try:
        from core.module_registry import ModuleRegistry
        from core.data_engine import DataEngine
        from core.event_bus import EventBus
        
        with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
            db_path = tmp.name
        
        engine = DataEngine('sqlite', db_path)
        event_bus = EventBus()
        registry = ModuleRegistry(engine, event_bus)
        print("✅ ModuleRegistry creation works")
        engine.close()
        os.unlink(db_path)
        signal.alarm(0)
    except TimeoutError:
        print("❌ ModuleRegistry creation TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ ModuleRegistry creation failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 4: Plugin discovery only
    print("\n4. Testing plugin discovery (5s timeout)...")
    signal.alarm(5)
    
    try:
        from core.module_registry import ModuleRegistry
        from core.data_engine import DataEngine
        from core.event_bus import EventBus
        
        with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
            db_path = tmp.name
        
        engine = DataEngine('sqlite', db_path)
        event_bus = EventBus()
        registry = ModuleRegistry(engine, event_bus)
        
        discovered = registry.discover_plugins()
        print(f"✅ Plugin discovery works: {discovered}")
        engine.close()
        os.unlink(db_path)
        signal.alarm(0)
    except TimeoutError:
        print("❌ Plugin discovery TIMED OUT")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Plugin discovery failed: {e}")
        signal.alarm(0)
        return False
    
    # Test 5: Plugin loading (this is likely where it hangs)
    print("\n5. Testing plugin loading (10s timeout)...")
    signal.alarm(10)
    
    try:
        from core.module_registry import ModuleRegistry
        from core.data_engine import DataEngine
        from core.event_bus import EventBus
        
        with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
            db_path = tmp.name
        
        engine = DataEngine('sqlite', db_path)
        event_bus = EventBus()
        registry = ModuleRegistry(engine, event_bus)
        
        print("  - About to call load_all_plugins()...")
        loaded_count = registry.load_all_plugins()
        print(f"✅ Plugin loading works: {loaded_count} plugins loaded")
        engine.close()
        os.unlink(db_path)
        signal.alarm(0)
    except TimeoutError:
        print("❌ Plugin loading TIMED OUT - This is where it hangs!")
        signal.alarm(0)
        return False
    except Exception as e:
        print(f"❌ Plugin loading failed: {e}")
        signal.alarm(0)
        return False
    
    print("\n✅ All tests passed - no hangs detected!")
    return True

def main():
    """Run timeout tests"""
    print("Timeout Test Suite")
    print("=" * 40)
    
    if test_with_timeout():
        print("\n🎉 No hangs detected!")
        return 0
    else:
        print("\n💥 Hang detected!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
