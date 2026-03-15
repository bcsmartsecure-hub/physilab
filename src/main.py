import sys
from PyQt6.QtWidgets import QApplication
from core.app import PhysiLabApp

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("PhysiLab")
    app.setApplicationVersion("0.1.0")
    
    window = PhysiLabApp()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()