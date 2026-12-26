#!/usr/bin/env bash
# Liga cada tipo de arquivo ao abridor certo, para clicar e abrir:
# jogo -> abrir-jogo (emulador), .exe/.msi -> abrir-exe (Wine, ou
# a janela que instala o suporte em 1 clique se ele faltar).
#
# 2026-12-26 (relato 18:22): antes o .exe apontava pro abrir-jogo
# e o mimeapps.list era COPIADO por cima do existente -- rodar
# isto apagava as associacoes do Arquivos (zip/pasta) que o
# instalar-pc registrou, e vice-versa. Agora mescla: so as
# entradas daqui sao definidas, o resto fica.
set -u
DIR="$(cd "$(dirname "$0")/.." && pwd)"

mkdir -p "$HOME/.local/share/applications" "$HOME/.local/share/mime/packages" "$HOME/.config"

# O caminho dos abridores muda conforme a pasta, entao ajusta na instalacao.
sed "s|/workspaces/computador-retro/abrir-jogo|$DIR/abrir-jogo|" \
  "$DIR/associacoes/abrir-jogo.desktop" \
  > "$HOME/.local/share/applications/abrir-jogo.desktop"
sed "s|/workspaces/computador-retro/abrir-exe|$DIR/abrir-exe|" \
  "$DIR/associacoes/abrir-exe.desktop" \
  > "$HOME/.local/share/applications/abrir-exe.desktop"
sed "s|/workspaces/computador-retro/abrir-apk|$DIR/abrir-apk|" \
  "$DIR/associacoes/abrir-apk.desktop" \
  > "$HOME/.local/share/applications/abrir-apk.desktop"
chmod +x "$DIR/abrir-exe" "$DIR/abrir-jogo" "$DIR/abrir-apk" 2>/dev/null || true

cp "$DIR/associacoes/retro-jogo.xml" "$HOME/.local/share/mime/packages/"

# mimeapps.list: mescla sem apagar o que ja existe (Arquivos etc.)
if command -v python3 >/dev/null 2>&1; then
  DIR="$DIR" python3 - <<'PYEOF'
import configparser, os
origem = os.path.join(os.environ["DIR"], "associacoes",
                      "mimeapps.list")
destino = os.path.expanduser("~/.config/mimeapps.list")
novas = configparser.ConfigParser(interpolation=None)
novas.optionxform = str
novas.read(origem, encoding="utf-8")
cfg = configparser.ConfigParser(interpolation=None)
cfg.optionxform = str
if os.path.isfile(destino):
    cfg.read(destino, encoding="utf-8")
for secao in novas.sections():
    if not cfg.has_section(secao):
        cfg.add_section(secao)
    for chave, valor in novas.items(secao):
        cfg.set(secao, chave, valor)
os.makedirs(os.path.dirname(destino), exist_ok=True)
with open(destino, "w", encoding="utf-8") as f:
    cfg.write(f)
PYEOF
else
  cp "$DIR/associacoes/mimeapps.list" "$HOME/.config/mimeapps.list"
fi

command -v update-mime-database >/dev/null 2>&1 && update-mime-database "$HOME/.local/share/mime" || true
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$HOME/.local/share/applications" || true

echo "Associacoes instaladas: jogo no emulador, .exe no Wine, .apk no Android (Waydroid)."
