import sys
from PyQt6.QtWidgets import QApplication
from src.ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # Important for tray icon
    
    window = MainWindow()
    window.show()
    
    # Center/Position logic
    screen_geometry = app.primaryScreen().availableGeometry()
    window.move(screen_geometry.width() - 450, screen_geometry.height() - 150)
    
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
