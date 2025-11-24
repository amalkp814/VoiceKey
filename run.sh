#!/bin/bash

# VoiceKey Setup and Run Script
# This script checks for Python, creates a virtual environment, installs dependencies, and runs the app

echo "==================================="
echo "   VoiceKey Setup & Run Script    "
echo "==================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null
then
    echo "❌ Python is not installed!"
    echo "📥 Installing Python..."
    
    # Detect OS and install Python
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt update
        sudo apt install -y python3 python3-pip python3-venv
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if ! command -v brew &> /dev/null; then
            echo "Installing Homebrew first..."
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
        fi
        brew install python3
    else
        echo "⚠️  Please install Python manually from https://www.python.org/downloads/"
        exit 1
    fi
else
    echo "✅ Python is already installed"
fi

# Determine Python command
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
else
    PYTHON_CMD=python
fi

echo "🐍 Using Python: $PYTHON_CMD"
$PYTHON_CMD --version
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    $PYTHON_CMD -m venv .venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "==================================="
echo "   🚀 Starting VoiceKey...         "
echo "==================================="
echo ""

# Run the application
python main.py
