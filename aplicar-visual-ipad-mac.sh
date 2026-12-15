#!/usr/bin/env bash
# Visual Liquid Glass estilo iPad/Mac (v3): apps com icones squircle
# de vidro originais, 4 papeis de parede, dock translucida flutuante
# com icones de 72px e zoom, barra superior fina (24px) com relogio e
# bateria, janelas arredondadas translucidas e Spotlight mais liquid.
# Safari nao existe no Linux: o navegador e o Falkon/Chromium.
set -u
cd "$(dirname "$0")"

# Idiomas: portugues do Brasil primeiro, ingles e espanhol junto.
sudo sed -i 's/^# *pt_BR.UTF-8/pt_BR.UTF-8/; s/^# *en_US.UTF-8/en_US.UTF-8/; s/^# *es_ES.UTF-8/es_ES.UTF-8/' /etc/locale.gen 2>/dev/null || true
sudo locale-gen pt_BR.UTF-8 en_US.UTF-8 es_ES.UTF-8 2>/dev/null || true
mkdir -p "$HOME/.config"
echo 'LANG=pt_BR.UTF-8' > "$HOME/.config/locale.conf"

# Gera wallpaper + dock Liquid Glass + barra fina + Spotlight na home.
python3 gerar-apps-liquid-glass.py "$HOME" || echo "AVISO: nao consegui gerar o visual Liquid Glass."
python3 gerar-visual-v4.py "$HOME" || echo "AVISO: nao consegui gerar o visual v4."
# Semaforo classico do MacBook: tema XFWM + botoes a esquerda (CHM|).
python3 gerar-semaforo-v5.py "$HOME" || echo "AVISO: nao consegui gerar o semaforo."
if command -v xfconf-query >/dev/null 2>&1; then
  xfconf-query -c xfwm4 -p /general/theme -n -t string -s LiquidGlass 2>/dev/null || \
    xfconf-query -c xfwm4 -p /general/theme -s LiquidGlass 2>/dev/null || true
  xfconf-query -c xfwm4 -p /general/button_layout -n -t string -s 'CHM|' 2>/dev/null || \
    xfconf-query -c xfwm4 -p /general/button_layout -s 'CHM|' 2>/dev/null || true
  xfconf-query -c xfwm4 -p /general/title_alignment -n -t string -s center 2>/dev/null || true
fi

# Atalho Ctrl+Espaco para o Spotlight, quando a area de trabalho permitir.
command -v xfconf-query >/dev/null 2>&1 && \
  xfconf-query -c xfce4-keyboard-shortcuts -p "/commands/custom/<Primary>space" \
    -n -t string -s "$HOME/.local/bin/spotlight" 2>/dev/null || true

# Sobe a dock se tiver area de trabalho aberta.
command -v plank >/dev/null 2>&1 && [ -n "${DISPLAY:-}" ] && (plank >/dev/null 2>&1 &) || true

# Dock: tema LiquidGlass, icones de 72px, zoom, sempre visivel embaixo.
mkdir -p "$HOME/.config/plank/dock1/launchers" "$HOME/.config/autostart"
for app in navegador arquivos calculadora editor jogos lembretes calendario ajustes; do
  printf '[PlankDockItemPreferences]\nLauncher=file://%s/.local/share/applications/liquid-%s.desktop\n' "$HOME" "$app" \
    > "$HOME/.config/plank/dock1/launchers/liquid-$app.dockitem"
done
S="net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/"
gsettings set "$S" theme 'LiquidGlass' 2>/dev/null || true
gsettings set "$S" icon-size 72 2>/dev/null || true
gsettings set "$S" zoom-enabled true 2>/dev/null || true
gsettings set "$S" zoom-percent 160 2>/dev/null || true
gsettings set "$S" position 'bottom' 2>/dev/null || true
gsettings set "$S" hide-mode 'none' 2>/dev/null || true
# Aquecimento de cache no login: primeira abertura mais rapida.
cat > "$HOME/.config/autostart/aquecer-cache.desktop" << EOF
[Desktop Entry]
Type=Application
Name=Aquecer cache
Exec=bash $(pwd)/aquecer-cache.sh
X-GNOME-Autostart-enabled=true
EOF
python3 aplicar-visual-macbook-v8.py "$HOME" || echo "AVISO: visual MacBook v8 nao aplicado."
echo "Visual MacBook v8 aplicado: aurora padrao, suave e arredondado.": apps squircle de vidro, dock 72px, barra fina, Spotlight liquid."
