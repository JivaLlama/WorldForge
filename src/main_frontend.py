"""
WorldForge - Main Frontend Application
Desktop worldbuilding application with plugin architecture
"""
import dearpygui.dearpygui as dpg
import dearpygui.demo as demo
import sys
import os
from pathlib import Path

# Set environment variables for maximum compatibility
# os.environ['MESA_GL_VERSION_OVERRIDE'] = '3.3'
# os.environ['MESA_GLSL_VERSION_OVERRIDE'] = '330'
# os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'
# os.environ['PYTHONUNBUFFERED'] = '1'

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

# Import core infrastructure
from core.data_engine import DataEngine
from core.event_bus import EventBus, Events
from core.module_registry import ModuleRegistry
from core.world import World
from version import __version__


class WorldForgeApp:
    """
    Main application class for WorldForge with plugin architecture
    """
    
    def __init__(self):
        """Initialize the application"""
        # Core infrastructure
        self.data_engine = None
        self.event_bus = None
        self.plugin_registry = None
        
        # Application state
        self.current_world = None
        self.open_modules = {}
        self.running = False
    
    def setup_dpg(self):
        """Initialize Dear PyGui"""
        print("Setting up Dear PyGui...")
        dpg.create_context()
        
        # Create viewport (the main window)
        dpg.create_viewport(
            title=f"WorldForge v{__version__} - Desktop Worldbuilding Application",
            width=1024,
            height=768,
            resizable=True
        )
        
        # Apply theme if available
        try:
            from ui.theme import Theme
            Theme.setup_theme()
        except ImportError:
            print("Theme not available, using default")
        
        print("✓ Dear PyGui setup complete")
    
    def create_main_window(self):
        """Create the main application window"""
        with dpg.window(label="WorldForge", tag="main_window", width=800, height=600):
            
            # Menu bar
            with dpg.menu_bar():
                # File menu
                with dpg.menu(label="File"):
                    dpg.add_menu_item(label="New World", callback=self.show_new_world_dialog)
                    dpg.add_menu_item(label="Open World", callback=self.show_open_world_dialog)
                    dpg.add_menu_item(label="Save World", callback=self.save_world)
                    dpg.add_separator()
                    dpg.add_menu_item(label="Exit", callback=self.exit_app)
                
                # Modules menu
                with dpg.menu(label="Modules"):
                    dpg.add_menu_item(label="Character Manager", callback=lambda: self.launch_module("characters"))
                    dpg.add_menu_item(label="Map Manager", callback=lambda: self.launch_module("maps"))
                    dpg.add_menu_item(label="Location Manager", callback=lambda: self.launch_module("locations"))
                    dpg.add_separator()
                    dpg.add_menu_item(label="Plugin Manager", callback=self.show_plugin_manager)
                    dpg.add_menu_item(label="DPG Demo", callback=demo.show_demo)
                
                # Help menu
                with dpg.menu(label="Help"):
                    dpg.add_menu_item(label="About", callback=self.show_about)
            
            # Main content area
            dpg.add_text("Welcome to WorldForge", color=(200, 200, 200))
            dpg.add_separator()
            
            # Status area
            dpg.add_text("Status:", color=(150, 150, 150))
            dpg.add_text("No world loaded", tag="status_text", color=(100, 100, 100))
            
            dpg.add_separator()
            
            # Current world info
            dpg.add_text("Current World:", color=(150, 150, 150))
            dpg.add_text("None", tag="current_world_text", color=(100, 100, 100))
            
            dpg.add_separator()
            
            # Quick actions
            dpg.add_text("Quick Actions:", color=(150, 150, 150))
            dpg.add_button(label="New World", callback=self.show_new_world_dialog, width=150)
            dpg.add_button(label="Open World", callback=self.show_open_world_dialog, width=150)
            
            dpg.add_separator()
            
            # Plugin status
            dpg.add_text("Plugin System:", color=(150, 150, 150))
            dpg.add_text("Not initialized", tag="plugin_status_text", color=(100, 100, 100))
    
    def initialize_core(self, world_path):
        """Initialize core infrastructure when world is loaded"""
        try:
            print(f"Initializing core infrastructure for world at: {world_path}")
            
            # Initialize core systems
            self.data_engine = DataEngine('sqlite', os.path.join(world_path, 'db.sqlite'))
            self.event_bus = EventBus()
            self.plugin_registry = ModuleRegistry(self.data_engine, self.event_bus)
            
            # Load plugins
            loaded_count = self.plugin_registry.load_all_plugins()
            print(f"Loaded {loaded_count} plugins")
            
            # Update UI
            dpg.set_value("plugin_status_text", f"Loaded {loaded_count} plugins")
            
            # Subscribe to events
            self.event_bus.subscribe("domain.world.loaded", self._on_world_loaded)
            
            print("✓ Core infrastructure initialized")
            return True
            
        except Exception as e:
            print(f"Error initializing core infrastructure: {e}")
            dpg.set_value("plugin_status_text", f"Error: {e}")
            return False
    
    def _on_world_loaded(self, data):
        """Handle world loaded event"""
        world = data.get('world')
        if world:
            print(f"World loaded: {world.config.get('name', 'Unknown')}")
    
    def show_new_world_dialog(self):
        """Show new world creation dialog"""
        with dpg.window(label="New World", modal=True, tag="new_world_dialog", width=400, height=300):
            dpg.add_text("Create a new world")
            dpg.add_separator()
            
            dpg.add_text("World Name:")
            dpg.add_input_text(tag="world_name_input", hint="Enter world name", width=300)
            
            dpg.add_text("World Path:")
            dpg.add_input_text(tag="world_path_input", hint="Enter world directory path", width=300)
            
            dpg.add_separator()
            
            with dpg.group(horizontal=True):
                dpg.add_button(label="Create", callback=self.create_new_world)
                dpg.add_button(label="Cancel", callback=lambda: dpg.delete_item("new_world_dialog"))
    
    def show_open_world_dialog(self):
        """Show open world dialog"""
        with dpg.window(label="Open World", modal=True, tag="open_world_dialog", width=400, height=200):
            dpg.add_text("Open an existing world")
            dpg.add_separator()
            
            dpg.add_text("World Path:")
            dpg.add_input_text(tag="world_path_input", hint="Enter world directory path", width=300)
            
            dpg.add_separator()
            
            with dpg.group(horizontal=True):
                dpg.add_button(label="Open", callback=self.open_world)
                dpg.add_button(label="Cancel", callback=lambda: dpg.delete_item("open_world_dialog"))
    
    def create_new_world(self):
        """Create a new world"""
        try:
            world_name = dpg.get_value("world_name_input")
            world_path = dpg.get_value("world_path_input")
            
            if not world_name or not world_path:
                print("Please enter both world name and path")
                return
            
            # Create world using World class
            world = World.create(world_path, world_name)
            self.current_world = world
            
            # Initialize core infrastructure
            if self.initialize_core(world_path):
                # Update UI
                dpg.set_value("status_text", f"World '{world_name}' created and loaded")
                dpg.set_value("current_world_text", world_name)
                dpg.delete_item("new_world_dialog")
                
                # Publish world loaded event
                self.event_bus.publish(Events.WORLD_LOADED, world=self.current_world)
                
                print(f"Created new world: {world_name} at {world_path}")
            else:
                print("Failed to initialize core infrastructure")
                
        except Exception as e:
            print(f"Error creating world: {e}")
    
    def open_world(self):
        """Open an existing world"""
        try:
            world_path = dpg.get_value("world_path_input")
            
            if not world_path:
                print("Please enter world path")
                return
            
            # Load world using World class
            world = World(world_path)
            if world.load():
                self.current_world = world
                
                # Initialize core infrastructure
                if self.initialize_core(world_path):
                    # Update UI
                    world_name = world.config.get('name', 'Unknown')
                    dpg.set_value("status_text", f"World '{world_name}' loaded")
                    dpg.set_value("current_world_text", world_name)
                    dpg.delete_item("open_world_dialog")
                    
                    # Publish world loaded event
                    self.event_bus.publish(Events.WORLD_LOADED, world=self.current_world)
                    
                    print(f"Opened world: {world_name} at {world_path}")
                else:
                    print("Failed to initialize core infrastructure")
            else:
                print("Failed to load world")
                
        except Exception as e:
            print(f"Error opening world: {e}")
    
    def save_world(self):
        """Save current world"""
        if self.current_world:
            try:
                self.current_world.save()
                dpg.set_value("status_text", "World saved")
                print("World saved successfully")
            except Exception as e:
                print(f"Error saving world: {e}")
        else:
            print("No world loaded to save")
    
    def launch_module(self, module_name):
        """Launch a module window"""
        if not self.current_world:
            print("No world loaded - cannot launch modules")
            return
        
        if module_name in self.open_modules:
            # Focus existing window
            dpg.focus_item(self.open_modules[module_name])
            print(f"Focused existing {module_name} module")
            return
        
        try:
            # Get plugin
            plugin = self.plugin_registry.get_plugin(f"{module_name}_plugin")
            if plugin:
                # Create module window
                window_tag = f"{module_name}_window"
                with dpg.window(
                    label=f"{module_name.title()} Module", 
                    tag=window_tag,
                    width=600, 
                    height=400,
                    on_close=lambda: self.close_module(module_name)
                ):
                    dpg.add_text(f"{module_name.title()} Module")
                    dpg.add_separator()
                    dpg.add_text("Plugin loaded successfully")
                    dpg.add_text(f"Plugin: {plugin.name} v{plugin.version}")
                    
                    # Add basic module content
                    dpg.add_button(label="Test Plugin", callback=lambda: self.test_plugin(module_name))
                
                self.open_modules[module_name] = window_tag
                print(f"Launched {module_name} module")
            else:
                print(f"Plugin {module_name}_plugin not found")
                
        except Exception as e:
            print(f"Error launching {module_name} module: {e}")
    
    def close_module(self, module_name):
        """Close a module window"""
        if module_name in self.open_modules:
            del self.open_modules[module_name]
            print(f"Closed {module_name} module")
    
    def test_plugin(self, module_name):
        """Test plugin functionality"""
        try:
            plugin = self.plugin_registry.get_plugin(f"{module_name}_plugin")
            if plugin:
                print(f"Testing {plugin.name} plugin...")
                # Add plugin-specific testing here
                print(f"Plugin {plugin.name} is working")
            else:
                print(f"Plugin {module_name}_plugin not found")
        except Exception as e:
            print(f"Error testing plugin: {e}")
    
    def show_plugin_manager(self):
        """Show plugin manager dialog"""
        with dpg.window(label="Plugin Manager", modal=True, tag="plugin_manager_dialog", width=500, height=400):
            dpg.add_text("Plugin Manager")
            dpg.add_separator()
            
            if self.plugin_registry:
                dpg.add_text("Loaded Plugins:")
                for plugin_name, plugin in self.plugin_registry.plugins.items():
                    dpg.add_text(f"  • {plugin_name} v{plugin.version}")
            else:
                dpg.add_text("No plugins loaded")
            
            dpg.add_separator()
            dpg.add_button(label="Close", callback=lambda: dpg.delete_item("plugin_manager_dialog"))
    
    def show_about(self):
        """Show about dialog"""
        with dpg.window(label="About WorldForge", modal=True, tag="about_dialog", width=400, height=300):
            dpg.add_text("WorldForge - Desktop Worldbuilding Application")
            dpg.add_separator()
            dpg.add_text(f"Version {__version__}")
            dpg.add_text("A modular worldbuilding tool with plugin architecture")
            dpg.add_separator()
            dpg.add_text("Features:")
            dpg.add_text("• Plugin-based architecture")
            dpg.add_text("• Database-agnostic design")
            dpg.add_text("• Event-driven communication")
            dpg.add_text("• Schema validation")
            dpg.add_separator()
            dpg.add_button(label="OK", callback=lambda: dpg.delete_item("about_dialog"))
    
    def exit_app(self):
        """Exit the application"""
        print("Exiting WorldForge...")
        
        # Cleanup
        if self.plugin_registry:
            self.plugin_registry.shutdown_all()
        
        if self.data_engine:
            self.data_engine.close()
        
        dpg.stop_dearpygui()
    
    def run(self):
        """Run the application"""
        try:
            print("Starting WorldForge...")
            self.setup_dpg()
            self.create_main_window()
            
            print("Setting up Dear PyGui...")
            dpg.setup_dearpygui()
            
            print("Showing viewport...")
            dpg.show_viewport()
            
            print("Setting primary window...")
            dpg.set_primary_window("main_window", True)
            
            print("Starting main loop...")
            self.running = True
            
            # Start the main event loop
            dpg.start_dearpygui()
            
        except Exception as e:
            print(f"Error running application: {e}")
        finally:
            print("Cleaning up...")
            dpg.destroy_context()
            print("Application closed")


def main():
    """Main entry point for the application"""
    try:
        # Create and run the application
        app = WorldForgeApp()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
