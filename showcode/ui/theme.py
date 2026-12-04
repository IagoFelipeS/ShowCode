"""Tema escuro da interface."""

from __future__ import annotations

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

BACKGROUND = "#15171c"
SURFACE = "#1d2027"
SURFACE_LIGHT = "#262a33"
BORDER = "#323742"
TEXT = "#e7e9ee"
TEXT_MUTED = "#8b919e"
ACCENT = "#4c8dff"
ACCENT_HOVER = "#639cff"
ACCENT_DISABLED = "#2d3a56"
SELECTION = "#2b3348"

STYLESHEET = f"""
QWidget {{
    background-color: {BACKGROUND};
    color: {TEXT};
    font-size: 13px;
}}

QLabel#TrackTitle {{
    font-size: 17px;
    font-weight: 600;
}}

QLabel#TrackSubtitle, QLabel#Muted, QLabel#FolderPath {{
    color: {TEXT_MUTED};
}}

QLabel#FolderPath {{
    font-size: 12px;
}}

QFrame#PlayerBar {{
    background-color: {SURFACE};
    border-top: 1px solid {BORDER};
}}

QPushButton {{
    background-color: {SURFACE_LIGHT};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 7px 14px;
    color: {TEXT};
}}

QPushButton:hover {{
    background-color: #2f3440;
}}

QPushButton:pressed {{
    background-color: #383e4c;
}}

QPushButton:disabled {{
    color: #5b616d;
    background-color: #1f232b;
}}

QPushButton#PlayButton {{
    background-color: {ACCENT};
    border: none;
    border-radius: 24px;
    min-width: 48px;
    min-height: 48px;
    max-width: 48px;
    max-height: 48px;
    font-size: 18px;
    color: #ffffff;
}}

QPushButton#PlayButton:hover {{
    background-color: {ACCENT_HOVER};
}}

QPushButton#PlayButton:disabled {{
    background-color: {ACCENT_DISABLED};
    color: #8b919e;
}}

QPushButton#StepButton {{
    border-radius: 18px;
    min-width: 36px;
    min-height: 36px;
    max-width: 36px;
    max-height: 36px;
    padding: 0px;
    font-size: 14px;
}}

QLineEdit {{
    background-color: {SURFACE_LIGHT};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 7px 10px;
    selection-background-color: {ACCENT};
}}

QLineEdit:focus {{
    border: 1px solid {ACCENT};
}}

QTableWidget {{
    background-color: {SURFACE};
    alternate-background-color: #20242c;
    border: 1px solid {BORDER};
    border-radius: 8px;
    gridline-color: transparent;
    selection-background-color: {SELECTION};
    selection-color: {TEXT};
    outline: none;
}}

QTableWidget::item {{
    padding: 7px 8px;
    border: none;
}}

QTableWidget::item:selected {{
    background-color: {SELECTION};
}}

QHeaderView::section {{
    background-color: {SURFACE};
    color: {TEXT_MUTED};
    border: none;
    border-bottom: 1px solid {BORDER};
    padding: 8px;
    font-weight: 600;
}}

QTableCornerButton::section {{
    background-color: {SURFACE};
    border: none;
}}

QSlider::groove:horizontal {{
    height: 4px;
    background: #353a46;
    border-radius: 2px;
}}

QSlider::sub-page:horizontal {{
    background: {ACCENT};
    border-radius: 2px;
}}

QSlider::handle:horizontal {{
    background: #ffffff;
    width: 13px;
    height: 13px;
    margin: -5px 0;
    border-radius: 7px;
}}

QSlider::handle:horizontal:disabled {{
    background: #5b616d;
}}

QSlider::sub-page:horizontal:disabled {{
    background: #434956;
}}

QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 0px;
}}

QScrollBar::handle:vertical {{
    background: #3a404d;
    border-radius: 5px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background: #474e5d;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    height: 0px;
}}

QStatusBar {{
    background-color: {SURFACE};
    color: {TEXT_MUTED};
    border-top: 1px solid {BORDER};
}}

QToolTip {{
    background-color: {SURFACE_LIGHT};
    color: {TEXT};
    border: 1px solid {BORDER};
    padding: 4px;
}}
"""


def apply_theme(app: QApplication) -> None:
    """Aplica paleta e stylesheet escuros no app."""
    app.setStyle("Fusion")

    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(BACKGROUND))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Base, QColor(SURFACE))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(SURFACE_LIGHT))
    palette.setColor(QPalette.ColorRole.Text, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Button, QColor(SURFACE_LIGHT))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(ACCENT))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(SURFACE_LIGHT))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(TEXT))
    app.setPalette(palette)
    app.setStyleSheet(STYLESHEET)
