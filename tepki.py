#!/usr/bin/env python3
"""Tuşa tepki veren temalar: python3 tepki.py iz|halka|isi  (python-evdev gerekir)"""
import colorsys, math, os, random, select, sys, time
from pathlib import Path
import evdev
from evdev import ecodes as e
import ambient_omni as a
import ayar
from tuslar import ALL, paint

ROWS = ["ESC 1 2 3 4 5 6 7 8 9 0 MINUS EQUAL BACKSPACE INSERT",
        "TAB Q W E R T Y U I O P LEFTBRACE RIGHTBRACE BACKSLASH DELETE",
        "CAPSLOCK A S D F G H J K L SEMICOLON APOSTROPHE BACKSLASH ENTER PAGEUP",
        "LEFTSHIFT 102ND Z X C V B N M COMMA DOT SLASH RIGHTSHIFT UP PAGEDOWN",
        "LEFTCTRL LEFTMETA LEFTALT - - - SPACE - - - RIGHTALT FN LEFT DOWN RIGHT"]
KEYS = {e.ecodes["KEY_" + n]: col * 8 + row
        for row, line in enumerate(ROWS, 1) for col, n in enumerate(line.split()) if n != "-"}
DIR = Path(__file__).resolve().parent
mode = sys.argv[1] if len(sys.argv) > 1 else "iz"

devs = []
for path in evdev.list_devices():
    d = evdev.InputDevice(path)
    if (d.info.vendor, d.info.product) == (0x0B05, 0x1ACE) and e.KEY_A in d.capabilities().get(e.EV_KEY, []):
        devs.append(d)
if not devs:
    sys.exit("Klavye girişi okunamıyor: input udev kuralını kontrol et")

fd = os.open(a.discover(), os.O_RDWR | os.O_NONBLOCK)
seq, count = [], 0  # son basılan tuşlar (sırayla)
hits, heat = [], {}  # sadece bellekte, hiçbir yere yazılmaz


def rgb(h, v, s=0.8):
    return tuple(int(x * 255) for x in colorsys.hsv_to_rgb(h % 1, s, v))


try:
    while True:
        for d in select.select(devs, [], [], 0.03)[0]:
            for ev in d.read():
                if ev.type == e.EV_KEY and ev.value == 1 and ev.code in KEYS:
                    led = KEYS[ev.code]
                    hits.append((led, time.time()))
                    count += 1
                    seq = (seq + [(led, time.time(), count)])[-12:]
                    heat[led] = min(1, heat.get(led, 0) + 0.15)
        now = time.time()
        hits = [h for h in hits if now - h[1] < 1.2]
        colors = {k: (0, 0, 0) for k in ALL}
        if mode == "iz":  # basılan tuş parlayıp söner
            for led, t in hits:
                colors[led] = rgb(led / 120, 1 - (now - t) / 1.2)
        elif mode == "halka":  # tuştan yayılan dalga
            for k in ALL:
                v = max([0] + [(1 - abs(math.hypot(k // 8 - l // 8, (k % 8 - l % 8) * 1.3) - (now - t) * 14))
                               * (1 - (now - t) / 1.2) for l, t in hits])
                if v > 0:
                    colors[k] = rgb(0.55 + k // 8 / 40, v)
        elif mode == "lazer":  # satır boyunca iki yana ışın
            for k in ALL:
                v = max([0] + [1 - abs(abs(k // 8 - l // 8) - (now - t) * 18) / 2
                               for l, t in hits if l % 8 == k % 8])
                if v > 0:
                    colors[k] = rgb(0.95, v, 1)
        elif mode == "arti":  # basılan tuşun satırı ve sütunu yanar
            for l, t in hits:
                for k in ALL:
                    if k // 8 == l // 8 or k % 8 == l % 8:
                        colors[k] = rgb(l / 90, max(0, 1 - (now - t) * 1.6))
        elif mode == "konfeti":  # her basışta rastgele tuşlar parlar
            for l, t in hits:
                rnd = random.Random(t)
                for k in rnd.sample(ALL, 14):
                    colors[k] = rgb(rnd.random(), max(0, 1 - (now - t) / 1.2))
        elif mode == "ters":  # her yer yanık, basılan tuş söner
            colors = {k: rgb(0.72, 0.8, 0.6) for k in ALL}
            for l, t in hits:
                colors[l] = rgb(0.72, 0.8 * min(1, (now - t) / 1.2), 0.6)
        elif mode == "hiz":  # yazma hızı: mavi sakin, kırmızı coşmuş
            speed = min(1, len(hits) / 9)
            colors = {k: rgb(0.6 * (1 - speed), 0.25 + 0.75 * speed, 1) for k in ALL}
        elif mode == "sira":  # son 12 tuş yanık kalır, eskiler söner
            for i, (l, t, n) in enumerate(seq):
                colors[l] = rgb(0.5 + n / 30, (i + 13 - len(seq)) / 12, 1)
        elif mode == "boya":  # her basışta sıradaki renk, 6 sn kalır
            for l, t, n in seq:
                if now - t < 6:
                    colors[l] = rgb(n * 0.09, min(1, (6 - (now - t)) / 2), 1)
        elif mode == "yol":  # basış sırasına göre tuştan tuşa ışık koşar
            for (l1, _, _), (l2, t, n) in zip(seq, seq[1:]):
                x1, y1, x2, y2 = l1 // 8, l1 % 8, l2 // 8, l2 % 8
                steps = max(abs(x2 - x1), abs(y2 - y1), 1)
                for i in range(steps + 1):
                    age = now - t - 0.25 * i / steps
                    if 0 <= age < 0.8:
                        k = round(x1 + (x2 - x1) * i / steps) * 8 + round(y1 + (y2 - y1) * i / steps)
                        colors[k] = rgb(n * 0.07, 1 - age / 0.8, 1)
        else:  # ısı haritası: çok kullanılan tuş kızarır
            for led, h in heat.items():
                colors[led] = rgb(0.65 * (1 - h), min(1, h * 3), 1)
                heat[led] = h * 0.998
        try:
            level = int((DIR / "parlaklik").read_text()) / 100
        except (OSError, ValueError):
            level = 1
        if (DIR / "uykuda").exists():
            level = 0
        paint(fd, {k: tuple(int(x * level) for x in v) for k, v in ayar.uygula(colors).items()})
except KeyboardInterrupt:
    pass
finally:
    os.close(fd)
