from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from sqlalchemy.orm import Session

from showcode.db import Music, Show, ShowItem, format_duration, parse_duration
from showcode.services import library, shows
from showcode.services.export import export_show_pdf, export_show_xlsx


class ShowDialog(QDialog):
    def __init__(self, parent: QWidget | None = None, show: Show | None = None):
        super().__init__(parent)
        self.setWindowTitle("Editar show" if show else "Novo show")
        self.setMinimumWidth(400)

        self.name_edit = QLineEdit(show.name if show else "")
        self.date_check = QCheckBox("Definir data")
        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        if show and show.show_date:
            self.date_check.setChecked(True)
            self.date_edit.setDate(QDate(show.show_date.year, show.show_date.month, show.show_date.day))
        self.date_edit.setEnabled(self.date_check.isChecked())
        self.date_check.toggled.connect(self.date_edit.setEnabled)

        self.location_edit = QLineEdit(show.location if show else "")
        self.notes_edit = QTextEdit(show.notes if show else "")
        self.notes_edit.setMaximumHeight(80)

        date_row = QHBoxLayout()
        date_row.addWidget(self.date_check)
        date_row.addWidget(self.date_edit)

        form = QFormLayout(self)
        form.addRow("Nome:", self.name_edit)
        form.addRow("Data:", date_row)
        form.addRow("Local:", self.location_edit)
        form.addRow("Observações:", self.notes_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def _validate(self) -> None:
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Campo obrigatório", "Informe o nome do show.")
            return
        self.accept()

    def values(self) -> dict:
        show_date: date | None = None
        if self.date_check.isChecked():
            qdate = self.date_edit.date()
            show_date = date(qdate.year(), qdate.month(), qdate.day())
        return {
            "name": self.name_edit.text().strip(),
            "show_date": show_date,
            "location": self.location_edit.text().strip(),
            "notes": self.notes_edit.toPlainText().strip(),
        }


class PickMusicDialog(QDialog):
    def __init__(self, session: Session, parent: QWidget | None = None):
        super().__init__(parent)
        self.session = session
        self.setWindowTitle("Adicionar número ao show")
        self.setMinimumSize(500, 400)

        self.performer_edit = QLineEdit()
        self.performer_edit.setPlaceholderText("Nome do atleta ou grupo")

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Buscar música…")
        self.search_edit.textChanged.connect(self._refresh)

        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(lambda _: self._validate())

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Atleta/Grupo:"))
        layout.addWidget(self.performer_edit)
        layout.addWidget(QLabel("Música:"))
        layout.addWidget(self.search_edit)
        layout.addWidget(self.list)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._refresh()

    def _refresh(self) -> None:
        self.list.clear()
        for music in library.list_musics(self.session, search=self.search_edit.text().strip()):
            label = f"{music.title} — {music.artist} ({music.duration_display})" if music.artist else f"{music.title} ({music.duration_display})"
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, music)
            self.list.addItem(item)

    def _validate(self) -> None:
        if self.list.currentItem() is None:
            QMessageBox.warning(self, "Seleção necessária", "Selecione uma música da biblioteca.")
            return
        self.accept()

    def selected(self) -> tuple[Music, str]:
        return self.list.currentItem().data(Qt.UserRole), self.performer_edit.text().strip()


class ItemDialog(QDialog):
    def __init__(self, item: ShowItem, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(f"Número: {item.music.title}")
        self.setMinimumWidth(400)

        self.performer_edit = QLineEdit(item.performer)
        self.cue_start_edit = QLineEdit(format_duration(item.cue_start) if item.cue_start else "")
        self.cue_start_edit.setPlaceholderText("mm:ss (vazio = início)")
        self.cue_end_edit = QLineEdit(format_duration(item.cue_end) if item.cue_end else "")
        self.cue_end_edit.setPlaceholderText("mm:ss (vazio = fim)")

        self.fade_in_spin = QDoubleSpinBox()
        self.fade_in_spin.setRange(0, 60)
        self.fade_in_spin.setSuffix(" s")
        self.fade_in_spin.setValue(item.fade_in)
        self.fade_out_spin = QDoubleSpinBox()
        self.fade_out_spin.setRange(0, 60)
        self.fade_out_spin.setSuffix(" s")
        self.fade_out_spin.setValue(item.fade_out)

        self.notes_edit = QTextEdit(item.notes)
        self.notes_edit.setMaximumHeight(80)

        form = QFormLayout(self)
        form.addRow("Atleta/Grupo:", self.performer_edit)
        form.addRow(QLabel(f"Música: {item.music.title} ({item.music.duration_display})"))
        form.addRow("Início (corte):", self.cue_start_edit)
        form.addRow("Fim (corte):", self.cue_end_edit)
        form.addRow("Fade in:", self.fade_in_spin)
        form.addRow("Fade out:", self.fade_out_spin)
        form.addRow("Observações:", self.notes_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def _validate(self) -> None:
        try:
            start = parse_duration(self.cue_start_edit.text())
            end = parse_duration(self.cue_end_edit.text())
        except ValueError:
            QMessageBox.warning(self, "Tempo inválido", "Use o formato mm:ss (ex: 1:30).")
            return
        if end > 0 and end <= start:
            QMessageBox.warning(self, "Corte inválido", "O fim do corte deve ser maior que o início.")
            return
        self.accept()

    def values(self) -> dict:
        return {
            "performer": self.performer_edit.text().strip(),
            "cue_start": parse_duration(self.cue_start_edit.text()),
            "cue_end": parse_duration(self.cue_end_edit.text()),
            "fade_in": self.fade_in_spin.value(),
            "fade_out": self.fade_out_spin.value(),
            "notes": self.notes_edit.toPlainText().strip(),
        }


class ShowsTab(QWidget):
    ITEM_COLUMNS = ["#", "Atleta/Grupo", "Música", "Corte", "Fades", "Duração"]

    def __init__(self, session: Session, parent: QWidget | None = None):
        super().__init__(parent)
        self.session = session
        self._shows: list[Show] = []
        self._items: list[ShowItem] = []

        self.show_list = QListWidget()
        self.show_list.currentRowChanged.connect(self._show_changed)

        new_show_btn = QPushButton("＋ Novo show")
        new_show_btn.setProperty("variant", "primary")
        new_show_btn.clicked.connect(self._new_show)
        edit_show_btn = QPushButton("Editar")
        edit_show_btn.clicked.connect(self._edit_show)
        delete_show_btn = QPushButton("Excluir")
        delete_show_btn.setProperty("variant", "danger")
        delete_show_btn.clicked.connect(self._delete_show)

        show_buttons = QHBoxLayout()
        show_buttons.setSpacing(8)
        show_buttons.addWidget(new_show_btn)
        show_buttons.addWidget(edit_show_btn)
        show_buttons.addWidget(delete_show_btn)

        shows_label = QLabel("SHOWS")
        shows_label.setObjectName("SectionLabel")

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(16, 16, 0, 16)
        left_layout.setSpacing(10)
        left_layout.addWidget(shows_label)
        left_layout.addWidget(self.show_list)
        left_layout.addLayout(show_buttons)

        self.show_title = QLabel("Selecione um show")
        self.show_title.setObjectName("ShowTitle")
        self.total_label = QLabel("")
        self.total_label.setObjectName("MutedLabel")

        self.items_table = QTableWidget(0, len(self.ITEM_COLUMNS))
        self.items_table.setHorizontalHeaderLabels(self.ITEM_COLUMNS)
        self.items_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.items_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.items_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.setShowGrid(False)
        self.items_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.items_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.items_table.horizontalHeader().setHighlightSections(False)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.verticalHeader().setDefaultSectionSize(36)
        self.items_table.setColumnWidth(0, 50)
        self.items_table.setColumnWidth(3, 120)
        self.items_table.setColumnWidth(4, 140)
        self.items_table.setColumnWidth(5, 90)
        self.items_table.doubleClicked.connect(self._edit_item)

        add_item_btn = QPushButton("＋ Adicionar número")
        add_item_btn.setProperty("variant", "primary")
        add_item_btn.clicked.connect(self._add_item)
        edit_item_btn = QPushButton("Editar número")
        edit_item_btn.clicked.connect(self._edit_item)
        remove_item_btn = QPushButton("Remover")
        remove_item_btn.setProperty("variant", "danger")
        remove_item_btn.clicked.connect(self._remove_item)
        up_btn = QPushButton("▲ Subir")
        up_btn.clicked.connect(lambda: self._move_selected(-1))
        down_btn = QPushButton("▼ Descer")
        down_btn.clicked.connect(lambda: self._move_selected(1))
        pdf_btn = QPushButton("Exportar PDF")
        pdf_btn.clicked.connect(self._export_pdf)
        xlsx_btn = QPushButton("Exportar Excel")
        xlsx_btn.clicked.connect(self._export_xlsx)

        item_buttons = QHBoxLayout()
        item_buttons.setSpacing(8)
        item_buttons.addWidget(add_item_btn)
        item_buttons.addWidget(edit_item_btn)
        item_buttons.addWidget(remove_item_btn)
        item_buttons.addWidget(up_btn)
        item_buttons.addWidget(down_btn)
        item_buttons.addStretch()
        item_buttons.addWidget(pdf_btn)
        item_buttons.addWidget(xlsx_btn)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 16, 16, 16)
        right_layout.setSpacing(10)
        right_layout.addWidget(self.show_title)
        right_layout.addWidget(self.total_label)
        right_layout.addWidget(self.items_table)
        right_layout.addLayout(item_buttons)

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)

        layout = QVBoxLayout(self)
        layout.addWidget(splitter)

        self.refresh_shows()

    def current_show(self) -> Show | None:
        row = self.show_list.currentRow()
        if 0 <= row < len(self._shows):
            return self._shows[row]
        return None

    def selected_item(self) -> ShowItem | None:
        row = self.items_table.currentRow()
        if 0 <= row < len(self._items):
            return self._items[row]
        return None

    def refresh_shows(self, keep_selection: bool = True) -> None:
        selected_id = self.current_show().id if keep_selection and self.current_show() else None
        self._shows = shows.list_shows(self.session)
        self.show_list.blockSignals(True)
        self.show_list.clear()
        select_row = 0
        for row, show in enumerate(self._shows):
            label = show.name
            if show.show_date:
                label += f" — {show.show_date.strftime('%d/%m/%Y')}"
            self.show_list.addItem(label)
            if show.id == selected_id:
                select_row = row
        self.show_list.blockSignals(False)
        if self._shows:
            self.show_list.setCurrentRow(select_row)
        else:
            self._show_changed(-1)

    def _show_changed(self, _row: int) -> None:
        show = self.current_show()
        if show is None:
            self.show_title.setText("Selecione um show")
            self.total_label.setText("")
            self._items = []
            self.items_table.setRowCount(0)
            return
        self.show_title.setText(show.name)
        self.refresh_items()

    def refresh_items(self) -> None:
        show = self.current_show()
        if show is None:
            return
        self._items = list(show.items)
        self.items_table.setRowCount(len(self._items))
        for row, item in enumerate(self._items):
            cut = "-"
            if item.cue_start or item.cue_end:
                start = format_duration(item.cue_start)
                end = format_duration(item.cue_end) if item.cue_end else "fim"
                cut = f"{start} → {end}"
            fades = "-"
            if item.fade_in or item.fade_out:
                fades = f"in {item.fade_in:g}s / out {item.fade_out:g}s"
            values = [
                str(item.position + 1),
                item.performer,
                item.music.title,
                cut,
                fades,
                format_duration(item.effective_duration),
            ]
            for col, value in enumerate(values):
                cell = QTableWidgetItem(value)
                if col in (0, 3, 4, 5):
                    cell.setTextAlignment(Qt.AlignCenter)
                self.items_table.setItem(row, col, cell)
        total = shows.total_duration(show)
        self.total_label.setText(f"{len(self._items)} número(s) — duração total: {format_duration(total)}")

    def _new_show(self) -> None:
        dialog = ShowDialog(self)
        if dialog.exec() == QDialog.Accepted:
            shows.create_show(self.session, **dialog.values())
            self.refresh_shows(keep_selection=False)
            self.show_list.setCurrentRow(self.show_list.count() - 1)

    def _edit_show(self) -> None:
        show = self.current_show()
        if show is None:
            return
        dialog = ShowDialog(self, show)
        if dialog.exec() == QDialog.Accepted:
            shows.update_show(self.session, show, **dialog.values())
            self.refresh_shows()

    def _delete_show(self) -> None:
        show = self.current_show()
        if show is None:
            return
        answer = QMessageBox.question(self, "Excluir show", f"Excluir o show '{show.name}' e todos os seus números?")
        if answer == QMessageBox.Yes:
            shows.delete_show(self.session, show)
            self.refresh_shows(keep_selection=False)

    def _add_item(self) -> None:
        show = self.current_show()
        if show is None:
            QMessageBox.information(self, "Nenhum show", "Crie ou selecione um show primeiro.")
            return
        dialog = PickMusicDialog(self.session, self)
        if dialog.exec() == QDialog.Accepted:
            music, performer = dialog.selected()
            shows.add_item(self.session, show, music, performer=performer)
            self.refresh_items()

    def _edit_item(self) -> None:
        item = self.selected_item()
        if item is None:
            return
        dialog = ItemDialog(item, self)
        if dialog.exec() == QDialog.Accepted:
            shows.update_item(self.session, item, **dialog.values())
            self.refresh_items()

    def _remove_item(self) -> None:
        item = self.selected_item()
        if item is None:
            return
        shows.remove_item(self.session, item)
        self.refresh_items()

    def _move_selected(self, delta: int) -> None:
        item = self.selected_item()
        if item is None:
            return
        new_position = item.position + delta
        if not 0 <= new_position < len(self._items):
            return
        shows.move_item(self.session, item, new_position)
        self.refresh_items()
        self.items_table.selectRow(new_position)

    def _export_pdf(self) -> None:
        self._export(export_show_pdf, "PDF (*.pdf)", ".pdf")

    def _export_xlsx(self) -> None:
        self._export(export_show_xlsx, "Excel (*.xlsx)", ".xlsx")

    def _export(self, exporter, file_filter: str, extension: str) -> None:
        show = self.current_show()
        if show is None:
            return
        if not show.items:
            QMessageBox.information(self, "Show vazio", "Adicione números ao show antes de exportar.")
            return
        default_name = show.name.replace("/", "-") + extension
        path, _ = QFileDialog.getSaveFileName(self, "Exportar", default_name, file_filter)
        if not path:
            return
        if not path.endswith(extension):
            path += extension
        exporter(show, path)
        QMessageBox.information(self, "Exportado", f"Arquivo salvo em:\n{path}")
