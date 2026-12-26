#!/usr/bin/env bash
# Diagnóstico do Computador Retrô (2026-12-26): coleta num
# arquivo de texto o que a camada está pesando agora —
# processos dela com CPU/memória, os maiores consumidores da
# máquina, resolução, memória livre e o fim do dock.log.
# Sem senha, sem internet, sem dado pessoal além dos nomes
# dos programas abertos (que já aparecem na tela).
# Uso: pc/diagnostico.sh   (gera ~/diagnostico-computador-retro.txt
# e abre o arquivo pra mandar pro Muse)
set -u
SAIDA="$HOME/diagnostico-computador-retro.txt"
DESTINO="$(cd "$(dirname "$0")/.." && pwd)"
{
  echo "Diagnóstico do Computador Retrô — $(date '+%d/%m/%Y %H:%M:%S')"
  echo "Versão instalada: $(cat "$DESTINO/VERSAO.txt" 2>/dev/null || echo '?')"
  echo
  echo "== Máquina ligada há / carga =="
  uptime 2>/dev/null || true
  echo
  echo "== Memória =="
  free -h 2>/dev/null || true
  echo
  echo "== Resolução da tela =="
  if command -v xrandr >/dev/null 2>&1; then
    xrandr 2>/dev/null | grep -E ' connected|\*' | head -n 5
  fi
  echo
  echo "== Camada do Computador Retrô agora (CPU% MEM% RSS-KB tempo comando) =="
  ps -eo pcpu,pmem,rss,etime,args --sort=-pcpu 2>/dev/null \
    | grep -E 'computador-retro/apps/|abrir_app\.py' \
    | grep -v grep || echo "(nenhum processo da camada achado)"
  echo
  echo "== Maiores consumidores da máquina (top) =="
  ps -eo pcpu,pmem,rss,etime,args --sort=-pcpu 2>/dev/null | head -n 16
  echo
  echo "== Painel do Mint (não pode levantar na borda da Dock) =="
  sh "$DESTINO/pc/painel-mint.sh" estado 2>/dev/null || \
    echo "(painel-mint.sh não respondeu)"
  echo
  echo "== Sinal de vida da Dock =="
  BAT="$HOME/.local/share/computador-retro/dock-batimento"
  if [ -f "$BAT" ]; then
    echo "batimento: $(cat "$BAT" 2>/dev/null)"
    echo "idade do arquivo: $(( $(date +%s) - $(stat -c %Y "$BAT" 2>/dev/null || echo 0) ))s"
  else
    echo "(sem arquivo de batimento)"
  fi
  echo
  echo "== Logs da camada (tamanho) =="
  ls -lh "$HOME/.local/share/computador-retro/"*.log 2>/dev/null || \
    echo "(sem logs)"
  echo
  echo "== Fim do dock.log (últimas 60 linhas) =="
  tail -n 60 "$HOME/.local/share/computador-retro/dock.log" \
    2>/dev/null || echo "(sem dock.log)"
  echo
  echo "== Fim do log de abertura =="
  tail -n 30 "$HOME/.local/share/computador-retro/pc-abrir.log" \
    2>/dev/null || echo "(sem pc-abrir.log)"
} > "$SAIDA" 2>&1
echo "Diagnóstico salvo em: $SAIDA"
if [ -n "${DISPLAY:-}" ] && command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$SAIDA" >/dev/null 2>&1 &
fi
