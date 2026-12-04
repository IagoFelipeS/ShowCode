"""Ponto de entrada do ShowCode."""

import sys

from PySide6.QtWidgets import QApplication

from showcode.settings import load_settings
from showcode.ui.main_window import MainWindow
from showcode.ui.theme import apply_theme


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("ShowCode")
    apply_theme(app)

    window = MainWindow(load_settings())
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
