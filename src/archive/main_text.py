"""
WorldForge - Text Interface Version
A text-based version that works when Dear PyGui has issues
"""
import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

def show_menu():
    """Display the main menu"""
    print("\n" + "="*50)
    print("🌍 WorldForge - Desktop Worldbuilding Application")
    print("="*50)
    print()
    print("Main Menu:")
    print("1. Create New World")
    print("2. Open Existing World")
    print("3. Character Management")
    print("4. Map Management")
    print("5. Location Management")
    print("6. Timeline Management")
    print("7. Search & Integration")
    print("8. Settings")
    print("0. Exit")
    print()

def create_world():
    """Create a new world"""
    print("\n--- Create New World ---")
    world_name = input("Enter world name: ").strip()
    if not world_name:
        print("World name cannot be empty!")
        return
    
    world_path = Path(f"worlds/{world_name}")
    if world_path.exists():
        print(f"World '{world_name}' already exists!")
        return
    
    try:
        world_path.mkdir(parents=True, exist_ok=True)
        
        # Create basic world structure
        (world_path / "maps").mkdir(exist_ok=True)
        (world_path / "characters").mkdir(exist_ok=True)
        (world_path / "locations").mkdir(exist_ok=True)
        (world_path / "timeline").mkdir(exist_ok=True)
        
        # Create world config
        config_file = world_path / "world_config.yaml"
        with open(config_file, 'w') as f:
            f.write(f"""name: {world_name}
description: A new world for your stories
created: {os.popen('date').read().strip()}
version: 1.0
""")
        
        print(f"✅ World '{world_name}' created successfully!")
        print(f"   Location: {world_path.absolute()}")
        
    except Exception as e:
        print(f"❌ Error creating world: {e}")

def open_world():
    """Open an existing world"""
    print("\n--- Open World ---")
    
    worlds_dir = Path("worlds")
    if not worlds_dir.exists():
        print("No worlds directory found. Create a world first!")
        return
    
    worlds = [d for d in worlds_dir.iterdir() if d.is_dir()]
    if not worlds:
        print("No worlds found. Create a world first!")
        return
    
    print("Available worlds:")
    for i, world in enumerate(worlds, 1):
        print(f"{i}. {world.name}")
    
    try:
        choice = int(input("\nSelect world (number): ")) - 1
        if 0 <= choice < len(worlds):
            selected_world = worlds[choice]
            print(f"✅ Opened world: {selected_world.name}")
            print(f"   Location: {selected_world.absolute()}")
        else:
            print("Invalid selection!")
    except ValueError:
        print("Invalid input!")

def character_management():
    """Character management interface"""
    print("\n--- Character Management ---")
    print("1. List Characters")
    print("2. Create Character")
    print("3. Edit Character")
    print("4. Delete Character")
    print("0. Back to Main Menu")
    
    choice = input("\nSelect option: ").strip()
    
    if choice == "1":
        print("Character listing feature coming soon!")
    elif choice == "2":
        print("Character creation feature coming soon!")
    elif choice == "3":
        print("Character editing feature coming soon!")
    elif choice == "4":
        print("Character deletion feature coming soon!")
    elif choice == "0":
        return
    else:
        print("Invalid option!")

def map_management():
    """Map management interface"""
    print("\n--- Map Management ---")
    print("1. List Maps")
    print("2. Create Map")
    print("3. Edit Map")
    print("4. Delete Map")
    print("0. Back to Main Menu")
    
    choice = input("\nSelect option: ").strip()
    
    if choice == "1":
        print("Map listing feature coming soon!")
    elif choice == "2":
        print("Map creation feature coming soon!")
    elif choice == "3":
        print("Map editing feature coming soon!")
    elif choice == "4":
        print("Map deletion feature coming soon!")
    elif choice == "0":
        return
    else:
        print("Invalid option!")

def location_management():
    """Location management interface"""
    print("\n--- Location Management ---")
    print("Location management feature coming soon!")

def timeline_management():
    """Timeline management interface"""
    print("\n--- Timeline Management ---")
    print("Timeline management feature coming soon!")

def search_integration():
    """Search and integration interface"""
    print("\n--- Search & Integration ---")
    print("Search and integration features coming soon!")

def settings():
    """Settings interface"""
    print("\n--- Settings ---")
    print("Settings feature coming soon!")

def main():
    """Main application loop"""
    print("Starting WorldForge (Text Interface)...")
    print("Note: This is a text-based interface due to graphics compatibility issues.")
    print("The full GUI version requires Dear PyGui to work properly.")
    
    while True:
        show_menu()
        choice = input("Select option: ").strip()
        
        if choice == "1":
            create_world()
        elif choice == "2":
            open_world()
        elif choice == "3":
            character_management()
        elif choice == "4":
            map_management()
        elif choice == "5":
            location_management()
        elif choice == "6":
            timeline_management()
        elif choice == "7":
            search_integration()
        elif choice == "8":
            settings()
        elif choice == "0":
            print("\nThank you for using WorldForge! 🌍")
            break
        else:
            print("Invalid option! Please try again.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()

