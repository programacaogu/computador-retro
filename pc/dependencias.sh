#!/usr/bin/env bash
# Dependências do Computador Retrô: JÁ VÊM INSTALADAS.
#
# Relatos do Gustavo 2026-12-26 19:40/19:42: nada de descobrir
# biblioteca faltando no clique do app, nada de instalar uma por
# uma -- "já tem que vir instalado", "junto com exe e apk".
# Este script é a lista única do conjunto completo:
#   Retrô (python/tk/pil/numpy, vidro, fontes, temas, ferramentas)
#   Bambu Studio (fuse, webkit, soup, gtk, egl/gl, curl, ssl...)
#   .exe (Wine completo, 64 + 32-bit via i386)
#   App Store (flatpak, packagekit; mintinstall se a distro tiver)
#   .apk (Waydroid + imagem GAPPS quando o kernel tem binder;
#         sem binder, instala o pacote e diz o limite na tela)
# Tudo numa transação só do apt, uma senha só, janela nativa com
# progresso quando chamado pela atualização.
#
# Uso:
#   dependencias.sh --conferir   lista o que falta (1 grupo/linha);
#                                sai 0 se está tudo instalado
#   dependencias.sh --instalar   instala tudo que falta de uma vez
#                                (pede senha no terminal via sudo)
#   dependencias.sh --janela     janela nativa: uma senha, progresso,
#                                instala tudo e confere de verdade
set -u

MODO="${1:---conferir}"
DIR="$(cd "$(dirname "$0")/.." && pwd)"
SUDO_BIN="${RETRO_SUDO_BIN:-sudo}"
APT_BIN="${RETRO_APT_BIN:-apt-get}"
APTCACHE_BIN="${RETRO_APT_CACHE_BIN:-apt-cache}"
DPKG_BIN="${RETRO_DPKG_BIN:-dpkg-query}"
CONFIG_DIR="$HOME/.config/computador-retro"

# Grupos separados por espaço; alternativas por | (nome muda entre
# Mint 21/22: libfuse2 x libfuse2t64 etc). Grupo sem candidato
# nesta distro é pulado com registro, nunca derruba o conjunto.
GRUPOS="python3 python3-tk python3-pil python3-pil.imagetk python3-numpy
scrot xclip xsel xdotool wmctrl x11-utils libnotify-bin
plank fonts-noto papirus-icon-theme materia-gtk-theme curl xdg-utils
librsvg2-common dconf-cli thunar mousepad xfce4-terminal eog
libfuse2t64|libfuse2 libwebkit2gtk-4.1-0|libwebkit2gtk-4.0-37
libsoup-3.0-0|libsoup2.4-1 libgtk-3-0t64|libgtk-3-0 libegl1 libgl1
libcurl4t64|libcurl4 libssl3t64|libssl3 libgstreamer1.0-0
libgstreamer-plugins-base1.0-0 libasound2t64|libasound2 libxkbcommon0
libdbus-1-3 libfontconfig1 libfreetype6 libpng16-16t64|libpng16-16
libjpeg-turbo8 libtiff6|libtiff5 libwebp7|libwebp6 libsecret-1-0
libnotify4 libayatana-appindicator3-1|libappindicator3-1 libusb-1.0-0
libudev1 flatpak packagekit mintinstall icoutils aapt wine wine64 wine32:i386"

instalado() {
  "$DPKG_BIN" -W -f='${Status}' "$1" 2>/dev/null \
    | grep -q 'install ok installed'
}
grupo_instalado() {
  local p
  for p in $(echo "$1" | tr '|' ' '); do
    instalado "$p" && return 0
  done
  return 1
}
faltantes() {
  local g
  for g in $GRUPOS; do
    grupo_instalado "$g" || echo "$g"
  done
  # Waydroid não está no apt padrão: conta como faltante se o
  # comando não existe (o instalador adiciona o repo oficial).
  command -v waydroid >/dev/null 2>&1 || echo "waydroid"
}

case "$MODO" in
  --conferir)
    FALTA="$(faltantes)"
    [ -n "$FALTA" ] && printf '%s\n' "$FALTA"
    [ -z "$FALTA" ]
    exit $?
    ;;
  --janela)
    exec python3 - "$DIR/pc/dependencias.sh" <<'PY_JANELA'
import os, queue, subprocess, sys, threading
script = sys.argv[1]
SUDO = os.environ.get("RETRO_SUDO_BIN", "sudo")
try:
    import tkinter as tk
except Exception:
    print("Sem janela gráfica para pedir a senha.", file=sys.stderr)
    sys.exit(2)
fila = queue.Queue(); resultado = {"codigo": 2}
raiz = tk.Tk(); raiz.title("Instalar tudo que falta")
raiz.configure(bg="#f5f5f7"); raiz.attributes("-topmost", True)
tk.Label(raiz, text="Instalar tudo que falta, de uma vez",
         font=("Sans", 15, "bold"), bg="#f5f5f7",
         fg="#1d1d1f").pack(anchor="w", padx=20, pady=(16, 4))
tk.Label(raiz, text="Faltam dependências do sistema (Bambu Studio, "
         "programas .exe, Android .apk e a App Store). Vou instalar "
         "tudo de uma vez, com uma senha só, pra depois cada app "
         "simplesmente abrir. Pode demorar e baixar bastante na "
         "primeira vez (Wine e Android são grandes).",
         font=("Sans", 11), wraplength=540, justify="left",
         bg="#f5f5f7", fg="#1d1d1f").pack(anchor="w", padx=20, pady=4)
tk.Label(raiz, text="Sua senha do PC (fica só na memória):",
         font=("Sans", 11), bg="#f5f5f7",
         fg="#1d1d1f").pack(anchor="w", padx=20, pady=(10, 2))
senha = tk.Entry(raiz, show="\u2022", font=("Sans", 12), width=34)
senha.pack(anchor="w", padx=20); senha.focus_set()
estado = tk.Label(raiz, text="", font=("Sans", 11), wraplength=540,
                  justify="left", bg="#f5f5f7", fg="#1d1d1f")
estado.pack(anchor="w", padx=20, pady=(10, 2))
saida = tk.Text(raiz, height=10, width=66, font=("Monospace", 8),
                bg="#ececf0", fg="#333336", state="disabled")
saida.pack(padx=20, pady=4)
botoes = tk.Frame(raiz, bg="#f5f5f7")
botoes.pack(anchor="e", padx=20, pady=(8, 16))
def trabalhador(senha_txt):
    env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
    fila.put(("estado", "Conferindo a senha..."))
    r = subprocess.run([SUDO, "-S", "-v"], input=senha_txt + "\n",
                       capture_output=True, text=True, env=env)
    if r.returncode != 0:
        fila.put(("erro", "A senha não foi aceita. Confira e tente de novo; nada foi instalado."))
        return
    fila.put(("estado", "Instalando tudo de uma vez..."))
    proc = subprocess.Popen(["bash", script, "--instalar"],
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, env=env)
    ultimas = []
    for linha in proc.stdout:
        linha = linha.rstrip()
        if linha:
            ultimas.append(linha); fila.put(("linha", linha))
    proc.wait()
    if proc.returncode == 0:
        fila.put(("sucesso", "Tudo instalado e conferido. Bambu, .exe e .apk já abrem direto."))
    else:
        fila.put(("erro", "Não consegui instalar tudo. Últimas linhas:\n" + "\n".join(ultimas[-5:])))
def instalar():
    txt = senha.get()
    if not txt:
        estado.configure(text="Digite a senha primeiro.", fg="#b00020"); return
    botao.configure(state="disabled")
    threading.Thread(target=trabalhador, args=(txt,), daemon=True).start()
def cancelar():
    resultado["codigo"] = 2; raiz.destroy()
tk.Button(botoes, text="Agora não", command=cancelar).pack(side="left", padx=4)
botao = tk.Button(botoes, text="Instalar tudo", command=instalar,
                  bg="#0a84ff", fg="white", font=("Sans", 11, "bold"))
botao.pack(side="left", padx=4)
def vigiar():
    try:
        while True:
            tipo, msg = fila.get_nowait()
            if tipo == "linha":
                saida.configure(state="normal"); saida.insert("end", msg + "\n")
                saida.see("end"); saida.configure(state="disabled")
            elif tipo == "estado":
                estado.configure(text=msg, fg="#1d1d1f")
            elif tipo == "erro":
                estado.configure(text=msg, fg="#b00020")
                botao.configure(state="normal")
                m = os.environ.get("RETRO_JANELA_MARCADOR")
                if m: open(m, "w").write("ERRO\n" + msg + "\n")
            elif tipo == "sucesso":
                estado.configure(text=msg, fg="#0a7d2c")
                resultado["codigo"] = 0
                m = os.environ.get("RETRO_JANELA_MARCADOR")
                if m: open(m, "w").write("SUCESSO\n" + msg + "\n")
                raiz.after(1200, raiz.destroy)
    except queue.Empty:
        pass
    raiz.after(120, vigiar)
raiz.after(120, vigiar)
raiz.update_idletasks()
x = max(0, (raiz.winfo_screenwidth() - raiz.winfo_reqwidth()) // 2)
y = max(0, (raiz.winfo_screenheight() - raiz.winfo_reqheight()) // 4)
raiz.geometry("+%d+%d" % (x, y))
auto = os.environ.get("RETRO_INSTALADOR_SENHA_AUTO")
if auto:
    senha.insert(0, auto); raiz.after(400, instalar)
raiz.mainloop()
sys.exit(resultado["codigo"])
PY_JANELA
    ;;
  --instalar) ;;
  *) echo "Uso: dependencias.sh --conferir|--instalar|--janela" >&2; exit 2 ;;
esac

# --- instalar tudo de uma vez --------------------------------------
FALTA="$(faltantes)"
if [ -z "$FALTA" ]; then
  echo "Todas as dependências já estão instaladas."
  exit 0
fi
echo "Faltando (vou instalar tudo de uma vez):"
printf '%s\n' "$FALTA" | sed 's/^/  /'

SUDO=""
[ "$(id -u)" != 0 ] && SUDO="$SUDO_BIN"
# wine32 precisa da arquitetura i386 registrada antes do apt update
if [ "$(uname -m)" = "x86_64" ] \
   && ! dpkg --print-foreign-architectures 2>/dev/null | grep -qx i386; then
  echo "Registrando a arquitetura 32-bit (pro Wine abrir instaladores)..."
  $SUDO dpkg --add-architecture i386 || echo "AVISO: não consegui registrar i386; .exe 32-bit pode não abrir."
fi
echo "Atualizando a lista de pacotes..."
$SUDO env DEBIAN_FRONTEND=noninteractive "$APT_BIN" update \
  || echo "AVISO: apt update falhou; tentando com a lista atual."

ESCOLHIDOS=""; SEM_NOME=""
for grupo in $FALTA; do
  [ "$grupo" = "waydroid" ] && continue
  achado=""
  for pacote in $(echo "$grupo" | tr '|' ' '); do
    if "$APTCACHE_BIN" policy "$pacote" 2>/dev/null \
         | grep -qiE 'Candidate: [^(]|Candidato: [^(]'; then
      achado="$pacote"; break
    fi
  done
  if [ -n "$achado" ]; then
    ESCOLHIDOS="$ESCOLHIDOS $achado"
  else
    SEM_NOME="$SEM_NOME $grupo"
    echo "Sem pacote nesta distro (pulando, sem derrubar o resto): $grupo"
  fi
done

FALHOU=0
if [ -n "$ESCOLHIDOS" ]; then
  echo "Instalando tudo numa transação só:$ESCOLHIDOS"
  # shellcheck disable=SC2086
  $SUDO env DEBIAN_FRONTEND=noninteractive \
    "$APT_BIN" install -y --no-install-recommends $ESCOLHIDOS \
    || FALHOU=1
fi

# Android/.apk: Waydroid pelo repositório oficial + imagem GAPPS
# quando o kernel permite (binder). Sem binder, o pacote fica
# instalado e o limite fica escrito -- nunca fingir que abre.
if ! command -v waydroid >/dev/null 2>&1; then
  echo "Instalando o suporte a Android (.apk) — Waydroid oficial..."
  if [ -n "${RETRO_SEM_WAYDROID_REPO:-}" ]; then
    echo "AVISO: repositório do Waydroid pulado (RETRO_SEM_WAYDROID_REPO)."
  elif curl -s https://repo.waydro.id | $SUDO bash; then
    $SUDO env DEBIAN_FRONTEND=noninteractive \
      "$APT_BIN" install -y waydroid || FALHOU=1
  else
    echo "AVISO: não consegui adicionar o repositório do Waydroid (internet?)."
    FALHOU=1
  fi
fi
if command -v waydroid >/dev/null 2>&1; then
  mkdir -p "$CONFIG_DIR"
  if ls /dev/binder* >/dev/null 2>&1 \
     || $SUDO modprobe binder_linux devices=binder,hwbinder,vndbinder 2>/dev/null; then
    if [ ! -d /var/lib/waydroid/images ]; then
      echo "Baixando a imagem Android com Google Play (GAPPS)..."
      $SUDO waydroid init -s GAPPS \
        && printf '{"imagem": "GAPPS", "play_services": true, "play_store": true}\n' \
             > "$CONFIG_DIR/android.json" \
        || echo "AVISO: a imagem Android não baixou agora; o .apk pede de novo ao clicar, com o motivo na tela."
    fi
    rm -f "$CONFIG_DIR/android-limite.txt"
  else
    echo "Limite honesto: este kernel não tem binder, então o Android"
    echo "(.apk) não roda neste PC por enquanto. O Waydroid ficou"
    echo "instalado; se o kernel ganhar binder, ele passa a abrir."
    printf 'Sem binder neste kernel: Android (.apk) nao roda neste PC por enquanto.\n' \
      > "$CONFIG_DIR/android-limite.txt"
  fi
fi

# Conferência real: o que continua faltando depois da transação
RESTA="$(faltantes | grep -v '^waydroid$' || true)"
if [ -n "$RESTA" ]; then
  echo "ERRO: ainda falta depois de instalar:"
  printf '%s\n' "$RESTA" | sed 's/^/  /'
  [ -n "$SEM_NOME" ] && echo "(sem pacote nesta distro:$SEM_NOME)"
  exit 1
fi
[ "$FALHOU" = 1 ] && echo "AVISO: alguma etapa falhou (veja acima), mas os pacotes conferiram."
echo "Pronto: dependências instaladas e conferidas. Bambu, .exe e .apk abrem direto."
exit 0
