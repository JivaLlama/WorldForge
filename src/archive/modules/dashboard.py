"""
Dashboard module for WorldForge
Main interface showing world overview, maps, and navigation
"""
import dearpygui.dearpygui as dpg
import os
from pathlib import Path
from typing import Optional, List, Dict

from core.world import World
from core.event_bus import event_bus, Events
from ui.widgets import Widgets
from ui.theme import Theme


class Dashboard:
    """Main dashboard interface"""
    
    def __init__(self):
        self.world = None
        self.maps_data = []
        self.search_results = []
        self.tag = "dashboard"
    
    def create_ui(self):
        """Create the dashboard UI"""
        # Toolbar
        self.create_toolbar()
        
        # Main content area
        with dpg.group(horizontal=True):
            # Sidebar
            self.create_sidebar()
            
            # Main content
            self.create_main_content()
        
        # Status bar
        self.create_status_bar()
    
    def create_toolbar(self):
        """Create the main toolbar"""
        toolbar_buttons = [
            {'type': 'button', 'label': 'New World', 'callback': self.show_new_world_wizard},
            {'type': 'button', 'label': 'Open World', 'callback': self.show_open_world_dialog},
            {'type': 'button', 'label': 'Save World', 'callback': self.save_world},
            {'type': 'separator'},
            {'type': 'text', 'text': 'Search:'},
            {'type': 'input', 'hint': 'Search entities...', 'width': 200, 'callback': self.on_search},
            {'type': 'button', 'label': 'Clear', 'callback': self.clear_search}
        ]
        
        Widgets.create_toolbar(self.tag + "_toolbar", toolbar_buttons)
    
    def create_sidebar(self):
        """Create the navigation sidebar"""
        with dpg.child_window(tag=self.tag + "_sidebar", width=200, height=600):
            dpg.add_text("Navigation", bullet=True)
            
            # Module navigation
            with dpg.group():
                dpg.add_button(
                    label="Dashboard",
                    width=180,
                    callback=self.show_dashboard
                )
                dpg.add_button(
                    label="Maps",
                    width=180,
                    callback=self.show_maps
                )
                dpg.add_button(
                    label="Characters",
                    width=180,
                    callback=self.show_characters
                )
                dpg.add_button(
                    label="Locations",
                    width=180,
                    callback=self.show_locations,
                    enabled=False  # Not implemented yet
                )
                dpg.add_button(
                    label="Timeline",
                    width=180,
                    callback=self.show_timeline,
                    enabled=False  # Not implemented yet
                )
                dpg.add_button(
                    label="Graph View",
                    width=180,
                    callback=self.show_graph_view,
                    enabled=False  # Not implemented yet
                )
            
            dpg.add_separator()
            
            # World info
            with dpg.group():
                dpg.add_text("World Info")
                dpg.add_text(tag=self.tag + "_world_name", default_value="No world loaded")
                dpg.add_text(tag=self.tag + "_world_path", default_value="")
    
    def create_main_content(self):
        """Create the main content area"""
        with dpg.child_window(tag=self.tag + "_main", width=800, height=600):
            # Welcome message or world content
            with dpg.group(tag=self.tag + "_content"):
                self.show_welcome_message()
    
    def create_status_bar(self):
        """Create the status bar"""
        status_items = [
            {'type': 'text', 'text': 'Ready'},
            {'type': 'text', 'text': 'No world loaded'},
            {'type': 'text', 'text': 'WorldForge v1.0'}
        ]
        
        Widgets.create_status_bar(self.tag + "_status", status_items)
    
    def show_welcome_message(self):
        """Show welcome message when no world is loaded"""
        dpg.add_text("Welcome to WorldForge!", bullet=True)
        dpg.add_text("Create or open a world to get started.")
        dpg.add_separator()
        
        with dpg.group(horizontal=True):
            dpg.add_button(
                label="Create New World",
                callback=self.show_new_world_wizard,
                width=150
            )
            dpg.add_button(
                label="Open Existing World",
                callback=self.show_open_world_dialog,
                width=150
            )
    
    def show_world_overview(self):
        """Show world overview with maps and stats"""
        # Clear content
        dpg.delete_item(self.tag + "_content", children_only=True)
        
        with dpg.group(parent=self.tag + "_content"):
            dpg.add_text("World Overview", bullet=True)
            
            # World stats
            if self.world:
                dpg.add_text(f"Name: {self.world.config.get('name', 'Unknown')}")
                dpg.add_text(f"Type: {self.world.config.get('time_period', 'Unknown')}")
                dpg.add_text(f"Calendar: {self.world.config.get('calendar_type', 'Unknown')}")
            
            dpg.add_separator()
            
            # Maps section
            dpg.add_text("Maps", bullet=True)
            self.create_maps_grid()
    
    def create_maps_grid(self):
        """Create a grid showing all maps in the world"""
        if not self.world:
            dpg.add_text("No world loaded")
            return
        
        # Get maps data
        self.maps_data = self.world.get_all_maps()
        
        if not self.maps_data:
            dpg.add_text("No maps found. Upload a map to get started.")
            return
        
        # Create table for maps
        columns = [
            {'label': 'Name', 'width_fixed': False},
            {'label': 'Modified', 'width_fixed': False},
            {'label': 'Actions', 'width_fixed': False}
        ]
        
        # Prepare data for table
        table_data = []
        for map_info in self.maps_data:
            table_data.append({
                'name': map_info['name'],
                'modified': map_info['modified'][:10],  # Just date
                'actions': 'Open | Delete'
            })
        
        # Create table
        Widgets.create_entity_table(
            tag=self.tag + "_maps_table",
            columns=columns,
            data=table_data,
            on_select_callback=self.on_map_selected
        )
    
    def show_new_world_wizard(self):
        """Show new world creation wizard"""
        def create_world_callback():
            name = dpg.get_value("new_world_name")
            path = dpg.get_value("new_world_path")
            
            if name and path:
                # Create world
                success = self.create_world(path, name)
                if success:
                    dpg.delete_item("new_world_modal")
                    self.show_world_overview()
                else:
                    dpg.set_value("new_world_error", "Failed to create world")
            else:
                dpg.set_value("new_world_error", "Please fill in all fields")
        
        def cancel_callback():
            dpg.delete_item("new_world_modal")
        
        def content_callback():
            dpg.add_text("Create New World")
            dpg.add_input_text(
                tag="new_world_name",
                label="World Name",
                hint="Enter world name",
                width=300
            )
            dpg.add_input_text(
                tag="new_world_path",
                label="World Path",
                hint="Enter directory path",
                width=300
            )
            dpg.add_button(
                label="Browse",
                callback=self.browse_world_path,
                width=100
            )
            dpg.add_text(tag="new_world_error", default_value="")
        
        Widgets.create_modal(
            tag="new_world_modal",
            title="New World",
            content_callback=content_callback,
            on_ok=create_world_callback,
            on_cancel=cancel_callback
        )
    
    def show_open_world_dialog(self):
        """Show open world dialog"""
        def file_picker_callback(file_path):
            if file_path:
                self.load_world(file_path)
        
        dpg.add_file_dialog(
            directory_selector=True,
            callback=file_picker_callback,
            tag="open_world_dialog"
        )
    
    def browse_world_path(self):
        """Browse for world directory"""
        def file_picker_callback(file_path):
            if file_path:
                dpg.set_value("new_world_path", file_path)
        
        dpg.add_file_dialog(
            directory_selector=True,
            callback=file_picker_callback,
            tag="browse_world_path_dialog"
        )
    
    def on_search(self, sender, data):
        """Handle search input"""
        query = data
        if query and self.world and self.world.database:
            # Search entities
            results = self.world.database.search_entities(query)
            self.search_results = results
            
            # Show search results
            self.show_search_results()
        else:
            self.clear_search()
    
    def show_search_results(self):
        """Show search results"""
        # Clear content
        dpg.delete_item(self.tag + "_content", children_only=True)
        
        with dpg.group(parent=self.tag + "_content"):
            dpg.add_text(f"Search Results ({len(self.search_results)} found)", bullet=True)
            
            if self.search_results:
                # Create results table
                columns = [
                    {'label': 'Type', 'width_fixed': False},
                    {'label': 'Name', 'width_fixed': False},
                    {'label': 'Actions', 'width_fixed': False}
                ]
                
                table_data = []
                for result in self.search_results:
                    table_data.append({
                        'type': result['type'],
                        'name': result['name'],
                        'actions': 'Open'
                    })
                
                Widgets.create_entity_table(
                    tag=self.tag + "_search_table",
                    columns=columns,
                    data=table_data,
                    on_select_callback=self.on_search_result_selected
                )
            else:
                dpg.add_text("No results found")
    
    def clear_search(self):
        """Clear search and show world overview"""
        dpg.set_value(self.tag + "_search_input", "")
        self.search_results = []
        if self.world:
            self.show_world_overview()
        else:
            self.show_welcome_message()
    
    def on_map_selected(self, data, user_data):
        """Handle map selection"""
        # TODO: Open map in image maps module
        print(f"Map selected: {user_data}")
    
    def on_search_result_selected(self, data, user_data):
        """Handle search result selection"""
        # TODO: Open entity in appropriate module
        print(f"Search result selected: {user_data}")
    
    def set_world(self, world: World):
        """Set the current world"""
        self.world = world
        if world:
            dpg.set_value(self.tag + "_world_name", world.config.get('name', 'Unknown'))
            dpg.set_value(self.tag + "_world_path", str(world.world_path))
            self.show_world_overview()
        else:
            dpg.set_value(self.tag + "_world_name", "No world loaded")
            dpg.set_value(self.tag + "_world_path", "")
            self.show_welcome_message()
    
    def load_world(self, world_path: str):
        """Load a world from path"""
        try:
            world = World(world_path)
            if world.load():
                self.set_world(world)
                return True
            else:
                print(f"Failed to load world: {world_path}")
                return False
        except Exception as e:
            print(f"Error loading world: {e}")
            return False
    
    def create_world(self, world_path: str, name: str):
        """Create a new world"""
        try:
            world = World.create(world_path, name)
            self.set_world(world)
            return True
        except Exception as e:
            print(f"Error creating world: {e}")
            return False
    
    def save_world(self):
        """Save the current world"""
        if self.world and self.world.is_loaded:
            if self.world.save():
                print("World saved successfully")
            else:
                print("Error saving world")
        else:
            print("No world loaded")
    
    def show_dashboard(self):
        """Show dashboard module"""
        # Already showing dashboard
        pass
    
    def show_maps(self):
        """Show maps module"""
        # TODO: Implement maps module
        print("Maps module not implemented yet")
    
    def show_characters(self):
        """Show characters module"""
        # TODO: Implement characters module
        print("Characters module not implemented yet")
    
    def show_locations(self):
        """Show locations module"""
        # TODO: Implement locations module
        print("Locations module not implemented yet")
    
    def show_timeline(self):
        """Show timeline module"""
        # TODO: Implement timeline module
        print("Timeline module not implemented yet")
    
    def show_graph_view(self):
        """Show graph view module"""
        # TODO: Implement graph view module
        print("Graph view module not implemented yet")
    
    def cleanup(self):
        """Cleanup dashboard resources"""
        if self.world:
            self.world.close()
            self.world = None
