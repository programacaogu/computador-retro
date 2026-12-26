#!/usr/bin/env bash
# Saída de emergência: fecha a camada do Computador Retrô e mostra o
# desktop normal do Mint (painel visível de novo). Não desinstala
# nada; no próximo login a camada volta, a menos que você desative
# nos "Aplicativos de inicialização" do Mint ou desinstale.
set -u
DESTINO="$(cd "$(dirname "$0")/.." && pwd)"

for app in barra_menus.py ilha.py tela_inicial.py dock_vidro.py dock_vigia.py guardiao_memoria.py bloqueio_automatico.py janelas_divididas.py areas_trabalho.py; do
  pkill -f "apps/abrir_app.py $DESTINO/apps/$app" 2>/dev/null || true
done
# Ponte iPhone roda direto (sem abrir_app.py): desliga pelo
# proprio comando, que avisa o servico e grava o estado.
python3 "$DESTINO/apps/ponte_iphone.py" --parar >/dev/null 2>&1 || true

# App comprimido pelo guardiao esta congelado (SIGSTOP): sem
# acordar, ele ficaria parado pra sempre ja no Mint normal.
# O guardiao solta ao receber o SIGTERM acima; isto aqui cobre
# ele ja ter morrido antes (crash/SIGKILL).
python3 "$DESTINO/apps/guardiao_memoria.py" --descomprimir-todos \
  2>/dev/null || true

# painel do Mint de volta: na sessão Retrô ele nem roda
# (máscara de autostart + --quit + vigia, pc/painel-mint.sh);
# restaurar tira bandeira/máscara, para o vigia e sobe o
# xfce4-panel agora, com autohide desligado e tamanho normal.
sh "$DESTINO/pc/painel-mint.sh" restaurar || true

echo "Camada fechada. Você está no desktop normal do Mint."
echo "Pra abrir de novo: pc/abrir-computador-retro.sh"
