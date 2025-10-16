#!/usr/bin/env python3
"""
Dear PyGui Demo Launcher

This file provides a simple way to launch the Dear PyGui demo
for exploring UI components and prototyping new features.

USAGE:
    python3 src/dpg_demo.py

LEARNING NOTES:
==============
The DPG demo is an excellent way to:
- Explore all available UI components
- See examples of advanced layouts
- Test styling and theming options
- Prototype new features before implementing them
- Learn about DPG's capabilities

FEATURES TO EXPLORE:
- Widgets: Buttons, inputs, sliders, plots, etc.
- Layouts: Groups, child windows, splitters
- Advanced: Node editor, tables, plots, 3D viewport
- Styling: Colors, fonts, themes
- Interactions: Callbacks, drag & drop, keyboard shortcuts
"""

import dearpygui.dearpygui as dpg
import dearpygui.demo as demo
import os
import sys

def setup_environment():
    """Set up environment variables for compatibility"""
    os.environ['MESA_GL_VERSION_OVERRIDE'] = '3.3'
    os.environ['MESA_GLSL_VERSION_OVERRIDE'] = '330'
    os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'
    os.environ['PYTHONUNBUFFERED'] = '1'

def main():
    """Launch the Dear PyGui demo"""
    print("Starting Dear PyGui Demo...")
    print("This will show all available UI components and examples.")
    print("Use this to explore DPG capabilities and prototype new features.")
    print("Press Ctrl+C or close the window to exit.")
    
    # Set up environment for compatibility
    setup_environment()
    
    # Initialize Dear PyGui
    dpg.create_context()
    
    # Create viewport
    dpg.create_viewport(
        title="Dear PyGui Demo - WorldForge Prototyping",
        width=1200,
        height=800,
        resizable=True
    )
    
    # Show the demo
    demo.show_demo()
    
    # Setup and run
    dpg.setup_dearpygui()
    dpg.show_viewport()
    dpg.start_dearpygui()
    dpg.destroy_context()

if __name__ == "__main__":
    main()
