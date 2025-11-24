# Vosk Models Setup

VoiceKey supports offline speech recognition using Vosk models.

## Quick Setup

### Option 1: Google (Default - No Setup Required)

- Uses Google Speech API
- Requires internet connection
- No downloads needed
- Works immediately

### Option 2: Vosk Offline Models

#### Small Model (Recommended - 40MB)

1. Download: <https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip>
2. Extract to: `voicekey/models/vosk-model-small-en-us-0.15/`

#### Large Model (Better Accuracy - 1.8GB)

1. Download: <https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip>
2. Extract to: `voicekey/models/vosk-model-en-us-0.22/`

## Directory Structure

```
voicekey/
├── models/
│   ├── vosk-model-small-en-us-0.15/
│   │   ├── am/
│   │   ├── conf/
│   │   ├── graph/
│   │   └── ...
│   └── vosk-model-en-us-0.22/
│       ├── am/
│       ├── conf/
│       ├── graph/
│       └── ...
├── src/
└── ...
```

## How to Use

1. Run VoiceKey
2. Click Settings (gear icon)
3. Select Model:
   - **Google (Online - Fast)** - Default, no setup
   - **Vosk Small (Offline - 40MB)** - Fast, works offline
   - **Vosk Large (Offline - 1.8GB)** - Best accuracy, works offline

## More Languages

Vosk supports many languages! Download from:
<https://alphacephei.com/vosk/models>

Available languages:

- English, Spanish, French, German, Italian
- Russian, Portuguese, Chinese, Japanese
- And many more!

## Benefits of Offline Models

✅ Works without internet
✅ Faster (no network latency)
✅ More private (data stays local)
✅ Free and open-source
