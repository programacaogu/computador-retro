#!/usr/bin/env bash
# Memoria virtual otimizada para pouca RAM: zram, swap e earlyoom.
# Dentro do Codespaces o kernel e do GitHub, entao parte disso pode nao
# ser permitida. O script tenta, avisa o que conseguiu e nao trava.
set -u

echo "== Memoria virtual otimizada =="

# Usar a RAM ate quase o fim antes de ir para o swap, que e lento.
sudo sysctl -w vm.swappiness=10 2>/dev/null \
  && echo "swappiness ajustado para 10" \
  || echo "swappiness: sem permissao neste ambiente, tudo bem"

# zram: swap comprimido na propria RAM, bem mais rapido que disco.
if [ -e /dev/zram0 ]; then
  echo "zram ja existe"
elif command -v modprobe >/dev/null 2>&1; then
  sudo modprobe zram 2>/dev/null \
    && echo "zram ligado" \
    || echo "zram: nao da para ligar dentro do Codespaces, tudo bem"
fi

# Arquivo de swap de reserva, so se ainda nao houver swap nenhum.
if [ "$(awk '/SwapTotal/ {print $2}' /proc/meminfo)" = "0" ]; then
  if sudo fallocate -l 2G /swapfile 2>/dev/null; then
    sudo chmod 600 /swapfile
    sudo mkswap /swapfile >/dev/null 2>&1
    sudo swapon /swapfile 2>/dev/null \
      && echo "swap de 2 GB ligado" \
      || echo "swap: nao da para ligar dentro do Codespaces, tudo bem"
  fi
else
  echo "swap ja existe"
fi

# earlyoom: fecha o programa mais pesado antes de o sistema inteiro travar.
if command -v earlyoom >/dev/null 2>&1; then
  sudo service earlyoom start 2>/dev/null || sudo earlyoom -r 60 >/dev/null 2>&1 &
  echo "earlyoom ligado"
fi

free -h || true
