"""
Map Manager for WorldForge
Handles map metadata, pins, and coordinate transformations
"""
import os
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from PIL import Image

from core.database import Database
from core.event_bus import event_bus, Events
from utils.file_handler import FileHandler


class MapManager:
    """Manages maps, pins, and coordinate transformations"""
    
    def __init__(self, database: Database, world_path: str):
        self.database = database
        self.world_path = Path(world_path)
        self.maps_path = self.world_path / "assets" / "maps"
        self.current_map = None
        self.map_metadata = {}
    
    def create_map(self, name: str, image_path: str, scale_units: str = "miles",
                  grid_type: str = "none") -> str:
        """Create a new map"""
        try:
            # Copy image to maps directory
            dest_path = self.maps_path / Path(image_path).name
            success = FileHandler.process_image(image_path, str(dest_path))
            
            if not success:
                return None
            
            # Get image info
            image_info = FileHandler.get_image_info(str(dest_path))
            if not image_info:
                return None
            
            # Create map metadata
            map_id = str(dest_path.stem)
            metadata = {
                'name': name,
                'image_path': str(dest_path),
                'scale_units': scale_units,
                'grid_type': grid_type,
                'width': image_info['width'],
                'height': image_info['height'],
                'created_at': FileHandler._get_timestamp()
            }
            
            # Store metadata
            self.map_metadata[map_id] = metadata
            self._save_map_metadata(map_id)
            
            # Publish event
            event_bus.publish(Events.MAP_LOADED, map_id=map_id, metadata=metadata)
            
            return map_id
            
        except Exception as e:
            print(f"Error creating map: {e}")
            return None
    
    def load_map(self, map_id: str) -> bool:
        """Load a map by ID"""
        try:
            # Load metadata
            metadata_path = self.maps_path / f"{map_id}_metadata.json"
            if metadata_path.exists():
                with open(metadata_path, 'r') as f:
                    self.map_metadata[map_id] = json.load(f)
            else:
                print(f"Map metadata not found: {map_id}")
                return False
            
            self.current_map = map_id
            return True
            
        except Exception as e:
            print(f"Error loading map: {e}")
            return False
    
    def get_map_metadata(self, map_id: str) -> Optional[Dict]:
        """Get map metadata"""
        return self.map_metadata.get(map_id)
    
    def update_map_metadata(self, map_id: str, updates: Dict) -> bool:
        """Update map metadata"""
        try:
            if map_id in self.map_metadata:
                self.map_metadata[map_id].update(updates)
                self.map_metadata[map_id]['modified_at'] = FileHandler._get_timestamp()
                self._save_map_metadata(map_id)
                return True
            return False
        except Exception as e:
            print(f"Error updating map metadata: {e}")
            return False
    
    def delete_map(self, map_id: str) -> bool:
        """Delete a map and all its pins"""
        try:
            # Delete all pins for this map
            pins = self.database.get_map_pins(map_id)
            for pin in pins:
                self.database.delete_map_pin(pin['id'])
            
            # Delete image file
            if map_id in self.map_metadata:
                image_path = self.map_metadata[map_id]['image_path']
                if os.path.exists(image_path):
                    os.remove(image_path)
                
                # Delete metadata file
                metadata_path = self.maps_path / f"{map_id}_metadata.json"
                if metadata_path.exists():
                    os.remove(metadata_path)
                
                # Remove from memory
                del self.map_metadata[map_id]
            
            return True
            
        except Exception as e:
            print(f"Error deleting map: {e}")
            return False
    
    def get_all_maps(self) -> List[Dict]:
        """Get all maps in the world"""
        maps = []
        for metadata_file in self.maps_path.glob("*_metadata.json"):
            map_id = metadata_file.stem.replace("_metadata", "")
            try:
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                maps.append({
                    'id': map_id,
                    'name': metadata.get('name', map_id),
                    'path': metadata.get('image_path', ''),
                    'modified': metadata.get('modified_at', ''),
                    'metadata': metadata
                })
            except Exception as e:
                print(f"Error loading map metadata {metadata_file}: {e}")
        
        return sorted(maps, key=lambda x: x['name'])
    
    def add_pin(self, map_id: str, x: float, y: float, entity_uuid: Optional[str] = None,
               color: str = "#FF0000", icon_type: str = "circle", label: str = "",
               metadata: Optional[Dict] = None) -> Optional[int]:
        """Add a pin to a map"""
        try:
            # Use database transaction for atomicity
            self.database.begin_transaction()
            
            pin_id = self.database.create_map_pin(
                map_id=map_id,
                x=x,
                y=y,
                entity_uuid=entity_uuid,
                color=color,
                icon_type=icon_type,
                label=label,
                metadata=metadata
            )
            
            # Commit transaction (publishes deferred events)
            self.database.commit_transaction()
            
            # Publish domain-level event with business context
            event_bus.publish(Events.PIN_ADDED, 
                            pin_id=pin_id, 
                            map_id=map_id, 
                            x=x, 
                            y=y,
                            entity_uuid=entity_uuid,
                            color=color,
                            icon_type=icon_type,
                            label=label)
            
            return pin_id
            
        except Exception as e:
            print(f"Error adding pin: {e}")
            self.database.rollback_transaction()
            return None
    
    def update_pin(self, pin_id: int, x: float = None, y: float = None,
                  entity_uuid: Optional[str] = None, color: str = None,
                  label: str = None) -> bool:
        """Update a pin"""
        try:
            # Use database transaction for atomicity
            self.database.begin_transaction()
            
            success = self.database.update_map_pin(
                pin_id=pin_id,
                x=x,
                y=y,
                entity_uuid=entity_uuid,
                color=color,
                label=label
            )
            
            if not success:
                self.database.rollback_transaction()
                return False
            
            # Commit transaction (publishes deferred events)
            self.database.commit_transaction()
            
            # Publish domain-level event with business context
            event_bus.publish(Events.PIN_UPDATED, 
                            pin_id=pin_id,
                            x=x,
                            y=y,
                            entity_uuid=entity_uuid,
                            color=color,
                            label=label)
            
            return True
            
        except Exception as e:
            print(f"Error updating pin: {e}")
            self.database.rollback_transaction()
            return False
    
    def delete_pin(self, pin_id: int) -> bool:
        """Delete a pin"""
        try:
            # Use database transaction for atomicity
            self.database.begin_transaction()
            
            success = self.database.delete_map_pin(pin_id)
            
            if not success:
                self.database.rollback_transaction()
                return False
            
            # Commit transaction (publishes deferred events)
            self.database.commit_transaction()
            
            # Publish domain-level event with business context
            event_bus.publish(Events.PIN_DELETED, 
                            pin_id=pin_id)
            
            return True
            
        except Exception as e:
            print(f"Error deleting pin: {e}")
            self.database.rollback_transaction()
            return False
    
    def get_map_pins(self, map_id: str) -> List[Dict]:
        """Get all pins for a map"""
        return self.database.get_map_pins(map_id)
    
    def get_pin_at_position(self, map_id: str, x: float, y: float, 
                           tolerance: float = 10.0) -> Optional[Dict]:
        """Get pin at a specific position (with tolerance)"""
        pins = self.get_map_pins(map_id)
        for pin in pins:
            if (abs(pin['x'] - x) <= tolerance and 
                abs(pin['y'] - y) <= tolerance):
                return pin
        return None
    
    def screen_to_world_coords(self, screen_x: float, screen_y: float,
                              zoom: float = 1.0, pan_x: float = 0.0, pan_y: float = 0.0) -> Tuple[float, float]:
        """Convert screen coordinates to world coordinates"""
        world_x = (screen_x - pan_x) / zoom
        world_y = (screen_y - pan_y) / zoom
        return world_x, world_y
    
    def world_to_screen_coords(self, world_x: float, world_y: float,
                              zoom: float = 1.0, pan_x: float = 0.0, pan_y: float = 0.0) -> Tuple[float, float]:
        """Convert world coordinates to screen coordinates"""
        screen_x = world_x * zoom + pan_x
        screen_y = world_y * zoom + pan_y
        return screen_x, screen_y
    
    def get_pin_color(self, pin_type: str) -> str:
        """Get color for pin type"""
        color_map = {
            'character': '#00FF00',  # Green
            'location': '#0080FF',   # Blue
            'event': '#FF8000',      # Orange
            'custom': '#FFFF00',     # Yellow
            'selected': '#FF0000'    # Red
        }
        return color_map.get(pin_type, '#FF0000')
    
    def create_thumbnail(self, map_id: str, size: Tuple[int, int] = (200, 150)) -> Optional[str]:
        """Create a thumbnail for a map"""
        try:
            if map_id not in self.map_metadata:
                return None
            
            image_path = self.map_metadata[map_id]['image_path']
            if not os.path.exists(image_path):
                return None
            
            # Create thumbnail path
            thumb_path = self.maps_path / f"thumb_{map_id}.jpg"
            
            # Create thumbnail
            with Image.open(image_path) as img:
                img.thumbnail(size, Image.Resampling.LANCZOS)
                img.save(thumb_path, 'JPEG', quality=85)
            
            return str(thumb_path)
            
        except Exception as e:
            print(f"Error creating thumbnail: {e}")
            return None
    
    def _save_map_metadata(self, map_id: str):
        """Save map metadata to file"""
        try:
            metadata_path = self.maps_path / f"{map_id}_metadata.json"
            with open(metadata_path, 'w') as f:
                json.dump(self.map_metadata[map_id], f, indent=2)
        except Exception as e:
            print(f"Error saving map metadata: {e}")
    
    def get_map_image_info(self, map_id: str) -> Optional[Dict]:
        """Get image information for a map"""
        if map_id in self.map_metadata:
            image_path = self.map_metadata[map_id]['image_path']
            return FileHandler.get_image_info(image_path)
        return None
    
    def validate_map(self, map_id: str) -> bool:
        """Validate that a map exists and is accessible"""
        if map_id not in self.map_metadata:
            return False
        
        image_path = self.map_metadata[map_id]['image_path']
        return os.path.exists(image_path)
    
    def get_map_stats(self, map_id: str) -> Dict:
        """Get statistics for a map"""
        pins = self.get_map_pins(map_id)
        
        # Count pins by type
        pin_types = {}
        for pin in pins:
            pin_type = pin.get('icon_type', 'custom')
            pin_types[pin_type] = pin_types.get(pin_type, 0) + 1
        
        return {
            'total_pins': len(pins),
            'pin_types': pin_types,
            'has_image': self.validate_map(map_id)
        }
