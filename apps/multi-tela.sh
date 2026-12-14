#!/usr/bin/env bash
# Multi-tela: segunda tela ou tela externa, estendida ou espelhada.
set -u
echo "Telas ligadas:"
xrandr --query 2>/dev/null | grep " connected" || echo "Nenhuma tela externa detectada agora."
echo
echo "Para estender para a segunda tela:"
echo "  xrandr --output HDMI-1 --auto --right-of eDP-1"
echo "Para espelhar:"
echo "  xrandr --output HDMI-1 --auto --same-as eDP-1"
echo "Ou abra o arandr para arrastar as telas com o mouse."
command -v arandr >/dev/null 2>&1 && [ -n "${DISPLAY:-}" ] && arandr || true
