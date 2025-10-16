"""
File handling utilities for YAML/Markdown parsing and image processing
"""
import os
import yaml
import re
from pathlib import Path
from typing import Dict, Optional, Tuple, Any
from PIL import Image, ImageOps
import uuid


class FileHandler:
    """Handles YAML/Markdown file operations and image processing"""
    
    @staticmethod
    def parse_entity_file(file_path: str) -> Tuple[Dict[str, Any], str]:
        """Parse a YAML frontmatter + Markdown file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split frontmatter and content
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    frontmatter_str = parts[1].strip()
                    markdown_content = parts[2].strip()
                    
                    # Parse YAML frontmatter
                    frontmatter = yaml.safe_load(frontmatter_str) or {}
                    return frontmatter, markdown_content
            
            # No frontmatter, return empty metadata
            return {}, content.strip()
            
        except Exception as e:
            print(f"Error parsing file {file_path}: {e}")
            return {}, ""
    
    @staticmethod
    def save_entity_file(file_path: str, frontmatter: Dict[str, Any], content: str) -> bool:
        """Save a YAML frontmatter + Markdown file"""
        try:
            # Ensure directory exists
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Write file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write('---\n')
                yaml.dump(frontmatter, f, default_flow_style=False, allow_unicode=True)
                f.write('---\n\n')
                f.write(content)
            
            return True
            
        except Exception as e:
            print(f"Error saving file {file_path}: {e}")
            return False
    
    @staticmethod
    def create_entity_file(entity_type: str, name: str, template: Optional[Dict] = None, 
                         content: str = "", file_path: str = None) -> str:
        """Create a new entity file with template"""
        if file_path is None:
            # Generate filename from name
            safe_name = re.sub(r'[^\w\s-]', '', name).strip()
            safe_name = re.sub(r'[-\s]+', '-', safe_name)
            file_path = f"{safe_name}.md"
        
        # Use template or create basic structure
        if template is None:
            template = {
                'name': name,
                'type': entity_type,
                'created_at': FileHandler._get_timestamp()
            }
        else:
            template = template.copy()
            template['name'] = name
            template['type'] = entity_type
            template['created_at'] = FileHandler._get_timestamp()
        
        # Save file
        success = FileHandler.save_entity_file(file_path, template, content)
        return file_path if success else None
    
    @staticmethod
    def load_template(template_path: str) -> Optional[Dict]:
        """Load a YAML template file"""
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading template {template_path}: {e}")
            return None
    
    @staticmethod
    def process_image(source_path: str, dest_path: str, max_size: Tuple[int, int] = (800, 600),
                     create_thumbnail: bool = True, thumbnail_size: Tuple[int, int] = (200, 150)) -> bool:
        """Process and copy an image file"""
        try:
            # Open and process image
            with Image.open(source_path) as img:
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert('RGB')
                
                # Resize if too large
                if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Save main image
                img.save(dest_path, 'JPEG', quality=85, optimize=True)
                
                # Create thumbnail if requested
                if create_thumbnail:
                    thumb_path = Path(dest_path).parent / f"thumb_{Path(dest_path).name}"
                    thumb_img = img.copy()
                    thumb_img.thumbnail(thumbnail_size, Image.Resampling.LANCZOS)
                    thumb_img.save(thumb_path, 'JPEG', quality=80, optimize=True)
            
            return True
            
        except Exception as e:
            print(f"Error processing image {source_path}: {e}")
            return False
    
    @staticmethod
    def get_image_info(image_path: str) -> Optional[Dict]:
        """Get image metadata"""
        try:
            with Image.open(image_path) as img:
                return {
                    'width': img.width,
                    'height': img.height,
                    'mode': img.mode,
                    'format': img.format,
                    'size_bytes': os.path.getsize(image_path)
                }
        except Exception as e:
            print(f"Error getting image info for {image_path}: {e}")
            return None
    
    @staticmethod
    def find_wiki_links(content: str) -> list:
        """Find wiki-style links in content (e.g., [[Character:Name]])"""
        pattern = r'\[\[([^:]+):([^\]]+)\]\]'
        matches = re.findall(pattern, content)
        return [{'type': match[0], 'name': match[1]} for match in matches]
    
    @staticmethod
    def resolve_wiki_links(content: str, entity_lookup: Dict[str, str]) -> str:
        """Resolve wiki links to entity UUIDs"""
        def replace_link(match):
            link_type = match.group(1)
            link_name = match.group(2)
            key = f"{link_type}:{link_name}"
            if key in entity_lookup:
                return f"[[{link_type}:{entity_lookup[key]}]]"
            return match.group(0)  # Keep original if not found
        
        pattern = r'\[\[([^:]+):([^\]]+)\]\]'
        return re.sub(pattern, replace_link, content)
    
    @staticmethod
    def _get_timestamp() -> str:
        """Get current timestamp as ISO string"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    @staticmethod
    def ensure_directory(path: str):
        """Ensure directory exists"""
        Path(path).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def safe_filename(filename: str) -> str:
        """Convert filename to safe format"""
        # Remove invalid characters
        safe = re.sub(r'[^\w\s.-]', '', filename)
        # Replace spaces with underscores
        safe = re.sub(r'\s+', '_', safe)
        # Remove multiple dots
        safe = re.sub(r'\.+', '.', safe)
        return safe.strip('._')
