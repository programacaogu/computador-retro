#!/usr/bin/env bash
# AirDrop de verdade (AWDL) no PC — instalador OPCIONAL.
#
# O que ele faz:
#   1. roda o detector: identifica a placa Wi-Fi e diz a chance,
#      sem prometer (placa errada = não adianta instalar);
#   2. baixa o pacote .deb OFICIAL do Owly (t4t5/owly, licença MIT)
#      direto do GitHub do projeto — o código dele NÃO vem embutido
#      no zip do Computador Retrô;
#   3. instala pelo apt e, se o firewall ufw estiver ativo, libera
#      a porta do receptor só na interface do AirDrop (awdl0).
#
# O que ele NÃO faz: não funciona dentro de máquina virtual (UTM SE
# no iPad não tem acesso direto à placa Wi-Fi), não quebra o
# LocalSend (plano B continua no app AirDrop) e não mexe no Bambu.
#
# Uso:
#   ./instalar-airdrop.sh              detecta e instala
#   ./instalar-airdrop.sh --so-detectar  só o diagnóstico da placa
#   ./instalar-airdrop.sh --dry-run    mostra o que faria
#   ./instalar-airdrop.sh --atualizar  baixa a versão mais nova
#   ./instalar-airdrop.sh --desinstalar  remove o Owly (mantém ajustes)
#   ./instalar-airdrop.sh --forcar     instala mesmo com diagnóstico ruim
set -u

AQUI="$(cd "$(dirname "$0")" && pwd)"
# No pacote, este script fica na raiz e o projeto em ./computador-retro.
# Depois de instalado, fica em ~/computador-retro/pc.
if [ -f "$AQUI/computador-retro/pc/airdrop_real.py" ]; then
  DETECTOR="$AQUI/computador-retro/pc/airdrop_real.py"
elif [ -f "$AQUI/airdrop_real.py" ]; then
  DETECTOR="$AQUI/airdrop_real.py"
else
  echo "ERRO: não achei o airdrop_real.py do Computador Retrô." >&2
  exit 1
fi

DRY=0; SO_DETECTAR=0; ATUALIZAR=0; DESINSTALAR=0; FORCAR=0; HOME_ALVO="$HOME"
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --so-detectar) SO_DETECTAR=1 ;;
    --atualizar) ATUALIZAR=1 ;;
    --desinstalar) DESINSTALAR=1 ;;
    --forcar) FORCAR=1 ;;
    --home) HOME_ALVO="$2"; shift ;;
    *) echo "Opção desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

rodar() {
  if [ "$DRY" = 1 ]; then echo "  [dry-run] $*"; else "$@"; fi
}
SUDO=""; [ "$(id -u)" != 0 ] && SUDO="sudo"

if [ "$DESINSTALAR" = 1 ]; then
  echo "== Removendo o Owly (seus ajustes do AirDrop ficam) =="
  HOME="$HOME_ALVO" python3 "$DETECTOR" desligar || true
  if command -v apt-get >/dev/null 2>&1; then
    rodar $SUDO apt-get remove -y owly || \
      echo "AVISO: não consegui remover pelo apt; veja acima."
  fi
  echo "Pronto. O LocalSend continua funcionando pelo app AirDrop."
  exit 0
fi

echo "== Passo 1: sua placa Wi-Fi tem chance? =="
HOME="$HOME_ALVO" python3 "$DETECTOR" detectar
VEREDITO=$?
echo
if [ "$SO_DETECTAR" = 1 ]; then
  echo "(--so-detectar: nada foi instalado)"
  exit 0
fi
if [ "$VEREDITO" != 0 ] && [ "$FORCAR" = 0 ] && [ "$DRY" = 0 ]; then
  if [ ! -t 0 ]; then
    echo "Diagnóstico não animador e sem terminal pra confirmar."
    echo "Se quiser tentar mesmo assim: ./instalar-airdrop.sh --forcar"
    echo "O plano B (LocalSend) já funciona pelo app AirDrop."
    exit 0
  fi
  printf "O diagnóstico não foi animador. Instalar mesmo assim pra testar? [s/N] "
  read -r RESPOSTA || RESPOSTA=""
  case "$RESPOSTA" in
    s|S|sim|Sim|SIM) echo "Beleza, tentando mesmo assim — sem promessa." ;;
    *) echo "Parando por aqui. O plano B (LocalSend) já funciona:"
       echo "abra o app AirDrop do Computador Retrô e o LocalSend no iPhone/iPad."
       exit 0 ;;
  esac
fi

if command -v owly >/dev/null 2>&1 && [ "$ATUALIZAR" = 0 ]; then
  echo "== Owly já instalado: $(owly --version 2>/dev/null || echo 'versão desconhecida') =="
  echo "   (pra atualizar: ./instalar-airdrop.sh --atualizar)"
else
  echo "== Passo 2: baixando o Owly oficial (github.com/t4t5/owly) =="
  if [ "$(uname -m)" != "x86_64" ]; then
    echo "ERRO: o pacote oficial é pra x86_64 e este PC é $(uname -m)." >&2
    exit 1
  fi
  TMP="$(mktemp -d)"
  trap 'rm -rf "$TMP"' EXIT
  # Pergunta pra API do GitHub qual é o .deb da versão mais nova,
  # em vez de chutar um endereço fixo que envelhece.
  URL=""
  if command -v curl >/dev/null 2>&1; then
    URL="$(curl -fsSL https://api.github.com/repos/t4t5/owly/releases/latest 2>/dev/null \
      | python3 -c 'import json,sys
try:
    dados = json.load(sys.stdin)
    for a in dados.get("assets", []):
        nome = a.get("name", "")
        if nome.startswith("owly_") and nome.endswith("_amd64.deb"):
            print(a["browser_download_url"]); break
except Exception:
    pass' 2>/dev/null || true)"
  fi
  if [ -z "$URL" ]; then
    echo "ERRO: não consegui descobrir o pacote oficial (sem internet?)." >&2
    echo "Baixe manualmente o .deb em https://github.com/t4t5/owly/releases" >&2
    echo "e instale com: sudo apt install ./owly_*_amd64.deb" >&2
    exit 1
  fi
  echo "Pacote oficial: $URL"
  if [ "$DRY" = 1 ]; then
    echo "  [dry-run] curl -fL -o $TMP/owly.deb $URL"
    echo "  [dry-run] $SUDO apt-get install -y $TMP/owly.deb"
  else
    curl -fL --progress-bar -o "$TMP/owly.deb" "$URL" || {
      echo "ERRO: o download falhou. Tente de novo com internet estável." >&2
      exit 1
    }
    echo "== Passo 3: instalando pelo apt (pode pedir sua senha) =="
    $SUDO apt-get install -y "$TMP/owly.deb" || {
      echo "ERRO: o apt não instalou. Veja a mensagem acima;" >&2
      echo "geralmente é dependência ou Mint muito antigo (precisa base Ubuntu 22.04+)." >&2
      exit 1
    }
  fi
fi

# Firewall: sem liberar, o iPhone não enxerga o receptor.
if command -v ufw >/dev/null 2>&1 && \
   $SUDO ufw status 2>/dev/null | grep -qi "Status: active"; then
  echo "== Firewall ativo: liberando o receptor só na interface awdl0 =="
  rodar $SUDO ufw allow in on awdl0 to any port 8771 proto tcp || true
fi

echo
if [ "$DRY" = 1 ]; then
  echo "(dry-run: nada foi alterado)"
  exit 0
fi
echo "== Diagnóstico do próprio Owly =="
owly doctor || true
echo
echo "Pronto. Pra ligar o AirDrop de verdade:"
echo "  Ajustes > AirDrop > AirDrop de verdade (interruptor), ou"
echo "  python3 \"$DETECTOR\" ligar"
echo "No iPhone/iPad, deixe o AirDrop em 'Todos' ou 'Todos por 10"
echo "minutos' — 'somente contatos' exige certificados da Apple e"
echo "nenhuma ferramenta aberta tem isso."
echo "Se a placa não colaborar, o LocalSend continua sendo o plano B."
