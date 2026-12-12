"""Entry point for Descargador Universal PC."""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from src.ui.icons import get_app_logo_icon
from src.ui.main_window import MainWindow
from src.ui.theme import DARK_THEME_QSS


def main() -> int:
    # Support running gallery-dl in-process when frozen as a standalone .exe
    if len(sys.argv) >= 2 and sys.argv[1] == "--run-gallery-dl":
        import gallery_dl
        sys.argv = ["gallery-dl"] + sys.argv[2:]
        return int(gallery_dl.main() or 0)

    app = QApplication(sys.argv)
    app.setApplicationName("Descargador Universal PC")
    app.setWindowIcon(get_app_logo_icon())
    app.setStyleSheet(DARK_THEME_QSS)

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
