from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import QCoreApplication
from .styles import Styles

class TrayIcon(QSystemTrayIcon):
    """
    System tray icon for the application.
    
    Attributes:
        parent_window (QWidget): Reference to the main window.
        menu (QMenu): Context menu for the tray icon.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        
        # Use a simple icon or generate one. For now, we rely on the window icon or a standard one.
        # In a real app, we'd load a .png or .ico
        self.setIcon(QIcon("icon.png")) # Placeholder, will need to handle if missing or use standard
        
        from ..version import VERSION
        self.setToolTip(f"VoiceKey v{VERSION}")
        
        self.menu = QMenu()
        self.menu.setStyleSheet(Styles.MENU)
        
        self.show_action = QAction("Show", self)
        self.show_action.triggered.connect(self.show_window)
        self.menu.addAction(self.show_action)
        
        self.settings_action = QAction("Settings", self)
        self.settings_action.triggered.connect(self.open_settings)
        self.menu.addAction(self.settings_action)
        
        self.menu.addSeparator()
        
        self.quit_action = QAction("Exit", self)
        self.quit_action.triggered.connect(self.quit_app)
        self.menu.addAction(self.quit_action)
        
        self.setContextMenu(self.menu)
        self.activated.connect(self.on_activated)

    def show_window(self):
        """Restores and shows the main window."""
        if self.parent_window:
            self.parent_window.showNormal()
            self.parent_window.activateWindow()

    def open_settings(self):
        """Opens the settings dialog via the main window."""
        if self.parent_window:
            self.parent_window.open_settings()

    def quit_app(self):
        """Quits the application."""
        QCoreApplication.quit()

    def on_activated(self, reason):
        """Handles tray icon activation (clicks)."""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_window()
