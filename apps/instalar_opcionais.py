#!/usr/bin/env python3
"""Instala os extras pesados JÁ DENTRO da tela bonita, com porcentagem.

Emuladores (RetroArch e núcleos), Falkon, Thunar, temas, Cheese etc.
não entram mais no primeiro boot (era a segunda leva de centenas de
pacotes na tela preta, sem porcentagem). Agora ele pede quando
quiser — Ajustes ou este script — e acompanha na tela de instalação
(apps/tela_instalacao.py) com % real do apt (APT::Status-Fd),
etapa em português e tempo decorrido. Pode continuar usando o
sistema enquanto instala.
"""
import json, os, subprocess, sys, time

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO = "/tmp/computador-retro-instalacao.json"
INICIO = time.time()

# A antiga lista do setup.sh (sem o que já vem no mínimo do 1º boot)
PACOTES_OPCIONAIS = """
retroarch libretro-nestopia libretro-snes9x libretro-mgba
libretro-mupen64plus-next libretro-melonds libretro-pcsx-rearmed
libretro-genesisplusgx libretro-flycast libretro-ppsspp
libretro-stella2014 libretro-dosbox-pure libretro-vice scummvm
arandr xfce4-display-settings earlyoom zram-tools xdg-utils falkon
thunar mousepad xfce4-terminal xfce4-panel xfce4-settings locales
rofi xfce4-appfinder xfce4-battery-plugin xfce4-power-manager
xfce4-datetime-plugin xfce4-whiskermenu-plugin xfce4-notifyd
librsvg2-common dconf-cli papirus-icon-theme materia-gtk-theme
curl xdotool wmctrl x11-utils cheese eog git
""".split()


def estado(pct, etapa, detalhe="", pronto=False, erro=""):
    dados = {"porcentagem": round(pct, 1), "etapa": etapa,
             "detalhe": detalhe, "inicio": INICIO,
             "pronto": pronto, "erro": erro}
    tmp = ESTADO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False)
    os.replace(tmp, ESTADO)


def main():
    # Abre a tela bonita de porcentagem (se houver tela gráfica)
    if os.environ.get("DISPLAY"):
        subprocess.Popen(
            [sys.executable, os.path.join(PROJ, "apps",
                                          "tela_instalacao.py")],
            start_new_session=True)
    estado(2, "Conferindo o que tem pra baixar",
           "você pode continuar usando o Computador Retrô")
    env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
    subprocess.run(["sudo", "apt-get", "update",
                    "-o", "Acquire::Languages=none"], env=env)
    # Nome sem candidato nesta distro (ex.: materia-gtk-theme
    # no Mint do Gustavo, 2026-12-26 19:55) nunca entra na
    # transacao: um nome inexistente derruba todos os extras.
    pacotes = []
    for pacote in PACOTES_OPCIONAIS:
        r = subprocess.run(["apt-cache", "policy", pacote],
                           capture_output=True, text=True)
        if any(linha.strip().startswith(("Candidate:", "Candidato:"))
               and "(none)" not in linha and "(nenhum)" not in linha
               for linha in r.stdout.splitlines()):
            pacotes.append(pacote)
    estado(8, "Baixando os extras",
           f"{len(pacotes)} extras (emuladores, temas...)")
    r_fd, w_fd = os.pipe()
    proc = subprocess.Popen(
        ["sudo", "apt-get", "install", "-y", "--no-install-recommends",
         "-o", "APT::Status-Fd=3"] + pacotes,
        env=env, pass_fds=(w_fd,),
        preexec_fn=lambda: os.dup2(w_fd, 3))
    os.close(w_fd)
    with os.fdopen(r_fd, encoding="utf-8", errors="replace") as status:
        for linha in status:
            partes = linha.strip().split(":")
            if len(partes) >= 2 and partes[0] == "dlstatus":
                estado(8 + float(partes[1]) * 0.42, "Baixando os extras",
                       f"download em {float(partes[1]):.0f}%")
            elif len(partes) >= 3 and partes[0] == "pmstatus":
                estado(50 + float(partes[2]) * 0.5,
                       "Instalando os extras",
                       f"instalando {partes[1]}")
    proc.wait()
    if proc.returncode == 0:
        estado(100, "Pronto!", "extras instalados", pronto=True)
    else:
        estado(0, "Deu um problema",
               erro="Alguns extras não instalaram. Tire uma foto "
                    "desta tela e mande pro Muse.")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
