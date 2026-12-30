#!/usr/bin/env bash
# rofi klavye menüsü: diğer dosyalarla aynı klasörde dursun
DIR="$(cd "$(dirname "$0")" && pwd)"
ids=(ekran oyun pacman yilan ekolayzir ates simsek kar cyber gokkusagi matrix nefes buz gunbatimi yildiz aurora okyanus lav synthwave plazma tarayici dalga meteor kalp catppuccin dracula nord gruvbox tokyo sakura galaksi toksik buzates saat yagmur havaifisek lavlambasi mum parlaklik kapat)
names=("  Ekran" "  Oyun" "󰮯  Pacman" "󱨊  Yılan" "  Ekolayzır" "  Ateş" "  Şimşek" "  Kar" "  Cyber" "  Gökkuşağı" "  Matrix" "  Nefes" "  Buz" "  Gün batımı" "  Yıldız" "  Aurora" "  Okyanus" "  Lav" "  Synthwave" "  Plazma" "  Tarayıcı" "  Dalga" "  Meteor" "  Kalp" "  Catppuccin" "  Dracula" "  Nord" "  Gruvbox" "  Neon Tokyo" "  Sakura" "  Galaksi" "  Toksik" "  Buz ve Ateş" "  Saat" "  Yağmur" "  Havai fişek" "  Lav lambası" "  Mum" "  Parlaklık" "  Kapat")

if [ "$1" = son ]; then  # açılışta son seçimi geri getir
    sec=$(cat "$DIR/son" 2>/dev/null) || exit 0
else
i=$(printf '%s\n' "${names[@]}" |
    rofi -dmenu -i -format i -p "⌨  Falchion" -theme "$DIR/menu.rasi") || exit 0
[[ "$i" =~ ^[0-9]+$ ]] || exit 0
sec=${ids[i]}
    if [ "$sec" = parlaklik ]; then  # çalışan temayı bozmadan ayarlar
        p=$(printf '%s\n' 100 75 50 25 10 | rofi -dmenu -p "Parlaklık %" -theme "$DIR/menu.rasi") || exit 0
        [[ "$p" =~ ^[0-9]+$ ]] && echo "$p" > "$DIR/parlaklik"
        exit 0
    fi
    echo "$sec" > "$DIR/son"
fi

pkill -f '(temalar|tuslar|ambient_omni)\.py'
sleep 0.2
if [ "$sec" = ekran ]; then
    setsid -f python3 "$DIR/ambient_omni.py" >/dev/null 2>&1
else
    setsid -f python3 "$DIR/temalar.py" "$sec" >/dev/null 2>&1
fi
