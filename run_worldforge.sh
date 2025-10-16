#!/bin/bash
# WorldForge Launch Script

echo "Starting WorldForge..."
echo "======================"

# Check if dependencies are installed
echo "Checking dependencies..."
python3 -c "import dearpygui, yaml, markdown_it, PIL" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    pip3 install -r requirements.txt
fi

# Check if we're in a display environment
if [ -z "$DISPLAY" ]; then
    echo "Warning: No display environment detected. Make sure you're running in a GUI environment."
fi

# Start the application
echo "Launching WorldForge..."
echo "If you see a black window, try:"
echo "1. Check if the window is behind other windows"
echo "2. Try Alt+Tab to switch to the WorldForge window"
echo "3. The window should be titled 'WorldForge - Desktop Worldbuilding Application'"
echo ""

# Set environment variables to help with OpenGL issues
export MESA_GL_VERSION_OVERRIDE=3.3
export MESA_GLSL_VERSION_OVERRIDE=330
# export LIBGL_ALWAYS_SOFTWARE=1
# export PYTHONUNBUFFERED=1

# Launch WorldForge
echo "Launching WorldForge (Frontend Version)..."
python3 src/main_frontend.py
