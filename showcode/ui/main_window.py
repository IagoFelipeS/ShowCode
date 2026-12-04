"""Janela principal: lista das músicas da pasta + player."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QFont, QKeySequence, QShortcut
from PySide6.QtMultimedia import QAudio, QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..library import Track, format_time, scan_folder
from ..settings import load_settings, save_settings
from .player_bar import PlayerBar

SEEK_STEP_MS = 5000
VOLUME_STEP = 5
TRACK_ROLE = int(Qt.ItemDataRole.UserRole) + 1


class MainWindow(QMainWindow):
    def __init__(self, settings: dict | None = None) -> None:
        super().__init__()
        self.setWindowTitle("ShowCode — Player")
        self.resize(980, 640)
        self.setMinimumSize(720, 480)

        self._settings = settings if settings is not None else load_settings()
        self._tracks: list[Track] = []
        self._current: int | None = None
        self._folder: Path | None = None

        self._build_player()
        self._build_ui()
        self._build_shortcuts()

        self.player_bar.set_volume(int(self._settings.get("volume", 70)))
        self._apply_volume(self.player_bar.volume())
        self.recursive_check.setChecked(bool(self._settings.get("recursive", True)))

        saved_folder = self._settings.get("folder") or ""
        if saved_folder and Path(saved_folder).is_dir():
            self.load_folder(Path(saved_folder))
        else:
            self.statusBar().showMessage("Escolha a pasta com as suas músicas (Ctrl+O).")

    # --------------------------------------------------------------- construção

    def _build_player(self) -> None:
        self._player = QMediaPlayer(self)
        self._audio_output = QAudioOutput(self)
        self._player.setAudioOutput(self._audio_output)

        self._player.positionChanged.connect(self._on_position_changed)
        self._player.durationChanged.connect(self._on_duration_changed)
        self._player.playbackStateChanged.connect(self._on_playback_state_changed)
        self._player.mediaStatusChanged.connect(self._on_media_status_changed)
        self._player.errorOccurred.connect(self._on_error)

    def _build_ui(self) -> None:
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ----- topo: pasta e busca -----
        self.folder_button = QPushButton("Escolher pasta…")
        self.folder_button.setToolTip("Selecionar a pasta com as músicas (Ctrl+O)")
        self.folder_button.clicked.connect(self.choose_folder)

        self.reload_button = QPushButton("Recarregar")
        self.reload_button.setToolTip("Reler a pasta (F5)")
        self.reload_button.clicked.connect(self.reload_folder)
        self.reload_button.setEnabled(False)

        self.folder_label = QLabel("Nenhuma pasta escolhida")
        self.folder_label.setObjectName("FolderPath")
        self.folder_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        self.recursive_check = QCheckBox("Incluir subpastas")
        self.recursive_check.setChecked(True)
        self.recursive_check.toggled.connect(self._on_recursive_toggled)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Buscar por título ou artista…   (Ctrl+F)")
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setFixedWidth(280)
        self.search_edit.textChanged.connect(self._apply_filter)

        top = QHBoxLayout()
        top.setContentsMargins(18, 16, 18, 10)
        top.setSpacing(10)
        top.addWidget(self.folder_button)
        top.addWidget(self.reload_button)
        top.addWidget(self.folder_label, 1)
        top.addWidget(self.recursive_check)
        top.addWidget(self.search_edit)
        layout.addLayout(top)

        # ----- lista de músicas -----
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["", "Título", "Artista", "Duração"])
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setWordWrap(False)
        self.table.activated.connect(self._on_row_activated)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setHighlightSections(False)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        duration_header = self.table.horizontalHeaderItem(3)
        if duration_header is not None:
            duration_header.setTextAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            )
        self.table.setColumnWidth(0, 30)
        self.table.setColumnWidth(2, 220)
        self.table.setColumnWidth(3, 90)

        table_holder = QWidget()
        table_layout = QVBoxLayout(table_holder)
        table_layout.setContentsMargins(18, 0, 18, 14)
        table_layout.addWidget(self.table)
        layout.addWidget(table_holder, 1)

        # ----- barra do player -----
        self.player_bar = PlayerBar()
        self.player_bar.playPauseClicked.connect(self.toggle_play)
        self.player_bar.stopClicked.connect(self.stop)
        self.player_bar.prevClicked.connect(self.play_previous)
        self.player_bar.nextClicked.connect(self.play_next)
        self.player_bar.seeked.connect(self._player.setPosition)
        self.player_bar.volumeChanged.connect(self._on_volume_slider_changed)
        layout.addWidget(self.player_bar)

        self.setCentralWidget(central)
        self.statusBar()

    def _build_shortcuts(self) -> None:
        def shortcut(keys: str, slot) -> None:
            sc = QShortcut(QKeySequence(keys), self)
            sc.setContext(Qt.ShortcutContext.ApplicationShortcut)
            sc.activated.connect(slot)

        shortcut("Space", self.toggle_play)
        shortcut("Ctrl+O", self.choose_folder)
        shortcut("F5", self.reload_folder)
        shortcut("Ctrl+F", self.search_edit.setFocus)
        shortcut("Ctrl+Up", lambda: self._nudge_volume(VOLUME_STEP))
        shortcut("Ctrl+Down", lambda: self._nudge_volume(-VOLUME_STEP))
        shortcut("Ctrl+Right", lambda: self._nudge_position(SEEK_STEP_MS))
        shortcut("Ctrl+Left", lambda: self._nudge_position(-SEEK_STEP_MS))
        shortcut("Ctrl+Shift+Right", self.play_next)
        shortcut("Ctrl+Shift+Left", self.play_previous)

    # -------------------------------------------------------------------- pasta

    def choose_folder(self) -> None:
        start = str(self._folder) if self._folder else str(Path.home())
        folder = QFileDialog.getExistingDirectory(self, "Escolher pasta de músicas", start)
        if folder:
            self.load_folder(Path(folder))

    def reload_folder(self) -> None:
        if self._folder:
            playing_path = self._tracks[self._current].path if self._current is not None else None
            self.load_folder(self._folder, keep_current=playing_path)

    def load_folder(self, folder: Path, keep_current: Path | None = None) -> None:
        """Lê a pasta e preenche a lista."""
        folder = Path(folder)
        if not folder.is_dir():
            QMessageBox.warning(self, "Pasta não encontrada", f"Não consegui abrir:\n{folder}")
            self.statusBar().showMessage("Pasta não encontrada.")
            return

        self.setCursor(Qt.CursorShape.WaitCursor)
        self.statusBar().showMessage(f"Lendo {folder}…")
        try:
            tracks = scan_folder(folder, recursive=self.recursive_check.isChecked())
        finally:
            self.unsetCursor()

        self._folder = folder
        self._tracks = tracks
        self._settings["folder"] = str(folder)
        self.folder_label.setText(str(folder))
        self.reload_button.setEnabled(True)

        # Se a música que estava tocando continua na pasta, mantém o destaque.
        self._current = None
        if keep_current is not None:
            for index, track in enumerate(tracks):
                if track.path == keep_current:
                    self._current = index
                    break
        if self._current is None and self._player.playbackState() != QMediaPlayer.PlaybackState.StoppedState:
            self.stop()

        self._populate_table()
        self._apply_filter(self.search_edit.text())

        if tracks:
            total = sum(t.duration for t in tracks)
            self.statusBar().showMessage(
                f"{len(tracks)} música(s) — {format_time(total)} no total. "
                "Dê dois cliques (ou Enter) para tocar."
            )
            self.player_bar.set_controls_enabled(True)
            if self._current is None:
                self.table.selectRow(0)
                self._show_selected_in_bar()
        else:
            self.player_bar.set_controls_enabled(False)
            self.player_bar.set_track("Nenhuma música encontrada", str(folder))
            self.statusBar().showMessage(
                "Nenhum arquivo de áudio nessa pasta. Tente marcar 'Incluir subpastas'."
            )

    def _on_recursive_toggled(self, checked: bool) -> None:
        self._settings["recursive"] = bool(checked)
        if self._folder:
            self.reload_folder()

    # --------------------------------------------------------------------- lista

    def _populate_table(self) -> None:
        self.table.setRowCount(0)
        self.table.setRowCount(len(self._tracks))
        for row, track in enumerate(self._tracks):
            marker = QTableWidgetItem("")
            marker.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            marker.setData(TRACK_ROLE, row)

            title = QTableWidgetItem(track.title)
            title.setToolTip(str(track.path))
            title.setData(TRACK_ROLE, row)

            artist = QTableWidgetItem(track.artist or "—")
            artist.setData(TRACK_ROLE, row)

            duration = QTableWidgetItem(format_time(track.duration))
            duration.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            duration.setData(TRACK_ROLE, row)

            for column, item in enumerate((marker, title, artist, duration)):
                self.table.setItem(row, column, item)

        self._refresh_markers()

    def _apply_filter(self, text: str) -> None:
        needle = (text or "").strip().lower()
        visible = 0
        for row, track in enumerate(self._tracks):
            match = (
                not needle
                or needle in track.title.lower()
                or needle in track.artist.lower()
                or needle in track.path.name.lower()
            )
            self.table.setRowHidden(row, not match)
            visible += 1 if match else 0

        if needle and self._tracks:
            self.statusBar().showMessage(f"{visible} de {len(self._tracks)} música(s) na busca.")

    def _refresh_markers(self) -> None:
        """Marca a faixa atual com ▶ e negrito."""
        for row in range(self.table.rowCount()):
            marker = self.table.item(row, 0)
            title = self.table.item(row, 1)
            if marker is None or title is None:
                continue
            is_current = row == self._current
            marker.setText("▶" if is_current else "")
            font: QFont = title.font()
            font.setBold(is_current)
            title.setFont(font)

    def _on_row_activated(self, index) -> None:
        self.play_index(index.row())

    def _show_selected_in_bar(self) -> None:
        """Mostra na barra a música selecionada, sem tocá-la."""
        if self._current is not None:
            return
        row = self.table.currentRow()
        if 0 <= row < len(self._tracks):
            track = self._tracks[row]
            self.player_bar.set_track(track.title, track.artist or track.path.name)

    # ---------------------------------------------------------------- reprodução

    def play_index(self, index: int) -> None:
        """Toca a música de um índice da lista."""
        if not (0 <= index < len(self._tracks)):
            return
        track = self._tracks[index]
        if not track.path.exists():
            QMessageBox.warning(
                self, "Arquivo não encontrado", f"O arquivo não está mais no lugar:\n{track.path}"
            )
            self.statusBar().showMessage(f"Arquivo não encontrado: {track.path.name}")
            return

        self._current = index
        self._refresh_markers()
        self.table.selectRow(index)

        self.player_bar.reset_progress()
        self.player_bar.set_track(track.title, track.artist or track.path.name)
        if track.duration:
            self.player_bar.set_duration(int(track.duration * 1000))

        self._player.setSource(QUrl.fromLocalFile(str(track.path)))
        self._player.play()
        self.statusBar().showMessage(f"Tocando: {track.label}")

    def toggle_play(self) -> None:
        """Espaço: pausa, retoma, ou toca a música selecionada."""
        state = self._player.playbackState()
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self._player.pause()
            return
        if state == QMediaPlayer.PlaybackState.PausedState:
            self._player.play()
            return

        if self._current is not None:
            self.play_index(self._current)
            return
        row = self.table.currentRow()
        if row < 0:
            row = self._first_visible_row()
        if row is not None and row >= 0:
            self.play_index(row)

    def stop(self) -> None:
        self._player.stop()
        self.player_bar.reset_progress()
        self.statusBar().showMessage("Parado.")

    def play_next(self) -> None:
        self._step(1)

    def play_previous(self) -> None:
        self._step(-1)

    def _step(self, delta: int) -> None:
        if not self._tracks:
            return
        base = self._current if self._current is not None else self.table.currentRow()
        if base is None or base < 0:
            self.play_index(self._first_visible_row() or 0)
            return
        target = base + delta
        if 0 <= target < len(self._tracks):
            self.play_index(target)
        else:
            self.statusBar().showMessage(
                "Essa é a última música da pasta." if delta > 0 else "Essa é a primeira música da pasta."
            )

    def _first_visible_row(self) -> int | None:
        for row in range(self.table.rowCount()):
            if not self.table.isRowHidden(row):
                return row
        return None

    # ------------------------------------------------------------------- volume

    def _apply_volume(self, percent: int) -> None:
        """Converte a porcentagem para a escala linear que o Qt espera."""
        percent = max(0, min(100, int(percent)))
        linear = QAudio.convertVolume(
            percent / 100.0,
            QAudio.VolumeScale.LogarithmicVolumeScale,
            QAudio.VolumeScale.LinearVolumeScale,
        )
        self._audio_output.setVolume(linear)

    def _on_volume_slider_changed(self, percent: int) -> None:
        self._apply_volume(percent)
        self._settings["volume"] = int(percent)

    def _nudge_volume(self, delta: int) -> None:
        new_value = max(0, min(100, self.player_bar.volume() + delta))
        self.player_bar.set_volume(new_value)
        self.statusBar().showMessage(f"Volume: {new_value}%")

    def _nudge_position(self, delta_ms: int) -> None:
        if self._player.duration() <= 0:
            return
        target = max(0, min(self._player.duration(), self._player.position() + delta_ms))
        self._player.setPosition(target)

    # -------------------------------------------------------- sinais do player

    def _on_position_changed(self, position: int) -> None:
        self.player_bar.set_position(position)

    def _on_duration_changed(self, duration: int) -> None:
        if duration > 0:
            self.player_bar.set_duration(duration)
            if self._current is not None:
                item = self.table.item(self._current, 3)
                if item is not None:
                    item.setText(format_time(duration / 1000.0))

    def _on_playback_state_changed(self, state) -> None:
        self.player_bar.set_playing(state == QMediaPlayer.PlaybackState.PlayingState)
        if state == QMediaPlayer.PlaybackState.PausedState and self._current is not None:
            self.statusBar().showMessage(f"Pausado: {self._tracks[self._current].label}")

    def _on_media_status_changed(self, status) -> None:
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            # Acabou a música: segue para a próxima da pasta, se houver.
            if self._current is not None and self._current + 1 < len(self._tracks):
                self.play_index(self._current + 1)
            else:
                self.player_bar.set_playing(False)
                self.statusBar().showMessage("Fim da pasta.")
        elif status == QMediaPlayer.MediaStatus.InvalidMedia:
            name = self._tracks[self._current].path.name if self._current is not None else "arquivo"
            self.statusBar().showMessage(f"Não consegui tocar '{name}' — formato não suportado.")

    def _on_error(self, error, message: str = "") -> None:
        if error == QMediaPlayer.Error.NoError:
            return
        self.statusBar().showMessage(f"Erro ao tocar: {message or error}")

    # ------------------------------------------------------------------ fechar

    def closeEvent(self, event) -> None:
        self._settings["volume"] = self.player_bar.volume()
        self._settings["recursive"] = self.recursive_check.isChecked()
        if self._folder:
            self._settings["folder"] = str(self._folder)
        save_settings(self._settings)
        self._player.stop()
        super().closeEvent(event)
