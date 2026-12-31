"""Panelden gelen canlı ayarlar (ayar.json)."""
import colorsys, json
from pathlib import Path

FILE = Path(__file__).resolve().with_name("ayar.json")
DEFAULT = {"hiz": 1.0, "ton": 0, "doygunluk": 1.0,
           "mod": "tema", "renk1": "ff3ca0", "renk2": "00c8ff", "ters": False,
           "stil": "cubuk", "on": "gokkusagi", "arka": "siyah", "arka_isik": 0.15,
           "genlik": 1.0, "sonum": 0.7, "ortalama": 1}


def oku():
    try:
        return {**DEFAULT, **json.loads(FILE.read_text())}
    except (OSError, ValueError, TypeError):
        return dict(DEFAULT)


SABIT = {"siyah": (0, 0, 0), "beyaz": (255, 255, 255), "kirmizi": (255, 0, 0), "mavi": (0, 0, 255),
         "yesil": (0, 255, 0), "mor": (150, 0, 255)}


def palet(mod, x, a):
    """x: 0-1 arası yatay konum."""
    x = max(0, min(1, x))
    if mod in SABIT:
        return SABIT[mod]
    if mod == "gokkusagi":
        return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(x * 0.85, 1, 1))
    one, two = bytes.fromhex(a["renk1"]), bytes.fromhex(a["renk2"])
    if mod == "tek":
        return tuple(one)
    return tuple(int(p + (q - p) * x) for p, q in zip(one, two))


def uygula(colors):
    a = oku()
    if a["ters"]:  # sağ-sol aynala
        colors = {k: colors.get((14 - k // 8) * 8 + k % 8, v) if k // 8 <= 14 else v for k, v in colors.items()}
    if a["mod"] != "tema":  # temanın parlaklık desenini seçilen renklerle boya
        colors = {k: tuple(int(x * max(v) / 255) for x in palet(a["mod"], k // 8 / 14, a)) for k, v in colors.items()}
    if a["ton"] == 0 and a["doygunluk"] == 1:
        return colors
    out = {}
    for k, v in colors.items():
        h, s, val = colorsys.rgb_to_hsv(*(x / 255 for x in v))
        rgb = colorsys.hsv_to_rgb((h + a["ton"] / 360) % 1, min(1, s * a["doygunluk"]), val)
        out[k] = tuple(int(x * 255) for x in rgb)
    return out
