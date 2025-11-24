@echo off
REM VoiceKey Setup and Run Script for Windows
REM This script checks for Python, creates a virtual environment, installs dependencies, and runs the app

color 0A
echo ===================================
echo    VoiceKey Setup ^& Run Script    
echo ===================================
echo.

REM Check if Python is installed
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Python is not installed!
    echo.
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    echo Press any key to open Python download page...
    pause >nul
    start https://www.python.org/downloads/
    exit /b 1
) else (
    echo [OK] Python is installed:
    python --version
    echo.
)

REM Check if virtual environment exists
echo [2/5] Checking virtual environment...
if not exist ".venv" (
    echo [INFO] Virtual environment not found. Creating new one...
    python -m venv .venv
    if %errorlevel% neq 0 (
        color 0C
        echo [ERROR] Failed to create virtual environment!
        echo Please ensure Python is properly installed.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created successfully
) else (
    echo [OK] Virtual environment already exists
)
echo.

REM Activate virtual environment
echo [3/5] Activating virtual environment...
if not exist ".venv\Scripts\activate.bat" (
    color 0C
    echo [ERROR] Virtual environment activation script not found!
    echo Try deleting the .venv folder and run this script again.
    pause
    exit /b 1
)
call .venv\Scripts\activate.bat
echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo [4/5] Upgrading pip...
python -m pip install --upgrade pip --quiet
if %errorlevel% neq 0 (
    color 0E
    echo [WARNING] Failed to upgrade pip, continuing anyway...
) else (
    echo [OK] Pip upgraded successfully
)
echo.

REM Install requirements
echo [5/5] Installing dependencies...
echo This may take a few minutes on first run...
echo.
pip install -r requirements.txt
if %errorlevel% neq 0 (
    color 0C
    echo.
    echo [ERROR] Failed to install dependencies!
    echo Please check your internet connection and try again.
    echo.
    echo If the error persists, try:
    echo   1. Delete the .venv folder
    echo   2. Run this script again
    echo.
    pause
    exit /b 1
)
echo.
echo [OK] All dependencies installed successfully
echo.

color 0B
echo ===================================
echo    Starting VoiceKey...         
echo ===================================
echo.
echo [INFO] Application is starting...
echo [INFO] A floating window should appear shortly
echo [INFO] Press Ctrl+C in this window to stop the app
echo.

REM Run the application
python main.py
set APP_EXIT_CODE=%errorlevel%

echo.
if %APP_EXIT_CODE% neq 0 (
    color 0C
    echo [ERROR] Application exited with error code: %APP_EXIT_CODE%
    echo.
    echo Common issues:
    echo   - Microphone not accessible
    echo   - Missing dependencies
    echo   - Port already in use
    echo.
) else (
    color 0A
    echo [INFO] Application closed normally
)

echo.
echo Press any key to exit...
pause >nul
