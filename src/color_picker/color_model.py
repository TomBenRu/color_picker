"""Reine Farblogik ohne Qt-Abhängigkeit.

Kanonische Quelle der Wahrheit ist RGB als drei Ganzzahlen 0-255. Alle anderen
Farbmodelle werden daraus abgeleitet bzw. bei Eingabe nach RGB zurückgerechnet.
Das vermeidet Rundungs-Ping-Pong beim bidirektionalen Synchronisieren.
"""

from __future__ import annotations

import colorsys
from dataclasses import dataclass


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _clamp255(value: int) -> int:
    return int(_clamp(round(value), 0, 255))


@dataclass(frozen=True)
class Color:
    """Eine Farbe, intern gehalten als RGB 0-255."""

    r: int
    g: int
    b: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "r", _clamp255(self.r))
        object.__setattr__(self, "g", _clamp255(self.g))
        object.__setattr__(self, "b", _clamp255(self.b))

    # --- Konstruktoren ---------------------------------------------------

    @classmethod
    def from_rgb(cls, r: int, g: int, b: int) -> "Color":
        return cls(r, g, b)

    @classmethod
    def from_hex(cls, text: str) -> "Color":
        """Erzeugt eine Farbe aus '#RRGGBB' oder 'RRGGBB' (auch Kurzform #RGB)."""
        s = text.strip().lstrip("#")
        if len(s) == 3:
            s = "".join(ch * 2 for ch in s)
        if len(s) != 6:
            raise ValueError(f"Ungültiger HEX-Wert: {text!r}")
        try:
            r = int(s[0:2], 16)
            g = int(s[2:4], 16)
            b = int(s[4:6], 16)
        except ValueError as exc:
            raise ValueError(f"Ungültiger HEX-Wert: {text!r}") from exc
        return cls(r, g, b)

    @classmethod
    def from_cmyk(cls, c: float, m: float, y: float, k: float) -> "Color":
        """C, M, Y, K jeweils in Prozent (0-100)."""
        c, m, y, k = (_clamp(v, 0, 100) / 100.0 for v in (c, m, y, k))
        r = 255 * (1 - c) * (1 - k)
        g = 255 * (1 - m) * (1 - k)
        b = 255 * (1 - y) * (1 - k)
        return cls(_clamp255(r), _clamp255(g), _clamp255(b))

    @classmethod
    def from_hsv(cls, h: float, s: float, v: float) -> "Color":
        """H in Grad (0-360), S und V in Prozent (0-100)."""
        h = (h % 360) / 360.0
        s = _clamp(s, 0, 100) / 100.0
        v = _clamp(v, 0, 100) / 100.0
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        return cls(_clamp255(r * 255), _clamp255(g * 255), _clamp255(b * 255))

    @classmethod
    def from_hsl(cls, h: float, s: float, ll: float) -> "Color":
        """H in Grad (0-360), S und L in Prozent (0-100)."""
        h = (h % 360) / 360.0
        s = _clamp(s, 0, 100) / 100.0
        ll = _clamp(ll, 0, 100) / 100.0
        # colorsys nutzt die Reihenfolge HLS (Hue, Lightness, Saturation).
        r, g, b = colorsys.hls_to_rgb(h, ll, s)
        return cls(_clamp255(r * 255), _clamp255(g * 255), _clamp255(b * 255))

    # --- Ableitungen -----------------------------------------------------

    @property
    def rgb(self) -> tuple[int, int, int]:
        return (self.r, self.g, self.b)

    @property
    def hex(self) -> str:
        return f"#{self.r:02X}{self.g:02X}{self.b:02X}"

    @property
    def cmyk(self) -> tuple[int, int, int, int]:
        """C, M, Y, K in Prozent (0-100), gerundet."""
        r, g, b = self.r / 255.0, self.g / 255.0, self.b / 255.0
        k = 1 - max(r, g, b)
        if k >= 1.0:
            return (0, 0, 0, 100)
        c = (1 - r - k) / (1 - k)
        m = (1 - g - k) / (1 - k)
        y = (1 - b - k) / (1 - k)
        return (round(c * 100), round(m * 100), round(y * 100), round(k * 100))

    @property
    def hsv(self) -> tuple[int, int, int]:
        """H in Grad (0-360), S und V in Prozent (0-100), gerundet."""
        h, s, v = colorsys.rgb_to_hsv(self.r / 255.0, self.g / 255.0, self.b / 255.0)
        return (round(h * 360), round(s * 100), round(v * 100))

    @property
    def hsl(self) -> tuple[int, int, int]:
        """H in Grad (0-360), S und L in Prozent (0-100), gerundet."""
        h, ll, s = colorsys.rgb_to_hls(self.r / 255.0, self.g / 255.0, self.b / 255.0)
        return (round(h * 360), round(s * 100), round(ll * 100))

    # --- Formatierung (reine Werte für die Zwischenablage) --------------

    def rgb_text(self) -> str:
        return f"{self.r}, {self.g}, {self.b}"

    def cmyk_text(self) -> str:
        c, m, y, k = self.cmyk
        return f"{c}, {m}, {y}, {k}"

    def hsv_text(self) -> str:
        h, s, v = self.hsv
        return f"{h}, {s}, {v}"

    def hsl_text(self) -> str:
        h, s, ll = self.hsl
        return f"{h}, {s}, {ll}"

    def hex_text(self) -> str:
        return self.hex

    def is_dark(self) -> bool:
        """True, wenn die Farbe dunkel ist (für Kontrast von Text auf Swatch)."""
        # Relative Luminanz nach Rec. 601.
        luminance = 0.299 * self.r + 0.587 * self.g + 0.114 * self.b
        return luminance < 128
