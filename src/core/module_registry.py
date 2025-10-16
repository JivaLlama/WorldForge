"""
ModuleRegistry - Full plugin lifecycle management
Handles plugin discovery, loading, configuration, and hot-reload
"""
import os
import sys
import importlib
import importlib.util
import threading
from typing import Dict, List, Optional, Type, Any
from pathlib import Path

from .data_engine import DataEngine
from .event_bus import EventBus
from .plugin_interface import PluginInterface


class ModuleRegistry:
    """Registry for dynamic plugin loading and lifecycle management"""
    
    def __init__(self, data_engine: DataEngine, event_bus: EventBus):
        self.engine = data_engine
        self.event_bus = event_bus
        self.plugins: Dict[str, PluginInterface] = {}
        self.plugin_configs: Dict[str, Dict] = {}
        self.plugin_paths = ['src/plugins']
        self._lock = threading.Lock()
        self._plugin_modules = {}  # Track loaded modules for hot-reload
    
    def discover_plugins(self) -> List[str]:
        """Discover available plugins"""
        discovered = []
        
        for plugin_path in self.plugin_paths:
            path = Path(plugin_path)
            if not path.exists():
                continue
            
            for file_path in path.glob("*.py"):
                if file_path.name.startswith("__"):
                    continue
                
                plugin_name = file_path.stem
                if plugin_name not in discovered:
                    discovered.append(plugin_name)
        
        return discovered
    
    def register_plugin(self, plugin_class: Type[PluginInterface]) -> bool:
        """Register and initialize a plugin"""
        try:
            with self._lock:
                # Create plugin instance
                plugin = plugin_class()
                plugin_name = plugin.name
                
                # Check dependencies
                if not self._check_dependencies(plugin):
                    print(f"Plugin {plugin_name} dependencies not met")
                    return False
                
                # Load plugin configuration
                config = self._load_plugin_config(plugin_name)
                
                # Validate configuration
                is_valid, error = plugin.validate_config(config)
                if not is_valid:
                    print(f"Plugin {plugin_name} config validation failed: {error}")
                    return False
                
                # Initialize plugin
                if not plugin.initialize(self.engine, self.event_bus):
                    print(f"Plugin {plugin_name} initialization failed")
                    return False
                
                # Store plugin
                self.plugins[plugin_name] = plugin
                self.plugin_configs[plugin_name] = config
                
                # Subscribe to events
                self._subscribe_plugin_events(plugin)
                
                print(f"Plugin {plugin_name} registered successfully")
                return True
                
        except Exception as e:
            print(f"Error registering plugin {plugin_class.__name__}: {e}")
            return False
    
    def unregister_plugin(self, plugin_name: str) -> bool:
        """Unregister and shutdown a plugin"""
        try:
            with self._lock:
                if plugin_name not in self.plugins:
                    return True
                
                plugin = self.plugins[plugin_name]
                
                # Unsubscribe from events
                self._unsubscribe_plugin_events(plugin)
                
                # Shutdown plugin
                if not plugin.shutdown():
                    print(f"Plugin {plugin_name} shutdown failed")
                
                # Remove from registry
                del self.plugins[plugin_name]
                if plugin_name in self.plugin_configs:
                    del self.plugin_configs[plugin_name]
                
                print(f"Plugin {plugin_name} unregistered")
                return True
                
        except Exception as e:
            print(f"Error unregistering plugin {plugin_name}: {e}")
            return False
    
    def get_plugin(self, plugin_name: str) -> Optional[PluginInterface]:
        """Get loaded plugin instance"""
        return self.plugins.get(plugin_name)
    
    def load_plugin_from_file(self, file_path: str) -> bool:
        """Load plugin from Python file"""
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                print(f"Plugin file not found: {file_path}")
                return False
            
            # Load module
            spec = importlib.util.spec_from_file_location(file_path.stem, file_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find plugin class
            plugin_class = None
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, PluginInterface) and 
                    attr != PluginInterface):
                    plugin_class = attr
                    break
            
            if not plugin_class:
                print(f"No plugin class found in {file_path}")
                return False
            
            # Register plugin
            return self.register_plugin(plugin_class)
            
        except Exception as e:
            print(f"Error loading plugin from {file_path}: {e}")
            return False
    
    def reload_plugin(self, plugin_name: str) -> bool:
        """Hot-reload a plugin"""
        try:
            with self._lock:
                if plugin_name not in self.plugins:
                    print(f"Plugin {plugin_name} not loaded")
                    return False
                
                # Get plugin file path
                plugin_file = self._find_plugin_file(plugin_name)
                if not plugin_file:
                    print(f"Plugin file for {plugin_name} not found")
                    return False
                
                # Unregister current plugin
                if not self.unregister_plugin(plugin_name):
                    return False
                
                # Reload module
                if plugin_name in self._plugin_modules:
                    importlib.reload(self._plugin_modules[plugin_name])
                
                # Load plugin again
                return self.load_plugin_from_file(str(plugin_file))
                
        except Exception as e:
            print(f"Error reloading plugin {plugin_name}: {e}")
            return False
    
    def load_all_plugins(self) -> int:
        """Load all discovered plugins"""
        discovered = self.discover_plugins()
        loaded_count = 0
        
        # Sort by priority
        plugin_priorities = []
        for plugin_name in discovered:
            plugin_file = self._find_plugin_file(plugin_name)
            if plugin_file:
                try:
                    spec = importlib.util.spec_from_file_location(plugin_name, plugin_file)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # Find plugin class and get priority
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (isinstance(attr, type) and 
                            issubclass(attr, PluginInterface) and 
                            attr != PluginInterface):
                            plugin_instance = attr()
                            priority = getattr(plugin_instance, 'priority', 100)
                            plugin_priorities.append((priority, plugin_name, plugin_file))
                            break
                except Exception as e:
                    print(f"Error getting priority for {plugin_name}: {e}")
                    plugin_priorities.append((100, plugin_name, plugin_file))
        
        # Sort by priority and load
        plugin_priorities.sort(key=lambda x: x[0])
        
        for priority, plugin_name, plugin_file in plugin_priorities:
            if self.load_plugin_from_file(str(plugin_file)):
                loaded_count += 1
        
        print(f"Loaded {loaded_count} plugins")
        return loaded_count
    
    def get_plugin_config(self, plugin_name: str) -> Dict:
        """Get configuration for plugin"""
        return self.plugin_configs.get(plugin_name, {})
    
    def set_plugin_config(self, plugin_name: str, config: Dict) -> bool:
        """Set configuration for plugin"""
        try:
            if plugin_name in self.plugins:
                plugin = self.plugins[plugin_name]
                
                # Validate configuration
                is_valid, error = plugin.validate_config(config)
                if not is_valid:
                    print(f"Invalid config for {plugin_name}: {error}")
                    return False
                
                # Update configuration
                self.plugin_configs[plugin_name] = config
                plugin.on_config_changed(config)
                
                return True
            else:
                print(f"Plugin {plugin_name} not loaded")
                return False
                
        except Exception as e:
            print(f"Error setting config for {plugin_name}: {e}")
            return False
    
    def _check_dependencies(self, plugin: PluginInterface) -> bool:
        """Check if plugin dependencies are met"""
        dependencies = plugin.dependencies
        for dep in dependencies:
            if dep not in self.plugins:
                print(f"Dependency {dep} not loaded for {plugin.name}")
                return False
        return True
    
    def _load_plugin_config(self, plugin_name: str) -> Dict:
        """Load plugin configuration"""
        # This would load from plugin_config.yaml
        # For now, return empty config
        return {}
    
    def _subscribe_plugin_events(self, plugin: PluginInterface):
        """Subscribe plugin to its required events"""
        for event_pattern in plugin.required_events:
            self.event_bus.subscribe_pattern(event_pattern, plugin)
    
    def _unsubscribe_plugin_events(self, plugin: PluginInterface):
        """Unsubscribe plugin from events"""
        for event_pattern in plugin.required_events:
            self.event_bus.unsubscribe(event_pattern, plugin)
    
    def _find_plugin_file(self, plugin_name: str) -> Optional[Path]:
        """Find plugin file by name"""
        for plugin_path in self.plugin_paths:
            path = Path(plugin_path)
            plugin_file = path / f"{plugin_name}.py"
            if plugin_file.exists():
                return plugin_file
        return None
    
    def shutdown_all(self):
        """Shutdown all plugins"""
        with self._lock:
            for plugin_name in list(self.plugins.keys()):
                self.unregister_plugin(plugin_name)
