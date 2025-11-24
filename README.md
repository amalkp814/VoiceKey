# VoiceKey

A minimalist, fast, and modular voice-to-text keyboard application for Windows.

## Features

- **Voice Typing**: Uses Google Speech Recognition for accurate text input.
- **Floating UI**: Always-on-top floating bar for easy access.
- **System Tray**: Minimizes to the system tray to save space.
- **Settings**: Adjustable opacity and "Always on Top" toggle.
- **Lightweight**: Built with PyQt6 and standard libraries.

## Installation

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:

```bash
python main.py
```

- Click the **Microphone** icon to start/stop listening.
- Use the **Settings** (gear icon) to adjust preferences.
- Close the window to minimize to the **System Tray**.

## Build Standalone EXE

To create a standalone executable:

1. Install PyInstaller:

   ```bash
   pip install pyinstaller
   ```

2. Run the build script:

   ```bash
   build_exe.bat
   ```

   Or manually:

   ```bash
   pyinstaller --noconsole --onefile --name "VoiceKey" --clean --collect-all speech_recognition main.py
   ```

3. The executable will be in the `dist` folder.
