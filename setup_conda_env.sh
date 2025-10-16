#!/bin/bash
# WorldForge Conda Environment Setup Script

echo "Setting up WorldForge conda environment..."
echo "========================================"

# Check if conda is installed
if ! command -v conda &> /dev/null; then
    echo "Error: conda is not installed or not in PATH"
    echo "Please install Anaconda or Miniconda first"
    exit 1
fi

# Create conda environment from environment.yml
echo "Creating conda environment from environment.yml..."
conda env create -f environment.yml

if [ $? -eq 0 ]; then
    echo "✅ Conda environment 'worldforge' created successfully!"
    echo ""
    echo "To activate the environment, run:"
    echo "  conda activate worldforge"
    echo ""
    echo "To deactivate the environment, run:"
    echo "  conda deactivate"
    echo ""
    echo "To remove the environment, run:"
    echo "  conda env remove -n worldforge"
else
    echo "❌ Failed to create conda environment"
    exit 1
fi
