#!/usr/bin/env bash
# Aquece o cache dos apps principais: a primeira abertura do dia fica
# quase tao rapida quanto a segunda, sem gastar RAM com app aberto.
set -u
for bin in /usr/bin/thunar /usr/bin/mousepad /usr/bin/galculator \
           /usr/bin/xfce4-terminal /usr/bin/rofi /usr/bin/retroarch \
           /usr/bin/falkon /usr/bin/ristretto; do
  [ -r "$bin" ] && cat "$bin" > /dev/null 2>&1 &
done
wait
echo "Cache aquecido: arquivos, editor, calculadora, terminal, Spotlight, jogos e navegador."
