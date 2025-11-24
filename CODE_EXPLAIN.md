# Code Explanation

This document provides a detailed technical breakdown of the VoiceKey application.

## Architecture

VoiceKey follows a modular architecture, separating the core logic from the user interface.

### Directory Structure

```
voicekey/
├── main.py                 # Application entry point
├── src/
│   ├── core/               # Business logic
│   │   └── audio_engine.py # Speech recognition & typing
│   └── ui/                 # User Interface
│       ├── main_window.py  # Main floating widget
│       ├── settings_dialog.py # Settings window
│       ├── tray_icon.py    # System tray integration
│       └── styles.py       # CSS-like styling
```

## Core Components

### 1. Audio Engine (`src/core/audio_engine.py`)

The `AudioEngine` class is the heart of the application. It handles:

- **Microphone Initialization**: Uses `speech_recognition` to access the default microphone.
- **Calibration**: Adjusts for ambient noise levels to improve accuracy. This is thread-safe to prevent UI freezing.
- **Background Listening**: Runs the listening loop in a separate thread using `listen_in_background`.
- **Processing**: Converts audio to text using Google's Web Speech API.
- **Typing**: Simulates keystrokes using `pynput` to insert text into the active window.

**Key Methods:**

- `start()`: Begins the listening thread.
- `stop()`: Stops the listening thread.
- `calibrate()`: Adjusts for noise (blocking operation, run in thread).
- `process_audio()`: Callback that receives audio data and performs recognition.

### 2. Main Window (`src/ui/main_window.py`)

The `MainWindow` class defines the floating UI.

- **Frameless Window**: Uses `Qt.FramelessWindowHint` for a custom look.
- **Always on Top**: Can be toggled to stay above other windows.
- **Draggable**: Implements custom mouse events (`mousePressEvent`, `mouseMoveEvent`) to allow moving the window.
- **Signals**: Uses `pyqtSignal` to receive updates from the `AudioEngine` thread and update the UI safely.
- **Persistence**: Uses `QSettings` to save and load user preferences (position, opacity, etc.).

### 3. System Tray (`src/ui/tray_icon.py`)

Manages the application's lifecycle when minimized.

- **Background Operation**: The app continues running in the tray when the main window is closed.
- **Context Menu**: Provides options to Show, Open Settings, or Exit.

## Libraries Used

- **PyQt6**: For the Graphical User Interface.
- **SpeechRecognition**: Wrapper for various speech APIs.
- **PyAudio**: Low-level audio input/output.
- **Pynput**: For simulating keyboard input.
