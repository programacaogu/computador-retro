#!/usr/bin/env bash
# Desinstalador do Computador Retrô para PC.
# Fecha a camada, restaura as configurações do backup feito na
# instalação e apaga os autostarts/ícones criados.
# NÃO apaga seus arquivos, jogos nem configurações do Computador
# Retrô. A pasta ~/computador-retro só é apagada se você confirmar
# com --apagar-pasta.
#
# Uso:
#   ./desinstalar-pc.sh                restaura tudo, mantém a pasta
#   ./desinstalar-pc.sh --apagar-pasta restaura e apaga a pasta também
set -u

APAGAR=0
HOME_ALVO="$HOME"
while [ $# -gt 0 ]; do
  case "$1" in
    --apagar-pasta) APAGAR=1 ;;
    --home) HOME_ALVO="$2"; shift ;;
    *) echo "Opção desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

CONF="$HOME_ALVO/.config/computador-retro"
MARCA="$CONF/pc-v1-instalado.json"
DESTINO="$HOME_ALVO/computador-retro"; BACKUP=""
if [ -f "$MARCA" ]; then
  DESTINO="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1])).get('destino',''))" "$MARCA" 2>/dev/null || echo "$DESTINO")"
  BACKUP="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1])).get('backup',''))" "$MARCA" 2>/dev/null || echo '')"
fi
[ -n "$DESTINO" ] || DESTINO="$HOME_ALVO/computador-retro"

echo "== Desinstalando o Computador Retrô do PC =="

# 1. fecha a camada (se estiver aberta)
if [ -x "$DESTINO/pc/sair-computador-retro.sh" ]; then
  "$DESTINO/pc/sair-computador-retro.sh" || true
fi

# 2. restaura o backup (arquivos que existiam voltam; os que não
#    existiam são removidos, porque foram criados pela instalação)
if [ -n "$BACKUP" ] && [ -d "$BACKUP" ]; then
  echo "Restaurando configurações de: $BACKUP"
  (cd "$BACKUP" && find . -type f ! -name 'nao-existiam.txt' -print0) |
  while IFS= read -r -d '' rel; do
    rel="${rel#./}"
    mkdir -p "$HOME_ALVO/$(dirname "$rel")"
    cp -a "$BACKUP/$rel" "$HOME_ALVO/$rel"
  done
  if [ -f "$BACKUP/nao-existiam.txt" ]; then
    while IFS= read -r rel; do
      [ -n "$rel" ] && rm -rf "$HOME_ALVO/$rel"
    done < "$BACKUP/nao-existiam.txt"
  fi
else
  echo "AVISO: backup não encontrado; removendo só os autostarts criados."
  rm -f "$HOME_ALVO/.config/autostart/tela-inicial-retro.desktop" \
        "$HOME_ALVO/.config/autostart/dock-macbook-v9.desktop" \
        "$HOME_ALVO/.config/autostart/ilha-dinamica.desktop" \
        "$HOME_ALVO/.config/autostart/barra-menus-macbook.desktop" \
        "$HOME_ALVO/.config/autostart/painel-escondido.desktop" \
        "$HOME_ALVO/.config/autostart/semaforo-mac.desktop" \
        "$HOME_ALVO/.config/autostart/spotlight-atalho.desktop"
fi

# 3. ícones criados e marca de instalação
rm -f "$HOME_ALVO/.local/share/applications/computador-retro-pc.desktop" \
      "$HOME_ALVO/.local/share/applications/computador-retro-sair.desktop" \
      "$MARCA"

# 4. painel do Mint de volta: tira a máscara de autostart e a
#    bandeira do vigia (senão o painel nunca mais nasce no
#    login) e, na sessão viva do próprio usuário, sobe o painel
#    agora. O sair do passo 1 já faz isso; aqui é a garantia
#    pra quando ele não existia/não rodou.
rm -f "$HOME_ALVO/.config/autostart/xfce4-panel.desktop" \
      "$CONF/painel-mint-escondido"
if [ "$HOME_ALVO" = "$HOME" ] && [ -f "$DESTINO/pc/painel-mint.sh" ]; then
  sh "$DESTINO/pc/painel-mint.sh" restaurar || true
elif command -v xfconf-query >/dev/null 2>&1; then
  xfconf-query -c xfce4-panel -p /panels/panel-1/autohide-behavior \
    -s 0 2>/dev/null || true
fi

if [ "$APAGAR" = 1 ]; then
  echo "Apagando a pasta $DESTINO ..."
  rm -rf "$DESTINO"
else
  echo "A pasta $DESTINO foi mantida (jogos e arquivos seus estão lá)."
  echo "Pra apagar também: ./desinstalar-pc.sh --apagar-pasta"
fi

echo "Pronto. Saia e entre de novo na conta pra ver o Mint como antes."
echo "Suas configurações do Computador Retrô ficaram em $CONF"
echo "(apague essa pasta na mão se quiser limpar tudo mesmo)."
