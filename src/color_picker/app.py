"""Einstiegspunkt: QApplication erzeugen und Hauptfenster anzeigen."""

from __future__ import annotations

import sys
from importlib.resources import files

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from .main_window import MainWindow


def app_icon() -> QIcon:
    """Lädt das gebündelte App-Icon."""
    path = files("color_picker").joinpath("assets", "icon.ico")
    return QIcon(str(path))


def _set_windows_app_id() -> None:
    """Sorgt unter Windows dafür, dass die Taskleiste unser Icon zeigt."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("ColorPicker.App")
    except Exception:
        pass


def main() -> int:
    _set_windows_app_id()
    app = QApplication(sys.argv)
    app.setApplicationName("Color-Picker")

    icon = app_icon()
    app.setWindowIcon(icon)

    window = MainWindow()
    window.setWindowIcon(icon)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
