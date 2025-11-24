from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame
from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QSettings
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QMouseEvent

from ..core.audio_engine import AudioEngine
from .settings_dialog import SettingsDialog
from .tray_icon import TrayIcon
from .styles import Styles
from ..version import VERSION

class MainWindow(QWidget):
    """
    The main floating window application widget.
    
    Attributes:
        update_status_signal (pyqtSignal): Signal to update status label from other threads.
        audio_engine (AudioEngine): The core speech recognition engine.
        settings_dialog (SettingsDialog): The settings window.
        tray_icon (TrayIcon): System tray icon.
        settings (QSettings): Persistent settings storage.
    """
    update_status_signal = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        
        # Persistent Settings
        self.settings = QSettings("VoiceKey", "App")
        
        # Core Components
        self.audio_engine = AudioEngine(self.on_status_update)
        self.settings_dialog = SettingsDialog(self)
        
        # Window Setup
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle(f"VoiceKey v{VERSION}")
        
        # UI Layout
        self.init_ui()
        
        # Tray Icon
        self.tray_icon = TrayIcon(self)
        self.tray_icon.setIcon(self.create_icon(QColor("#ff4444")))
        self.tray_icon.show()
        
        # Signals
        self.update_status_signal.connect(self.update_status_ui)
        self.settings_dialog.always_on_top_cb.stateChanged.connect(self.toggle_always_on_top)
        self.settings_dialog.opacity_slider.valueChanged.connect(self.change_opacity)

        # Load saved settings
        self.load_settings()

        # Start Calibration
        import threading
        threading.Thread(target=self.audio_engine.calibrate, daemon=True).start()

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

        self.container_layout = QHBoxLayout(self.container)
        self.container_layout.setContentsMargins(15, 10, 15, 10)
        self.container_layout.setSpacing(10)

        # Mic Button
        self.mic_btn = QPushButton("🎤")
        self.mic_btn.setFixedSize(40, 40)
        self.mic_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_IDLE)
        self.mic_btn.clicked.connect(self.toggle_listening)
        self.container_layout.addWidget(self.mic_btn)

        # Status Label
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet(Styles.STATUS_LABEL)
        self.container_layout.addWidget(self.status_label)
        
        self.container_layout.addStretch()

        # Settings Button
        self.settings_btn = QPushButton("⚙")
        self.settings_btn.setFixedSize(30, 30)
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.setStyleSheet(Styles.SETTINGS_BUTTON)
        self.settings_btn.clicked.connect(self.open_settings)
        self.container_layout.addWidget(self.settings_btn)

        # Close Button
        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.setStyleSheet(Styles.CLOSE_BUTTON)
        self.close_btn.clicked.connect(self.close)
        self.container_layout.addWidget(self.close_btn)

        # Dragging logic
        self.old_pos = None

    def load_settings(self):
        """Loads and applies saved settings."""
        # Always on Top
        always_on_top = self.settings.value("always_on_top", True, type=bool)
        self.settings_dialog.always_on_top_cb.setChecked(always_on_top)
        self.toggle_always_on_top(Qt.CheckState.Checked.value if always_on_top else Qt.CheckState.Unchecked.value)
        
        # Opacity
        opacity = self.settings.value("opacity", 100, type=int)
        self.settings_dialog.opacity_slider.setValue(opacity)
        self.change_opacity(opacity)
        
        # Position (Optional, if we want to remember where it was)
        pos = self.settings.value("pos", QPoint(100, 100))
        self.move(pos)

    def save_settings(self):
        """Saves current settings."""
        self.settings.setValue("always_on_top", self.settings_dialog.always_on_top_cb.isChecked())
        self.settings.setValue("opacity", self.settings_dialog.opacity_slider.value())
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
        self.save_settings() # Save position on release

    def toggle_listening(self):
        """Toggles the listening state of the audio engine."""
        if self.audio_engine.is_listening:
            self.audio_engine.stop()
            self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_IDLE)
        else:
            self.audio_engine.start()
            self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_LISTENING)

    def on_status_update(self, text: str, color: str):
        """Callback from audio engine to update UI status."""
        self.update_status_signal.emit(text, color)

    def update_status_ui(self, text: str, color: str):
        """Updates the status label text and color."""
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"color: {color}; font-family: 'Segoe UI', sans-serif; font-size: 14px; font-weight: 500;")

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

    def closeEvent(self, event):
        """Handles the close event to minimize to tray."""
        if self.tray_icon.isVisible():
            self.hide()
            self.audio_engine.stop() # Stop recording when hidden
            self.mic_btn.setStyleSheet(Styles.MIC_BUTTON_IDLE)
            event.ignore()
        else:
            self.save_settings()
            event.accept()
