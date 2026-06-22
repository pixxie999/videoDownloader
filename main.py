import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWebEngineCore import QWebEngineProfile
from gui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Optional: configure proxy or other settings globally if needed
    # For now, default profile is used inside the app
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
