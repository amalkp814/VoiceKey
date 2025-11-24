# VoiceKey - Whisper Troubleshooting Guide

## Issue: "WinError 1114: DLL initialization failed"

This error occurs when PyTorch cannot load its C++ dependencies. Here are the solutions:

### Solution 1: Install Visual C++ Redistributable (Recommended)

1. Download and install: <https://aka.ms/vs/17/release/vc_redist.x64.exe>
2. Restart your computer.
3. Run `run.bat` again.

### Solution 2: Use Vosk Instead (Lightweight Alternative)

If you don't want to install Visual C++, use Vosk for offline recognition:

1. Download a Vosk model:
   - Small (40MB): <https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip>
   - Large (1.8GB): <https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip>

2. Extract the zip to `models/` folder:

   ```
   voicekey/
   └── models/
       └── vosk-model-small-en-us-0.15/
   ```

3. Open Settings in VoiceKey and select "Vosk Small" or "Vosk Large".

### Solution 3: Use faster-whisper (Alternative Whisper)

This is a more efficient Whisper implementation that may work better:

```bash
.venv\Scripts\pip.exe uninstall -y openai-whisper torch
.venv\Scripts\pip.exe install faster-whisper
```

Then modify `src/core/audio_engine.py` to use `faster-whisper` instead.

### Solution 4: Downgrade PyTorch

We're currently trying PyTorch 2.1.2 which has better compatibility. Wait for the installation to complete.

### Verification

After applying any solution, test with:

```bash
.venv\Scripts\python.exe -c "import whisper; print('Success')"
```

If it prints "Success", restart VoiceKey.
