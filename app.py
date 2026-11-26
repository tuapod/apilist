from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QComboBox, QSpinBox, QPushButton,
    QTextEdit, QFrame, QProgressBar, QSizePolicy, QScrollArea
)
from PySide6.QtCore import QDateTime, QRegularExpression, Qt, QTimer
from PySide6.QtGui import QRegularExpressionValidator, QFont, QIcon

from os import path
import sys as _sys
from gui.theme import (
    ACCENT, ACCENT_HI, SUCCESS, DANGER, WARN, INFO, FG_DIM, FG_FAINT, FG
)
from gui.styles import STYLESHEET
from gui.widgets import StatCard, GlowDot, ApiNode
from gui.worker import BomberWorker
from gui.sounds import Sound
from Plugins.functions import Functions
from Plugins.api_list import handler


def _resource_path(rel: str) -> str:
    base = getattr(_sys, "_MEIPASS", path.dirname(path.dirname(path.abspath(__file__))))
    return path.join(base, rel)


_ICON_PATH = _resource_path("assets/app.ico")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vision Bomber")
        self.resize(1120, 720)
        self.setStyleSheet(STYLESHEET)
        if path.exists(_ICON_PATH):
            self.setWindowIcon(QIcon(_ICON_PATH))

        self._worker = None
        self._sent = 0
        self._failed = 0
        self._api_total = 0
        self._api_done_count = 0
        self._node_map = {}
        self._latencies = []

        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)
        main = QVBoxLayout(root)
        main.setContentsMargins(28, 22, 28, 22)
        main.setSpacing(16)

        main.addWidget(self._build_header())

        body = QHBoxLayout()
        body.setSpacing(16)
        body.addWidget(self._build_left_column(), 2)
        body.addWidget(self._build_right_column(), 3)
        main.addLayout(body, 1)

        # tick timer for the "UPTIME" pill
        self._uptime = 0
        self._uptime_timer = QTimer(self)
        self._uptime_timer.timeout.connect(self._tick_uptime)
        self._uptime_timer.start(1000)

    # ---------- builders ----------

    def _build_header(self) -> QWidget:
        header = QWidget()
        header.setObjectName("Header")
        lay = QHBoxLayout(header)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        tbox = QVBoxLayout()
        tbox.setSpacing(2)
        t = QLabel("VISION BOMBER")
        t.setObjectName("Title")
        s = QLabel("// sms + call flooding cockpit")
        s.setObjectName("Subtitle")
        tbox.addWidget(t)
        tbox.addWidget(s)
        lay.addLayout(tbox)
        lay.addStretch()

        self.uptime_pill = QLabel("UPTIME 00:00:00")
        self.uptime_pill.setObjectName("Pill")
        lay.addWidget(self.uptime_pill)

        self.proxy_dot = GlowDot(SUCCESS if path.exists("./proxies.txt") else DANGER, size=8)
        lay.addWidget(self.proxy_dot)

        self.proxy_pill = QLabel()
        self.proxy_pill.setObjectName("Pill")
        self._refresh_proxy_pill()
        lay.addWidget(self.proxy_pill)
        return header

    def _build_left_column(self) -> QWidget:
        wrap = QWidget()
        v = QVBoxLayout(wrap)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(16)

        # ---- control card
        card = QFrame()
        card.setObjectName("Card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(22, 22, 22, 22)
        cl.setSpacing(14)

        cl.addWidget(self._field_label("MODE"))
        self.mode = QComboBox()
        self.mode.addItems(["SMS Bomber", "Call Bomber"])
        cl.addWidget(self.mode)

        cl.addWidget(self._field_label("PHONE NUMBER"))
        self.number = QLineEdit()
        self.number.setPlaceholderText("9xxxxxxxxx")
        self.number.setValidator(QRegularExpressionValidator(QRegularExpression(r"^9\d{0,9}$")))
        cl.addWidget(self.number)

        cl.addWidget(self._field_label("REPEAT COUNT"))
        self.count = QSpinBox()
        self.count.setRange(1, 500)
        self.count.setValue(10)
        cl.addWidget(self.count)

        cl.addSpacing(4)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        cl.addWidget(self.progress)

        self.status_line = QLabel("READY")
        self.status_line.setStyleSheet(
            f"color:{FG_FAINT};font-size:10px;letter-spacing:2px;"
            f"font-family:'JetBrains Mono, Consolas, monospace';"
        )
        cl.addWidget(self.status_line)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self.start_btn = QPushButton("LAUNCH")
        self.start_btn.setObjectName("Primary")
        self.start_btn.setMinimumHeight(44)
        self.stop_btn = QPushButton("ABORT")
        self.stop_btn.setObjectName("Ghost")
        self.stop_btn.setMinimumHeight(44)
        self.stop_btn.setEnabled(False)
        self.start_btn.clicked.connect(self._start)
        self.stop_btn.clicked.connect(self._stop)
        btn_row.addWidget(self.start_btn, 2)
        btn_row.addWidget(self.stop_btn, 1)
        cl.addLayout(btn_row)

        v.addWidget(card)

        # ---- stat row
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self.card_sent = StatCard("sent", "0", SUCCESS)
        self.card_failed = StatCard("failed", "0", DANGER)
        self.card_apis = StatCard("apis", str(handler.sms_api_count), ACCENT_HI)
        stats.addWidget(self.card_sent)
        stats.addWidget(self.card_failed)
        stats.addWidget(self.card_apis)
        v.addLayout(stats)

        # ---- api node grid
        grid_card = QFrame()
        grid_card.setObjectName("ApiPanel")
        gc = QVBoxLayout(grid_card)
        gc.setContentsMargins(18, 16, 18, 16)
        gc.setSpacing(10)

        gtitle = QLabel("API NODES")
        gtitle.setStyleSheet(
            f"color:{FG_FAINT};font-size:10px;letter-spacing:2px;"
            f"font-family:'JetBrains Mono, Consolas, monospace';font-weight:600;"
        )
        gc.addWidget(gtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background:transparent;")

        node_host = QWidget()
        node_host.setStyleSheet("background:transparent;")
        self._node_layout = QGridLayout(node_host)
        self._node_layout.setContentsMargins(0, 0, 0, 0)
        self._node_layout.setHorizontalSpacing(4)
        self._node_layout.setVerticalSpacing(4)

        self._populate_nodes()

        scroll.setWidget(node_host)
        gc.addWidget(scroll, 1)
        v.addWidget(grid_card, 1)

        return wrap

    def _build_right_column(self) -> QWidget:
        wrap = QWidget()
        v = QVBoxLayout(wrap)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(16)

        self.console = QTextEdit()
        self.console.setObjectName("Console")
        self.console.setReadOnly(True)
        v.addWidget(self.console, 1)

        return wrap

    def _populate_nodes(self):
        apis = handler.sms
        cols = 20
        for i, func in enumerate(apis):
            node = ApiNode(func.__name__)
            self._node_map[func.__name__] = node
            self._node_layout.addWidget(node, i // cols, i % cols)

    def _field_label(self, text: str) -> QLabel:
        l = QLabel(text)
        l.setObjectName("FieldLabel")
        return l

    def _refresh_proxy_pill(self):
        on = path.exists("./proxies.txt")
        self.proxy_pill.setText("PROXIES ON" if on else "PROXIES OFF")
        self.proxy_pill.setStyleSheet(
            f"background:#1a1a20;border:1px solid {'#22c55e' if on else '#ef4444'};"
            f"border-radius:11px;padding:3px 10px;font-size:10px;letter-spacing:1px;"
            f"font-family:'JetBrains Mono, Consolas, monospace';"
            f"color:{'#22c55e' if on else '#ef4444'};font-weight:600;"
        )

    def _tick_uptime(self):
        self._uptime += 1
        h = self._uptime // 3600
        m = (self._uptime % 3600) // 60
        s = self._uptime % 60
        self.uptime_pill.setText(f"UPTIME {h:02d}:{m:02d}:{s:02d}")

    def _log(self, text: str, color: str = FG_DIM):
        ts = QDateTime.currentDateTime().toString("HH:mm:ss.zzz")
        self.console.append(
            f'<span style="color:#3a3a44">[{ts}]</span> '
            f'<span style="color:{color}">{text}</span>'
        )
        sb = self.console.verticalScrollBar()
        sb.setValue(sb.maximum())

    # ---------- actions ----------

    def _start(self):
        num = self.number.text()
        if len(num) != 10:
            self._log("invalid number — must be 10 digits starting with 9", DANGER)
            return

        self._sent = 0
        self._failed = 0
        self._api_done_count = 0
        self._latencies.clear()
        self.card_sent.set_value("0")
        self.card_failed.set_value("0")

        for node in self._node_map.values():
            node.set_state("idle")

        mode = "sms" if self.mode.currentIndex() == 0 else "call"
        proxies = None
        if path.exists("./proxies.txt"):
            p = Functions.get_proxy()
            if p:
                proxies = {"http": p, "https": p}

        total = self.count.value()
        api_total = handler.sms_api_count if mode == "sms" else handler.call_api_count
        self._api_total = total * api_total

        self.status_line.setText(f"ENGAGED · 0 / {self._api_total}")
        self.status_line.setStyleSheet(
            f"color:{ACCENT_HI};font-size:10px;letter-spacing:2px;"
            f"font-family:'JetBrains Mono, Consolas, monospace';"
        )
        self._log(
            f"launching {mode} flood — {total} rounds × {api_total} apis = "
            f"{self._api_total} requests",
            ACCENT_HI,
        )
        Sound.tick()

        self._worker = BomberWorker(mode, num, total, proxies)
        self._worker.api_done.connect(self._on_api_done)
        self._worker.finished_all.connect(self._on_finished)

        self.progress.setValue(0)
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self._worker.start()

    def _on_api_done(self, name: str, ok: bool, latency_ms: int):
        self._api_done_count += 1
        self._latencies.append(latency_ms)

        node = self._node_map.get(name)
        if node:
            node.set_state("success" if ok else "fail")

        if ok:
            self._sent += 1
            self.card_sent.set_value(str(self._sent))
            self._log(f"✓ {name}  <span style='color:#3a3a44'>{latency_ms}ms</span>", SUCCESS)
        else:
            self._failed += 1
            self.card_failed.set_value(str(self._failed))
            self._log(f"✗ {name}  <span style='color:#3a3a44'>{latency_ms}ms</span>", DANGER)

        if self._api_total:
            pct = int(self._api_done_count / self._api_total * 100)
            self.progress.setValue(pct)
            self.status_line.setText(f"ENGAGED · {self._api_done_count} / {self._api_total}")

    def _on_finished(self):
        avg = sum(self._latencies) / len(self._latencies) if self._latencies else 0
        self._log(
            f"done — {self._sent} sent, {self._failed} failed · avg {avg:.0f}ms",
            ACCENT_HI,
        )
        self.status_line.setText("COMPLETE")
        self.status_line.setStyleSheet(
            f"color:{SUCCESS};font-size:10px;letter-spacing:2px;"
            f"font-family:'JetBrains Mono, Consolas, monospace';"
        )
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        Sound.success()

    def _stop(self):
        if self._worker:
            self._worker.requestInterruption()
            self._log("abort requested — finishing current round", WARN)
        self.status_line.setText("ABORTING")
        self.status_line.setStyleSheet(
            f"color:{WARN};font-size:10px;letter-spacing:2px;"
            f"font-family:'JetBrains Mono, Consolas, monospace';"
        )
        self.stop_btn.setEnabled(False)