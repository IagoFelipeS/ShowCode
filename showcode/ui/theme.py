"""Tema visual do ShowCode (dark, estilo software de palco)."""

from __future__ import annotations

from PySide6.QtWidgets import QApplication

ACCENT = "#4da3ff"
ACCENT_HOVER = "#6cb4ff"
ACCENT_PRESSED = "#3d8de0"
DANGER = "#e05563"
BG = "#14161b"
SURFACE = "#1d2027"
SURFACE_2 = "#252932"
BORDER = "#343a46"
TEXT = "#e8eaed"
TEXT_MUTED = "#98a2b3"

QSS = f"""
* {{
    font-family: "Segoe UI", "Inter", "Ubuntu", "Helvetica Neue", sans-serif;
    font-size: 13px;
    color: {TEXT};
}}

QMainWindow, QDialog {{
    background-color: {BG};
}}

#HeaderBar {{
    background-color: {SURFACE};
    border-bottom: 1px solid {BORDER};
}}
#HeaderTitle {{
    font-size: 20px;
    font-weight: 700;
    color: {TEXT};
}}
#HeaderTitle .accent, #HeaderAccent {{
    color: {ACCENT};
}}
#HeaderSubtitle {{
    font-size: 12px;
    color: {TEXT_MUTED};
}}

#ShowTitle {{
    font-size: 17px;
    font-weight: 700;
    color: {TEXT};
}}
#MutedLabel {{
    color: {TEXT_MUTED};
    font-size: 12px;
}}
#SectionLabel {{
    color: {TEXT_MUTED};
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
}}

QTabWidget::pane {{
    border: none;
    background-color: {BG};
}}
QTabBar {{
    background-color: {SURFACE};
}}
QTabBar::tab {{
    background: transparent;
    color: {TEXT_MUTED};
    padding: 10px 22px;
    border: none;
    border-bottom: 2px solid transparent;
    font-weight: 600;
}}
QTabBar::tab:hover {{
    color: {TEXT};
}}
QTabBar::tab:selected {{
    color: {ACCENT};
    border-bottom: 2px solid {ACCENT};
}}

QPushButton {{
    background-color: {SURFACE_2};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: #2d323d;
    border-color: #454c5a;
}}
QPushButton:pressed {{
    background-color: {SURFACE};
}}
QPushButton:disabled {{
    color: {TEXT_MUTED};
    background-color: {SURFACE};
}}
QPushButton[variant="primary"] {{
    background-color: {ACCENT};
    border-color: {ACCENT};
    color: #0c1220;
}}
QPushButton[variant="primary"]:hover {{
    background-color: {ACCENT_HOVER};
    border-color: {ACCENT_HOVER};
}}
QPushButton[variant="primary"]:pressed {{
    background-color: {ACCENT_PRESSED};
}}
QPushButton[variant="danger"] {{
    background-color: transparent;
    border-color: #55404a;
    color: {DANGER};
}}
QPushButton[variant="danger"]:hover {{
    background-color: rgba(224, 85, 99, 0.12);
    border-color: {DANGER};
}}

QLineEdit, QTextEdit, QComboBox, QDoubleSpinBox, QSpinBox, QDateEdit {{
    background-color: {SURFACE_2};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 6px 10px;
    selection-background-color: {ACCENT};
    selection-color: #0c1220;
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus,
QDoubleSpinBox:focus, QSpinBox:focus, QDateEdit:focus {{
    border-color: {ACCENT};
}}
QLineEdit::placeholder {{
    color: {TEXT_MUTED};
}}

QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {TEXT_MUTED};
    margin-right: 8px;
}}
QComboBox QAbstractItemView {{
    background-color: {SURFACE_2};
    border: 1px solid {BORDER};
    selection-background-color: {ACCENT};
    selection-color: #0c1220;
    outline: none;
}}

QTableWidget {{
    background-color: {SURFACE};
    alternate-background-color: {SURFACE_2};
    border: 1px solid {BORDER};
    border-radius: 8px;
    gridline-color: transparent;
    outline: none;
}}
QTableWidget::item {{
    padding: 6px 8px;
    border: none;
}}
QTableWidget::item:selected {{
    background-color: rgba(77, 163, 255, 0.22);
    color: {TEXT};
}}
QHeaderView::section {{
    background-color: {SURFACE};
    color: {TEXT_MUTED};
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    padding: 9px 8px;
    border: none;
    border-bottom: 2px solid {BORDER};
}}
QTableCornerButton::section {{
    background-color: {SURFACE};
    border: none;
    border-bottom: 2px solid {BORDER};
}}

QListWidget {{
    background-color: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 8px;
    outline: none;
    padding: 4px;
}}
QListWidget::item {{
    padding: 9px 10px;
    border-radius: 6px;
    color: {TEXT};
}}
QListWidget::item:hover {{
    background-color: {SURFACE_2};
}}
QListWidget::item:selected {{
    background-color: rgba(77, 163, 255, 0.22);
    color: {TEXT};
}}

QSplitter::handle {{
    background-color: transparent;
    width: 10px;
}}

QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: #3d4450;
    border-radius: 4px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: #4a5261;
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
    margin: 2px;
}}
QScrollBar::handle:horizontal {{
    background: #3d4450;
    border-radius: 4px;
    min-width: 30px;
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    width: 0; height: 0;
}}
QScrollBar::add-page, QScrollBar::sub-page {{
    background: transparent;
}}

QMessageBox, QDialog QLabel {{
    background-color: transparent;
}}

#PlayerCard {{
    background-color: {SURFACE};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
#NowPlayingNumber {{
    color: {ACCENT};
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}}
#NowPlayingTitle {{
    font-size: 26px;
    font-weight: 700;
}}
#NowPlayingSub {{
    font-size: 15px;
    color: {TEXT_MUTED};
}}
#WarningLabel {{
    color: #e8b34b;
    font-size: 12px;
}}
#PlayButton {{
    min-width: 64px;
    max-width: 64px;
    min-height: 64px;
    max-height: 64px;
    border-radius: 32px;
    font-size: 22px;
    background-color: {ACCENT};
    border: none;
    color: #0c1220;
}}
#PlayButton:hover {{
    background-color: {ACCENT_HOVER};
}}
#PlayButton:disabled {{
    background-color: {SURFACE_2};
    color: {TEXT_MUTED};
}}
QPushButton[transport="true"] {{
    min-width: 44px;
    max-width: 44px;
    min-height: 44px;
    max-height: 44px;
    border-radius: 22px;
    font-size: 15px;
    padding: 0;
}}

QSlider::groove:horizontal {{
    height: 6px;
    background: {BORDER};
    border-radius: 3px;
}}
QSlider::sub-page:horizontal {{
    background: {ACCENT};
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {TEXT};
    width: 14px;
    height: 14px;
    margin: -4px 0;
    border-radius: 7px;
}}
QSlider::handle:horizontal:hover {{
    background: #ffffff;
}}
QSlider:disabled::sub-page:horizontal {{
    background: {SURFACE_2};
}}

#LineupList::item {{
    padding: 10px 12px;
}}

QMenu {{
    background-color: {SURFACE_2};
    border: 1px solid {BORDER};
    padding: 4px;
}}
QMenu::item {{
    padding: 7px 20px;
    border-radius: 4px;
}}
QMenu::item:selected {{
    background-color: {ACCENT};
    color: #0c1220;
}}

QToolTip {{
    background-color: {SURFACE_2};
    color: {TEXT};
    border: 1px solid {BORDER};
    padding: 4px 8px;
}}

QCalendarWidget QWidget {{
    background-color: {SURFACE_2};
}}
QCalendarWidget QAbstractItemView {{
    selection-background-color: {ACCENT};
    selection-color: #0c1220;
}}
"""


def apply_theme(app: QApplication) -> None:
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
