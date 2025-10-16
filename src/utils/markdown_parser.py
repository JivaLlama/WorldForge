"""
Markdown parsing utilities for wiki-style links and content rendering
"""
import re
from typing import List, Dict, Tuple
from markdown_it import MarkdownIt
from markdown_it.tree import SyntaxTreeNode


class MarkdownParser:
    """Enhanced markdown parser with wiki-link support"""
    
    def __init__(self):
        # Initialize markdown parser with extensions
        self.md = MarkdownIt("commonmark", {"breaks": True, "html": True})
        
        # Add custom link renderer for wiki links
        self.md.add_render_rule("link_open", self._render_wiki_link)
        self.md.add_render_rule("link_close", self._render_wiki_link_close)
    
    def parse(self, content: str) -> str:
        """Parse markdown content to HTML"""
        try:
            # Preprocess wiki links
            content = self._preprocess_wiki_links(content)
            
            # Parse markdown
            tokens = self.md.parse(content)
            html = self.md.renderer.render(tokens, self.md.options, {})
            
            return html
        except Exception as e:
            print(f"Error parsing markdown: {e}")
            return content
    
    def extract_links(self, content: str) -> List[Dict[str, str]]:
        """Extract all links from markdown content"""
        links = []
        
        # Find wiki links [[Type:Name]]
        wiki_pattern = r'\[\[([^:]+):([^\]]+)\]\]'
        for match in re.finditer(wiki_pattern, content):
            links.append({
                'type': 'wiki',
                'entity_type': match.group(1),
                'name': match.group(2),
                'text': match.group(0)
            })
        
        # Find regular markdown links [text](url)
        md_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
        for match in re.finditer(md_pattern, content):
            links.append({
                'type': 'markdown',
                'text': match.group(1),
                'url': match.group(2)
            })
        
        return links
    
    def _preprocess_wiki_links(self, content: str) -> str:
        """Convert wiki links to markdown links for processing"""
        def convert_wiki_link(match):
            entity_type = match.group(1)
            name = match.group(2)
            # Convert to markdown link format
            return f"[{name}](wiki://{entity_type}/{name})"
        
        pattern = r'\[\[([^:]+):([^\]]+)\]\]'
        return re.sub(pattern, convert_wiki_link, content)
    
    def _render_wiki_link(self, renderer, tokens, idx, options, env):
        """Custom renderer for wiki links"""
        token = tokens[idx]
        href = token.attrGet("href")
        
        if href and href.startswith("wiki://"):
            # This is a wiki link
            parts = href[7:].split("/", 1)
            if len(parts) == 2:
                entity_type, name = parts
                # Add custom attributes for wiki links
                token.attrSet("data-wiki-type", entity_type)
                token.attrSet("data-wiki-name", name)
                token.attrSet("class", "wiki-link")
        
        # Use default link rendering
        return renderer.renderToken(tokens, idx, options)
    
    def _render_wiki_link_close(self, renderer, tokens, idx, options, env):
        """Custom renderer for wiki link close"""
        return renderer.renderToken(tokens, idx, options)
    
    def validate_wiki_links(self, content: str, entity_lookup: Dict[str, str]) -> List[Dict]:
        """Validate wiki links against entity lookup"""
        issues = []
        links = self.extract_links(content)
        
        for link in links:
            if link['type'] == 'wiki':
                key = f"{link['entity_type']}:{link['name']}"
                if key not in entity_lookup:
                    issues.append({
                        'type': 'missing_entity',
                        'entity_type': link['entity_type'],
                        'name': link['name'],
                        'text': link['text']
                    })
        
        return issues
    
    def create_wiki_link(self, entity_type: str, name: str) -> str:
        """Create a wiki link string"""
        return f"[[{entity_type}:{name}]]"
    
    def strip_markdown(self, content: str) -> str:
        """Strip markdown formatting to get plain text"""
        # Remove headers
        content = re.sub(r'^#+\s*', '', content, flags=re.MULTILINE)
        
        # Remove bold/italic
        content = re.sub(r'\*\*([^*]+)\*\*', r'\1', content)
        content = re.sub(r'\*([^*]+)\*', r'\1', content)
        content = re.sub(r'__([^_]+)__', r'\1', content)
        content = re.sub(r'_([^_]+)_', r'\1', content)
        
        # Remove links
        content = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', content)
        
        # Remove code blocks
        content = re.sub(r'```[^`]*```', '', content, flags=re.DOTALL)
        content = re.sub(r'`([^`]+)`', r'\1', content)
        
        # Remove lists
        content = re.sub(r'^\s*[-*+]\s*', '', content, flags=re.MULTILINE)
        content = re.sub(r'^\s*\d+\.\s*', '', content, flags=re.MULTILINE)
        
        # Clean up whitespace
        content = re.sub(r'\n\s*\n', '\n\n', content)
        content = content.strip()
        
        return content
