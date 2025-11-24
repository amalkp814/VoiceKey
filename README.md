# VoiceKey

A minimalist, fast, and modern voice-to-text keyboard application for Windows.

## Features

- **Voice Typing**: Uses Google Speech Recognition for accurate text input.
- **Modern UI**: Dark theme with smooth animations and custom vector icons.
- **Text Preview**: See the last few words recognized in real-time.
- **Floating Window**: Always-on-top, draggable interface that doesn't steal focus.
- **System Tray**: Minimizes to tray for background operation.
- **Settings**: Adjustable opacity and "Always on Top" toggle.
- **Lightweight**: Built with PyQt6 and optimized for fast execution.

## Installation

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

### Windows

Double-click `run.bat` or run in terminal:

```cmd
run.bat
```

### Linux/macOS

```bash
chmod +x run.sh
./run.sh
```

These scripts will automatically:

- Check for Python installation
- Create a virtual environment
- Install all dependencies
- Run the application

## Manual Usage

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

## Documentation

- **[DOCUMENTATION.md](DOCUMENTATION.md)**: User guide and troubleshooting
- **[CODE_EXPLAIN.md](CODE_EXPLAIN.md)**: Technical architecture and code breakdown
- **[PROJECT_ABSTRACT.md](PROJECT_ABSTRACT.md)**: Project overview
- **[PROJECT_REPORT.md](PROJECT_REPORT.md)**: Detailed project report

## Version

Current version: **1.1.0**

## License

This project is for educational purposes.
