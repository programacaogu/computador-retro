#!/usr/bin/env bash
# Instala o Firefox oficial da Mozilla em ~/.local/firefox (sem snap).
set -eu
case "$(uname -m)" in
  x86_64) OS=linux64 ;;
  aarch64|arm64) OS=linux64-aarch64 ;;
  *) echo "Arquitetura nao suportada: $(uname -m)"; exit 1 ;;
esac
TMP="$(mktemp -d)"
echo "Baixando o Firefox oficial ($OS)..."
curl -L --fail -o "$TMP/firefox.tar.xz" \
  "https://download.mozilla.org/?product=firefox-latest-ssl&os=$OS&lang=pt-BR"
mkdir -p "$HOME/.local"
rm -rf "$HOME/.local/firefox"
tar -xJf "$TMP/firefox.tar.xz" -C "$HOME/.local"
rm -rf "$TMP"
echo "Firefox instalado em ~/.local/firefox"
"$HOME/.local/firefox/firefox" --version || true
