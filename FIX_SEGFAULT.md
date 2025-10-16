# Fixing the Segmentation Fault Issue

## Problem
WorldForge is experiencing a segmentation fault when running Dear PyGui, which causes the black window issue.

## Root Cause
Dear PyGui version 2.1.0 has compatibility issues with some Linux systems, particularly with certain display drivers or window managers.

## Solutions

### Solution 1: Downgrade Dear PyGui (Recommended)
```bash
pip3 uninstall dearpygui
pip3 install dearpygui==1.10.1
```

### Solution 2: Use Alternative GUI Framework
If Dear PyGui continues to have issues, we can switch to:
- tkinter (built into Python)
- PyQt5/PySide2
- wxPython

### Solution 3: System-level Fixes
```bash
# Install additional dependencies
sudo apt-get update
sudo apt-get install libgl1-mesa-glx libglib2.0-0

# Set environment variables
export MESA_GL_VERSION_OVERRIDE=3.3
export MESA_GLSL_VERSION_OVERRIDE=330
```

### Solution 4: Use Virtual Display
```bash
# Install virtual display
sudo apt-get install xvfb

# Run with virtual display
xvfb-run -a python3 src/main.py
```

## Testing the Fix
After applying any solution, test with:
```bash
python3 test_simple.py
```

If this works without segfault, the main application should work too.

## Alternative: Web-based Version
If GUI continues to have issues, we can create a web-based version using:
- Flask + HTML/CSS/JavaScript
- Streamlit
- Gradio

This would run in a web browser instead of a native GUI.

