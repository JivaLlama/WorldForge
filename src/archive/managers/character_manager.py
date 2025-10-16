"""
Character Manager for WorldForge
Handles character CRUD operations and template loading
"""
import os
import yaml
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Any

from core.database import Database
from core.event_bus import event_bus, Events
from utils.file_handler import FileHandler


class CharacterManager:
    """Manages characters, templates, and character data"""
    
    def __init__(self, database: Database, world_path: str):
        self.database = database
        self.world_path = Path(world_path)
        self.characters_path = self.world_path / "data" / "characters"
        self.templates_path = self.world_path.parent.parent / "templates"
        self.templates = {}
        self.current_character = None
        
        # Load templates
        self._load_templates()
    
    def _load_templates(self):
        """Load character templates"""
        try:
            # Load d20 template
            d20_template_path = self.templates_path / "character_d20.yaml"
            if d20_template_path.exists():
                self.templates['d20'] = FileHandler.load_template(str(d20_template_path))
            else:
                # Create default d20 template
                self.templates['d20'] = {
                    'name': '',
                    'race': 'Human',
                    'class': 'Fighter',
                    'level': 1,
                    'stats': {
                        'str': 10, 'dex': 10, 'con': 10,
                        'int': 10, 'wis': 10, 'cha': 10
                    },
                    'hp': 10,
                    'ac': 10,
                    'speed': 30,
                    'proficiencies': [],
                    'skills': [],
                    'equipment': [],
                    'spells': [],
                    'notes': ''
                }
        except Exception as e:
            print(f"Error loading templates: {e}")
            self.templates['d20'] = {}
    
    def create_character(self, name: str, template_type: str = 'd20', 
                       content: str = "") -> Optional[str]:
        """Create a new character"""
        try:
            # Use database transaction for atomicity
            self.database.begin_transaction()
            
            # Generate UUID
            character_id = str(uuid.uuid4())
            
            # Get template
            template = self.templates.get(template_type, {})
            if not template:
                print(f"Template not found: {template_type}")
                self.database.rollback_transaction()
                return None
            
            # Create character data
            character_data = template.copy()
            character_data['name'] = name
            character_data['type'] = 'character'
            character_data['template'] = template_type
            character_data['created_at'] = FileHandler._get_timestamp()
            
            # Create file path
            file_path = self.characters_path / f"{character_id}.md"
            
            # Save character file
            success = FileHandler.save_entity_file(
                str(file_path), 
                character_data, 
                content
            )
            
            if not success:
                self.database.rollback_transaction()
                return None
            
            # Create database entry (publishes DB event)
            entity_uuid = self.database.create_entity(
                entity_type='character',
                name=name,
                file_path=str(file_path),
                metadata={'template': template_type}
            )
            
            # Commit transaction (publishes deferred events)
            self.database.commit_transaction()
            
            # Publish domain-level event with business context
            event_bus.publish(Events.ENTITY_CREATED, 
                            entity_type='character',
                            entity_uuid=entity_uuid,
                            name=name,
                            template=template_type,
                            file_created=True)
            
            return entity_uuid
            
        except Exception as e:
            print(f"Error creating character: {e}")
            self.database.rollback_transaction()
            return None
    
    def load_character(self, character_uuid: str) -> Optional[Dict]:
        """Load a character by UUID"""
        try:
            # Get entity from database
            entity = self.database.get_entity(character_uuid)
            if not entity:
                return None
            
            # Load file
            file_path = entity['file_path']
            if not os.path.exists(file_path):
                print(f"Character file not found: {file_path}")
                return None
            
            # Parse file
            frontmatter, content = FileHandler.parse_entity_file(file_path)
            
            # Combine with entity data
            character_data = {
                'uuid': character_uuid,
                'name': entity['name'],
                'file_path': file_path,
                'frontmatter': frontmatter,
                'content': content,
                'metadata': entity.get('metadata', {}),
                'created_at': entity['created_at'],
                'modified_at': entity['modified_at']
            }
            
            self.current_character = character_data
            return character_data
            
        except Exception as e:
            print(f"Error loading character: {e}")
            return None
    
    def save_character(self, character_uuid: str, frontmatter: Dict, content: str) -> bool:
        """Save character data"""
        try:
            # Use database transaction for atomicity
            self.database.begin_transaction()
            
            # Get entity
            entity = self.database.get_entity(character_uuid)
            if not entity:
                self.database.rollback_transaction()
                return False
            
            # Save file
            success = FileHandler.save_entity_file(
                entity['file_path'],
                frontmatter,
                content
            )
            
            if not success:
                self.database.rollback_transaction()
                return False
            
            # Update database (publishes DB event)
            self.database.update_entity(
                character_uuid,
                name=frontmatter.get('name', entity['name']),
                metadata=entity.get('metadata', {})
            )
            
            # Commit transaction (publishes deferred events)
            self.database.commit_transaction()
            
            # Publish domain-level event with business context
            event_bus.publish(Events.ENTITY_UPDATED,
                            entity_type='character',
                            entity_uuid=character_uuid,
                            name=frontmatter.get('name', entity['name']),
                            file_updated=True)
            
            return True
            
        except Exception as e:
            print(f"Error saving character: {e}")
            self.database.rollback_transaction()
            return False
    
    def delete_character(self, character_uuid: str) -> bool:
        """Delete a character"""
        try:
            # Use database transaction for atomicity
            self.database.begin_transaction()
            
            # Get entity
            entity = self.database.get_entity(character_uuid)
            if not entity:
                self.database.rollback_transaction()
                return False
            
            # Delete file
            file_path = entity['file_path']
            if os.path.exists(file_path):
                os.remove(file_path)
            
            # Delete from database (publishes DB event)
            success = self.database.delete_entity(character_uuid)
            
            if not success:
                self.database.rollback_transaction()
                return False
            
            # Commit transaction (publishes deferred events)
            self.database.commit_transaction()
            
            # Publish domain-level event with business context
            event_bus.publish(Events.ENTITY_DELETED,
                            entity_type='character',
                            entity_uuid=character_uuid,
                            name=entity['name'],
                            file_deleted=True)
            
            return True
            
        except Exception as e:
            print(f"Error deleting character: {e}")
            self.database.rollback_transaction()
            return False
    
    def get_all_characters(self) -> List[Dict]:
        """Get all characters"""
        try:
            characters = self.database.get_entities_by_type('character')
            result = []
            
            for char in characters:
                # Load basic info without full file content
                result.append({
                    'uuid': char['uuid'],
                    'name': char['name'],
                    'file_path': char['file_path'],
                    'created_at': char['created_at'],
                    'modified_at': char['modified_at'],
                    'metadata': char.get('metadata', {})
                })
            
            return sorted(result, key=lambda x: x['name'])
            
        except Exception as e:
            print(f"Error getting characters: {e}")
            return []
    
    def search_characters(self, query: str) -> List[Dict]:
        """Search characters by name"""
        try:
            results = self.database.search_entities(query, 'character')
            return results
        except Exception as e:
            print(f"Error searching characters: {e}")
            return []
    
    def get_character_stats(self, character_uuid: str) -> Dict:
        """Get character statistics"""
        try:
            character = self.load_character(character_uuid)
            if not character:
                return {}
            
            frontmatter = character['frontmatter']
            
            # Calculate stats
            stats = {
                'name': frontmatter.get('name', 'Unknown'),
                'race': frontmatter.get('race', 'Unknown'),
                'class': frontmatter.get('class', 'Unknown'),
                'level': frontmatter.get('level', 1),
                'hp': frontmatter.get('hp', 0),
                'ac': frontmatter.get('ac', 10),
                'speed': frontmatter.get('speed', 30),
                'has_image': 'image_path' in frontmatter,
                'content_length': len(character['content']),
                'created_at': character['created_at'],
                'modified_at': character['modified_at']
            }
            
            return stats
            
        except Exception as e:
            print(f"Error getting character stats: {e}")
            return {}
    
    def get_character_relationships(self, character_uuid: str) -> List[Dict]:
        """Get relationships for a character"""
        try:
            relationships = self.database.get_relationships(character_uuid)
            return relationships
        except Exception as e:
            print(f"Error getting character relationships: {e}")
            return []
    
    def create_relationship(self, from_uuid: str, to_uuid: str, 
                          rel_type: str, metadata: Optional[Dict] = None) -> bool:
        """Create a relationship between characters"""
        try:
            relationship_id = self.database.create_relationship(
                from_uuid, to_uuid, rel_type, metadata
            )
            
            if relationship_id:
                event_bus.publish(Events.RELATIONSHIP_CREATED,
                                from_uuid=from_uuid,
                                to_uuid=to_uuid,
                                rel_type=rel_type)
                return True
            return False
            
        except Exception as e:
            print(f"Error creating relationship: {e}")
            return False
    
    def delete_relationship(self, relationship_id: int) -> bool:
        """Delete a relationship"""
        try:
            success = self.database.delete_relationship(relationship_id)
            if success:
                event_bus.publish(Events.RELATIONSHIP_DELETED,
                                relationship_id=relationship_id)
            return success
        except Exception as e:
            print(f"Error deleting relationship: {e}")
            return False
    
    def get_available_templates(self) -> List[str]:
        """Get list of available templates"""
        return list(self.templates.keys())
    
    def get_template(self, template_type: str) -> Optional[Dict]:
        """Get a template by type"""
        return self.templates.get(template_type)
    
    def create_template(self, template_type: str, template_data: Dict) -> bool:
        """Create a new template"""
        try:
            self.templates[template_type] = template_data
            
            # Save template to file
            template_path = self.templates_path / f"character_{template_type}.yaml"
            with open(template_path, 'w') as f:
                yaml.dump(template_data, f, default_flow_style=False)
            
            return True
            
        except Exception as e:
            print(f"Error creating template: {e}")
            return False
    
    def validate_character(self, character_uuid: str) -> List[str]:
        """Validate character data and return issues"""
        issues = []
        
        try:
            character = self.load_character(character_uuid)
            if not character:
                issues.append("Character not found")
                return issues
            
            frontmatter = character['frontmatter']
            
            # Check required fields
            if not frontmatter.get('name'):
                issues.append("Name is required")
            
            if not frontmatter.get('race'):
                issues.append("Race is required")
            
            if not frontmatter.get('class'):
                issues.append("Class is required")
            
            # Check stats
            stats = frontmatter.get('stats', {})
            required_stats = ['str', 'dex', 'con', 'int', 'wis', 'cha']
            for stat in required_stats:
                if stat not in stats:
                    issues.append(f"Missing {stat} stat")
                elif not isinstance(stats[stat], int) or stats[stat] < 1 or stats[stat] > 30:
                    issues.append(f"Invalid {stat} stat value")
            
            # Check HP
            hp = frontmatter.get('hp', 0)
            if not isinstance(hp, int) or hp < 0:
                issues.append("Invalid HP value")
            
            # Check AC
            ac = frontmatter.get('ac', 10)
            if not isinstance(ac, int) or ac < 0 or ac > 30:
                issues.append("Invalid AC value")
            
        except Exception as e:
            issues.append(f"Error validating character: {e}")
        
        return issues
    
    def export_character(self, character_uuid: str, export_path: str) -> bool:
        """Export character to file"""
        try:
            character = self.load_character(character_uuid)
            if not character:
                return False
            
            # Create export data
            export_data = {
                'character': character['frontmatter'],
                'content': character['content'],
                'metadata': character['metadata']
            }
            
            # Save to file
            with open(export_path, 'w') as f:
                yaml.dump(export_data, f, default_flow_style=False)
            
            return True
            
        except Exception as e:
            print(f"Error exporting character: {e}")
            return False
    
    def import_character(self, import_path: str, name: str = None) -> Optional[str]:
        """Import character from file"""
        try:
            with open(import_path, 'r') as f:
                import_data = yaml.safe_load(f)
            
            if not import_data:
                return None
            
            # Extract data
            frontmatter = import_data.get('character', {})
            content = import_data.get('content', '')
            
            # Override name if provided
            if name:
                frontmatter['name'] = name
            
            # Create character
            character_uuid = self.create_character(
                frontmatter.get('name', 'Imported Character'),
                template_type=frontmatter.get('template', 'd20'),
                content=content
            )
            
            if character_uuid:
                # Update with imported data
                self.save_character(character_uuid, frontmatter, content)
            
            return character_uuid
            
        except Exception as e:
            print(f"Error importing character: {e}")
            return None
