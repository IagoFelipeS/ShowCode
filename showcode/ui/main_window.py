from __future__ import annotations

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from sqlalchemy.orm import Session

from showcode.ui.library_tab import LibraryTab
from showcode.ui.shows_tab import ShowsTab


class MainWindow(QMainWindow):
    def __init__(self, session: Session):
        super().__init__()
        self.setWindowTitle("ShowCode — Organizador de músicas para shows de patinação")
        self.resize(1150, 680)

        header = QWidget()
        header.setObjectName("HeaderBar")
        title = QLabel("⛸ ShowCode")
        title.setObjectName("HeaderTitle")
        subtitle = QLabel("Organizador de músicas para shows de patinação")
        subtitle.setObjectName("HeaderSubtitle")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 14, 20, 14)
        header_layout.addWidget(title)
        header_layout.addSpacing(16)
        header_layout.addWidget(subtitle)
        header_layout.addStretch()

        self.tabs = QTabWidget()
        self.library_tab = LibraryTab(session)
        self.shows_tab = ShowsTab(session)
        self.tabs.addTab(self.shows_tab, "Shows")
        self.tabs.addTab(self.library_tab, "Biblioteca de músicas")
        self.tabs.currentChanged.connect(self._tab_changed)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(header)
        layout.addWidget(self.tabs)
        self.setCentralWidget(central)

    def _tab_changed(self, index: int) -> None:
        if self.tabs.widget(index) is self.shows_tab:
            self.shows_tab.refresh_shows()
        else:
            self.library_tab.refresh_categories()
            self.library_tab.refresh()
