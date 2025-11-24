#!/bin/bash

# VoiceKey Setup and Run Script
# This script checks for Python, creates a virtual environment, installs dependencies, and runs the app

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}===================================${NC}"
echo -e "${CYAN}   VoiceKey Setup & Run Script    ${NC}"
echo -e "${CYAN}===================================${NC}"
echo ""

# Check if Python is installed
echo -e "${BLUE}[1/5]${NC} Checking Python installation..."
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null
then
    echo -e "${RED}[ERROR]${NC} Python is not installed!"
    echo -e "${YELLOW}[INFO]${NC} Installing Python..."
    
    # Detect OS and install Python
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo -e "${YELLOW}[INFO]${NC} Detected Linux, using apt..."
        sudo apt update
        sudo apt install -y python3 python3-pip python3-venv
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo -e "${YELLOW}[INFO]${NC} Detected macOS, using Homebrew..."
        if ! command -v brew &> /dev/null; then
            echo -e "${YELLOW}[INFO]${NC} Installing Homebrew first..."
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
        fi
        brew install python3
    else
        echo -e "${RED}[ERROR]${NC} Unsupported OS: $OSTYPE"
        echo -e "${YELLOW}[INFO]${NC} Please install Python manually from https://www.python.org/downloads/"
        exit 1
    fi
    
    # Check again after installation
    if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
        echo -e "${RED}[ERROR]${NC} Python installation failed!"
        exit 1
    fi
else
    echo -e "${GREEN}[OK]${NC} Python is already installed"
fi

# Determine Python command
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
    PIP_CMD=pip3
else
    PYTHON_CMD=python
    PIP_CMD=pip
fi

echo -e "${GREEN}[OK]${NC} Using Python: $PYTHON_CMD"
$PYTHON_CMD --version
echo ""

# Check if virtual environment exists
echo -e "${BLUE}[2/5]${NC} Checking virtual environment..."
if [ ! -d ".venv" ]; then
    echo -e "${YELLOW}[INFO]${NC} Virtual environment not found. Creating new one..."
    $PYTHON_CMD -m venv .venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}[ERROR]${NC} Failed to create virtual environment!"
        exit 1
    fi
    echo -e "${GREEN}[OK]${NC} Virtual environment created successfully"
else
    echo -e "${GREEN}[OK]${NC} Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo -e "${BLUE}[3/5]${NC} Activating virtual environment..."
if [ ! -f ".venv/bin/activate" ]; then
    echo -e "${RED}[ERROR]${NC} Virtual environment activation script not found!"
    echo -e "${YELLOW}[INFO]${NC} Try deleting the .venv folder and run this script again."
    exit 1
fi
source .venv/bin/activate
echo -e "${GREEN}[OK]${NC} Virtual environment activated"
echo ""

# Upgrade pip
echo -e "${BLUE}[4/5]${NC} Upgrading pip..."
$PIP_CMD install --upgrade pip --quiet
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}[WARNING]${NC} Failed to upgrade pip, continuing anyway..."
else
    echo -e "${GREEN}[OK]${NC} Pip upgraded successfully"
fi
echo ""

# Install requirements
echo -e "${BLUE}[5/5]${NC} Installing dependencies..."
echo -e "${YELLOW}[INFO]${NC} This may take a few minutes on first run..."
echo ""
$PIP_CMD install -r requirements.txt
if [ $? -ne 0 ]; then
    echo ""
    echo -e "${RED}[ERROR]${NC} Failed to install dependencies!"
    echo -e "${YELLOW}[INFO]${NC} Please check your internet connection and try again."
    echo ""
    echo "If the error persists, try:"
    echo "  1. Delete the .venv folder: rm -rf .venv"
    echo "  2. Run this script again: ./run.sh"
    echo ""
    exit 1
fi
echo ""
echo -e "${GREEN}[OK]${NC} All dependencies installed successfully"
echo ""

echo -e "${CYAN}===================================${NC}"
echo -e "${CYAN}   🚀 Starting VoiceKey...         ${NC}"
echo -e "${CYAN}===================================${NC}"
echo ""
echo -e "${YELLOW}[INFO]${NC} Application is starting..."
echo -e "${YELLOW}[INFO]${NC} A floating window should appear shortly"
echo -e "${YELLOW}[INFO]${NC} Press Ctrl+C in this terminal to stop the app"
echo ""

# Run the application
$PYTHON_CMD main.py
APP_EXIT_CODE=$?

echo ""
if [ $APP_EXIT_CODE -ne 0 ]; then
    echo -e "${RED}[ERROR]${NC} Application exited with error code: $APP_EXIT_CODE"
    echo ""
    echo "Common issues:"
    echo "  - Microphone not accessible"
    echo "  - Missing dependencies"
    echo "  - Port already in use"
    echo ""
else
    echo -e "${GREEN}[INFO]${NC} Application closed normally"
fi

echo ""
echo "Press Enter to exit..."
read
