#!/usr/bin/env bash
# Rede de seguranca de memoria do Computador Retro (PC de 2 GB).
#
# O guardiao (apps/guardiao_memoria.py) COMPRIME o que nao e
# util quando a memoria bate 95% (pedido do Gustavo: nao fechar
# app; descomprime quando a RAM cai ou ele abre de novo; fechar
# so se comprimir nao bastar). Este script prepara o chao:
#   1. zram: swap comprimido na propria RAM (75% da RAM, zstd,
#      prioridade alta) — pagina fria sai da RAM sem ir pro HD;
#   2. swap de emergencia de 2 GB no HD (prioridade baixa): so
#      entra quando o zram enche, em vez de travar/matar app;
#   3. vm tuning pra pouca RAM: usar o zram de verdade
#      (swappiness alto so faz sentido COM zram), nao jogar fora
#      cache de arquivo a toa, gravar sujeira em pedacos menores
#      e acordar o kernel mais cedo (watermark) pra nao travar
#      de repente;
#   4. helper de compressao com cap_sys_ptrace (process_madvise
#      em outro processo exige essa capability; o helper so faz
#      PAGEOUT/WILLNEED em processo do mesmo usuario);
#   5. guardiao no login (autostart) e ligado agora.
# Nao instala earlyoom: o guardiao e o equivalente dele, mas
# sabendo o que e Dock/Ilha/app em uso/trabalho nao salvo —
# dois matadores ao mesmo tempo brigariam.
#
# Uso:  ./proteger-memoria.sh            (mostra o que faria)
#       ./proteger-memoria.sh --aplicar  (faz, pede senha uma vez)
# Idempotente: rodar de novo nao duplica swap nem config.
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"
PROJ="$(cd "$AQUI/.." && pwd)"
APLICAR=0
[ "${1:-}" = "--aplicar" ] && APLICAR=1
RAM_MB=$(awk '/^MemTotal:/ {print int($2/1024)}' /proc/meminfo)
echo "RAM detectada: ${RAM_MB} MB"
echo "Plano: zram de $((RAM_MB * 75 / 100)) MB (zstd) + swap de"
echo "emergencia de 2 GB no HD + vm tuning + guardiao no login."
if [ "$APLICAR" = 0 ]; then
  echo
  echo "So mostrando. Pra aplicar: $0 --aplicar"
  exit 0
fi
SUDO=""; [ "$(id -u)" != 0 ] && SUDO="sudo"

# --- 1. vm tuning ---------------------------------------------------
echo "== vm tuning (vale agora e em todo boot) =="
$SUDO tee /etc/sysctl.d/99-computador-retro-memoria.conf >/dev/null <<'EOF'
# Computador Retro, PC de pouca RAM (com zram ligado)
vm.swappiness = 100
vm.vfs_cache_pressure = 50
vm.dirty_background_ratio = 5
vm.dirty_ratio = 10
vm.watermark_scale_factor = 200
vm.min_free_kbytes = 65536
vm.page-cluster = 0
EOF
$SUDO sysctl --system >/dev/null 2>&1 || true
echo "  swappiness=$(cat /proc/sys/vm/swappiness) (zram primeiro)"

# --- 2. zram ---------------------------------------------------------
echo "== zram (swap comprimido na RAM) =="
if grep -q zram /proc/swaps 2>/dev/null; then
  echo "  zram ja ligado:"
  grep zram /proc/swaps
elif command -v apt-get >/dev/null 2>&1; then
  dpkg -s zram-tools >/dev/null 2>&1 || \
    $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends zram-tools || \
    echo "  AVISO: zram-tools nao instalou; seguindo sem zram."
  if dpkg -s zram-tools >/dev/null 2>&1; then
    $SUDO tee /etc/default/zramswap >/dev/null <<'EOF'
ALGO=zstd
PERCENT=75
PRIORITY=100
EOF
    $SUDO systemctl restart zramswap 2>/dev/null || \
      $SUDO service zramswap restart 2>/dev/null || true
    grep zram /proc/swaps || echo "  zram liga no proximo boot."
  fi
else
  echo "  sem apt-get: zram nao configurado aqui."
fi

# --- 3. swap de emergencia no HD ------------------------------------
echo "== swap de emergencia (2 GB no HD, prioridade baixa) =="
if grep -q "^/swapfile-retro" /proc/swaps 2>/dev/null; then
  echo "  ja ligado."
else
  LIVRE_MB=$(df -Pm / | awk 'NR==2 {print $4}')
  TIPO=$(stat -f -c %T / 2>/dev/null || echo "?")
  if [ "$TIPO" = "btrfs" ]; then
    echo "  AVISO: disco btrfs precisa de swapfile especial;"
    echo "  nao criei pra nao quebrar nada. O zram ja ajuda."
  elif [ "${LIVRE_MB:-0}" -lt 4096 ]; then
    echo "  AVISO: so ${LIVRE_MB} MB livres no disco; nao criei"
    echo "  o swap de emergencia (precisa de 4 GB livres)."
  else
    if [ ! -f /swapfile-retro ]; then
      $SUDO fallocate -l 2G /swapfile-retro || \
        $SUDO dd if=/dev/zero of=/swapfile-retro bs=1M count=2048
      $SUDO chmod 600 /swapfile-retro
      $SUDO mkswap /swapfile-retro >/dev/null
    fi
    $SUDO swapon -p 10 /swapfile-retro && echo "  ligado."
    grep -q "^/swapfile-retro" /etc/fstab 2>/dev/null || \
      echo "/swapfile-retro none swap sw,pri=10 0 0" | \
        $SUDO tee -a /etc/fstab >/dev/null
  fi
fi

# --- 4. guardiao no login + agora -----------------------------------
echo "== helper de compressao (cap_sys_ptrace) =="
# Copia do python3 com UMA capability: e ela que executa o
# apps/comprimir_helper.py. Sem isto o guardiao nao consegue
# comprimir app dos outros (EPERM) e so sobra fechar.
HELPER="$HOME/.local/share/computador-retro/comprimir-helper"
mkdir -p "$(dirname "$HELPER")"
cp -f "$(command -v python3)" "$HELPER"
if command -v setcap >/dev/null 2>&1 || \
   { command -v apt-get >/dev/null 2>&1 && \
     $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y \
       --no-install-recommends libcap2-bin >/dev/null 2>&1; }; then
  $SUDO setcap cap_sys_ptrace+ep "$HELPER" && \
    echo "  helper pronto: $HELPER" || \
    echo "  AVISO: setcap falhou; guardiao avisa e fecha so no limite."
else
  echo "  AVISO: sem setcap (libcap2-bin); compressao indisponivel."
fi

echo "== guardiao de memoria (comprime o inutil aos 95%) =="
mkdir -p "$HOME/.config/autostart" \
         "$HOME/.local/share/computador-retro"
cat > "$HOME/.config/autostart/guardiao-memoria.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Guardião de Memória do Computador Retrô
Comment=Comprime cache/app parado/.exe ocioso se a memória bater 95% e descomprime quando a RAM cai ou o app reabre; fechar só se comprimir não bastar
Exec=python3 "$PROJ/apps/abrir_app.py" "$PROJ/apps/guardiao_memoria.py"
X-GNOME-Autostart-enabled=true
EOF
if pgrep -f "apps/guardiao_memoria.py" >/dev/null 2>&1; then
  echo "  ja esta rodando."
else
  nohup python3 "$PROJ/apps/abrir_app.py" \
    "$PROJ/apps/guardiao_memoria.py" \
    >>"$HOME/.local/share/computador-retro/guardiao.log" 2>&1 &
  echo "  ligado agora e em todo login."
fi
echo
free -h
echo "Pronto. Estado a qualquer hora:"
echo "  python3 $PROJ/apps/guardiao_memoria.py --status"
