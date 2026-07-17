"""Hauptfenster des Color-Pickers."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .color_model import Color
from .screen_picker import ScreenPicker
from .widgets import CopyRow, LabeledSliderRow


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Color-Picker")
        self.setMinimumWidth(440)

        self._color = Color.from_rgb(255, 128, 0)
        self._picker: ScreenPicker | None = None
        self._updating = False

        self._build_ui()
        self._sync_from_color()

    # --- Aufbau ----------------------------------------------------------

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)

        # Kopfzeile: Swatch + Pipette + Always-on-top
        header = QHBoxLayout()

        self._swatch = QFrame()
        self._swatch.setMinimumSize(96, 96)
        self._swatch.setFrameShape(QFrame.StyledPanel)
        header.addWidget(self._swatch)

        controls = QVBoxLayout()
        self._pick_button = QPushButton("Pipette – Farbe vom Bildschirm aufnehmen")
        self._pick_button.clicked.connect(self._start_picking)
        controls.addWidget(self._pick_button)

        self._on_top = QCheckBox("Immer im Vordergrund")
        self._on_top.toggled.connect(self._toggle_on_top)
        controls.addWidget(self._on_top)

        self._minimize_on_pick = QCheckBox("Fenster beim Aufnehmen minimieren")
        self._minimize_on_pick.setChecked(True)
        controls.addWidget(self._minimize_on_pick)

        controls.addStretch(1)
        header.addLayout(controls, 1)

        root.addLayout(header)

        # RGB-Gruppe
        rgb_box, self._rgb_rows = self._make_slider_group(
            "RGB", [("R", 0, 255), ("G", 0, 255), ("B", 0, 255)], self._on_rgb_changed
        )

        # CMYK-Gruppe
        cmyk_box, self._cmyk_rows = self._make_slider_group(
            "CMYK",
            [("C", 0, 100), ("M", 0, 100), ("Y", 0, 100), ("K", 0, 100)],
            self._on_cmyk_changed,
            suffix=" %",
        )

        # HSV-Gruppe
        hsv_box, self._hsv_rows = self._make_slider_group(
            "HSV",
            [("H", 0, 360), ("S", 0, 100), ("V", 0, 100)],
            self._on_hsv_changed,
        )

        # HSL-Gruppe
        hsl_box, self._hsl_rows = self._make_slider_group(
            "HSL",
            [("H", 0, 360), ("S", 0, 100), ("L", 0, 100)],
            self._on_hsl_changed,
        )

        # Farbmodell-Gruppen 2-spaltig anordnen (platzsparend auf kleinen Monitoren).
        grid = QGridLayout()
        grid.addWidget(rgb_box, 0, 0)
        grid.addWidget(cmyk_box, 0, 1)
        grid.addWidget(hsv_box, 1, 0)
        grid.addWidget(hsl_box, 1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        root.addLayout(grid)

        # Kopier-Bereich
        copy_box = QGroupBox("Werte kopieren")
        copy_layout = QVBoxLayout(copy_box)
        self._copy_rows: dict[str, CopyRow] = {}
        for name in ("RGB", "HEX", "CMYK", "HSV", "HSL"):
            row = CopyRow(name)
            row.copied.connect(self._on_copied)
            copy_layout.addWidget(row)
            self._copy_rows[name] = row
        root.addWidget(copy_box)

        self._status = QLabel("")
        self._status.setStyleSheet("color: gray;")
        root.addWidget(self._status)

    def _make_slider_group(
        self, title, specs, handler, suffix=""
    ) -> tuple[QGroupBox, list[LabeledSliderRow]]:
        box = QGroupBox(title)
        layout = QVBoxLayout(box)
        rows: list[LabeledSliderRow] = []
        for label, lo, hi in specs:
            row = LabeledSliderRow(label, lo, hi, suffix=suffix)
            row.valueChanged.connect(handler)
            layout.addWidget(row)
            rows.append(row)
        return box, rows

    # --- Farb-Synchronisation -------------------------------------------

    def _set_color(self, color: Color) -> None:
        self._color = color
        self._sync_from_color()

    def _sync_from_color(self) -> None:
        """Aktualisiert alle Slider, Kopierzeilen und das Swatch aus self._color."""
        self._updating = True
        try:
            r, g, b = self._color.rgb
            for row, val in zip(self._rgb_rows, (r, g, b)):
                row.set_value(val)
            for row, val in zip(self._cmyk_rows, self._color.cmyk):
                row.set_value(val)
            for row, val in zip(self._hsv_rows, self._color.hsv):
                row.set_value(val)
            for row, val in zip(self._hsl_rows, self._color.hsl):
                row.set_value(val)

            self._copy_rows["RGB"].set_text(self._color.rgb_text())
            self._copy_rows["HEX"].set_text(self._color.hex_text())
            self._copy_rows["CMYK"].set_text(self._color.cmyk_text())
            self._copy_rows["HSV"].set_text(self._color.hsv_text())
            self._copy_rows["HSL"].set_text(self._color.hsl_text())

            self._swatch.setStyleSheet(
                f"background-color: {self._color.hex}; border: 1px solid #888;"
            )
            self._swatch.setToolTip(self._color.hex)
        finally:
            self._updating = False

    def _on_rgb_changed(self, _value: int) -> None:
        if self._updating:
            return
        r, g, b = (row.value() for row in self._rgb_rows)
        self._set_color(Color.from_rgb(r, g, b))

    def _on_cmyk_changed(self, _value: int) -> None:
        if self._updating:
            return
        c, m, y, k = (row.value() for row in self._cmyk_rows)
        self._set_color(Color.from_cmyk(c, m, y, k))

    def _on_hsv_changed(self, _value: int) -> None:
        if self._updating:
            return
        h, s, v = (row.value() for row in self._hsv_rows)
        self._set_color(Color.from_hsv(h, s, v))

    def _on_hsl_changed(self, _value: int) -> None:
        if self._updating:
            return
        h, s, ll = (row.value() for row in self._hsl_rows)
        self._set_color(Color.from_hsl(h, s, ll))

    # --- Aktionen --------------------------------------------------------

    def _start_picking(self) -> None:
        if self._minimize_on_pick.isChecked():
            # Erst minimieren, dann warten, bis das Fenster wirklich verschwunden
            # ist – sonst enthält der eingefrorene Screenshot das Fenster noch und
            # das Overlay flackert nur, statt sauber zu minimieren.
            self.showMinimized()
            QTimer.singleShot(200, self._open_picker)
        else:
            self._open_picker()

    def _open_picker(self) -> None:
        self._picker = ScreenPicker()
        self._picker.color_picked.connect(self._on_color_picked)
        self._picker.cancelled.connect(self._on_pick_cancelled)
        self._picker.show()
        self._picker.raise_()
        self._picker.activateWindow()

    def _on_color_picked(self, qcolor: QColor) -> None:
        self._restore_window()
        self._set_color(Color.from_rgb(qcolor.red(), qcolor.green(), qcolor.blue()))
        self._set_status(f"Farbe aufgenommen: {self._color.hex}")

    def _on_pick_cancelled(self) -> None:
        self._restore_window()
        self._set_status("Aufnahme abgebrochen")

    def _restore_window(self) -> None:
        self._picker = None
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _toggle_on_top(self, on: bool) -> None:
        self.setWindowFlag(Qt.WindowStaysOnTopHint, on)
        self.show()

    def _on_copied(self, name: str) -> None:
        self._set_status(f"{name} in die Zwischenablage kopiert")

    def _set_status(self, text: str) -> None:
        self._status.setText(text)
