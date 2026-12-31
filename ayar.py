"""Panelden gelen canlı ayarlar (ayar.json)."""
import colorsys, json
from pathlib import Path

FILE = Path(__file__).resolve().with_name("ayar.json")
DEFAULT = {"hiz": 1.0, "ton": 0, "doygunluk": 1.0}


def oku():
    try:
        return {**DEFAULT, **json.loads(FILE.read_text())}
    except (OSError, ValueError, TypeError):
        return dict(DEFAULT)


def uygula(colors):
    a = oku()
    if a["ton"] == 0 and a["doygunluk"] == 1:
        return colors
    out = {}
    for k, v in colors.items():
        h, s, val = colorsys.rgb_to_hsv(*(x / 255 for x in v))
        rgb = colorsys.hsv_to_rgb((h + a["ton"] / 360) % 1, min(1, s * a["doygunluk"]), val)
        out[k] = tuple(int(x * 255) for x in rgb)
    return out
