"""
Event Bus for inter-module communication
Singleton pattern for global event handling with hierarchical event system

Event Publishing Hierarchy:
- DB events (db_*): Low-level data operations, always published
- Domain events (domain.*): High-level business operations with additional context
- UI events (ui.*): User interface events and interactions
- Modules can subscribe to either level based on their needs
"""
from typing import Dict, List, Callable, Any, Optional
import threading
import re


class EventBus:
    """Singleton event bus for inter-module communication"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(EventBus, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized') or not self._initialized:
            self._subscribers: Dict[str, List[Callable]] = {}
            self._pattern_subscribers: List[tuple] = []  # (pattern, callback)
            self._initialized = True
    
    def subscribe(self, event_name: str, callback: Callable[[Any], None]):
        """Subscribe to an event"""
        if event_name not in self._subscribers:
            self._subscribers[event_name] = []
        self._subscribers[event_name].append(callback)
    
    def unsubscribe(self, event_name: str, callback: Callable[[Any], None]):
        """Unsubscribe from an event"""
        if event_name in self._subscribers:
            try:
                self._subscribers[event_name].remove(callback)
            except ValueError:
                pass  # Callback not found
    
    def subscribe_pattern(self, pattern: str, callback: Callable[[Any], None]):
        """Subscribe to events matching a pattern (e.g., 'data.*', 'domain.entity.*')"""
        self._pattern_subscribers.append((pattern, callback))
    
    def publish(self, event_name: str, **data):
        """Publish an event to all subscribers"""
        # Add event name to data
        data['event_name'] = event_name
        
        # Direct subscribers
        if event_name in self._subscribers:
            for callback in self._subscribers[event_name]:
                try:
                    callback(data)
                except Exception as e:
                    print(f"Error in event callback for {event_name}: {e}")
        
        # Pattern subscribers
        for pattern, callback in self._pattern_subscribers:
            if self._matches_pattern(event_name, pattern):
                try:
                    callback(data)
                except Exception as e:
                    print(f"Error in pattern callback for {event_name} (pattern: {pattern}): {e}")
    
    def publish_sync(self, event_name: str, **data) -> List[Any]:
        """Publish event and wait for all handlers, returning their results"""
        results = []
        
        # Direct subscribers
        if event_name in self._subscribers:
            for callback in self._subscribers[event_name]:
                try:
                    result = callback(data)
                    results.append(result)
                except Exception as e:
                    print(f"Error in event callback for {event_name}: {e}")
                    results.append(None)
        
        # Pattern subscribers
        for pattern, callback in self._pattern_subscribers:
            if self._matches_pattern(event_name, pattern):
                try:
                    result = callback(data)
                    results.append(result)
                except Exception as e:
                    print(f"Error in pattern callback for {event_name} (pattern: {pattern}): {e}")
                    results.append(None)
        
        return results
    
    def _matches_pattern(self, event_name: str, pattern: str) -> bool:
        """Check if event name matches pattern (supports * wildcard)"""
        # Convert pattern to regex
        regex_pattern = pattern.replace('*', '.*')
        return bool(re.match(regex_pattern, event_name))
    
    def clear_subscribers(self, event_name: str = None):
        """Clear all subscribers for an event, or all events if None"""
        if event_name:
            self._subscribers.pop(event_name, None)
        else:
            self._subscribers.clear()


# Global event bus instance
event_bus = EventBus()

# Event hierarchy levels
class EventLevel:
    """Event hierarchy levels for proper separation of concerns"""
    DATA = "data"        # Database/persistence layer
    DOMAIN = "domain"    # Business logic layer
    UI = "ui"            # User interface layer

# Hierarchical event types
class Events:
    """Hierarchical event types used throughout the application"""
    
    # DATA LAYER: Raw database operations
    DB_ENTITY_CREATED = "data.entity.created"
    DB_ENTITY_UPDATED = "data.entity.updated"
    DB_ENTITY_DELETED = "data.entity.deleted"
    DB_PIN_CREATED = "data.pin.created"
    DB_PIN_UPDATED = "data.pin.updated"
    DB_PIN_DELETED = "data.pin.deleted"
    DB_RELATIONSHIP_CREATED = "data.relationship.created"
    DB_RELATIONSHIP_DELETED = "data.relationship.deleted"
    
    # DOMAIN LAYER: Business logic operations
    ENTITY_CREATED = "domain.entity.created"      # Includes validation, file creation
    ENTITY_UPDATED = "domain.entity.updated"
    ENTITY_DELETED = "domain.entity.deleted"
    ENTITY_SELECTED = "domain.entity.selected"
    
    # World events (domain level)
    WORLD_LOADED = "domain.world.loaded"
    WORLD_SAVED = "domain.world.saved"
    WORLD_CREATED = "domain.world.created"
    WORLD_CLOSED = "domain.world.closed"
    
    # Map events (domain level)
    MAP_LOADED = "domain.map.loaded"
    MAP_SAVED = "domain.map.saved"
    PIN_ADDED = "domain.pin.added"
    PIN_UPDATED = "domain.pin.updated"
    PIN_DELETED = "domain.pin.deleted"
    PIN_SELECTED = "domain.pin.selected"
    
    # Relationship events (domain level)
    RELATIONSHIP_CREATED = "domain.relationship.created"
    RELATIONSHIP_DELETED = "domain.relationship.deleted"
    
    # UI LAYER: User interface events
    UI_MODULE_OPENED = "ui.module.opened"
    UI_MODULE_CLOSED = "ui.module.closed"
    UI_MODULE_FOCUSED = "ui.module.focused"
    UI_SEARCH_PERFORMED = "ui.search.performed"
