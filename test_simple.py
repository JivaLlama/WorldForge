#!/usr/bin/env python3
"""
Simple test to verify Dear PyGui is working
"""
import dearpygui.dearpygui as dpg

def main():
    # Create context
    dpg.create_context()
    
    # Create viewport
    dpg.create_viewport(title="WorldForge Test", width=800, height=600)
    
    # Create a simple window
    with dpg.window(label="Test Window", width=400, height=300):
        dpg.add_text("Hello WorldForge!")
        dpg.add_button(label="Test Button", callback=lambda: print("Button clicked!"))
        dpg.add_input_text(label="Test Input", default_value="Type something...")
    
    # Setup and show
    dpg.setup_dearpygui()
    dpg.show_viewport()
    
    # Main loop
    while dpg.is_dearpygui_running():
        dpg.render_dearpygui_frame()
    
    # Cleanup
    dpg.destroy_context()

if __name__ == "__main__":
    main()
