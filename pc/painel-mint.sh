#!/usr/bin/env bash
# Painel do Mint invisível na sessão do Computador Retrô
# (relato 2026-12-26 18:22: "mouse embaixo levanta uma segunda
# dock" — era o painel do Mint em autohide).
#
# Causa do relato: o esconder antigo só fazia
#   xfconf autohide-behavior=2 (ALWAYS) + size=28
# Autohide ALWAYS não é "sumir": é "esconder e LEVANTAR quando
# o mouse encosta na borda" — exatamente a borda que a Dock do
# Retrô usa. O painel continuava vivo, com strut na borda.
#
# Correção (Mint invisível, régua do Gustavo: Android é Linux e
# ninguém vê menu Linux): o painel não roda na sessão Retrô.
#   1. Máscara de autostart persistida
#      (~/.config/autostart/xfce4-panel.desktop, Hidden=true):
#      no próximo login o xfce4-session nem inicia o painel.
#   2. Painel já rodando sai com `xfce4-panel --quit` (saída
#      limpa via D-Bus). NÃO é pkill -9: painel morto como
#      crash o session manager relança (RestartImmediately);
#      --quit ele aceita e não relança.
#   3. Vigia leve (modo vigiar, autostart painel-escondido):
#      se o painel ressuscitar no meio da sessão (sessão salva
#      restaurada, Preferências do Painel, relançamento), ele
#      sai de novo. Só enquanto a bandeira
#      ~/.config/computador-retro/painel-mint-escondido existir.
#   4. xfconf normalizado (autohide=0, size de volta a 40 se
#      estava nos 28 do esconder antigo): se o painel um dia
#      estiver vivo, ele não levanta no hover; e a saída de
#      emergência devolve o painel normal, não um fiapo de 28px
#      que some e volta.
#
# Saída de emergência: pc/sair-computador-retro.sh chama
# `painel-mint.sh restaurar` — tira bandeira e máscara, para o
# vigia e sobe o xfce4-panel de volta na hora. No login
# seguinte a camada Retrô volta (autostart painel-escondido
# esconde de novo), como já era com o autohide.
#
# Uso:
#   painel-mint.sh esconder    uma vez: máscara + --quit + xfconf
#   painel-mint.sh vigiar      esconder + vigia (autostart)
#   painel-mint.sh restaurar   painel do Mint de volta (sair)
#   painel-mint.sh estado      diagnóstico (uma linha por fato)
#
# A Dock do Retrô não precisa mudar: sem painel, a reserva da
# borda inferior (dock_vidro.reserva_baixo) vai a 0, a Dock
# desce pra borda de verdade e o hover continua nos últimos
# 24px — agora sem uma segunda dock levantando junto.
set -u

CONF="$HOME/.config/computador-retro"
BANDEIRA="$CONF/painel-mint-escondido"
MASCARA="$HOME/.config/autostart/xfce4-panel.desktop"
INTERVALO="${PAINEL_MINT_INTERVALO:-10}"

log() { echo "[painel-mint $(date '+%H:%M:%S')] $*"; }

painel_rodando() { pgrep -x xfce4-panel >/dev/null 2>&1; }
vigia_rodando() { pgrep -f 'painel-mint\.sh vigiar' >/dev/null 2>&1; }

# xfconf sem -t preserva o tipo que já existe (uint nas versões
# novas do painel, int nas velhas); -n -t int só pra criar.
xfconf_int() {  # canal propriedade valor
  xfconf-query -c "$1" -p "$2" -s "$3" 2>/dev/null || \
  xfconf-query -c "$1" -p "$2" -n -t int -s "$3" 2>/dev/null || true
}

# Todos os painéis que existirem (Mint: panel-1; não presumir).
ids_paineis() {
  local ids=""
  if command -v xfconf-query >/dev/null 2>&1; then
    ids="$(xfconf-query -c xfce4-panel -p /panels 2>/dev/null \
           | grep -E '^[0-9]+$' || true)"
  fi
  [ -n "$ids" ] && echo "$ids" || echo 1
}

# Autohide desligado + tamanho normal em todos os painéis.
# Não é o esconder (quem esconde é não rodar); é a garantia de
# que painel vivo nunca levanta no hover da borda da Dock, e de
# que a saída de emergência devolve o painel como era.
normalizar_xfconf() {
  command -v xfconf-query >/dev/null 2>&1 || return 0
  local n size
  for n in $(ids_paineis); do
    xfconf_int xfce4-panel "/panels/panel-$n/autohide-behavior" 0
    size="$(xfconf-query -c xfce4-panel \
            -p "/panels/panel-$n/size" 2>/dev/null || echo '')"
    case "$size" in ''|*[!0-9]*) size=0 ;; esac
    # 28 (ou menos) é a assinatura do esconder antigo; o padrão
    # do Mint é ~40. Painel maior que isso é escolha do usuário.
    if [ "$size" -gt 0 ] && [ "$size" -le 28 ]; then
      xfconf_int xfce4-panel "/panels/panel-$n/size" 40
    fi
  done
  # Notificações com cara de Retrô (antes iam no mesmo
  # autostart do painel escondido; mantidas aqui pra não sumir).
  xfconf-query -c xfce4-notifyd -p /theme -n -t string \
    -s Default 2>/dev/null || true
  xfconf-query -c xfce4-notifyd -p /initial-opacity -n -t double \
    -s 0.97 2>/dev/null || true
  xfconf-query -c xfce4-notifyd -p /notify-location -n -t int \
    -s 3 2>/dev/null || true
}

gravar_mascara() {
  mkdir -p "$(dirname "$MASCARA")" "$CONF"
  cat > "$MASCARA" <<'EOF'
[Desktop Entry]
Type=Application
Name=Painel do Mint (desligado pelo Computador Retrô)
Comment=Na sessão Retrô quem fica embaixo é a Dock; o painel volta pelo Sair do Computador Retrô
Exec=xfce4-panel
Hidden=true
X-GNOME-Autostart-enabled=false
EOF
  : > "$BANDEIRA"
}

# Encerra o painel sem o session manager relançar: --quit é a
# saída limpa. Se ele ignorar, TERM e o laço tenta --quit de
# novo (inclusive num eventual relançamento). Nunca -9.
encerrar_painel() {
  local tentativa i
  for tentativa in 1 2 3 4 5; do
    painel_rodando || return 0
    if command -v xfce4-panel >/dev/null 2>&1; then
      xfce4-panel --quit >/dev/null 2>&1 || true
    fi
    for i in 1 2 3 4 5; do
      painel_rodando || return 0
      sleep 0.2
    done
    painel_rodando || return 0
    log "painel não saiu no --quit (tentativa $tentativa); TERM"
    pkill -TERM -x xfce4-panel 2>/dev/null || true
    sleep 0.5
  done
  ! painel_rodando
}

esconder() {
  gravar_mascara
  normalizar_xfconf
  if painel_rodando; then
    if encerrar_painel; then
      log "painel do Mint encerrado; máscara de autostart gravada"
    else
      log "AVISO: painel do Mint continua rodando após as tentativas"
      return 1
    fi
  else
    log "painel do Mint já não estava rodando; máscara gravada"
  fi
}

vigiar() {
  esconder || true
  log "vigia ligado (confere a cada ${INTERVALO}s enquanto a bandeira existir)"
  while [ -f "$BANDEIRA" ]; do
    sleep "$INTERVALO"
    [ -f "$BANDEIRA" ] || break
    if painel_rodando; then
      log "painel do Mint ressuscitou; encerrando de novo"
      encerrar_painel || log "AVISO: não consegui encerrar o painel ressuscitado"
    fi
  done
  log "bandeira removida; vigia desligando"
}

restaurar() {
  # Bandeira primeiro: o vigia para de brigar antes de o painel
  # voltar. Depois máscara fora (próximo login nasce normal se
  # a camada não voltar) e painel na tela agora.
  rm -f "$BANDEIRA" "$MASCARA"
  pkill -f 'painel-mint\.sh vigiar' 2>/dev/null || true
  normalizar_xfconf
  if painel_rodando; then
    log "painel do Mint já estava rodando"
  elif [ -n "${DISPLAY:-}" ] && command -v xfce4-panel >/dev/null 2>&1; then
    nohup xfce4-panel >/dev/null 2>&1 &
    local i
    for i in 1 2 3 4 5 6 7 8 9 10; do
      painel_rodando && break
      sleep 0.3
    done
    if painel_rodando; then
      log "painel do Mint de volta"
    else
      log "AVISO: xfce4-panel não subiu; tente sair e entrar na conta"
      return 1
    fi
  else
    log "sem DISPLAY/xfce4-panel; máscara removida, painel volta no próximo login"
  fi
}

estado() {
  if [ -f "$BANDEIRA" ]; then echo "bandeira: escondido (sessão Retrô)"
  else echo "bandeira: ausente (Mint normal)"; fi
  if [ -f "$MASCARA" ] && grep -qi '^Hidden=true' "$MASCARA"; then
    echo "mascara-autostart: presente ($MASCARA)"
  else
    echo "mascara-autostart: ausente"
  fi
  if painel_rodando; then
    echo "processo xfce4-panel: rodando (pid $(pgrep -x xfce4-panel | tr '\n' ' '))"
  else
    echo "processo xfce4-panel: parado"
  fi
  if vigia_rodando; then echo "vigia: rodando"
  else echo "vigia: parado"; fi
  if command -v xfconf-query >/dev/null 2>&1; then
    local n
    for n in $(ids_paineis); do
      echo "panel-$n autohide-behavior: $(xfconf-query -c xfce4-panel -p "/panels/panel-$n/autohide-behavior" 2>/dev/null || echo '?') size: $(xfconf-query -c xfce4-panel -p "/panels/panel-$n/size" 2>/dev/null || echo '?')"
    done
  else
    echo "xfconf-query: ausente"
  fi
}

case "${1:-esconder}" in
  esconder) esconder ;;
  vigiar) vigiar ;;
  restaurar) restaurar ;;
  estado) estado ;;
  *) echo "uso: $0 esconder|vigiar|restaurar|estado" >&2; exit 2 ;;
esac
