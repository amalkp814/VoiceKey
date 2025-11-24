@echo off
setlocal

:: VoiceKey Builder
:: Packages the application into a standalone executable using PyInstaller

set VENV_DIR=.venv
set PYTHON_EXE=%VENV_DIR%\Scripts\python.exe
set PYINSTALLER=%VENV_DIR%\Scripts\pyinstaller.exe

:: Ensure venv exists
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Virtual environment not found. Run 'run.bat' first to set it up.
    pause
    exit /b 1
)

:: Install PyInstaller if missing
if not exist "%PYINSTALLER%" (
    echo [INFO] Installing PyInstaller...
    "%PYTHON_EXE%" -m pip install pyinstaller
)

:: Clean previous builds
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

:: Build the executable
echo [INFO] Building VoiceKey...
"%PYINSTALLER%" --noconfirm --onefile --windowed ^
    --name "VoiceKey" ^
    --icon "assets/tray_icon_red.png" ^
    --add-data "assets;assets" ^
    --add-data "models;models" ^
    --hidden-import "pynput.keyboard._win32" ^
    --hidden-import "pynput.mouse._win32" ^
    --hidden-import "whisper" ^
    --collect-all "whisper" ^
    --collect-all "vosk" ^
    run.py

if errorlevel 1 (
    echo [ERROR] Build failed.
    pause
    exit /b 1
)

echo [INFO] Build successful! Executable is in 'dist/VoiceKey.exe'.
pause
endlocal
