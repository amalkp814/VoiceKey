@echo off
REM VoiceKey Setup and Run Script for Windows
REM This script checks for Python, creates a virtual environment, installs dependencies, and runs the app

echo ===================================
echo    VoiceKey Setup ^& Run Script    
echo ===================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed!
    echo.
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
) else (
    echo [OK] Python is already installed
    python --version
)

echo.

REM Check if virtual environment exists
if not exist ".venv" (
    echo [SETUP] Creating virtual environment...
    python -m venv .venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate virtual environment
echo [SETUP] Activating virtual environment...
call .venv\Scripts\activate.bat

REM Upgrade pip
echo [SETUP] Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo [SETUP] Installing dependencies...
pip install -r requirements.txt

echo.
echo ===================================
echo    Starting VoiceKey...         
echo ===================================
echo.

REM Run the application
python main.py
