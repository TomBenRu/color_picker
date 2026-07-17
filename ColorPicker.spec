# -*- mode: python ; coding: utf-8 -*-
#
# PyInstaller-Konfiguration für den Color-Picker.
#
# Bauen:    uv run pyinstaller ColorPicker.spec
# Ergebnis: dist/ColorPicker.exe  (Windows, einzelnes Fenster-Programm ohne Konsole)
#
# Ein eigenes Icon einbinden: unten bei `icon=` den Pfad zu einer .ico-Datei setzen.

a = Analysis(
    ["run_color_picker.py"],
    pathex=["src"],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Ungenutzte, große PySide6-Module ausschließen, um die EXE kleiner zu halten.
        # Die App nutzt nur QtCore, QtGui und QtWidgets.
        "PySide6.QtQml",
        "PySide6.QtQuick",
        "PySide6.QtQuickWidgets",
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtWebChannel",
        "PySide6.QtMultimedia",
        "PySide6.QtMultimediaWidgets",
        "PySide6.Qt3DCore",
        "PySide6.Qt3DRender",
        "PySide6.QtCharts",
        "PySide6.QtDataVisualization",
        "PySide6.QtPdf",
        "PySide6.QtSql",
        "PySide6.QtTest",
    ],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="ColorPicker",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # Fenster-App: keine Konsole öffnen
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,              # optional: "pfad/zum/icon.ico"
)
