"""Barra de controles do player: play/pause, faixa anterior/próxima, tempo e volume."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSlider,
    QVBoxLayout,
)

from ..library import format_time

PLAY_GLYPH = "▶"       # ▶
PAUSE_GLYPH = "▮▮"  # ▮▮
PREV_GLYPH = "◀◀"   # ◀◀
NEXT_GLYPH = "▶▶"   # ▶▶
STOP_GLYPH = "■"       # ■


class PlayerBar(QFrame):
    """Controles de reprodução. Não conhece o QMediaPlayer: só emite sinais."""

    playPauseClicked = Signal()
    stopClicked = Signal()
    prevClicked = Signal()
    nextClicked = Signal()
    seeked = Signal(int)          # posição em milissegundos
    volumeChanged = Signal(int)   # 0-100

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("PlayerBar")
        self._dragging = False
        self._duration_ms = 0

        # --- botões ---
        self.prev_button = self._step_button(PREV_GLYPH, "Música anterior")
        self.play_button = QPushButton(PLAY_GLYPH)
        self.play_button.setObjectName("PlayButton")
        self.play_button.setToolTip("Tocar / pausar (Espaço)")
        self.play_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.next_button = self._step_button(NEXT_GLYPH, "Próxima música")
        self.stop_button = self._step_button(STOP_GLYPH, "Parar")

        self.prev_button.clicked.connect(self.prevClicked)
        self.play_button.clicked.connect(self.playPauseClicked)
        self.next_button.clicked.connect(self.nextClicked)
        self.stop_button.clicked.connect(self.stopClicked)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        buttons.addWidget(self.prev_button)
        buttons.addWidget(self.play_button)
        buttons.addWidget(self.next_button)
        buttons.addWidget(self.stop_button)

        # --- centro: título + barra de tempo ---
        self.title_label = QLabel("Nenhuma música selecionada")
        self.title_label.setObjectName("TrackTitle")
        self.subtitle_label = QLabel("Escolha uma pasta para começar")
        self.subtitle_label.setObjectName("TrackSubtitle")

        self.elapsed_label = QLabel("--:--")
        self.elapsed_label.setObjectName("Muted")
        self.elapsed_label.setMinimumWidth(52)
        self.elapsed_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.total_label = QLabel("--:--")
        self.total_label.setObjectName("Muted")
        self.total_label.setMinimumWidth(52)

        self.position_slider = QSlider(Qt.Orientation.Horizontal)
        self.position_slider.setRange(0, 0)
        self.position_slider.setEnabled(False)
        self.position_slider.setToolTip("Arraste para avançar na música")
        self.position_slider.sliderPressed.connect(self._on_slider_pressed)
        self.position_slider.sliderMoved.connect(self._on_slider_moved)
        self.position_slider.sliderReleased.connect(self._on_slider_released)

        seek_row = QHBoxLayout()
        seek_row.setSpacing(10)
        seek_row.addWidget(self.elapsed_label)
        seek_row.addWidget(self.position_slider, 1)
        seek_row.addWidget(self.total_label)

        center = QVBoxLayout()
        center.setSpacing(2)
        center.addWidget(self.title_label)
        center.addWidget(self.subtitle_label)
        center.addSpacing(6)
        center.addLayout(seek_row)

        center_holder = QFrame()
        center_holder.setLayout(center)
        center_holder.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        center_holder.setStyleSheet("background: transparent;")

        # --- volume ---
        volume_caption = QLabel("Volume")
        volume_caption.setObjectName("Muted")

        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.volume_slider.setFixedWidth(130)
        self.volume_slider.setToolTip("Volume (Ctrl+↑ / Ctrl+↓)")
        self.volume_slider.valueChanged.connect(self._on_volume_changed)

        self.volume_label = QLabel("70%")
        self.volume_label.setObjectName("Muted")
        self.volume_label.setMinimumWidth(40)

        volume_row = QHBoxLayout()
        volume_row.setSpacing(8)
        volume_row.addWidget(volume_caption)
        volume_row.addWidget(self.volume_slider)
        volume_row.addWidget(self.volume_label)

        volume_holder = QVBoxLayout()
        volume_holder.addStretch(1)
        volume_holder.addLayout(volume_row)
        volume_holder.addStretch(1)

        # --- montagem ---
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(22)
        layout.addLayout(buttons)
        layout.addWidget(center_holder, 1)
        layout.addLayout(volume_holder)

        self.set_controls_enabled(False)

    # ------------------------------------------------------------------ helpers

    def _step_button(self, glyph: str, tooltip: str) -> QPushButton:
        button = QPushButton(glyph)
        button.setObjectName("StepButton")
        button.setToolTip(tooltip)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    # ------------------------------------------------------------------ entrada

    def _on_slider_pressed(self) -> None:
        self._dragging = True

    def _on_slider_moved(self, value: int) -> None:
        self.elapsed_label.setText(format_time(value / 1000.0))

    def _on_slider_released(self) -> None:
        self._dragging = False
        self.seeked.emit(self.position_slider.value())

    def _on_volume_changed(self, value: int) -> None:
        self.volume_label.setText(f"{value}%")
        self.volumeChanged.emit(value)

    # ------------------------------------------------------------------- estado

    def set_controls_enabled(self, enabled: bool) -> None:
        """Liga/desliga os botões de reprodução (o volume fica sempre ativo)."""
        self.play_button.setEnabled(enabled)
        self.stop_button.setEnabled(enabled)
        self.prev_button.setEnabled(enabled)
        self.next_button.setEnabled(enabled)
        if not enabled:
            self.position_slider.setEnabled(False)

    def set_track(self, title: str, subtitle: str = "") -> None:
        self.title_label.setText(title)
        self.subtitle_label.setText(subtitle)

    def set_playing(self, playing: bool) -> None:
        self.play_button.setText(PAUSE_GLYPH if playing else PLAY_GLYPH)
        self.play_button.setToolTip("Pausar (Espaço)" if playing else "Tocar (Espaço)")

    def set_duration(self, duration_ms: int) -> None:
        self._duration_ms = max(0, int(duration_ms))
        self.position_slider.setRange(0, self._duration_ms)
        self.position_slider.setEnabled(self._duration_ms > 0)
        self.total_label.setText(format_time(self._duration_ms / 1000.0))

    def set_position(self, position_ms: int) -> None:
        if self._dragging:
            return
        self.position_slider.setValue(max(0, int(position_ms)))
        self.elapsed_label.setText(format_time(position_ms / 1000.0))

    def set_volume(self, percent: int) -> None:
        """Muda o slider de volume sem reemitir o sinal em loop."""
        percent = max(0, min(100, int(percent)))
        if percent == self.volume_slider.value():
            self.volume_label.setText(f"{percent}%")
            return
        self.volume_slider.setValue(percent)

    def volume(self) -> int:
        return self.volume_slider.value()

    def reset_progress(self) -> None:
        self.set_duration(0)
        self.position_slider.setValue(0)
        self.elapsed_label.setText("--:--")
