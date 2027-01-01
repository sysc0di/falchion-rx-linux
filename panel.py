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
IKON = dict(zip(KAT, ""))

CSS = """
* { font-family: "Inter", "Noto Sans", "Symbols Nerd Font"; }
window, stack, scrolledwindow, viewport, flowbox { background: #1e1e2e; color: #cdd6f4; }
button { background: #313244; color: #cdd6f4; border: none; box-shadow: none; text-shadow: none;
         border-radius: 12px; padding: 12px; }
button:hover, button:checked { background: #b4befe; color: #11111b; }
scale highlight { background: #b4befe; }
stackswitcher { background: #181825; border-radius: 99px; padding: 5px; }
stackswitcher button { background: transparent; border-radius: 99px; padding: 8px 12px; margin: 0 2px; }
stackswitcher button:hover { background: #313244; color: #cdd6f4; }
stackswitcher button:checked { background: #b4befe; color: #11111b; font-weight: bold; }
.tus { padding: 10px 2px; border-radius: 8px; }
.ikon { padding: 7px 4px; min-width: 40px; font-size: 16px; }
.nokta { min-width: 24px; min-height: 24px; padding: 0; border-radius: 99px; border: 2px solid transparent; }
.nokta:checked { border: 2px solid #ffffff; }
.kart flowboxchild { padding: 0; }
.kart { background: #181825; border-radius: 16px; padding: 16px 18px; }
.kart box { background: transparent; }
.baslik { color: #b4befe; font-weight: bold; font-size: 13px; }
combobox button { padding: 6px 12px; border-radius: 10px; }
combobox button:hover { background: #45475a; color: #cdd6f4; }
combobox arrow { color: #b4befe; }
menu, menuitem { background: #313244; color: #cdd6f4; }
menuitem:hover { background: #b4befe; color: #11111b; }
scale trough { background: #313244; border: none; border-radius: 99px; min-height: 6px; }
scale highlight { border-radius: 99px; }
scale slider { background: #cdd6f4; border: none; box-shadow: none; border-radius: 99px; min-width: 16px; min-height: 16px; }
switch { background: #313244; border: none; border-radius: 99px; }
switch:checked { background: #b4befe; }
switch slider { background: #cdd6f4; border: none; border-radius: 99px; }
colorbutton button { padding: 4px; }
"""


def run(*args):
    subprocess.Popen(["bash", str(DIR / "menu.sh"), *args])


def kaydirici(box, ad, lo, hi, step, value, changed):
    row = Gtk.Box(spacing=12)
    row.set_margin_top(0)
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
css.load_from_data(CSS.encode())
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, 600)

win = Gtk.Window(title="Falchion RX")
win.set_resizable(False)  # sabit boyut: Hyprland yüzen pencere açar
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
    stack.add_titled(scroll, title, IKON[title] + "  " + title)
tabs.get_style_context().remove_class("linked")

# --- Özel sekmesi: renk seç, tuşa tıkla ---
OZEL = DIR / "ozel.json"
SATIR = [  # (etiket, genişlik: çeyrek tuş)
    'Esc:4 1:4 2:4 3:4 4:4 5:4 6:4 7:4 8:4 9:4 0:4 *:4 -:4 ⌫:8 Ins:4',
    'Tab:6 Q:4 W:4 E:4 R:4 T:4 Y:4 U:4 I:4 O:4 P:4 Ğ:4 Ü:4 ⏎:6 Del:4',
    'Caps:7 A:4 S:4 D:4 F:4 G:4 H:4 J:4 K:4 L:4 Ş:4 İ:4 ,:4 Enter:5 PgUp:4',
    'Shift:5 <>:4 Z:4 X:4 C:4 V:4 B:4 N:4 M:4 Ö:4 Ç:4 .:4 Shift:7 ↑:4 PgDn:4',
    'Ctrl:5 Win:5 Alt:5 _ _ _ Boşluk:25 _ _ _ AltGr:6 Fn:6 ←:4 ↓:4 →:4',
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


grid = Gtk.Grid(column_homogeneous=True, column_spacing=1, row_spacing=4,
                halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER, margin_top=24)
grid.set_size_request(640, -1)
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

for label, tip, action in [("", "Tümünü boya", lambda _: boya(keys, secili())),
                      ("", "Temizle", lambda _: boya(keys, None)),
                      ("", "Klavyeye uygula", lambda _: run("tema", "ozel"))]:
    b = Gtk.Button(label=label, tooltip_text=tip)
    b.connect("clicked", action)
    tools.pack_start(b, False, False, 0)
tools.pack_start(picker, False, False, 0)
tools.reorder_child(picker, 0)
page.pack_start(tools, False, False, 0)
page.pack_start(grid, False, False, 0)
stack.add_titled(page, "ozel", "  Özel")

# --- İnce ayar sekmesi ---
v = ayar.oku()
ince = Gtk.Box(spacing=12, homogeneous=True, margin_top=8)
sutun = [Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12) for _ in range(2)]
for col in sutun:
    ince.pack_start(col, True, True, 0)


def yaz(key, value):
    ayar.FILE.write_text(json.dumps({**ayar.oku(), key: value}))


def kart(title, col):
    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    card.get_style_context().add_class("kart")
    head = Gtk.Label(label=title, xalign=0)
    head.get_style_context().add_class("baslik")
    card.pack_start(head, False, False, 0)
    sutun[col].pack_start(card, False, False, 0)
    return card


def ikonlar(card, key, options, renk=False):
    """(kimlik, ikon, ipucu) listesinden tek seçimli buton ızgarası."""
    flow = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=8 if renk else 6,
                       min_children_per_line=8 if renk else 6, column_spacing=4, row_spacing=4)
    first = None
    for ident, icon, tip in options:
        b = Gtk.RadioButton.new_from_widget(first)
        first = first or b
        b.set_mode(False)
        b.set_label(icon)
        b.set_tooltip_text(tip)
        b.get_style_context().add_class("nokta" if renk else "ikon")
        if renk:
            colors = ayar.GECIS.get(ident) or ["%02x%02x%02x" % ayar.SABIT.get(ident, (80, 80, 100))] * 2
            p = Gtk.CssProvider()
            p.load_from_data(f"button {{ background-image: linear-gradient(135deg, #{colors[0]}, #{colors[1]}); }}".encode())
            b.get_style_context().add_provider(p, 700)
        b.set_active(v[key] == ident)
        b.connect("toggled", lambda w, i=ident: w.get_active() and yaz(key, i))
        flow.add(b)
    card.pack_start(flow, False, False, 0)


TUM = [("sag", "→", "Sağa"), ("sol", "←", "Sola"), ("asagi", "↓", "Aşağı"), ("yukari", "↑", "Yukarı")]
yon_kart = kart("AKIŞ YÖNÜ", 0)
ikonlar(yon_kart, "yon", TUM + [("capraz", "↘", "Çapraz"), ("capraz2", "↗", "Ters çapraz")])
gyon_kart = kart("ÇUBUK YÖNÜ", 0)
ikonlar(gyon_kart, "gyon", TUM)
c = renk_kart = kart("TEMA RENGİ", 0)
ikonlar(c, "mod", [("tema", "\uf53f", "Temanın kendi rengi"), ("tek", "\uf043", "Renk 1"),
                   ("gecis", "\uf042", "Renk 1 → 2"), ("gokkusagi", "\uf1fc", "Gökkuşağı")])
ozel_renk = Gtk.Box(spacing=8)
for key, tip in [("renk1", "Renk 1"), ("renk2", "Renk 2"), ("renk3", "Arka özel renk")]:
    btn = Gtk.ColorButton(tooltip_text=tip)
    rgba = Gdk.RGBA()
    rgba.parse("#" + v[key])
    btn.set_rgba(rgba)
    btn.connect("color-set", lambda w, k=key: yaz(k, "".join(
        f"{int(x * 255):02x}" for x in (w.get_rgba().red, w.get_rgba().green, w.get_rgba().blue))))
    ozel_renk.pack_start(btn, True, True, 0)
c.pack_start(ozel_renk, False, False, 0)

c = kart("SES GÖRSELİ", 1)
ikonlar(c, "stil", [("cubuk", "▮▮", "Spektrum"), ("ayna", "◫", "Aynalı"), ("orta", "↕", "Ortadan açılan"),
                    ("tavan", "▼", "Tavandan sarkan"), ("nokta", "∴", "Tepe noktaları"), ("halka", "◎", "Halka"),
                    ("bar", "▬", "Bas çubuğu"), ("tek", "●", "Tek renk"), ("yanlar", "⇥⇤", "Yanlardan içeri"),
                    ("dolgu", "▤", "Ses dolgusu"), ("parilti", "✦", "Parıltı")])
RENK = [(k, "", k.capitalize()) for k in [*ayar.SABIT, *ayar.GECIS, "gokkusagi", "tek", "gecis"]]
for title, key, extra in [("ÖN PLAN", "on", []), ("ARKA PLAN", "arka", [("arkarenk", "\uf1fc", "Özel renk")])]:
    ikonlar(kart(title, 1), key, RENK + extra, renk=True)
c = kart("SES TEPKİSİ", 0)
for title, key, lo, hi, step in [("\uf185", "arka_isik", 0, 1, 0.05), ("\uf028", "genlik", 0.2, 4, 0.1),
                                 ("\uf017", "sonum", 0, 0.95, 0.05), ("\uf1de", "ortalama", 1, 5, 1)]:
    s = kaydirici(c, title, lo, hi, step, v[key], lambda val, k=key: yaz(k, round(val, 2)))
    s.set_tooltip_text({"arka_isik": "Arka plan parlaklığı", "genlik": "Hassasiyet",
                        "sonum": "Sönme", "ortalama": "Ortalama"}[key])
    s.get_parent().get_children()[0].set_size_request(24, -1)
go = Gtk.Button(label="\uf04b", halign=Gtk.Align.CENTER, tooltip_text="Görselleştiriciyi başlat")
go.get_style_context().add_class("ikon")
go.set_size_request(90, -1)
go.connect("clicked", lambda _: run("tema", "gorsel"))
sutun[0].pack_start(go, False, False, 0)
bilgi = Gtk.Label(margin_top=8)
sayfa = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
sayfa.pack_start(bilgi, False, False, 0)
sayfa.pack_start(ince, False, False, 0)
ses_kartlari = [w for w in sutun[1].get_children()] + [sutun[0].get_children()[-2], go]
for w in ses_kartlari + [yon_kart, gyon_kart, renk_kart]:
    w.show_all()
    w.set_no_show_all(True)


def guncelle():  # sadece seçili temada işe yarayan ayarları göster
    try:
        tema = (DIR / "son").read_text().strip()
    except OSError:
        tema = ""
    gorsel = tema == "gorsel"
    for w in ses_kartlari:
        w.set_visible(gorsel)
    go.set_visible(not gorsel)
    yon_kart.set_visible(tema in ayar.YONLU)
    gyon_kart.set_visible(gorsel and ayar.oku()["stil"] == "cubuk")
    renk_kart.set_visible(bool(tema) and tema not in ("gorsel", "ozel", "saat", "kapat"))
    text = f"Seçili tema: {AD.get(tema, 'yok')}"
    if not gorsel:
        text += "\nSes ayarları için aşağıdaki ▶ ile görselleştiriciyi başlat"
    bilgi.set_text(text)
    return True


guncelle()
GLib.timeout_add(500, guncelle)
scroller = Gtk.ScrolledWindow()
scroller.add(sayfa)
stack.add_titled(scroller, "ince", "\uf1de  İnce Ayar")

box.pack_start(tabs, False, False, 0)
stack.set_size_request(760, 440)
box.pack_start(stack, False, False, 0)

a = ayar.oku()
try:
    bright = int((DIR / "parlaklik").read_text())
except (OSError, ValueError):
    bright = 100
alt = Gtk.Grid(column_spacing=28, row_spacing=4, column_homogeneous=True, halign=Gtk.Align.CENTER)
alt.get_style_context().add_class("kart")
hucre = [Gtk.Box(orientation=Gtk.Orientation.VERTICAL) for _ in range(4)]
for n, h in enumerate(hucre):
    h.set_size_request(330, -1)
    alt.attach(h, n % 2, n // 2, 1, 1)
box.pack_start(alt, False, False, 0)
sliders = [
    kaydirici(hucre[0], "Parlaklık", 5, 100, 1, bright, lambda v: (DIR / "parlaklik").write_text(str(int(v)))),
    kaydirici(hucre[1], "Hız", 0.2, 3, 0.1, a["hiz"], lambda v: kaydet("hiz", v)),
    kaydirici(hucre[2], "Renk tonu", -180, 180, 5, a["ton"], lambda v: kaydet("ton", v)),
    kaydirici(hucre[3], "Doygunluk", 0, 2, 0.05, a["doygunluk"], lambda v: kaydet("doygunluk", v)),
]

bottom = Gtk.Box(spacing=8, homogeneous=True, halign=Gtk.Align.CENTER)
for label, tip, action in [("", "Renk ve hızı sıfırla", lambda _: [s.set_value(v) for s, v in zip(sliders[1:], (1, 0, 1))]),
                      ("", "Işıkları kapat", lambda _: run("tema", "kapat"))]:
    b = Gtk.Button(label=label, tooltip_text=tip)
    b.connect("clicked", action)
    b.set_size_request(90, -1)
    bottom.pack_start(b, False, False, 0)
box.pack_start(bottom, False, False, 0)
win.show_all()
Gtk.main()
