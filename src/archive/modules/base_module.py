"""
Base Module for WorldForge
Base class for independent module windows
"""
import dearpygui.dearpygui as dpg
from abc import ABC, abstractmethod
from core.event_bus import event_bus, Events


class BaseModule(ABC):
    """Base class for independent module windows"""
    
    # These should be overridden in subclasses
    module_name = "base"
    window_title = "Base Module"
    default_width = 800
    default_height = 600
    
    def __init__(self, app_context):
        """
        Initialize base module
        
        Args:
            app_context: Reference to main application for shared resources
        """
        self.app = app_context
        self.window_tag = f"{self.module_name}_window"
        self.is_open = False
        self.event_subscriptions = []  # Track subscriptions for cleanup
        
    def create_window(self):
        """Create independent DPG window"""
        with dpg.window(
            label=self.window_title,
            tag=self.window_tag,
            width=self.default_width,
            height=self.default_height,
            pos=[100, 100],
            on_close=self.on_close
        ):
            self.create_content()
        
        self.is_open = True
        self.subscribe_to_events()
        
        # Publish module opened event
        event_bus.publish(Events.MODULE_OPENED, module_name=self.module_name)
    
    def on_close(self):
        """Handle window closure"""
        self.unsubscribe_from_events()
        self.is_open = False
        event_bus.publish(Events.MODULE_CLOSED, module_name=self.module_name)
    
    @abstractmethod
    def create_content(self):
        """Override in subclass to create module-specific UI"""
        pass
    
    def subscribe_to_events(self):
        """Override to subscribe to relevant events"""
        pass
    
    def unsubscribe_from_events(self):
        """Override to clean up event subscriptions"""
        pass
    
    def safe_subscribe(self, event_name: str, callback):
        """
        Safely subscribe to an event and track for cleanup
        
        Args:
            event_name: Name of the event to subscribe to
            callback: Callback function to call when event is published
        """
        event_bus.subscribe(event_name, callback)
        self.event_subscriptions.append((event_name, callback))
    
    def cleanup_subscriptions(self):
        """Clean up all tracked event subscriptions"""
        for event_name, callback in self.event_subscriptions:
            event_bus.unsubscribe(event_name, callback)
        self.event_subscriptions.clear()
    
    def focus_window(self):
        """Focus this module's window"""
        if self.is_open:
            dpg.focus_item(self.window_tag)
    
    def close_window(self):
        """Programmatically close the window"""
        if self.is_open:
            dpg.delete_item(self.window_tag)
            self.on_close()
