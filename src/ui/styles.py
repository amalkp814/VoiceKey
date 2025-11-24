class Styles:
    MAIN_WINDOW = """
        QFrame#Container {
            background-color: rgba(20, 20, 20, 245);
            border-radius: 24px;
            border: 1px solid rgba(255, 255, 255, 20);
        }
    """
    
    MIC_BUTTON_IDLE = """
        QPushButton {
            background-color: rgba(255, 255, 255, 10);
            color: #e0e0e0;
            border-radius: 20px;
            font-size: 16px;
            border: 1px solid rgba(255, 255, 255, 10);
        }
        QPushButton:hover {
            background-color: rgba(255, 255, 255, 20);
            border: 1px solid rgba(255, 255, 255, 30);
        }
    """
    
    MIC_BUTTON_LISTENING = """
        QPushButton {
            background-color: #ff4444;
            color: white;
            border-radius: 20px;
            font-size: 16px;
            border: none;
        }
        QPushButton:hover {
            background-color: #ff5555;
        }
    """
    
    MIC_BUTTON_PROCESSING = """
        QPushButton {
            background-color: #4da6ff;
            color: white;
            border-radius: 20px;
            font-size: 16px;
            border: none;
        }
    """
    
    STATUS_LABEL = """
        QLabel {
            color: #888888;
            font-family: 'Segoe UI', sans-serif;
            font-size: 12px;
            font-weight: 500;
            letter-spacing: 0.5px;
        }
    """
    
    PREVIEW_LABEL = """
        QLabel {
            color: #e0e0e0;
            font-family: 'Segoe UI', sans-serif;
            font-size: 14px;
            font-weight: 400;
            padding-left: 5px;
        }
    """
    
    ICON_BUTTON = """
        QPushButton {
            background-color: transparent;
            color: #666666;
            border-radius: 15px;
            font-size: 14px;
        }
        QPushButton:hover {
            background-color: rgba(255, 255, 255, 10);
            color: #e0e0e0;
        }
    """

    MENU = """
        QMenu {
            background-color: #2b2b2b;
            color: white;
            border: 1px solid #3d3d3d;
            border-radius: 8px;
            padding: 5px;
        }
        QMenu::item {
            padding: 8px 25px;
            border-radius: 4px;
        }
        QMenu::item:selected {
            background-color: #3d3d3d;
        }
    """
