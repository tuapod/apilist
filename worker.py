import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from PySide6.QtCore import QThread, Signal
from Plugins.api_list import handler


class BomberWorker(QThread):
    api_started = Signal(str)
    api_done = Signal(str, bool, int)   # name, ok, latency_ms
    finished_all = Signal()

    def __init__(self, mode: str, number: str, count: int, proxies: dict | None):
        super().__init__()
        self.mode = mode
        self.number = number
        self.count = count
        self.proxies = proxies

    def _run_one(self, func):
        t0 = time.perf_counter()
        try:
            func(self.number, self.proxies)
            dt = int((time.perf_counter() - t0) * 1000)
            return func.__name__, True, dt
        except Exception:
            dt = int((time.perf_counter() - t0) * 1000)
            return func.__name__, False, dt

    def run(self):
        apis = handler.sms if self.mode == "sms" else handler.call
        for _ in range(self.count):
            if self.isInterruptionRequested():
                break
            with ThreadPoolExecutor(max_workers=32) as pool:
                futures = {pool.submit(self._run_one, f): f for f in apis}
                for fut in as_completed(futures):
                    name, ok, dt = fut.result()
                    self.api_done.emit(name, ok, dt)
                    if self.isInterruptionRequested():
                        break
        self.finished_all.emit()