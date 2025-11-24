from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame, QGraphicsOpacityEffect
from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QSettings, QPropertyAnimation, QEasingCurve, QSize
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QMouseEvent, QFont
import win32gui
import win32con

from ..core.audio_engine import AudioEngine
from .settings_dialog import SettingsDialog
from .tray_icon import TrayIcon
from .styles import Styles
from ..version import VERSION

class MainWindow(QWidget):
    """
    The main floating window application widget.
    """
    update_status_signal = pyqtSignal(str, str)
    update_preview_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        
        # Persistent Settings
        self.settings = QSettings("VoiceKey", "App")
        
        # Core Components
        self.audio_engine = AudioEngine(self.on_status_update)
        self.audio_engine.set_preview_callback(self.on_preview_update) # New callback
        self.settings_dialog = SettingsDialog(self)
        
        # Window Setup
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle(f"VoiceKey v{VERSION}")
        
        # UI Layout
        self.init_ui()
        
        # Tray Icon
        self.tray_icon = TrayIcon(self)
        self.icon_red = QIcon("assets/tray_icon_red.png")
        self.icon_green = QIcon("assets/tray_icon_green.png")
        
        # Fallback if images missing
        if self.icon_red.isNull():
            self.icon_red = self.create_icon(QColor("#ff4444"))
        if self.icon_green.isNull():
            self.icon_green = self.create_icon(QColor("#00ff00"))
            
        self.tray_icon.setIcon(self.icon_red)
        self.tray_icon.show()
        
        # Signals
        self.update_status_signal.connect(self.update_status_ui)
        self.update_preview_signal.connect(self.update_preview_ui)
        self.settings_dialog.always_on_top_cb.stateChanged.connect(self.toggle_always_on_top)
        self.settings_dialog.opacity_slider.valueChanged.connect(self.change_opacity)
        
        # New settings signals
        self.settings_dialog.model_combo.currentIndexChanged.connect(self.change_model)
        self.settings_dialog.language_combo.currentIndexChanged.connect(self.change_language)
        self.settings_dialog.sensitivity_slider.valueChanged.connect(self.change_sensitivity)
        self.settings_dialog.pause_slider.valueChanged.connect(self.change_pause_threshold)

        # Load saved settings
        self.load_settings()

        # Start Calibration
        import threading
        threading.Thread(target=self.audio_engine.calibrate, daemon=True).start()

        # Queue Monitor Timer
        from PyQt6.QtCore import QTimer
        self.queue_timer = QTimer(self)
        self.queue_timer.timeout.connect(self.check_queue_status)
        self.queue_timer.start(200)  # Check every 200ms

    def check_queue_status(self):
        """Updates UI to show if items are queued for processing."""
        if not self.audio_engine.is_listening:
            return
            
        queue_size = self.audio_engine.get_queue_size()
        if queue_size > 0:
            current_text = self.status_label.text()
            if "Processing" not in current_text:
                self.status_label.setText(f"Listening ({queue_size} queued)")
            else:
                # Update the count if already showing processing
                if "queued" in current_text:
                    self.status_label.setText(f"Listening ({queue_size} queued)")
                else:
                    self.status_label.setText(f"Listening (Processing... {queue_size} queued)")


    def showEvent(self, event):
        """Apply Windows specific flags to prevent focus stealing."""
        super().showEvent(event)
        hwnd = self.winId().__int__()
        style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, style | win32con.WS_EX_NOACTIVATE)
        
        # Fade in animation
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(300)
        self.anim.setStartValue(0)
        self.anim.setEndValue(self.settings.value("opacity", 100, type=int) / 100.0)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.start()

    def init_ui(self):
        """Initializes the user interface components."""
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.layout)

        # Main Container
        self.container = QFrame()
        self.container.setObjectName("Container")
        self.container.setStyleSheet(Styles.MAIN_WINDOW)
        self.layout.addWidget(self.container)

        # Top Row: Controls
        self.top_layout = QHBoxLayout()
        self.top_layout.setContentsMargins(10, 8, 10, 0)
        self.top_layout.setSpacing(8)
        
        # Mic Button (Modern Icon)
        self.mic_btn = QPushButton()
        self.mic_btn.setFixedSize(40, 40)
        self.mic_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_IDLE)
        self.mic_btn.setIcon(self.create_mic_icon("#e0e0e0"))
        self.mic_btn.setIconSize(QSize(20, 20))
        self.mic_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.mic_btn.clicked.connect(self.toggle_listening)
        self.top_layout.addWidget(self.mic_btn)

        # Status & Preview Container
        self.text_container = QVBoxLayout()
        self.text_container.setSpacing(2)
        self.text_container.setContentsMargins(5, 0, 5, 0)
        
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet(Styles.STATUS_LABEL)
        self.text_container.addWidget(self.status_label)
        
        self.preview_label = QLabel("...")
        self.preview_label.setStyleSheet(Styles.PREVIEW_LABEL)
        self.preview_label.setWordWrap(False)
        self.preview_label.setMaximumWidth(200)
        self.text_container.addWidget(self.preview_label)
        
        self.top_layout.addLayout(self.text_container)
        self.top_layout.addStretch()

        # Settings Button
        self.settings_btn = QPushButton()
        self.settings_btn.setFixedSize(30, 30)
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.setStyleSheet(Styles.ICON_BUTTON)
        self.settings_btn.setIcon(self.create_settings_icon("#888888"))
        self.settings_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.settings_btn.clicked.connect(self.open_settings)
        self.top_layout.addWidget(self.settings_btn)

        # Close Button
        self.close_btn = QPushButton()
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.setStyleSheet(Styles.ICON_BUTTON)
        self.close_btn.setIcon(self.create_close_icon("#888888"))
        self.close_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.close_btn.clicked.connect(self.close)
        self.top_layout.addWidget(self.close_btn)

        # Main Layout Assembly
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(0, 0, 0, 10)
        container_layout.addLayout(self.top_layout)

        # Dragging logic
        self.old_pos = None

    # --- Icon Generators (Drawing modern vector-like icons) ---
    def create_mic_icon(self, color_str):
        pixmap = QPixmap(40, 40)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(color_str))
        
        # Simple Mic Shape
        painter.drawRoundedRect(14, 8, 12, 18, 6, 6) # Body
        painter.drawRect(19, 28, 2, 6) # Stand
        painter.drawRect(14, 34, 12, 2) # Base
        
        painter.end()
        return QIcon(pixmap)

    def create_settings_icon(self, color_str):
        pixmap = QPixmap(30, 30)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor(color_str))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        
        # Gear circle
        painter.drawEllipse(8, 8, 14, 14)
        painter.end()
        return QIcon(pixmap)

    def create_close_icon(self, color_str):
        pixmap = QPixmap(30, 30)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QColor(color_str)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(pen)
        
        # X shape
        painter.translate(15, 15)
        painter.rotate(45)
        painter.drawRect(-7, -1, 14, 2)
        painter.drawRect(-1, -7, 2, 14)
        
        painter.end()
        return QIcon(pixmap)

    def load_settings(self):
        """Loads and applies saved settings."""
        always_on_top = self.settings.value("always_on_top", True, type=bool)
        self.settings_dialog.always_on_top_cb.setChecked(always_on_top)
        self.toggle_always_on_top(Qt.CheckState.Checked.value if always_on_top else Qt.CheckState.Unchecked.value)
        
        opacity = self.settings.value("opacity", 100, type=int)
        self.settings_dialog.opacity_slider.setValue(opacity)
        
        # Load new settings
        model_index = self.settings.value("model", 1, type=int) # Default to Vosk Small
        self.settings_dialog.model_combo.setCurrentIndex(model_index)
        
        lang_index = self.settings.value("language", 0, type=int)
        self.settings_dialog.language_combo.setCurrentIndex(lang_index)
        
        sensitivity = self.settings.value("sensitivity", 3, type=int)
        self.settings_dialog.sensitivity_slider.setValue(sensitivity)
        
        pause = self.settings.value("pause", 6, type=int)
        self.settings_dialog.pause_slider.setValue(pause)
        
        pos = self.settings.value("pos", QPoint(100, 100))
        self.move(pos)

    def save_settings(self):
        """Saves current settings."""
        self.settings.setValue("always_on_top", self.settings_dialog.always_on_top_cb.isChecked())
        self.settings.setValue("opacity", self.settings_dialog.opacity_slider.value())
        self.settings.setValue("model", self.settings_dialog.model_combo.currentIndex())
        self.settings.setValue("language", self.settings_dialog.language_combo.currentIndex())
        self.settings.setValue("sensitivity", self.settings_dialog.sensitivity_slider.value())
        self.settings.setValue("pause", self.settings_dialog.pause_slider.value())
        self.settings.setValue("pos", self.pos())

    def create_icon(self, color: QColor) -> QIcon:
        """Creates a circular colored icon for the tray."""
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(4, 4, 56, 56)
        painter.end()
        return QIcon(pixmap)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.old_pos:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self.old_pos = None
        self.save_settings()

    def toggle_listening(self):
        """Toggles the listening state of the audio engine."""
        if self.audio_engine.is_listening:
            self.audio_engine.stop()
            self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_IDLE)
            self.mic_btn.setIcon(self.create_mic_icon("#e0e0e0"))
            self.status_label.setText("Paused")
            self.tray_icon.setIcon(self.icon_red)
        else:
            self.audio_engine.start()
            self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_LISTENING)
            self.mic_btn.setIcon(self.create_mic_icon("#ffffff"))
            self.status_label.setText("Listening...")
            self.tray_icon.setIcon(self.icon_green)

    def on_status_update(self, text: str, color: str):
        """Callback from audio engine to update UI status."""
        self.update_status_signal.emit(text, color)
        
    def on_preview_update(self, text: str):
        """Callback for text preview."""
        self.update_preview_signal.emit(text)

    def update_status_ui(self, text: str, color: str):
        """Updates the status label text and color."""
        self.status_label.setText(text)
        # We don't change color of label anymore, just text, to keep it clean
        
        # Update button state based on text for visual feedback
        if "Listening" in text:
             self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_LISTENING)
             self.mic_btn.setIcon(self.create_mic_icon("#ffffff"))
        elif "Processing" in text:
             self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_PROCESSING)
             self.mic_btn.setIcon(self.create_mic_icon("#ffffff"))
        elif "Ready" in text or "Paused" in text:
             self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_IDLE)
             self.mic_btn.setIcon(self.create_mic_icon("#e0e0e0"))

    def update_preview_ui(self, text: str):
        """Updates the preview label with the last few words with typing animation."""
        # Keep only last 3-4 words
        words = text.split()
        short_text = " ".join(words[-4:]) if len(words) > 4 else text
        
        # Animate the preview text appearing character by character
        self._animate_preview_text(short_text)

    def _animate_preview_text(self, text: str):
        """Animates text appearing in the preview label."""
        from PyQt6.QtCore import QTimer
        
        self.preview_label.setText("")  # Clear first
        self._preview_chars = list(text + "...")
        self._preview_index = 0
        
        # Create timer for character-by-character reveal
        if hasattr(self, '_preview_timer'):
            self._preview_timer.stop()
        
        self._preview_timer = QTimer()
        self._preview_timer.timeout.connect(self._add_preview_char)
        self._preview_timer.start(30)  # 30ms per character

    def _add_preview_char(self):
        """Adds one character to preview label."""
        if self._preview_index < len(self._preview_chars):
            current_text = self.preview_label.text()
            current_text += self._preview_chars[self._preview_index]
            self.preview_label.setText(current_text)
            self._preview_index += 1
        else:
            self._preview_timer.stop()

    def open_settings(self):
        """Opens the settings dialog."""
        self.settings_dialog.show()

    def toggle_always_on_top(self, state: int):
        """Toggles the 'Always on Top' window flag."""
        is_checked = (state == Qt.CheckState.Checked.value)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, is_checked)
        self.show()
        self.save_settings()

    def change_opacity(self, value: int):
        """Changes the window opacity."""
        self.setWindowOpacity(value / 100.0)
        self.save_settings()
    
    def change_model(self, index: int):
        """Changes the recognition model."""
        model_map = {
            0: "google", 
            1: "vosk-small", 
            2: "vosk-large",
            3: "whisper-tiny",
            4: "whisper-tiny.en",
            5: "whisper-base",
            6: "whisper-base.en",
            7: "whisper-small",
            8: "whisper-small.en",
            9: "whisper-medium",
            10: "whisper-medium.en",
            11: "whisper-large"
        }
        self.audio_engine.set_model(model_map.get(index, "google"))
        self.save_settings()
    
    def change_language(self, index: int):
        """Changes the recognition language."""
        lang_map = {
            0: "en-US", 1: "en-GB", 2: "en-IN",
            3: "es-ES", 4: "fr-FR", 5: "de-DE",
            6: "it-IT", 7: "pt-PT", 8: "ru-RU",
            9: "zh-CN", 10: "ja-JP", 11: "ko-KR"
        }
        self.audio_engine.set_language(lang_map.get(index, "en-US"))
        self.save_settings()
    
    def change_sensitivity(self, value: int):
        """Changes microphone sensitivity."""
        self.audio_engine.set_sensitivity(value)
        self.save_settings()
    
    def change_pause_threshold(self, value: int):
        """Changes pause detection threshold."""
        self.audio_engine.set_pause_threshold(value / 10.0)
        self.save_settings()

    def closeEvent(self, event):
        """Handles the close event to minimize to tray."""
        if self.tray_icon.isVisible():
            self.hide()
            self.audio_engine.stop()
            self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_IDLE)
            self.mic_btn.setIcon(self.create_mic_icon("#e0e0e0"))
            event.ignore()
        else:
            self.save_settings()
            event.accept()
