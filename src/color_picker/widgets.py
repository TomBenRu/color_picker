"""Wiederverwendbare Widgets für den Color-Picker."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QSpinBox,
    QWidget,
)


class LabeledSliderRow(QWidget):
    """Eine Zeile aus Beschriftung, Slider und Spinbox, die synchron laufen.

    Emittiert ``valueChanged(int)``, wenn der Benutzer den Wert ändert. Beim
    programmatischen Setzen über :meth:`set_value` werden die internen Signale
    geblockt, sodass keine Rückkopplungsschleife entsteht.
    """

    valueChanged = Signal(int)

    def __init__(
        self,
        label: str,
        minimum: int,
        maximum: int,
        suffix: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._label = QLabel(label)
        self._label.setMinimumWidth(24)

        self._slider = QSlider(Qt.Horizontal)
        self._slider.setRange(minimum, maximum)

        self._spin = QSpinBox()
        self._spin.setRange(minimum, maximum)
        self._spin.setSuffix(suffix)
        self._spin.setMinimumWidth(64)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._label)
        layout.addWidget(self._slider, 1)
        layout.addWidget(self._spin)

        self._slider.valueChanged.connect(self._on_slider)
        self._spin.valueChanged.connect(self._on_spin)

    def _on_slider(self, value: int) -> None:
        if self._spin.value() != value:
            with _blocked(self._spin):
                self._spin.setValue(value)
        self.valueChanged.emit(value)

    def _on_spin(self, value: int) -> None:
        if self._slider.value() != value:
            with _blocked(self._slider):
                self._slider.setValue(value)
        self.valueChanged.emit(value)

    def value(self) -> int:
        return self._slider.value()

    def set_value(self, value: int) -> None:
        """Setzt den Wert ohne ``valueChanged`` auszulösen."""
        with _blocked(self._slider), _blocked(self._spin):
            self._slider.setValue(value)
            self._spin.setValue(value)


class CopyRow(QWidget):
    """Zeigt einen Farbwert als Text und bietet einen Kopier-Button.

    Emittiert ``copied(str)`` mit dem Namen des Modells, wenn kopiert wurde.
    """

    copied = Signal(str)

    def __init__(self, name: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._name = name

        self._name_label = QLabel(f"<b>{name}</b>")
        self._name_label.setMinimumWidth(56)

        self._value_label = QLabel("—")
        self._value_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self._value_label.setMinimumWidth(150)

        self._button = QPushButton("Kopieren")
        self._button.setToolTip(f"{name}-Werte in die Zwischenablage kopieren")
        self._button.clicked.connect(self._copy)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._name_label)
        layout.addWidget(self._value_label, 1)
        layout.addWidget(self._button)

        self._text = ""

    def set_text(self, text: str) -> None:
        self._text = text
        self._value_label.setText(text)

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText(self._text)
        self.copied.emit(self._name)


class _blocked:
    """Kontextmanager, der die Signale eines Widgets blockt."""

    def __init__(self, widget: QWidget) -> None:
        self._widget = widget

    def __enter__(self):
        self._previous = self._widget.blockSignals(True)
        return self._widget

    def __exit__(self, *exc) -> None:
        self._widget.blockSignals(self._previous)
