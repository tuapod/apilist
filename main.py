import sys
from os import path, system
from ctypes import windll

if path.exists("./requirements.txt"):
    with open("./requirements.txt") as file:
        libs = [i.split("==")[0].strip() for i in file.readlines() if i.strip()]

    for lib in libs:
        print(lib)
        try:
            __import__(lib)
        except ModuleNotFoundError:
            system("pip install " + lib)


def _set_windows_appid(appid: str):
    """Force Windows to use our taskbar/task-manager icon instead of python.exe."""
    try:
        windll.shell32.SetCurrentProcessExplicitAppUserModelID(appid)
    except Exception:
        pass


def _resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", path.dirname(path.abspath(__file__)))
    return path.join(base, rel)


from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from gui.app import MainWindow


if __name__ == "__main__":
    _set_windows_appid("VisionBomber.Desktop.1.0")

    app = QApplication(sys.argv)
    app.setApplicationName("Vision Bomber")
    app.setOrganizationName("Vision")

    icon_path = _resource_path("assets/app.ico")
    if path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()
    sys.exit(app.exec())