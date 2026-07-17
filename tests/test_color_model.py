"""Tests für die Farb-Konvertierungen in color_picker.color_model."""

from __future__ import annotations

import pytest

from color_picker.color_model import Color


def test_hex_roundtrip():
    c = Color.from_hex("#FF8000")
    assert c.rgb == (255, 128, 0)
    assert c.hex == "#FF8000"


def test_hex_shortform():
    assert Color.from_hex("#f80").rgb == (255, 136, 0)


def test_hex_without_hash():
    assert Color.from_hex("00FF00").rgb == (0, 255, 0)


@pytest.mark.parametrize("bad", ["", "#12", "#XYZABC", "12345"])
def test_hex_invalid(bad):
    with pytest.raises(ValueError):
        Color.from_hex(bad)


def test_rgb_to_cmyk_orange():
    # #FF8000 -> RGB(255,128,0) -> CMYK ~ (0, 50, 100, 0)
    c = Color.from_rgb(255, 128, 0)
    assert c.cmyk == (0, 50, 100, 0)


def test_cmyk_black():
    assert Color.from_rgb(0, 0, 0).cmyk == (0, 0, 0, 100)


def test_cmyk_white():
    assert Color.from_rgb(255, 255, 255).cmyk == (0, 0, 0, 0)


def test_cmyk_roundtrip_pure_colors():
    for rgb in [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]:
        c = Color.from_rgb(*rgb)
        back = Color.from_cmyk(*c.cmyk)
        assert back.rgb == rgb


def test_hsv_red():
    assert Color.from_rgb(255, 0, 0).hsv == (0, 100, 100)


def test_hsl_red():
    assert Color.from_rgb(255, 0, 0).hsl == (0, 100, 50)


def test_hsv_roundtrip():
    for rgb in [(123, 45, 67), (10, 200, 150), (255, 128, 0), (0, 0, 0), (255, 255, 255)]:
        c = Color.from_rgb(*rgb)
        back = Color.from_hsv(*c.hsv)
        # Rundung auf ganze Prozent/Grad erlaubt kleine Abweichung.
        assert all(abs(a - b) <= 3 for a, b in zip(back.rgb, rgb)), (rgb, back.rgb)


def test_hsl_roundtrip():
    for rgb in [(123, 45, 67), (10, 200, 150), (255, 128, 0)]:
        c = Color.from_rgb(*rgb)
        back = Color.from_hsl(*c.hsl)
        assert all(abs(a - b) <= 3 for a, b in zip(back.rgb, rgb)), (rgb, back.rgb)


def test_clamping():
    c = Color.from_rgb(300, -20, 128)
    assert c.rgb == (255, 0, 128)


def test_text_formats():
    c = Color.from_rgb(255, 128, 0)
    assert c.rgb_text() == "255, 128, 0"
    assert c.cmyk_text() == "0, 50, 100, 0"
    assert c.hex_text() == "#FF8000"


def test_is_dark():
    assert Color.from_rgb(0, 0, 0).is_dark()
    assert not Color.from_rgb(255, 255, 255).is_dark()
