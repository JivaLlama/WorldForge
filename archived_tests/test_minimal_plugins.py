#!/usr/bin/env python3
"""
Minimal Plugin Test - Test just plugin loading without complex interactions
"""
import sys
import os
import tempfile

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.data_engine import DataEngine
from core.event_bus import EventBus
from core.module_registry import ModuleRegistry


def test_plugin_loading():
    """Test basic plugin loading"""
    print("Testing Plugin Loading...")
    
    with tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Create core systems
        engine = DataEngine('sqlite', db_path)
        event_bus = EventBus()
        registry = ModuleRegistry(engine, event_bus)
        
        # Test plugin discovery
        discovered = registry.discover_plugins()
        print(f"Discovered plugins: {discovered}")
        
        if 'test_plugin_a' not in discovered or 'test_plugin_b' not in discovered:
            print("❌ Plugin discovery failed")
            return False
        
        # Test plugin loading
        loaded_count = registry.load_all_plugins()
        print(f"Loaded {loaded_count} plugins")
        
        if loaded_count < 2:
            print("❌ Plugin loading failed")
            return False
        
        # Test plugin retrieval
        plugin_a = registry.get_plugin('test_plugin_a')
        plugin_b = registry.get_plugin('test_plugin_b')
        
        if not plugin_a or not plugin_b:
            print("❌ Plugin retrieval failed")
            return False
        
        print("✅ Plugin loading works")
        
        # Test plugin shutdown
        registry.shutdown_all()
        print("✅ Plugin shutdown works")
        
        engine.close()
        return True
        
    except Exception as e:
        print(f"❌ Plugin test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def main():
    """Run minimal plugin test"""
    print("Minimal Plugin Test")
    print("=" * 30)
    
    if test_plugin_loading():
        print("✅ Plugin system works!")
        return 0
    else:
        print("❌ Plugin system failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
