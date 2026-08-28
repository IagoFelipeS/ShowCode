"""Painel de reprodução: toca a música do número selecionado.

Respeita o corte (início/fim) e aplica fade in/out ajustando o volume
durante a reprodução.
"""

from __future__ import annotations

import os

from PySide6.QtCore import Qt, QTimer, QUrl, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

try:
    from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer

    MULTIMEDIA_OK = True
except ImportError:  # sistema sem bibliotecas de áudio
    MULTIMEDIA_OK = False

from showcode.db import ShowItem, format_duration


class PlayerPanel(QFrame):
    previous_requested = Signal()
    next_requested = Signal()

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("PlayerCard")
        self.item: ShowItem | None = None
        self.user_volume = 0.8
        self._duration_ms = 0

        self.number_label = QLabel("")
        self.number_label.setObjectName("NowPlayingNumber")
        self.performer_label = QLabel("Selecione um número")
        self.performer_label.setObjectName("NowPlayingTitle")
        self.performer_label.setWordWrap(True)
        self.music_label = QLabel("")
        self.music_label.setObjectName("NowPlayingSub")
        self.music_label.setWordWrap(True)
        self.cue_label = QLabel("")
        self.cue_label.setObjectName("MutedLabel")
        self.warning_label = QLabel("")
        self.warning_label.setObjectName("WarningLabel")
        self.warning_label.setWordWrap(True)
        for label in (self.number_label, self.performer_label, self.music_label,
                      self.cue_label, self.warning_label):
            label.setAlignment(Qt.AlignCenter)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 0)
        self.slider.sliderMoved.connect(self._seek)
        self.elapsed_label = QLabel("0:00")
        self.elapsed_label.setObjectName("MutedLabel")
        self.total_label = QLabel("0:00")
        self.total_label.setObjectName("MutedLabel")

        time_row = QHBoxLayout()
        time_row.addWidget(self.elapsed_label)
        time_row.addWidget(self.slider, stretch=1)
        time_row.addWidget(self.total_label)

        self.prev_btn = QPushButton("⏮")
        self.prev_btn.setProperty("transport", "true")
        self.prev_btn.setToolTip("Número anterior")
        self.prev_btn.clicked.connect(self.previous_requested)
        self.play_btn = QPushButton("▶")
        self.play_btn.setObjectName("PlayButton")
        self.play_btn.setToolTip("Tocar / Pausar (espaço)")
        self.play_btn.clicked.connect(self.toggle_play)
        self.stop_btn = QPushButton("⏹")
        self.stop_btn.setProperty("transport", "true")
        self.stop_btn.setToolTip("Parar e voltar ao início")
        self.stop_btn.clicked.connect(self.stop)
        self.next_btn = QPushButton("⏭")
        self.next_btn.setProperty("transport", "true")
        self.next_btn.setToolTip("Próximo número")
        self.next_btn.clicked.connect(self.next_requested)

        transport_row = QHBoxLayout()
        transport_row.setSpacing(14)
        transport_row.addStretch()
        transport_row.addWidget(self.prev_btn)
        transport_row.addWidget(self.play_btn)
        transport_row.addWidget(self.stop_btn)
        transport_row.addWidget(self.next_btn)
        transport_row.addStretch()

        volume_icon = QLabel("🔊")
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(80)
        self.volume_slider.setFixedWidth(150)
        self.volume_slider.valueChanged.connect(self._volume_changed)
        self.volume_label = QLabel("80%")
        self.volume_label.setObjectName("MutedLabel")

        volume_row = QHBoxLayout()
        volume_row.addStretch()
        volume_row.addWidget(volume_icon)
        volume_row.addWidget(self.volume_slider)
        volume_row.addWidget(self.volume_label)
        volume_row.addStretch()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(8)
        layout.addStretch()
        layout.addWidget(self.number_label)
        layout.addWidget(self.performer_label)
        layout.addWidget(self.music_label)
        layout.addWidget(self.cue_label)
        layout.addSpacing(18)
        layout.addLayout(time_row)
        layout.addSpacing(10)
        layout.addLayout(transport_row)
        layout.addSpacing(10)
        layout.addLayout(volume_row)
        layout.addSpacing(6)
        layout.addWidget(self.warning_label)
        layout.addStretch()

        if MULTIMEDIA_OK:
            self.audio = QAudioOutput()
            self.audio.setVolume(self.user_volume)
            self.player = QMediaPlayer()
            self.player.setAudioOutput(self.audio)
            self.player.positionChanged.connect(self._position_changed)
            self.player.durationChanged.connect(self._duration_changed)
            self.player.playbackStateChanged.connect(self._state_changed)
            self.player.errorOccurred.connect(self._player_error)
            self.tick_timer = QTimer(self)
            self.tick_timer.setInterval(80)
            self.tick_timer.timeout.connect(self._tick)
        else:
            self.player = None
            self.warning_label.setText("Reprodução de áudio indisponível neste sistema.")

        self.set_item(None)

    # ---- carga do número ----

    def set_item(self, item: ShowItem | None) -> None:
        self.stop()
        self.item = item
        self.warning_label.setText("" if MULTIMEDIA_OK else self.warning_label.text())
        if item is None:
            self.number_label.setText("")
            self.performer_label.setText("Selecione um número")
            self.music_label.setText("")
            self.cue_label.setText("")
            self.slider.setRange(0, 0)
            self.elapsed_label.setText("0:00")
            self.total_label.setText("0:00")
            self._set_controls_enabled(False)
            return

        self.number_label.setText(f"NÚMERO {item.position + 1}")
        self.performer_label.setText(item.performer or "(sem atleta)")
        music_text = item.music.title
        if item.music.artist:
            music_text += f" — {item.music.artist}"
        self.music_label.setText(music_text)

        parts = []
        if item.cue_start or item.cue_end:
            end = format_duration(item.cue_end) if item.cue_end else "fim"
            parts.append(f"Corte {format_duration(item.cue_start)} → {end}")
        if item.fade_in:
            parts.append(f"Fade in {item.fade_in:g}s")
        if item.fade_out:
            parts.append(f"Fade out {item.fade_out:g}s")
        self.cue_label.setText("  ·  ".join(parts) if parts else "Música completa")

        effective = item.effective_duration
        self.slider.setRange(0, int(effective * 1000) if effective else 0)
        self.slider.setValue(0)
        self.elapsed_label.setText("0:00")
        self.total_label.setText(format_duration(effective))

        if not MULTIMEDIA_OK:
            self._set_controls_enabled(False)
            return

        path = item.music.file_path
        if not path or not os.path.exists(path):
            self.warning_label.setText("Arquivo de áudio não encontrado — verifique o cadastro da música.")
            self.player.setSource(QUrl())
            self._set_controls_enabled(False)
            return

        self.player.setSource(QUrl.fromLocalFile(path))
        self._set_controls_enabled(True)

    def _set_controls_enabled(self, enabled: bool) -> None:
        self.play_btn.setEnabled(enabled)
        self.stop_btn.setEnabled(enabled)
        self.slider.setEnabled(enabled)

    # ---- limites do corte ----

    def _start_ms(self) -> int:
        return int(self.item.cue_start * 1000) if self.item and self.item.cue_start else 0

    def _end_ms(self) -> int:
        if self.item and self.item.cue_end:
            return int(self.item.cue_end * 1000)
        return self._duration_ms

    # ---- transporte ----

    def is_playing(self) -> bool:
        return bool(self.player) and self.player.playbackState() == QMediaPlayer.PlayingState

    def toggle_play(self) -> None:
        if not self.player or self.item is None:
            return
        if self.is_playing():
            self.player.pause()
            return
        position = self.player.position()
        end = self._end_ms()
        if position < self._start_ms() or (end and position >= end):
            self.player.setPosition(self._start_ms())
        self._apply_gain()
        self.player.play()

    def stop(self) -> None:
        if not MULTIMEDIA_OK or self.player is None:
            return
        self.player.stop()
        if self.item is not None:
            self.player.setPosition(self._start_ms())
        self.slider.setValue(0)
        self.elapsed_label.setText("0:00")

    def _seek(self, value: int) -> None:
        if self.player and self.item is not None:
            self.player.setPosition(self._start_ms() + value)

    def _volume_changed(self, value: int) -> None:
        self.user_volume = value / 100
        self.volume_label.setText(f"{value}%")
        if MULTIMEDIA_OK:
            self._apply_gain()

    # ---- sinais do player ----

    def _duration_changed(self, duration_ms: int) -> None:
        self._duration_ms = duration_ms
        if self.item is not None:
            span = max(0, self._end_ms() - self._start_ms())
            if span:
                self.slider.setRange(0, span)
                self.total_label.setText(format_duration(span // 1000))

    def _position_changed(self, position_ms: int) -> None:
        if self.item is None or self.slider.isSliderDown():
            return
        value = max(0, position_ms - self._start_ms())
        self.slider.setValue(value)
        self.elapsed_label.setText(format_duration(value // 1000))

    def _state_changed(self, state) -> None:
        playing = state == QMediaPlayer.PlayingState
        self.play_btn.setText("⏸" if playing else "▶")
        if playing:
            self.tick_timer.start()
        else:
            self.tick_timer.stop()
            self.audio.setVolume(self.user_volume)

    def _player_error(self, _error, error_string: str) -> None:
        self.warning_label.setText(f"Erro ao reproduzir: {error_string}")

    # ---- fades e fim do corte ----

    def _tick(self) -> None:
        if self.item is None or not self.is_playing():
            return
        position = self.player.position()
        end = self._end_ms()
        if end and position >= end:
            self.stop()
            return
        self._apply_gain()

    def _apply_gain(self) -> None:
        gain = 1.0
        if self.item is not None and self.player is not None:
            position = self.player.position()
            if self.item.fade_in:
                elapsed = (position - self._start_ms()) / 1000
                gain = min(gain, max(0.0, elapsed / self.item.fade_in))
            end = self._end_ms()
            if self.item.fade_out and end:
                remaining = (end - position) / 1000
                gain = min(gain, max(0.0, remaining / self.item.fade_out))
        self.audio.setVolume(self.user_volume * gain)
