#!/usr/bin/env bash
# Abre a camada do Computador Retrô agora (sem precisar reiniciar):
# barra de menus, Ilha Dinâmica, tela inicial e Dock de vidro.
set -u
DESTINO="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$HOME/.local/share/computador-retro"
LOG="$HOME/.local/share/computador-retro/pc-abrir.log"

# Painel do Mint fora da borda de baixo antes das superfícies
# subirem (ele não roda na sessão Retrô; ver pc/painel-mint.sh).
# Esconder já grava máscara/bandeira e encerra o painel; o
# vigia fica de olho contra ele ressuscitar no meio da sessão.
sh "$DESTINO/pc/painel-mint.sh" esconder >>"$LOG" 2>&1 || true
if ! pgrep -f 'painel-mint\.sh vigiar' >/dev/null 2>&1; then
  nohup sh "$DESTINO/pc/painel-mint.sh" vigiar >>"$LOG" 2>&1 &
fi

# não duplica o que já estiver rodando
rodando() { pgrep -f "apps/abrir_app.py $DESTINO/apps/$1" >/dev/null 2>&1; }
abrir() {
  if rodando "$1"; then
    echo "já está aberto: $1"
  else
    echo "abrindo: $1"
    nohup python3 "$DESTINO/apps/abrir_app.py" "$DESTINO/apps/$1" >>"$LOG" 2>&1 &
  fi
}

abrir barra_menus.py
abrir ilha.py
abrir tela_inicial.py
abrir dock_vidro.py
abrir guardiao_memoria.py
abrir bloqueio_automatico.py
abrir janelas_divididas.py
abrir areas_trabalho.py
# Ponte iPhone: so sobe de verdade se estiver ligada nos Ajustes
# (o servico le o config e sai sozinho quando desligada)
if ! pgrep -f "apps/ponte_iphone.py --servidor" >/dev/null 2>&1; then
  nohup python3 "$DESTINO/apps/ponte_iphone.py" --servidor >>"$LOG" 2>&1 &
fi
echo "Computador Retrô aberto. Pra fechar: pc/sair-computador-retro.sh"
