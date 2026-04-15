import ctypes
import os
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from app.core.config import APP_NAME, BASE_DIR
from app.database.session import init_db
from app.ui.windows.main_window import MainWindow


def main():
    myappid = "calendar.task.planner.v1.0"
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except Exception:
        pass

    init_db()

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    icon_path = os.path.join(BASE_DIR, "src", "assets", "icons", "app_icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
