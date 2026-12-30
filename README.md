# falchion-rx-linux

ASUS ROG Falchion RX Low Profile (%65) için Linux'ta RGB kontrolü. Armoury Crate gerekmez.
ROG Omni alıcı (`0b05:1ace`) üzerinden kablosuz çalışır. Hyprland (Wayland) üzerinde geliştirildi.

> Resmi bir ASUS projesi değildir. Kendi sorumluluğunuzda kullanın.

## Özellikler
- Hazır ve animasyonlu temalar, sese tepki veren modlar (`cava`)
- Ekran yansıtma (`grim`)
- Tuş tuş renk atama
- `rofi` menüsü

## Kurulum (Arch)
```sh
sudo pacman -S python grim cava rofi ttf-nerd-fonts-symbols
sudo cp 70-rog-omni.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger
```
Alıcıyı çıkarıp takın, sonra `./menu.sh`.

## Kullanım
```sh
python3 temalar.py oyun
python3 ambient_omni.py
python3 tuslar.py bul
python3 tuslar.py hepsi=000040 esc=ff0000
```

## Teşekkürler
- [falchion-light](https://github.com/ChipGillespie/falchion-light): kablolu modda ilk iletişim
- [rogdriver](https://github.com/rahulrajaram/rogdriver): doğrudan LED paket formatı
- [OpenRGB](https://gitlab.com/CalcProgrammer1/OpenRGB): tuş numaraları
