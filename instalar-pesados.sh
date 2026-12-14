#!/usr/bin/env bash
# Emuladores pesados, para um PC Linux com placa de video forte.
# Nao rode isto no Codespaces esperando jogar: la nao tem GPU.
# PS3 ficou fora do projeto, como o Gustavo pediu.
set -u

echo "Este script e para um PC com GPU forte, nao para o Codespaces."
echo "Ele instala, via Flatpak quando der:"
echo "  - PCSX2   (PlayStation 2)"
echo "  - Dolphin (GameCube / Wii)"
echo "  - PPSSPP  (PSP)"
echo "  - xemu    (Xbox classico)"
echo "  - Cemu    (Wii U)"
echo "Xbox 360 (Xenia) no Linux ainda e experimental e pede GPU forte:"
echo "baixe a versao Linux em https://xenia.jp e abra com ./abrir-jogo"
echo

if command -v flatpak >/dev/null 2>&1; then
  flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo || true
  for app in net.pcsx2.PCSX2 org.DolphinEmu.dolphin-emu org.ppsspp.PPSSPP app.xemu.xemu info.cemu.Cemu; do
    echo "== Instalando $app =="
    flatpak install -y flathub "$app" || echo "AVISO: nao consegui instalar $app"
  done
else
  echo "Flatpak nao encontrado. Instale o Flatpak primeiro e rode de novo."
fi
