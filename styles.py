from gui.theme import (
    BG_DEEP, BG_ROOT, BG_CARD, BG_ELEV, BORDER, BORDER_FOCUS,
    FG, FG_DIM, FG_FAINT, ACCENT, ACCENT_HI, ACCENT_GLOW,
    SUCCESS, DANGER, FONT_MONO, FONT_UI,
)

STYLESHEET = f"""
* {{ font-family: '{FONT_UI}'; }}

QMainWindow, QWidget#Root {{
    background: {BG_ROOT};
    color: {FG};
}}

QWidget#Header {{
    background: transparent;
}}

QLabel#Title {{
    font-size: 20px;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: 4px;
}}

QLabel#Subtitle {{
    font-size: 11px;
    color: {FG_FAINT};
    letter-spacing: 2px;
    font-family: '{FONT_MONO}';
}}

QLabel#Pill {{
    background: {BG_ELEV};
    border: 1px solid {BORDER};
    border-radius: 11px;
    padding: 3px 10px;
    font-size: 10px;
    letter-spacing: 1px;
    font-family: '{FONT_MONO}';
    color: {FG_DIM};
}}

QFrame#Card {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}

QFrame#Card:hover {{
    border: 1px solid #32323c;
}}

QFrame#StatCard {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}

QFrame#ApiPanel {{
    background: {BG_DEEP};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}

QLabel#FieldLabel {{
    color: {FG_FAINT};
    font-size: 10px;
    letter-spacing: 2px;
    font-family: '{FONT_MONO}';
    font-weight: 600;
}}

QLineEdit, QComboBox, QSpinBox {{
    background: {BG_ELEV};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 10px 14px;
    color: {FG};
    font-size: 13px;
    font-family: '{FONT_MONO}';
    selection-background-color: {ACCENT};
}}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border: 1px solid {ACCENT};
    background: #1d1d24;
}}

QComboBox::drop-down {{ border: none; width: 28px; }}
QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {FG_DIM};
    margin-right: 10px;
}}
QComboBox QAbstractItemView {{
    background: {BG_ELEV};
    border: 1px solid {BORDER};
    border-radius: 8px;
    selection-background-color: {ACCENT};
    padding: 4px;
    outline: none;
    color: {FG};
}}

QSpinBox::up-button, QSpinBox::down-button {{
    background: {BG_ELEV};
    border: 1px solid {BORDER};
    width: 20px;
    border-radius: 4px;
    margin: 2px;
}}
QSpinBox::up-arrow {{
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 5px solid {FG_DIM};
}}
QSpinBox::down-arrow {{
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {FG_DIM};
}}

QPushButton#Primary {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 {ACCENT}, stop:1 {ACCENT_GLOW});
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 2px;
    font-family: '{FONT_MONO}';
}}
QPushButton#Primary:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 {ACCENT_HI}, stop:1 {ACCENT_HI});
}}
QPushButton#Primary:pressed {{ background: {ACCENT}; }}
QPushButton#Primary:disabled {{
    background: {BG_ELEV}; color: {FG_FAINT};
}}

QPushButton#Ghost {{
    background: transparent;
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 10px 20px;
    color: {FG_DIM};
    font-size: 11px;
    letter-spacing: 2px;
    font-family: '{FONT_MONO}';
    font-weight: 600;
}}
QPushButton#Ghost:hover {{ border-color: {ACCENT}; color: {FG}; }}
QPushButton#Ghost:disabled {{ color: {FG_FAINT}; border-color: {BORDER}; }}

QTextEdit#Console {{
    background: {BG_DEEP};
    border: 1px solid {BORDER};
    border-radius: 12px;
    color: {FG_DIM};
    font-family: '{FONT_MONO}';
    font-size: 12px;
    padding: 14px;
    selection-background-color: {ACCENT};
}}

QProgressBar {{
    background: {BG_ELEV};
    border: none;
    border-radius: 4px;
    height: 8px;
    text-align: center;
    color: transparent;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {ACCENT}, stop:0.5 {ACCENT_HI}, stop:1 {SUCCESS});
    border-radius: 4px;
}}

QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {BORDER};
    border-radius: 4px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: {ACCENT}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
"""