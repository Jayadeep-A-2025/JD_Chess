from __future__ import annotations

"""Application entry point."""

from pathlib import Path
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


def _resolve_app_icon() -> QIcon:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    for name in ("jd_chess_icon.png", "jd_chess_icon.icns", "jd_chess_icon.svg"):
        candidate = base / "assets" / "icons" / name
        if candidate.is_file():
            icon = QIcon(str(candidate))
            if not icon.isNull():
                return icon
    return QIcon()


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("JD Chess")

    icon = _resolve_app_icon()
    if not icon.isNull():
        app.setWindowIcon(icon)

    from app.ui.styles import app_global_theme
    app.setStyleSheet(app_global_theme())

    window = MainWindow()
    if not icon.isNull():
        window.setWindowIcon(icon)
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
