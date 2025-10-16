"""
Character Module for WorldForge
Character list view and detail editor UI
"""
import dearpygui.dearpygui as dpg
from typing import Dict, List, Optional, Any

from managers.character_manager import CharacterManager
from core.event_bus import event_bus, Events
from ui.theme import Theme
from ui.widgets import Widgets
from modules.base_module import BaseModule


class CharacterModule(BaseModule):
    """Character management UI module"""
    
    module_name = "characters"
    window_title = "Character Manager"
    default_width = 1000
    default_height = 700
    
    def __init__(self, app_context, character_manager: CharacterManager):
        super().__init__(app_context)
        self.character_manager = character_manager
        self.current_character = None
        self.characters_list = []
    
    def create_content(self):
        """Create the character module UI"""
        # Menu bar
        with dpg.menu_bar(parent=self.window_tag):
            with dpg.menu(label="Character"):
                dpg.add_menu_item(label="New", callback=self.create_new_character)
                dpg.add_menu_item(label="Delete", callback=self.delete_character)
                dpg.add_separator()
                dpg.add_menu_item(label="Import", callback=self.import_character)
                dpg.add_menu_item(label="Export", callback=self.export_character)
        
        # Main content area
        with dpg.group(horizontal=True, parent=self.window_tag):
            # Left panel - character list
            self.create_character_list()
            
            # Right panel - character editor
            self.create_character_editor()
    
    def create_toolbar(self):
        """Create the character toolbar"""
        toolbar_buttons = [
            {'type': 'button', 'label': 'New Character', 'callback': self.create_new_character},
            {'type': 'button', 'label': 'Delete Character', 'callback': self.delete_character},
            {'type': 'button', 'label': 'Duplicate', 'callback': self.duplicate_character},
            {'type': 'separator'},
            {'type': 'button', 'label': 'Import', 'callback': self.import_character},
            {'type': 'button', 'label': 'Export', 'callback': self.export_character},
            {'type': 'separator'},
            {'type': 'text', 'text': 'Filter:'},
            {'type': 'input', 'hint': 'Filter characters...', 'width': 200, 'callback': self.filter_characters}
        ]
        
        Widgets.create_toolbar("character_toolbar", toolbar_buttons)
    
    def create_character_list(self):
        """Create the character list panel"""
        with dpg.child_window(tag="character_list_panel", width=400, height=600, parent=self.window_tag):
            dpg.add_text("Characters", bullet=True)
            
            # Character table
            columns = [
                {'label': 'Name', 'width_fixed': False},
                {'label': 'Race', 'width_fixed': False},
                {'label': 'Class', 'width_fixed': False},
                {'label': 'Level', 'width_fixed': False}
            ]
            
            # Create empty table initially
            Widgets.create_entity_table(
                tag="character_list_table",
                columns=columns,
                data=[],
                on_select_callback=self.select_character
            )
            
            # Load characters
            self.load_characters()
    
    def create_character_editor(self):
        """Create the character editor panel"""
        with dpg.child_window(tag="character_editor_panel", width=580, height=600, parent=self.window_tag):
            dpg.add_text("Character Editor", bullet=True)
            
            # Character info
            dpg.add_text(tag="character_name", default_value="No character selected")
            dpg.add_separator()
            
            # Tabs for different sections
            with dpg.tab_bar(tag="character_tabs"):
                # Stats tab
                with dpg.tab(label="Stats"):
                    self.create_stats_tab()
                
                # Biography tab
                with dpg.tab(label="Biography"):
                    self.create_biography_tab()
                
                # Image tab
                with dpg.tab(label="Image"):
                    self.create_image_tab()
                
                # Relationships tab
                with dpg.tab(label="Relationships"):
                    self.create_relationships_tab()
            
            # Save button
            dpg.add_button(
                label="Save Character",
                callback=self.save_character,
                width=200
            )
    
    def subscribe_to_events(self):
        """Subscribe to character-related events"""
        self.safe_subscribe(Events.ENTITY_CREATED, self.on_entity_created)
        self.safe_subscribe(Events.ENTITY_UPDATED, self.on_entity_updated)
        self.safe_subscribe(Events.ENTITY_DELETED, self.on_entity_deleted)
        self.safe_subscribe(Events.WORLD_LOADED, self.on_world_loaded)
    
    def unsubscribe_from_events(self):
        """Clean up event subscriptions"""
        self.cleanup_subscriptions()
    
    def on_entity_created(self, data):
        """Handle entity creation event"""
        if data.get('entity_type') == 'character':
            self.refresh_character_list()
    
    def on_entity_updated(self, data):
        """Handle entity update event"""
        if data.get('entity_type') == 'character':
            self.refresh_character_list()
    
    def on_entity_deleted(self, data):
        """Handle entity deletion event"""
        if data.get('entity_type') == 'character':
            self.refresh_character_list()
    
    def on_world_loaded(self, data):
        """Handle world loaded event"""
        self.refresh_character_list()
    
    def create_stats_tab(self):
        """Create the stats editing tab"""
        with dpg.group(tag="stats_tab_content"):
            # Basic info
            dpg.add_input_text(tag="char_name", label="Name", width=200)
            dpg.add_combo(tag="char_race", label="Race", items=["Human", "Elf", "Dwarf", "Halfling", "Orc"], width=200)
            dpg.add_combo(tag="char_class", label="Class", items=["Fighter", "Wizard", "Rogue", "Cleric", "Ranger"], width=200)
            dpg.add_input_int(tag="char_level", label="Level", default_value=1, width=100)
            
            dpg.add_separator()
            
            # Stats
            dpg.add_text("Ability Scores", bullet=True)
            dpg.add_input_int(tag="char_str", label="Strength", default_value=10, width=100)
            dpg.add_input_int(tag="char_dex", label="Dexterity", default_value=10, width=100)
            dpg.add_input_int(tag="char_con", label="Constitution", default_value=10, width=100)
            dpg.add_input_int(tag="char_int", label="Intelligence", default_value=10, width=100)
            dpg.add_input_int(tag="char_wis", label="Wisdom", default_value=10, width=100)
            dpg.add_input_int(tag="char_cha", label="Charisma", default_value=10, width=100)
            
            dpg.add_separator()
            
            # Combat stats
            dpg.add_text("Combat Stats", bullet=True)
            dpg.add_input_int(tag="char_hp", label="Hit Points", default_value=10, width=100)
            dpg.add_input_int(tag="char_ac", label="Armor Class", default_value=10, width=100)
            dpg.add_input_int(tag="char_speed", label="Speed", default_value=30, width=100)
    
    def create_biography_tab(self):
        """Create the biography editing tab"""
        with dpg.group(tag="biography_tab_content"):
            # Markdown editor
            Widgets.create_markdown_editor(
                tag="character_biography",
                save_callback=self.save_character
            )
    
    def create_image_tab(self):
        """Create the image editing tab"""
        with dpg.group(tag="image_tab_content"):
            dpg.add_text("Character Portrait", bullet=True)
            
            # Image display
            dpg.add_text("No image loaded")
            
            # Upload button
            Widgets.create_file_picker_button(
                label="Upload Image",
                on_select_callback=self.upload_character_image
            )
    
    def create_relationships_tab(self):
        """Create the relationships tab"""
        with dpg.group(tag="relationships_tab_content"):
            dpg.add_text("Relationships", bullet=True)
            
            # Add relationship button
            dpg.add_button(
                label="Add Relationship",
                callback=self.add_relationship
            )
            
            # Relationships list
            dpg.add_text("No relationships")
    
    def load_characters(self):
        """Load all characters"""
        try:
            self.characters_list = self.character_manager.get_all_characters()
            self.update_character_list()
        except Exception as e:
            print(f"Error loading characters: {e}")
    
    def update_character_list(self):
        """Update the character list table"""
        # Clear existing table
        dpg.delete_item("character_list_table", children_only=True)
        
        # Prepare table data
        table_data = []
        for char in self.characters_list:
            # Load character data to get stats
            char_data = self.character_manager.load_character(char['uuid'])
            if char_data:
                frontmatter = char_data['frontmatter']
                table_data.append({
                    'name': frontmatter.get('name', 'Unknown'),
                    'race': frontmatter.get('race', 'Unknown'),
                    'class': frontmatter.get('class', 'Unknown'),
                    'level': str(frontmatter.get('level', 1))
                })
        
        # Create table rows
        for row_data in table_data:
            with dpg.table_row(parent="character_list_table"):
                for value in row_data.values():
                    dpg.add_text(str(value))
    
    def select_character(self, data, user_data):
        """Select a character for editing"""
        # Find character by name
        char_name = user_data['name']
        for char in self.characters_list:
            if char['name'] == char_name:
                self.load_character_for_editing(char['uuid'])
                break
    
    def load_character_for_editing(self, character_uuid: str):
        """Load character data for editing"""
        try:
            char_data = self.character_manager.load_character(character_uuid)
            if char_data:
                self.current_character = char_data
                self.populate_character_editor()
        except Exception as e:
            print(f"Error loading character for editing: {e}")
    
    def populate_character_editor(self):
        """Populate the character editor with current character data"""
        if not self.current_character:
            return
        
        frontmatter = self.current_character['frontmatter']
        
        # Basic info
        dpg.set_value("character_name", frontmatter.get('name', 'Unknown'))
        dpg.set_value("char_name", frontmatter.get('name', ''))
        dpg.set_value("char_race", frontmatter.get('race', ''))
        dpg.set_value("char_class", frontmatter.get('class', ''))
        dpg.set_value("char_level", frontmatter.get('level', 1))
        
        # Stats
        stats = frontmatter.get('stats', {})
        dpg.set_value("char_str", stats.get('str', 10))
        dpg.set_value("char_dex", stats.get('dex', 10))
        dpg.set_value("char_con", stats.get('con', 10))
        dpg.set_value("char_int", stats.get('int', 10))
        dpg.set_value("char_wis", stats.get('wis', 10))
        dpg.set_value("char_cha", stats.get('cha', 10))
        
        # Combat stats
        dpg.set_value("char_hp", frontmatter.get('hp', 10))
        dpg.set_value("char_ac", frontmatter.get('ac', 10))
        dpg.set_value("char_speed", frontmatter.get('speed', 30))
        
        # Biography
        dpg.set_value("character_biography_input", self.current_character['content'])
    
    def save_character(self):
        """Save the current character"""
        if not self.current_character:
            print("No character selected")
            return
        
        try:
            # Collect form data
            frontmatter = {
                'name': dpg.get_value("char_name"),
                'race': dpg.get_value("char_race"),
                'class': dpg.get_value("char_class"),
                'level': dpg.get_value("char_level"),
                'stats': {
                    'str': dpg.get_value("char_str"),
                    'dex': dpg.get_value("char_dex"),
                    'con': dpg.get_value("char_con"),
                    'int': dpg.get_value("char_int"),
                    'wis': dpg.get_value("char_wis"),
                    'cha': dpg.get_value("char_cha")
                },
                'hp': dpg.get_value("char_hp"),
                'ac': dpg.get_value("char_ac"),
                'speed': dpg.get_value("char_speed")
            }
            
            content = dpg.get_value("character_biography_input")
            
            # Save character
            success = self.character_manager.save_character(
                self.current_character['uuid'],
                frontmatter,
                content
            )
            
            if success:
                print("Character saved successfully")
                # Reload character list
                self.load_characters()
            else:
                print("Failed to save character")
                
        except Exception as e:
            print(f"Error saving character: {e}")
    
    def create_new_character(self):
        """Create a new character"""
        def create_callback():
            name = dpg.get_value("new_char_name")
            race = dpg.get_value("new_char_race")
            char_class = dpg.get_value("new_char_class")
            
            if name:
                # Create character
                char_uuid = self.character_manager.create_character(name)
                if char_uuid:
                    print(f"Character created: {name}")
                    # Reload character list
                    self.load_characters()
                    dpg.delete_item("new_char_modal")
                else:
                    print("Failed to create character")
            else:
                print("Please enter a name")
        
        def cancel_callback():
            dpg.delete_item("new_char_modal")
        
        def content_callback():
            dpg.add_text("Create New Character")
            dpg.add_input_text(tag="new_char_name", label="Name", hint="Character name")
            dpg.add_combo(tag="new_char_race", label="Race", items=["Human", "Elf", "Dwarf", "Halfling", "Orc"])
            dpg.add_combo(tag="new_char_class", label="Class", items=["Fighter", "Wizard", "Rogue", "Cleric", "Ranger"])
        
        Widgets.create_modal(
            tag="new_char_modal",
            title="New Character",
            content_callback=content_callback,
            on_ok=create_callback,
            on_cancel=cancel_callback
        )
    
    def delete_character(self):
        """Delete the current character"""
        if not self.current_character:
            print("No character selected")
            return
        
        # TODO: Add confirmation dialog
        char_uuid = self.current_character['uuid']
        char_name = self.current_character['name']
        
        success = self.character_manager.delete_character(char_uuid)
        if success:
            print(f"Character deleted: {char_name}")
            self.current_character = None
            self.load_characters()
        else:
            print("Failed to delete character")
    
    def duplicate_character(self):
        """Duplicate the current character"""
        if not self.current_character:
            print("No character selected")
            return
        
        # TODO: Implement character duplication
        print("Character duplication not implemented yet")
    
    def import_character(self):
        """Import a character from file"""
        # TODO: Implement character import
        print("Character import not implemented yet")
    
    def export_character(self):
        """Export the current character"""
        if not self.current_character:
            print("No character selected")
            return
        
        # TODO: Implement character export
        print("Character export not implemented yet")
    
    def filter_characters(self, sender, data):
        """Filter characters by name"""
        # TODO: Implement character filtering
        print(f"Filtering characters: {data}")
    
    def upload_character_image(self, file_path):
        """Upload character image"""
        # TODO: Implement image upload
        print(f"Uploading character image: {file_path}")
    
    def add_relationship(self):
        """Add a relationship to the current character"""
        # TODO: Implement relationship addition
        print("Add relationship not implemented yet")
    
    def cleanup(self):
        """Cleanup character module resources"""
        self.current_character = None
        self.characters_list = []
