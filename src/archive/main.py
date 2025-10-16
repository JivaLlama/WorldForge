"""
WorldForge Main Application
Entry point for the desktop worldbuilding application
"""
import dearpygui.dearpygui as dpg
import sys
import os
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from core.world import World
from core.event_bus import event_bus, Events
from ui.theme import Theme
from modules.dashboard import Dashboard
from modules.character_module import CharacterModule
from modules.image_maps import ImageMapsModule
from modules.location_module import LocationModule
from modules.timeline_module import TimelineModule
from modules.graph_view_module import GraphViewModule
from managers.character_manager import CharacterManager
from managers.map_manager import MapManager
from integration import IntegrationManager
from error_handling import error_handler


class WorldForgeApp:
    """Main application class for WorldForge"""
    
    def __init__(self):
        self.current_world = None
        self.dashboard = None
        self.character_module = None
        self.image_maps_module = None
        self.location_module = None
        self.timeline_module = None
        self.graph_view_module = None
        self.character_manager = None
        self.map_manager = None
        self.integration_manager = None
        self.running = False
    
    def setup_dpg(self):
        """Initialize Dear PyGui"""
        # Create DPG context
        dpg.create_context()
        
        # Setup viewport
        dpg.create_viewport(
            title="WorldForge - Desktop Worldbuilding Application",
            width=1200,
            height=800,
            resizable=True,
            vsync=True
        )
        
        # Setup DPG
        dpg.setup_dearpygui()
        
        # Apply theme
        theme_id = Theme.setup_theme()
        dpg.bind_theme(theme_id)
        
        # Setup font (optional)
        # dpg.bind_font(font_id)
    
    def create_main_window(self):
        """Create the main application window"""
        with dpg.window(
            tag="main_window",
            label="WorldForge - Desktop Worldbuilding Application",
            width=1200,
            height=800,
            no_close=False,
            no_collapse=False,
            no_move=False,
            no_resize=False
        ):
            # Create menu bar
            self.create_menu_bar()
            
            # Add some basic content first
            dpg.add_text("WorldForge - Desktop Worldbuilding Application", bullet=True)
            dpg.add_separator()
            
            # Create dashboard
            try:
                self.dashboard = Dashboard()
                self.dashboard.create_ui()
                print("✓ Dashboard created successfully")
            except Exception as e:
                print(f"✗ Dashboard creation failed: {e}")
                dpg.add_text("Dashboard creation failed - using fallback UI")
                dpg.add_text("Welcome to WorldForge!")
                dpg.add_text("Create or open a world to get started.")
            
            # Create modules (they will be initialized when world is loaded)
            try:
                self.character_module = CharacterModule(None)
                self.image_maps_module = ImageMapsModule(None)
                self.location_module = LocationModule()
                self.timeline_module = TimelineModule()
                self.graph_view_module = GraphViewModule()
                print("✓ Modules created successfully")
            except Exception as e:
                print(f"✗ Module creation failed: {e}")
                dpg.add_text("Some modules failed to load")
    
    def create_menu_bar(self):
        """Create the main menu bar"""
        with dpg.menu_bar():
            with dpg.menu(label="File"):
                dpg.add_menu_item(label="New World", callback=self.new_world)
                dpg.add_menu_item(label="Open World", callback=self.open_world)
                dpg.add_menu_item(label="Save World", callback=self.save_world)
                dpg.add_separator()
                dpg.add_menu_item(label="Exit", callback=self.exit_app)
            
            with dpg.menu(label="Edit"):
                dpg.add_menu_item(label="Preferences", callback=self.show_preferences)
            
            with dpg.menu(label="View"):
                dpg.add_menu_item(label="Dashboard", callback=self.show_dashboard)
                dpg.add_menu_item(label="Maps", callback=self.show_maps)
                dpg.add_menu_item(label="Characters", callback=self.show_characters)
                dpg.add_menu_item(label="Locations", callback=self.show_locations)
            
            with dpg.menu(label="Help"):
                dpg.add_menu_item(label="About", callback=self.show_about)
                dpg.add_menu_item(label="Tutorial", callback=self.show_tutorial)
    
    def new_world(self):
        """Create a new world"""
        if self.dashboard:
            self.dashboard.show_new_world_wizard()
    
    def open_world(self):
        """Open an existing world"""
        if self.dashboard:
            self.dashboard.show_open_world_dialog()
    
    def save_world(self):
        """Save the current world"""
        if self.current_world and self.current_world.is_loaded:
            if self.current_world.save():
                print("World saved successfully")
            else:
                print("Error saving world")
        else:
            print("No world loaded")
    
    def exit_app(self):
        """Exit the application"""
        self.cleanup()
        dpg.stop_dearpygui()
        sys.exit(0)
    
    def show_preferences(self):
        """Show preferences dialog"""
        # TODO: Implement preferences dialog
        print("Preferences not implemented yet")
    
    def show_dashboard(self):
        """Show dashboard module"""
        if self.dashboard:
            self.dashboard.show()
    
    def show_maps(self):
        """Show maps module"""
        if self.image_maps_module:
            self.image_maps_module.create_ui()
        else:
            print("Maps module not available")
    
    def show_characters(self):
        """Show characters module"""
        if self.character_module:
            self.character_module.create_ui()
        else:
            print("Characters module not available")
    
    def show_locations(self):
        """Show locations module"""
        if self.location_module:
            self.location_module.create_ui()
        else:
            print("Locations module not available")
    
    def show_about(self):
        """Show about dialog"""
        with dpg.window(label="About WorldForge", modal=True, width=400, height=300):
            dpg.add_text("WorldForge v1.0")
            dpg.add_text("Desktop Worldbuilding Application")
            dpg.add_separator()
            dpg.add_text("Built with Dear PyGui")
            dpg.add_text("Python 3.12+")
            dpg.add_separator()
            dpg.add_button(label="Close", callback=lambda: dpg.delete_item(dpg.last_item()))
    
    def show_tutorial(self):
        """Show tutorial dialog"""
        # TODO: Implement tutorial
        print("Tutorial not implemented yet")
    
    def load_world(self, world_path: str):
        """Load a world from path"""
        try:
            # Close current world if any
            if self.current_world:
                self.current_world.close()
            
            # Load new world
            self.current_world = World(world_path)
            if self.current_world.load():
                print(f"World loaded: {self.current_world.config.get('name', 'Unknown')}")
                
                # Initialize managers
                self.character_manager = CharacterManager(self.current_world.database, str(self.current_world.world_path))
                self.map_manager = MapManager(self.current_world.database, str(self.current_world.world_path))
                
                # Initialize integration manager
                self.integration_manager = IntegrationManager(self.character_manager, self.map_manager)
                
                # Update modules with managers
                if self.character_module:
                    self.character_module.character_manager = self.character_manager
                if self.image_maps_module:
                    self.image_maps_module.map_manager = self.map_manager
                
                # Set integration manager modules
                if self.integration_manager:
                    self.integration_manager.set_modules(self.character_module, self.image_maps_module)
                
                # Update dashboard
                if self.dashboard:
                    self.dashboard.set_world(self.current_world)
                
                return True
            else:
                print(f"Failed to load world: {world_path}")
                return False
                
        except Exception as e:
            error_handler.log_error(e, "Loading world", {"world_path": world_path})
            print(f"Error loading world: {e}")
            return False
    
    def create_world(self, world_path: str, name: str, config: dict = None):
        """Create a new world"""
        try:
            # Close current world if any
            if self.current_world:
                self.current_world.close()
            
            # Create new world
            self.current_world = World.create(world_path, name, config)
            print(f"World created: {name}")
            
            # Initialize managers
            self.character_manager = CharacterManager(self.current_world.database, str(self.current_world.world_path))
            self.map_manager = MapManager(self.current_world.database, str(self.current_world.world_path))
            
            # Initialize integration manager
            self.integration_manager = IntegrationManager(self.character_manager, self.map_manager)
            
            # Update modules with managers
            if self.character_module:
                self.character_module.character_manager = self.character_manager
            if self.image_maps_module:
                self.image_maps_module.map_manager = self.map_manager
            
            # Set integration manager modules
            if self.integration_manager:
                self.integration_manager.set_modules(self.character_module, self.image_maps_module)
            
            # Update dashboard
            if self.dashboard:
                self.dashboard.set_world(self.current_world)
            
            return True
            
        except Exception as e:
            error_handler.log_error(e, "Creating world", {"world_path": world_path, "name": name})
            print(f"Error creating world: {e}")
            return False
    
    def setup_event_handlers(self):
        """Setup event handlers for the application"""
        # World events
        event_bus.subscribe(Events.WORLD_LOADED, self._on_world_loaded)
        event_bus.subscribe(Events.WORLD_SAVED, self._on_world_saved)
        event_bus.subscribe(Events.WORLD_CREATED, self._on_world_created)
        event_bus.subscribe(Events.WORLD_CLOSED, self._on_world_closed)
    
    def _on_world_loaded(self, data):
        """Handle world loaded event"""
        world = data.get('world')
        name = data.get('name', 'Unknown')
        print(f"World loaded event: {name}")
    
    def _on_world_saved(self, data):
        """Handle world saved event"""
        world = data.get('world')
        print("World saved event")
    
    def _on_world_created(self, data):
        """Handle world created event"""
        world = data.get('world')
        name = data.get('name', 'Unknown')
        print(f"World created event: {name}")
    
    def _on_world_closed(self, data):
        """Handle world closed event"""
        world = data.get('world')
        print("World closed event")
    
    def cleanup(self):
        """Cleanup resources"""
        if self.current_world:
            self.current_world.close()
        
        if self.dashboard:
            self.dashboard.cleanup()
        
        if self.character_module:
            self.character_module.cleanup()
        
        if self.image_maps_module:
            self.image_maps_module.cleanup()
        
        if self.location_module:
            self.location_module.cleanup()
        
        if self.timeline_module:
            self.timeline_module.cleanup()
        
        if self.graph_view_module:
            self.graph_view_module.cleanup()
        
        if self.integration_manager:
            self.integration_manager.cleanup()
    
    def run(self):
        """Run the application"""
        try:
            print("Setting up Dear PyGui...")
            # Setup DPG
            self.setup_dpg()
            
            print("Creating main window...")
            # Create main window
            self.create_main_window()
            
            print("Setting up event handlers...")
            # Setup event handlers
            self.setup_event_handlers()
            
            print("Showing viewport...")
            # Show viewport
            dpg.show_viewport()
            
            print("Setting primary window...")
            # Set primary window
            dpg.set_primary_window("main_window", True)
            
            print("Starting main loop...")
            # Main loop
            self.running = True
            while dpg.is_dearpygui_running() and self.running:
                dpg.render_dearpygui_frame()
            
        except Exception as e:
            print(f"Error running application: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cleanup()
            dpg.destroy_context()


def main():
    """Main entry point"""
    app = WorldForgeApp()
    app.run()


if __name__ == "__main__":
    main()
