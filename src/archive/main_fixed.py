"""
WorldForge - Fixed Version
A version that avoids the hanging issue by using a simpler approach
"""
import dearpygui.dearpygui as dpg
import sys
import os
from pathlib import Path

# Set environment variables for compatibility
os.environ['MESA_GL_VERSION_OVERRIDE'] = '3.3'
os.environ['MESA_GLSL_VERSION_OVERRIDE'] = '330'
os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

def main():
    """Main application entry point"""
    print("Starting WorldForge (Fixed Version)...")
    
    try:
        # Initialize Dear PyGui
        print("Setting up Dear PyGui...")
        dpg.create_context()
        
        # Create viewport
        dpg.create_viewport(
            title="WorldForge - Desktop Worldbuilding Application",
            width=1200,
            height=800,
            resizable=True
        )
        
        # Apply theme
        print("Applying theme...")
        with dpg.theme() as global_theme:
            with dpg.theme_component(dpg.mvAll):
                dpg.add_theme_color(dpg.mvThemeCol_WindowBg, (40, 40, 40, 255))
                dpg.add_theme_color(dpg.mvThemeCol_Text, (255, 255, 255, 255))
                dpg.add_theme_color(dpg.mvThemeCol_Button, (60, 60, 60, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (80, 80, 80, 255))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (100, 100, 100, 255))
                dpg.add_theme_color(dpg.mvThemeCol_FrameBg, (50, 50, 50, 255))
                dpg.add_theme_color(dpg.mvThemeCol_Header, (70, 70, 70, 255))
                dpg.add_theme_color(dpg.mvThemeCol_HeaderHovered, (90, 90, 90, 255))
                dpg.add_theme_color(dpg.mvThemeCol_HeaderActive, (110, 110, 110, 255))
                dpg.add_theme_style(dpg.mvStyleVar_FrameRounding, 5)
                dpg.add_theme_style(dpg.mvStyleVar_WindowRounding, 5)
                dpg.add_theme_style(dpg.mvStyleVar_ChildRounding, 5)
                dpg.add_theme_style(dpg.mvStyleVar_PopupRounding, 5)
                dpg.add_theme_style(dpg.mvStyleVar_ScrollbarRounding, 5)
                dpg.add_theme_style(dpg.mvStyleVar_GrabRounding, 5)
                dpg.add_theme_style(dpg.mvStyleVar_TabRounding, 5)
        
        dpg.bind_theme(global_theme)
        
        # Create main window
        print("Creating main window...")
        with dpg.window(label="WorldForge", tag="main_window", width=1200, height=800):
            # Header
            dpg.add_text("WorldForge - Desktop Worldbuilding Application", bullet=True)
            dpg.add_separator()
            
            # Toolbar
            dpg.add_button(label="New World", callback=lambda: print("New World clicked"))
            dpg.add_same_line()
            dpg.add_button(label="Open World", callback=lambda: print("Open World clicked"))
            dpg.add_same_line()
            dpg.add_button(label="Save World", callback=lambda: print("Save World clicked"))
            dpg.add_separator()
            
            # Main content
            with dpg.group(horizontal=True):
                # Left sidebar
                with dpg.child_window(label="Navigation", width=300, height=600):
                    dpg.add_text("Navigation", bullet=True)
                    dpg.add_separator()
                    
                    dpg.add_button(label="Dashboard", width=280, callback=lambda: print("Dashboard clicked"))
                    dpg.add_button(label="Maps", width=280, callback=lambda: print("Maps clicked"))
                    dpg.add_button(label="Characters", width=280, callback=lambda: print("Characters clicked"))
                    dpg.add_button(label="Locations", width=280, callback=lambda: print("Locations clicked"))
                    dpg.add_button(label="Timeline", width=280, callback=lambda: print("Timeline clicked"))
                    
                    dpg.add_separator()
                    dpg.add_text("World Actions", bullet=True)
                    dpg.add_button(label="New World", width=280, callback=lambda: print("New World clicked"))
                    dpg.add_button(label="Open World", width=280, callback=lambda: print("Open World clicked"))
                    dpg.add_button(label="Save World", width=280, callback=lambda: print("Save World clicked"))
                
                # Main content area
                with dpg.child_window(label="Main Content", width=900, height=600):
                    dpg.add_text("Welcome to WorldForge!", bullet=True)
                    dpg.add_text("Your desktop worldbuilding application")
                    dpg.add_separator()
                    
                    dpg.add_text("Features:", bullet=True)
                    dpg.add_text("• Interactive Maps with Pins")
                    dpg.add_text("• Character Management")
                    dpg.add_text("• Location Hierarchy")
                    dpg.add_text("• Timeline and Events")
                    dpg.add_text("• Cross-module Integration")
                    
                    dpg.add_separator()
                    dpg.add_text("Getting Started:", bullet=True)
                    dpg.add_text("1. Create a new world or open an existing one")
                    dpg.add_text("2. Add maps and characters")
                    dpg.add_text("3. Build your world's story")
            
            # Status bar
            with dpg.group(horizontal=True):
                dpg.add_text("Ready")
                dpg.add_text("|")
                dpg.add_text("No world loaded")
        
        print("✓ Main window created successfully")
        
        # Setup Dear PyGui
        print("Setting up Dear PyGui...")
        dpg.setup_dearpygui()
        
        # Show viewport
        print("Showing viewport...")
        dpg.show_viewport()
        
        # Set primary window
        print("Setting primary window...")
        dpg.set_primary_window("main_window", True)
        
        # Start main loop
        print("Starting main loop...")
        while dpg.is_dearpygui_running():
            dpg.render_dearpygui_frame()
        
        print("Application closed")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if dpg.is_dearpygui_running():
            dpg.stop_dearpygui()
        dpg.destroy_context()

if __name__ == "__main__":
    main()

