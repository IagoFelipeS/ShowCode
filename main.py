import sys

from PySide6.QtWidgets import QApplication

from showcode.db import create_session
from showcode.ui.main_window import MainWindow
from showcode.ui.theme import apply_theme


def main() -> int:
    app = QApplication(sys.argv)
    apply_theme(app)
    session = create_session()
    window = MainWindow(session)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
