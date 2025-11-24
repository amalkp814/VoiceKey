@echo off
setlocal

:: VoiceKey Launcher
:: Checks for virtual environment and launches the application

set VENV_DIR=.venv
set PYTHON_EXE=%VENV_DIR%\Scripts\python.exe
set PIP_EXE=%VENV_DIR%\Scripts\pip.exe
set VOSK_MODEL_DIR=models\vosk-model-small-en-us-0.15
set VOSK_MODEL_URL=https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip

:: Check if venv exists
if not exist "%PYTHON_EXE%" (
    echo [INFO] Virtual environment not found. Creating one...
    python -m venv %VENV_DIR%
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment. Please install Python 3.10+.
        pause
        exit /b 1
    )
)

:: Always ensure pip is up-to-date
echo [INFO] Checking pip...
"%PYTHON_EXE%" -m pip install --upgrade pip --quiet

:: Always verify and install requirements
echo [INFO] Verifying dependencies...
"%PIP_EXE%" install -r requirements.txt --quiet
if errorlevel 1 (
    echo [WARNING] Some dependencies failed to install. The app may not work correctly.
    echo [INFO] Check WHISPER_TROUBLESHOOTING.md if you see Whisper errors.
)

:: Check if Vosk model exists, download if missing
if not exist "%VOSK_MODEL_DIR%" (
    echo [INFO] Vosk model not found. Downloading Vosk Small (40MB)...
    echo [INFO] This is a one-time download. Please wait...
    
    powershell -Command "try { Invoke-WebRequest -Uri '%VOSK_MODEL_URL%' -OutFile 'vosk-model-small.zip' -ErrorAction Stop; Write-Host '[INFO] Download complete. Extracting...'; Expand-Archive -Path 'vosk-model-small.zip' -DestinationPath 'models' -Force; Remove-Item 'vosk-model-small.zip'; Write-Host '[INFO] Vosk model installed successfully.' } catch { Write-Host '[ERROR] Failed to download Vosk model. Please download manually from:'; Write-Host '        %VOSK_MODEL_URL%'; Write-Host '        Extract to: %VOSK_MODEL_DIR%'; exit 1 }"
    
    if errorlevel 1 (
        echo [ERROR] Model download failed. See above for manual download instructions.
        pause
        exit /b 1
    )
)

:: Launch the application
echo [INFO] Starting VoiceKey...
"%PYTHON_EXE%" run.py

if errorlevel 1 (
    echo.
    echo [ERROR] Application crashed. Check voicekey.log for details.
    pause
)

endlocal
