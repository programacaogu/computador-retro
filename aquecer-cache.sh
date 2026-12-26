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

# Bytecode dos apps próprios pré-compilado (2026-12-24): sem isso
# cada clique recompilava o arquivo inteiro do app (apps_v9.py:
# 294 ms de CPU aqui, segundos no UTM SE emulado). Só recompila
# o que mudou desde o último login; o resto é conferir 16 bytes.
DIR="$(cd "$(dirname "$0")" && pwd)"
[ -f "$DIR/apps/abrir_app.py" ] && \
  python3 "$DIR/apps/abrir_app.py" --precompilar >/dev/null 2>&1 || true
