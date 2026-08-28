from __future__ import annotations

from PySide6.QtWidgets import QMainWindow, QTabWidget
from sqlalchemy.orm import Session

from showcode.ui.library_tab import LibraryTab
from showcode.ui.shows_tab import ShowsTab


class MainWindow(QMainWindow):
    def __init__(self, session: Session):
        super().__init__()
        self.setWindowTitle("ShowCode — Organizador de músicas para shows de patinação")
        self.resize(1100, 650)

        self.tabs = QTabWidget()
        self.library_tab = LibraryTab(session)
        self.shows_tab = ShowsTab(session)
        self.tabs.addTab(self.library_tab, "Biblioteca de músicas")
        self.tabs.addTab(self.shows_tab, "Shows")
        self.tabs.currentChanged.connect(self._tab_changed)
        self.setCentralWidget(self.tabs)

    def _tab_changed(self, index: int) -> None:
        if self.tabs.widget(index) is self.shows_tab:
            self.shows_tab.refresh_shows()
        else:
            self.library_tab.refresh_categories()
            self.library_tab.refresh()
