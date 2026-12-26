#!/usr/bin/env bash
# v10.10: o setup padrao e LEVE — so configura, nao baixa centenas de
# pacotes. O Gustavo ficou meia hora na tela preta do UTM SE sem
# porcentagem porque o primeiro boot instalava tudo antes da tela
# bonita. Agora: primeiro boot minimo com porcentagem
# (utm-se/instalar-primeiro-boot.py) e os extras pesados so quando
# ele pedir, ja dentro da tela bonita com porcentagem
# (apps/instalar_opcionais.py). Para o comportamento antigo:
#   ./setup.sh --pesados
set -u
cd "$(dirname "$0")"

if [ "${1:-}" != "--pesados" ]; then
  echo "== Setup leve: so configurando (sem baixar pacotes) =="
  echo "Extras pesados (emuladores, temas, Firefox):"
  echo "  python3 apps/instalar_opcionais.py   # com porcentagem na tela"
  mkdir -p "$HOME/.config/autostart" "$HOME/.config/systemd/user" \
    "$HOME/.config/computador-retro"
  cp -f associacoes/atualizacao-automatica.desktop "$HOME/.config/autostart/" 2>/dev/null || true
  cp -f systemd/computador-retro-atualizacao.service \
        systemd/computador-retro-atualizacao.timer \
        "$HOME/.config/systemd/user/" 2>/dev/null || true
  bash associacoes/instalar-associacoes.sh || true
  mkdir -p jogos/nes jogos/snes jogos/gameboy jogos/gba jogos/n64 jogos/nds \
    jogos/ps1 jogos/ps2 jogos/psp jogos/gamecube-wii jogos/mega-drive \
    jogos/dreamcast jogos/windows jogos/android
  echo "Pronto. A tela bonita ja abre; extras sao opcionais."
  exit 0
fi

echo "== Atualizando a lista de pacotes =="
sudo apt-get update -y || true

# Um por um, para um pacote que nao existe nesta versao nao travar os outros.
PACOTES="
retroarch
libretro-nestopia
libretro-snes9x
libretro-mgba
libretro-mupen64plus-next
libretro-melonds
libretro-pcsx-rearmed
libretro-genesisplusgx
libretro-flycast
libretro-ppsspp
libretro-stella2014
libretro-dosbox-pure
libretro-vice
scummvm
arandr
xfce4-display-settings
earlyoom
zram-tools
xdg-utils
falkon
thunar
mousepad
xfce4-terminal
xfce4-panel
xfce4-settings
plank
locales
fonts-noto
rofi
xfce4-appfinder
xfce4-battery-plugin
xfce4-power-manager
xfce4-datetime-plugin
xfce4-whiskermenu-plugin
xfce4-notifyd
librsvg2-common
dconf-cli
papirus-icon-theme
materia-gtk-theme
python3-pil
python3-pil.imagetk
python3-numpy
scrot
python3-tk
curl
xdotool
wmctrl
x11-utils
cheese
eog
"
for p in $PACOTES; do
  echo "== Instalando $p =="
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "$p" \
    || echo "AVISO: nao consegui instalar $p nesta versao do Linux, seguindo sem ele."
done

chmod +x abrir-jogo abrir-exe instalar-exe.sh abrir-webapp abrir-firefox instalar-firefox.sh instalar-unity.sh instalar-muse-local.sh aplicar-visual-macbook-v9.py gerar-icones-v9.py gerar-cursor-mac.py apps/apps_v9.py apps/configuracoes.py atualizar-sistema.sh ajustar-graficos.sh memoria-otimizada.sh rom-1gb.sh otimizar-desempenho.sh aquecer-cache.sh instalar-pesados.sh aplicar-visual-ipad-mac.sh aplicar-visual-macbook-v8.py apps/tela-bloqueio.py apps/configuracao_inicial.py apps/ilha.py apps/airdrop.py apps/dock_vigia.py apps/janelas_divididas.py apps/areas_trabalho.py apps/usuarios.py apps/dock_vidro.py apps/lembretes.py apps/calculadora.py associacoes/instalar-associacoes.sh || true
# Atualizacao automatica ao ligar: autostart na entrada + servico systemd
# do usuario. Toda vez que ligar e entrar, pesquisa o repositorio no
# GitHub (programacaogu/computador-retro) e instala a versao mais recente.
mkdir -p "$HOME/.config/autostart" "$HOME/.config/systemd/user" \
  "$HOME/.config/computador-retro"
cp -f associacoes/atualizacao-automatica.desktop "$HOME/.config/autostart/" 2>/dev/null || true
cp -f systemd/computador-retro-atualizacao.service \
      systemd/computador-retro-atualizacao.timer \
      "$HOME/.config/systemd/user/" 2>/dev/null || true
systemctl --user daemon-reload 2>/dev/null || true
systemctl --user enable --now computador-retro-atualizacao.timer 2>/dev/null || true
bash associacoes/instalar-associacoes.sh || true
bash aplicar-visual-ipad-mac.sh || true
python3 aplicar-visual-macbook-v9.py || true
# Firefox oficial (tarball da Mozilla, sem snap) como app padrao
bash instalar-firefox.sh || echo 'AVISO: Firefox nao baixou agora; o icone instala na primeira abertura.'
bash rom-1gb.sh || true
bash memoria-otimizada.sh || true
bash otimizar-desempenho.sh || true
bash aquecer-cache.sh || true
bash ajustar-graficos.sh || true

mkdir -p jogos/nes jogos/snes jogos/gameboy jogos/gba jogos/n64 jogos/nds \
  jogos/ps1 jogos/ps2 jogos/psp jogos/gamecube-wii jogos/mega-drive \
  jogos/dreamcast jogos/windows jogos/android

echo
echo "Pronto. Coloque os jogos nas pastas de jogos/ e clique neles,"
echo "ou rode: ./abrir-jogo caminho/do/jogo"
