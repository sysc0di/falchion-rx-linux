#!/usr/bin/env python3
"""Tuşlara tek tek renk ata (Omni alıcı). ambient_omni.py ile aynı klasörde dursun.

  python3 tuslar.py bul                     LED'leri tek tek yakar, hangi tuş olduğunu öğrenir
  python3 tuslar.py w=ff0000 a=00ff00       verilen tuşları boyar
  python3 tuslar.py hepsi=000040 esc=ff0000 önce hepsi, sonra tek tek
"""
import json, os, sys, time
from pathlib import Path
import ambient_omni as a

MAP = Path(__file__).resolve().parent / "tus_haritasi.json"
ALL = [c * 8 + r for c in range(a.COLS) for r in range(6)]


def paint(fd, colors, serit=True):
    if serit:  # üst şerit (0. sıra) altındaki tuşun rengini alır
        colors = {**colors, **{c * 8: colors.get(c * 8 + 1, (0, 0, 0)) for c in range(a.COLS)}}
    leds = [(led, *colors.get(led, (0, 0, 0))) for led in ALL]
    for i in range(0, len(leds), 14):
        batch = leds[i:i + 14]
        payload = bytes([0xC0, 0x81, len(batch), 0]) + bytes(x for l in batch for x in l)
        os.write(fd, b"\x02" + payload.ljust(63, b"\0"))
        time.sleep(0.003)
    try:
        while os.read(fd, 64):
            pass
    except BlockingIOError:
        pass


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    keys = json.loads(MAP.read_text()) if MAP.exists() else {}
    fd = os.open(a.discover(), os.O_RDWR | os.O_NONBLOCK)
    try:
        if args == ["bul"]:
            print("Yanan tuşun adını yaz + Enter. Yanan yoksa boş Enter. Çıkmak için q.")
            for led in ALL:
                paint(fd, {led: (255, 255, 255)}, serit=False)
                name = input(f"LED {led}: ").strip().lower()
                if name == "q":
                    break
                if name:
                    keys[name] = led
                    MAP.write_text(json.dumps(keys))
            return
        colors = {}
        for arg in args:
            name, _, hexa = arg.lower().partition("=")
            if name != "hepsi" and name not in keys:
                sys.exit(f"'{name}' haritada yok. Önce: python3 tuslar.py bul")
            rgb = tuple(bytes.fromhex(hexa))
            if len(rgb) != 3:
                sys.exit(f"Renk 6 haneli olmalı: {arg}")
            for led in (ALL if name == "hepsi" else [keys[name]]):
                colors[led] = rgb
        while True:  # klavye uyuyup uyanırsa renkler geri gelsin
            paint(fd, colors)
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
