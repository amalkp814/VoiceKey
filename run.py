import sys
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("voicekey.log", mode="w", encoding="utf-8")
    ]
)
logger = logging.getLogger("Launcher")

def main():
    """Application entry point."""
    try:
        from PyQt6.QtWidgets import QApplication
        from src.ui.main_window import MainWindow
        
        # Create Application
        app = QApplication(sys.argv)
        app.setQuitOnLastWindowClosed(False)  # Keep running for tray icon
        
        # Create Main Window
        window = MainWindow()
        window.show()
        
        logger.info("VoiceKey started successfully.")
        sys.exit(app.exec())
        
    except ImportError as e:
        logger.critical(f"Missing dependency: {e}")
        print(f"CRITICAL ERROR: {e}")
        print("Please run 'pip install -r requirements.txt'")
        input("Press Enter to exit...")
        sys.exit(1)
    except Exception as e:
        logger.critical(f"Unhandled exception: {e}", exc_info=True)
        print(f"CRITICAL ERROR: {e}")
        input("Press Enter to exit...")
        sys.exit(1)

if __name__ == "__main__":
    main()
