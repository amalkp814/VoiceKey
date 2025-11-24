import speech_recognition as sr
from pynput.keyboard import Controller
import threading
from typing import Optional, Callable

class AudioEngine:
    """
    Handles the core audio processing logic for VoiceKey.
    
    Attributes:
        recognizer (sr.Recognizer): The speech recognition object.
        microphone (sr.Microphone): The microphone source.
        keyboard (Controller): The keyboard controller for typing text.
        stop_listening_func (Callable): Function to stop the background listener.
        is_listening (bool): Flag indicating if the engine is currently listening.
        is_calibrating (bool): Flag indicating if the engine is calibrating ambient noise.
        status_callback (Callable): Callback function to update UI status.
        _lock (threading.Lock): Thread lock for thread-safe operations.
    """

    def __init__(self, status_callback: Optional[Callable[[str, str], None]] = None):
        """
        Initialize the AudioEngine.

        Args:
            status_callback (Callable, optional): Function to call for status updates (text, color).
        """
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.keyboard = Controller()
        self.stop_listening_func: Optional[Callable] = None
        self.is_listening = False
        self.is_calibrating = False
        self.status_callback = status_callback
        self.preview_callback: Optional[Callable[[str], None]] = None
        self._lock = threading.Lock()

    def set_status_callback(self, callback: Callable[[str, str], None]):
        """Sets the status callback function."""
        self.status_callback = callback

    def set_preview_callback(self, callback: Callable[[str], None]):
        """Sets the preview callback function."""
        self.preview_callback = callback

    def calibrate(self):
        """
        Calibrates the microphone for ambient noise level.
        This should be run in a separate thread to avoid blocking the UI.
        """
        with self._lock:
            if self.is_listening:
                return

            self.is_calibrating = True
            self._update_status("Calibrating...", "#e6b800")
            
            try:
                with self.microphone as source:
                    # Tune these parameters for better responsiveness
                    self.recognizer.energy_threshold = 300  # Lower threshold for quiet speech
                    self.recognizer.dynamic_energy_threshold = True
                    self.recognizer.pause_threshold = 0.6   # Shorter pause to end phrase (default 0.8)
                    self.recognizer.phrase_threshold = 0.3  # Min seconds to be considered speech
                    self.recognizer.non_speaking_duration = 0.4 # Time of silence to consider end of phrase
                    
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                self._update_status("Ready", "#aaaaaa")
            except Exception as e:
                print(f"Calibration error: {e}")
                self._update_status("Error", "#ff4444")
            finally:
                self.is_calibrating = False

    def start(self):
        """Starts the background listening process."""
        # Prevent starting if calibrating or already listening
        if self.is_listening or self.is_calibrating:
            return
        
        with self._lock:
            if self.is_calibrating: 
                return
            self.is_listening = True
        
        self._update_status("Listening...", "#ffffff")
        
        try:
            self.stop_listening_func = self.recognizer.listen_in_background(self.microphone, self.process_audio)
        except Exception as e:
            print(f"Start listening error: {e}")
            self.is_listening = False
            self._update_status("Error", "#ff4444")

    def stop(self):
        """Stops the background listening process."""
        self.is_listening = False
        if self.stop_listening_func:
            self.stop_listening_func(wait_for_stop=False)
            self.stop_listening_func = None
        
        self._update_status("Paused", "#aaaaaa")

    def process_audio(self, recognizer: sr.Recognizer, audio: sr.AudioData):
        """
        Callback function to process captured audio.

        Args:
            recognizer (sr.Recognizer): The recognizer instance.
            audio (sr.AudioData): The captured audio data.
        """
        if not self.is_listening:
            return
            
        try:
            self._update_status("Processing...", "#4da6ff")
            
            # Using Google Web Speech API (Free, requires internet)
            text = recognizer.recognize_google(audio)
            
            if text:
                self.keyboard.type(text + " ")
                self._update_status("Listening...", "#ffffff")
                if self.preview_callback:
                    self.preview_callback(text)
                
        except sr.UnknownValueError:
            # Speech was unintelligible
            self._update_status("Listening...", "#ffffff")
        except sr.RequestError:
            # API was unreachable or unresponsive
            self._update_status("Offline/Error", "#ff4444")
        except Exception as e:
            print(f"Processing error: {e}")
            self._update_status("Error", "#ff4444")

    def _update_status(self, text: str, color: str):
        """Helper to safely call the status callback."""
        if self.status_callback:
            self.status_callback(text, color)
