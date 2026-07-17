"""Einstiegspunkt für PyInstaller-Builds.

PyInstaller analysiert eine einzelne Skriptdatei. Dieses Skript startet die App
über das ``color_picker``-Paket (das per ``pathex=['src']`` in der Spec gefunden
wird), ohne dass relative Paket-Importe auf oberster Ebene nötig sind.
"""

from color_picker.app import main

if __name__ == "__main__":
    raise SystemExit(main())
