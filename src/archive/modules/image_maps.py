"""
Image Maps module for WorldForge
Interactive map canvas with pins, pan, zoom, and entity linking
"""
import dearpygui.dearpygui as dpg
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

from managers.map_manager import MapManager
from core.event_bus import event_bus, Events
from ui.theme import Theme
from ui.widgets import Widgets
from modules.base_module import BaseModule


class MapModule(BaseModule):
    """Interactive map canvas with pins and navigation"""
    
    module_name = "maps"
    window_title = "Map Viewer"
    default_width = 1200
    default_height = 800
    
    def __init__(self, app_context, map_manager: MapManager):
        super().__init__(app_context)
        self.map_manager = map_manager
        self.current_map_id = None
        self.canvas_tag = "image_maps_canvas"
        self.pins = []
        self.selected_pin = None
        
        # View state
        self.zoom = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.show_grid = False
        self.show_scale = True
        
        # Mouse state
        self.mouse_dragging = False
        self.drag_start_x = 0.0
        self.drag_start_y = 0.0
        self.pin_dragging = None
        
        # Canvas dimensions
        self.canvas_width = 800
        self.canvas_height = 600
        
        # Map image data
        self.map_texture = None
        self.map_width = 0
        self.map_height = 0
    
    def create_content(self):
        """Create the image maps UI"""
        # Menu bar
        with dpg.menu_bar(parent=self.window_tag):
            with dpg.menu(label="Map"):
                dpg.add_menu_item(label="Upload Map", callback=self.upload_map)
                dpg.add_menu_item(label="Add Pin", callback=self.start_pin_placement)
                dpg.add_separator()
                dpg.add_menu_item(label="Toggle Grid", callback=self.toggle_grid)
                dpg.add_menu_item(label="Reset View", callback=self.reset_view)
        
        # Main content area
        with dpg.group(horizontal=True, parent=self.window_tag):
            # Canvas area
            self.create_canvas()
            
            # Side panel
            self.create_side_panel()
    
    def subscribe_to_events(self):
        """Subscribe to map-related events"""
        self.safe_subscribe(Events.MAP_LOADED, self.on_map_loaded)
        self.safe_subscribe(Events.PIN_ADDED, self.on_pin_added)
        self.safe_subscribe(Events.PIN_UPDATED, self.on_pin_updated)
        self.safe_subscribe(Events.PIN_DELETED, self.on_pin_deleted)
        self.safe_subscribe(Events.WORLD_LOADED, self.on_world_loaded)
    
    def unsubscribe_from_events(self):
        """Clean up event subscriptions"""
        self.cleanup_subscriptions()
    
    def on_map_loaded(self, data):
        """Handle map loaded event"""
        map_id = data.get('map_id')
        if map_id:
            self.load_map(map_id)
    
    def on_pin_added(self, data):
        """Handle pin added event"""
        self.refresh_pins()
    
    def on_pin_updated(self, data):
        """Handle pin updated event"""
        self.refresh_pins()
    
    def on_pin_deleted(self, data):
        """Handle pin deleted event"""
        self.refresh_pins()
    
    def on_world_loaded(self, data):
        """Handle world loaded event"""
        self.refresh_map_list()
    
    def create_toolbar(self):
        """Create the map toolbar"""
        toolbar_buttons = [
            {'type': 'button', 'label': 'Upload Map', 'callback': self.upload_map},
            {'type': 'button', 'label': 'Add Pin', 'callback': self.show_add_pin_dialog},
            {'type': 'separator'},
            {'type': 'button', 'label': 'Grid', 'callback': self.toggle_grid},
            {'type': 'button', 'label': 'Scale', 'callback': self.toggle_scale},
            {'type': 'separator'},
            {'type': 'button', 'label': 'Zoom In', 'callback': self.zoom_in},
            {'type': 'button', 'label': 'Zoom Out', 'callback': self.zoom_out},
            {'type': 'button', 'label': 'Reset View', 'callback': self.reset_view},
            {'type': 'separator'},
            {'type': 'text', 'text': 'Zoom:'},
            {'type': 'input', 'hint': '100%', 'width': 60, 'callback': self.on_zoom_input}
        ]
        
        Widgets.create_toolbar("image_maps_toolbar", toolbar_buttons)
    
    def create_canvas(self):
        """Create the interactive canvas"""
        with dpg.child_window(tag="image_maps_canvas_container", width=700, height=600):
            # Canvas for drawing
            with dpg.drawlist(
                tag=self.canvas_tag,
                width=self.canvas_width,
                height=self.canvas_height,
                callback=self.on_canvas_click,
                callback_data="canvas"
            ):
                # Canvas will be populated with map and pins
                pass
    
    def create_side_panel(self):
        """Create the side panel for map metadata and controls"""
        with dpg.child_window(tag="image_maps_side_panel", width=280, height=600):
            # Map info
            dpg.add_text("Map Information", bullet=True)
            dpg.add_text(tag="map_name", default_value="No map loaded")
            dpg.add_text(tag="map_size", default_value="")
            dpg.add_text(tag="map_scale", default_value="")
            
            dpg.add_separator()
            
            # Map controls
            dpg.add_text("Map Controls", bullet=True)
            
            # Scale input
            dpg.add_input_text(
                tag="map_scale_input",
                label="Scale",
                hint="e.g., 1 inch = 10 miles",
                width=200
            )
            
            # Grid type
            dpg.add_combo(
                tag="grid_type_combo",
                label="Grid Type",
                items=["None", "Square", "Hex"],
                default_value="None",
                width=200
            )
            
            dpg.add_separator()
            
            # Pins section
            dpg.add_text("Pins", bullet=True)
            dpg.add_text(tag="pin_count", default_value="0 pins")
            
            # Pin list
            with dpg.child_window(tag="pins_list", width=260, height=200):
                dpg.add_text("No pins")
    
    def upload_map(self):
        """Upload a new map image"""
        def file_picker_callback(file_path):
            if file_path:
                self.load_map(file_path)
        
        dpg.add_file_dialog(
            directory_selector=False,
            callback=file_picker_callback,
            tag="upload_map_dialog"
        )
    
    def load_map(self, image_path: str):
        """Load a map image"""
        try:
            # Create map in manager
            map_name = Path(image_path).stem
            map_id = self.map_manager.create_map(
                name=map_name,
                image_path=image_path,
                scale_units="miles",
                grid_type="none"
            )
            
            if map_id:
                self.current_map_id = map_id
                self.load_map_data()
                self.update_ui()
            else:
                print("Failed to create map")
                
        except Exception as e:
            print(f"Error loading map: {e}")
    
    def load_map_data(self):
        """Load map data and pins"""
        if not self.current_map_id:
            return
        
        try:
            # Load map metadata
            metadata = self.map_manager.get_map_metadata(self.current_map_id)
            if metadata:
                self.map_width = metadata.get('width', 0)
                self.map_height = metadata.get('height', 0)
                
                # Load map image
                image_path = metadata['image_path']
                if os.path.exists(image_path):
                    # Load image texture (simplified - would need proper texture loading)
                    self.map_texture = image_path
                
                # Load pins
                self.pins = self.map_manager.get_map_pins(self.current_map_id)
                
                # Update UI
                self.update_ui()
                
        except Exception as e:
            print(f"Error loading map data: {e}")
    
    def update_ui(self):
        """Update the UI with current map data"""
        if not self.current_map_id:
            dpg.set_value("map_name", "No map loaded")
            dpg.set_value("map_size", "")
            dpg.set_value("map_scale", "")
            dpg.set_value("pin_count", "0 pins")
            return
        
        try:
            metadata = self.map_manager.get_map_metadata(self.current_map_id)
            if metadata:
                dpg.set_value("map_name", metadata.get('name', 'Unknown'))
                dpg.set_value("map_size", f"{metadata.get('width', 0)} x {metadata.get('height', 0)}")
                dpg.set_value("map_scale", f"Scale: {metadata.get('scale_units', 'Unknown')}")
                dpg.set_value("map_scale_input", metadata.get('scale_units', ''))
                dpg.set_value("grid_type_combo", metadata.get('grid_type', 'None'))
            
            # Update pin count
            pin_count = len(self.pins)
            dpg.set_value("pin_count", f"{pin_count} pins")
            
            # Update pins list
            self.update_pins_list()
            
        except Exception as e:
            print(f"Error updating UI: {e}")
    
    def update_pins_list(self):
        """Update the pins list in the side panel"""
        # Clear existing pins list
        dpg.delete_item("pins_list", children_only=True)
        
        with dpg.group(parent="pins_list"):
            if self.pins:
                for pin in self.pins:
                    pin_text = pin.get('label', f"Pin {pin['id']}")
                    if pin.get('entity_name'):
                        pin_text += f" ({pin['entity_name']})"
                    
                    dpg.add_button(
                        label=pin_text,
                        callback=lambda s, data, user_data: self.select_pin(user_data),
                        user_data=pin,
                        width=240
                    )
            else:
                dpg.add_text("No pins")
    
    def select_pin(self, pin_data):
        """Select a pin"""
        self.selected_pin = pin_data
        print(f"Selected pin: {pin_data}")
    
    def show_add_pin_dialog(self):
        """Show dialog to add a new pin"""
        if not self.current_map_id:
            print("No map loaded")
            return
        
        def add_pin_callback():
            x = dpg.get_value("add_pin_x")
            y = dpg.get_value("add_pin_y")
            label = dpg.get_value("add_pin_label")
            pin_type = dpg.get_value("add_pin_type")
            
            if x is not None and y is not None:
                self.add_pin(x, y, label, pin_type)
                dpg.delete_item("add_pin_modal")
        
        def cancel_callback():
            dpg.delete_item("add_pin_modal")
        
        def content_callback():
            dpg.add_text("Add Pin")
            dpg.add_input_float(tag="add_pin_x", label="X", default_value=0.0)
            dpg.add_input_float(tag="add_pin_y", label="Y", default_value=0.0)
            dpg.add_input_text(tag="add_pin_label", label="Label", hint="Pin label")
            dpg.add_combo(
                tag="add_pin_type",
                label="Type",
                items=["Character", "Location", "Event", "Custom"],
                default_value="Custom"
            )
        
        Widgets.create_modal(
            tag="add_pin_modal",
            title="Add Pin",
            content_callback=content_callback,
            on_ok=add_pin_callback,
            on_cancel=cancel_callback
        )
    
    def add_pin(self, x: float, y: float, label: str, pin_type: str):
        """Add a pin to the map"""
        try:
            # Get color for pin type
            color_map = {
                'Character': '#00FF00',
                'Location': '#0080FF',
                'Event': '#FF8000',
                'Custom': '#FFFF00'
            }
            color = color_map.get(pin_type, '#FF0000')
            
            # Add pin to database
            pin_id = self.map_manager.add_pin(
                map_id=self.current_map_id,
                x=x,
                y=y,
                color=color,
                icon_type=pin_type.lower(),
                label=label
            )
            
            if pin_id:
                # Reload pins
                self.pins = self.map_manager.get_map_pins(self.current_map_id)
                self.update_pins_list()
                print(f"Pin added: {pin_id}")
            else:
                print("Failed to add pin")
                
        except Exception as e:
            print(f"Error adding pin: {e}")
    
    def on_canvas_click(self, sender, data):
        """Handle canvas click events"""
        # This would handle mouse clicks for adding pins, selecting pins, etc.
        pass
    
    def toggle_grid(self):
        """Toggle grid display"""
        self.show_grid = not self.show_grid
        print(f"Grid: {'ON' if self.show_grid else 'OFF'}")
    
    def toggle_scale(self):
        """Toggle scale display"""
        self.show_scale = not self.show_scale
        print(f"Scale: {'ON' if self.show_scale else 'OFF'}")
    
    def zoom_in(self):
        """Zoom in"""
        self.zoom *= 1.2
        self.update_zoom_display()
    
    def zoom_out(self):
        """Zoom out"""
        self.zoom /= 1.2
        self.update_zoom_display()
    
    def reset_view(self):
        """Reset view to default"""
        self.zoom = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.update_zoom_display()
    
    def on_zoom_input(self, sender, data):
        """Handle zoom input"""
        try:
            zoom_value = float(data.replace('%', ''))
            if zoom_value > 0:
                self.zoom = zoom_value / 100.0
                self.update_zoom_display()
        except ValueError:
            pass
    
    def update_zoom_display(self):
        """Update zoom display"""
        zoom_percent = int(self.zoom * 100)
        dpg.set_value("zoom_input", f"{zoom_percent}%")
    
    def cleanup(self):
        """Cleanup resources"""
        if self.map_texture:
            # Cleanup texture resources
            pass
