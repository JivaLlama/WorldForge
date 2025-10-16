"""
WorldForge - Plugin-Based Main Application
Desktop worldbuilding application with plugin architecture
"""
import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from core.data_engine import DataEngine
from core.event_bus import EventBus, Events
from core.module_registry import ModuleRegistry
from core.schema_contract import SchemaContract
from core.schema_migrations import SchemaMigration
from core.world import World
from ui.ui_adapter import UIAdapter, DearPyGUIAdapter


class WorldForgeApp:
    """Main application class using plugin architecture"""
    
    def __init__(self):
        self.data_engine: Optional[DataEngine] = None
        self.event_bus: Optional[EventBus] = None
        self.plugin_registry: Optional[ModuleRegistry] = None
        self.schema_contract: Optional[SchemaContract] = None
        self.ui_adapter: Optional[UIAdapter] = None
        self.current_world: Optional[World] = None
        self.plugins_loaded = False
        
        # UI state
        self.main_window = None
        self.current_view = "dashboard"
        
    def initialize(self, ui_framework: str = "dearpygui", db_backend: str = "sqlite") -> bool:
        """Initialize the application with plugin architecture"""
        try:
            print("Initializing WorldForge with plugin architecture...")
            
            # Initialize core systems
            self.event_bus = EventBus()
            self.data_engine = DataEngine(backend_type=db_backend)
            self.schema_contract = SchemaContract()
            self.plugin_registry = ModuleRegistry(self.data_engine, self.event_bus)
            
            # Initialize UI adapter
            if ui_framework == "dearpygui":
                self.ui_adapter = DearPyGUIAdapter()
            else:
                raise ValueError(f"Unsupported UI framework: {ui_framework}")
            
            # Setup UI
            self.ui_adapter.create_context()
            self.ui_adapter.create_viewport("WorldForge", 1200, 800)
            self.ui_adapter.setup_ui()
            
            # Create main window
            self.create_main_window()
            
            # Load plugins
            self.load_plugins()
            
            # Run schema migrations
            self.run_migrations()
            
            print("WorldForge initialized successfully!")
            return True
            
        except Exception as e:
            print(f"Error initializing WorldForge: {e}")
            return False
    
    def create_main_window(self):
        """Create the main application window"""
        try:
            # Create main window
            self.main_window = self.ui_adapter.create_window(
                "WorldForge - Plugin Architecture",
                width=1200,
                height=800
            )
            
            # Add menu bar
            self.create_menu_bar()
            
            # Add main content area
            self.create_main_content()
            
        except Exception as e:
            print(f"Error creating main window: {e}")
    
    def create_menu_bar(self):
        """Create application menu bar"""
        try:
            # File menu
            file_items = [
                {"label": "New World", "callback": self.new_world},
                {"label": "Open World", "callback": self.open_world},
                {"label": "Save World", "callback": self.save_world},
                {"separator": True},
                {"label": "Exit", "callback": self.exit_app}
            ]
            self.ui_adapter.add_menu("File", file_items)
            
            # Plugins menu
            plugin_items = [
                {"label": "Reload Plugins", "callback": self.reload_plugins},
                {"label": "Plugin Manager", "callback": self.show_plugin_manager}
            ]
            self.ui_adapter.add_menu("Plugins", plugin_items)
            
            # Help menu
            help_items = [
                {"label": "About", "callback": self.show_about},
                {"label": "Plugin Development", "callback": self.show_plugin_guide}
            ]
            self.ui_adapter.add_menu("Help", help_items)
            
        except Exception as e:
            print(f"Error creating menu bar: {e}")
    
    def create_main_content(self):
        """Create main content area"""
        try:
            # Dashboard view
            self.create_dashboard_view()
            
        except Exception as e:
            print(f"Error creating main content: {e}")
    
    def create_dashboard_view(self):
        """Create dashboard view"""
        try:
            # Welcome message
            self.ui_adapter.add_text(self.main_window, "Welcome to WorldForge!")
            self.ui_adapter.add_text(self.main_window, "Plugin Architecture Active")
            
            # World status
            if self.current_world:
                self.ui_adapter.add_text(self.main_window, f"Current World: {self.current_world.config.get('name', 'Unknown')}")
            else:
                self.ui_adapter.add_text(self.main_window, "No world loaded")
            
            # Plugin status
            if self.plugin_registry:
                plugin_count = len(self.plugin_registry.plugins)
                self.ui_adapter.add_text(self.main_window, f"Loaded Plugins: {plugin_count}")
                
                # List loaded plugins
                for plugin_name, plugin in self.plugin_registry.plugins.items():
                    self.ui_adapter.add_text(self.main_window, f"  - {plugin_name} v{plugin.version}")
            
            # Quick actions
            self.ui_adapter.add_button(self.main_window, "New World", self.new_world)
            self.ui_adapter.add_button(self.main_window, "Open World", self.open_world)
            self.ui_adapter.add_button(self.main_window, "Reload Plugins", self.reload_plugins)
            
        except Exception as e:
            print(f"Error creating dashboard view: {e}")
    
    def load_plugins(self) -> bool:
        """Load all available plugins"""
        try:
            if not self.plugin_registry:
                print("Plugin registry not initialized")
                return False
            
            # Load all plugins
            loaded_count = self.plugin_registry.load_all_plugins()
            
            if loaded_count > 0:
                print(f"Loaded {loaded_count} plugins successfully")
                self.plugins_loaded = True
                
                # Subscribe to plugin events
                self.event_bus.subscribe("domain.world.loaded", self._on_world_loaded)
                
                return True
            else:
                print("No plugins loaded")
                return False
                
        except Exception as e:
            print(f"Error loading plugins: {e}")
            return False
    
    def reload_plugins(self):
        """Reload all plugins"""
        try:
            if not self.plugin_registry:
                return
            
            print("Reloading plugins...")
            
            # Shutdown all plugins
            self.plugin_registry.shutdown_all()
            
            # Reload plugins
            self.load_plugins()
            
            # Refresh UI
            self.create_main_content()
            
            print("Plugins reloaded successfully")
            
        except Exception as e:
            print(f"Error reloading plugins: {e}")
    
    def run_migrations(self):
        """Run database schema migrations"""
        try:
            if not self.data_engine:
                return
            
            migration = SchemaMigration(self.data_engine)
            migration.upgrade_schema()
            
        except Exception as e:
            print(f"Error running migrations: {e}")
    
    def new_world(self):
        """Create a new world"""
        try:
            # Show dialog for world name
            world_name = self.ui_adapter.show_dialog("New World", "Enter world name:")
            if not world_name or world_name == "OK":
                return
            
            # Create world directory
            world_path = Path("w") / world_name.lower().replace(" ", "_")
            world_path.mkdir(parents=True, exist_ok=True)
            
            # Create world
            self.current_world = World.create(str(world_path), world_name)
            
            # Publish world created event
            self.event_bus.publish(Events.WORLD_CREATED, world=self.current_world, name=world_name)
            
            # Refresh UI
            self.create_main_content()
            
            print(f"Created new world: {world_name}")
            
        except Exception as e:
            print(f"Error creating new world: {e}")
    
    def open_world(self):
        """Open an existing world"""
        try:
            # Show file dialog for world directory
            world_path = self.ui_adapter.show_file_dialog("Open World", "w")
            if not world_path:
                return
            
            # Load world
            world = World(str(world_path))
            if world.load():
                self.current_world = world
                
                # Publish world loaded event
                self.event_bus.publish(Events.WORLD_LOADED, world=world, name=world.config.get('name', 'Unknown'))
                
                # Refresh UI
                self.create_main_content()
                
                print(f"Opened world: {world.config.get('name', 'Unknown')}")
            else:
                print("Failed to load world")
                
        except Exception as e:
            print(f"Error opening world: {e}")
    
    def save_world(self):
        """Save current world"""
        try:
            if not self.current_world:
                print("No world loaded")
                return
            
            if self.current_world.save():
                print("World saved successfully")
            else:
                print("Failed to save world")
                
        except Exception as e:
            print(f"Error saving world: {e}")
    
    def show_plugin_manager(self):
        """Show plugin manager dialog"""
        try:
            if not self.plugin_registry:
                return
            
            # Create plugin manager window
            plugin_window = self.ui_adapter.create_window("Plugin Manager", width=600, height=400)
            
            # List plugins
            self.ui_adapter.add_text(plugin_window, "Loaded Plugins:")
            for plugin_name, plugin in self.plugin_registry.plugins.items():
                self.ui_adapter.add_text(plugin_window, f"  {plugin_name} v{plugin.version}")
            
            # Plugin controls
            self.ui_adapter.add_button(plugin_window, "Reload All", self.reload_plugins)
            self.ui_adapter.add_button(plugin_window, "Close", lambda: self.ui_adapter.delete_item(plugin_window))
            
        except Exception as e:
            print(f"Error showing plugin manager: {e}")
    
    def show_about(self):
        """Show about dialog"""
        try:
            about_text = """WorldForge - Plugin Architecture
            
A worldbuilding application with:
- Plugin-based architecture
- Database-agnostic design
- Event-driven communication
- Schema validation
- Hot-reload capabilities

Built with Python and DearPyGUI"""
            
            self.ui_adapter.show_dialog("About WorldForge", about_text)
            
        except Exception as e:
            print(f"Error showing about: {e}")
    
    def show_plugin_guide(self):
        """Show plugin development guide"""
        try:
            guide_text = """Plugin Development Guide
            
To create a new plugin:
1. Create a new file in src/plugins/
2. Inherit from PluginInterface
3. Implement required methods
4. Register schema requirements
5. Subscribe to events

See the existing plugins for examples."""
            
            self.ui_adapter.show_dialog("Plugin Development", guide_text)
            
        except Exception as e:
            print(f"Error showing plugin guide: {e}")
    
    def _on_world_loaded(self, data):
        """Handle world loaded event"""
        try:
            world = data.get('world')
            if world:
                print(f"World loaded: {world.config.get('name', 'Unknown')}")
                
        except Exception as e:
            print(f"Error handling world loaded event: {e}")
    
    def exit_app(self):
        """Exit the application"""
        try:
            # Shutdown plugins
            if self.plugin_registry:
                self.plugin_registry.shutdown_all()
            
            # Close world
            if self.current_world:
                self.current_world.close()
            
            # Close database
            if self.data_engine:
                self.data_engine.close()
            
            # Destroy UI
            if self.ui_adapter:
                self.ui_adapter.destroy_context()
            
            print("WorldForge shutdown complete")
            
        except Exception as e:
            print(f"Error during shutdown: {e}")
    
    def run(self):
        """Run the application"""
        try:
            if not self.plugins_loaded:
                print("Plugins not loaded, cannot run application")
                return
            
            # Show viewport
            self.ui_adapter.show_viewport()
            
            # Start UI main loop
            self.ui_adapter.start_ui()
            
        except Exception as e:
            print(f"Error running application: {e}")
        finally:
            self.exit_app()


def main():
    """Main entry point"""
    try:
        # Create application
        app = WorldForgeApp()
        
        # Initialize with plugin architecture
        if not app.initialize():
            print("Failed to initialize WorldForge")
            return 1
        
        # Run application
        app.run()
        
        return 0
        
    except Exception as e:
        print(f"Fatal error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
