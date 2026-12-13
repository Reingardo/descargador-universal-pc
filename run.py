"""Entry point for Descargador Universal PC."""
from __future__ import annotations

import ctypes
import sys

from PySide6.QtWidgets import QApplication

from src.config import AppConfig
from src.ui.icons import get_app_logo_icon
from src.ui.main_window import MainWindow
from src.ui.theme import build_qss


def _set_windows_app_user_model_id() -> None:
    """Assign an explicit AppUserModelID so Windows taskbar uses our custom app icon instead of Python's."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "Reingardo.DescargadorUniversalPC.1.0"
            )
        except Exception:
            pass


def main() -> int:
    # Support running gallery-dl in-process when frozen as a standalone .exe
    if len(sys.argv) >= 2 and sys.argv[1] == "--run-gallery-dl":
        import gallery_dl
        sys.argv = ["gallery-dl"] + sys.argv[2:]
        return int(gallery_dl.main() or 0)

    _set_windows_app_user_model_id()

    app = QApplication(sys.argv)
    app.setApplicationName("Descargador Universal PC")
    app.setWindowIcon(get_app_logo_icon())

    cfg = AppConfig()
    app.setStyleSheet(build_qss(cfg.get("theme", "cosmic_crimson")))

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
