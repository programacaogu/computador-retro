#!/usr/bin/env bash
# Scaling dos graficos so se sobrar bastante RAM livre.
# Pouca RAM livre: resolucao original, leve e rapido.
# Muita RAM livre: aumenta a escala (upscaling) no RetroArch e no Dolphin.
set -u

LIVRE_MB=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
echo "Memoria RAM livre: ${LIVRE_MB} MB"

mkdir -p "$HOME/.config/retroarch" "$HOME/.config/dolphin-emu"
RETRO_CFG="$HOME/.config/retroarch/retroarch.cfg"
DOLPHIN_CFG="$HOME/.config/dolphin-emu/GFX.ini"
touch "$RETRO_CFG"

# Remove as linhas antigas que este script controla.
grep -v -E '^(video_scale|video_integer_scale|video_smooth) ' "$RETRO_CFG" > "$RETRO_CFG.tmp" || true
mv "$RETRO_CFG.tmp" "$RETRO_CFG"

if [ "$LIVRE_MB" -ge 6000 ]; then
  echo "Sobrou bastante RAM: ligando scaling 4x."
  {
    echo 'video_scale = "4.0"'
    echo 'video_integer_scale = "false"'
    echo 'video_smooth = "true"'
  } >> "$RETRO_CFG"
  ESCALA_DOLPHIN=4
elif [ "$LIVRE_MB" -ge 3500 ]; then
  echo "RAM ok: ligando scaling 2x."
  {
    echo 'video_scale = "2.0"'
    echo 'video_integer_scale = "true"'
    echo 'video_smooth = "true"'
  } >> "$RETRO_CFG"
  ESCALA_DOLPHIN=2
else
  echo "Pouca RAM livre: mantendo a resolucao original, sem scaling."
  {
    echo 'video_scale = "1.0"'
    echo 'video_integer_scale = "true"'
    echo 'video_smooth = "false"'
  } >> "$RETRO_CFG"
  ESCALA_DOLPHIN=1
fi

# Dolphin: resolucao interna conforme a RAM que sobrou.
{
  echo "[Settings]"
  echo "InternalResolution = $ESCALA_DOLPHIN"
} > "$DOLPHIN_CFG"
echo "Scaling ajustado para a RAM disponivel."
