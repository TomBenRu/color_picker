"""Bildschirmfüllendes Overlay zum Aufnehmen einer Farbe per Klick.

Beim Start wird ein Screenshot des gesamten virtuellen Desktops eingefroren.
Der Benutzer bewegt den Cursor (Fadenkreuz + kleine Live-Vorschau) und wählt
per Linksklick eine Farbe. ``Esc`` bricht ohne Auswahl ab.
"""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QGuiApplication,
    QImage,
    QMouseEvent,
    QPainter,
    QPaintEvent,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import QWidget


def _grab_virtual_desktop() -> tuple[QPixmap, QRect]:
    """Erstellt einen Screenshot aller Bildschirme als ein zusammengesetztes Pixmap.

    Gibt das Pixmap sowie die virtuelle Geometrie (in logischen Koordinaten)
    zurück. Das Pixmap kann einen höheren Device-Pixel-Ratio besitzen.
    """
    screens = QGuiApplication.screens()
    virtual = QRect()
    for screen in screens:
        virtual = virtual.united(screen.geometry())

    dpr = QGuiApplication.primaryScreen().devicePixelRatio()
    composed = QPixmap(int(virtual.width() * dpr), int(virtual.height() * dpr))
    composed.setDevicePixelRatio(dpr)
    composed.fill(Qt.black)

    painter = QPainter(composed)
    for screen in screens:
        geo = screen.geometry()
        shot = screen.grabWindow(0)
        target = QPoint(geo.x() - virtual.x(), geo.y() - virtual.y())
        painter.drawPixmap(target, shot)
    painter.end()

    return composed, virtual


class ScreenPicker(QWidget):
    """Overlay-Fenster für die Farbaufnahme."""

    color_picked = Signal(QColor)
    cancelled = Signal()

    _PREVIEW_SIZE = 120
    _PREVIEW_OFFSET = 24

    def __init__(self) -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setWindowState(Qt.WindowFullScreen)
        self.setCursor(Qt.CrossCursor)
        self.setMouseTracking(True)

        self._pixmap, self._virtual = _grab_virtual_desktop()
        self._image: QImage = self._pixmap.toImage()
        self._cursor_pos = QPoint(0, 0)

        # Overlay exakt über die gesamte virtuelle Fläche legen.
        self.setGeometry(self._virtual)

    # --- Farbauslesen ----------------------------------------------------

    def _color_at(self, widget_pos: QPoint) -> QColor:
        """Liest die Farbe des eingefrorenen Screenshots an einer Widget-Position."""
        dpr = self._pixmap.devicePixelRatio()
        x = int(widget_pos.x() * dpr)
        y = int(widget_pos.y() * dpr)
        x = max(0, min(self._image.width() - 1, x))
        y = max(0, min(self._image.height() - 1, y))
        return self._image.pixelColor(x, y)

    # --- Events ----------------------------------------------------------

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        self._cursor_pos = event.position().toPoint()
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            color = self._color_at(event.position().toPoint())
            self.close()
            self.color_picked.emit(color)
        elif event.button() == Qt.RightButton:
            self.close()
            self.cancelled.emit()

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key_Escape:
            self.close()
            self.cancelled.emit()

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self._pixmap)
        self._draw_preview(painter)

    def _draw_preview(self, painter: QPainter) -> None:
        pos = self._cursor_pos
        color = self._color_at(pos)

        size = self._PREVIEW_SIZE
        offset = self._PREVIEW_OFFSET
        x = pos.x() + offset
        y = pos.y() + offset
        if x + size > self.width():
            x = pos.x() - offset - size
        if y + size > self.height():
            y = pos.y() - offset - size

        rect = QRect(x, y, size, size)
        painter.fillRect(rect, color)
        painter.setPen(QPen(Qt.white, 2))
        painter.drawRect(rect)

        text = f"{color.name().upper()}  ({color.red()}, {color.green()}, {color.blue()})"
        text_color = Qt.black if color.lightness() > 127 else Qt.white
        painter.setPen(QPen(text_color, 1))
        painter.drawText(rect.adjusted(4, 4, -4, -4), Qt.AlignBottom | Qt.AlignLeft, text)
