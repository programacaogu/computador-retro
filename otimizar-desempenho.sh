#!/usr/bin/env bash
# Otimizacao de desempenho v3: aproveitar os ~2GB ao maximo e parecer
# um sistema de 3-4GB. Nao inventa memoria: reduz desperdicio, aquece
# cache dos apps principais e usa memoria virtual (zram) com folga.
set -u

echo "== Memoria virtual otimizada =="
# Pouco swap em disco, zram primeiro: resposta mais rapida com pouca RAM.
sudo sysctl -w vm.swappiness=10 2>/dev/null || true
sudo sysctl -w vm.vfs_cache_pressure=50 2>/dev/null || true
sudo sysctl -w vm.dirty_ratio=10 2>/dev/null || true
# zram com metade da RAM, comprimido: na pratica cabe bem mais app aberto.
if [ -r /proc/meminfo ] && command -v zramctl >/dev/null 2>&1; then
  RAM_KB=$(awk '/MemTotal/{print $2}' /proc/meminfo)
  sudo modprobe zram 2>/dev/null || true
  sudo zramctl /dev/zram0 --algorithm zstd --size "$((RAM_KB / 2))K" 2>/dev/null \
    && sudo mkswap /dev/zram0 >/dev/null 2>&1 && sudo swapon -p 100 /dev/zram0 2>/dev/null \
    && echo "zram ligado com metade da RAM" || echo "zram nao disponivel neste ambiente, seguindo sem ele"
fi
# earlyoom: fecha o app mais pesado antes de travar tudo.
command -v earlyoom >/dev/null 2>&1 && sudo service earlyoom start 2>/dev/null || true

echo "== Servicos que nao precisam ficar ligados =="
for servico in bluetooth cups ModemManager avahi-daemon whoopsie apport; do
  sudo service "$servico" stop 2>/dev/null || true
  sudo systemctl disable "$servico" 2>/dev/null || true
done

echo "== Limpeza para caber mais recurso nos 2GB =="
sudo apt-get clean 2>/dev/null || true
sudo rm -rf /var/lib/apt/lists/* /usr/share/doc/* /usr/share/man/* /usr/share/info/* 2>/dev/null || true
# Idiomas: mantem portugues, ingles e espanhol.
sudo find /usr/share/locale -mindepth 1 -maxdepth 1 -type d \
  ! -name 'pt*' ! -name 'en*' ! -name 'es*' -exec rm -rf {} + 2>/dev/null || true
rm -rf "$HOME/.cache/thumbnails" "$HOME/.cache/mesa_shader_cache" 2>/dev/null || true

echo "== RetroArch leve e rapido =="
mkdir -p "$HOME/.config/retroarch"
cat > "$HOME/.config/retroarch/retroarch.cfg" << 'EOF'
video_shader_enable = "false"
video_threaded = "true"
video_vsync = "true"
audio_latency = "64"
rewind_enable = "false"
run_ahead_enabled = "false"
menu_driver = "xmb"
EOF
# Scaling de graficos: so se sobrar bastante RAM livre (regra do Gustavo).
[ -x "$(dirname "$0")/ajustar-graficos.sh" ] && bash "$(dirname "$0")/ajustar-graficos.sh" || true

free -h || true
echo "Otimizacao aplicada."
