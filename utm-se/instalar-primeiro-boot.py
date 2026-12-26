#!/usr/bin/env python3
"""Primeiro boot do Computador Retrô no UTM SE — leve e com porcentagem.

Antes (v9/v10): cloud-init instalava xfce4 + xfce4-goodies + xorg
(o metapacote que puxa driver de vídeo AMD/Radeon/Nouveau/Vesa/
fbdev/ATI/QXL/VMware, aspell, canberra...) e depois o setup.sh
instalava RetroArch, Falkon, temas etc. — tudo ANTES da tela
bonita, na tela preta, sem porcentagem. O Gustavo ficou meia hora
olhando "status: running" e reclamou com razão.

Agora:
1. Só o MÍNIMO pra tela bonita abrir: X enxuto (xserver-xorg-core
   já traz o driver modesetting, que é o que o virtio-ramfb do UTM
   usa; entrada só libinput), Openbox, Dock (plank), Python/Tk/PIL
   pros apps e fonte Noto. Sem xorg, sem xfce4-goodies, sem
   lightdm, sem git (baixa o tarball do GitHub com curl).
2. Porcentagem DE VERDADE: o apt reporta o progresso pelo
   APT::Status-Fd (dlstatus/pmstatus) e o curl pelo tamanho
   baixado; tudo vira o estado JSON que a tela preta
   (progresso_console.py) e depois a tela gráfica
   (apps/tela_instalacao.py) mostram com % grande e tempo real.
3. O pesado (emuladores, temas, Firefox...) NÃO instala aqui:
   vira opcional já dentro da tela bonita, com a mesma tela de
   porcentagem (instalar-opcionais.sh), quando ele quiser.

Roda como root pelo cloud-init (runcmd), uma vez só.
Uso de teste: instalar-primeiro-boot.py --teste (não instala nada;
exercita as etapas com trabalho real de contagem/hash pra provar a
tela com % real de teste local).
"""
import hashlib, json, os, re, subprocess, sys, tarfile, time
import urllib.request

ESTADO = "/tmp/computador-retro-instalacao.json"
INICIO = time.time()
LOG = "/var/log/computador-retro-instalacao.log"

# Mínimo pra tela bonita. NÃO voltar com: xorg, xfce4, xfce4-goodies,
# lightdm, git, retroarch & cia. no primeiro boot.
PACOTES_MINIMOS = [
    "ca-certificates", "curl",
    "xserver-xorg-core",            # modesetting = virtio-ramfb do UTM
    "xserver-xorg-input-libinput",  # teclado/mouse/toque, sem input-all
    "xinit", "openbox",             # sessão gráfica leve, sem lightdm
    "plank",                        # a Dock
    "python3-tk", "python3-pil", "python3-pil.imagetk",  # apps do Retrô
    "fonts-noto-core",              # Noto Sans (sem fonts-noto inteiro)
    "xdotool", "wmctrl", "x11-utils",  # vigia da Dock
    "dbus-x11",
]

# Peso de cada etapa no total (soma 100)
ETAPAS = {"preparar": (0, 5), "lista": (5, 12), "sistema": (12, 68),
          "apps": (68, 86), "configurar": (86, 100)}


def estado(etapa_chave, fracao, etapa, detalhe="", pronto=False, erro=""):
    ini, fim = ETAPAS[etapa_chave]
    pct = ini + (fim - ini) * max(0.0, min(1.0, fracao))
    dados = {"porcentagem": round(pct, 1), "etapa": etapa,
             "detalhe": detalhe, "inicio": INICIO,
             "pronto": pronto, "erro": erro}
    tmp = ESTADO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False)
    os.replace(tmp, ESTADO)
    return dados


def rodar(cmd, **kw):
    with open(LOG, "a", encoding="utf-8") as log:
        return subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT,
                              **kw)


def apt_instalar_minimo():
    """apt com porcentagem real via APT::Status-Fd."""
    estado("lista", 0, "Baixando a lista de pacotes",
           "só o essencial, sem drivers de vídeo inúteis")
    env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
    rodar(["apt-get", "update", "-o", "Acquire::Languages=none"], env=env)
    estado("sistema", 0, "Baixando o sistema mínimo",
           f"{len(PACOTES_MINIMOS)} pacotes essenciais")
    # fd 3 = status do apt: dlstatus:<pct>:... e pmstatus:<pkg>:<pct>:...
    r_fd, w_fd = os.pipe()
    with open(LOG, "a", encoding="utf-8") as log:
        proc = subprocess.Popen(
            ["apt-get", "install", "-y", "--no-install-recommends",
             "-o", "APT::Status-Fd=3"] + PACOTES_MINIMOS,
            stdout=log, stderr=subprocess.STDOUT, env=env,
            pass_fds=(w_fd,), preexec_fn=lambda: os.dup2(w_fd, 3))
    os.close(w_fd)
    baixados = instalados = 0
    with os.fdopen(r_fd, encoding="utf-8", errors="replace") as status:
        for linha in status:
            partes = linha.strip().split(":")
            if len(partes) >= 2 and partes[0] == "dlstatus":
                baixados = float(partes[1])
                estado("sistema", baixados / 100 * 0.45,
                       "Baixando o sistema mínimo",
                       f"download em {baixados:.0f}%")
            elif len(partes) >= 3 and partes[0] == "pmstatus":
                instalados = float(partes[2])
                estado("sistema", 0.45 + instalados / 100 * 0.55,
                       "Instalando o sistema mínimo",
                       f"instalando {partes[1]}")
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("o apt falhou; veja " + LOG)


def baixar_apps(destino="/home/gustavo/computador-retro"):
    """Tarball do GitHub com % pelo tamanho baixado (sem instalar git)."""
    estado("apps", 0, "Baixando os apps do Computador Retrô")
    url = ("https://codeload.github.com/programacaogu/"
           "computador-retro/tar.gz/refs/heads/main")
    tmp = "/tmp/computador-retro.tar.gz"
    with urllib.request.urlopen(url, timeout=120) as resp, \
            open(tmp, "wb") as f:
        total = int(resp.headers.get("Content-Length") or 0)
        lido = 0
        while True:
            bloco = resp.read(65536)
            if not bloco:
                break
            f.write(bloco)
            lido += len(bloco)
            if total:
                estado("apps", lido / total * 0.8,
                       "Baixando os apps do Computador Retrô",
                       f"{lido / 1048576:.1f} MB de {total / 1048576:.1f} MB")
    estado("apps", 0.85, "Descompactando os apps")
    os.makedirs(destino, exist_ok=True)
    with tarfile.open(tmp) as tar:
        membros = tar.getmembers()
        for m in membros:  # tira a pasta computador-retro-main/ da frente
            m.name = m.name.split("/", 1)[1] if "/" in m.name else m.name
        tar.extractall(destino, members=[m for m in membros if m.name])
    rodar(["chown", "-R", "gustavo:gustavo", destino])


def configurar_entrada():
    """Autologin no tty1 + startx/Openbox: abre direto na tela bonita."""
    estado("configurar", 0.2, "Configurando a entrada automática")
    os.makedirs("/etc/systemd/system/getty@tty1.service.d", exist_ok=True)
    with open("/etc/systemd/system/getty@tty1.service.d/autologin.conf",
              "w", encoding="utf-8") as f:
        f.write("[Service]\nExecStart=\nExecStart=-/sbin/agetty "
                "--autologin gustavo --noclear %I $TERM\n")
    xinitrc = "/home/gustavo/.xinitrc"
    with open(xinitrc, "w", encoding="utf-8") as f:
        f.write(
            "# Computador Retrô: tela bonita direto, sem tela de login\n"
            "cd ~/computador-retro\n"
            "python3 apps/barra_menus.py &\n"
            "python3 apps/ilha.py &\n"
            "python3 apps/tela_inicial.py &\n"
            "python3 apps/dock_vidro.py &\n"
            "exec openbox\n")
    bash_profile = "/home/gustavo/.bash_profile"
    with open(bash_profile, "a", encoding="utf-8") as f:
        f.write('\n# Computador Retrô: entra na tela bonita ao ligar\n'
                'if [ -z "$DISPLAY" ] && [ "$(tty)" = "/dev/tty1" ]; then\n'
                "  exec startx\nfi\n")
    rodar(["chown", "-R", "gustavo:gustavo", "/home/gustavo"])
    estado("configurar", 1, "Quase lá", pronto=True)


def main():
    estado("preparar", 0.5, "Preparando a instalação",
           "agora com porcentagem, sem agonia")
    apt_instalar_minimo()
    baixar_apps()
    configurar_entrada()


def teste():
    """Prova local: etapas reais de trabalho (hash de arquivos do
    projeto), % calculado do trabalho feito — sem instalar nada."""
    global ESTADO
    if len(sys.argv) > 2:
        ESTADO = sys.argv[2]
    proj = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    arquivos = []
    for raiz, _, nomes in os.walk(proj):
        if "__pycache__" in raiz:
            continue
        arquivos += [os.path.join(raiz, n) for n in nomes]
    total = max(1, len(arquivos))
    estado("preparar", 1, "Preparando a instalação",
           "teste local da tela de porcentagem")
    for i, caminho in enumerate(arquivos, 1):
        try:
            with open(caminho, "rb") as f:
                hashlib.sha256(f.read()).digest()
        except OSError:
            pass
        if i % 5 == 0 or i == total:
            estado("sistema", i / total, "Instalando o sistema mínimo",
                   f"arquivo {i} de {total} (teste local)")
            time.sleep(0.05)
    estado("configurar", 1, "Quase lá", pronto=True)


if __name__ == "__main__":
    try:
        if "--teste" in sys.argv:
            teste()
        else:
            main()
    except Exception as e:  # a tela mostra o erro em português simples
        estado("configurar", 0, "Deu um problema na instalação",
               erro=f"Deu um problema: {e}. Tire uma foto desta tela "
                    "e mande pro Muse.")
        raise
