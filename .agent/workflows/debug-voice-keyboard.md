---
description: Debug voice keyboard issues
---

# Workflow: Debug Voice Keyboard Issues

This workflow helps diagnose and fix common voice keyboard problems.

## Step 1: Identify the Problem Category

Ask the user which category their issue falls into:

- **A**: Microphone not detected / Audio input issues
- **B**: Recognition not working / No text output
- **C**: Text typing issues / Wrong application
- **D**: UI freezing / Performance issues
- **E**: Crashes or errors

## Step 2: Run Diagnostic Tests

### For Category A (Microphone Issues)

```bash
# Test 1: List available microphones
python -c "import speech_recognition as sr; print('Available microphones:'); [print(f'{i}: {name}') for i, name in enumerate(sr.Microphone.list_microphone_names())]"

# Test 2: Check PyAudio
python -c "import pyaudio; p=pyaudio.PyAudio(); print(f'PyAudio devices: {p.get_device_count()}'); [print(f\"{i}: {p.get_device_info_by_index(i)['name']}\") for i in range(p.get_device_count())]"

# Test 3: Record and playback
python -c "import speech_recognition as sr; r=sr.Recognizer(); m=sr.Microphone(); print('Recording for 3 seconds...'); audio=r.record(m, duration=3); print('Done')"
```

**Common fixes:**

- Reinstall PyAudio: `pip uninstall pyaudio && pip install pyaudio`
- Or use pipwin: `pip install pipwin && pipwin install pyaudio`
- Check Windows Privacy Settings → Microphone permissions
- Set correct default microphone in Windows Sound Settings

### For Category B (Recognition Issues)

```bash
# Test 1: Basic recognition
python -c "import speech_recognition as sr; r=sr.Recognizer(); m=sr.Microphone(); print('Speak now...'); audio=r.listen(m, timeout=5); print('Processing...'); print(f'Result: {r.recognize_google(audio)}')"

# Test 2: Check internet connection
python -c "import urllib.request; urllib.request.urlopen('https://www.google.com', timeout=5); print('✓ Internet OK')"

# Test 3: Test Vosk offline mode
python -c "from vosk import Model; import os; models=os.listdir('models'); print(f'Vosk models: {models}')"
```

**Common fixes:**

- Check internet connection for Google API
- Calibrate microphone (run calibration in app)
- Adjust sensitivity in settings
- Switch to offline mode (Vosk) if internet issues
- Download Vosk model if missing

### For Category C (Typing Issues)

```bash
# Test 1: Basic typing
python -c "from pynput.keyboard import Controller; import time; print('Typing in 3 seconds...'); time.sleep(3); Controller().type('Test typing works')"

# Test 2: Check keyboard controller
python -c "from pynput.keyboard import Controller, Key; kb=Controller(); kb.press(Key.shift); kb.type('hello'); kb.release(Key.shift)"
```

**Common fixes:**

- Ensure cursor is in a text field
- Click on target application first
- Check if app requires admin rights (run VoiceKey as admin)
- Test with Notepad (simplest case)
- Verify pynput installation: `pip install --upgrade pynput`

### For Category D (Performance Issues)

```bash
# Test 1: Check running processes
python -c "import psutil; import os; p=psutil.Process(os.getpid()); print(f'CPU: {p.cpu_percent()}%'); print(f'Memory: {p.memory_info().rss / 1024 / 1024:.1f} MB')"

# Test 2: Profile the application
python -m cProfile -o profile.stats main.py
# Then analyze with: python -c "import pstats; p=pstats.Stats('profile.stats'); p.sort_stats('cumulative'); p.print_stats(20)"
```

**Common fixes:**

- Check for blocking operations on main thread
- Verify all long operations use threading
- Limit audio queue size
- Use smaller Vosk models
- Close other resource-intensive apps

### For Category E (Crashes)

```bash
# Run with debug output
python main.py --debug

# Check for error logs
# Look in: %APPDATA%\VoiceKey\logs\ or current directory
```

**Common fixes:**

- Check error messages in console
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check Python version (3.8+)
- Look for missing files (models, icons)
- Check file permissions

## Step 3: Examine Relevant Code

Based on the issue category, examine these files:

- **Microphone issues**: `src/core/audio_engine.py` (lines 20-50, calibration)
- **Recognition issues**: `src/core/audio_engine.py` (lines 206-254, process_audio)
- **Typing issues**: `src/core/audio_engine.py` (lines 256-274, _type_with_animation)
- **UI issues**: `src/ui/main_window.py`
- **Threading issues**: Look for `threading.Thread` calls without `daemon=True`

## Step 4: Apply Fix

### Common Code Fixes

**Fix 1: Add better error handling**

```python
try:
    # Risky operation
    text = recognizer.recognize_google(audio)
except sr.UnknownValueError:
    self._update_status("Couldn't understand", "orange")
    return
except sr.RequestError as e:
    self._update_status(f"API error: {e}", "red")
    self._fallback_to_offline()
    return
except Exception as e:
    logging.error(f"Unexpected error: {e}", exc_info=True)
    self._update_status("Error occurred", "red")
    return
```

**Fix 2: Ensure threading is non-blocking**

```python
# Bad - blocks UI
self.audio_engine.calibrate()

# Good - runs in background
thread = threading.Thread(target=self.audio_engine.calibrate, daemon=True)
thread.start()
```

**Fix 3: Add queue size limit**

```python
# Prevent memory buildup
self.audio_queue = queue.Queue(maxsize=10)

# In queue_audio:
try:
    self.audio_queue.put((recognizer, audio), block=False)
except queue.Full:
    # Skip this audio chunk if queue is full
    pass
```

## Step 5: Test the Fix

1. Run the application
2. Test the specific scenario that was failing
3. Monitor for errors
4. Verify performance is acceptable
5. Test edge cases (no internet, no microphone, etc.)

## Step 6: Document the Solution

Add to project documentation:

- What was the issue?
- What caused it?
- How was it fixed?
- How to prevent it in the future?

---

## Quick Diagnostic Script

Save this as `diagnose.py` and run when issues occur:

```python
#!/usr/bin/env python3
"""VoiceKey Diagnostic Tool"""

import sys
import os

def test_imports():
    print("Testing imports...")
    try:
        import PyQt6
        print("✓ PyQt6")
    except ImportError as e:
        print(f"✗ PyQt6: {e}")
    
    try:
        import speech_recognition as sr
        print("✓ speech_recognition")
    except ImportError as e:
        print(f"✗ speech_recognition: {e}")
    
    try:
        import pyaudio
        print("✓ pyaudio")
    except ImportError as e:
        print(f"✗ pyaudio: {e}")
    
    try:
        import pynput
        print("✓ pynput")
    except ImportError as e:
        print(f"✗ pynput: {e}")
    
    try:
        from vosk import Model
        print("✓ vosk")
    except ImportError as e:
        print(f"✗ vosk: {e}")

def test_microphone():
    print("\nTesting microphone...")
    try:
        import speech_recognition as sr
        mics = sr.Microphone.list_microphone_names()
        print(f"✓ Found {len(mics)} microphone(s):")
        for i, name in enumerate(mics):
            print(f"  {i}: {name}")
    except Exception as e:
        print(f"✗ Microphone test failed: {e}")

def test_recognition():
    print("\nTesting recognition (speak now)...")
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        m = sr.Microphone()
        
        with m as source:
            print("Listening for 3 seconds...")
            audio = r.listen(source, timeout=3, phrase_time_limit=5)
        
        print("Processing...")
        text = r.recognize_google(audio)
        print(f"✓ Recognized: '{text}'")
    except Exception as e:
        print(f"✗ Recognition failed: {e}")

def test_typing():
    print("\nTesting typing (will type in 3 seconds)...")
    try:
        from pynput.keyboard import Controller
        import time
        time.sleep(3)
        Controller().type("VoiceKey test")
        print("✓ Typing works")
    except Exception as e:
        print(f"✗ Typing failed: {e}")

def test_models():
    print("\nChecking Vosk models...")
    if os.path.exists('models'):
        models = os.listdir('models')
        if models:
            print(f"✓ Found models: {models}")
        else:
            print("✗ No models found in models/ directory")
    else:
        print("✗ models/ directory not found")

if __name__ == "__main__":
    print("VoiceKey Diagnostic Tool\n" + "="*50)
    test_imports()
    test_microphone()
    test_models()
    
    if "--full" in sys.argv:
        test_recognition()
        test_typing()
    else:
        print("\nRun with --full flag to test recognition and typing")
```

Run it:

```bash
# Basic diagnostics
python diagnose.py

# Full diagnostics (includes audio tests)
python diagnose.py --full
```
