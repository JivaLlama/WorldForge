"""
PluginInterface - Base interface for all plugins
Defines the contract that all plugins must implement
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type
from .data_engine import DataEngine
from .event_bus import EventBus


class PluginInterface(ABC):
    """Base interface all plugins must implement"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Unique plugin identifier"""
        pass
    
    @property
    @abstractmethod
    def version(self) -> str:
        """Plugin version (semver)"""
        pass
    
    @property
    def required_events(self) -> List[str]:
        """Events this plugin subscribes to"""
        return []
    
    @property
    def provides_events(self) -> List[str]:
        """Events this plugin publishes"""
        return []
    
    @property
    def schema_requirements(self) -> Dict:
        """Schema definitions for plugin data"""
        return {}
    
    @property
    def dependencies(self) -> List[str]:
        """Other plugins this plugin depends on"""
        return []
    
    @property
    def priority(self) -> int:
        """Plugin load priority (lower = earlier)"""
        return 100
    
    @abstractmethod
    def initialize(self, engine: DataEngine, event_bus: EventBus) -> bool:
        """Called when plugin is loaded"""
        pass
    
    def shutdown(self) -> bool:
        """Called before plugin is unloaded"""
        return True
    
    def get_ui_component(self):
        """Return UI component (optional)"""
        return None
    
    def get_config_schema(self) -> Dict:
        """Return configuration schema for this plugin"""
        return {}
    
    def validate_config(self, config: Dict) -> tuple[bool, str]:
        """Validate plugin configuration"""
        return True, ""
    
    def on_config_changed(self, config: Dict):
        """Called when plugin configuration changes"""
        pass
