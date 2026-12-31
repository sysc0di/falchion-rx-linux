#!/usr/bin/env python3
"""Falchion ayar paneli (GTK3)."""
import json, re, subprocess
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk
import ayar

DIR = Path(__file__).resolve().parent
menu = (DIR / "menu.sh").read_text()
ids = re.search(r"ids=\((.*?)\)", menu)[1].split()
names = re.findall(r'"([^"]*)"', re.search(r"names=\((.*?)\)\n", menu)[1])
AD = dict(zip(ids, names))
AD.update(re.findall(r'ad\[(\w+)\]="\S+\s+([^"]+)"', menu))
GRUP = [g.split() for g in re.findall(r'"([a-z ]+)"', re.search(r"grup=\((.*?)\)\n\n", menu, re.S)[1])]
KAT = ["Tepkili", "Gece", "Ses ve Ekran", "Hareketli", "Sakin"]

CSS = b"""
window, stack, scrolledwindow, viewport, flowbox { background: #1e1e2e; color: #cdd6f4; }
button { background: #313244; color: #cdd6f4; border: none; box-shadow: none; text-shadow: none;
         border-radius: 12px; padding: 12px; }
button:hover, button:checked { background: #b4befe; color: #11111b; }
scale highlight { background: #b4befe; }
stackswitcher { background: #181825; border-radius: 99px; padding: 5px; }
stackswitcher button { background: transparent; border-radius: 99px; padding: 8px 16px; margin: 0 2px; }
stackswitcher button:hover { background: #313244; color: #cdd6f4; }
stackswitcher button:checked { background: #b4befe; color: #11111b; font-weight: bold; }
.tus { padding: 10px 2px; border-radius: 8px; }
"""


def run(*args):
    subprocess.Popen(["bash", str(DIR / "menu.sh"), *args])


def kaydirici(box, ad, lo, hi, step, value, changed):
    row = Gtk.Box(spacing=12)
    label = Gtk.Label(label=ad, xalign=0)
    label.set_size_request(100, -1)
    s = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, lo, hi, step)
    s.set_value(value)
    s.connect("value-changed", lambda w: changed(w.get_value()))
    row.pack_start(label, False, False, 0)
    row.pack_start(s, True, True, 0)
    box.pack_start(row, False, False, 0)
    return s


def kaydet(key, value):
    ayar.FILE.write_text(json.dumps({**ayar.oku(), key: round(value, 2)}))


GLib.set_prgname("falchion-panel")
css = Gtk.CssProvider()
css.load_from_data(CSS)
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, 600)

win = Gtk.Window(title="Falchion RX")
win.set_default_size(720, 620)
win.connect("destroy", Gtk.main_quit)
box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=18)
win.add(box)

stack = Gtk.Stack()
tabs = Gtk.StackSwitcher(stack=stack, halign=Gtk.Align.CENTER)
for title, group in zip(KAT, GRUP):
    flow = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=4,
                       min_children_per_line=3, homogeneous=True, valign=Gtk.Align.START,
                       row_spacing=8, column_spacing=8)
    for i in group:
        b = Gtk.Button(label=AD.get(i, i))
        b.connect("clicked", lambda _, t=i: run("tema", t))
        flow.add(b)
    scroll = Gtk.ScrolledWindow()
    scroll.add(flow)
    stack.add_titled(scroll, title, title)
tabs.get_style_context().remove_class("linked")

# --- Özel sekmesi: renk seç, tuşa tıkla ---
OZEL = DIR / "ozel.json"
SATIR = [  # (etiket, genişlik: çeyrek tuş)
    "Esc:4 1:4 2:4 3:4 4:4 5:4 6:4 7:4 8:4 9:4 0:4 -:4 =:4 ⌫:8 Ins:4",
    "Tab:6 Q:4 W:4 E:4 R:4 T:4 Y:4 U:4 I:4 O:4 P:4 [:4 ]:4 \\:6 Del:4",
    "Caps:7 A:4 S:4 D:4 F:4 G:4 H:4 J:4 K:4 L:4 ;:4 ':4 _ Enter:9 PgUp:4",
    "Shift:9 _ Z:4 X:4 C:4 V:4 B:4 N:4 M:4 ,:4 .:4 /:4 Shift:7 ↑:4 PgDn:4",
    "Ctrl:5 Win:5 Alt:5 _ _ _ Boşluk:25 _ _ _ AltGr:6 Fn:6 ←:4 ↓:4 →:4",
]
try:
    ozel = json.loads(OZEL.read_text())
except (OSError, ValueError):
    ozel = {}
keys = {}

page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_top=8)
tools = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER)
picker = Gtk.ColorButton()
picker.set_rgba(Gdk.RGBA(0.7, 0.75, 1, 1))
picker.set_size_request(90, -1)


def goster(led):
    color = ozel.get(str(led), "313244")
    r, g, b = bytes.fromhex(color)
    fg = "11111b" if r * 0.3 + g * 0.6 + b * 0.1 > 110 else "cdd6f4"
    keys[led][1].load_from_data(f"button {{ background: #{color}; color: #{fg}; }}".encode())


def boya(leds, color):
    for led in leds:
        if color:
            ozel[str(led)] = color
        else:
            ozel.pop(str(led), None)
        goster(led)
    OZEL.write_text(json.dumps(ozel))


def secili():
    c = picker.get_rgba()
    return "".join(f"{int(x * 255):02x}" for x in (c.red, c.green, c.blue))


grid = Gtk.Grid(column_homogeneous=True, column_spacing=1, row_spacing=4)
for row, line in enumerate(SATIR):
    x = 0
    for col, item in enumerate(line.split()):
        if item == "_":
            continue
        name, width = item.rsplit(":", 1)
        led = col * 8 + row + 1
        b = Gtk.Button(label=name)
        b.get_style_context().add_class("tus")
        provider = Gtk.CssProvider()
        b.get_style_context().add_provider(provider, 700)
        keys[led] = (b, provider)
        b.connect("clicked", lambda _, k=led: boya([k], secili()))
        grid.attach(b, x, row, int(width), 1)
        x += int(width)
        goster(led)

for label, action in [("Tümünü boya", lambda _: boya(keys, secili())),
                      ("Temizle", lambda _: boya(keys, None)),
                      ("Klavyeye uygula", lambda _: run("tema", "ozel"))]:
    b = Gtk.Button(label=label)
    b.connect("clicked", action)
    tools.pack_start(b, False, False, 0)
tools.pack_start(picker, False, False, 0)
tools.reorder_child(picker, 0)
page.pack_start(tools, False, False, 0)
page.pack_start(grid, False, False, 0)
stack.add_titled(page, "ozel", "Özel")

# --- İnce ayar sekmesi ---
ince = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin_top=8)
v = ayar.oku()
RENK = [("siyah", "Siyah"), ("beyaz", "Beyaz"), ("kirmizi", "Kırmızı"), ("yesil", "Yeşil"), ("mavi", "Mavi"),
        ("mor", "Mor"), ("gokkusagi", "Gökkuşağı"), ("tek", "Renk 1"), ("gecis", "Renk 1 → 2")]


def yaz(key, value):
    ayar.FILE.write_text(json.dumps({**ayar.oku(), key: value}))


def satir(title, widget):
    row = Gtk.Box(spacing=12)
    label = Gtk.Label(label=title, xalign=0)
    label.set_size_request(170, -1)
    row.pack_start(label, False, False, 0)
    row.pack_start(widget, True, True, 0)
    ince.pack_start(row, False, False, 0)


def secim(title, key, options):
    combo = Gtk.ComboBoxText()
    for ident, text in options:
        combo.append(ident, text)
    combo.set_active_id(v[key])
    combo.connect("changed", lambda w: yaz(key, w.get_active_id()))
    satir(title, combo)


secim("Tema renk modu", "mod", [("tema", "Temanın kendi rengi"), ("tek", "Renk 1"), ("gecis", "Renk 1 → 2"),
                                ("gokkusagi", "Gökkuşağı")])
for title, key in [("Renk 1", "renk1"), ("Renk 2", "renk2")]:
    btn = Gtk.ColorButton()
    rgba = Gdk.RGBA()
    rgba.parse("#" + v[key])
    btn.set_rgba(rgba)
    btn.connect("color-set", lambda w, k=key: yaz(k, "".join(
        f"{int(x * 255):02x}" for x in (w.get_rgba().red, w.get_rgba().green, w.get_rgba().blue))))
    satir(title, btn)
flip = Gtk.Switch(active=v["ters"], halign=Gtk.Align.START)
flip.connect("notify::active", lambda w, _: yaz("ters", w.get_active()))
satir("Yönü ters çevir", flip)
secim("Görselleştirici stili", "stil", [("cubuk", "Spektrum çubukları"), ("bar", "Bas çubuğu"), ("tek", "Tek renk")])
secim("Ön plan", "on", RENK)
secim("Arka plan", "arka", RENK)
for title, key, lo, hi, step in [("Arka plan parlaklığı", "arka_isik", 0, 1, 0.05), ("Ses hassasiyeti", "genlik", 0.2, 4, 0.1),
                                 ("Sönme (yumuşaklık)", "sonum", 0, 0.95, 0.05), ("Ortalama", "ortalama", 1, 5, 1)]:
    kaydirici(ince, title, lo, hi, step, v[key], lambda val, k=key: yaz(k, round(val, 2)))
go = Gtk.Button(label="Görselleştiriciyi başlat")
go.connect("clicked", lambda _: run("tema", "gorsel"))
ince.pack_start(go, False, False, 4)
scroller = Gtk.ScrolledWindow()
scroller.add(ince)
stack.add_titled(scroller, "ince", "İnce Ayar")

box.pack_start(tabs, False, False, 0)
box.pack_start(stack, True, True, 0)

a = ayar.oku()
try:
    bright = int((DIR / "parlaklik").read_text())
except (OSError, ValueError):
    bright = 100
sliders = [
    kaydirici(box, "Parlaklık", 5, 100, 1, bright, lambda v: (DIR / "parlaklik").write_text(str(int(v)))),
    kaydirici(box, "Hız", 0.2, 3, 0.1, a["hiz"], lambda v: kaydet("hiz", v)),
    kaydirici(box, "Renk tonu", -180, 180, 5, a["ton"], lambda v: kaydet("ton", v)),
    kaydirici(box, "Doygunluk", 0, 2, 0.05, a["doygunluk"], lambda v: kaydet("doygunluk", v)),
]

bottom = Gtk.Box(spacing=8, homogeneous=True)
for label, action in [("Renk ve hızı sıfırla", lambda _: [s.set_value(v) for s, v in zip(sliders[1:], (1, 0, 1))]),
                      ("Işıkları kapat", lambda _: run("tema", "kapat"))]:
    b = Gtk.Button(label=label)
    b.connect("clicked", action)
    bottom.pack_start(b, True, True, 0)
box.pack_start(bottom, False, False, 0)
win.show_all()
Gtk.main()
