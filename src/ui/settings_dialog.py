from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QCheckBox, 
                             QSlider, QHBoxLayout, QPushButton, QComboBox, QGroupBox)
from PyQt6.QtCore import Qt

class SettingsDialog(QDialog):
    """
    Dialog window for application settings.
    
    Attributes:
        always_on_top_cb (QCheckBox): Checkbox for 'Always on Top' setting.
        opacity_slider (QSlider): Slider for window opacity.
        language_combo (QComboBox): Language selection dropdown.
        sensitivity_slider (QSlider): Microphone sensitivity slider.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("VoiceKey Settings")
        self.setFixedSize(400, 450)
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: white;
            }
            QLabel {
                color: white;
                font-family: 'Segoe UI';
                font-size: 12px;
            }
            QCheckBox {
                color: white;
                font-family: 'Segoe UI';
                spacing: 10px;
            }
            QPushButton {
                background-color: #3d3d3d;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-family: 'Segoe UI';
            }
            QPushButton:hover {
                background-color: #4d4d4d;
            }
            QComboBox {
                background-color: #3d3d3d;
                color: white;
                border: 1px solid #555;
                padding: 5px;
                border-radius: 4px;
                font-family: 'Segoe UI';
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid white;
                margin-right: 5px;
            }
            QGroupBox {
                color: white;
                font-family: 'Segoe UI';
                font-weight: bold;
                border: 1px solid #555;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Appearance Group
        appearance_group = QGroupBox("Appearance")
        appearance_layout = QVBoxLayout()
        
        # Always on Top
        self.always_on_top_cb = QCheckBox("Always on Top")
        self.always_on_top_cb.setChecked(True)
        appearance_layout.addWidget(self.always_on_top_cb)
        
        # Opacity
        opacity_layout = QHBoxLayout()
        opacity_layout.addWidget(QLabel("Opacity:"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(20, 100)
        self.opacity_slider.setValue(100)
        self.opacity_value_label = QLabel("100%")
        self.opacity_slider.valueChanged.connect(lambda v: self.opacity_value_label.setText(f"{v}%"))
        opacity_layout.addWidget(self.opacity_slider)
        opacity_layout.addWidget(self.opacity_value_label)
        appearance_layout.addLayout(opacity_layout)
        
        appearance_group.setLayout(appearance_layout)
        layout.addWidget(appearance_group)
        
        # Recognition Group
        recognition_group = QGroupBox("Speech Recognition")
        recognition_layout = QVBoxLayout()
        
        # Model Selection
        model_layout = QHBoxLayout()
        model_layout.addWidget(QLabel("Model:"))
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "Google (Online - Fast)",
            "Vosk Small (Offline - 40MB)",
            "Vosk Large (Offline - 1.8GB)",
            "Whisper Tiny (Offline - Fast)",
            "Whisper Tiny.en (English Only - Faster)",
            "Whisper Base (Offline - Balanced)",
            "Whisper Base.en (English Only - Balanced)",
            "Whisper Small (Offline - Accurate)",
            "Whisper Small.en (English Only - Accurate)",
            "Whisper Medium (Offline - Very Accurate)",
            "Whisper Medium.en (English Only - Very Accurate)",
            "Whisper Large (Offline - Slowest)"
        ])
        model_layout.addWidget(self.model_combo)
        recognition_layout.addLayout(model_layout)
        
        # Language Selection
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel("Language:"))
        self.language_combo = QComboBox()
        self.language_combo.addItems([
            "English (US)",
            "English (UK)",
            "English (India)",
            "Spanish",
            "French",
            "German",
            "Italian",
            "Portuguese",
            "Russian",
            "Chinese (Mandarin)",
            "Japanese",
            "Korean"
        ])
        lang_layout.addWidget(self.language_combo)
        recognition_layout.addLayout(lang_layout)
        
        # Microphone Sensitivity
        sensitivity_layout = QHBoxLayout()
        sensitivity_layout.addWidget(QLabel("Sensitivity:"))
        self.sensitivity_slider = QSlider(Qt.Orientation.Horizontal)
        self.sensitivity_slider.setRange(1, 5)
        self.sensitivity_slider.setValue(3)
        self.sensitivity_labels = ["Very Low", "Low", "Medium", "High", "Very High"]
        self.sensitivity_value_label = QLabel("Medium")
        self.sensitivity_slider.valueChanged.connect(
            lambda v: self.sensitivity_value_label.setText(self.sensitivity_labels[v-1])
        )
        sensitivity_layout.addWidget(self.sensitivity_slider)
        sensitivity_layout.addWidget(self.sensitivity_value_label)
        recognition_layout.addLayout(sensitivity_layout)
        
        # Pause Detection
        pause_layout = QHBoxLayout()
        pause_layout.addWidget(QLabel("Pause Detection:"))
        self.pause_slider = QSlider(Qt.Orientation.Horizontal)
        self.pause_slider.setRange(3, 15)
        self.pause_slider.setValue(6)
        self.pause_value_label = QLabel("0.6s")
        self.pause_slider.valueChanged.connect(
            lambda v: self.pause_value_label.setText(f"{v/10:.1f}s")
        )
        pause_layout.addWidget(self.pause_slider)
        pause_layout.addWidget(self.pause_value_label)
        recognition_layout.addLayout(pause_layout)
        
        recognition_group.setLayout(recognition_layout)
        layout.addWidget(recognition_group)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        self.reset_btn = QPushButton("Reset to Defaults")
        self.reset_btn.clicked.connect(self.reset_defaults)
        button_layout.addWidget(self.reset_btn)
        
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.accept)
        button_layout.addWidget(self.close_btn)
        
        layout.addLayout(button_layout)
    
    def reset_defaults(self):
        """Reset all settings to default values."""
        self.always_on_top_cb.setChecked(True)
        self.opacity_slider.setValue(100)
        self.model_combo.setCurrentIndex(1)   # Default to Vosk Small
        self.language_combo.setCurrentIndex(0)
        self.sensitivity_slider.setValue(3)
        self.pause_slider.setValue(6)
