import sys

from PySide6.QtWidgets import QApplication

from showcode.db import create_session
from showcode.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    session = create_session()
    window = MainWindow(session)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
