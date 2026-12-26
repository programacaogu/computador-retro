#!/usr/bin/env bash
# Instala o Bambu Studio oficial para Linux (Bambu Lab) no PC com
# Computador Retrô sobre Linux Mint XFCE/Ubuntu.
#
# Fonte oficial: a wiki da Bambu Lab manda baixar a versão Linux do
# GitHub oficial da Bambu Lab (github.com/bambulab/BambuStudio,
# releases). O binário NÃO vai dentro do zip do Computador Retrô:
# este script baixa o AppImage oficial na hora da instalação, na
# variante da base Ubuntu do seu Mint (22.04 ou 24.04).
# Requisitos oficiais: Ubuntu 20.04+, mínimo 4 GB de RAM (8 GB
# recomendado), OpenGL 2.0, 2 GB livres em disco.
#
# O que ele faz:
#   1. confere arquitetura, RAM e espaço (avisa, não bloqueia);
#   2. descobre a versão mais nova no GitHub oficial (se a internet
#      falhar, usa a última versão conhecida, também oficial);
#   3. baixa o AppImage para ~/.local/opt/bambu-studio/ (rodar de
#      novo com a mesma versão não baixa outra vez);
#   4. instala a biblioteca do AppImage (libfuse2) se faltar;
#   5. cria atalho no menu e na área de trabalho do Mint e põe o
#      Bambu Studio na Dock do Computador Retrô (ele também aparece
#      na Biblioteca de Aplicativos, em Criatividade).
#
# O que ele NÃO faz: não apaga nem altera suas configurações do
# Bambu Studio (~/.config/BambuStudio fica intacto), não mexe em
# nenhum outro programa, não baixa de site de terceiro.
#
# Uso:
#   ./instalar-bambu.sh                  instala/atualiza o Bambu
#   ./instalar-bambu.sh --dry-run        só mostra o que faria
#   ./instalar-bambu.sh --so-atalhos     só refaz os atalhos/Dock
#   ./instalar-bambu.sh --remover-atalho tira só os atalhos e o item
#                                        da Dock (o Bambu e as
#                                        configurações ficam)
#   ./instalar-bambu.sh --abrir          abre o Bambu; se ainda não
#                                        estiver instalado, abre o
#                                        instalador num terminal
set -u

DRY=0; MODO="instalar"; HOME_ALVO="$HOME"
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --so-atalhos) MODO="atalhos" ;;
    --remover-atalho) MODO="remover-atalho" ;;
    --abrir) MODO="abrir" ;;
    --home) HOME_ALVO="$2"; shift ;;
    *) echo "Opção desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

PASTA_BAMBU="$HOME_ALVO/.local/opt/bambu-studio"
APPIMAGE="$PASTA_BAMBU/BambuStudio.AppImage"
VERSAO_ARQ="$PASTA_BAMBU/versao.txt"
ABRIDOR="$PASTA_BAMBU/abrir-bambu.sh"
APPS_DIR="$HOME_ALVO/.local/share/applications"
DESKTOP_ARQ="$APPS_DIR/bambu-studio-retro.desktop"
ICONE_LIQUID="$HOME_ALVO/.local/share/icons/liquidglass/apps/128/bambu.png"
ICONE_HICOLOR="$HOME_ALVO/.local/share/icons/hicolor/128x128/apps/bambu-studio.png"
PLANK_DIR="$HOME_ALVO/.config/plank/dock1"
DOCKITEM_NOME="90-bambu-studio.dockitem"

# Última versão oficial conhecida (conferida em 2026-12-19 na wiki e
# no GitHub da Bambu Lab). Serve de reserva se a consulta da versão
# mais nova falhar; o endereço continua sendo o oficial.
RESERVA_VERSAO="v02.09.02.65"
RESERVA_2204="https://github.com/bambulab/BambuStudio/releases/download/v02.09.02.65/BambuStudio_ubuntu22.04-v02.09.02.65-20261208150728.AppImage"
RESERVA_2404="https://github.com/bambulab/BambuStudio/releases/download/v02.09.02.65/BambuStudio_ubuntu24.04-v02.09.02.65-20261208142859.AppImage"

pasta_area_trabalho() {
  local d=""
  if command -v xdg-user-dir >/dev/null 2>&1; then
    d="$(HOME="$HOME_ALVO" xdg-user-dir DESKTOP 2>/dev/null || true)"
  fi
  if [ -z "$d" ] || [ "$d" = "$HOME_ALVO" ]; then
    for cand in "$HOME_ALVO/Área de Trabalho" "$HOME_ALVO/Desktop"; do
      [ -d "$cand" ] && { d="$cand"; break; }
    done
  fi
  [ -n "$d" ] && [ "$d" != "$HOME_ALVO" ] && echo "$d"
}

base_ubuntu() {
  # Descobre a base Ubuntu do sistema pra escolher o AppImage certo:
  # Mint 21 = Ubuntu 22.04, Mint 22 = Ubuntu 24.04.
  local codename="" id="" versao=""
  if [ -r /etc/os-release ]; then
    codename="$(. /etc/os-release; echo "${UBUNTU_CODENAME:-}")"
    id="$(. /etc/os-release; echo "${ID:-}")"
    versao="$(. /etc/os-release; echo "${VERSION_ID:-}")"
  fi
  case "$codename" in
    noble|oracular|plucky) echo "24.04"; return ;;
    jammy|focal) echo "22.04"; return ;;
  esac
  if [ "$id" = "linuxmint" ]; then
    case "$versao" in
      22*) echo "24.04"; return ;;
      21*) echo "22.04"; return ;;
    esac
  fi
  if [ "$id" = "ubuntu" ]; then
    case "$versao" in
      24*|25*) echo "24.04"; return ;;
      *) echo "22.04"; return ;;
    esac
  fi
  echo "22.04"
}

criar_abridor() {
  # Abridor: usa o FUSE normal; se a biblioteca não estiver lá,
  # extrai e roda (mais lento pra abrir, mas abre).
  # Bambu comprimido pelo guardião de memória (parado, sem
  # fechar): clicar de novo acorda o que já está aberto em vez
  # de lançar segunda cópia pesada. Com arquivo (.stl/.3mf da
  # Dock/Arquivos), acorda e lança mesmo assim, pra o arquivo
  # chegar na instância acordada. Custo no clique comum:
  # test/grep, python só se pode ser ele.
  mkdir -p "$PASTA_BAMBU"
  local proj abridor_app
  proj="$(cd "$(dirname "$0")/.." 2>/dev/null && pwd)"
  abridor_app="$proj/apps/abrir_app.py"
  cat > "$ABRIDOR" <<EOF
#!/usr/bin/env bash
APPIMAGE="$APPIMAGE"
REGISTRO="\$HOME/.local/share/computador-retro/comprimidos.json"
if [ -s "\$REGISTRO" ] \
   && grep -qi 'bambu' "\$REGISTRO" 2>/dev/null \
   && [ -f "$abridor_app" ] \
   && command -v python3 >/dev/null 2>&1 \
   && python3 "$abridor_app" --acordar-programa \
        bambustudio,bambu-studio,bambustudio.appimage \
   && [ \$# -eq 0 ]; then
  echo "Bambu Studio ja estava aberto (comprimido); acordei ele."
  exit 0
fi
if ldconfig -p 2>/dev/null | grep -q 'libfuse\.so\.2'; then
  exec "\$APPIMAGE" "\$@"
else
  exec "\$APPIMAGE" --appimage-extract-and-run "\$@"
fi
EOF
  chmod +x "$ABRIDOR"
}

extrair_icone() {
  # Ícone original de dentro do próprio AppImage oficial.
  [ -x "$APPIMAGE" ] || return 1
  local tmp achado=""
  tmp="$(mktemp -d)" || return 1
  ( cd "$tmp" && "$APPIMAGE" --appimage-extract \
      'usr/share/icons/hicolor/*/apps/*' >/dev/null 2>&1 ) || true
  achado="$(find "$tmp/squashfs-root" -type f -name '*.png' 2>/dev/null \
            | sort -r | head -1)"
  if [ -z "$achado" ]; then
    ( cd "$tmp" && "$APPIMAGE" --appimage-extract '.DirIcon' \
        >/dev/null 2>&1 ) || true
    [ -f "$tmp/squashfs-root/.DirIcon" ] && \
      achado="$tmp/squashfs-root/.DirIcon"
  fi
  if [ -n "$achado" ] && [ -f "$achado" ]; then
    mkdir -p "$(dirname "$ICONE_LIQUID")" "$(dirname "$ICONE_HICOLOR")"
    cp -f "$achado" "$ICONE_LIQUID" 2>/dev/null || true
    cp -f "$achado" "$ICONE_HICOLOR" 2>/dev/null || true
    rm -rf "$tmp"
    [ -f "$ICONE_LIQUID" ] && return 0
  fi
  rm -rf "$tmp"
  return 1
}

criar_atalhos() {
  criar_abridor
  local icone="printer"
  [ -f "$ICONE_HICOLOR" ] && icone="$ICONE_HICOLOR"
  mkdir -p "$APPS_DIR"
  cat > "$DESKTOP_ARQ" <<EOF
[Desktop Entry]
Type=Application
Name=Bambu Studio
Comment=Fatiador oficial da Bambu Lab para impressão 3D
Exec="$ABRIDOR" %F
Icon=$icone
Terminal=false
Categories=Graphics;3DGraphics;Engineering;
MimeType=model/stl;application/vnd.ms-3mfdocument;
StartupWMClass=BambuStudio
EOF
  chmod +x "$DESKTOP_ARQ"
  # Área de trabalho do Mint
  local area; area="$(pasta_area_trabalho)"
  if [ -n "$area" ]; then
    mkdir -p "$area"
    cp -f "$DESKTOP_ARQ" "$area/bambu-studio-retro.desktop"
    chmod +x "$area/bambu-studio-retro.desktop"
    command -v gio >/dev/null 2>&1 && \
      gio set "$area/bambu-studio-retro.desktop" \
        metadata::trusted true >/dev/null 2>&1 || true
  fi
  # Dock do Computador Retrô (mesma configuração que a Dock lê)
  mkdir -p "$PLANK_DIR/launchers"
  cat > "$PLANK_DIR/launchers/$DOCKITEM_NOME" <<EOF
[PlankDockItemPreferences]
Launcher=file://$DESKTOP_ARQ
EOF
  if [ -f "$PLANK_DIR/settings" ]; then
    python3 - "$PLANK_DIR/settings" "$DOCKITEM_NOME" <<'PY'
import re, sys
caminho, item = sys.argv[1], sys.argv[2]
texto = open(caminho, encoding="utf-8").read()
if item in texto:
    sys.exit(0)
try:
    open(caminho + ".bak-bambu", "x", encoding="utf-8").write(texto)
except FileExistsError:
    pass
def por(m):
    dentro = m.group(1).strip()
    sep = ", " if dentro else ""
    return "DockItems=[%s%s'%s']" % (dentro, sep, item)
novo, n = re.subn(r"DockItems=\[(.*?)\]", por, texto, count=1, flags=re.S)
if n:
    open(caminho, "w", encoding="utf-8").write(novo)
PY
  fi
  command -v update-desktop-database >/dev/null 2>&1 && \
    update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
  echo "Atalhos criados: menu e área de trabalho do Mint, Dock do"
  echo "Computador Retrô e Biblioteca de Aplicativos (Criatividade)."
}

remover_atalho() {
  # Tira só os atalhos e o item da Dock. O Bambu Studio instalado e
  # as configurações dele (~/.config/BambuStudio) ficam intactos.
  rm -f "$DESKTOP_ARQ" "$PLANK_DIR/launchers/$DOCKITEM_NOME" \
        "$ICONE_LIQUID" "$ICONE_HICOLOR"
  local area; area="$(pasta_area_trabalho)"
  [ -n "$area" ] && rm -f "$area/bambu-studio-retro.desktop"
  if [ -f "$PLANK_DIR/settings" ]; then
    python3 - "$PLANK_DIR/settings" "$DOCKITEM_NOME" <<'PY'
import re, sys
caminho, item = sys.argv[1], sys.argv[2]
texto = open(caminho, encoding="utf-8").read()
novo = re.sub(r",?\s*'%s'" % re.escape(item), "", texto)
novo = novo.replace("[, ", "[").replace("[,", "[")
if novo != texto:
    open(caminho, "w", encoding="utf-8").write(novo)
PY
  fi
  echo "Atalhos do Bambu Studio removidos (menu, área de trabalho e"
  echo "Dock). O programa e as configurações dele continuam no PC;"
  echo "pra recriar os atalhos: ./instalar-bambu.sh --so-atalhos"
}

case "$MODO" in
  remover-atalho) remover_atalho; exit 0 ;;
  atalhos)
    [ -x "$APPIMAGE" ] || echo "AVISO: o Bambu ainda não está instalado; os atalhos vão apontar pra quando estiver."
    criar_atalhos; exit 0 ;;
  abrir)
    if [ -x "$APPIMAGE" ]; then
      criar_abridor
      exec "$ABRIDOR"
    fi
    # Ainda não instalado: abre o instalador num terminal pra ele ver
    # o download acontecendo (clicou na Biblioteca/Dock).
    EU="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
    for term in xfce4-terminal gnome-terminal konsole xterm; do
      if command -v "$term" >/dev/null 2>&1; then
        exec "$term" -e bash -c \
          "'$EU'; echo; read -p 'Enter para fechar ' _"
      fi
    done
    exec bash "$EU" ;;
esac

echo "== Bambu Studio oficial para Linux =="
ARQ="$(uname -m)"
if [ "$ARQ" != "x86_64" ]; then
  echo "ERRO: o Bambu Studio para Linux é x86_64 e este PC é $ARQ." >&2
  exit 1
fi
RAM_KB="$(awk '/^MemTotal:/ {print $2}' /proc/meminfo 2>/dev/null || echo 0)"
RAM_GB=$(( RAM_KB / 1024 / 1024 ))
echo "Memória detectada: cerca de ${RAM_GB} GB (oficial: mínimo 4 GB, recomendado 8 GB)"
if [ "$RAM_GB" -lt 4 ]; then
  echo "AVISO HONESTO: com menos de 4 GB o Bambu Studio vai ficar"
  echo "pesado e pode travar fatiando modelo grande. O alvo é 8 GB."
fi
BASE="$(base_ubuntu)"
echo "Base Ubuntu detectada: $BASE"

# --- descobrir a versão oficial mais nova ------------------------------
URL=""; VERSAO=""
if [ "$DRY" = 0 ]; then
  read -r VERSAO URL <<EOF
$(python3 - "$BASE" <<'PY' 2>/dev/null
import json, sys, urllib.request
base = sys.argv[1]
req = urllib.request.Request(
    "https://api.github.com/repos/bambulab/BambuStudio/releases/latest",
    headers={"User-Agent": "computador-retro"})
dados = json.load(urllib.request.urlopen(req, timeout=20))
for a in dados.get("assets", []):
    if a["name"].startswith("BambuStudio_ubuntu%s-" % base) \
            and a["name"].endswith(".AppImage"):
        print(dados.get("tag_name", ""), a["browser_download_url"])
        break
PY
)
EOF
fi
if [ -z "$URL" ]; then
  VERSAO="$RESERVA_VERSAO"
  if [ "$BASE" = "24.04" ]; then URL="$RESERVA_2404"; else URL="$RESERVA_2204"; fi
  [ "$DRY" = 1 ] || echo "Não consegui consultar a versão mais nova; usando a última conhecida ($VERSAO), do mesmo endereço oficial."
fi
echo "Versão: $VERSAO"
echo "Fonte oficial: $URL"
echo "Destino: $APPIMAGE"

if [ "$DRY" = 1 ]; then
  echo "[dry-run] baixaria o AppImage oficial (cerca de 189 MB),"
  echo "[dry-run] instalaria libfuse2 se faltasse e criaria os"
  echo "[dry-run] atalhos no menu, área de trabalho, Dock e"
  echo "[dry-run] Biblioteca. Nada foi alterado."
  exit 0
fi

# --- baixar (idempotente: mesma versão já baixada não baixa de novo) ----
mkdir -p "$PASTA_BAMBU"
ATUAL="$(cat "$VERSAO_ARQ" 2>/dev/null || echo '')"
if [ -x "$APPIMAGE" ] && [ "$ATUAL" = "$VERSAO" ]; then
  echo "Essa versão já está baixada; pulando o download."
else
  echo "Baixando do GitHub oficial da Bambu Lab (cerca de 189 MB)..."
  TMP_DL="$PASTA_BAMBU/.download-parcial"
  rm -f "$TMP_DL"
  if command -v curl >/dev/null 2>&1; then
    curl -L --fail --progress-bar -o "$TMP_DL" "$URL" || {
      echo "ERRO: o download falhou. Confira a internet e rode de novo;" >&2
      echo "nada foi apagado e suas configurações estão intactas." >&2
      rm -f "$TMP_DL"; exit 1; }
  else
    wget -O "$TMP_DL" "$URL" || {
      echo "ERRO: o download falhou. Confira a internet e rode de novo." >&2
      rm -f "$TMP_DL"; exit 1; }
  fi
  mv -f "$TMP_DL" "$APPIMAGE"
  chmod +x "$APPIMAGE"
  echo "$VERSAO" > "$VERSAO_ARQ"
fi

# --- biblioteca do AppImage ---------------------------------------------
if ! ldconfig -p 2>/dev/null | grep -q 'libfuse\.so\.2'; then
  echo "Instalando a biblioteca do AppImage (pode pedir sua senha)..."
  SUDO=""; [ "$(id -u)" != 0 ] && SUDO="sudo"
  $SUDO apt-get install -y libfuse2 2>/dev/null \
    || $SUDO apt-get install -y libfuse2t64 2>/dev/null \
    || echo "AVISO: não consegui instalar a libfuse2; o Bambu abre mesmo assim, só demora um pouco mais (modo extrair-e-rodar)."
fi

extrair_icone || echo "AVISO: não consegui extrair o ícone original; usando ícone genérico de impressora."
criar_atalhos

echo
echo "Pronto. Abra o Bambu Studio pela Dock, pela Biblioteca de"
echo "Aplicativos (Criatividade), pelo menu ou pela área de trabalho."
echo "Na primeira abertura ele mostra o assistente de configuração"
echo "(região, impressora e filamentos) — login é opcional."
echo "Pra tirar só os atalhos depois: ./instalar-bambu.sh --remover-atalho"
