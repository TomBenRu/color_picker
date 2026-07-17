"""Erzeugt das App-Icon (mehrere Auflösungen) als .ico und eine 256px-Vorschau.

Design: ein Regenbogen-Farbtropfen (Hue-Verlauf) auf einer dunklen, abgerundeten
Kachel – signalisiert Farbauswahl.
"""

from __future__ import annotations

import os
import struct
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush,
    QColor,
    QConicalGradient,
    QGuiApplication,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


def draw_icon(painter: QPainter, s: float) -> None:
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setRenderHint(QPainter.SmoothPixmapTransform, True)

    # --- Kachel-Hintergrund (dunkel, abgerundet) ---
    margin = s * 0.055
    tile = QRectF(margin, margin, s - 2 * margin, s - 2 * margin)
    radius = s * 0.22

    bg = QLinearGradient(tile.topLeft(), tile.bottomRight())
    bg.setColorAt(0.0, QColor("#333747"))
    bg.setColorAt(1.0, QColor("#191b22"))
    path = QPainterPath()
    path.addRoundedRect(tile, radius, radius)
    painter.fillPath(path, QBrush(bg))

    # feiner heller Rand
    painter.setPen(QPen(QColor(255, 255, 255, 28), max(1.0, s * 0.012)))
    painter.setBrush(Qt.NoBrush)
    painter.drawPath(path)

    # --- Farbtropfen ---
    cx = s * 0.5
    R = s * 0.205
    cy = s * 0.605
    H = 1.72 * R  # Höhe von der Spitze bis zum Kreismittelpunkt
    tip_y = cy - H

    drop = QPainterPath()
    drop.moveTo(cx, tip_y)
    drop.cubicTo(cx + 0.52 * R, tip_y + 0.16 * H, cx + R, cy - R, cx + R, cy)
    drop.arcTo(cx - R, cy - R, 2 * R, 2 * R, 0.0, -180.0)
    drop.cubicTo(cx - R, cy - R, cx - 0.52 * R, tip_y + 0.16 * H, cx, tip_y)
    drop.closeSubpath()

    # Hue-Verlauf (Farbkreis) als Füllung
    wheel = QConicalGradient(QPointF(cx, cy), 90.0)
    for i in range(13):
        t = i / 12.0
        wheel.setColorAt(t, QColor.fromHsvF((1.0 - t) % 1.0, 0.85, 1.0))
    painter.fillPath(drop, QBrush(wheel))

    # sanfter innerer Schatten am unteren Rand für Tiefe
    shade = QRadialGradient(QPointF(cx, cy - R * 0.3), R * 1.6)
    shade.setColorAt(0.0, QColor(0, 0, 0, 0))
    shade.setColorAt(0.78, QColor(0, 0, 0, 0))
    shade.setColorAt(1.0, QColor(0, 0, 0, 60))
    painter.fillPath(drop, QBrush(shade))

    # weißer Rand um den Tropfen
    painter.setPen(QPen(QColor(255, 255, 255, 230), max(1.0, s * 0.02)))
    painter.setBrush(Qt.NoBrush)
    painter.drawPath(drop)

    # Glanzlicht oben links
    hl = QRectF(cx - 0.42 * R, cy - 0.72 * R, 0.5 * R, 0.62 * R)
    gloss = QRadialGradient(hl.center(), hl.width() * 0.7)
    gloss.setColorAt(0.0, QColor(255, 255, 255, 200))
    gloss.setColorAt(1.0, QColor(255, 255, 255, 0))
    painter.setPen(Qt.NoPen)
    painter.setBrush(QBrush(gloss))
    painter.drawEllipse(hl)


def render_png(size: int) -> bytes:
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    painter = QPainter(img)
    draw_icon(painter, float(size))
    painter.end()

    ba = QByteArray()
    buf = QBuffer(ba)
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "PNG")
    buf.close()
    return bytes(ba.data())


def build_ico(sizes: list[int], out_path: str) -> None:
    pngs = [(sz, render_png(sz)) for sz in sizes]
    count = len(pngs)
    header = struct.pack("<HHH", 0, 1, count)
    offset = 6 + 16 * count
    entries = b""
    data = b""
    for sz, png in pngs:
        w = 0 if sz >= 256 else sz
        h = 0 if sz >= 256 else sz
        entries += struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(png), offset)
        offset += len(png)
        data += png
    with open(out_path, "wb") as f:
        f.write(header + entries + data)


def main() -> int:
    QGuiApplication(sys.argv)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    ico_path = os.path.join(out_dir, "icon.ico")
    build_ico([16, 24, 32, 48, 64, 128, 256], ico_path)

    # Vorschau 256px als PNG
    png = render_png(256)
    with open(os.path.join(out_dir, "icon.png"), "wb") as f:
        f.write(png)

    print("ICO:", ico_path, os.path.getsize(ico_path), "Bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
