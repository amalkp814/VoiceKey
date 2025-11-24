# VoiceKey - AI-Powered Voice Typing Assistant

VoiceKey is a modern, high-performance voice typing application for Windows. It allows you to dictate text into any application using advanced speech recognition models, including Google Speech (online), Vosk (offline), and OpenAI Whisper (offline/local).

## Key Features

* **Universal Compatibility:** Types into any active window (Notepad, Word, Browser, IDEs, etc.).
* **Multi-Model Support:**
  * **Google Speech:** Fast, accurate online recognition.
  * **Vosk:** Lightweight offline recognition (Small & Large models).
  * **OpenAI Whisper:** State-of-the-art offline accuracy (Tiny, Base, Small, Medium, Large models).
* **Hybrid Chunking Engine:**
  * **Continuous Dictation:** Speak for hours without losing words.
  * **Smart Overlap:** Prevents cut-off words at chunk boundaries.
  * **Auto-Deduplication:** Removes repeated phrases caused by overlap.
  * **Instant Feedback:** Types as you speak (streaming-like experience).
* **Modern UI:**
  * **Floating Widget:** Always-on-top, unobtrusive overlay.
  * **System Tray Integration:** Minimizes to tray with status indication (Red/Green mic).
  * **Visual Feedback:** Real-time queue monitoring and typing preview.
* **Robustness:**
  * **Internet Fallback:** Automatically switches to offline models if internet drops.
  * **Thread-Safe:** Parallel listening, processing, and typing threads.

## Installation

1. **Prerequisites:**
    * Python 3.10 or higher.
    * A working microphone.

2. **Install Dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

3. **Run the Application:**

    ```bash
    python run.py
    ```

## Usage

1. **Start/Stop:** Click the microphone icon or use the hotkey (if configured) to toggle listening.
2. **Settings:** Click the gear icon to:
    * Select your preferred model (Whisper Tiny is default).
    * Adjust microphone sensitivity.
    * Change pause detection threshold (lower = faster chunking).
    * Select language (English, Spanish, French, etc.).
3. **Dictation:** Place your cursor in any text field and start speaking. VoiceKey will type for you.

## Models

* **Google:** Requires internet. Very fast.
* **Vosk:** Offline. "Small" is fast but less accurate. "Large" is accurate but heavy (1.8GB).
* **Whisper:** Offline.
  * **Tiny/Base:** Very fast, good accuracy.
  * **Small/Medium:** High accuracy, requires more RAM/CPU.
  * **Large:** Best accuracy, slow on CPU.
  * **.en models:** Optimized for English (faster/better).

## Troubleshooting

* **"Whisper library missing":** Run `pip install -U openai-whisper`.
* **"Vosk model missing":** The app will guide you to download models, or use Whisper which auto-downloads.
* **Microphone issues:** Check Windows Privacy settings to allow apps to access the mic.

## License

MIT License. Free to use and modify.
