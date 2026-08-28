from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from sqlalchemy.orm import Session

from showcode.db import Music, format_duration, parse_duration
from showcode.services import library

AUDIO_FILTER = "Áudio (*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.wma);;Todos os arquivos (*)"


class MusicDialog(QDialog):
    def __init__(self, parent: QWidget | None = None, music: Music | None = None):
        super().__init__(parent)
        self.setWindowTitle("Editar música" if music else "Nova música")
        self.setMinimumWidth(420)

        self.title_edit = QLineEdit(music.title if music else "")
        self.artist_edit = QLineEdit(music.artist if music else "")
        self.category_edit = QLineEdit(music.category if music else "")
        self.duration_edit = QLineEdit(format_duration(music.duration_seconds) if music else "")
        self.duration_edit.setPlaceholderText("mm:ss")
        self.file_edit = QLineEdit(music.file_path if music else "")
        self.notes_edit = QTextEdit(music.notes if music else "")
        self.notes_edit.setMaximumHeight(80)

        browse = QPushButton("Procurar…")
        browse.clicked.connect(self._browse)
        file_row = QHBoxLayout()
        file_row.addWidget(self.file_edit)
        file_row.addWidget(browse)

        form = QFormLayout(self)
        form.addRow("Título:", self.title_edit)
        form.addRow("Artista:", self.artist_edit)
        form.addRow("Categoria:", self.category_edit)
        form.addRow("Duração:", self.duration_edit)
        form.addRow("Arquivo:", file_row)
        form.addRow("Observações:", self.notes_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def _browse(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Selecionar arquivo de áudio", "", AUDIO_FILTER)
        if path:
            self.file_edit.setText(path)
            meta = library.read_audio_metadata(path)
            if not self.title_edit.text():
                self.title_edit.setText(meta["title"])
            if not self.artist_edit.text():
                self.artist_edit.setText(meta["artist"])
            if meta["duration_seconds"]:
                self.duration_edit.setText(format_duration(meta["duration_seconds"]))

    def _validate(self) -> None:
        if not self.title_edit.text().strip():
            QMessageBox.warning(self, "Campo obrigatório", "Informe o título da música.")
            return
        try:
            parse_duration(self.duration_edit.text())
        except ValueError:
            QMessageBox.warning(self, "Duração inválida", "Use o formato mm:ss (ex: 3:45).")
            return
        self.accept()

    def values(self) -> dict:
        return {
            "title": self.title_edit.text().strip(),
            "artist": self.artist_edit.text().strip(),
            "category": self.category_edit.text().strip(),
            "duration_seconds": parse_duration(self.duration_edit.text()),
            "file_path": self.file_edit.text().strip(),
            "notes": self.notes_edit.toPlainText().strip(),
        }


class LibraryTab(QWidget):
    COLUMNS = ["Título", "Artista", "Categoria", "Duração", "Arquivo"]

    def __init__(self, session: Session, parent: QWidget | None = None):
        super().__init__(parent)
        self.session = session
        self._musics: list[Music] = []

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Buscar por título ou artista…")
        self.search_edit.textChanged.connect(self.refresh)

        self.category_combo = QComboBox()
        self.category_combo.currentIndexChanged.connect(self.refresh)

        import_btn = QPushButton("＋ Importar arquivos")
        import_btn.setProperty("variant", "primary")
        import_btn.clicked.connect(self._import_files)
        add_btn = QPushButton("Adicionar manualmente")
        add_btn.clicked.connect(self._add_manual)
        edit_btn = QPushButton("Editar")
        edit_btn.clicked.connect(self._edit_selected)
        delete_btn = QPushButton("Excluir")
        delete_btn.setProperty("variant", "danger")
        delete_btn.clicked.connect(self._delete_selected)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)
        toolbar.addWidget(self.search_edit, stretch=1)
        toolbar.addWidget(self.category_combo)
        toolbar.addWidget(import_btn)
        toolbar.addWidget(add_btn)
        toolbar.addWidget(edit_btn)
        toolbar.addWidget(delete_btn)

        self.table = QTableWidget(0, len(self.COLUMNS))
        self.table.setHorizontalHeaderLabels(self.COLUMNS)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.horizontalHeader().setHighlightSections(False)
        self.table.setColumnWidth(1, 180)
        self.table.setColumnWidth(2, 130)
        self.table.setColumnWidth(3, 90)
        self.table.doubleClicked.connect(self._edit_selected)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        layout.addLayout(toolbar)
        layout.addWidget(self.table)

        self.refresh_categories()
        self.refresh()

    def refresh_categories(self) -> None:
        current = self.category_combo.currentData()
        self.category_combo.blockSignals(True)
        self.category_combo.clear()
        self.category_combo.addItem("Todas as categorias", "")
        for cat in library.list_categories(self.session):
            self.category_combo.addItem(cat, cat)
        index = self.category_combo.findData(current)
        self.category_combo.setCurrentIndex(max(0, index))
        self.category_combo.blockSignals(False)

    def refresh(self) -> None:
        self._musics = library.list_musics(
            self.session,
            search=self.search_edit.text().strip(),
            category=self.category_combo.currentData() or "",
        )
        self.table.setRowCount(len(self._musics))
        for row, music in enumerate(self._musics):
            values = [music.title, music.artist, music.category, music.duration_display, music.file_path]
            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                if col == 3:
                    item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, col, item)

    def selected_music(self) -> Music | None:
        row = self.table.currentRow()
        if 0 <= row < len(self._musics):
            return self._musics[row]
        return None

    def _import_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(self, "Importar músicas", "", AUDIO_FILTER)
        for path in paths:
            library.import_music(self.session, path)
        if paths:
            self.refresh_categories()
            self.refresh()

    def _add_manual(self) -> None:
        dialog = MusicDialog(self)
        if dialog.exec() == QDialog.Accepted:
            library.add_music(self.session, **dialog.values())
            self.refresh_categories()
            self.refresh()

    def _edit_selected(self) -> None:
        music = self.selected_music()
        if music is None:
            return
        dialog = MusicDialog(self, music)
        if dialog.exec() == QDialog.Accepted:
            library.update_music(self.session, music, **dialog.values())
            self.refresh_categories()
            self.refresh()

    def _delete_selected(self) -> None:
        music = self.selected_music()
        if music is None:
            return
        answer = QMessageBox.question(
            self,
            "Excluir música",
            f"Excluir '{music.title}' da biblioteca?",
        )
        if answer != QMessageBox.Yes:
            return
        try:
            library.delete_music(self.session, music)
        except ValueError as exc:
            QMessageBox.warning(self, "Não é possível excluir", str(exc))
            return
        self.refresh_categories()
        self.refresh()
