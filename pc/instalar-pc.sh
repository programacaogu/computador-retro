#!/usr/bin/env bash
# Instalador do Computador Retrô para PC (x86_64) sobre Linux Mint XFCE
# ou Ubuntu. Idempotente: pode rodar de novo sem duplicar nada.
#
# O que ele faz:
#   1. confere arquitetura e memória (avisa, não bloqueia);
#   2. instala as dependências pelo apt, uma por uma (uma que falhar
#      não trava as outras);
#   3. faz backup das configurações que serão alteradas, para o
#      desinstalador conseguir voltar atrás;
#   4. copia os apps para ~/computador-retro (sem apagar arquivos
#      seus: jogos e configurações existentes são preservados);
#   5. aplica o visual MacBook (Dock de vidro, Ilha Dinâmica, barra
#      de menus, tela inicial, Spotlight) como camada sobre o XFCE.
#
# O que ele NÃO faz: não troca a sessão do Mint, não apaga o desktop
# normal (ele continua sendo a saída de emergência), não remove nem
# altera o Bambu Studio nem nenhum outro programa.
#
# Uso:
#   ./instalar-pc.sh              instala de verdade
#   ./instalar-pc.sh --dry-run    só mostra o que faria, sem mexer
#   ./instalar-pc.sh --sem-apt    pula a instalação de dependências
#   ./instalar-pc.sh --com-bambu  instala também o Bambu Studio
#                                 oficial (sem a opção, ele pergunta)
#   ./instalar-pc.sh --com-airdrop  tenta o AirDrop de verdade
#                                 (opcional; depende da placa Wi-Fi)
set -u

AQUI="$(cd "$(dirname "$0")" && pwd)"
# No pacote, este script fica na raiz e o projeto em ./computador-retro.
# Depois de instalado, ele fica em ~/computador-retro/pc e o projeto é
# a pasta de cima.
if [ -d "$AQUI/computador-retro/apps" ]; then
  ORIGEM="$AQUI/computador-retro"
elif [ -d "$AQUI/../apps" ]; then
  ORIGEM="$(cd "$AQUI/.." && pwd)"
else
  echo "ERRO: não achei a pasta do projeto (computador-retro/apps)." >&2
  echo "Rode o instalador de dentro da pasta descompactada do pacote." >&2
  exit 1
fi

DRY=0; SEM_APT=0; COM_BAMBU=0; COM_AIRDROP=0
DESTINO=""; HOME_ALVO="$HOME"
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --sem-apt) SEM_APT=1 ;;
    --com-bambu) COM_BAMBU=1 ;;
    --com-airdrop) COM_AIRDROP=1 ;;
    --destino) DESTINO="$2"; shift ;;
    --home) HOME_ALVO="$2"; shift ;;
    *) echo "Opção desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done
[ -n "$DESTINO" ] || DESTINO="$HOME_ALVO/computador-retro"

rodar() {
  if [ "$DRY" = 1 ]; then echo "  [dry-run] $*"; else "$@"; fi
}

echo "== Computador Retrô para PC =="
echo "Origem : $ORIGEM"
echo "Destino: $DESTINO"
[ "$DRY" = 1 ] && echo "(modo dry-run: nada será alterado)"

# --- 1. conferências ---------------------------------------------------
ARQ="$(uname -m)"
if [ "$ARQ" != "x86_64" ]; then
  echo "AVISO: arquitetura $ARQ (o alvo é x86_64). Os apps são Python,"
  echo "       então devem abrir, mas isso não foi testado."
fi
RAM_KB="$(awk '/^MemTotal:/ {print $2}' /proc/meminfo 2>/dev/null || echo 0)"
RAM_GB=$(( RAM_KB / 1024 / 1024 ))
echo "Memória detectada: cerca de ${RAM_GB} GB"
if [ "$RAM_GB" -lt 4 ]; then
  echo "AVISO HONESTO: com menos de 4 GB o Computador Retrô vai ficar"
  echo "pesado e pode travar junto com o Bambu Studio. O alvo deste"
  echo "pacote é 8 GB de RAM + SSD. Dá pra instalar pra conhecer, mas"
  echo "não espere fluidez antes do upgrade."
fi

# --- 2. dependências ---------------------------------------------------
# python3-numpy: vidro liquido da Dock/Spotlight (sem ele cai
# no vidro de reserva PIL); scrot: captura do fundo do vidro;
# xclip: segura a copia do Spotlight depois que ele fecha
# (sem ele, um segurador python3-tk faz esse papel);
# python3-pil.imagetk: pacote SEPARADO do python3-pil no
# Mint/Debian — sem ele o PIL nao tem ImageTk e os Ajustes
# quebravam ao abrir (PC real do Gustavo, 2026-12-26 15:47)
PACOTES="python3 python3-tk python3-pil python3-pil.imagetk python3-numpy scrot xclip
plank xdotool wmctrl x11-utils
fonts-noto papirus-icon-theme materia-gtk-theme curl xdg-utils
librsvg2-common dconf-cli thunar mousepad xfce4-terminal eog"
if [ "$SEM_APT" = 1 ]; then
  echo "== Dependências puladas (--sem-apt) =="
elif ! command -v apt-get >/dev/null 2>&1; then
  echo "AVISO: apt-get não encontrado. Instale manualmente: $PACOTES"
else
  echo "== Instalando dependências (pode pedir sua senha) =="
  SUDO=""; [ "$(id -u)" != 0 ] && SUDO="sudo"
  rodar $SUDO apt-get update -y || echo "AVISO: apt-get update falhou; seguindo."
  for p in $PACOTES; do
    if dpkg -s "$p" >/dev/null 2>&1; then
      echo "  já tem: $p"
    else
      echo "  instalando: $p"
      rodar $SUDO env DEBIAN_FRONTEND=noninteractive \
        apt-get install -y --no-install-recommends "$p" \
        || echo "  AVISO: não consegui instalar $p; seguindo sem ele."
    fi
  done
fi

# --- 3. backup do que será alterado ------------------------------------
CONF="$HOME_ALVO/.config/computador-retro"
MARCA="$CONF/pc-v1-instalado.json"
ARQUIVOS_CONFIG="
.config/gtk-3.0/settings.ini
.config/gtk-3.0/gtk.css
.config/gtk-4.0/gtk.css
.config/xfce4/terminal/terminalrc
.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml
.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml
.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-screensaver.xml
.config/plank/dock1/settings
.config/autostart/dock-macbook-v9.desktop
.config/autostart/spotlight-atalho.desktop
.config/autostart/muse-spotlight.desktop
.config/autostart/configurar-muse.desktop
.config/autostart/configuracao-inicial.desktop
.config/autostart/ilha-dinamica.desktop
.config/autostart/dock-vigia.desktop
.config/autostart/semaforo-mac.desktop
.config/autostart/barra-menus-macbook.desktop
.config/autostart/painel-escondido.desktop
.config/autostart/tela-inicial-retro.desktop
.config/autostart/atualizacao-automatica.desktop
.config/autostart/guardiao-memoria.desktop
.config/autostart/xfce4-panel.desktop
"
if [ -f "$MARCA" ]; then
  echo "== Já instalado antes: mantendo o backup original =="
  BACKUP="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1])).get('backup',''))" "$MARCA" 2>/dev/null || echo '')"
else
  BACKUP="$CONF/backup-pc-v1/$(date '+%Y%m%d-%H%M%S')"
  echo "== Backup das configurações atuais em: $BACKUP =="
  if [ "$DRY" = 0 ]; then
    mkdir -p "$BACKUP"
    : > "$BACKUP/nao-existiam.txt"
    for rel in $ARQUIVOS_CONFIG; do
      if [ -e "$HOME_ALVO/$rel" ]; then
        mkdir -p "$BACKUP/$(dirname "$rel")"
        cp -a "$HOME_ALVO/$rel" "$BACKUP/$rel"
      else
        echo "$rel" >> "$BACKUP/nao-existiam.txt"
      fi
    done
    if [ -d "$HOME_ALVO/.config/plank/dock1/launchers" ]; then
      mkdir -p "$BACKUP/.config/plank/dock1"
      cp -a "$HOME_ALVO/.config/plank/dock1/launchers" \
            "$BACKUP/.config/plank/dock1/launchers"
    else
      echo ".config/plank/dock1/launchers" >> "$BACKUP/nao-existiam.txt"
    fi
  fi
fi

# --- 4. copiar os apps ---------------------------------------------------
echo "== Copiando os apps para $DESTINO =="
echo "   (arquivos seus que já estiverem lá não são apagados)"
if [ "$DRY" = 0 ]; then
  mkdir -p "$DESTINO"
  if [ "$(cd "$ORIGEM" && pwd)" != "$(cd "$DESTINO" && pwd)" ]; then
    cp -a "$ORIGEM/." "$DESTINO/"
  fi
  chmod +x "$DESTINO"/abrir-* "$DESTINO"/*.sh "$DESTINO"/pc/*.sh "$DESTINO"/pc/*.py \
           "$DESTINO"/apps/*.py 2>/dev/null || true
  mkdir -p "$DESTINO/jogos" "$CONF" "$HOME_ALVO/.config/autostart" \
           "$HOME_ALVO/.local/share/applications"
fi

# --- 5. visual MacBook + autostarts --------------------------------------
echo "== Aplicando o visual MacBook (Dock, Ilha, barra de menus) =="
if [ "$DRY" = 0 ]; then
  HOME="$HOME_ALVO" python3 "$DESTINO/aplicar-visual-macbook-v9.py" \
    "$HOME_ALVO" || echo "AVISO: o visual não aplicou inteiro; veja acima."

  # Tela inicial (ícones sobre a aurora) sobe no login SEM
  # delay: ela é a cortina de aurora que cobre o Mint, e
  # barra/Ilha/Dock esperam o sinal dela no iniciar_autostart
  # (antes: barra 1s, Ilha 2s, Dock 3s sobre o desktop do
  # Mint e a aurora só aos 4s — "apaga e aparece outra tela",
  # relato 2026-12-26 16:07).
  cat > "$HOME_ALVO/.config/autostart/tela-inicial-retro.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Tela inicial do Computador Retrô
Exec=python3 "$DESTINO/apps/iniciar_autostart.py" 0 tela-inicial -- python3 "$DESTINO/apps/abrir_app.py" "$DESTINO/apps/tela_inicial.py"
X-GNOME-Autostart-enabled=true
EOF

  # Painel do Mint escondido JÁ na instalação (não só no
  # autostart de 1s): o xfconf persiste, então no próximo
  # login o painel já nasce escondido em vez de aparecer e
  # sumir. Só com sessão viva do próprio usuário.
  # autohide=2 levantava o painel no hover como segunda dock
  # (relato 2026-12-26 18:22): painel nao roda na sessao Retro
  if [ "$HOME_ALVO" = "$HOME" ]; then
    HOME="$HOME_ALVO" sh "$DESTINO/pc/painel-mint.sh" esconder || true
    bash "$DESTINO/associacoes/instalar-associacoes.sh" || true
  fi

  # Pasta/zip abrem no Retrô, não no Thunar (relato 16:09:
  # "e o Android? apareceria o menu do Linux?"). Antes não
  # havia associação nenhuma pra pasta/compactado — caía no
  # padrão do Mint. O abridor extrai compactado pra uma
  # pasta ao lado (sem sobrescrever) e abre o Arquivos do
  # Retrô já apontando pra ela; pasta abre o Arquivos direto.
  mkdir -p "$HOME_ALVO/.local/share/computador-retro" \
           "$HOME_ALVO/.local/share/xfce4/helpers" \
           "$HOME_ALVO/.config/xfce4"
  cat > "$HOME_ALVO/.local/share/computador-retro/abrir-arquivo-retro.py" <<PYEOF
#!/usr/bin/env python3
"""Pasta/compactado -> Arquivos do Computador Retrô.

Gerado pelo instalar-pc.sh. Compactado é extraído pra uma
pasta ao lado do arquivo (nunca sobrescreve: se já existe,
usa ela) e o Arquivos abre nela. Sem isso o clique caía no
Thunar do Mint."""
import os, subprocess, sys, tarfile, zipfile

DESTINO = "$DESTINO"
ALVO = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")
ALVO = os.path.abspath(os.path.expanduser(ALVO))
PASTA = ALVO if os.path.isdir(ALVO) else os.path.dirname(ALVO)

def _seguro(base, nome):
    destino = os.path.normpath(os.path.join(base, nome))
    return destino if destino.startswith(base + os.sep) else None

def extrair(arquivo):
    nome = os.path.basename(arquivo)
    for sufixo in (".tar.gz", ".tar.bz2", ".tar.xz", ".tgz",
                   ".zip", ".tar"):
        if nome.lower().endswith(sufixo):
            nome = nome[:-len(sufixo)]
            break
    pasta = os.path.join(os.path.dirname(arquivo),
                         nome + " (extraído)")
    if os.path.isdir(pasta) and os.listdir(pasta):
        return pasta
    os.makedirs(pasta, exist_ok=True)
    base = os.path.abspath(pasta)
    try:
        if zipfile.is_zipfile(arquivo):
            with zipfile.ZipFile(arquivo) as z:
                for membro in z.namelist():
                    if _seguro(base, membro):
                        z.extract(membro, base)
        elif tarfile.is_tarfile(arquivo):
            with tarfile.open(arquivo) as t:
                for membro in t.getmembers():
                    if _seguro(base, membro.name):
                        t.extract(membro, base)
        else:
            return None
    except Exception:
        return None
    return pasta

if os.path.isfile(ALVO):
    PASTA = extrair(ALVO) or PASTA
subprocess.Popen(
    ["python3", os.path.join(DESTINO, "apps", "abrir_app.py"),
     os.path.join(DESTINO, "apps", "apps_v9.py"),
     "arquivos", PASTA],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    start_new_session=True)
PYEOF
  cat > "$HOME_ALVO/.local/share/applications/retro-arquivos.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Arquivos
Comment=Arquivos do Computador Retrô
Exec=python3 "$HOME_ALVO/.local/share/computador-retro/abrir-arquivo-retro.py" %f
Icon=$HOME_ALVO/.local/share/icons/liquidglass/apps/128/arquivos.png
MimeType=inode/directory;application/zip;application/x-zip-compressed;application/x-tar;application/gzip;application/x-gzip;application/x-7z-compressed;application/x-rar-compressed;
Categories=Utility;FileManager;
Terminal=false
EOF
  # Gerenciador de arquivos preferido do XFCE (exo-open) também
  # aponta pro Retrô, senão "abrir pasta" de app do sistema
  # continua chamando o Thunar por fora do mimeapps.
  cat > "$HOME_ALVO/.local/share/xfce4/helpers/retro-arquivos.desktop" <<EOF
[Desktop Entry]
Version=1.0
Type=X-XFCE-Helper
Name=Arquivos
X-XFCE-Category=FileManager
X-XFCE-Commands=python3 "$HOME_ALVO/.local/share/computador-retro/abrir-arquivo-retro.py"
X-XFCE-CommandsWithParameter=python3 "$HOME_ALVO/.local/share/computador-retro/abrir-arquivo-retro.py" "%s"
Icon=$HOME_ALVO/.local/share/icons/liquidglass/apps/128/arquivos.png
EOF
  if [ -f "$HOME_ALVO/.config/xfce4/helpers.rc" ]; then
    sed -i '/^FileManager=/d' "$HOME_ALVO/.config/xfce4/helpers.rc"
  fi
  echo "FileManager=retro-arquivos" >> "$HOME_ALVO/.config/xfce4/helpers.rc"
  # mimeapps.list: mescla sem apagar o que já existe (jogos etc.)
  HOME_ALVO="$HOME_ALVO" python3 - <<'PYEOF'
import configparser, os
caminho = os.path.join(os.environ["HOME_ALVO"], ".config",
                       "mimeapps.list")
cfg = configparser.ConfigParser(interpolation=None)
cfg.optionxform = str
if os.path.isfile(caminho):
    cfg.read(caminho, encoding="utf-8")
if not cfg.has_section("Default Applications"):
    cfg.add_section("Default Applications")
for tipo in ("inode/directory", "application/zip",
             "application/x-zip-compressed", "application/x-tar",
             "application/gzip", "application/x-gzip",
             "application/x-7z-compressed",
             "application/x-rar-compressed"):
    cfg.set("Default Applications", tipo, "retro-arquivos.desktop")
os.makedirs(os.path.dirname(caminho), exist_ok=True)
with open(caminho, "w", encoding="utf-8") as f:
    cfg.write(f)
PYEOF
  command -v update-desktop-database >/dev/null 2>&1 \
    && update-desktop-database \
         "$HOME_ALVO/.local/share/applications" 2>/dev/null || true

  # Atualização automática: só instala se o GitHub tiver versão MAIS
  # NOVA que a instalada; nunca rebaixa e nunca apaga jogos/arquivos.
  cat > "$HOME_ALVO/.config/autostart/atualizacao-automatica.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Atualização do Computador Retrô
Exec=python3 "$DESTINO/apps/iniciar_autostart.py" 20 atualizacao -- sh -c "$DESTINO/atualizar-sistema.sh --ao-ligar"
Icon=software-update-available
Terminal=false
X-GNOME-Autostart-enabled=true
EOF

  # Ícones na área de trabalho/menu: abrir e sair (voltar ao Mint).
  cat > "$HOME_ALVO/.local/share/applications/computador-retro-pc.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Computador Retrô
Comment=Abre a tela do Computador Retrô (Dock, Ilha, Spotlight)
Exec="$DESTINO/pc/abrir-computador-retro.sh"
Icon=computer
Terminal=false
Categories=Utility;
EOF
  cat > "$HOME_ALVO/.local/share/applications/computador-retro-sair.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Sair do Computador Retrô (voltar ao Mint)
Comment=Fecha a camada do Computador Retrô e mostra o desktop normal
Exec="$DESTINO/pc/sair-computador-retro.sh"
Icon=system-log-out
Terminal=false
Categories=Utility;
EOF

  mkdir -p "$CONF"
  python3 - "$MARCA" "$DESTINO" "$BACKUP" <<'PY'
import datetime, json, sys
marca, destino, backup = sys.argv[1:4]
try:
    dados = json.load(open(marca, encoding="utf-8"))
except Exception:
    dados = {}
dados.update({"destino": destino, "backup": dados.get("backup") or backup,
              "instalado_em": dados.get("instalado_em") or
              datetime.datetime.now().isoformat(timespec="seconds"),
              "ultima_execucao": datetime.datetime.now().isoformat(timespec="seconds")})
with open(marca, "w", encoding="utf-8") as f:
    json.dump(dados, f, ensure_ascii=False, indent=1)
PY
fi

# --- 5b. memoria: nao travar de vez com pouca RAM -------------------
# Guardiao aos 95% (fecha cache/app parado/.exe ocioso, nunca o app
# em uso) + zram + swap de emergencia + vm tuning. Reaproveita a
# senha do apt; sem apt, so o guardiao (autostart acima) e o aviso.
if [ "$DRY" = 0 ] && [ "$SEM_APT" = 0 ]; then
  echo "== Protecao de memoria (zram + swap + guardiao aos 95%) =="
  "$DESTINO/pc/proteger-memoria.sh" --aplicar \
    || echo "AVISO: protecao de memoria nao aplicou inteira; o guardiao do login continua valendo."
elif [ "$DRY" = 0 ]; then
  echo "== Protecao de memoria: guardiao no login; pra zram/swap rode:"
  echo "   $DESTINO/pc/proteger-memoria.sh --aplicar"
fi

# --- 6. Bambu Studio oficial (opcional) ---------------------------------
# O visual acima refaz os itens da Dock, então se o Bambu já estava
# instalado, os atalhos dele são refeitos aqui pra não sumirem.
if [ "$DRY" = 0 ] && [ -x "$HOME_ALVO/.local/opt/bambu-studio/BambuStudio.AppImage" ]; then
  echo "== Bambu Studio já instalado: refazendo os atalhos dele =="
  "$DESTINO/pc/instalar-bambu.sh" --home "$HOME_ALVO" --so-atalhos || true
elif [ "$COM_BAMBU" = 0 ] && [ "$DRY" = 0 ] && [ -t 0 ]; then
  printf "Instalar também o Bambu Studio oficial agora (baixa cerca de 189 MB)? [s/N] "
  read -r RESPOSTA || RESPOSTA=""
  case "$RESPOSTA" in s|S|sim|Sim|SIM) COM_BAMBU=1 ;; esac
fi
if [ "$COM_BAMBU" = 1 ]; then
  echo "== Instalando o Bambu Studio oficial =="
  if [ "$DRY" = 1 ]; then
    "$ORIGEM/pc/instalar-bambu.sh" --home "$HOME_ALVO" --dry-run || true
  else
    "$DESTINO/pc/instalar-bambu.sh" --home "$HOME_ALVO" \
      || echo "AVISO: o Bambu não instalou agora; rode depois: $DESTINO/pc/instalar-bambu.sh"
  fi
fi

# --- 7. AirDrop de verdade (opcional, depende da placa Wi-Fi) -------
if [ "$COM_AIRDROP" = 1 ]; then
  echo "== AirDrop de verdade: diagnosticando a placa e instalando =="
  if [ "$DRY" = 1 ]; then
    "$ORIGEM/pc/instalar-airdrop.sh" --home "$HOME_ALVO" --dry-run || true
  else
    "$DESTINO/pc/instalar-airdrop.sh" --home "$HOME_ALVO" \
      || echo "AVISO: o AirDrop de verdade não instalou; o LocalSend continua valendo."
  fi
fi

echo
echo "Pronto. Saia e entre de novo na sua conta (ou reinicie) que a tela"
echo "do Computador Retrô abre sozinha sobre o Mint."
echo "Pra abrir agora sem reiniciar: $DESTINO/pc/abrir-computador-retro.sh"
echo "Pra voltar ao desktop normal: ícone 'Sair do Computador Retrô'"
echo "no menu, ou $DESTINO/pc/sair-computador-retro.sh"
echo "Pra desinstalar e restaurar tudo: $DESTINO/pc/desinstalar-pc.sh"
echo "Bambu Studio oficial (instalar/atualizar): $DESTINO/pc/instalar-bambu.sh"
echo "AirDrop de verdade (opcional, depende da placa Wi-Fi):"
echo "  $DESTINO/pc/instalar-airdrop.sh   (só diagnosticar: --so-detectar)"
