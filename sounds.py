from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer


class Sound:
    _last_tick = 0

    @classmethod
    def tick(cls):
        # throttle to avoid audio spam
        import time
        now = time.time()
        if now - cls._last_tick < 0.05:
            return
        cls._last_tick = now
        QApplication.beep()

    @classmethod
    def success(cls):
        QApplication.beep()

    @classmethod
    def fail(cls):
        QApplication.beep()