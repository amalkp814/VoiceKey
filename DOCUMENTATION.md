# VoiceKey Documentation

## Introduction

VoiceKey is a lightweight, floating voice-to-text assistant for Windows. It allows you to dictate text into any application using your microphone.

## Installation

### Prerequisites

- Windows 10 or 11
- Python 3.8 or higher
- Internet connection (for Google Speech API)

### Setup

1. Clone or download the repository.
2. Open a terminal in the project folder.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Usage Guide

### Starting the App

Run the application using Python:

```bash
python main.py
```

Or run the `VoiceKey.exe` if you have built the standalone version.

### Interface

- **Microphone Icon**:
  - **Grey**: Ready/Paused.
  - **White**: Listening.
  - **Blue**: Processing audio.
- **Text Preview**: Shows the last few words recognized for confirmation.
- **Settings (Gear Icon)**: Opens the configuration menu.
- **Close (X)**: Minimizes the app to the system tray.

### Dictation

1. Click the microphone icon to start listening.
2. Place your cursor in any text field (Word, Notepad, Browser, etc.).
3. Speak clearly. The text will appear automatically.
4. The preview label shows the last few words for confirmation.
5. Click the microphone again to pause.

### System Tray

When you close the main window, VoiceKey keeps running in the background.

- Look for the icon in your system tray (bottom right).
- **Left Click**: Restore the window.
- **Right Click**: Open menu (Show, Settings, Exit).

## Troubleshooting

### Microphone Not Working

- Ensure your default microphone is set correctly in Windows Settings.
- Check if another app is using the microphone exclusively.

### "Offline/Error" Status

- Check your internet connection. The Google Speech API requires online access.
- If the API is unreachable, the app will notify you.

### Application Crashes on Start

- Ensure you have `pyaudio` installed correctly.
- Try running `pip install pipwin` and then `pipwin install pyaudio` if standard installation fails.

### Focus Issues

- The app uses WS_EX_NOACTIVATE to prevent stealing focus from your text editor.
- If text isn't appearing, ensure your cursor is in an active text field.

## Building from Source

To create a standalone `.exe` file:

1. Install PyInstaller: `pip install pyinstaller`
2. Run `build_exe.bat`.
3. Find the executable in the `dist` folder.
