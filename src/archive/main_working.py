#!/usr/bin/env python3
"""
Working WorldForge main application
Uses simplified dashboard to avoid UI issues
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
from modules.dashboard_simple import SimpleDashboard


class WorkingWorldForgeApp:
    """Working version of WorldForge application"""
    
    def __init__(self):
        self.current_world = None
        self.dashboard = None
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
    
    def create_main_window(self):
        """Create the main application window"""
        with dpg.window(
            tag="main_window",
            label="WorldForge - Desktop Worldbuilding Application",
            width=1200,
            height=800
        ):
            # Create menu bar
            self.create_menu_bar()
            
            # Create simplified dashboard
            self.dashboard = SimpleDashboard()
            self.dashboard.create_ui()
    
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
        print("New World clicked")
        dpg.add_text("New World functionality - coming soon!")
    
    def open_world(self):
        """Open an existing world"""
        print("Open World clicked")
        dpg.add_text("Open World functionality - coming soon!")
    
    def save_world(self):
        """Save the current world"""
        print("Save World clicked")
        if self.current_world:
            print("World saved successfully")
        else:
            print("No world loaded")
    
    def exit_app(self):
        """Exit the application"""
        self.cleanup()
        dpg.stop_dearpygui()
        sys.exit(0)
    
    def show_preferences(self):
        """Show preferences dialog"""
        print("Preferences not implemented yet")
    
    def show_dashboard(self):
        """Show dashboard module"""
        print("Dashboard already showing")
    
    def show_maps(self):
        """Show maps module"""
        print("Maps module not implemented yet")
    
    def show_characters(self):
        """Show characters module"""
        print("Characters module not implemented yet")
    
    def show_locations(self):
        """Show locations module"""
        print("Locations module not implemented yet")
    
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
        print("Tutorial not implemented yet")
    
    def cleanup(self):
        """Cleanup resources"""
        if self.current_world:
            self.current_world.close()
        
        if self.dashboard:
            self.dashboard.cleanup()
    
    def run(self):
        """Run the application"""
        try:
            print("Setting up Dear PyGui...")
            # Setup DPG
            self.setup_dpg()
            
            print("Creating main window...")
            # Create main window
            self.create_main_window()
            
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
    app = WorkingWorldForgeApp()
    app.run()


if __name__ == "__main__":
    main()
