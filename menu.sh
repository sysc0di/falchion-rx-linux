#!/usr/bin/env bash
# rofi klavye menüsü: diğer dosyalarla aynı klasörde dursun
DIR="$(cd "$(dirname "$0")" && pwd)"
ids=(ekran parlaklik uyku kapat amber kizil somine odak oyun pacman yilan ekolayzir ates simsek kar cyber gokkusagi matrix nefes buz gunbatimi yildiz aurora okyanus lav synthwave plazma tarayici dalga meteor kalp catppuccin dracula nord gruvbox tokyo sakura galaksi toksik buzates saat yagmur havaifisek lavlambasi mum neondalga baloncuk seftali nane baykus tropik askim spektrum sesates bas seshalka barses barsarki ozel gorsel)
icons=("" "" "" "" "" "" "" "" "" "󰮯" "󱨊" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "" "✎")
names=("Ekran" "Parlaklık" "Uyku" "Kapat" "Amber" "Kızıl Gece" "Şömine" "Gece Odak" "Oyun" "Pacman" "Yılan" "Ekolayzır" "Ateş" "Şimşek" "Kar" "Cyber" "Gökkuşağı" "Matrix" "Nefes" "Buz" "Gün batımı" "Yıldız" "Aurora" "Okyanus" "Lav" "Synthwave" "Plazma" "Tarayıcı" "Dalga" "Meteor" "Kalp" "Catppuccin" "Dracula" "Nord" "Gruvbox" "Neon Tokyo" "Sakura" "Galaksi" "Toksik" "Buz ve Ateş" "Saat" "Yağmur" "Havai fişek" "Lav lambası" "Mum" "Neon Dalga" "Baloncuk" "Şeftali" "Nane" "Gece Baykuşu" "Tropik" "Aşkım" "Özel")

menu() { rofi -dmenu -i -theme "$DIR/menu.rasi" "$@"; }

idle() {  # $1 = dakika, 0 = sürekli açık
    pkill -f 'swayidle.*uykuda'
    rm -f "$DIR/uykuda"
    [ "$1" -gt 0 ] 2>/dev/null || return 0
    setsid -f swayidle -w timeout $(($1 * 60)) "touch '$DIR/uykuda'" resume "rm -f '$DIR/uykuda'" >/dev/null 2>&1
}

run() {
    pkill -f '(temalar|tuslar|tepki|ambient_omni)\.py'
    sleep 0.2
    if [ "$1" = ekran ]; then
        setsid -f python3 "$DIR/ambient_omni.py" >/dev/null 2>&1
    elif [[ "$1" == @(iz|halka|isi|lazer|arti|konfeti|ters|hiz|sira|boya|yol) ]]; then
        setsid -f python3 "$DIR/tepki.py" "$1" >/dev/null 2>&1
    else
        setsid -f python3 "$DIR/temalar.py" "$1" >/dev/null 2>&1
    fi
}

case $1 in  # panel bu girişleri kullanır
    tema) echo "$2" > "$DIR/son"; run "$2"; exit 0 ;;
    panel) setsid -f python3 "$DIR/panel.py" >/dev/null 2>&1; exit 0 ;;
esac

if [ "$1" = son ]; then  # açılışta son seçimler
    idle "$(cat "$DIR/uyku" 2>/dev/null || echo 0)"
    sec=$(cat "$DIR/son" 2>/dev/null) && run "$sec"
    exit 0
fi

declare -A ad
for n in "${!ids[@]}"; do ad[${ids[n]}]="${icons[n]}   ${names[n]}"; done
ad[spektrum]="≋   Spektrum"; ad[sesates]="♨   Ses Ateşi"; ad[bas]="◉   Bas Patlaması"; ad[seshalka]="◎   Ses Halkası"
ad[barses]="▬   Bar: Ses"; ad[barsarki]="▶   Bar: Şarkı İlerlemesi"
ad[ozel]="✎   Özel"
ad[gorsel]="♬   Görselleştirici"
ad[iz]="✦   İz"; ad[halka]="◎   Halka"; ad[isi]="▲   Isı Haritası"; ad[lazer]="═   Lazer"; ad[arti]="✚   Artı"
ad[konfeti]="✸   Konfeti"; ad[ters]="◐   Ters"; ad[hiz]="»   Hız Göstergesi"
ad[sira]="⋯   Sıralı İz"; ad[boya]="■   Boyama"; ad[yol]="↝   Işık Yolu"

cats=("✦   Tepkili" "☾   Gece" "♫   Ses ve Ekran" "»   Hareketli" "❖   Sakin ve Paletler" "☀   Parlaklık" "⏾   Uyku" "⏻   Kapat" "⚙   Ayar Paneli")
grup=("iz halka isi lazer arti konfeti ters hiz sira boya yol"
      "amber kizil somine odak mum"
      "ekran ekolayzir synthwave spektrum sesates bas seshalka barses barsarki gorsel"
      "pacman yilan ates simsek yagmur kar havaifisek gokkusagi matrix aurora okyanus lav plazma tarayici dalga meteor kalp nefes galaksi toksik buzates tokyo neondalga baloncuk tropik askim yildiz saat baykus lavlambasi"
      "oyun cyber buz gunbatimi sakura seftali nane catppuccin dracula nord gruvbox ozel")

while true; do
    c=$(printf '%s\n' "${cats[@]}" | menu -format i -p "Falchion RX") || exit 0
    case $c in
        5) sec=parlaklik; break ;;
        6) sec=uyku; break ;;
        7) sec=kapat; break ;;
        8) exec "$DIR/menu.sh" panel ;;
    esac
    list=(${grup[c]})
    i=$(for x in "${list[@]}"; do echo "${ad[$x]}"; done | menu -format i -p "${cats[c]}") || continue  # Esc: geri
    sec=${list[i]}
    break
done

case $sec in
parlaklik)
    p=$(printf '%s\n' 100 75 50 25 10 | menu -p "Parlaklık %") || exit 0
    [[ "$p" =~ ^[0-9]+$ ]] && echo "$p" > "$DIR/parlaklik" ;;
uyku)
    u=$(printf '%s\n' "Sürekli açık" "1 dakika" "5 dakika" "10 dakika" "30 dakika" | menu -p "Uyku") || exit 0
    dk=${u%% *}
    [[ "$dk" =~ ^[0-9]+$ ]] || dk=0
    echo "$dk" > "$DIR/uyku"
    idle "$dk" ;;
*)
    echo "$sec" > "$DIR/son"
    run "$sec" ;;
esac
