class Styles:
    MAIN_WINDOW = """
        QFrame#Container {
            background-color: rgba(30, 30, 30, 240);
            border-radius: 25px;
            border: 1px solid rgba(255, 255, 255, 30);
        }
    """
    
    MIC_BUTTON_IDLE = """
        QPushButton {
            background-color: rgba(60, 60, 60, 200);
            color: white;
            border-radius: 20px;
            font-size: 18px;
            border: none;
        }
        QPushButton:hover {
            background-color: rgba(80, 80, 80, 200);
        }
    """
    
    MIC_BUTTON_LISTENING = """
        QPushButton {
            background-color: #ff4444;
            color: white;
            border-radius: 20px;
            font-size: 18px;
            border: none;
        }
        QPushButton:hover {
            background-color: #ff6666;
        }
    """
    
    STATUS_LABEL = """
        QLabel {
            color: #e0e0e0;
            font-family: 'Segoe UI', sans-serif;
            font-size: 14px;
            font-weight: 500;
        }
    """
    
    CLOSE_BUTTON = """
        QPushButton {
            background-color: transparent;
            color: #888888;
            border-radius: 10px;
            font-size: 16px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: rgba(255, 68, 68, 150);
            color: white;
        }
    """
    
    SETTINGS_BUTTON = """
        QPushButton {
            background-color: transparent;
            color: #888888;
            border-radius: 10px;
            font-size: 16px;
        }
        QPushButton:hover {
            background-color: rgba(255, 255, 255, 30);
            color: white;
        }
    """

    MENU = """
        QMenu {
            background-color: #2b2b2b;
            color: white;
            border: 1px solid #3d3d3d;
        }
        QMenu::item {
            padding: 5px 20px;
        }
        QMenu::item:selected {
            background-color: #3d3d3d;
        }
    """
