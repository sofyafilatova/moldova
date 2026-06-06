import sys

from PyQt6.QtWidgets import QApplication

from windows.auth import Auth

if __name__=="__main__":
    app=QApplication(sys.argv)
    app.setStyle("Fusion")
    window=Auth()
    window.show()
    sys.exit(app.exec())
