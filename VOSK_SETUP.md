# VoiceKey - Vosk Model Setup

VoiceKey now defaults to **Vosk Small** for offline recognition (no PyTorch/Visual C++ dependencies required).

## Download Vosk Models

### Option 1: Vosk Small (Recommended - 40MB)

Fast and lightweight, good for most use cases.

1. Download: <https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip>
2. Extract the zip file.
3. Move the extracted folder to:

   ```
   D:\Hobby Projects\voicekey\models\vosk-model-small-en-us-0.15\
   ```

### Option 2: Vosk Large (1.8GB)

Higher accuracy, requires more RAM and CPU.

1. Download: <https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip>
2. Extract the zip file.
3. Move the extracted folder to:

   ```
   D:\Hobby Projects\voicekey\models\vosk-model-en-us-0.22\
   ```

## Verify Installation

Your `models/` folder should look like this:

```
voicekey/
└── models/
    └── vosk-model-small-en-us-0.15/
        ├── am/
        ├── conf/
        ├── graph/
        └── ivector/
```

## First Run

1. Run `run.bat`.
2. The app will start with Vosk Small as the default model.
3. If the model is missing, you'll see a status message. Download it using the links above.
4. You can switch models anytime in Settings.

## Switching to Whisper (Optional)

If you later install Visual C++ Redistributable, you can switch to Whisper models in Settings for better accuracy.
