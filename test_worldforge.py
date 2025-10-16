#!/usr/bin/env python3
"""
Test script for WorldForge
Basic functionality testing
"""
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from core.world import World
from core.database import Database
from managers.character_manager import CharacterManager
from managers.map_manager import MapManager
from utils.file_handler import FileHandler


def test_world_creation():
    """Test world creation"""
    print("Testing world creation...")
    
    try:
        # Create test world
        world_path = Path(__file__).parent / "test_world"
        world = World.create(str(world_path), "Test World")
        
        print(f"✓ World created: {world.config.get('name')}")
        print(f"✓ World path: {world.world_path}")
        print(f"✓ Database created: {world.db_path.exists()}")
        
        # Cleanup
        world.close()
        return True
        
    except Exception as e:
        print(f"✗ World creation failed: {e}")
        return False


def test_database_operations():
    """Test database operations"""
    print("\nTesting database operations...")
    
    try:
        # Create test database
        db_path = Path(__file__).parent / "test.db"
        db = Database(str(db_path))
        
        # Test entity creation
        entity_uuid = db.create_entity("character", "Test Character", "/test/path.md")
        print(f"✓ Entity created: {entity_uuid}")
        
        # Test entity retrieval
        entity = db.get_entity(entity_uuid)
        print(f"✓ Entity retrieved: {entity['name']}")
        
        # Test search
        results = db.search_entities("Test")
        print(f"✓ Search results: {len(results)} found")
        
        # Cleanup
        db.close()
        db_path.unlink()
        return True
        
    except Exception as e:
        print(f"✗ Database operations failed: {e}")
        return False


def test_character_manager():
    """Test character manager"""
    print("\nTesting character manager...")
    
    try:
        # Create test world with unique name
        world_path = Path(__file__).parent / "test_world_char"
        world = World.create(str(world_path), "Test Character World")
        
        # Create character manager
        char_manager = CharacterManager(world.database, str(world.world_path))
        
        # Test character creation
        char_uuid = char_manager.create_character("Test Character")
        print(f"✓ Character created: {char_uuid}")
        
        # Test character loading
        character = char_manager.load_character(char_uuid)
        print(f"✓ Character loaded: {character['name']}")
        
        # Test character list
        characters = char_manager.get_all_characters()
        print(f"✓ Character list: {len(characters)} characters")
        
        # Cleanup
        world.close()
        return True
        
    except Exception as e:
        print(f"✗ Character manager failed: {e}")
        return False


def test_file_handling():
    """Test file handling utilities"""
    print("\nTesting file handling...")
    
    try:
        # Test YAML parsing
        test_yaml = """
name: Test Character
race: Human
class: Fighter
level: 1
"""
        test_file = Path(__file__).parent / "test_character.md"
        test_file.write_text(f"---\n{test_yaml}---\n\nThis is a test character.")
        
        # Parse file
        frontmatter, content = FileHandler.parse_entity_file(str(test_file))
        print(f"✓ File parsed: {frontmatter.get('name')}")
        print(f"✓ Content: {content[:50]}...")
        
        # Cleanup
        test_file.unlink()
        return True
        
    except Exception as e:
        print(f"✗ File handling failed: {e}")
        return False


def cleanup_test_files():
    """Cleanup test files"""
    print("\nCleaning up test files...")
    
    try:
        # Remove test world directories
        test_worlds = [
            Path(__file__).parent / "test_world",
            Path(__file__).parent / "test_world_char"
        ]
        
        for test_world in test_worlds:
            if test_world.exists():
                import shutil
                shutil.rmtree(test_world)
                print(f"✓ Test world directory removed: {test_world.name}")
        
        # Remove test database
        test_db = Path(__file__).parent / "test.db"
        if test_db.exists():
            test_db.unlink()
            print("✓ Test database removed")
        
        return True
        
    except Exception as e:
        print(f"✗ Cleanup failed: {e}")
        return False


def main():
    """Run all tests"""
    print("WorldForge Test Suite")
    print("=" * 50)
    
    tests = [
        test_world_creation,
        test_database_operations,
        test_character_manager,
        test_file_handling
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\nTest Results: {passed}/{total} passed")
    
    # Cleanup
    cleanup_test_files()
    
    if passed == total:
        print("✓ All tests passed!")
        return 0
    else:
        print("✗ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
