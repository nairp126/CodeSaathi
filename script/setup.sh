#!/bin/bash

# CodeSaathi Platform Setup Script
# Sets up Python 3.14 development environment

set -e

echo "=========================================="
echo "CodeSaathi Platform Setup"
echo "=========================================="

# Check Python version
echo "Checking Python version..."
if ! command -v python3.14 &> /dev/null; then
    echo "Error: Python 3.14 is not installed."
    echo "Please install Python 3.14 first:"
    echo "  - Windows: Download from python.org"
    echo "  - macOS: brew install python@3.14"
    echo "  - Linux: sudo apt install python3.14 python3.14-venv"
    exit 1
fi

PYTHON_VERSION=$(python3.14 --version)
echo "Found: $PYTHON_VERSION"

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Removing..."
    rm -rf venv
fi

python3.14 -m venv venv
echo "Virtual environment created."

# Activate virtual environment
echo "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r ../requirements.txt

echo ""
echo "=========================================="
echo "Setup completed successfully!"
echo "=========================================="
echo ""
echo "To activate the virtual environment:"
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    echo "  venv\\Scripts\\activate"
else
    echo "  source venv/bin/activate"
fi
echo ""
echo "To deactivate:"
echo "  deactivate"
echo ""
echo "Next steps:"
echo "1. Configure AWS credentials: aws configure"
echo "2. Deploy infrastructure: cd infrastructure && ./deploy.sh dev"
echo "3. Start implementing Lambda functions (Task 2)"
