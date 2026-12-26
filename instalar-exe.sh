#!/usr/bin/env bash
# Suporte a programas de Windows (.exe) no Computador Retrô.
#
# O detalhe que faz funcionar: o Wine traduz as chamadas do Windows
# para o Linux. Num PC/Codespaces x86_64 ele roda muitos .exe de
# verdade (provado com o instalador oficial do 7-Zip).
# No UTM SE do iPad (ARM64) o .exe de PC ainda precisa de uma camada
# de tradução de processador (box64/box86 ou Hangover): funciona para
# programa simples, mas é mais lento. Jogo pesado tipo FIFA não vem
# incluído e continua improvável no iPad.
#
# 2026-12-26 (relato 18:22, "algo impede instalar"): a janela
# nativa (apps/exe_nativo.py) roda este script via sudo -S e
# mostra cada linha como progresso. Por isso: etapas nomeadas,
# apt sem -qq na instalação, espera visível se outra instalação
# estiver segurando o apt (trava do dpkg nao vira erro mudo) e
# prefixo criado como o usuário de verdade, nunca como root na
# casa dele (arquivo de root no ~/.wine quebrava o próximo clique).
set -u

ARQ="$(uname -m)"
DIR="$(cd "$(dirname "$0")" && pwd)"
echo "Instalando suporte a programas de Windows (.exe)..."
echo "Arquitetura detectada: $ARQ"
echo

# Usuário/casa de verdade mesmo rodando como root (sudo/pkexec):
# o prefixo e as associações são dele, não do root.
USUARIO_REAL=""
HOME_REAL="$HOME"
if [ "$(id -u)" -eq 0 ]; then
  if [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != "root" ]; then
    USUARIO_REAL="$SUDO_USER"
  elif [ -n "${PKEXEC_UID:-}" ]; then
    USUARIO_REAL="$(getent passwd "$PKEXEC_UID" | cut -d: -f1)"
  fi
  if [ -n "$USUARIO_REAL" ]; then
    HOME_REAL="$(getent passwd "$USUARIO_REAL" | cut -d: -f6)"
    [ -n "$HOME_REAL" ] || HOME_REAL="/home/$USUARIO_REAL"
  fi
fi
# Roda um comando como o usuário real (ou direto, sem root).
como_usuario() {
  if [ -n "$USUARIO_REAL" ] && command -v runuser >/dev/null 2>&1; then
    runuser -u "$USUARIO_REAL" -- env HOME="$HOME_REAL" "$@"
  elif [ -n "$USUARIO_REAL" ] && command -v sudo >/dev/null 2>&1; then
    sudo -u "$USUARIO_REAL" env HOME="$HOME_REAL" "$@"
  else
    env HOME="$HOME_REAL" "$@"
  fi
}

SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi

if ! command -v apt-get >/dev/null 2>&1; then
  echo "Este instalador é pra este tipo de sistema. Aqui não deu pra instalar."
  exit 1
fi

# Outra instalação em andamento (atualização ao ligar, loja de
# aplicativos) segura a trava do dpkg: esperar mostrando, em vez
# de falhar com "Could not get lock" e parecer proibido.
if command -v fuser >/dev/null 2>&1; then
  ESPERA=0
  while $SUDO fuser /var/lib/dpkg/lock-frontend >/dev/null 2>&1 \
        || $SUDO fuser /var/lib/apt/lists/lock >/dev/null 2>&1; do
    if [ "$ESPERA" -ge 300 ]; then
      echo "Outra instalação está demorando demais. Espera ela terminar e tenta de novo."
      echo "Espere ela terminar e tente de novo."
      exit 1
    fi
    echo "Outra instalação está em andamento; aguardando ela terminar..."
    sleep 5
    ESPERA=$((ESPERA + 5))
  done
fi

echo "Etapa 1 de 3: atualizando a lista de programas..."
$SUDO apt-get update -qq || true

echo "Etapa 2 de 3: baixando e instalando o suporte a programas do Windows (a parte demorada)..."
FALHOU=0
case "$ARQ" in
  x86_64|amd64)
    # wine64 roda o programa 64-bit; wine32:i386 roda o instalador,
    # que quase sempre é 32-bit (NSIS/Inno). Sem os dois, o .exe
    # nem abre a primeira janela. Esse é o detalhe.
    $SUDO dpkg --add-architecture i386 || true
    $SUDO apt-get update -qq || true
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y \
      --no-install-recommends wine wine64 wine32:i386 || FALHOU=1
    ;;
  aarch64|arm64)
    # Wine ARM64 roda .exe feito para Windows ARM. Para .exe de PC
    # (x86/x64) precisa traduzir o processador: box64 (64-bit) e
    # box86 (32-bit), ou o pacote Hangover (Wine + tradução juntos).
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y \
      --no-install-recommends wine || FALHOU=1
    if apt-cache show box64 >/dev/null 2>&1; then
      DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y box64 || true
    fi
    if apt-cache show box86 >/dev/null 2>&1; then
      DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y box86 || true
    fi
    if ! command -v box64 >/dev/null 2>&1; then
      echo
      echo "Aviso honesto: no iPad, programa de PC sozinho não roda"
      echo ".exe de PC. Instale o Hangover (github.com/AndreRH/hangover,"
      echo "versão Ubuntu arm64) ou o box64/box86 para traduzir o"
      echo "processador. Programa simples tem chance; jogo pesado, não."
    fi
    ;;
  *)
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y \
      --no-install-recommends wine || FALHOU=1
    ;;
esac

if [ "$FALHOU" = "1" ] \
   || { ! command -v wine >/dev/null 2>&1 \
        && ! command -v wine64 >/dev/null 2>&1; }; then
  echo
  echo "Não instalou. Veja as mensagens acima (internet"
  echo "desligada é o motivo mais comum) e tente de novo."
  exit 1
fi

echo "Etapa 3 de 3: preparando tudo e ligando o clique no .exe..."
# Prefixo limpo, sem janelinha de mono/gecko travando a primeira vez
# e sem winemenubuilder varrendo menu (mesmo ambiente do abrir-exe).
# Sempre como o usuário real: prefixo de root na casa dele quebra.
export WINEPREFIX="${WINEPREFIX:-$HOME_REAL/.wine-computador-retro}"
mkdir -p "$WINEPREFIX"
if [ -n "$USUARIO_REAL" ]; then
  chown "$USUARIO_REAL" "$WINEPREFIX" 2>/dev/null || true
fi
# Prefixo novo já nasce enxuto: links antes do wineboot,
# que então não copia ~600 MB de DLLs (medido 2026-12-24:
# nasce com 62 MB em vez de 652 MB). Ver enxugar-prefixo-exe.py.
if [ -f "$DIR/enxugar-prefixo-exe.py" ] \
   && command -v python3 >/dev/null 2>&1; then
  como_usuario python3 "$DIR/enxugar-prefixo-exe.py" --preparar \
    "$WINEPREFIX" || true
fi
como_usuario env WINEPREFIX="$WINEPREFIX" \
  WINEDLLOVERRIDES="mscoree,mshtml=,winemenubuilder.exe=d" \
  WINEDEBUG="-all" wine wineboot --init >/dev/null 2>&1 || true
# Prefixo enxuto: as DLLs copiadas pelo wineboot (medido:
# 690 MB de cópias idênticas às do Wine instalado) viram link
# para o original e o prefixo cai para ~75 MB. Só linka o que
# é idêntico byte a byte; ver enxugar-prefixo-exe.py.
if [ -f "$DIR/enxugar-prefixo-exe.py" ] \
   && command -v python3 >/dev/null 2>&1; then
  como_usuario python3 "$DIR/enxugar-prefixo-exe.py" \
    "$WINEPREFIX" || true
fi
# Clique no .exe ligado já nesta instalação (associação mime),
# como o usuário real. O autoconserto da atualização também
# registra (coordenador), pra quem nunca passa por aqui.
if [ -f "$DIR/associacoes/instalar-associacoes.sh" ]; then
  como_usuario bash "$DIR/associacoes/instalar-associacoes.sh" || true
fi

echo
echo "Pronto! Suporte a .exe instalado ($(wine --version 2>/dev/null || wine64 --version 2>/dev/null))."
echo "Clique num arquivo .exe ou rode: ./abrir-exe programa.exe"
