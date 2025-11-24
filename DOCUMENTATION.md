# VoiceKey Technical Documentation

## Architecture Overview

VoiceKey uses a multi-threaded architecture to ensure non-blocking audio capture and processing.

### Core Components

1. **AudioEngine (`src/core/audio_engine.py`)**
    * **Listening Thread:** Uses `speech_recognition` to capture audio from the microphone in a background thread. It pushes raw audio chunks to a thread-safe `queue`.
    * **Processing Thread:** Consumes audio chunks from the queue. It handles:
        * **Model Inference:** Calls Google, Vosk, or Whisper APIs.
        * **Overlap Buffering:** Prepend the last 1.0s of audio to the current chunk to prevent word loss at boundaries.
        * **Deduplication:** Compares the start of the new text with the end of the previous text to remove overlaps.
    * **Typing Thread:** Simulates keystrokes using `pynput` to type text into the active window.

2. **User Interface (`src/ui/`)**
    * **MainWindow:** A frameless, always-on-top PyQt6 widget. Handles user interaction, status display, and settings management.
    * **SettingsDialog:** Provides configuration for models, languages, and thresholds.
    * **TrayIcon:** Manages the system tray presence and context menu.

### Key Algorithms

#### Hybrid Chunking & Overlap

To support continuous dictation:

1. **Chunking:** Audio is split based on silence (`pause_threshold=0.8s`) OR a hard time limit (`chunk_time_limit=15s`).
2. **Buffering:** A 1.0s rolling buffer of raw audio is maintained.
3. **Stitching:** `Current Chunk = Buffer + New Audio`.
4. **Deduplication:** The overlapping audio results in repeated text (e.g., "hello world" + "world how are you"). The `_deduplicate` method identifies "world" as the overlap and types only " how are you".

#### Internet Fallback

The `_ensure_model` method checks connectivity before starting. If Google (online) is selected but unreachable, it automatically switches to the best available offline model (Vosk or Whisper).

## Dependencies

* **PyQt6:** GUI framework.
* **SpeechRecognition:** Audio capture abstraction.
* **pyaudio:** Low-level audio I/O.
* **vosk:** Offline speech recognition (Kaldi-based).
* **openai-whisper:** Offline AI speech recognition (Transformer-based).
* **pynput:** Keyboard simulation.
* **pywin32:** Windows API integration (window styles, focus management).

## Directory Structure

```
voicekey/
├── assets/             # Icons and images
├── models/             # Downloaded Vosk models
├── src/
│   ├── core/           # Audio engine logic
│   ├── ui/             # PyQt6 windows and widgets
│   ├── utils/          # Helper functions
│   └── main.py         # Entry point
├── run.py              # Launcher script
├── requirements.txt    # Python dependencies
└── README.md           # User guide
```
