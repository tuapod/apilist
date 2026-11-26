from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QWidget, QGraphicsOpacityEffect
)
from PySide6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, Property, QTimer, QSize, Signal
)
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QFont
from gui.theme import (
    BG_CARD, BORDER, FG, FG_DIM, FG_FAINT, ACCENT, SUCCESS, DANGER,
    FONT_MONO, FONT_UI
)


class GlowDot(QWidget):
    """Pulsing status dot. Colors: accent (idle), success (active), danger."""
    def __init__(self, color: str = SUCCESS, size: int = 10, parent=None):
        super().__init__(parent)
        self._color = QColor(color)
        self._pulse = 1.0
        self._direction = -1
        self.setFixedSize(QSize(size + 10, size + 10))

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(40)

    def _tick(self):
        self._pulse += self._direction * 0.04
        if self._pulse <= 0.4:
            self._pulse = 0.4
            self._direction = 1
        elif self._pulse >= 1.0:
            self._pulse = 1.0
            self._direction = -1
        self.update()

    def set_color(self, color: str):
        self._color = QColor(color)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2
        r = 4

        glow = QColor(self._color)
        glow.setAlphaF(0.35 * self._pulse)
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(glow))
        p.drawEllipse(int(cx - r * 2.2), int(cy - r * 2.2),
                      int(r * 4.4), int(r * 4.4))

        core = QColor(self._color)
        core.setAlphaF(self._pulse)
        p.setBrush(QBrush(core))
        p.drawEllipse(int(cx - r), int(cy - r), int(r * 2), int(r * 2))


class AnimatedLabel(QLabel):
    """QLabel whose text can tween between numbers."""
    def __init__(self, text: str = "0", parent=None):
        super().__init__(text, parent)
        self._current = 0
        self._target = 0
        self._anim = QPropertyAnimation(self, b"value")
        self._anim.setDuration(420)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)

    def _get_value(self):
        return self._current

    def _set_value(self, v):
        self._current = v
        self.setText(str(int(v)))

    value = Property(float, _get_value, _set_value)

    def set_number(self, n: int):
        self._target = n
        self._anim.stop()
        self._anim.setStartValue(float(self._current))
        self._anim.setEndValue(float(n))
        self._anim.start()


class StatCard(QFrame):
    def __init__(self, label: str, value: str = "0", color: str = FG, parent=None):
        super().__init__(parent)
        self.setObjectName("StatCard")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(4)

        top = QHBoxLayout()
        top.setSpacing(6)
        self._dot = GlowDot(color, size=6)
        self._label = QLabel(label.upper())
        self._label.setStyleSheet(
            f"color:{FG_FAINT};font-size:10px;letter-spacing:2px;"
            f"font-family:'{FONT_MONO}';font-weight:600;"
        )
        top.addWidget(self._dot)
        top.addWidget(self._label)
        top.addStretch()

        self._value = AnimatedLabel(value)
        self._value.setStyleSheet(
            f"color:{color};font-size:28px;font-weight:700;"
            f"font-family:'{FONT_MONO}';letter-spacing:1px;"
        )
        lay.addLayout(top)
        lay.addWidget(self._value)

    def set_value(self, v: str):
        try:
            self._value.set_number(int(v))
        except ValueError:
            self._value.setText(v)

    def set_color(self, color: str):
        self._value.setStyleSheet(
            f"color:{color};font-size:28px;font-weight:700;"
            f"font-family:'{FONT_MONO}';letter-spacing:1px;"
        )
        self._dot.set_color(color)


class ApiNode(QWidget):
    """A tiny tile representing one API endpoint. Lights up on success/failure."""
    def __init__(self, name: str, parent=None):
        super().__init__(parent)
        self.name = name
        self.setFixedSize(12, 12)
        self._state = "idle"  # idle | active | success | fail
        self._tooltip_timer = None
        self.setToolTip(name)

    def _tone(self):
        return {
            "idle": QColor(BORDER),
            "active": QColor(ACCENT),
            "success": QColor(SUCCESS),
            "fail": QColor(DANGER),
        }[self._state]

    def set_state(self, state: str):
        self._state = state
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = self._tone()
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(c))
        p.drawRoundedRect(0, 0, self.width(), self.height(), 3, 3)

        if self._state != "idle":
            glow = QColor(c)
            glow.setAlphaF(0.35)
            p.setBrush(QBrush(glow))
            p.drawRoundedRect(-2, -2, self.width() + 4, self.height() + 4, 5, 5)