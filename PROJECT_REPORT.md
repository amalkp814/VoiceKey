# Project Report: VoiceKey

## 1. Introduction

VoiceKey is a desktop application designed to enable voice typing in any text field on the Windows operating system. It addresses the need for a simple, accessible, and lightweight dictation tool that does not require complex setup or heavy system resources.

### 1.1 Problem Statement

Traditional voice recognition software is often bulky, expensive, or tied to specific ecosystems (e.g., Cortana, Siri). Users often need a quick way to dictate text into various applications without switching contexts or launching heavy programs.

### 1.2 Objectives

- Develop a lightweight desktop widget.
- Ensure compatibility with all text editors and input fields.
- Provide a minimalist and non-intrusive user interface.
- Implement accurate speech-to-text conversion.

## 2. Methodology

### 2.1 Technology Stack

- **Programming Language**: Python 3.x
- **GUI Framework**: PyQt6 (Qt for Python)
- **Speech Recognition**: Google Web Speech API (via `SpeechRecognition` library)
- **Input Simulation**: `pynput` library
- **Audio Capture**: `PyAudio`

### 2.2 System Architecture

The system follows a modular design pattern:

- **Core Engine**: Handles audio capture, noise calibration, and API communication. It runs on a separate thread to ensure the UI remains responsive.
- **User Interface**: A frameless, semi-transparent window that stays on top of other applications.
- **Input Controller**: Simulates physical keyboard presses based on the recognized text.

## 3. Implementation Details

### 3.1 Audio Processing

The `AudioEngine` class manages the microphone. It uses a background thread (`listen_in_background`) to continuously monitor audio. When speech is detected, it is sent to the Google Speech API. The result is returned as a string.

### 3.2 User Interface

The UI is built using PyQt6. It features a custom "glassmorphism" design with transparency and rounded corners.

- **Visual Feedback**: The microphone button changes color (Red for listening, Blue for processing) to give immediate feedback to the user.
- **Draggable Window**: Custom mouse event handling allows the user to drag the frameless window anywhere on the screen.

### 3.3 Persistence

The application uses `QSettings` to remember user preferences such as window position, opacity, and the "Always on Top" status, ensuring a personalized experience across sessions.

## 4. Results and Discussion

The resulting application is a highly responsive tool (under 50MB RAM usage) that accurately converts speech to text. The floating window design allows users to keep the tool accessible without obscuring their work. The integration with the system tray ensures it is always available but never in the way.

## 5. Conclusion

VoiceKey successfully demonstrates how modern Python libraries can be combined to create professional-grade desktop utilities. It fulfills the objective of providing a universal voice typing assistant that is both powerful and easy to use.

## 6. Future Scope

- **Offline Mode**: Integrating Vosk or Whisper for offline recognition.
- **Custom Commands**: Adding voice commands for punctuation or system actions (e.g., "New Line", "Delete").
- **Multi-language Support**: Allowing users to select different input languages.
