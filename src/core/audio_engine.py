import speech_recognition as sr
from pynput.keyboard import Controller
import threading
import queue
import os
import json
import numpy as np
import urllib.request
import logging
from typing import Optional, Callable

# Optional dependencies – lazy loaded when needed
try:
    from vosk import Model as VoskModel, KaldiRecognizer
except ImportError:
    VoskModel = None
    KaldiRecognizer = None

try:
    import whisper
except (ImportError, OSError, Exception) as e:
    print(f"Warning: Whisper import failed: {e}")
    whisper = None

logger = logging.getLogger(__name__)

class AudioEngine:
    """Core audio processing engine supporting Google Speech, Vosk and Whisper.

    * Google – online (default)
    * Vosk – offline small/large models
    * Whisper – offline models (tiny, base, small, medium, large)
    The engine records audio in the background, queues chunks, and processes them
    in a separate thread so the UI stays responsive.
    """

    def __init__(self, status_callback: Optional[Callable[[str, str], None]] = None):
        # Core recognizer / hardware
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.keyboard = Controller()
        self.stop_listening_func: Optional[Callable] = None
        self.is_listening = False
        self.is_calibrating = False
        self.status_callback = status_callback
        self.preview_callback: Optional[Callable[[str], None]] = None
        self._lock = threading.Lock()

        # Queue & processing thread (created lazily on start)
        self.audio_queue = queue.Queue()
        self.processing_thread: Optional[threading.Thread] = None
        self.should_process = False

        # Overlap buffer – keep the last 1.0 second of audio to avoid cutting words
        self.buffer = b""
        self.buffer_duration = 1.0
        self._bytes_per_sec = 16000 * 2  # sample_rate * sample_width

        # Default recognition settings – tuned for longer utterances
        self.language = "en-US"
        self.pause_threshold = 0.8            # seconds of silence before a phrase ends (reduced for faster chunking)
        self.phrase_threshold = 0.1           # minimal length of a phrase
        self.non_speaking_duration = 0.5      # seconds of silence considered "non‑speaking"
        self.energy_threshold = 200
        self.chunk_time_limit = 15.0          # Force chunk every 15s if no pause (failsafe)
        self.model_type = "vosk-small"        # Default to Vosk Small (no PyTorch needed)
        self.vosk_recognizer = None
        self.whisper_model = None
        self.last_text = ""  # Keep track of last chunk for deduplication

        # Apply thresholds to the recognizer (used during calibration & live)
        self.recognizer.pause_threshold = self.pause_threshold
        self.recognizer.phrase_threshold = self.phrase_threshold
        self.recognizer.non_speaking_duration = self.non_speaking_duration
        self.recognizer.energy_threshold = self.energy_threshold

    # ---------------------------------------------------------------------
    # Callback setters
    # ---------------------------------------------------------------------
    def set_status_callback(self, callback: Callable[[str, str], None]):
        self.status_callback = callback

    def set_preview_callback(self, callback: Callable[[str], None]):
        self.preview_callback = callback

    # ---------------------------------------------------------------------
    # Model handling
    # ---------------------------------------------------------------------
    def set_model(self, model_type: str):
        """Select the recognition model.
        model_type examples: "google", "vosk-small", "vosk-large",
        "whisper-tiny", "whisper-base", "whisper-small", "whisper-medium", "whisper-large".
        """
        # If the engine is running, stop it first to avoid stray callbacks
        was_running = self.is_listening
        if was_running:
            self.stop()
        self.model_type = model_type
        if model_type.startswith("vosk"):
            self._init_vosk(model_type)
            self.whisper_model = None
        elif model_type.startswith("whisper"):
            name = model_type.split("-")[1] if "-" in model_type else "tiny"
            self._init_whisper(name)
            self.vosk_recognizer = None
        else:
            # Online Google (or future online services)
            self.vosk_recognizer = None
            self.whisper_model = None
        if was_running:
            self.start()

    def _init_vosk(self, model_type: str):
        if VoskModel is None:
            self._update_status("Vosk not installed", "#ff4444")
            logger.error("Vosk library missing – install via 'pip install vosk'")
            return
        model_name = (
            "vosk-model-small-en-us-0.15" if model_type == "vosk-small" else "vosk-model-en-us-0.22"
        )
        model_path = os.path.join(os.path.dirname(__file__), "..", "..", "models", model_name)
        if not os.path.isdir(model_path):
            self._update_status(f"Vosk model missing: {model_name}", "#ff4444")
            logger.error(f"Vosk model not found at {model_path}")
            return
        try:
            self.vosk_model = VoskModel(model_path)
            self.vosk_recognizer = KaldiRecognizer(self.vosk_model, 16000)
            self._update_status("Vosk model loaded", "#00ff00")
            logger.info("Vosk model loaded successfully")
        except Exception as e:
            self._update_status("Vosk init error", "#ff4444")
            logger.exception("Vosk init error")

    def _init_whisper(self, model_name: str):
        if whisper is None:
            self._update_status("Whisper not installed", "#ff4444")
            logger.error("Whisper library missing – install via 'pip install -U openai-whisper'")
            return
        
        # Map "tiny-en" style names to actual Whisper model names if needed
        # But usually "tiny.en" is the name.
        # If user passes "whisper-tiny-en", we split to "tiny-en".
        # We should support standard whisper names.
        
        try:
            self._update_status(f"Loading Whisper {model_name}...", "#4da6ff")
            # This will automatically download the model if not present
            self.whisper_model = whisper.load_model(model_name)
            self._update_status(f"Whisper {model_name} Ready", "#00ff00")
            logger.info(f"Whisper model '{model_name}' loaded")
        except Exception as e:
            self._update_status("Model Load Error", "#ff4444")
            logger.exception(f"Whisper init error for {model_name}")
            # Fallback to tiny if specific model fails? No, let user know.

    # ---------------------------------------------------------------------
    # Settings adjustments
    # ---------------------------------------------------------------------
    def set_language(self, language_code: str):
        self.language = language_code

    def set_pause_threshold(self, threshold: float):
        self.pause_threshold = threshold
        self.recognizer.pause_threshold = threshold

    def set_phrase_threshold(self, threshold: float):
        self.phrase_threshold = threshold
        self.recognizer.phrase_threshold = threshold

    def set_non_speaking_duration(self, duration: float):
        self.non_speaking_duration = duration
        self.recognizer.non_speaking_duration = duration

    def set_sensitivity(self, level: int):
        mapping = {1: 500, 2: 350, 3: 200, 4: 150, 5: 100}
        self.energy_threshold = mapping.get(level, 200)
        self.recognizer.energy_threshold = self.energy_threshold

    def set_chunk_time_limit(self, seconds: float):
        """Set the maximum duration for a single audio chunk."""
        self.chunk_time_limit = seconds
        # Restart listening if active to apply change
        if self.is_listening:
            self.stop()
            self.start()

    # ---------------------------------------------------------------------
    # Calibration
    # ---------------------------------------------------------------------
    def calibrate(self):
        with self._lock:
            if self.is_listening or self.is_calibrating:
                return
            self.is_calibrating = True
        
        self._update_status("Calibrating...", "#e6b800")
        try:
            with self.microphone as source:
                self.recognizer.energy_threshold = self.energy_threshold
                self.recognizer.dynamic_energy_threshold = True
                self.recognizer.pause_threshold = self.pause_threshold
                self.recognizer.phrase_threshold = self.phrase_threshold
                self.recognizer.non_speaking_duration = self.non_speaking_duration
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            self._update_status("Ready", "#aaaaaa")
        except Exception as e:
            logger.exception("Calibration error")
            self._update_status("Error", "#ff4444")
        finally:
            with self._lock:
                self.is_calibrating = False

    # ---------------------------------------------------------------------
    # Listening control with internet fallback
    # ---------------------------------------------------------------------
    def start(self):
        with self._lock:
            if self.is_listening or self.is_calibrating:
                return
            self.is_listening = True
        
        self._ensure_model()
        self.last_text = ""  # Reset deduplication state
        self._update_status("Listening...", "#ffffff")
        self.should_process = True
        if self.processing_thread is None or not self.processing_thread.is_alive():
            self.processing_thread = threading.Thread(target=self._process_queue, daemon=True)
            self.processing_thread.start()
        try:
            self.stop_listening_func = self.recognizer.listen_in_background(
                self.microphone, self._queue_audio, phrase_time_limit=self.chunk_time_limit
            )
        except Exception as e:
            logger.exception("Start listening error")
            with self._lock:
                self.is_listening = False
            self.should_process = False
            self._update_status("Error", "#ff4444")

    def _ensure_model(self):
        """If the selected model is online but no internet, fall back to the smallest offline model."""
        if self.model_type == "google":
            try:
                urllib.request.urlopen("https://www.google.com", timeout=2)
                return  # internet reachable
            except Exception:
                # Prefer Vosk small if available, otherwise Whisper tiny
                if VoskModel is not None:
                    self.set_model("vosk-small")
                else:
                    self.set_model("whisper-tiny")

    def stop(self):
        self.is_listening = False
        self.should_process = False
        if self.stop_listening_func:
            # Wait for the background listener to actually release the microphone
            self.stop_listening_func(wait_for_stop=True)
            self.stop_listening_func = None
        # Ensure processing thread exits cleanly
        if self.processing_thread and self.processing_thread.is_alive():
            self.processing_thread.join(timeout=1)
        self._update_status("Paused", "#aaaaaa")

    # ---------------------------------------------------------------------
    # Queue handling
    # ---------------------------------------------------------------------
    def _queue_audio(self, recognizer: sr.Recognizer, audio: sr.AudioData):
        """Queue audio with a small overlap to avoid cutting words at segment boundaries.
        The last `buffer_duration` seconds of the previous chunk are prepended to the
        next chunk, ensuring that any word straddling a pause is captured.
        """
        if not self.is_listening:
            return
        raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
        combined = self.buffer + raw
        combined_audio = sr.AudioData(combined, sample_rate=16000, sample_width=2)
        # Update buffer with the tail of this combined chunk
        buffer_bytes = int(self.buffer_duration * self._bytes_per_sec)
        self.buffer = combined[-buffer_bytes:]
        self.audio_queue.put((recognizer, combined_audio))

    def _process_queue(self):
        while self.should_process or not self.audio_queue.empty():
            try:
                recognizer, audio = self.audio_queue.get(timeout=0.1)
                self.process_audio(recognizer, audio)
                self.audio_queue.task_done()
            except Exception:
                continue

    def get_queue_size(self) -> int:
        try:
            return self.audio_queue.qsize()
        except Exception:
            return 0

    # ---------------------------------------------------------------------
    # Audio processing
    # ---------------------------------------------------------------------
    # ---------------------------------------------------------------------
    # Audio processing
    # ---------------------------------------------------------------------
    def _deduplicate(self, new_text: str) -> str:
        """Remove overlap between the end of the last chunk and the start of the new one."""
        if not self.last_text or not new_text:
            return new_text
        
        last_words = self.last_text.strip().split()
        new_words = new_text.strip().split()
        
        if not last_words or not new_words:
            return new_text
            
        # Check for overlap of up to 6 words (covering ~1.0s of speech)
        max_overlap = min(len(last_words), len(new_words), 6)
        for i in range(max_overlap, 0, -1):
            suffix = last_words[-i:]
            prefix = new_words[:i]
            # Compare normalized (lowercase, stripped of punctuation)
            if [w.lower().strip(".,?!") for w in suffix] == [w.lower().strip(".,?!") for w in prefix]:
                # Found overlap! Return the rest of new_words
                deduped = " ".join(new_words[i:])
                # If we stripped everything (full overlap), return empty
                return deduped if deduped else ""
        
        return new_text

    def process_audio(self, recognizer: sr.Recognizer, audio: sr.AudioData):
        if not self.is_listening:
            return
        try:
            self._update_status("Listening (Processing...)", "#4da6ff")
            text = None
            if self.model_type == "google":
                text = recognizer.recognize_google(audio, language=self.language)
            elif self.model_type.startswith("vosk") and self.vosk_recognizer:
                raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
                if self.vosk_recognizer.AcceptWaveform(raw):
                    result = json.loads(self.vosk_recognizer.Result())
                    text = result.get("text", "")
                else:
                    partial = json.loads(self.vosk_recognizer.PartialResult())
                    text = partial.get("partial", "")
            elif self.model_type.startswith("whisper") and self.whisper_model:
                raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
                np_audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
                result = self.whisper_model.transcribe(np_audio, language=self.language.split('-')[0])
                text = result.get("text", "")
            
            if text and text.strip():
                # Deduplicate against previous chunk
                final_text = self._deduplicate(text)
                if final_text:
                    self._type_with_animation(final_text)
                    if self.preview_callback:
                        self.preview_callback(final_text)
                
                # Update last_text with the FULL current text for next comparison
                self.last_text = text
                
            self._update_status("Listening...", "#ffffff")
        except sr.UnknownValueError:
            self._update_status("Listening...", "#ffffff")
        except sr.RequestError:
            self._update_status("Offline/Error", "#ff4444")
        except Exception as e:
            logger.exception("Processing error")
            self._update_status("Error", "#ff4444")

    # ---------------------------------------------------------------------
    # Typing animation (non‑blocking)
    # ---------------------------------------------------------------------
    def _type_with_animation(self, text: str):
        def worker(txt: str):
            import time
            for char in txt:
                if not self.is_listening:
                    break
                self.keyboard.type(char)
                time.sleep(0.03)
            if self.is_listening:
                self.keyboard.type(" ")
        threading.Thread(target=worker, args=(text,), daemon=True).start()

    # ---------------------------------------------------------------------
    # UI helper
    # ---------------------------------------------------------------------
    def _update_status(self, text: str, color: str):
        if self.status_callback:
            self.status_callback(text, color)

    def __del__(self):
        """Ensure resources are cleaned up."""
        self.stop()

