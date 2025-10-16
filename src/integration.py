"""
Integration module for WorldForge
Cross-module features and communication
"""
import dearpygui.dearpygui as dpg
from typing import Dict, List, Optional, Any

from core.event_bus import event_bus, Events
from managers.character_manager import CharacterManager
from managers.map_manager import MapManager
from modules.character_module import CharacterModule
from modules.image_maps import ImageMapsModule


class IntegrationManager:
    """Manages cross-module integration and communication"""
    
    def __init__(self, character_manager: CharacterManager, map_manager: MapManager):
        self.character_manager = character_manager
        self.map_manager = map_manager
        self.character_module = None
        self.image_maps_module = None
        
        # Setup event handlers
        self.setup_event_handlers()
    
    def setup_event_handlers(self):
        """Setup cross-module event handlers"""
        # Character events
        event_bus.subscribe(Events.ENTITY_CREATED, self.on_entity_created)
        event_bus.subscribe(Events.ENTITY_UPDATED, self.on_entity_updated)
        event_bus.subscribe(Events.ENTITY_DELETED, self.on_entity_deleted)
        
        # Map events
        event_bus.subscribe(Events.PIN_ADDED, self.on_pin_added)
        event_bus.subscribe(Events.PIN_UPDATED, self.on_pin_updated)
        event_bus.subscribe(Events.PIN_DELETED, self.on_pin_deleted)
        
        # Search events
        event_bus.subscribe(Events.SEARCH_PERFORMED, self.on_search_performed)
    
    def set_modules(self, character_module: CharacterModule, image_maps_module: ImageMapsModule):
        """Set module references for integration"""
        self.character_module = character_module
        self.image_maps_module = image_maps_module
    
    def on_entity_created(self, data):
        """Handle entity creation"""
        entity_type = data.get('entity_type')
        entity_uuid = data.get('entity_uuid')
        name = data.get('name')
        
        print(f"Entity created: {entity_type} - {name}")
        
        # Update relevant modules
        if entity_type == 'character' and self.character_module:
            self.character_module.load_characters()
    
    def on_entity_updated(self, data):
        """Handle entity update"""
        entity_type = data.get('entity_type')
        entity_uuid = data.get('entity_uuid')
        name = data.get('name')
        
        print(f"Entity updated: {entity_type} - {name}")
        
        # Update relevant modules
        if entity_type == 'character' and self.character_module:
            self.character_module.load_characters()
    
    def on_entity_deleted(self, data):
        """Handle entity deletion"""
        entity_type = data.get('entity_type')
        entity_uuid = data.get('entity_uuid')
        name = data.get('name')
        
        print(f"Entity deleted: {entity_type} - {name}")
        
        # Update relevant modules
        if entity_type == 'character' and self.character_module:
            self.character_module.load_characters()
    
    def on_pin_added(self, data):
        """Handle pin addition"""
        pin_id = data.get('pin_id')
        map_id = data.get('map_id')
        x = data.get('x')
        y = data.get('y')
        
        print(f"Pin added: {pin_id} at ({x}, {y}) on map {map_id}")
        
        # Update map module if needed
        if self.image_maps_module:
            self.image_maps_module.load_map_data()
    
    def on_pin_updated(self, data):
        """Handle pin update"""
        pin_id = data.get('pin_id')
        print(f"Pin updated: {pin_id}")
        
        # Update map module if needed
        if self.image_maps_module:
            self.image_maps_module.load_map_data()
    
    def on_pin_deleted(self, data):
        """Handle pin deletion"""
        pin_id = data.get('pin_id')
        print(f"Pin deleted: {pin_id}")
        
        # Update map module if needed
        if self.image_maps_module:
            self.image_maps_module.load_map_data()
    
    def on_search_performed(self, data):
        """Handle search performed"""
        query = data.get('query')
        results = data.get('results', [])
        
        print(f"Search performed: '{query}' - {len(results)} results")
    
    def link_character_to_pin(self, character_uuid: str, pin_id: int) -> bool:
        """Link a character to a map pin"""
        try:
            # Get character data
            character = self.character_manager.load_character(character_uuid)
            if not character:
                return False
            
            # Update pin with character UUID
            success = self.map_manager.update_map_pin(
                pin_id=pin_id,
                entity_uuid=character_uuid
            )
            
            if success:
                print(f"Linked character {character['name']} to pin {pin_id}")
                return True
            else:
                print(f"Failed to link character to pin")
                return False
                
        except Exception as e:
            print(f"Error linking character to pin: {e}")
            return False
    
    def unlink_character_from_pin(self, pin_id: int) -> bool:
        """Unlink a character from a map pin"""
        try:
            success = self.map_manager.update_map_pin(
                pin_id=pin_id,
                entity_uuid=None
            )
            
            if success:
                print(f"Unlinked character from pin {pin_id}")
                return True
            else:
                print(f"Failed to unlink character from pin")
                return False
                
        except Exception as e:
            print(f"Error unlinking character from pin: {e}")
            return False
    
    def get_character_pins(self, character_uuid: str) -> List[Dict]:
        """Get all pins linked to a character"""
        try:
            # This would require a database query to find pins by entity_uuid
            # For now, return empty list
            return []
        except Exception as e:
            print(f"Error getting character pins: {e}")
            return []
    
    def search_entities(self, query: str) -> List[Dict]:
        """Search across all entity types"""
        try:
            results = []
            
            # Search characters
            character_results = self.character_manager.search_characters(query)
            for result in character_results:
                result['entity_type'] = 'character'
                results.append(result)
            
            # Search locations (if implemented)
            # location_results = self.location_manager.search_locations(query)
            # for result in location_results:
            #     result['entity_type'] = 'location'
            #     results.append(result)
            
            return results
            
        except Exception as e:
            print(f"Error searching entities: {e}")
            return []
    
    def get_entity_relationships(self, entity_uuid: str) -> List[Dict]:
        """Get relationships for an entity"""
        try:
            relationships = self.character_manager.get_character_relationships(entity_uuid)
            return relationships
        except Exception as e:
            print(f"Error getting entity relationships: {e}")
            return []
    
    def create_entity_relationship(self, from_uuid: str, to_uuid: str, 
                                  rel_type: str, metadata: Optional[Dict] = None) -> bool:
        """Create a relationship between entities"""
        try:
            success = self.character_manager.create_relationship(
                from_uuid, to_uuid, rel_type, metadata
            )
            return success
        except Exception as e:
            print(f"Error creating entity relationship: {e}")
            return False
    
    def cleanup(self):
        """Cleanup integration resources"""
        # Unsubscribe from events
        event_bus.unsubscribe(Events.ENTITY_CREATED, self.on_entity_created)
        event_bus.unsubscribe(Events.ENTITY_UPDATED, self.on_entity_updated)
        event_bus.unsubscribe(Events.ENTITY_DELETED, self.on_entity_deleted)
        event_bus.unsubscribe(Events.PIN_ADDED, self.on_pin_added)
        event_bus.unsubscribe(Events.PIN_UPDATED, self.on_pin_updated)
        event_bus.unsubscribe(Events.PIN_DELETED, self.on_pin_deleted)
        event_bus.unsubscribe(Events.SEARCH_PERFORMED, self.on_search_performed)
