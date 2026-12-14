#!/usr/bin/env bash
# Liga cada tipo de jogo ao abrir-jogo, para clicar e abrir no emulador certo.
set -u
DIR="$(cd "$(dirname "$0")/.." && pwd)"

mkdir -p "$HOME/.local/share/applications" "$HOME/.local/share/mime/packages" "$HOME/.config"

# O caminho do abrir-jogo muda conforme a pasta, entao ajusta na instalacao.
sed "s|/workspaces/computador-retro/abrir-jogo|$DIR/abrir-jogo|" \
  "$DIR/associacoes/abrir-jogo.desktop" \
  > "$HOME/.local/share/applications/abrir-jogo.desktop"

cp "$DIR/associacoes/retro-jogo.xml" "$HOME/.local/share/mime/packages/"
cp "$DIR/associacoes/mimeapps.list" "$HOME/.config/mimeapps.list"

command -v update-mime-database >/dev/null 2>&1 && update-mime-database "$HOME/.local/share/mime" || true
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$HOME/.local/share/applications" || true

echo "Associacoes instaladas: clicar num jogo abre no emulador certo."
