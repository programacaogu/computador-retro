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
#   4. instala TODAS as bibliotecas do Bambu de uma vez, numa
#      transacao so (nunca uma por uma, relato 2026-12-26 19:40);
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
#   ./instalar-bambu.sh --abrir [arq]    abre o Bambu pelo abridor
#                                        robusto; se não abrir, ele
#                                        mostra janela de erro com
#                                        motivo e conserto em 1 clique
#   ./instalar-bambu.sh --reinstalar     baixa de novo mesmo se a
#                                        versão for a mesma (conserto
#                                        de download cortado/corrompido)
set -u

DRY=0; MODO="instalar"; HOME_ALVO="$HOME"; REINSTALAR=0; ARGS_ABRIR=()
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --so-atalhos) MODO="atalhos" ;;
    --remover-atalho) MODO="remover-atalho" ;;
    --reinstalar) REINSTALAR=1 ;;
    --abrir) MODO="abrir"; shift; ARGS_ABRIR=("$@"); break ;;
    --home) HOME_ALVO="$2"; shift ;;
    *) echo "Opção desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

PASTA_BAMBU="$HOME_ALVO/.local/opt/bambu-studio"
APPIMAGE="$PASTA_BAMBU/BambuStudio.AppImage"
VERSAO_ARQ="$PASTA_BAMBU/versão.txt"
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
  local codename="" id="" versão=""
  if [ -r /etc/os-release ]; then
    codename="$(. /etc/os-release; echo "${UBUNTU_CODENAME:-}")"
    id="$(. /etc/os-release; echo "${ID:-}")"
    versão="$(. /etc/os-release; echo "${VERSION_ID:-}")"
  fi
  case "$codename" in
    noble|oracular|plucky) echo "24.04"; return ;;
    jammy|focal) echo "22.04"; return ;;
  esac
  if [ "$id" = "linuxmint" ]; then
    case "$versão" in
      22*) echo "24.04"; return ;;
      21*) echo "22.04"; return ;;
    esac
  fi
  if [ "$id" = "ubuntu" ]; then
    case "$versão" in
      24*|25*) echo "24.04"; return ;;
      *) echo "22.04"; return ;;
    esac
  fi
  echo "22.04"
}

criar_abridor() {
  # Abridor robusto (2026-12-26 18:22: "Bambu nao abre" e nenhum
  # aviso -- a Dock/Biblioteca lancam com stderr no /dev/null, entao
  # o antigo `exec AppImage` falhava em silêncio total). O abridor
  # novo confere arquivo/permissão, acorda o comprimido, tenta
  # normal -> extraido (sem FUSE) -> gráfico por software, registra
  # tudo em ~/.local/share/computador-retro/bambu-studio.log e, se
  # nada abrir, mostra janela de erro com motivo e conserto em
  # 1 clique. Quem ja tem o abridor antigo na Dock so recebe este
  # quando criar_abridor roda de novo (--so-atalhos, --abrir ou
  # reinstalar): o atualizador precisa chamar --so-atalhos se o
  # AppImage existir.
  mkdir -p "$PASTA_BAMBU"
  local proj instalador abridor_app
  proj="$(cd "$(dirname "$0")/.." 2>/dev/null && pwd)"
  instalador="$proj/pc/instalar-bambu.sh"
  abridor_app="$proj/apps/abrir_app.py"
  cat > "$ABRIDOR" <<'EOF_ABRIDOR'
#!/usr/bin/env bash
# Abridor do Bambu Studio — gerado por pc/instalar-bambu.sh.
# NUNCA falha em silêncio (bug 2026-12-26 18:22: clicar na Dock e
# nada acontecer, sem nenhum aviso). O que ele faz:
#   1. confere o arquivo (existe? e o AppImage mesmo, e nao o .exe
#      ou o .zip dos Downloads? tem permissão de execução?);
#   2. acorda o Bambu comprimido pelo guardião de memória, se for
#      o caso, em vez de lancar segunda copia pesada;
#   3. tenta abrir do jeito normal (FUSE); se cair na hora, tenta
#      extraido (sem FUSE, extrai uma vez e reaproveita); se cair
#      de novo com cara de placa de vídeo/OpenGL, tenta com
#      renderização por software (a Intel G33/G31 do PC e antiga);
#   4. se nada abrir, mostra JANELA DE ERRO com o motivo em
#      portugues e um botão de conserto em 1 clique.
# Tudo fica registrado em ~/.local/share/computador-retro/
# bambu-studio.log (a Dock/Biblioteca lancam com a saída no lixo,
# entao o registro e o único lugar onde o erro aparece).
APPIMAGE="@APPIMAGE@"
INSTALADOR="@INSTALADOR@"
ABRIR_APP="@ABRIR_APP@"
CASA="@CASA@"
PASTA="$(dirname "$APPIMAGE")"
EXTRAIDO="$PASTA/extraido"
LOG_DIR="$CASA/.local/share/computador-retro"
LOG="$LOG_DIR/bambu-studio.log"
ESPERA="${BAMBU_ESPERA:-20}"
EU="$(readlink -f "$0" 2>/dev/null || echo "$0")"
mkdir -p "$LOG_DIR" 2>/dev/null || { LOG_DIR="/tmp"; LOG="/tmp/bambu-studio.log"; }
if [ -f "$LOG" ] && [ "$(stat -c%s "$LOG" 2>/dev/null || echo 0)" -gt 1048576 ]; then
  mv -f "$LOG" "$LOG.1" 2>/dev/null || true
fi
registrar() { printf '%s %s\n' "$(date '+%F %T' 2>/dev/null)" "$*" >>"$LOG" 2>/dev/null; }

# TODAS as dependencias conhecidas do Bambu Studio Linux no
# Mint/Ubuntu, grupos separados por ; e alternativas por | (o nome
# certo muda entre Mint 21/22, ex. libfuse2 x libfuse2t64). Elas sao
# instaladas TODAS de uma vez, numa transacao so do apt -- nunca
# uma biblioteca por clique (relato 2026-12-26 19:40: "tu quer que
# eu aperte pra instalar uma por uma?").
DEPS_TODAS="libfuse2t64|libfuse2;libwebkit2gtk-4.1-0|libwebkit2gtk-4.0-37;libsoup-3.0-0|libsoup2.4-1;libgtk-3-0t64|libgtk-3-0;libegl1;libgl1;libcurl4t64|libcurl4;libssl3t64|libssl3;libgstreamer1.0-0;libgstreamer-plugins-base1.0-0;libasound2t64|libasound2;libxkbcommon0;libdbus-1-3;libfontconfig1;libfreetype6;libpng16-16t64|libpng16-16;libjpeg-turbo8;libtiff6|libtiff5;libwebp7|libwebp6;libsecret-1-0;libnotify4;libayatana-appindicator3-1|libappindicator3-1;libusb-1.0-0;libudev1"
# Sonames correspondentes (alternativas por |): se algum grupo nao
# aparece no ldconfig, o abridor instala o conjunto inteiro ANTES
# de tentar abrir, em vez de abrir, cair, pedir uma, abrir, cair...
SONAMES="libfuse.so.2 libwebkit2gtk-4.1.so.0|libwebkit2gtk-4.0.so.37 libsoup-3.0.so.0|libsoup-2.4.so.1 libgtk-3.so.0 libEGL.so.1 libGL.so.1 libcurl.so.4 libssl.so.3|libssl.so.1.1 libgstreamer-1.0.so.0 libasound.so.2 libxkbcommon.so.0 libdbus-1.so.3 libfontconfig.so.1 libfreetype.so.6 libpng16.so.16 libjpeg.so.8 libsecret-1.so.0 libnotify.so.4 libusb-1.0.so.0"

# Argumentos: tira codigos de campo .desktop que uma Dock antiga
# possa mandar literais ("%F" não é arquivo) e mantem os arquivos.
ARGS=()
for a in "$@"; do
  case "$a" in
    %f|%F|%u|%U|%d|%D|%n|%N|%i|%c|%k|%v|%m) registrar "argumento fantasma ignorado: $a" ;;
    *) ARGS+=("$a") ;;
  esac
done
registrar "clique: modo forcado='${BAMBU_MODO:-}' arquivos=${#ARGS[@]}"

# --- instalar biblioteca faltando: janela nativa ------------------
# BAMBU_INSTALAR_PACOTES = grupos separados por ;, alternativas
# por | (ex.: "libfuse2t64|libfuse2"). Escolhe o nome que EXISTE
# nesta distro (apt-cache policy), instala com senha so em
# memoria e progresso visivel, VERIFICA (dpkg/ldconfig) e so
# entao reabre o Bambu. Falha mostra o erro real do apt e NAO
# volta ao mesmo botao sem dizer o que aconteceu.
if [ -n "${BAMBU_INSTALAR_PACOTES:-}" ]; then
  registrar "instalador de biblioteca: $BAMBU_INSTALAR_PACOTES"
  python3 - "$BAMBU_INSTALAR_PACOTES" "$LOG" <<'PY_INSTALADOR'
import os, queue, subprocess, sys, threading
grupos_txt, log = sys.argv[1], sys.argv[2]
grupos = [[a.strip() for a in g.split("|") if a.strip()]
          for g in grupos_txt.split(";") if g.strip()]
SUDO = os.environ.get("BAMBU_SUDO_BIN", "sudo")
APT = os.environ.get("BAMBU_APT_BIN", "apt-get")
APTCACHE = os.environ.get("BAMBU_APT_CACHE_BIN", "apt-cache")
DPKG = os.environ.get("BAMBU_DPKG_BIN", "dpkg-query")
LDCONFIG = os.environ.get("BAMBU_LDCONFIG_BIN", "ldconfig")
def registrar(msg):
    try:
        with open(log, "a", encoding="utf-8") as f:
            f.write("instalador: %s\n" % msg)
    except Exception:
        pass
try:
    import tkinter as tk
except Exception:
    print("Sem janela gráfica para pedir a senha.", file=sys.stderr)
    sys.exit(2)
fila = queue.Queue()
resultado = {"codigo": 2}
raiz = tk.Tk()
raiz.title("Instalar as bibliotecas do Bambu Studio")
raiz.configure(bg="#f5f5f7")
raiz.attributes("-topmost", True)
nomes = ", ".join(" ou ".join(g) for g in grupos)
tk.Label(raiz, text="Instalar todas as bibliotecas de uma vez",
         font=("Sans", 15, "bold"), bg="#f5f5f7",
         fg="#1d1d1f").pack(anchor="w", padx=20, pady=(16, 4))
tk.Label(raiz, text="O Bambu Studio precisa destas bibliotecas: "
         "%s. Vou instalar TODAS as que faltam de uma vez, numa "
         "transação só, com o nome certo para este Mint, conferir "
         "se entraram de verdade e abrir o Bambu em seguida. "
         "Nada de instalar uma por uma." % nomes,
         font=("Sans", 11), wraplength=520, justify="left",
         bg="#f5f5f7", fg="#1d1d1f").pack(anchor="w", padx=20, pady=4)
tk.Label(raiz, text="Sua senha do PC (fica só na memória):",
         font=("Sans", 11), bg="#f5f5f7",
         fg="#1d1d1f").pack(anchor="w", padx=20, pady=(10, 2))
senha = tk.Entry(raiz, show="\u2022", font=("Sans", 12), width=34)
senha.pack(anchor="w", padx=20)
senha.focus_set()
estado = tk.Label(raiz, text="", font=("Sans", 11), wraplength=520,
                  justify="left", bg="#f5f5f7", fg="#1d1d1f")
estado.pack(anchor="w", padx=20, pady=(10, 2))
saida = tk.Text(raiz, height=9, width=64, font=("Monospace", 8),
                bg="#ececf0", fg="#333336", state="disabled")
saida.pack(padx=20, pady=4)
botoes = tk.Frame(raiz, bg="#f5f5f7")
botoes.pack(anchor="e", padx=20, pady=(8, 16))
def mostrar_linha(linha):
    saida.configure(state="normal")
    saida.insert("end", linha + "\n")
    saida.see("end")
    saida.configure(state="disabled")
def rodar(cmd, senha_txt, rotulo):
    fila.put(("estado", rotulo))
    registrar("rodando: %s" % " ".join(cmd))
    env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True,
                                env=env)
    except Exception as e:
        fila.put(("linha", "Não consegui rodar %s: %s" % (cmd[0], e)))
        return 127
    try:
        proc.stdin.write(senha_txt + "\n")
        proc.stdin.close()
    except Exception:
        pass
    ultimas = []
    for linha in proc.stdout:
        linha = linha.rstrip()
        if linha:
            ultimas.append(linha)
            fila.put(("linha", linha))
    proc.wait()
    registrar("%s terminou com codigo %s" % (cmd[1] if len(cmd) > 1 else cmd[0], proc.returncode))
    return proc.returncode, ultimas
def gravar_erro_permanente(causa, ultimas):
    # Mesmo registro dos Ajustes > Atualizações (relato 20:08:
    # erro do apt sumiu ao fechar a tela). Fechar esta janela
    # não apaga o erro; sucesso apaga.
    import datetime, json
    pasta = os.path.expanduser("~/.config/computador-retro")
    try:
        os.makedirs(pasta, exist_ok=True)
        dados = {"quando": datetime.datetime.now().strftime(
                     "%Y-%m-%d %H:%M"),
                 "causa": causa,
                 "detalhe_apt": "\n".join((ultimas or [])[-12:]),
                 "faltou": "bibliotecas do Bambu Studio"}
        tmp = os.path.join(pasta, "erro-instalacao.json.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(json.dumps(dados, ensure_ascii=False, indent=2))
        os.replace(tmp, os.path.join(pasta, "erro-instalacao.json"))
    except Exception:
        pass
def classificar(linhas):
    texto = "\n".join(linhas or []).lower()
    if "no space left" in texto:
        return "espaco"
    if "dpkg was interrupted" in texto or "configure -a" in texto:
        return "dpkg-interrompido"
    if "could not get lock" in texto or "unable to lock" in texto \
            or "waiting for cache lock" in texto:
        return "trava"
    if "unmet dependencies" in texto or "broken packages" in texto:
        return "quebrados"
    if "temporary failure resolving" in texto \
            or "network is unreachable" in texto:
        return "rede"
    if "failed to fetch" in texto or "unable to fetch" in texto \
            or "some index files failed" in texto:
        return "repositorio"
    return "outro"
def rodar_com_recuperacao(cmd, senha_txt, rotulo):
    # Mesma recuperação da atualização: trava espera, dpkg
    # interrompido conserta, pacotes quebrados conserta,
    # repositório quebrado tolera e repete -- antes de desistir.
    import time
    for tentativa in range(3):
        codigo, ultimas = rodar(cmd, senha_txt, rotulo)
        if codigo == 0:
            return codigo, ultimas
        causa = classificar(ultimas)
        if tentativa == 2 or causa in ("espaco", "rede", "outro"):
            return codigo, ultimas
        if causa == "trava":
            fila.put(("linha", "Outro programa está usando o "
                      "instalador de pacotes; esperando..."))
            time.sleep(float(os.environ.get(
                "RETRO_APT_ESPERA_SEG", "20")))
        elif causa == "dpkg-interrompido":
            fila.put(("linha", "Instalação anterior interrompida; "
                      "consertando (dpkg --configure -a)..."))
            dpkg_cmd = os.environ.get("BAMBU_DPKG_CMD_BIN", "dpkg")
            rodar([SUDO, "-S", dpkg_cmd, "--configure", "-a"],
                  senha_txt, "Consertando o instalador...")
        elif causa == "quebrados":
            fila.put(("linha", "Pacotes quebrados; consertando "
                      "(apt-get -f install)..."))
            rodar([SUDO, "-S", APT, "-o",
                   "DPkg::Lock::Timeout=300", "-f", "install", "-y"],
                  senha_txt, "Consertando pacotes quebrados...")
        elif causa == "repositorio":
            fila.put(("linha", "Repositório falhou; atualizando a "
                      "lista tolerando o quebrado..."))
            rodar([SUDO, "-S", APT, "-o",
                   "DPkg::Lock::Timeout=300", "update",
                   "--fix-missing"], senha_txt,
                  "Atualizando a lista de pacotes...")
            if "install" in cmd and "--fix-missing" not in cmd:
                cmd = cmd + ["--fix-missing"]
    return codigo, ultimas
def existe(pacote):
    try:
        r = subprocess.run([APTCACHE, "policy", pacote],
                           capture_output=True, text=True, timeout=30)
    except Exception:
        return True
    for linha in r.stdout.splitlines():
        if "Candidate:" in linha or "Candidato:" in linha:
            return "(none)" not in linha and "nenhum" not in linha.lower()
    return False
def instalado(pacote):
    try:
        q = subprocess.run([DPKG, "-W", "-f=${Status}", pacote],
                           capture_output=True, text=True, timeout=30)
        return "install ok installed" in q.stdout
    except Exception:
        return False
def trabalhador(senha_txt):
    # Ja tem tudo? Nem pede senha nem roda apt.
    if all(any(instalado(p) for p in grupo) for grupo in grupos):
        fila.put(("sucesso", "Todas as bibliotecas já estavam instaladas. Abrindo o Bambu Studio..."))
        return
    r = rodar([SUDO, "-S", "-v"], senha_txt, "Conferindo a senha...")
    if r[0] != 0:
        fila.put(("erro", "A senha não foi aceita. Confira e tente de novo; nada foi instalado."))
        return
    r = rodar_com_recuperacao(
        [SUDO, "-S", APT, "-o", "DPkg::Lock::Timeout=300", "update"],
        senha_txt, "Atualizando a lista de pacotes...")
    if r[0] != 0:
        # lista velha ainda instala o que der; não é beco
        fila.put(("linha", "A lista de pacotes não atualizou; "
                  "tentando instalar com a lista atual."))
    escolhidos = []
    sem_nome = []
    for grupo in grupos:
        if any(instalado(p) for p in grupo):
            continue
        achado = next((p for p in grupo if existe(p)), None)
        if not achado:
            # Grupo sem nome nesta distro nao derruba o conjunto:
            # registra, pula e instala o resto todo junto.
            sem_nome.append(" ou ".join(grupo))
            fila.put(("linha", "Sem pacote neste Mint (pulando): %s" % ", ".join(grupo)))
            registrar("sem candidato para %s" % grupo)
            continue
        escolhidos.append(achado)
        fila.put(("linha", "Nome certo neste Mint: %s" % achado))
    if not escolhidos:
        if sem_nome:
            fila.put(("erro", "Nenhum destes pacotes existe nesta versão do Mint: %s. Nada foi instalado; o registro guarda os detalhes." % "; ".join(sem_nome)))
        else:
            fila.put(("sucesso", "Todas as bibliotecas já estavam instaladas. Abrindo o Bambu Studio..."))
        return
    # UMA transacao so com TODAS as faltantes, com a mesma
    # recuperação da atualização (trava/dpkg/quebrados/repo).
    r = rodar_com_recuperacao(
        [SUDO, "-S", APT, "-o", "DPkg::Lock::Timeout=300",
         "install", "-y"] + escolhidos,
        senha_txt, "Instalando todas de uma vez (%d pacotes): %s..." % (len(escolhidos), ", ".join(escolhidos)))
    if r[0] != 0:
        causa = {
            "espaco": "O disco encheu durante a instalação. Libere espaço e tente de novo.",
            "rede": "Sem internet durante a instalação. Confira o cabo/Wi-Fi e tente de novo.",
            "trava": "Outro programa de atualização estava usando o instalador ao mesmo tempo. Tente de novo daqui a pouco.",
            "dpkg-interrompido": "Uma instalação anterior foi interrompida e travou o instalador; tentei consertar e não resolveu.",
            "quebrados": "Há pacotes quebrados atrapalhando; tentei consertar e não resolveu.",
            "repositorio": "Um repositório de pacotes falhou ao baixar; tente de novo daqui a pouco.",
        }.get(classificar(r[1]),
              "O instalador de pacotes (apt) deu erro.")
        gravar_erro_permanente(
            causa + " As bibliotecas do Bambu não entraram; o "
            "erro ficou registrado em Ajustes > Atualizações.",
            r[1])
        fila.put(("erro", causa + " Erro real do apt (também "
                  "registrado em Ajustes > Atualizações, não some "
                  "ao fechar):\n" + "\n".join(r[1][-5:])))
        return
    fila.put(("estado", "Conferindo se entraram de verdade..."))
    for pacote in escolhidos:
        ok = instalado(pacote)
        registrar("verificacao %s: %s" % (pacote, "ok" if ok else "FALHOU"))
        if not ok:
            fila.put(("erro", "O apt disse que instalou, mas o pacote %s não consta como instalado. Não vou fingir sucesso; o registro tem a saida completa." % pacote))
            return
    if any(p.startswith("libfuse2") for p in escolhidos):
        try:
            ld = subprocess.run([LDCONFIG, "-p"], capture_output=True,
                                text=True, timeout=30)
            if "libfuse.so.2" not in ld.stdout:
                fila.put(("erro", "Os pacotes entraram, mas a biblioteca libfuse.so.2 ainda não aparece no sistema. Reinicie o PC e tente abrir o Bambu; se voltar, me mande foto desta janela."))
                return
        except Exception:
            pass
    try:
        os.remove(os.path.expanduser(
            "~/.config/computador-retro/erro-instalacao.json"))
    except Exception:
        pass
    aviso = (" (sem pacote neste Mint, pulados: %s)" % "; ".join(sem_nome)) if sem_nome else ""
    fila.put(("sucesso", "Bibliotecas instaladas e conferidas de uma vez: %s.%s Abrindo o Bambu Studio..." % (", ".join(escolhidos), aviso)))
def instalar():
    txt = senha.get()
    if not txt:
        estado.configure(text="Digite a senha primeiro.", fg="#b00020")
        return
    botao_instalar.configure(state="disabled")
    estado.configure(text="Começando...", fg="#1d1d1f")
    threading.Thread(target=trabalhador, args=(txt,), daemon=True).start()
def cancelar():
    resultado["codigo"] = 2
    raiz.destroy()
botao_cancelar = tk.Button(botoes, text="Cancelar", command=cancelar)
botao_cancelar.pack(side="left", padx=4)
def abrir_mesmo_assim():
    resultado["codigo"] = 3
    raiz.destroy()
tk.Button(botoes, text="Abrir mesmo assim",
          command=abrir_mesmo_assim).pack(side="left", padx=4)
botao_instalar = tk.Button(botoes, text="Instalar todas e abrir o Bambu",
                           command=instalar, bg="#0a84ff", fg="white",
                           font=("Sans", 11, "bold"))
botao_instalar.pack(side="left", padx=4)
def vigiar():
    try:
        while True:
            tipo, msg = fila.get_nowait()
            if tipo == "linha":
                mostrar_linha(msg)
            elif tipo == "estado":
                estado.configure(text=msg, fg="#1d1d1f")
            elif tipo == "erro":
                estado.configure(text=msg, fg="#b00020")
                botao_instalar.configure(state="normal")
                registrar("erro mostrado: " + msg.replace("\n", " | "))
                marcador = os.environ.get("BAMBU_JANELA_MARCADOR")
                if marcador:
                    open(marcador, "w").write("ERRO\n" + msg + "\n")
            elif tipo == "sucesso":
                estado.configure(text=msg, fg="#0a7d2c")
                resultado["codigo"] = 0
                marcador = os.environ.get("BAMBU_JANELA_MARCADOR")
                if marcador:
                    open(marcador, "w").write("SUCESSO\n" + msg + "\n")
                raiz.after(900, raiz.destroy)
    except queue.Empty:
        pass
    raiz.after(120, vigiar)
raiz.after(120, vigiar)
raiz.update_idletasks()
x = max(0, (raiz.winfo_screenwidth() - raiz.winfo_reqwidth()) // 2)
y = max(0, (raiz.winfo_screenheight() - raiz.winfo_reqheight()) // 4)
raiz.geometry("+%d+%d" % (x, y))
auto = os.environ.get("BAMBU_INSTALADOR_SENHA_AUTO")
if auto:
    senha.insert(0, auto)
    raiz.after(400, instalar)
raiz.mainloop()
sys.exit(resultado["codigo"])
PY_INSTALADOR
  COD_INSTALADOR=$?
  registrar "instalador terminou com codigo $COD_INSTALADOR"
  if [ "$COD_INSTALADOR" = 0 ] || [ "$COD_INSTALADOR" = 3 ]; then
    unset BAMBU_INSTALAR_PACOTES
    exec env BAMBU_DEPS_FEITAS=1 "$EU" "${ARGS[@]}"
  fi
  exit 0
fi


# --- janela visivel (erro/aviso): tkinter, com reservas ----------
# mostrar_janela TITULO TEXTO ROTULO_BOTAO ARQ_CONSERTO ARQ_DETALHE
mostrar_janela() {
  local titulo="$1" texto="$2" rotulo="${3:-}" conserto="${4:-}" detalhe="${5:-}"
  registrar "janela: $titulo -- $texto"
  if [ -n "${DISPLAY:-}" ] && command -v python3 >/dev/null 2>&1; then
    if python3 - "$titulo" "$texto" "$rotulo" "$conserto" "$detalhe" "$LOG" <<'PY' 2>>"$LOG"
import os, subprocess, sys
titulo, texto, rotulo, conserto, detalhe, log = sys.argv[1:7]
try:
    import tkinter as tk
except Exception:
    sys.exit(3)
raiz = tk.Tk()
raiz.title(titulo)
raiz.configure(bg="#f5f5f7")
raiz.attributes("-topmost", True)
tk.Label(raiz, text=titulo, font=("Sans", 15, "bold"),
         bg="#f5f5f7", fg="#1d1d1f").pack(anchor="w", padx=20, pady=(16, 4))
tk.Label(raiz, text=texto, font=("Sans", 11), wraplength=500,
         justify="left", bg="#f5f5f7", fg="#1d1d1f").pack(
             anchor="w", padx=20, pady=4)
if detalhe and os.path.isfile(detalhe):
    try:
        linhas = open(detalhe, encoding="utf-8", errors="ignore").readlines()
        trecho = "".join(linhas[-8:]).strip()[-900:]
    except Exception:
        trecho = ""
    if trecho:
        tk.Label(raiz, text="Detalhe técnico (registro completo em\n%s):" % log,
                 font=("Sans", 9), justify="left", bg="#f5f5f7",
                 fg="#6e6e73").pack(anchor="w", padx=20, pady=(8, 0))
        tk.Label(raiz, text=trecho, font=("Monospace", 8), wraplength=500,
                 justify="left", bg="#ececf0", fg="#333336").pack(
                     anchor="w", padx=20, pady=4, ipadx=8, ipady=6)
botoes = tk.Frame(raiz, bg="#f5f5f7")
botoes.pack(anchor="e", padx=20, pady=(10, 16))
def fechar():
    raiz.destroy()
def consertar():
    if conserto:
        subprocess.Popen(["bash", conserto], start_new_session=True)
    raiz.destroy()
def abrir_log():
    for cmd in (["xdg-open", log], ["gio", "open", log]):
        try:
            subprocess.Popen(cmd, start_new_session=True)
            break
        except Exception:
            pass
tk.Button(botoes, text="Abrir registro", command=abrir_log).pack(side="left", padx=4)
tk.Button(botoes, text="Fechar", command=fechar).pack(side="left", padx=4)
if rotulo and conserto:
    tk.Button(botoes, text=rotulo, command=consertar,
              bg="#0a84ff", fg="white", font=("Sans", 11, "bold")).pack(side="left", padx=4)
raiz.update_idletasks()
larg, alt = raiz.winfo_reqwidth(), raiz.winfo_reqheight()
x = max(0, (raiz.winfo_screenwidth() - larg) // 2)
y = max(0, (raiz.winfo_screenheight() - alt) // 3)
raiz.geometry("+%d+%d" % (x, y))
marcador = os.environ.get("BAMBU_JANELA_MARCADOR")
if marcador:
    try:
        open(marcador, "w").write(titulo + "\n" + texto + "\n")
    except Exception:
        pass
raiz.mainloop()
PY
    then
      return 0
    fi
    registrar "tkinter não abriu a janela; tentando reservas"
  fi
  if [ -n "${DISPLAY:-}" ] && command -v zenity >/dev/null 2>&1; then
    if [ -n "$rotulo" ] && [ -n "$conserto" ]; then
      zenity --question --title="$titulo" --text="$texto" \
        --ok-label="$rotulo" --cancel-label="Fechar" 2>/dev/null \
        && bash "$conserto" &
    else
      zenity --error --title="$titulo" --text="$texto" 2>/dev/null &
    fi
    return 0
  fi
  command -v notify-send >/dev/null 2>&1 && \
    notify-send "$titulo" "$texto" 2>/dev/null || true
  echo "$titulo: $texto" >&2
  return 0
}

# Aviso "abrindo" enquanto espera: no HD lento a primeira abertura
# demora e o clique não pode parecer morto.
SPLASH_PID=""
mostrar_abrindo() {
  [ "${BAMBU_SEM_AVISO:-0}" = 1 ] && return 0
  [ -n "${DISPLAY:-}" ] || return 0
  command -v python3 >/dev/null 2>&1 || return 0
  python3 - <<'PY' >/dev/null 2>&1 &
import tkinter as tk
r = tk.Tk()
r.title("Bambu Studio")
r.configure(bg="#f5f5f7")
r.attributes("-topmost", True)
tk.Label(r, text="Abrindo o Bambu Studio...",
         font=("Sans", 14, "bold"), bg="#f5f5f7",
         fg="#1d1d1f").pack(padx=28, pady=(18, 2))
tk.Label(r, text="Na primeira vez, neste PC, pode demorar um pouco.",
         font=("Sans", 10), bg="#f5f5f7", fg="#6e6e73").pack(padx=28, pady=(0, 18))
r.update_idletasks()
x = max(0, (r.winfo_screenwidth() - r.winfo_reqwidth()) // 2)
y = max(0, (r.winfo_screenheight() - r.winfo_reqheight()) // 3)
r.geometry("+%d+%d" % (x, y))
r.after(180000, r.destroy)
r.mainloop()
PY
  SPLASH_PID=$!
}
fechar_abrindo() {
  [ -n "$SPLASH_PID" ] && kill "$SPLASH_PID" 2>/dev/null
  SPLASH_PID=""
}
trap fechar_abrindo EXIT

# --- conserto em 1 clique: escreve o script que o botão roda -----
# escrever_conserto ACAO [extra] -> imprime o caminho do script
escrever_conserto() {
  local acao="$1" extra="${2:-}" arq args_q="" a
  arq="$(mktemp "$LOG_DIR/conserto-bambu.XXXXXX.sh" 2>/dev/null || mktemp /tmp/conserto-bambu.XXXXXX.sh)"
  for a in "${ARGS[@]}"; do args_q="$args_q $(printf '%q' "$a")"; done
  {
    echo '#!/usr/bin/env bash'
    case "$acao" in
      modo)
        echo "exec env BAMBU_MODO=$(printf '%q' "$extra") $(printf '%q' "$EU")$args_q"
        ;;
      matar-e-abrir)
        echo "pkill -f 'BambuStudio.AppImage' 2>/dev/null; pkill -f 'bambu-studio/extraido/AppRun' 2>/dev/null; sleep 1"
        echo "exec $(printf '%q' "$EU")$args_q"
        ;;
      reinstalar)
        echo "INST=$(printf '%q' "$INSTALADOR"); CASA=$(printf '%q' "$CASA"); EU=$(printf '%q' "$EU"); export INST CASA EU"
        echo 'for t in xfce4-terminal gnome-terminal konsole xterm; do'
        echo '  if command -v "$t" >/dev/null 2>&1; then'
        echo '    exec "$t" -e bash -c "\"\$INST\" --reinstalar --home \"\$CASA\" && \"\$EU\"; echo; read -p \"Enter para fechar \" _"'
        echo '  fi'
        echo 'done'
        echo '"$INST" --reinstalar --home "$CASA" && exec "$EU"'
        ;;
      pacotes)
        # Janela nativa do proprio abridor (senha + progresso +
        # verificacao). Antes abria terminal com
        # "apt-get install -y libfuse2t64 libfuse2": os dois nomes
        # sao ALTERNATIVAS (um nao existe em cada Mint), o apt
        # derrubava a transacao inteira, a tela piscava e voltava
        # o mesmo botao (loop relatado 2026-12-26 19:28).
        echo "exec env BAMBU_INSTALAR_PACOTES=$(printf '%q' "$extra") $(printf '%q' "$EU")$args_q"
        ;;
      abrir-casa)
        echo "exec xdg-open $(printf '%q' "$CASA")"
        ;;
    esac
  } > "$arq"
  chmod +x "$arq"
  echo "$arq"
}

erro_com_conserto() { # TITULO TEXTO ROTULO ACAO [EXTRA] [DETALHE]
  fechar_abrindo
  local conserto=""
  [ -n "${4:-}" ] && conserto="$(escrever_conserto "$4" "${5:-}")"
  mostrar_janela "$1" "$2" "${3:-}" "$conserto" "${6:-}"
}

# --- conferencia do arquivo ---------------------------------------
if [ ! -f "$APPIMAGE" ]; then
  registrar "AppImage nao encontrado: $APPIMAGE"
  erro_com_conserto "Bambu Studio não está instalado" \
    "Nao achei o programa em $APPIMAGE. Ele pode não ter sido baixado ainda, ou o download foi interrompido. Clique abaixo para baixar o oficial (cerca de 189 MB) e abrir em seguida." \
    "Instalar o Bambu agora" reinstalar
  exit 1
fi
MAGIA="$(head -c 2 "$APPIMAGE" 2>/dev/null)"
if [ "$MAGIA" = "MZ" ] || [ "$MAGIA" = "PK" ]; then
  registrar "arquivo errado no lugar do AppImage (magia $MAGIA)"
  erro_com_conserto "Arquivo errado no lugar do Bambu" \
    "O arquivo instalado e um programa do Windows (.exe) ou um .zip, nao o Bambu Studio do Linux -- por isso nao abre. Clique abaixo para baixar o oficial do Linux e abrir em seguida." \
    "Baixar o Bambu certo" reinstalar
  exit 1
fi
TAMANHO="$(stat -c%s "$APPIMAGE" 2>/dev/null || echo 0)"
if [ -f "$PASTA/versão.txt" ] && [ "$TAMANHO" -lt 52428800 ]; then
  registrar "AppImage pequeno demais ($TAMANHO bytes): download cortado"
  erro_com_conserto "Download do Bambu ficou cortado" \
    "O arquivo do Bambu está incompleto (o oficial tem cerca de 189 MB). Clique abaixo para baixar de novo e abrir em seguida. Suas configurações não são apagadas." \
    "Baixar de novo e abrir" reinstalar
  exit 1
fi
if [ ! -x "$APPIMAGE" ]; then
  chmod +x "$APPIMAGE" 2>>"$LOG" || true
  registrar "permissão de execução ajustada (chmod +x)"
fi
if [ ! -x "$APPIMAGE" ]; then
  # Pasta sem permissão de execução (noexec): copia pro /tmp e roda de la.
  COPIA="${TMPDIR:-/tmp}/bambu-studio-retro.AppImage"
  registrar "sem permissão de executar em $PASTA; copiando para $COPIA"
  if cp -f "$APPIMAGE" "$COPIA" 2>>"$LOG" && chmod +x "$COPIA" 2>>"$LOG"; then
    APPIMAGE="$COPIA"; PASTA="$(dirname "$APPIMAGE")"; EXTRAIDO="$PASTA/bambu-extraido"
  else
    erro_com_conserto "Sem permissão para abrir o Bambu" \
      "O sistema não deixou executar o arquivo do Bambu nem copiando para a pasta temporaria. O registro (botão abaixo) mostra o erro exato." \
      "" ""
    exit 1
  fi
fi

# --- acordar o comprimido / já aberto -----------------------------
REGISTRO="$LOG_DIR/comprimidos.json"
if [ -s "$REGISTRO" ] && grep -qi 'bambu' "$REGISTRO" 2>/dev/null \
   && [ -f "$ABRIR_APP" ] && command -v python3 >/dev/null 2>&1 \
   && python3 "$ABRIR_APP" --acordar-programa \
        bambustudio,bambu-studio,bambustudio.appimage >>"$LOG" 2>&1 \
   && [ "${#ARGS[@]}" -eq 0 ]; then
  registrar "Bambu estava comprimido; acordei ele"
  exit 0
fi
if [ "${#ARGS[@]}" -eq 0 ] && [ -z "${BAMBU_MODO:-}" ] \
   && command -v pgrep >/dev/null 2>&1; then
  PIDS="$(pgrep -f 'BambuStudio\.AppImage|bambu-studio/extraido/AppRun' 2>/dev/null | grep -v "^$$\$" || true)"
  if [ -n "$PIDS" ]; then
    PARADOS=1
    for p in $PIDS; do
      EST="$(ps -o stat= -p "$p" 2>/dev/null | cut -c1)"
      [ "$EST" != "T" ] && [ "$EST" != "Z" ] && PARADOS=0
    done
    if [ "$PARADOS" = 1 ]; then
      registrar "Bambu parado (comprimido) sem registro; SIGCONT em: $PIDS"
      kill -CONT $PIDS 2>/dev/null || true
      exit 0
    fi
    if command -v wmctrl >/dev/null 2>&1 && wmctrl -a "Bambu" >/dev/null 2>&1; then
      registrar "Bambu já aberto; trouxe a janela pra frente"
      exit 0
    fi
    registrar "Bambu já rodando (pids $PIDS); avisando em vez de abrir outra copia"
    erro_com_conserto "O Bambu Studio já está aberto" \
      "Ele já está rodando (ou ainda abrindo -- neste PC a primeira abertura demora). Se a janela não aparecer em alguns minutos, ele travou: clique abaixo para fechar o travado e abrir de novo." \
      "Fechar o travado e abrir de novo" matar-e-abrir
    exit 0
  fi
fi

# --- extração (reserva sem FUSE, reaproveitada) -------------------
preparar_extraido() {
  local marca="$TAMANHO-$(stat -c%Y "$APPIMAGE" 2>/dev/null || echo 0)"
  if [ -x "$EXTRAIDO/AppRun" ] && [ "$(cat "$EXTRAIDO/.origem" 2>/dev/null)" = "$marca" ]; then
    return 0
  fi
  local livre_kb
  livre_kb="$(df -Pk "$PASTA" 2>/dev/null | awk 'NR==2 {print $4}')"
  if [ -n "$livre_kb" ] && [ "$livre_kb" -lt 1572864 ]; then
    registrar "pouco espaço livre (${livre_kb}KB); sem extração guardada"
    return 1
  fi
  registrar "extraindo o AppImage uma vez para $EXTRAIDO (sem FUSE)"
  local tmp="$PASTA/.extraindo.$$"
  rm -rf "$tmp"; mkdir -p "$tmp" || return 1
  ( cd "$tmp" && "$APPIMAGE" --appimage-extract >>"$LOG" 2>&1 )
  if [ -f "$tmp/squashfs-root/AppRun" ]; then
    chmod +x "$tmp/squashfs-root/AppRun" 2>/dev/null || true
    rm -rf "$EXTRAIDO"
    mv "$tmp/squashfs-root" "$EXTRAIDO" && echo "$marca" > "$EXTRAIDO/.origem"
    rm -rf "$tmp"
    [ -x "$EXTRAIDO/AppRun" ] && return 0
  fi
  registrar "extração falhou; reserva --appimage-extract-and-run"
  rm -rf "$tmp"
  return 1
}

# ldd no binario extraido: lista TODAS as bibliotecas faltantes de
# uma vez. Se faltar alguma e ainda nao instalamos o conjunto nesta
# abertura, vai direto pro instalador de todas (sem abrir, cair e
# pedir uma por uma).
conferir_ldd() {
  [ -n "${BAMBU_DEPS_FEITAS:-}" ] && return 0
  command -v ldd >/dev/null 2>&1 || return 0
  [ -x "$EXTRAIDO/AppRun" ] || return 0
  local bin faltantes
  bin="$(find "$EXTRAIDO/usr/bin" -maxdepth 1 -type f -executable -iname '*bambu*' 2>/dev/null | head -1)"
  [ -n "$bin" ] || return 0
  faltantes="$(ldd "$bin" 2>/dev/null | awk '/not found/ {print $1}' | sort -u | paste -sd, - | sed 's/,/, /g')"
  if [ -n "$faltantes" ]; then
    registrar "ldd: bibliotecas faltantes de uma vez: $faltantes"
    fechar_abrindo
    exec env BAMBU_INSTALAR_PACOTES="$DEPS_TODAS" "$EU" "${ARGS[@]}"
  fi
  return 0
}

# --- diagnostico do erro ------------------------------------------
# Define MOTIVO, ROTULO, ACAO, EXTRA a partir do registro da tentativa.
diagnosticar() { # ARQ_TENTATIVA CODIGO MODO
  local arq="$1" codigo="$2" modo="$3" libs
  MOTIVO="O Bambu Studio fechou sozinho logo ao abrir (código $codigo)."
  ROTULO="Reinstalar o Bambu e tentar de novo"; ACAO="reinstalar"; EXTRA=""
  if grep -qiE 'libfuse|fusermount|fuse: |dlopen\(\).*fuse' "$arq" 2>/dev/null; then
    MOTIVO="Faltou a biblioteca FUSE, que o AppImage usa para abrir (comum no Mint novo, que não traz a libfuse2)."
    if [ "$modo" = "normal" ] && [ -z "${BAMBU_DEPS_FEITAS:-}" ]; then
      ROTULO="Instalar todas as bibliotecas de uma vez"; ACAO="pacotes"; EXTRA="$DEPS_TODAS"
    elif [ "$modo" = "normal" ]; then
      ROTULO="Abrir sem FUSE (extraído)"; ACAO="modo"; EXTRA="extraido"
    else
      ROTULO="Instalar todas as bibliotecas de uma vez"; ACAO="pacotes"; EXTRA="$DEPS_TODAS"
    fi
  elif grep -qiE 'GLIBC_[0-9.]+.not found|GLIBCXX' "$arq" 2>/dev/null; then
    MOTIVO="A versão baixada e para outra base do Ubuntu/Mint (biblioteca do sistema incompatível). Reinstalar baixa a variante certa para este PC."
  elif libs="$( { grep -oiE 'error while loading shared libraries: [^: ]+' "$arq" 2>/dev/null | sed 's/.*: //'; grep -oiE 'lib[^: /]+\.so[^: /]*: cannot open shared object file' "$arq" 2>/dev/null | sed 's/:.*//'; } | sort -u | paste -sd, - | sed 's/,/, /g')" && [ -n "$libs" ]; then
    # TODAS as faltantes detectadas de uma vez (nunca uma por
    # clique): o conserto instala o conjunto inteiro conhecido
    # numa transacao so, nao so a primeira da lista.
    MOTIVO="Faltam bibliotecas do sistema que o Bambu usa: $libs."
    ROTULO="Instalar todas as bibliotecas de uma vez"; ACAO="pacotes"
    EXTRA="$DEPS_TODAS"
  elif grep -qiE 'permission denied' "$arq" 2>/dev/null; then
    MOTIVO="O sistema negou permissão para executar o Bambu (pasta sem permissão de execução)."
    ROTULO="Abrir extraído"; ACAO="modo"; EXTRA="extraido"
  elif grep -qiE 'exec format error|cannot execute binary' "$arq" 2>/dev/null; then
    MOTIVO="O arquivo não é um programa compatível com este PC (arquitetura errada ou arquivo corrompido)."
  elif grep -qiE 'no space left' "$arq" 2>/dev/null; then
    MOTIVO="O disco encheu e o Bambu não conseguiu abrir. Libere espaço e tente de novo."
    ROTULO="Abrir a pasta pessoal"; ACAO="abrir-casa"; EXTRA=""
  elif grep -qiE 'libGL|OpenGL|GLX|EGL|segmentation|core dumped|aborted' "$arq" 2>/dev/null; then
    MOTIVO="O Bambu travou na parte gráfica (OpenGL). A placa de vídeo integrada deste PC e antiga; abrir com renderização por software costuma resolver (fica mais lento, mas abre)."
    if [ "$modo" != "software" ]; then
      ROTULO="Abrir com gráfico por software"; ACAO="modo"; EXTRA="software"
    fi
  fi
}

# --- uma tentativa de abertura ------------------------------------
# Retorna 0 se abriu (ou está abrindo); senao o codigo de saída e
# deixa MOTIVO/ROTULO/ACAO/EXTRA prontos, TENTATIVA com a saída.
tentar() { # MODO
  local modo="$1" codigo_arq wrap i codigo
  TENTATIVA="$(mktemp "$LOG_DIR/bambu-tentativa.XXXXXX.log" 2>/dev/null || mktemp /tmp/bambu-tentativa.XXXXXX.log)"
  codigo_arq="$TENTATIVA.codigo"
  registrar "tentando abrir (modo $modo)"
  case "$modo" in
    normal)
      ( "$APPIMAGE" "${ARGS[@]}" >"$TENTATIVA" 2>&1; echo $? >"$codigo_arq" ) &
      ;;
    extraido)
      if preparar_extraido; then
        conferir_ldd
        ( "$EXTRAIDO/AppRun" "${ARGS[@]}" >"$TENTATIVA" 2>&1; echo $? >"$codigo_arq" ) &
      else
        ( "$APPIMAGE" --appimage-extract-and-run "${ARGS[@]}" >"$TENTATIVA" 2>&1; echo $? >"$codigo_arq" ) &
      fi
      ;;
    software)
      if preparar_extraido; then
        conferir_ldd
        ( LIBGL_ALWAYS_SOFTWARE=1 "$EXTRAIDO/AppRun" "${ARGS[@]}" >"$TENTATIVA" 2>&1; echo $? >"$codigo_arq" ) &
      else
        ( LIBGL_ALWAYS_SOFTWARE=1 "$APPIMAGE" --appimage-extract-and-run "${ARGS[@]}" >"$TENTATIVA" 2>&1; echo $? >"$codigo_arq" ) &
      fi
      ;;
  esac
  wrap=$!
  i=0
  while [ "$i" -lt $((ESPERA * 2)) ]; do
    [ -f "$codigo_arq" ] && break
    kill -0 "$wrap" 2>/dev/null || break
    sleep 0.5; i=$((i + 1))
  done
  if [ ! -f "$codigo_arq" ]; then
    registrar "Bambu continua abrindo apos ${ESPERA}s (modo $modo); vigia por 3 min"
    # Vigia: se cair com erro nos primeiros 3 minutos, a janela de
    # erro aparece mesmo depois deste abridor sair.
    (
      trap - EXIT
      j=0
      while [ "$j" -lt 360 ] && [ ! -f "$codigo_arq" ]; do sleep 0.5; j=$((j + 1)); done
      if [ -f "$codigo_arq" ]; then
        c="$(cat "$codigo_arq" 2>/dev/null || echo 0)"
        cat "$TENTATIVA" >>"$LOG" 2>/dev/null
        registrar "Bambu encerrou com código $c (modo $modo)"
        # 130/143 = fechado pelo usuario/sistema, não falha de abertura
        if [ "$c" != 0 ] && [ "$c" != 130 ] && [ "$c" != 143 ]; then
          diagnosticar "$TENTATIVA" "$c" "$modo"
          erro_com_conserto "O Bambu Studio não abriu" \
            "$MOTIVO Clique no botão para consertar e tentar de novo." \
            "$ROTULO" "$ACAO" "$EXTRA" "$TENTATIVA"
        fi
      fi
      rm -f "$TENTATIVA" "$codigo_arq"
    ) >/dev/null 2>&1 &
    disown 2>/dev/null || true
    return 0
  fi
  codigo="$(cat "$codigo_arq" 2>/dev/null || echo 1)"
  cat "$TENTATIVA" >>"$LOG" 2>/dev/null
  registrar "tentativa modo $modo encerrou com código $codigo"
  if [ "$codigo" = 0 ] || [ "$codigo" = 130 ] || [ "$codigo" = 143 ]; then
    rm -f "$TENTATIVA" "$codigo_arq"
    return 0
  fi
  diagnosticar "$TENTATIVA" "$codigo" "$modo"
  return "$codigo"
}

# Antes de abrir: se qualquer biblioteca conhecida falta no
# sistema, instala TODAS de uma vez primeiro (janela nativa senha+
# progresso). BAMBU_DEPS_FEITAS evita loop se algum soname nao
# aparecer mesmo depois de instalar: ai tenta abrir e o
# diagnostico mostra o erro real.
if [ -z "${BAMBU_DEPS_FEITAS:-}" ] && command -v ldconfig >/dev/null 2>&1; then
  CACHE_LD="$(ldconfig -p 2>/dev/null || true)"
  if [ -n "$CACHE_LD" ]; then
    FALTAM=""
    for grupo in $SONAMES; do
      achou=0
      for soname in $(echo "$grupo" | tr '|' ' '); do
        case "$CACHE_LD" in *"$soname"*) achou=1 ;; esac
      done
      [ "$achou" = 0 ] && FALTAM="$FALTAM $grupo"
    done
    if [ -n "$FALTAM" ]; then
      registrar "antes de abrir, bibliotecas faltando:$FALTAM -- instalando todas de uma vez"
      exec env BAMBU_INSTALAR_PACOTES="$DEPS_TODAS" "$EU" "${ARGS[@]}"
    fi
  fi
fi

mostrar_abrindo
if [ -n "${BAMBU_MODO:-}" ]; then
  MODOS="$BAMBU_MODO"
elif ldconfig -p 2>/dev/null | grep -q 'libfuse\.so\.2'; then
  MODOS="normal extraido software"
else
  registrar "sem libfuse2; direto para o modo extraido"
  MODOS="extraido software"
fi
ULTIMA_TENTATIVA=""
for modo in $MODOS; do
  if tentar "$modo"; then
    fechar_abrindo
    registrar "Bambu aberto (modo $modo)"
    exit 0
  fi
  ULTIMA_TENTATIVA="$TENTATIVA"
  # Biblioteca/variante/disco nao se resolvem trocando de modo:
  # para e mostra o conserto certo em vez de tentar tudo.
  case "$ACAO" in
    pacotes|abrir-casa) break ;;
  esac
  if [ "$ACAO" = "reinstalar" ] && [ "$modo" = "software" ]; then break; fi
done
fechar_abrindo
erro_com_conserto "O Bambu Studio não abriu" \
  "$MOTIVO Clique no botão para consertar e tentar de novo." \
  "$ROTULO" "$ACAO" "$EXTRA" "$ULTIMA_TENTATIVA"
exit 1
EOF_ABRIDOR
  python3 - "$ABRIDOR" "$APPIMAGE" "$instalador" "$abridor_app" "$HOME_ALVO" <<'PYEOF'
import sys
arq, appimage, instalador, abridor_app, casa = sys.argv[1:6]
texto = open(arq, encoding="utf-8").read()
for token, valor in (("@APPIMAGE@", appimage), ("@INSTALADOR@", instalador),
                     ("@ABRIR_APP@", abridor_app), ("@CASA@", casa)):
    texto = texto.replace(token, valor)
open(arq, "w", encoding="utf-8").write(texto)
PYEOF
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
    # Sempre pelo abridor robusto (regenerado aqui, então a
    # Biblioteca/Spotlight já ganha a versão nova): ele confere o
    # arquivo, tenta normal/extraido/software e, se não abrir --
    # inclusive se nem estiver instalado -- mostra janela de erro
    # com motivo e conserto em 1 clique. Nunca silêncio.
    criar_abridor
    exec "$ABRIDOR" "${ARGS_ABRIR[@]}" ;;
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
  echo "[dry-run] instalaria todas as bibliotecas de uma vez e criaria os"
  echo "[dry-run] atalhos no menu, área de trabalho, Dock e"
  echo "[dry-run] Biblioteca. Nada foi alterado."
  exit 0
fi

# --- baixar (idempotente: mesma versão já baixada não baixa de novo) ----
mkdir -p "$PASTA_BAMBU"
appimage_valido() { # arquivo: ELF e tamanho plausivel (>= 50 MB)
  [ -f "$1" ] || return 1
  [ "$(stat -c%s "$1" 2>/dev/null || echo 0)" -ge 52428800 ] || return 1
  [ "$(head -c 4 "$1" 2>/dev/null | od -An -tx1 | tr -d ' \n')" = "7f454c46" ]
}
ATUAL="$(cat "$VERSAO_ARQ" 2>/dev/null || echo '')"
if [ "$REINSTALAR" = 0 ] && [ -x "$APPIMAGE" ] && [ "$ATUAL" = "$VERSAO" ] \
   && appimage_valido "$APPIMAGE"; then
  echo "Essa versão já está baixada; pulando o download."
else
  if [ "$REINSTALAR" = 0 ] && [ -f "$APPIMAGE" ] && ! appimage_valido "$APPIMAGE"; then
    echo "O arquivo atual está cortado/corrompido; baixando de novo."
  fi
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
  if ! appimage_valido "$TMP_DL"; then
    echo "ERRO: o download veio cortado ou não é o AppImage oficial;" >&2
    echo "o arquivo anterior (se havia) ficou como estava. Rode de novo." >&2
    rm -f "$TMP_DL"; exit 1
  fi
  mv -f "$TMP_DL" "$APPIMAGE"
  chmod +x "$APPIMAGE"
  echo "$VERSAO" > "$VERSAO_ARQ"
fi

# --- bibliotecas do Bambu: TODAS de uma vez -----------------------
# Numa transacao so do apt, escolhendo o nome que existe nesta
# distro por grupo de alternativas e pulando grupo sem nome.
# Nunca uma biblioteca por clique (relato 2026-12-26 19:40).
echo "Conferindo as bibliotecas do Bambu Studio (todas de uma vez)..."
GRUPOS_DEPS="libfuse2t64|libfuse2 libwebkit2gtk-4.1-0|libwebkit2gtk-4.0-37 libsoup-3.0-0|libsoup2.4-1 libgtk-3-0t64|libgtk-3-0 libegl1 libgl1 libcurl4t64|libcurl4 libssl3t64|libssl3 libgstreamer1.0-0 libgstreamer-plugins-base1.0-0 libasound2t64|libasound2 libxkbcommon0 libdbus-1-3 libfontconfig1 libfreetype6 libpng16-16t64|libpng16-16 libjpeg-turbo8 libtiff6|libtiff5 libwebp7|libwebp6 libsecret-1-0 libnotify4 libayatana-appindicator3-1|libappindicator3-1 libusb-1.0-0 libudev1"
FALTANTES=""
for grupo in $GRUPOS_DEPS; do
  ja=0
  for pacote in $(echo "$grupo" | tr '|' ' '); do
    if dpkg-query -W -f='${Status}' "$pacote" 2>/dev/null | grep -q 'install ok installed'; then ja=1; fi
  done
  [ "$ja" = 0 ] && FALTANTES="$FALTANTES $grupo"
done
if [ -z "$FALTANTES" ]; then
  echo "Todas as bibliotecas ja estao instaladas."
else
  echo "Instalando todas as que faltam, de uma vez (pode pedir sua senha)..."
  SUDO=""; [ "$(id -u)" != 0 ] && SUDO="sudo"
  $SUDO apt-get update || echo "AVISO: nao consegui atualizar a lista de pacotes; tentando com a lista atual."
  ESCOLHIDOS=""
  for grupo in $FALTANTES; do
    for pacote in $(echo "$grupo" | tr '|' ' '); do
      if apt-cache policy "$pacote" 2>/dev/null | grep -qiE 'Candidate: [^(]|Candidato: [^(]'; then
        ESCOLHIDOS="$ESCOLHIDOS $pacote"; break
      fi
    done
  done
  if [ -n "$ESCOLHIDOS" ]; then
    # shellcheck disable=SC2086
    $SUDO apt-get install -y $ESCOLHIDOS \
      || echo "AVISO: a instalacao das bibliotecas falhou (erro acima). Ao clicar no Bambu, o abridor tenta de novo com janela de senha e progresso, todas de uma vez."
  else
    echo "AVISO: nenhum pacote das bibliotecas existe nesta distro; o abridor mostra o motivo ao clicar."
  fi
fi

extrair_icone || echo "AVISO: não consegui extrair o ícone original; usando ícone genérico de impressora."
criar_atalhos
if command -v timeout >/dev/null 2>&1; then
  if timeout 20 "$APPIMAGE" --appimage-version >/dev/null 2>&1; then
    echo "Conferência: o AppImage respondeu (runtime OK)."
  else
    echo "AVISO: o AppImage não respondeu à conferência rápida; ao"
    echo "clicar, o abridor tenta o modo extraido e, se falhar,"
    echo "mostra a janela de erro com o motivo (nunca silêncio)."
  fi
fi

echo
echo "Pronto. Abra o Bambu Studio pela Dock, pela Biblioteca de"
echo "Aplicativos (Criatividade), pelo menu ou pela área de trabalho."
echo "Na primeira abertura ele mostra o assistente de configuração"
echo "(região, impressora e filamentos) — login é opcional."
echo "Pra tirar só os atalhos depois: ./instalar-bambu.sh --remover-atalho"
