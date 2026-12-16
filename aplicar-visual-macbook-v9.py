#!/usr/bin/env python3
"""v10: apps padrao estilo MacBook, Biblioteca de Aplicativos no
lugar da aba de apps, dock que so aparece com o mouse bem embaixo,
ponteiro estilo MacBook, Spotlight igual ao da Apple com o Muse.
Uso: aplicar-visual-macbook-v9.py [HOME]"""
import os, subprocess, sys

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, "apps"))
from apps_v9 import APPS  # registro oficial dos apps

DOCK = ["biblioteca","arquivos","firefox","notas","spotify","youtube","gmail",
        "maps","chatgpt","canva","airdrop","galeria","jogos","calculadora","ajustes","muse"]
NOMES_EXTRA = {"biblioteca": ("Biblioteca", f'python3 "{PROJ}/apps/apps_v9.py" biblioteca'),
               "spotlight": ("Spotlight", f'python3 "{PROJ}/apps/apps_v9.py" spotlight')}

def write(rel, text):
    p = os.path.join(HOME, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(text)
    return p

def main():
    # base v8 (aurora, desktop limpa, janelas arredondadas, semaforo)
    subprocess.run([sys.executable, os.path.join(PROJ,"aplicar-visual-macbook-v8.py"), HOME],
                   check=False)
    subprocess.run([sys.executable, os.path.join(PROJ,"gerar-icones-v9.py"), HOME], check=False)
    subprocess.run([sys.executable, os.path.join(PROJ,"gerar-cursor-mac.py"), HOME], check=False)

    # .desktop de todos os apps (Spotlight/Launchpad/menu enxergam todos)
    apps = {a[1]: (a[0], a[2]) for a in APPS}
    apps.update(NOMES_EXTRA)
    for chave, (nome, cmd) in apps.items():
        icone = os.path.join(HOME, f".local/share/icons/liquidglass/apps/128/{chave}.png")
        write(f".local/share/applications/liquid-{chave}.desktop",
              "[Desktop Entry]\nType=Application\n"
              f"Name={nome}\nExec=sh -c '{cmd}'\nIcon={icone}\n"
              "Categories=Utility;\nTerminal=false\n")

    # Dock: so os principais; o resto fica na Biblioteca/Spotlight
    launchers = os.path.join(HOME, ".config/plank/dock1/launchers")
    os.makedirs(launchers, exist_ok=True)
    for old in os.listdir(launchers):
        os.remove(os.path.join(launchers, old))
    for i, chave in enumerate(DOCK):
        write(f".config/plank/dock1/launchers/{i:02d}-{chave}.dockitem",
              "[PlankDockItemPreferences]\n"
              f"Launcher=file://{HOME}/.local/share/applications/liquid-{chave}.desktop\n")

    # Dock escondida: so aparece com o mouse bem embaixo da tela (auto),
    # sobe suave, zoom estilo Mac. Ponteiro MacCursor no GTK e no X.
    write(".config/gtk-3.0/settings.ini",
          "[Settings]\ngtk-cursor-theme-name=MacCursor\ngtk-cursor-theme-size=32\n"
          "gtk-theme-name=Materia-light\ngtk-icon-theme-name=Papirus\n"
          "gtk-font-name=Noto Sans 11\n")
    write(".config/computador-retro/dock-v9.txt",
          "hide-mode=auto (so aparece com o mouse bem embaixo)\n")
    autostart = (
        "[Desktop Entry]\nType=Application\nName=Dock e ponteiro MacBook\n"
        "Exec=sh -c \""
        "S=net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/; "
        "gsettings set $S hide-mode 'auto'; "
        "gsettings set $S unhide-delay 0; "
        "gsettings set $S hide-delay 350; "
        "gsettings set $S icon-size 56; "
        "gsettings set $S zoom-enabled true; "
        "gsettings set $S zoom-percent 160; "
        "gsettings set $S theme LiquidGlass; "
        "gsettings set $S position 'bottom'; "
        f"gsettings set $S dock-items \"[{','.join(chr(39)+f'{i:02d}-{c}.dockitem'+chr(39) for i,c in enumerate(DOCK))}]\"; "
        "gsettings set org.gnome.desktop.interface cursor-theme MacCursor; "
        "gsettings set org.gnome.desktop.interface cursor-size 32; "
        "xsetroot -cursor_name left_ptr 2>/dev/null; "
        "plank\"\nX-GNOME-Autostart-enabled=true\n")
    write(".config/autostart/dock-macbook-v9.desktop", autostart)

    # Spotlight igual ao da Apple: Ctrl+Espaco (e Cmd/Super+Espaco)
    write(".config/autostart/spotlight-atalho.desktop",
          "[Desktop Entry]\nType=Application\nName=Spotlight (atalho)\n"
          "Exec=sh -c \""
          f"xfconf-query -c xfce4-keyboard-shortcuts -p '/commands/custom/<Primary>space' -n -t string -s 'python3 {PROJ}/apps/apps_v9.py spotlight'; "
          f"xfconf-query -c xfce4-keyboard-shortcuts -p '/commands/custom/<Super>space' -n -t string -s 'python3 {PROJ}/apps/apps_v9.py spotlight'\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Muse no Spotlight: configuracao na 1a entrada
    write(".config/autostart/muse-spotlight.desktop",
          "[Desktop Entry]\nType=Application\nName=Muse Spotlight\n"
          f"Exec=sh -c 'python3 \"{PROJ}/apps/apps_v9.py\" muse'\n"
          "X-GNOME-Autostart-enabled=false\n")
    if not os.path.exists(os.path.join(HOME, ".config/computador-retro/muse.json")):
        write(".config/autostart/configurar-muse.desktop",
              "[Desktop Entry]\nType=Application\nName=Configurar Muse\n"
              f"Exec=sh -c 'test -f ~/.config/computador-retro/muse.json || "
              f"python3 \"{PROJ}/apps/apps_v9.py\" configurar-muse'\n"
              "X-GNOME-Autostart-enabled=true\n")
    # Ilha Dinamica (v10): pílula no topo, desativável nos Ajustes
    write(".config/autostart/ilha-dinamica.desktop",
          "[Desktop Entry]\nType=Application\nName=Ilha Dinâmica\n"
          f"Exec=python3 \"{PROJ}/apps/ilha.py\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    print("v10 aplicado: Biblioteca de Aplicativos, dock escondida "
          "(mouse embaixo), ponteiro MacBook, Spotlight com o Muse")

if __name__ == "__main__":
    main()
