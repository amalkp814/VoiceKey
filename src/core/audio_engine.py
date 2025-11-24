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
        
        # Queue for audio chunks to process independently
        import queue
        self.audio_queue = queue.Queue()
        self.processing_thread = None
        self.should_process = False
        
        # Recognition settings
        self.language = "en-US"  # Default language
        self.pause_threshold = 0.6
        self.energy_threshold = 200
        self.model_type = "google"  # "google", "vosk-small", "vosk-large"
        self.vosk_recognizer = None

    def set_status_callback(self, callback: Callable[[str, str], None]):
        """Sets the status callback function."""
        self.status_callback = callback

    def set_preview_callback(self, callback: Callable[[str], None]):
        """Sets the preview callback function."""
        self.preview_callback = callback
    
    def set_model(self, model_type: str):
        """Sets the recognition model type."""
        self.model_type = model_type
        
        # Initialize Vosk if needed
        if model_type.startswith("vosk"):
            self._init_vosk(model_type)
    
    def _init_vosk(self, model_type: str):
        """Initialize Vosk recognizer with specified model."""
        try:
            from vosk import Model, KaldiRecognizer
            import os
            
            # Determine model path
            model_name = "vosk-model-small-en-us-0.15" if model_type == "vosk-small" else "vosk-model-en-us-0.22"
            model_path = os.path.join(os.path.dirname(__file__), "..", "..", "models", model_name)
            
            if not os.path.exists(model_path):
                self._update_status(f"Model not found: {model_name}", "#ff4444")
                print(f"Vosk model not found at: {model_path}")
                print("Please download from https://alphacephei.com/vosk/models")
                return
            
            # Initialize Vosk
            self.vosk_model = Model(model_path)
            self.vosk_recognizer = KaldiRecognizer(self.vosk_model, 16000)
            self._update_status("Vosk model loaded", "#00ff00")
        except ImportError:
            self._update_status("Vosk not installed", "#ff4444")
            print("Install vosk: pip install vosk")
        except Exception as e:
            self._update_status("Vosk error", "#ff4444")
            print(f"Vosk initialization error: {e}")
    
    def set_language(self, language_code: str):
        """Sets the recognition language."""
        self.language = language_code
    
    def set_pause_threshold(self, threshold: float):
        """Sets the pause detection threshold."""
        self.pause_threshold = threshold
        if hasattr(self.recognizer, 'pause_threshold'):
            self.recognizer.pause_threshold = threshold
    
    def set_sensitivity(self, level: int):
        """Sets microphone sensitivity (1-5)."""
        # Map sensitivity level to energy threshold
        sensitivity_map = {
            1: 500,  # Very Low (less sensitive)
            2: 350,  # Low
            3: 200,  # Medium (default)
            4: 150,  # High
            5: 100   # Very High (most sensitive)
        }
        self.energy_threshold = sensitivity_map.get(level, 200)
        if hasattr(self.recognizer, 'energy_threshold'):
            self.recognizer.energy_threshold = self.energy_threshold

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
                    # Use configurable parameters
                    self.recognizer.energy_threshold = self.energy_threshold
                    self.recognizer.dynamic_energy_threshold = True
                    self.recognizer.pause_threshold = self.pause_threshold
                    self.recognizer.phrase_threshold = 0.2  # Accept short phrases
                    self.recognizer.non_speaking_duration = 0.4 # Quick detection of natural pauses
                    
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                self._update_status("Ready", "#aaaaaa")
            except Exception as e:
                print(f"Calibration error: {e}")
                self._update_status("Error", "#ff4444")
            finally:
                self.is_calibrating = False

    def start(self):
        """Starts the background listening process with queue-based processing."""
        # Prevent starting if calibrating or already listening
        if self.is_listening or self.is_calibrating:
            return
        
        with self._lock:
            if self.is_calibrating: 
                return
            self.is_listening = True
        
        self._update_status("Listening...", "#ffffff")
        
        # Start processing thread
        self.should_process = True
        if self.processing_thread is None or not self.processing_thread.is_alive():
            self.processing_thread = threading.Thread(target=self._process_queue, daemon=True)
            self.processing_thread.start()
        
        try:
            # Audio callback now just queues audio for processing
            self.stop_listening_func = self.recognizer.listen_in_background(
                self.microphone, 
                self._queue_audio
            )
        except Exception as e:
            print(f"Start listening error: {e}")
            self.is_listening = False
            self.should_process = False
            self._update_status("Error", "#ff4444")

    def stop(self):
        """Stops the background listening process."""
        self.is_listening = False
        self.should_process = False
        
        if self.stop_listening_func:
            self.stop_listening_func(wait_for_stop=False)
            self.stop_listening_func = None
        
        self._update_status("Paused", "#aaaaaa")

    def _queue_audio(self, recognizer: sr.Recognizer, audio: sr.AudioData):
        """Queues audio for processing without blocking recording."""
        if self.is_listening:
            self.audio_queue.put((recognizer, audio))

    def _process_queue(self):
        """Background thread that processes queued audio chunks."""
        while self.should_process:
            try:
                # Get audio from queue with timeout
                recognizer, audio = self.audio_queue.get(timeout=0.1)
                self.process_audio(recognizer, audio)
                self.audio_queue.task_done()
            except:
                # Queue empty or timeout, continue
                continue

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
            
            text = None
            
            # Use selected model
            if self.model_type == "google":
                # Google Web Speech API (Free, online, no sign-in)
                text = recognizer.recognize_google(audio, language=self.language)
            
            elif self.model_type.startswith("vosk") and self.vosk_recognizer:
                # Vosk (Offline, open-source)
                import json
                audio_data = audio.get_raw_data(convert_rate=16000, convert_width=2)
                
                if self.vosk_recognizer.AcceptWaveform(audio_data):
                    result = json.loads(self.vosk_recognizer.Result())
                    text = result.get("text", "")
                else:
                    partial = json.loads(self.vosk_recognizer.PartialResult())
                    text = partial.get("partial", "")
            
            if text and text.strip():
                # Type character by character for live feel
                self._type_with_animation(text)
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

    def _type_with_animation(self, text: str):
        """
        Types text character by character with a small delay for live typing feel.
        
        Args:
            text (str): The text to type.
        """
        import time
        
        # Type each character with a small delay
        for char in text:
            if not self.is_listening:  # Stop if user paused
                break
            self.keyboard.type(char)
            time.sleep(0.03)  # 30ms delay between characters (33 chars/sec) - more reliable
        
        # Add space after the word
        if self.is_listening:
            self.keyboard.type(" ")

    def _update_status(self, text: str, color: str):
        """Helper to safely call the status callback."""
        if self.status_callback:
            self.status_callback(text, color)
