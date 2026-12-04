"""Configuração comum dos testes."""

import os
from pathlib import Path

# Qt precisa rodar sem tela nos testes.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from helpers import write_wav


@pytest.fixture
def music_folder(tmp_path: Path) -> Path:
    """Pasta com 3 músicas, uma subpasta e arquivos que não são áudio."""
    folder = tmp_path / "musicas"
    write_wav(folder / "10 - decima.wav", seconds=0.5)
    write_wav(folder / "2 - segunda.wav", seconds=1.0)
    write_wav(folder / "1 - primeira.wav", seconds=1.5)
    write_wav(folder / "extras" / "quarta.wav", seconds=0.5)
    (folder / "leia-me.txt").write_text("nao e audio", encoding="utf-8")
    (folder / "capa.jpg").write_bytes(b"\xff\xd8\xff")
    return folder


@pytest.fixture(scope="session")
def qapp():
    """Uma única QApplication para toda a sessão de testes."""
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture(autouse=True)
def no_modal_dialogs(monkeypatch):
    """Nenhum diálogo modal nos testes: eles travariam a execução.

    Devolve a lista de diálogos que a interface tentou abrir, para os testes
    poderem checar que o aviso aconteceu.
    """
    from PySide6.QtWidgets import QMessageBox

    opened: list[tuple[str, str]] = []

    def record(_parent, title, text, *args, **kwargs):
        opened.append((title, text))
        return QMessageBox.StandardButton.Ok

    for name in ("warning", "critical", "information", "question"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(record))

    return opened
