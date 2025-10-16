"""
WorldForge - Main Application
Desktop worldbuilding application with simplified frontend

🎓 COMPREHENSIVE LEARNING GUIDE FOR BEGINNERS 🎓
===============================================

This is the main application file that ties everything together. Here's how it works:

📁 PROJECT STRUCTURE:
====================
WorldForge/
├── src/
│   ├── main.py              ← YOU ARE HERE (the main app)
│   ├── core/                ← Core functionality (database, world, events)
│   ├── managers/            ← Business logic (characters, maps)
│   ├── modules/             ← UI modules (dashboard, maps, characters)
│   ├── ui/                  ← UI helpers (themes, widgets)
│   └── utils/               ← Utility functions (file handling, etc.)
├── templates/               ← Sample data files
└── requirements.txt        ← Dependencies

🏗️ APPLICATION ARCHITECTURE:
============================
1. CLASS-BASED DESIGN:
   - WorldForgeApp class holds all application state
   - Methods organize functionality (create_main_window, set_view, etc.)
   - Better than functions because it keeps related data together

2. DEAR PYGUI PATTERN (MUST FOLLOW THIS ORDER):
   - dpg.create_context() - Initialize GUI system
   - dpg.create_viewport() - Create main window
   - dpg.setup_dearpygui() - Prepare for display
   - dpg.show_viewport() - Make window visible
   - dpg.start_dearpygui() - Start main event loop
   - dpg.destroy_context() - Cleanup when done

3. EVENT-DRIVEN PROGRAMMING:
   - User clicks button → callback method runs
   - set_view() switches between different screens
   - Each view has its own create_*_content() method

🔧 WHERE TO ADD NEW FEATURES:
============================
- NEW BUTTONS: Add to create_main_window() method (around line 190)
- NEW VIEWS: Add new create_*_content() methods and update set_view()
- NEW DIALOGS: Create new show_*_dialog() methods
- NEW FUNCTIONALITY: Add methods to the WorldForgeApp class
- NEW DATA: Modify the managers (CharacterManager, MapManager)

🎯 KEY LEARNING CONCEPTS:
=========================
- Classes: Blueprints for creating objects (like a recipe)
- Methods: Functions that belong to a class
- Callbacks: Functions that run when buttons are clicked
- Event Loop: The main loop that handles user input
- State Management: Keeping track of what's currently selected/loaded
- Error Handling: try/except blocks for robust applications

🚀 HOW TO RUN THE APP:
=====================
- Command line: python src/main.py
- IDE: Right-click and "Run"
- Launcher: ./run_worldforge.sh

💡 NEXT STEPS FOR LEARNING:
==========================
1. Try adding a new button to the main window
2. Create a new view (like "Settings" or "Help")
3. Add a new dialog for user input
4. Experiment with different Dear PyGui widgets
5. Look at the other files in the project to understand the full architecture
"""
import dearpygui.dearpygui as dpg
import sys
import os
from pathlib import Path

# Set environment variables for maximum compatibility
# These fix display issues on Linux systems - you can ignore these for now
os.environ['MESA_GL_VERSION_OVERRIDE'] = '3.3'
os.environ['MESA_GLSL_VERSION_OVERRIDE'] = '330'
os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'
os.environ['PYTHONUNBUFFERED'] = '1'

# Add src to path for imports - this tells Python where to find our custom modules
sys.path.insert(0, str(Path(__file__).parent))

# Import backend modules - these are the files WE created in this project
from core.world import World                    # Manages world projects (create, load, save)
from core.database import Database              # Handles database operations
from managers.character_manager import CharacterManager  # Handles character data
from managers.map_manager import MapManager      # Handles map data and pins
from core.event_bus import event_bus, Events    # Communication between parts of the app


class WorldForgeApp:
    """
    Main application class for WorldForge
    
    LEARNING NOTES:
    ===============
    This is the main class that controls our entire application. Think of it as the
    "brain" that coordinates everything else.
    
    CLASS-BASED DESIGN:
    - A class is like a blueprint for creating objects
    - It contains both data (variables) and behavior (methods/functions)
    - All related functionality is grouped together in one place
    
    APPLICATION STATE:
    - current_world: The currently loaded world project
    - database: Connection to the world's database
    - managers: Dictionary of manager instances for different data types
    - open_modules: Dictionary tracking currently open module windows
    
    MODULAR ARCHITECTURE:
    - Each module is an independent window that can be launched/closed
    - Main app serves as container and file handler
    - Event bus manages communication between modules
    - Modules share world context but maintain independent UI state
    """
    
    def __init__(self):
        """
        Initialize the application
        
        LEARNING NOTES:
        ===============
        This method runs automatically when we create a new WorldForgeApp instance.
        It sets up all the initial state (variables) that our app needs.
        
        APPLICATION STATE:
        - current_world: Which world project is currently loaded (None = no world)
        - database: Connection to our SQLite database
        - character_manager: Handles all character-related operations
        - map_manager: Handles all map-related operations
        - current_view: Which screen/tab is currently shown
        - selected_*: Which items are currently selected in the UI
        """
        # Application state - these are like "memory" for our app
        self.current_world = None          # No world loaded initially
        self.database = None              # No database connection yet
        self.managers = {}                 # Store manager instances
        self.open_modules = {}             # Track open module windows
        self.running = False               # App not running initially
    
    def setup_dpg(self):
        """Initialize Dear PyGui"""
        print("Setting up Dear PyGui...")
        dpg.create_context()
        
        # Create viewport (the main window)
        dpg.create_viewport(
            title="WorldForge - Desktop Worldbuilding Application",
            width=400,
            height=600,
            resizable=True
        )
        
        # Apply theme
        from ui.theme import Theme
        Theme.setup_theme()
        
        print("✓ Dear PyGui setup complete")
    
    def create_main_window(self):
        """
        Create the main application window with modular architecture
        
        LEARNING NOTES:
        ===============
        This redesigned layout uses a modular window-based architecture:
        
        MODULAR ARCHITECTURE:
        - Main window serves as container and file handler
        - Menu bar provides world and app-level functions
        - Sidebar provides quick access to module launchers
        - Each module runs as independent floating window
        - Event bus manages cross-module communication
        
        DEAR PYGUI ADVANCED FEATURES:
        - dpg.menu_bar(): Creates standard application menu bar
        - dpg.menu(): Creates dropdown menus
        - dpg.menu_item(): Individual menu items
        - dpg.child_window(): Creates resizable panels
        - dpg.group(): Groups related UI elements
        
        WHERE TO ADD NEW FEATURES:
        - New menu items: Add to appropriate menu (File/Modules)
        - New modules: Add to module factory and sidebar
        - New functionality: Add methods to WorldForgeApp class
        """
        # Create the main window container
        with dpg.window(label="WorldForge", tag="main_window", width=400, height=600):
            
            # Menu bar with world/app functions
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
                    dpg.add_menu_item(label="Maps", callback=lambda: self.launch_module("maps"))
                    dpg.add_menu_item(label="Characters", callback=lambda: self.launch_module("characters"))
                    dpg.add_menu_item(label="Locations", callback=lambda: self.launch_module("locations"))
                    dpg.add_menu_item(label="Timeline", callback=lambda: self.launch_module("timeline"))
                    dpg.add_separator()
                    dpg.add_menu_item(label="DPG Demo", callback=self.launch_dpg_demo)
                
                # Help menu
                with dpg.menu(label="Help"):
                    dpg.add_menu_item(label="About", callback=self.show_about)
            
            # Toggleable sidebar with module launchers
            with dpg.child_window(tag="sidebar", width=-1, height=-1, border=True):
                dpg.add_text("WorldForge Modules")
                dpg.add_separator()
                
                # Current world info
                dpg.add_text("Current World:", color=(200, 200, 200))
                dpg.add_text("None", tag="current_world_text", color=(150, 150, 150))
                dpg.add_separator()
                
                # Module launchers
                dpg.add_text("Available Modules:")
                dpg.add_button(label="🗺️ Maps", callback=lambda: self.launch_module("maps"), width=-1)
                dpg.add_button(label="👤 Characters", callback=lambda: self.launch_module("characters"), width=-1)
                dpg.add_button(label="📍 Locations", callback=lambda: self.launch_module("locations"), width=-1)
                dpg.add_button(label="📅 Timeline", callback=lambda: self.launch_module("timeline"), width=-1)
                dpg.add_separator()
                
                # Quick actions
                dpg.add_text("Quick Actions:")
                dpg.add_button(label="New Character", callback=self.quick_new_character, width=-1)
                dpg.add_button(label="Upload Map", callback=self.quick_upload_map, width=-1)
                dpg.add_separator()
                
                # Status
                dpg.add_text("Status: Ready", tag="status_text")
    
    def launch_module(self, module_name: str):
        """
        Launch a module window if not already open
        
        LEARNING NOTES:
        ===============
        This method manages the lifecycle of module windows:
        - Checks if module is already open (focus existing window)
        - Creates new module instance if not open
        - Registers module in open_modules dictionary
        - Subscribes to module close events
        
        MODULE LIFECYCLE:
        - Each module is an independent window
        - Main app tracks open modules
        - Event bus handles module communication
        - Modules can be launched multiple times (focus existing)
        """
        if module_name in self.open_modules:
            # Focus existing window
            self.open_modules[module_name].focus_window()
            print(f"Focused existing {module_name} module")
            return
        
        # Create module instance and register
        try:
            module = self.create_module_instance(module_name)
            if module:
                self.open_modules[module_name] = module
                module.create_window()
                print(f"Launched {module_name} module")
            else:
                print(f"Could not create {module_name} module - no world loaded")
        except Exception as e:
            print(f"Error launching {module_name} module: {e}")
    
    def create_module_instance(self, module_name: str):
        """
        Factory method to create module instances
        
        LEARNING NOTES:
        ===============
        This is a factory pattern - creates objects based on type name.
        Each module gets the app context and relevant manager instances.
        
        MODULE DEPENDENCIES:
        - All modules need app context for shared resources
        - Each module needs its specific manager (character_manager, map_manager, etc.)
        - Modules are created only when a world is loaded
        """
        if not self.current_world:
            return None
            
        try:
            if module_name == "characters":
                from modules.character_module import CharacterModule
                return CharacterModule(self, self.managers.get('character_manager'))
            
            elif module_name == "maps":
                from modules.image_maps import MapModule
                return MapModule(self, self.managers.get('map_manager'))
            
            elif module_name == "locations":
                from modules.location_module import LocationModule
                return LocationModule(self, self.managers.get('location_manager'))
            
            elif module_name == "timeline":
                from modules.timeline_module import TimelineModule
                return TimelineModule(self, self.managers.get('timeline_manager'))
            
            else:
                print(f"Unknown module: {module_name}")
                return None
                
        except ImportError as e:
            print(f"Could not import {module_name} module: {e}")
            return None
    
    def on_module_closed(self, data):
        """Handle module window closure"""
        module_name = data.get('module_name')
        if module_name in self.open_modules:
            del self.open_modules[module_name]
            print(f"Closed {module_name} module")
    
    def quick_new_character(self):
        """Quick action to create new character"""
        if "characters" not in self.open_modules:
            self.launch_module("characters")
        # TODO: Add direct character creation dialog
    
    def quick_upload_map(self):
        """Quick action to upload map"""
        if "maps" not in self.open_modules:
            self.launch_module("maps")
        # TODO: Add direct map upload dialog
    
    def show_about(self):
        """Show about dialog"""
        with dpg.window(label="About WorldForge", modal=True, width=400, height=300):
            dpg.add_text("WorldForge - Desktop Worldbuilding Application")
            dpg.add_separator()
            dpg.add_text("Version 1.0")
            dpg.add_text("A modular worldbuilding tool for writers,")
            dpg.add_text("RPG game masters, and creative professionals.")
            dpg.add_separator()
            dpg.add_text("Features:")
            dpg.add_text("• Independent Module Windows")
            dpg.add_text("• Interactive Maps with Pins")
            dpg.add_text("• Character Management")
            dpg.add_text("• Event-Driven Communication")
            dpg.add_separator()
            dpg.add_button(label="OK", callback=lambda: dpg.delete_item("about_dialog"))
    
    def show_new_world_dialog(self):
        """Show new world creation dialog"""
        with dpg.window(label="New World", modal=True, tag="new_world_dialog", width=400, height=300):
            dpg.add_text("Create a new world")
            dpg.add_separator()
            
            dpg.add_text("World Name:")
            dpg.add_input_text(tag="world_name_input", hint="Enter world name")
            
            dpg.add_text("World Path:")
            dpg.add_input_text(tag="world_path_input", hint="Enter world directory path")
            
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
            dpg.add_input_text(tag="world_path_input", hint="Enter world directory path")
            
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
            self.database = world.database
            
            # Initialize managers
            self.managers = {
                'character_manager': CharacterManager(self.database, world_path),
                'map_manager': MapManager(self.database, world_path),
            }
            
            # Update UI
            dpg.set_value("status_text", f"Status: World '{world_name}' loaded")
            dpg.set_value("current_world_text", world_name)
            dpg.delete_item("new_world_dialog")
            
            # Publish world loaded event
            event_bus.publish(Events.WORLD_LOADED, world=self.current_world)
            
            print(f"Created new world: {world_name} at {world_path}")
            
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
            world.load()
            self.current_world = world
            self.database = world.database
            
            # Initialize managers
            self.managers = {
                'character_manager': CharacterManager(self.database, world_path),
                'map_manager': MapManager(self.database, world_path),
            }
            
            # Update UI
            dpg.set_value("status_text", f"Status: World '{world.config.get('name', 'Unknown')}' loaded")
            dpg.set_value("current_world_text", world.config.get('name', 'Unknown'))
            dpg.delete_item("open_world_dialog")
            
            # Publish world loaded event
            event_bus.publish(Events.WORLD_LOADED, world=self.current_world)
            
            print(f"Opened world at {world_path}")
            
        except Exception as e:
            print(f"Error opening world: {e}")
    
    def save_world(self):
        """Save current world"""
        if self.current_world:
            try:
                self.current_world.save()
                dpg.set_value("status_text", f"Status: World saved")
                print("World saved successfully")
            except Exception as e:
                print(f"Error saving world: {e}")
        else:
            print("No world loaded to save")
    
    def exit_app(self):
        """Exit the application"""
        print("Exiting WorldForge...")
        dpg.stop_dearpygui()
    
    def launch_dpg_demo(self):
        """
        Launch the Dear PyGui demo for prototyping and exploration
        
        LEARNING NOTES:
        ===============
        This method launches the DPG demo in a separate process. This is useful for:
        - Exploring all available UI components
        - Testing new layouts and designs
        - Learning about advanced DPG features
        - Prototyping new features before implementing them
        
        The demo shows examples of:
        - All widget types (buttons, inputs, sliders, etc.)
        - Layout systems (groups, child windows, splitters)
        - Advanced features (node editor, plots, 3D viewport)
        - Styling and theming options
        - Interaction patterns (callbacks, drag & drop)
        """
        import subprocess
        import sys
        import os
        
        print("Launching Dear PyGui Demo...")
        print("This will open a separate window with all DPG components and examples.")
        print("Use this to explore capabilities and prototype new features.")
        
        try:
            # Get the path to our demo script
            demo_script = os.path.join(os.path.dirname(__file__), "dpg_demo.py")
            
            # Launch the demo in a separate process
            subprocess.Popen([sys.executable, demo_script])
            print("✓ DPG Demo launched successfully")
            
        except Exception as e:
            print(f"Error launching DPG demo: {e}")
            print("You can also run it manually: python3 src/dpg_demo.py")
    
    def run(self):
        """
        Run the application
        
        LEARNING NOTES:
        ===============
        This is the MAIN METHOD that starts our application. It follows the standard
        Dear PyGui pattern and includes proper error handling.
        
        APPLICATION LIFECYCLE:
        1. setup_dpg() - Initialize the GUI system
        2. dpg.setup_dearpygui() - Prepare for display
        3. dpg.show_viewport() - Make window visible
        4. dpg.start_dearpygui() - Start the main event loop
        5. dpg.destroy_context() - Clean up when done
        
        EVENT LOOP:
        - dpg.start_dearpygui() handles all user input automatically
        - Callbacks are called when buttons are clicked, etc.
        - The loop continues until dpg.stop_dearpygui() is called
        
        ERROR HANDLING:
        - try/except blocks catch and handle errors gracefully
        - print() statements provide debugging information
        - The app continues running even if individual operations fail
        """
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
            
            # Subscribe to module close events
            event_bus.subscribe(Events.MODULE_CLOSED, self.on_module_closed)
            
            # Start the main event loop
            dpg.start_dearpygui()
            
        except Exception as e:
            print(f"Error running application: {e}")
        finally:
            print("Cleaning up...")
            dpg.destroy_context()
            print("Application closed")


def main():
    """
    Main entry point for the application
    
    LEARNING NOTES:
    ===============
    This is the entry point that gets called when you run the script.
    It creates an instance of our WorldForgeApp class and runs it.
    
    APPLICATION STARTUP:
    1. Create WorldForgeApp instance
    2. Call run() method to start the application
    3. Handle any startup errors gracefully
    
    WHY THIS PATTERN:
    - Separates the main logic from the class definition
    - Allows for easy testing and debugging
    - Follows Python best practices for application structure
    """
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
    """
    This block runs only when the script is executed directly
    (not when imported as a module)
    
    LEARNING NOTES:
    ===============
    This is a Python idiom that ensures the main() function only runs
    when the script is executed directly, not when imported.
    
    USAGE:
    - Command line: python src/main.py
    - IDE: Right-click and "Run"
    - Launcher: ./run_worldforge.sh
    """
    main()