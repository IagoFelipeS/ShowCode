import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

from showcode.db import create_session
from showcode.services import library, shows
from showcode.ui.main_window import MainWindow


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def test_main_window_renders_data(app):
    session = create_session(":memory:")
    music = library.add_music(session, "Carmen", artist="Bizet", duration_seconds=180, category="Clássica")
    show = shows.create_show(session, "Show Teste")
    shows.add_item(session, show, music, performer="Ana")

    window = MainWindow(session)
    window.show()

    assert window.library_tab.table.rowCount() == 1
    assert window.library_tab.table.item(0, 0).text() == "Carmen"

    window.tabs.setCurrentWidget(window.shows_tab)
    assert window.shows_tab.show_combo.count() == 1
    assert window.shows_tab.lineup_list.count() == 1
    assert "Ana" in window.shows_tab.lineup_list.item(0).text()
    assert "Carmen" in window.shows_tab.lineup_list.item(0).text()
    assert window.shows_tab.player.performer_label.text() == "Ana"

    window.close()
    session.close()
