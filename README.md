# Color-Picker

Ein Desktop-Color-Picker mit **PySide6**: Farben von jeder beliebigen Stelle des
Bildschirms aufnehmen, in mehreren Farbmodellen anzeigen, per Slider bearbeiten
und in die Zwischenablage kopieren.

## Funktionen

- **Pipette:** Farbe per Klick von einer beliebigen Stelle des Desktops aufnehmen
  (Multi-Monitor-tauglich). `Esc` oder Rechtsklick bricht ab.
- **Farbmodelle:** RGB, HEX, CMYK, HSV und HSL – alle werden angezeigt und sind
  über Slider und Eingabefelder bidirektional synchron editierbar.
- **Kopieren:** Pro Modell ein Button, der die reinen Werte kopiert
  (z. B. `255, 128, 0`, `#FF8000`, `0, 50, 100, 0`).
- **Immer im Vordergrund:** umschaltbar, damit das Fenster beim Arbeiten sichtbar bleibt.

## Voraussetzungen

- Python ≥ 3.14
- [uv](https://docs.astral.sh/uv/)

## Installation & Start

```bash
uv sync
uv run color-picker
```

Alternativ:

```bash
uv run python -m color_picker
```

## Tests

```bash
uv run --extra dev pytest
```

## Als EXE verpacken (Windows)

Voraussetzung: die Dev-Abhängigkeiten sind installiert (`uv sync`).

```bash
uv run pyinstaller ColorPicker.spec
```

Ergebnis: `dist/ColorPicker.exe` – ein einzelnes Fenster-Programm ohne Konsole.
Die Konfiguration steht in `ColorPicker.spec` (dort lässt sich z. B. ein eigenes
Icon über `icon=` eintragen). Wer lieber eine grafische Oberfläche bevorzugt, kann
stattdessen `uv run auto-py-to-exe` starten.

## Projektstruktur

```
src/color_picker/
├─ app.py            # Einstiegspunkt (QApplication)
├─ main_window.py    # Hauptfenster, Slider-Gruppen, Kopier-Buttons
├─ screen_picker.py  # Overlay zum Pixel-Picken
├─ color_model.py    # Farblogik (RGB/CMYK/HSV/HSL/HEX), Qt-frei
└─ widgets.py        # Slider-/Spinbox-Zeile, Kopier-Zeile
tests/
└─ test_color_model.py
```
