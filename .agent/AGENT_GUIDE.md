# Agent Guide: Building a Fail-Proof Voice Keyboard

## Mission Statement

This guide provides a comprehensive framework for AI agents assisting users in building, debugging, and maintaining a **fail-proof voice keyboard application**. The primary goal is to create a robust, reliable, and user-friendly voice-to-text input system that works seamlessly across all applications.

---

## Core Principles

### 1. **Reliability First**

- The application MUST work consistently, even in suboptimal conditions
- Graceful degradation when internet/services are unavailable
- Comprehensive error handling at every layer
- Never crash silently - always inform the user

### 2. **User Experience**

- Zero-friction operation (minimal clicks, maximum automation)
- Clear visual feedback for all states
- Non-intrusive design (doesn't steal focus)
- Works with ALL text input fields system-wide

### 3. **Performance**

- Low latency between speech and text output
- Minimal resource usage (CPU, memory, network)
- Responsive UI that never freezes
- Efficient threading and async operations

### 4. **Privacy & Accessibility**

- Offline mode available (Vosk models)
- No mandatory sign-ins or accounts
- Open-source and transparent
- Works for all users, including children

---

## Architecture Overview

### Essential Components

```
VoiceKey/
├── main.py                      # Entry point
├── src/
│   ├── core/
│   │   └── audio_engine.py      # Audio processing & recognition
│   └── ui/
│       ├── main_window.py       # Floating widget
│       ├── settings_dialog.py   # Configuration UI
│       ├── tray_icon.py         # System tray integration
│       └── styles.py            # UI styling
├── models/                      # Offline Vosk models
├── requirements.txt             # Dependencies
└── .agent/
    ├── AGENT_GUIDE.md          # This file
    └── workflows/              # Common workflows
```

### Technology Stack

**Required Libraries:**

- `PyQt6` - GUI framework (cross-platform, modern)
- `speech_recognition` - Unified API for speech services
- `pynput` - Cross-platform keyboard simulation
- `pyaudio` - Audio I/O
- `vosk` - Offline speech recognition
- `pywin32` (Windows) - Window management

**Speech Recognition Options:**

1. **Google Web Speech API** (online, free, high accuracy)
2. **Vosk** (offline, privacy-focused, good accuracy)
3. **Whisper** (optional, high accuracy, resource-intensive)

---

## Critical Implementation Details

### 1. Audio Engine (`src/core/audio_engine.py`)

#### Must-Have Features

**A. Dual Recognition Mode**

```python
class AudioEngine:
    def __init__(self):
        self.model_type = "google"  # or "vosk"
        self.recognizer = sr.Recognizer()
        self.vosk_recognizer = None  # Initialize when needed
        self.microphone = sr.Microphone()
```

**B. Robust Error Handling**

```python
def process_audio(self, recognizer, audio):
    try:
        # Primary recognition
        if self.model_type == "google":
            text = recognizer.recognize_google(audio, language=self.language)
        elif self.model_type == "vosk":
            text = self._recognize_vosk(audio)
        
        # Type the text
        self._type_text(text)
        
    except sr.UnknownValueError:
        # Speech was unintelligible - NOT an error, just no match
        self._update_status("Couldn't understand", "orange")
    except sr.RequestError as e:
        # Network/API error - fallback to offline
        self._update_status("Network error - switching to offline", "red")
        self._fallback_to_offline()
    except Exception as e:
        # Unexpected error - log and notify
        self._log_error(f"Unexpected error: {e}")
        self._update_status("Error occurred", "red")
```

**C. Queue-Based Processing**

```python
def start(self):
    """Non-blocking audio processing with queue"""
    self.audio_queue = queue.Queue()
    self.processing_thread = threading.Thread(target=self._process_queue, daemon=True)
    self.processing_thread.start()
    
    # Background listener adds to queue
    self.stop_listening = self.recognizer.listen_in_background(
        self.microphone, 
        self._queue_audio,
        phrase_time_limit=30
    )

def _queue_audio(self, recognizer, audio):
    """Add audio to queue without blocking recording"""
    self.audio_queue.put((recognizer, audio))

def _process_queue(self):
    """Process queued audio in background thread"""
    while self.is_running:
        try:
            recognizer, audio = self.audio_queue.get(timeout=1)
            self.process_audio(recognizer, audio)
        except queue.Empty:
            continue
```

**D. Adaptive Sensitivity**

```python
def calibrate(self):
    """Auto-adjust for ambient noise"""
    with self.calibration_lock:
        try:
            with self.microphone as source:
                self._update_status("Calibrating...", "blue")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                # Store baseline
                self.baseline_energy = self.recognizer.energy_threshold
                self._update_status("Ready", "green")
        except Exception as e:
            self._update_status("Calibration failed", "red")

def set_sensitivity(self, level: int):
    """User-adjustable sensitivity (1-5)"""
    # level 1 = least sensitive (loud environments)
    # level 5 = most sensitive (quiet speech)
    base = self.baseline_energy or 300
    multipliers = {1: 2.0, 2: 1.5, 3: 1.0, 4: 0.7, 5: 0.5}
    self.recognizer.energy_threshold = base * multipliers[level]
```

**E. Optimized Recognition Parameters**

```python
# Fine-tuned for responsive dictation
self.recognizer.pause_threshold = 0.6      # Faster phrase detection
self.recognizer.non_speaking_duration = 0.4 # Quick processing
self.recognizer.energy_threshold = 300      # Balanced sensitivity
self.recognizer.dynamic_energy_threshold = True  # Auto-adjust
```

#### Fail-Proof Checklist

- [ ] Thread-safe operations (use locks for shared state)
- [ ] Graceful fallback from online to offline mode
- [ ] Queue-based processing to prevent blocking
- [ ] Comprehensive exception handling
- [ ] Automatic calibration on start
- [ ] User-adjustable sensitivity
- [ ] Support for multiple languages
- [ ] Configurable pause detection
- [ ] Status callbacks for UI updates
- [ ] Clean shutdown (stop threads, release resources)

---

### 2. Main Window (`src/ui/main_window.py`)

#### Must-Have Features

**A. Non-Intrusive Design**

```python
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Frameless, always-on-top
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint |
            Qt.Tool  # Prevents taskbar icon
        )
        
        # Windows: Prevent focus stealing
        if sys.platform == 'win32':
            import win32gui, win32con
            hwnd = self.winId().__int__()
            win32gui.SetWindowLong(
                hwnd,
                win32con.GWL_EXSTYLE,
                win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) | 
                win32con.WS_EX_NOACTIVATE
            )
```

**B. Visual State Feedback**

```python
def update_status(self, status: str, color: str):
    """Update UI based on engine state"""
    states = {
        "Ready": ("🎤", "#6c757d"),      # Grey - idle
        "Listening": ("🎤", "#ffffff"),   # White - active
        "Processing": ("⏳", "#007bff"),  # Blue - working
        "Typing": ("⌨️", "#28a745"),     # Green - outputting
        "Error": ("⚠️", "#dc3545"),      # Red - problem
        "Offline": ("📴", "#ffc107")     # Yellow - no internet
    }
    
    icon, color_code = states.get(status, ("🎤", "#6c757d"))
    self.status_label.setText(icon)
    self.status_label.setStyleSheet(f"color: {color_code};")
```

**C. Text Preview**

```python
def update_preview(self, text: str):
    """Show last recognized text for confirmation"""
    # Show last 50 characters
    preview = text[-50:] if len(text) > 50 else text
    self.preview_label.setText(f"'{preview}'")
    
    # Fade out after 3 seconds
    QTimer.singleShot(3000, lambda: self.preview_label.setText(""))
```

**D. Persistent Settings**

```python
def save_settings(self):
    """Save window position and preferences"""
    settings = QSettings("VoiceKey", "VoiceKey")
    settings.setValue("geometry", self.saveGeometry())
    settings.setValue("model", self.audio_engine.model_type)
    settings.setValue("language", self.audio_engine.language)
    settings.setValue("sensitivity", self.sensitivity_level)

def load_settings(self):
    """Restore saved preferences"""
    settings = QSettings("VoiceKey", "VoiceKey")
    geometry = settings.value("geometry")
    if geometry:
        self.restoreGeometry(geometry)
    
    model = settings.value("model", "google")
    self.audio_engine.set_model(model)
```

#### Fail-Proof Checklist

- [ ] Frameless, draggable window
- [ ] Always-on-top (toggleable)
- [ ] No focus stealing (WS_EX_NOACTIVATE on Windows)
- [ ] Clear visual feedback for all states
- [ ] Text preview for confirmation
- [ ] Persistent window position
- [ ] Keyboard shortcuts (e.g., Ctrl+Space to toggle)
- [ ] Smooth animations (fade in/out)
- [ ] Accessible design (high contrast, clear icons)
- [ ] Responsive to engine state changes

---

### 3. Settings Dialog (`src/ui/settings_dialog.py`)

#### Must-Have Settings

**A. Recognition Settings**

```python
# Model Selection
- Google Web Speech (online, high accuracy)
- Vosk Small (offline, fast, lower accuracy)
- Vosk Large (offline, slower, high accuracy)

# Language Selection
- English (US)
- English (UK)
- Spanish
- French
- German
- [Add more as needed]
```

**B. Audio Settings**

```python
# Sensitivity (1-5 slider)
- 1: Least sensitive (noisy environments)
- 3: Balanced (default)
- 5: Most sensitive (quiet speech)

# Pause Detection (0.3-2.0 seconds)
- Lower: Faster response, may cut off words
- Higher: More complete phrases, slower response

# Calibration
- Auto-calibrate on start (checkbox)
- Manual calibrate button
```

**C. Behavior Settings**

```python
# Typing Mode
- Instant: Type as recognized
- Animated: Character-by-character (visual feedback)

# Auto-start
- Launch on Windows startup (checkbox)

# Always on Top
- Keep window above other apps (checkbox)
```

#### Fail-Proof Checklist

- [ ] All settings saved persistently
- [ ] Changes applied immediately (no restart needed)
- [ ] Clear descriptions for each option
- [ ] Sensible defaults
- [ ] Validation for numeric inputs
- [ ] Test/preview buttons where applicable

---

### 4. System Tray Integration (`src/ui/tray_icon.py`)

#### Must-Have Features

```python
class TrayIcon(QSystemTrayIcon):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Create icon
        self.setIcon(QIcon("icon.png"))
        self.setToolTip("VoiceKey - Voice Keyboard")
        
        # Context menu
        menu = QMenu()
        menu.addAction("Show Window", self.show_window)
        menu.addAction("Settings", self.open_settings)
        menu.addSeparator()
        menu.addAction("Start Listening", self.start_listening)
        menu.addAction("Stop Listening", self.stop_listening)
        menu.addSeparator()
        menu.addAction("Exit", self.exit_app)
        
        self.setContextMenu(menu)
        
        # Click to show
        self.activated.connect(self.on_tray_click)
    
    def on_tray_click(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.show_window()
```

#### Fail-Proof Checklist

- [ ] Visible icon in system tray
- [ ] Left-click to show/hide window
- [ ] Right-click context menu
- [ ] Quick start/stop listening
- [ ] Settings access
- [ ] Clean exit option
- [ ] Notifications for important events

---

## Debugging Workflow

### Common Issues and Solutions

#### 1. **Microphone Not Detected**

**Symptoms:**

- "No microphone found" error
- Application crashes on start

**Diagnosis:**

```python
# Test microphone availability
import speech_recognition as sr

def test_microphone():
    try:
        mic = sr.Microphone()
        with mic as source:
            print(f"✓ Microphone detected: {mic.device_index}")
            return True
    except Exception as e:
        print(f"✗ Microphone error: {e}")
        return False
```

**Solutions:**

- Check Windows sound settings (default recording device)
- Verify PyAudio installation: `pip install pyaudio` or `pipwin install pyaudio`
- Test with different microphone indices
- Check microphone permissions in Windows Privacy settings

#### 2. **Recognition Not Working**

**Symptoms:**

- No text appears after speaking
- "Couldn't understand" messages

**Diagnosis:**

```python
# Test recognition directly
def test_recognition():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Speak now...")
        audio = r.listen(source, timeout=5)
        
        try:
            text = r.recognize_google(audio)
            print(f"✓ Recognized: {text}")
        except sr.UnknownValueError:
            print("✗ Speech unintelligible")
        except sr.RequestError as e:
            print(f"✗ API error: {e}")
```

**Solutions:**

- Check internet connection (for Google API)
- Verify microphone sensitivity (calibrate)
- Reduce background noise
- Speak more clearly/loudly
- Switch to offline mode (Vosk)

#### 3. **Text Not Typing**

**Symptoms:**

- Recognition works but text doesn't appear
- Text appears in wrong application

**Diagnosis:**

```python
# Test keyboard simulation
from pynput.keyboard import Controller

def test_typing():
    keyboard = Controller()
    keyboard.type("Test typing")
```

**Solutions:**

- Ensure cursor is in a text field
- Check if application has focus
- Verify pynput installation
- Test with different applications (Notepad, browser)
- Check for admin permissions (some apps require elevated rights)

#### 4. **UI Freezing**

**Symptoms:**

- Window becomes unresponsive
- Can't click buttons

**Diagnosis:**

- Check if blocking operations are on main thread
- Look for missing `daemon=True` on threads

**Solutions:**

```python
# Always use threads for long operations
def calibrate_threaded(self):
    thread = threading.Thread(target=self.audio_engine.calibrate, daemon=True)
    thread.start()

# Use signals for thread-to-UI communication
class AudioEngine(QObject):
    status_changed = pyqtSignal(str, str)
    
    def _update_status(self, text, color):
        self.status_changed.emit(text, color)
```

#### 5. **High CPU/Memory Usage**

**Symptoms:**

- Fan spinning up
- System slowdown

**Diagnosis:**

- Profile with `cProfile` or `memory_profiler`
- Check for memory leaks (objects not released)

**Solutions:**

- Use queue-based processing (prevent audio backlog)
- Limit queue size: `queue.Queue(maxsize=10)`
- Release audio data after processing
- Use smaller Vosk models
- Implement timeout for recognition

---

## Testing Checklist

### Functional Tests

- [ ] **Microphone Detection**
  - Detects default microphone
  - Handles no microphone gracefully
  - Switches microphone when default changes

- [ ] **Speech Recognition**
  - Recognizes clear speech accurately
  - Handles multiple languages
  - Works in both online and offline modes
  - Handles background noise appropriately

- [ ] **Text Output**
  - Types text in Notepad
  - Types text in web browser (Google Docs, Gmail)
  - Types text in IDE (VS Code, PyCharm)
  - Types text in chat applications (Discord, Slack)
  - Handles special characters and punctuation

- [ ] **UI Responsiveness**
  - Window is draggable
  - Buttons respond immediately
  - No freezing during calibration
  - No freezing during recognition
  - Animations are smooth

- [ ] **Settings Persistence**
  - Window position saved and restored
  - Model selection persists
  - Language selection persists
  - Sensitivity level persists

- [ ] **System Tray**
  - Icon appears in tray
  - Window minimizes to tray
  - Tray menu works
  - Notifications appear

### Edge Case Tests

- [ ] **No Internet Connection**
  - Switches to offline mode automatically
  - Shows appropriate status message
  - Continues working with Vosk

- [ ] **Rapid Start/Stop**
  - Can toggle listening quickly
  - No crashes or hangs
  - Resources released properly

- [ ] **Long Running**
  - Runs for hours without issues
  - No memory leaks
  - No performance degradation

- [ ] **Multiple Instances**
  - Handles second instance gracefully
  - Shows warning or brings first instance to front

- [ ] **System Sleep/Wake**
  - Recovers after system sleep
  - Reinitializes microphone if needed

---

## Performance Optimization

### 1. **Reduce Latency**

```python
# Optimize recognition parameters
recognizer.pause_threshold = 0.5        # Shorter pause = faster response
recognizer.non_speaking_duration = 0.3  # Quick processing trigger

# Use phrase_time_limit to prevent long waits
recognizer.listen(source, phrase_time_limit=10)
```

### 2. **Minimize Resource Usage**

```python
# Use smaller Vosk models for offline mode
# vosk-model-small-en-us-0.15 (40MB) vs vosk-model-en-us-0.22 (1.8GB)

# Limit audio queue size
self.audio_queue = queue.Queue(maxsize=5)

# Use daemon threads (auto-cleanup)
thread = threading.Thread(target=self.worker, daemon=True)
```

### 3. **Optimize UI Updates**

```python
# Batch UI updates
def update_preview(self, text):
    # Only update if text changed significantly
    if len(text) - len(self.last_preview) > 10:
        self.preview_label.setText(text[-50:])
        self.last_preview = text

# Use QTimer for debouncing
self.update_timer = QTimer()
self.update_timer.setSingleShot(True)
self.update_timer.timeout.connect(self._do_update)
```

---

## Deployment Guide

### Building Standalone Executable

**Using PyInstaller:**

```bash
# Install PyInstaller
pip install pyinstaller

# Create spec file (one-time)
pyi-makespec --name VoiceKey --windowed --icon=icon.ico main.py

# Edit VoiceKey.spec to include data files
a = Analysis(
    ['main.py'],
    datas=[
        ('models', 'models'),  # Include Vosk models
        ('icon.png', '.'),
    ],
    ...
)

# Build
pyinstaller VoiceKey.spec
```

**Optimization:**

```python
# In spec file
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='VoiceKey',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Compress with UPX
    console=False,  # No console window
    icon='icon.ico'
)
```

### Distribution Checklist

- [ ] Test executable on clean Windows install
- [ ] Include README with setup instructions
- [ ] Include offline models or download script
- [ ] Create installer (NSIS, Inno Setup)
- [ ] Code signing certificate (optional, for trust)
- [ ] Auto-update mechanism (optional)

---

## Agent Interaction Guidelines

### When User Reports a Bug

1. **Gather Information**
   - What were they doing when it happened?
   - Error messages or symptoms?
   - Can they reproduce it?

2. **Reproduce Locally**
   - Ask user to run diagnostic tests
   - Check logs if available

3. **Isolate the Issue**
   - Test individual components
   - Use minimal reproduction case

4. **Fix and Verify**
   - Implement fix
   - Test thoroughly
   - Ask user to confirm

### When User Requests a Feature

1. **Understand the Need**
   - Why do they want this?
   - What problem does it solve?

2. **Design the Solution**
   - How does it fit into existing architecture?
   - What are the edge cases?

3. **Implement Incrementally**
   - Start with core functionality
   - Add polish later
   - Test at each step

4. **Document**
   - Update user documentation
   - Add code comments
   - Update this guide if needed

### When User Wants to Improve Performance

1. **Measure First**
   - Profile the application
   - Identify bottlenecks
   - Get baseline metrics

2. **Optimize Strategically**
   - Focus on biggest impact
   - Don't over-optimize
   - Maintain code clarity

3. **Verify Improvement**
   - Re-measure performance
   - Ensure no regressions
   - Get user feedback

---

## Best Practices Summary

### Code Quality

- **Type Hints**: Use Python type hints for clarity
- **Docstrings**: Document all public methods
- **Error Handling**: Never let exceptions crash the app
- **Logging**: Use proper logging (not just print statements)
- **Testing**: Write unit tests for core logic

### User Experience

- **Feedback**: Always show what's happening
- **Responsiveness**: Never block the UI thread
- **Forgiveness**: Handle user errors gracefully
- **Consistency**: Predictable behavior
- **Accessibility**: Consider all users

### Maintenance

- **Version Control**: Use Git with meaningful commits
- **Changelog**: Document changes between versions
- **Dependencies**: Pin versions in requirements.txt
- **Documentation**: Keep docs up-to-date
- **Refactoring**: Improve code regularly

---

## Quick Reference Commands

### Development

```bash
# Setup environment
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Run application
python main.py

# Run with debug logging
python main.py --debug

# Build executable
pyinstaller VoiceKey.spec
```

### Testing

```bash
# Test microphone
python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"

# Test recognition
python -c "import speech_recognition as sr; r=sr.Recognizer(); m=sr.Microphone(); audio=r.listen(m); print(r.recognize_google(audio))"

# Test typing
python -c "from pynput.keyboard import Controller; Controller().type('test')"
```

### Debugging

```bash
# Check PyAudio
python -c "import pyaudio; p=pyaudio.PyAudio(); print(f'{p.get_device_count()} devices')"

# Check Vosk models
python -c "import os; print(os.listdir('models'))"

# Memory profiling
python -m memory_profiler main.py
```

---

## Conclusion

This guide provides a comprehensive framework for building a fail-proof voice keyboard. The key to success is:

1. **Robust error handling** at every layer
2. **Clear user feedback** for all states
3. **Efficient threading** to prevent UI freezing
4. **Graceful degradation** when services fail
5. **Thorough testing** of all scenarios

When in doubt, prioritize **reliability** over features. A simple app that works perfectly is better than a feature-rich app that crashes.

---

## Additional Resources

- [SpeechRecognition Documentation](https://github.com/Uberi/speech_recognition)
- [PyQt6 Documentation](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [Vosk API Documentation](https://alphacephei.com/vosk/)
- [Pynput Documentation](https://pynput.readthedocs.io/)

---

**Last Updated:** 2025-11-24
**Version:** 1.0
**Maintained by:** VoiceKey Development Team
