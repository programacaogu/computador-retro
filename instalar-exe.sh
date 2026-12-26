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
set -u

ARQ="$(uname -m)"
echo "Instalando suporte a programas de Windows (.exe)..."
echo "Arquitetura detectada: $ARQ"
echo

SUDO=""
if [ "$(id -u)" -ne 0 ]; then SUDO="sudo"; fi

if ! command -v apt-get >/dev/null 2>&1; then
  echo "Este instalador é para Ubuntu/Debian (apt). Sistema sem apt detectado."
  exit 1
fi

$SUDO apt-get update -qq || true

case "$ARQ" in
  x86_64|amd64)
    # wine64 roda o programa 64-bit; wine32:i386 roda o instalador,
    # que quase sempre é 32-bit (NSIS/Inno). Sem os dois, o .exe
    # nem abre a primeira janela. Esse é o detalhe.
    $SUDO dpkg --add-architecture i386 || true
    $SUDO apt-get update -qq || true
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y \
      --no-install-recommends wine wine64 wine32:i386
    ;;
  aarch64|arm64)
    # Wine ARM64 roda .exe feito para Windows ARM. Para .exe de PC
    # (x86/x64) precisa traduzir o processador: box64 (64-bit) e
    # box86 (32-bit), ou o pacote Hangover (Wine + tradução juntos).
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y \
      --no-install-recommends wine || true
    if apt-cache show box64 >/dev/null 2>&1; then
      DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y box64 || true
    fi
    if apt-cache show box86 >/dev/null 2>&1; then
      DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y box86 || true
    fi
    if ! command -v box64 >/dev/null 2>&1; then
      echo
      echo "Aviso honesto: no UTM SE (ARM64) o Wine sozinho não roda"
      echo ".exe de PC. Instale o Hangover (github.com/AndreRH/hangover,"
      echo "versão Ubuntu arm64) ou o box64/box86 para traduzir o"
      echo "processador. Programa simples tem chance; jogo pesado, não."
    fi
    ;;
  *)
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y \
      --no-install-recommends wine || true
    ;;
esac

# Prefixo limpo, sem janelinha de mono/gecko travando a primeira vez
# e sem winemenubuilder varrendo menu (mesmo ambiente do abrir-exe).
export WINEPREFIX="${WINEPREFIX:-$HOME/.wine-computador-retro}"
export WINEDLLOVERRIDES="mscoree,mshtml=,winemenubuilder.exe=d"
export WINEDEBUG="-all"
mkdir -p "$WINEPREFIX"
if command -v wine >/dev/null 2>&1; then
  # Prefixo novo já nasce enxuto: links antes do wineboot,
  # que então não copia ~600 MB de DLLs (medido 2026-12-24:
  # nasce com 62 MB em vez de 652 MB). Ver enxugar-prefixo-exe.py.
  DIR_PRE="$(cd "$(dirname "$0")" && pwd)"
  if [ -f "$DIR_PRE/enxugar-prefixo-exe.py" ] \
     && command -v python3 >/dev/null 2>&1; then
    python3 "$DIR_PRE/enxugar-prefixo-exe.py" --preparar \
      "$WINEPREFIX" || true
  fi
  wine wineboot --init >/dev/null 2>&1 || true
  # Prefixo enxuto: as DLLs copiadas pelo wineboot (medido:
  # 690 MB de cópias idênticas às do Wine instalado) viram link
  # para o original e o prefixo cai para ~75 MB. Só linka o que
  # é idêntico byte a byte; ver enxugar-prefixo-exe.py.
  DIR="$(cd "$(dirname "$0")" && pwd)"
  if [ -f "$DIR/enxugar-prefixo-exe.py" ] \
     && command -v python3 >/dev/null 2>&1; then
    python3 "$DIR/enxugar-prefixo-exe.py" "$WINEPREFIX" || true
  fi
  echo
  echo "Pronto! Suporte a .exe instalado ($(wine --version 2>/dev/null))."
  echo "Clique num arquivo .exe ou rode: ./abrir-exe programa.exe"
else
  echo
  echo "O Wine não ficou disponível. Veja as mensagens acima e tente de novo"
  echo "com internet ligada."
  exit 1
fi
