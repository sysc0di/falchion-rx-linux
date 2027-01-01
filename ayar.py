"""Panelden gelen canlı ayarlar (ayar.json)."""
import colorsys, json
from pathlib import Path

FILE = Path(__file__).resolve().with_name("ayar.json")
DEFAULT = {"hiz": 1.0, "ton": 0, "doygunluk": 1.0,
           "mod": "tema", "renk1": "ff3ca0", "renk2": "00c8ff", "ters": False,
           "stil": "cubuk", "on": "gokkusagi", "arka": "siyah", "arka_isik": 0.15,
           "genlik": 1.0, "sonum": 0.7, "ortalama": 1, "renk3": "101050", "yon": "sag", "klavye": "acik", "serit": "takip"}


def oku():
    try:
        return {**DEFAULT, **json.loads(FILE.read_text())}
    except (OSError, ValueError, TypeError):
        return dict(DEFAULT)


SABIT = {"siyah": (0, 0, 0), "beyaz": (255, 255, 255), "kirmizi": (255, 0, 0), "mavi": (0, 0, 255),
         "yesil": (0, 255, 0), "mor": (150, 0, 255),
         "turuncu": (255, 100, 0), "sari": (255, 200, 0), "turkuaz": (0, 255, 190), "pembe": (255, 30, 140),
         "lavanta": (150, 140, 255)}
GECIS = {"ates": ("ff0000", "ffc800"), "okyanus": ("0030ff", "00ffc8"), "neon": ("ff00a0", "00e6ff"),
         "orman": ("006e1e", "b4ff00"), "gunbatimi": ("7800c8", "ff6400")}


def palet(mod, x, a):
    """x: 0-1 arası yatay konum."""
    x = max(0, min(1, x))
    if mod in SABIT:
        return SABIT[mod]
    if mod == "gokkusagi":
        return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(x * 0.85, 1, 1))
    if mod == "arkarenk":
        return tuple(bytes.fromhex(a["renk3"]))
    one, two = map(bytes.fromhex, GECIS.get(mod, (a["renk1"], a["renk2"])))
    if mod == "tek":
        return tuple(one)
    return tuple(int(p + (q - p) * x) for p, q in zip(one, two))


def kaynak(yon, col, r):
    """Yöne göre bu tuşun rengini hangi tuştan alacağı."""
    if yon == "sol":
        return (14 - col) * 8 + r
    if yon in ("asagi", "yukari"):
        x = r - 1 if yon == "asagi" else 5 - r
        return max(0, min(4, x)) * 3 * 8 + 3
    x = r - 1 if yon == "capraz" else 5 - r
    return (col + x * 3) % 15 * 8 + r


def uygula(colors, boyama=True):
    a = oku()
    if boyama and a["yon"] != "sag":
        colors = {k: colors.get(kaynak(a["yon"], min(14, k // 8), k % 8), v) for k, v in colors.items()}
    if boyama and a["mod"] != "tema":  # temanın parlaklık desenini seçilen renklerle boya
        colors = {k: tuple(int(x * max(v) / 255) for x in palet(a["mod"], k // 8 / 14, a)) for k, v in colors.items()}
    if a["ton"] == 0 and a["doygunluk"] == 1:
        return colors
    out = {}
    for k, v in colors.items():
        h, s, val = colorsys.rgb_to_hsv(*(x / 255 for x in v))
        rgb = colorsys.hsv_to_rgb((h + a["ton"] / 360) % 1, min(1, s * a["doygunluk"]), val)
        out[k] = tuple(int(x * 255) for x in rgb)
    return out
