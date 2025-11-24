from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QCheckBox, 
                             QSlider, QHBoxLayout, QPushButton)
from PyQt6.QtCore import Qt

class SettingsDialog(QDialog):
    """
    Dialog window for application settings.
    
    Attributes:
        always_on_top_cb (QCheckBox): Checkbox for 'Always on Top' setting.
        opacity_slider (QSlider): Slider for window opacity.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("VoiceKey Settings")
        self.setFixedSize(300, 200)
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: white;
            }
            QLabel {
                color: white;
                font-family: 'Segoe UI';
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
            }
            QPushButton:hover {
                background-color: #4d4d4d;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        # Always on Top
        self.always_on_top_cb = QCheckBox("Always on Top")
        self.always_on_top_cb.setChecked(True)
        layout.addWidget(self.always_on_top_cb)
        
        # Opacity
        opacity_layout = QHBoxLayout()
        opacity_layout.addWidget(QLabel("Opacity:"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(20, 100)
        self.opacity_slider.setValue(100)
        opacity_layout.addWidget(self.opacity_slider)
        layout.addLayout(opacity_layout)
        
        layout.addStretch()
        
        # Close Button
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.accept)
        layout.addWidget(self.close_btn)
