"""
Simplified Dashboard module for WorldForge
Basic interface without complex widgets
"""
import dearpygui.dearpygui as dpg
from typing import Optional
from core.world import World


class SimpleDashboard:
    """Simplified dashboard interface"""
    
    def __init__(self):
        self.world = None
        self.tag = "simple_dashboard"
    
    def create_ui(self):
        """Create the simplified dashboard UI"""
        with dpg.group(tag=self.tag):
            # Welcome message
            dpg.add_text("Welcome to WorldForge!", bullet=True)
            dpg.add_text("Desktop Worldbuilding Application")
            dpg.add_separator()
            
            # Toolbar
            with dpg.group(horizontal=True):
                dpg.add_button(label="New World", callback=self.new_world)
                dpg.add_button(label="Open World", callback=self.open_world)
                dpg.add_button(label="Save World", callback=self.save_world)
            
            dpg.add_separator()
            
            # Main content area
            with dpg.group(horizontal=True):
                # Sidebar
                with dpg.child_window(width=200, height=400):
                    dpg.add_text("Navigation", bullet=True)
                    dpg.add_button(label="Dashboard", width=180)
                    dpg.add_button(label="Maps", width=180)
                    dpg.add_button(label="Characters", width=180)
                    dpg.add_button(label="Locations", width=180)
                
                # Main content
                with dpg.child_window(width=800, height=400):
                    dpg.add_text("Main Content Area", bullet=True)
                    dpg.add_text("This is where the world content will be displayed.")
                    dpg.add_text("Create or open a world to get started.")
                    
                    # Quick actions
                    dpg.add_separator()
                    dpg.add_text("Quick Actions:", bullet=True)
                    dpg.add_button(label="Create New World", callback=self.create_new_world)
                    dpg.add_button(label="Open Existing World", callback=self.open_existing_world)
            
            # Status bar
            with dpg.group(horizontal=True):
                dpg.add_text("Ready")
                dpg.add_text("No world loaded")
                dpg.add_text("WorldForge v1.0")
    
    def new_world(self):
        """Create new world"""
        print("New World clicked")
        dpg.add_text("New World functionality - coming soon!")
    
    def open_world(self):
        """Open world"""
        print("Open World clicked")
        dpg.add_text("Open World functionality - coming soon!")
    
    def save_world(self):
        """Save world"""
        print("Save World clicked")
        if self.world:
            dpg.add_text("World saved!")
        else:
            dpg.add_text("No world loaded to save")
    
    def create_new_world(self):
        """Create new world from quick action"""
        print("Creating new world...")
        dpg.add_text("New world creation - coming soon!")
    
    def open_existing_world(self):
        """Open existing world from quick action"""
        print("Opening existing world...")
        dpg.add_text("World opening - coming soon!")
    
    def set_world(self, world: World):
        """Set the current world"""
        self.world = world
        if world:
            print(f"World set: {world.config.get('name', 'Unknown')}")
        else:
            print("World cleared")
    
    def cleanup(self):
        """Cleanup dashboard resources"""
        if self.world:
            self.world.close()
            self.world = None
