#!/usr/bin/env python3
"""Hazır temalar (Omni alıcı): python3 temalar.py <tema>
ambient_omni.py ve tuslar.py ile aynı klasörde dursun."""
import atexit, colorsys, json, math, os, random, subprocess, sys, tempfile, threading, time
from pathlib import Path
import ambient_omni as a
import ayar
from tuslar import ALL, paint

# Falchion tuş numaraları (OpenRGB kaynağındaki US dizilimi)
ESC, W, A, S, D, SPACE, ENTER = [k + 1 for k in (0x00, 0x11, 0x0A, 0x12, 0x1A, 0x34, 0x6A)]
ARROWS = [k + 1 for k in (0x64, 0x6B, 0x6C, 0x74)]
MODS = [k + 1 for k in [0x01, 0x02, 0x03, 0x04, 0x0C, 0x14, 0x4C, 0x54, 0x5C, 0x63, 0x68, 0x69]]


def hsv(h, s=1, v=1):
    return tuple(round(x * 255) for x in colorsys.hsv_to_rgb(h % 1, s, v))


smooth = [0.0] * 16
levels = [0.0] * 16  # her sütunun ses seviyesi (0-1)

CAVA = """[general]
bars = 16
framerate = 25
[input]
method = pulse
source = auto
[output]
method = raw
raw_target = /dev/stdout
data_format = ascii
ascii_max_range = 100
bar_delimiter = 59
channels = mono
"""


def listen():
    with tempfile.NamedTemporaryFile("w", suffix=".cava", delete=False) as f:
        f.write(CAVA)
    atexit.register(os.unlink, f.name)
    cava = subprocess.Popen(["cava", "-p", f.name], stdout=subprocess.PIPE, text=True)

    def read():
        for line in cava.stdout:
            values = [int(v) / 100 for v in line.split(";") if v.strip()]
            if len(values) == 16:
                levels[:] = values

    threading.Thread(target=read, daemon=True).start()


SPEED = 0.5  # animasyon hızı: küçült = yavaşlar


DIGITS = ("111101101101111", "010110010010111", "111001111100111", "111001111001111",
          "101101111001001", "111100111001111", "111100111101111", "111001001001001",
          "111101111101111", "111101111001111")
PASTEL = 0.4  # 0 = canlı renkler, büyüt = daha pastel


def pastel(colors):
    return {k: tuple(round(x + (max(v) - x) * PASTEL) for x in v) for k, v in colors.items()}


BRIGHT = Path(__file__).resolve().parent / "parlaklik"


SLEEPING = BRIGHT.with_name("uykuda")


def brightness():  # menüden seçilen değer, canlı okunur
    try:
        return max(5, min(100, int(BRIGHT.read_text()))) / 100
    except (OSError, ValueError):
        return 1.0


song = [0, 0]  # son sorgu zamanı, ilerleme (0-1)


def progress():
    try:
        out = subprocess.run(["playerctl", "metadata", "--format", "{{position}} {{mpris:length}}"],
                             capture_output=True, text=True, timeout=1).stdout.split()
        return min(1, int(out[0]) / int(out[1]))
    except (OSError, ValueError, IndexError, ZeroDivisionError, subprocess.TimeoutExpired):
        return 0


def theme(name, t):
    if name == "oyun":
        c = {k: (0, 0, 0) for k in ALL}
        c.update({k: (255, 0, 0) for k in [W, A, S, D] + ARROWS})
        c.update({ESC: (0, 255, 0), SPACE: (255, 120, 0)})
    elif name == "cyber":
        c = {k: (0, 220, 255) for k in ALL}
        c.update({k: (255, 0, 160) for k in MODS + [ESC, ENTER, SPACE, W, A, S, D] + ARROWS})
    elif name == "gokkusagi":  # kayan dalga
        c = {k: hsv((k // 8) / 15 - t * 0.2) for k in ALL}
    elif name == "ates":  # titreyen alevler (alt sıra kor, üst sıra uç)
        c = {}
        for k in ALL:
            x, y = k // 8, k % 8
            flicker = (math.sin(t * 9 + x * 2.1) + math.sin(t * 13.7 + x * 5.3) + math.sin(t * 5.1 - x * 1.3)) / 3
            # eski renkler: altta kırmızı, üste doğru sarı
            c[k] = hsv(0.13 - y * 0.03 + flicker * 0.02, 1, max(0.25, min(1, 0.8 + flicker * 0.5)))
    elif name == "pacman":  # her turda bir alt sıraya geçer
        step = int(t * 6)
        x, row = step % 22, step // 22 % 5 + 1
        c = {}
        for k in ALL:
            col, r = k // 8, k % 8
            eaten = r < row or (r == row and col <= x)
            c[k] = (0, 0, 0) if eaten else (90, 70, 50)
            if r == row:
                ghost = {x - 2: (255, 0, 0), x - 3: (255, 105, 180), x - 4: (0, 255, 255), x - 5: (255, 130, 0)}
                c[k] = (255, 220, 0) if col == x else ghost.get(col, c[k])
    elif name == "yilan":
        path = [((r - 1) * 16 + (i if r % 2 else 15 - i), i * 8 + r) for r in range(1, 6) for i in range(16)]
        head = int(t * 10) % len(path)
        c = {k: (0, 0, 0) for k in ALL}
        for n, k in path:
            d = (head - n) % len(path)
            if d < 10:
                c[k] = (0, 255 - d * 22, 0)
        c[path[(head * 7 + 23) % len(path) // 10 * 10][1]] = (255, 0, 0)
    elif name == "ekolayzir":  # gerçek ses (cava)
        c = {}
        for k in ALL:
            col, r = k // 8, k % 8
            on = levels[col] * 5 > 5 - r + 0.2
            c[k] = hsv(0.33 - (5 - r) * 0.08) if on else (0, 0, 0)
    elif name == "simsek":  # rastgele zikzak yıldırım, çift çakma ve sönme
        real = t / SPEED
        n, p = divmod(real, 1.8)
        rnd = random.Random(int(n))
        col, bolt = rnd.randrange(2, 13), {}
        for r in range(1, 6):
            bolt[col * 8 + r] = True
            col += rnd.choice((-1, 1))
            col = max(0, min(14, col))
        v = 1 if p < 0.08 else 0.1 if p < 0.16 else max(0, 1 - (p - 0.16) * 2.5)
        c = {}
        for k in ALL:
            sky = (0, 0, 0)
            glow = 1 if k in bolt else 0.25 if p < 0.08 or 0.16 <= p < 0.22 else 0
            c[k] = tuple(int(s0 + (w - s0) * glow * v) for s0, w in zip(sky, (230, 235, 255)))
    elif name == "kar":
        c = {k: (255, 255, 255) if int(t * 5 + (k // 8) * 3.7) % 8 == k % 8 else (0, 0, 0) for k in ALL}
    elif name == "buz":
        c = {k: hsv(0.5 + (k // 8) * 0.01, min(1, 0.3 + (k % 8) * 0.17)) for k in ALL}
    elif name == "gunbatimi":
        c = {k: hsv(0.78 + (k // 8) * 0.025) for k in ALL}
    elif name == "matrix":  # yukarıdan akan yeşil damlalar
        c = {k: hsv(0.33, 1, max(0.04, 1 - ((t * 6 - k % 8 + (k // 8) * 3.7) % 9) / 4)) for k in ALL}
    elif name == "nefes":
        c = {k: hsv(t * 0.03, 1, 0.15 + 0.85 * (0.5 + 0.5 * math.sin(t * 2))) for k in ALL}
    elif name in ("catppuccin", "dracula", "nord", "gruvbox"):
        base, acc = {"catppuccin": ((150, 140, 255), (203, 100, 247)),
                     "dracula": ((189, 147, 249), (255, 121, 198)),
                     "nord": ((94, 129, 172), (136, 192, 208)),
                     "gruvbox": ((215, 153, 33), (204, 36, 29))}[name]
        c = {k: base for k in ALL}
        c.update({k: acc for k in MODS + [ESC, ENTER, SPACE, W, A, S, D] + ARROWS})
    elif name == "aurora":  # dalgalanan kuzey ışıkları
        c = {k: hsv(0.5 + 0.22 * math.sin(k // 8 * 0.4 + t * 0.7), 1,
                    0.55 + 0.45 * math.sin(k // 8 * 0.7 + k % 8 * 0.5 - t)) for k in ALL}
    elif name == "okyanus":
        c = {k: hsv(0.55 + 0.08 * math.sin(k // 8 * 0.5 + k % 8 + t * 1.5)) for k in ALL}
    elif name == "lav":
        c = {k: hsv(0.05 + 0.05 * math.sin(k // 8 * 0.9 + t), 1,
                    0.6 + 0.4 * math.sin(k % 8 * 1.3 + k // 8 * 0.6 - t * 1.7)) for k in ALL}
    elif name == "synthwave":  # sese göre: seviye yükseldikçe parlar, bas renkleri iter
        bass = sum(levels[:3]) / 3
        c = {}
        for k in ALL:
            col, r = k // 8, k % 8
            power = max(0, min(1, levels[col] * 5 - (5 - r)))  # alttan yukarı dolar
            c[k] = hsv(0.7 + 0.2 * math.sin(col * 0.35 - t) + bass * 0.12, 1 - 0.3 * bass, 0.15 + 0.85 * power)
    elif name == "plazma":
        c = {k: hsv((math.sin(k // 8 * 0.5 + t) + math.sin(k % 8 * 0.9 - t * 1.3)
                     + math.sin((k // 8 + k % 8) * 0.4 + t * 0.7)) / 6 + t * 0.03) for k in ALL}
    elif name == "tarayici":  # sağa sola gidip gelen kırmızı ışın
        x = 7.5 + 7.5 * math.sin(t * 2.5)
        c = {k: (int(255 * max(0, 1 - abs(k // 8 - x) / 3)), 0, 0) for k in ALL}
    elif name == "dalga":  # ortadan yayılan halkalar
        c = {k: hsv(0.62, 0.8, max(0, math.sin(math.hypot(k // 8 - 8, (k % 8 - 3) * 2) - t * 5)) ** 3)
             for k in ALL}
    elif name == "meteor":
        c = {k: hsv(0.08 + (k % 8) * 0.12, 0.9, max(0, 1 - ((t * 12 - k // 8 - (k % 8) * 7) % 24) / 6))
             for k in ALL}
    elif name == "kalp":  # çift atışlı nabız
        p = t % 1.2
        v = max(0.08, 1 - abs(p - 0.1) * 8, 0.8 - abs(p - 0.4) * 8)
        c = {k: hsv(0.97, 0.95, v) for k in ALL}
    elif name == "tokyo":  # neon tabelalar: pembe, mor, turkuaz bantlar
        pal = [(255, 0, 120), (130, 0, 255), (0, 230, 255)]
        c = {k: pal[int(k // 8 / 3 + k % 8 / 2 - t * 1.5) % 3] for k in ALL}
    elif name == "sakura":
        c = {k: hsv(0.92 + 0.03 * math.sin(k), 0.45 + 0.4 * (0.5 + 0.5 * math.sin(t * 1.5 + k * 1.7)))
             for k in ALL}
    elif name == "galaksi":
        c = {k: (255, 255, 255) if (k * 29 + int(t * 4) * 7) % 53 == 0
             else hsv(0.72 + 0.1 * math.sin(k // 8 * 0.4 + t * 0.6), 1, 0.45) for k in ALL}
    elif name == "toksik":  # fokurdayan asit yeşili
        c = {k: hsv(0.25 + 0.06 * math.sin(k), 1, 0.15 + 0.85 * max(0, math.sin(t * 3 + k * 2.3)) ** 2)
             for k in ALL}
    elif name == "buzates":  # soldan buz, sağdan ateş, ortada çarpışma
        mid = 8 + 2.5 * math.sin(t * 1.5)
        c = {k: (0, 140, 255) if k // 8 < mid else (255, 60, 0) for k in ALL}
    elif name == "saat":  # SS:DD, 3x5 rakamlar
        now = time.strftime("%H%M")
        c = {k: (0, 0, 0) for k in ALL}
        for digit, start, color in zip(now, (0, 4, 8, 12), [(255, 90, 160)] * 2 + [(80, 190, 255)] * 2):
            bits = DIGITS[int(digit)]
            for i in range(15):
                if bits[i] == "1":
                    c[(start + i % 3) * 8 + i // 3 + 1] = color
        if int(time.time()) % 2:  # iki nokta saniyede bir yanıp söner
            c[7 * 8 + 2] = c[7 * 8 + 4] = (255, 255, 255)
    elif name == "yagmur":
        c = {}
        for k in ALL:
            col, r = k // 8, k % 8
            d = (t * 9 + col * 5.3 - r) % (7 + col % 3)
            c[k] = (int(60 * max(0, 1 - d / 2)), int(160 * max(0, 1 - d / 3)), int(255 * max(0, 1 - d / 3)))
    elif name == "havaifisek":
        n, p = divmod(t * 1.4, 1.5)
        rnd = random.Random(int(n))
        cx, cy, color = rnd.randrange(2, 13), rnd.randrange(2, 5), hsv(rnd.random())
        c = {}
        for k in ALL:
            dist = math.hypot(k // 8 - cx, (k % 8 - cy) * 1.5)
            v = max(0, 1 - abs(dist - p * 6)) * max(0, 1 - p / 1.5)
            c[k] = tuple(int(x * v) for x in color)
    elif name == "lavlambasi":  # yavaşça süzülen iki baloncuk
        a1, a2 = 7 + 6 * math.sin(t * 0.8), 7 + 6 * math.sin(t * 0.55 + 2)
        c = {}
        for k in ALL:
            x, y = k // 8, k % 8 * 1.6
            b1 = max(0, 1 - math.hypot(x - a1, y - 4.8 - 3 * math.sin(t)) / 5)
            b2 = max(0, 1 - math.hypot(x - a2, y - 4.8 + 3 * math.sin(t * 1.3)) / 5)
            c[k] = (int(60 + 195 * b1), int(100 * b2), int(80 + 150 * b2))
    elif name == "mum":  # sıcak, hafif titreyen mum ışığı
        c = {k: hsv(0.07, 0.95, 0.55 + 0.12 * math.sin(t * 11 + k) * math.sin(t * 7.3)
                    + 0.15 * (k % 8) / 5) for k in ALL}
    elif name == "neondalga":
        c = {}
        for k in ALL:
            x, y = k // 8, k % 8
            d = abs(y - 3 - 2 * math.sin(x * 0.5 - t * 3))
            c[k] = hsv(0.5 + 0.35 * x / 14, 1, max(0.08, 1 - d * 0.6))
    elif name == "baloncuk":  # yukarı süzülen baloncuklar
        c = {}
        for k in ALL:
            x, y = k // 8, k % 8
            d = (t * (2 + x % 3) + x * 4.7 + y) % 9
            c[k] = (150, 240, 255) if d < 1 else (0, 40 + 20 * y, 150)
    elif name == "seftali":
        c = {k: hsv(0.02 + 0.06 * (0.5 + 0.5 * math.sin(k // 8 * 0.35 + k % 8 * 0.3 - t)), 0.75) for k in ALL}
    elif name == "nane":
        c = {k: hsv(0.38 + 0.07 * math.sin(k // 8 * 0.6 + t * 0.8), 0.8,
                    0.65 + 0.35 * math.sin(k % 8 + k // 8 * 0.4 - t)) for k in ALL}
    elif name == "baykus":  # lacivert gece, altın parıltılar
        c = {k: (255, 180, 30) if (k * 31 + int(t * 2.5) * 13) % 29 == 0 else (0, 0, 0) for k in ALL}
    elif name == "tropik":
        pal = [(0, 220, 90), (255, 200, 0), (255, 50, 30), (0, 120, 255)]
        c = {k: pal[int((k // 8 + k % 8) / 3 - t * 1.5) % 4] for k in ALL}
    elif name == "askim":  # ortada atan kırmızı kalp
        heart = (".#.#.", "#####", "#####", ".###.", "..#..")
        v = 0.7 + 0.3 * math.sin(t * 6)
        c = {}
        for k in ALL:
            x, y = k // 8 - 5, k % 8 - 1
            on = 0 <= x < 5 and 0 <= y < 5 and heart[y][x] == "#"
            c[k] = (int(255 * v), 0, int(40 * v)) if on else (0, 0, 0)
    elif name == "amber":  # gece temaları: mavi kanal sıfır
        c = {k: (255, 110, 0) for k in ALL}
    elif name == "kizil":
        c = {k: (int(160 + 40 * math.sin(t * 0.6)), 0, 0) for k in ALL}
    elif name == "somine":
        c = {k: (200, int(max(0, (k % 8 - 1) * 14 + 18 * math.sin(t * 3 + k))), 0) for k in ALL}
    elif name == "odak":  # loş turuncu zemin, WASD ve oklar belirgin
        c = {k: (90, 30, 0) for k in ALL}
        c.update({k: (255, 140, 0) for k in [W, A, S, D, ESC] + ARROWS})
    elif name == "spektrum":  # ortadan iki yana aynalı gökkuşağı
        c = {}
        for k in ALL:
            d, r = abs(k // 8 - 7), k % 8
            c[k] = hsv(d / 9) if levels[min(15, d * 2)] * 5 > 5 - r + 0.2 else (0, 0, 0)
    elif name == "sesates":  # alevin boyu sese göre
        c = {}
        for k in ALL:
            col, r = k // 8, k % 8
            h = levels[col] * 5 + 0.4 * math.sin(t * 20 + col * 2)
            c[k] = hsv((r - 1) * -0.03 + 0.13) if 5 - r < h else (0, 0, 0)
    elif name == "bas":  # bas vurunca tüm klavye patlar
        v = max(levels[:3]) ** 2
        c = {k: hsv(t * 0.15, 1, v) for k in ALL}
    elif name == "seshalka":  # ses yükseldikçe ortadan büyüyen halka
        size = sum(levels) / 16 * 18
        c = {}
        for k in ALL:
            d = math.hypot(k // 8 - 7, (k % 8 - 3) * 2)
            c[k] = hsv(0.55 + d / 25) if d < size else (0, 0, 0)
    elif name in ("barses", "barsarki"):  # sadece üst sıra
        if name == "barses":
            n = min(15, sum(levels) / 16 * 30)
        else:
            if time.time() - song[0] > 1:
                song[:] = [time.time(), progress()]
            n = song[1] * 15
        c = {k: (0, 0, 0) for k in ALL}
        for col in range(15):
            part = max(0, min(1, n - col))
            color = hsv(0.33 - col / 14 * 0.33) if name == "barses" else (180, 140, 255)
            c[col * 8 + 1] = tuple(int(x * part) for x in color)
    elif name == "ozel":  # panelde boyanan tuşlar
        try:
            saved = json.loads((BRIGHT.parent / "ozel.json").read_text())
        except (OSError, ValueError):
            saved = {}
        c = {k: tuple(bytes.fromhex(saved.get(str(k), "000000"))) for k in ALL}
    elif name == "gorsel":  # paneldeki görselleştirici ayarları
        a = ayar.oku()
        n = int(a["ortalama"])
        for i in range(16):
            part = levels[max(0, i - n + 1):i + n]
            smooth[i] = max(min(1, sum(part) / len(part) * a["genlik"]), smooth[i] * a["sonum"])
        c = {}
        for k in ALL:
            col, r = k // 8, k % 8
            if a["stil"] == "cubuk":
                y = a["gyon"]
                if y in ("sag", "sol"):  # yatay çubuklar: her sıra bir frekans bandı
                    x = col if y == "sag" else 14 - col
                    power = 1 if smooth[(5 - r) * 3] * 15 > x + 0.2 else 0
                else:
                    level = 5 - r if y == "yukari" else r - 1
                    power = 1 if smooth[col] * 5 > level + 0.2 else 0
            elif a["stil"] == "bar":
                power = 1 if max(smooth[:3]) * 15 > col else 0
            elif a["stil"] == "ayna":  # ortadan iki yana
                power = 1 if smooth[min(15, abs(col - 7) * 2)] * 5 > 5 - r + 0.2 else 0
            elif a["stil"] == "orta":  # orta sıradan yukarı aşağı
                power = 1 if smooth[col] * 3 > abs(r - 3) + 0.2 else 0
            elif a["stil"] == "tavan":  # yukarıdan sarkan
                power = 1 if smooth[col] * 5 > r - 1 + 0.2 else 0
            elif a["stil"] == "nokta":  # sadece tepe noktaları
                power = 1 if smooth[col] > 0.08 and r == 5 - min(4, int(smooth[col] * 5)) else 0
            elif a["stil"] == "halka":
                d = math.hypot(col - 7, (r - 3) * 2)
                power = 1 if abs(d - max(smooth[:4]) * 8) < 1.2 and max(smooth[:4]) > 0.05 else 0
            elif a["stil"] == "yanlar":
                power = 1 if min(col, 14 - col) < smooth[r * 2] * 8 else 0
            elif a["stil"] == "dolgu":
                power = 1 if sum(smooth) / 16 * 12 > 5 - r + 0.2 else 0
            elif a["stil"] == "parilti":
                power = 1 if random.random() < smooth[col] * 0.35 else 0
            else:  # tek renk: bas gücü
                power = max(smooth[:3])
            fg = ayar.palet(a["on"], col / 14, a)
            bg = ayar.palet(a["arka"], col / 14, a)
            c[k] = tuple(int(f * power + b * a["arka_isik"] * (1 - power)) for f, b in zip(fg, bg))
    elif name == "yildiz":  # lacivertte parlayan yıldızlar
        c = {k: (255, 255, 255) if (k * 37 + int(t * 3) * 11) % 41 == 0 else (0, 0, 0) for k in ALL}
    elif name == "kapat":
        c = {k: (0, 0, 0) for k in ALL}
    return c


THEMES = ("oyun", "gokkusagi", "ates", "buz", "cyber", "gunbatimi", "matrix", "nefes", "yildiz",
          "aurora", "okyanus", "lav", "synthwave", "catppuccin", "dracula", "nord", "gruvbox", "plazma", "tarayici", "dalga", "meteor", "kalp", "tokyo", "sakura", "galaksi", "toksik", "buzates", "pacman", "yilan", "ekolayzir", "simsek", "kar", "saat", "yagmur", "havaifisek", "lavlambasi", "mum", "neondalga", "baloncuk", "seftali", "nane", "baykus", "tropik", "askim", "amber", "kizil", "somine", "odak", "spektrum", "sesates", "bas", "seshalka", "barses", "barsarki", "ozel", "gorsel", "kapat")
name = sys.argv[1] if len(sys.argv) == 2 else ""
if name not in THEMES:
    sys.exit(__doc__)
fd = os.open(a.discover(), os.O_RDWR | os.O_NONBLOCK)
clock, last = time.time() * SPEED, time.time()
try:
    if name in ("ekolayzir", "synthwave", "spektrum", "sesates", "bas", "seshalka", "barses", "gorsel"):
        listen()
    while True:
        level = brightness()
        now = time.time()
        clock += (now - last) * SPEED * ayar.oku()["hiz"]
        last = now
        colors = theme(name, clock)
        if name not in ("amber", "kizil", "somine", "odak", "mum", "ozel", "gorsel"):  # pastel mavi ekler
            colors = pastel(colors)
        if SLEEPING.exists():
            level = 0
        colors = ayar.uygula(colors, boyama=name not in ("gorsel", "ozel", "saat"), ad=name)
        try:
            paint(fd, {k: tuple(int(x * level) for x in v) for k, v in colors.items()})
        except OSError:  # alıcı çıkarıldıysa geri gelmesini bekle
            time.sleep(2)
            try:
                os.close(fd)
                fd = os.open(a.discover(), os.O_RDWR | os.O_NONBLOCK)
            except (OSError, SystemExit):
                pass
        time.sleep(0.02 if name in ("ekolayzir", "synthwave", "spektrum", "sesates", "bas", "seshalka", "barses", "gorsel") else 0.08 if name in ("gokkusagi", "matrix", "nefes", "yildiz", "aurora", "okyanus", "lav", "synthwave", "plazma", "tarayici", "dalga", "meteor", "kalp", "tokyo", "sakura", "galaksi", "toksik", "buzates", "ates", "yagmur", "havaifisek", "lavlambasi", "mum", "neondalga", "baloncuk", "seftali", "nane", "baykus", "tropik", "askim", "pacman", "yilan", "ekolayzir", "simsek", "kar") else 0.5)
except KeyboardInterrupt:
    pass
finally:
    os.close(fd)
