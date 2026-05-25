import sys
import os
import traceback

from PyQt6.QtWidgets import QApplication
from login_window import LoginWindow

def exception_hook(exctype, value, tb):
    traceback.print_exception(exctype, value, tb)

sys.excepthook = exception_hook

app = QApplication(sys.argv)
window = LoginWindow()
window.show()
sys.exit(app.exec())
