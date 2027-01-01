#!/usr/bin/env python3
"""Ekranı klavye ızgarasına yansıtır: her tuş ekranda kendine denk gelen bölgenin rengini alır.
Tek monitör seçmek için: python3 ambient_omni.py -o DP-1"""
import colorsys, os, re, subprocess, sys, time
from pathlib import Path
import ayar

COLS = 16              # LED sütunu sayısı (diğer script'ler de kullanıyor)
W, H = 15, 5           # klavyedeki görünen ızgara
BOOST = 1.5            # doygunluk
GAMMA = 1.8            # büyüt = daha canlı, daha az beyazımsı
SMOOTH = 0.9           # 1 = anında değişir, küçült = yumuşar


def discover():
    for n in Path("/sys/class/hidraw").glob("hidraw*"):
        d = n / "device"
        if "00000B05:00001ACE" in (d / "uevent").read_text() and \
                bytes.fromhex("0602ff") in (d / "report_descriptor").read_bytes():
            return f"/dev/{n.name}"
    sys.exit("Omni alıcı bulunamadı")


def grid(args):
    data = subprocess.run(["grim", *args, "-s", "0.05", "-t", "ppm", "-"],
                          capture_output=True, check=True).stdout
    header = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", data)
    width, height = int(header[1]), int(header[2])
    px = data[header.end():]
    cells = {}
    for col in range(W):
        for row in range(H):
            total, acc = 0, [0, 0, 0]
            for y in range(row * height // H, (row + 1) * height // H, 2):
                for x in range(col * width // W, (col + 1) * width // W, 2):
                    i = (y * width + x) * 3
                    p = px[i:i + 3]
                    weight = 1 + (max(p) - min(p)) ** 2 // 256  # renkli pikseller ağır bassın
                    total += weight
                    for j in range(3):
                        acc[j] += p[j] * weight
            h, s, v = colorsys.rgb_to_hsv(*(a / total / 255 for a in acc))
            rgb = colorsys.hsv_to_rgb(h, min(1, s * BOOST), v)
            peak = max(rgb) or 1
            cells[col * 8 + row + 1] = [255 * (c / peak) ** GAMMA * peak for c in rgb]
    return cells


def send(fd, colors):
    colors = {**colors, **{k - 1: v for k, v in colors.items() if k % 8 == 1}}  # üst şerit
    leds = [(led, *(round(c) for c in rgb)) for led, rgb in colors.items()]
    for i in range(0, len(leds), 14):
        batch = leds[i:i + 14]
        payload = bytes([0xC0, 0x81, len(batch), 0]) + bytes(x for led in batch for x in led)
        os.write(fd, b"\x02" + payload.ljust(63, b"\0"))
        time.sleep(0.002)
    try:
        while os.read(fd, 64):
            pass
    except BlockingIOError:
        pass


def main():
    fd = os.open(discover(), os.O_RDWR | os.O_NONBLOCK)
    here = Path(__file__).resolve().parent
    current = {}
    try:
        while True:
            try:
                for led, rgb in grid(sys.argv[1:]).items():
                    old = current.get(led, rgb)
                    # büyük değişimde anında geç, küçük titremeyi yumuşat
                    k = 1.0 if max(abs(n - o) for o, n in zip(old, rgb)) > 60 else 0.35
                    current[led] = [o + (n - o) * k for o, n in zip(old, rgb)]
                try:
                    level = int((here / "parlaklik").read_text()) / 100
                except (OSError, ValueError):
                    level = 1
                if (here / "uykuda").exists():
                    level = 0
                send(fd, {led: [c * level for c in v] for led, v in ayar.uygula(current).items()})
                time.sleep(0.005)
            except (OSError, subprocess.CalledProcessError):  # ekran kilidi, dongle vb.
                time.sleep(2)
                try:
                    os.close(fd)
                    fd = os.open(discover(), os.O_RDWR | os.O_NONBLOCK)
                except (OSError, SystemExit):
                    pass
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
