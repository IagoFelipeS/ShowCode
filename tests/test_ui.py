"""Testes da interface, rodando sem tela (offscreen)."""

from pathlib import Path

import pytest

from PySide6.QtMultimedia import QMediaPlayer

from showcode.settings import DEFAULTS
from showcode.ui.main_window import MainWindow


@pytest.fixture
def window(qapp, music_folder: Path, tmp_path: Path):
    settings = dict(DEFAULTS)
    settings["folder"] = ""
    win = MainWindow(settings)
    win.recursive_check.setChecked(False)
    win.load_folder(music_folder)
    yield win
    win._player.stop()
    win.deleteLater()


def test_folder_fills_table(window, music_folder: Path):
    assert window.table.rowCount() == 3
    assert window.table.item(0, 1).text() == "1 - primeira"
    assert window.table.item(2, 1).text() == "10 - decima"
    assert window.folder_label.text() == str(music_folder)


def test_duration_column_filled(window):
    assert window.table.item(0, 3).text() != "--:--"


def test_empty_folder_disables_controls(qapp, tmp_path: Path):
    win = MainWindow(dict(DEFAULTS))
    win.load_folder(tmp_path)
    assert win.table.rowCount() == 0
    assert not win.player_bar.play_button.isEnabled()
    win.deleteLater()


def test_play_index_sets_current_track(window):
    window.play_index(1)
    assert window._current == 1
    assert window.player_bar.title_label.text() == "2 - segunda"
    assert window.table.item(1, 0).text() == "▶"
    assert window.table.item(0, 0).text() == ""
    assert window._player.source().toLocalFile().endswith("2 - segunda.wav")


def test_play_index_out_of_range_is_ignored(window):
    window.play_index(99)
    assert window._current is None


def test_next_and_previous(window):
    window.play_index(0)
    window.play_next()
    assert window._current == 1
    window.play_previous()
    assert window._current == 0


def test_next_stops_at_end(window):
    window.play_index(2)
    window.play_next()
    assert window._current == 2
    assert "última" in window.statusBar().currentMessage()


def test_previous_stops_at_start(window):
    window.play_index(0)
    window.play_previous()
    assert window._current == 0
    assert "primeira" in window.statusBar().currentMessage()


def test_toggle_play_pauses_when_playing(window, monkeypatch):
    """Tocando + Espaço = pausa (sem recarregar a música)."""
    calls: list[str] = []
    monkeypatch.setattr(
        window._player, "playbackState", lambda: QMediaPlayer.PlaybackState.PlayingState
    )
    monkeypatch.setattr(window._player, "pause", lambda: calls.append("pause"))
    monkeypatch.setattr(window._player, "setSource", lambda url: calls.append("setSource"))
    window.toggle_play()
    assert calls == ["pause"]


def test_toggle_play_resumes_instead_of_restarting(window, monkeypatch):
    """Pausado + Espaço = retoma de onde parou, não volta ao início."""
    window.play_index(0)
    calls: list[str] = []
    monkeypatch.setattr(
        window._player, "playbackState", lambda: QMediaPlayer.PlaybackState.PausedState
    )
    monkeypatch.setattr(window._player, "play", lambda: calls.append("play"))
    monkeypatch.setattr(window._player, "setSource", lambda url: calls.append("setSource"))
    window.toggle_play()
    assert calls == ["play"]
    assert window._current == 0


def test_toggle_play_uses_selection_when_nothing_playing(window):
    window.table.selectRow(2)
    window.toggle_play()
    assert window._current == 2


def test_stop_resets_progress(window):
    window.play_index(0)
    window.stop()
    assert window._player.playbackState() == QMediaPlayer.PlaybackState.StoppedState
    assert window.player_bar.position_slider.value() == 0
    assert window.player_bar.elapsed_label.text() == "--:--"


def test_volume_changes_audio_output(window):
    window.player_bar.set_volume(0)
    assert window._audio_output.volume() == pytest.approx(0.0, abs=1e-6)
    window.player_bar.set_volume(100)
    assert window._audio_output.volume() == pytest.approx(1.0, abs=1e-6)
    window.player_bar.set_volume(50)
    assert 0.0 < window._audio_output.volume() < 1.0
    assert window.player_bar.volume_label.text() == "50%"


def test_volume_shortcut_steps_and_clamps(window):
    window.player_bar.set_volume(98)
    window._nudge_volume(5)
    assert window.player_bar.volume() == 100
    window.player_bar.set_volume(2)
    window._nudge_volume(-5)
    assert window.player_bar.volume() == 0


def test_search_hides_rows(window):
    window.search_edit.setText("segunda")
    assert window.table.isRowHidden(0)
    assert not window.table.isRowHidden(1)
    window.search_edit.setText("")
    assert not window.table.isRowHidden(0)


def test_missing_file_warns_and_does_not_crash(window, no_modal_dialogs):
    window._tracks[0].path.unlink()
    window.play_index(0)
    assert window._current is None
    assert no_modal_dialogs and "não encontrado" in no_modal_dialogs[0][0]


def test_recursive_toggle_reloads(window):
    window.recursive_check.setChecked(True)
    assert window.table.rowCount() == 4


def test_reload_keeps_current_track(window):
    window.play_index(1)
    window.reload_folder()
    assert window._current == 1
    assert window.table.item(1, 0).text() == "▶"


def test_close_saves_settings(qapp, music_folder: Path, tmp_path: Path, monkeypatch):
    import showcode.ui.main_window as mw

    saved = {}
    monkeypatch.setattr(mw, "save_settings", lambda data: saved.update(data))
    win = MainWindow(dict(DEFAULTS))
    win.load_folder(music_folder)
    win.player_bar.set_volume(33)
    win.close()
    assert saved["volume"] == 33
    assert saved["folder"] == str(music_folder)
