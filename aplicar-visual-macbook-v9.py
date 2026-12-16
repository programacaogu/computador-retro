#!/usr/bin/env python3
"""v10.2: apps padrao estilo MacBook, Biblioteca de Aplicativos no
lugar da aba de apps, Dock ABERTA na tela inicial (esconde com app
aberto, volta ao desktop: apps/dock_vigia.py), semaforo classico
vermelho/amarelo/verde em todas as janelas, ponteiro estilo MacBook,
Spotlight igual ao da Apple com o Muse.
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
    # Semaforo classico (vermelho/amarelo/verde a esquerda, simbolos no
    # hover, cinza na janela inativa): gera o tema XFWM LiquidGlass SEMPRE
    # aqui tambem — antes so o aplicar-visual-ipad-mac.sh gerava, entao uma
    # atualizacao/home nova ficava com o nome do tema mas sem os botoes.
    subprocess.run([sys.executable, os.path.join(PROJ,"gerar-semaforo-v5.py"), HOME],
                   check=False)
    # base v8 (aurora, desktop limpa, janelas arredondadas, semaforo CHM|)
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

    # Dock moderna Liquid Glass (v10.2): tema de vidro translucido
    # escrito aqui tambem, pra atualizacao ja trazer o visual novo
    # sem depender do gerador antigo. Pilula arredondada, borda com
    # brilho de refracao, gradiente azulado leve, indicador maior.
    write(".local/share/plank/themes/LiquidGlass/dock.theme",
          "[PlankTheme]\nTopRoundness=34\nBottomRoundness=34\n"
          "LineWidth=1\nOuterStrokeColor=255;;255;;255;;205\n"
          "FillStartColor=255;;255;;255;;72\n"
          "FillEndColor=170;;215;;255;;38\n"
          "InnerStrokeColor=255;;255;;255;;165\n\n"
          "[PlankDockTheme]\nHorizPadding=2.6\nTopPadding=1.8\n"
          "BottomPadding=2.0\nItemPadding=3.0\nIndicatorSize=5\n"
          "IconShadowSize=1.6\nUrgentBounceHeight=1.6666666666666667\n"
          "LaunchBounceHeight=0.625\nFadeOpacity=1\nClickTime=300\n"
          "UrgentBounceTime=600\nLaunchBounceTime=600\nActiveTime=300\n"
          "SlideTime=300\nFadeTime=250\nHideTime=250\nGlowSize=34\n"
          "GlowTime=10000\nGlowPulseTime=2000\nUrgentHueShift=150\n"
          "ItemMoveTime=450\nCascadeHide=true\nBadgeColor=0;;0;;0;;0\n")
    # Dock aberta na tela inicial (v10.1): comeca visivel ('none') e o
    # vigia (apps/dock_vigia.py) esconde ('auto') quando um app abre e
    # reabre ao voltar pro desktop. Zoom estilo Mac, ponteiro MacCursor.
    write(".config/gtk-3.0/settings.ini",
          "[Settings]\ngtk-cursor-theme-name=MacCursor\ngtk-cursor-theme-size=32\n"
          "gtk-theme-name=Materia-light\ngtk-icon-theme-name=Papirus\n"
          "gtk-font-name=Noto Sans 11\n")
    write(".config/computador-retro/dock-v9.txt",
          "v10.1: Dock aberta na tela inicial (hide-mode none), esconde "
          "com app aberto (auto) via apps/dock_vigia.py; Ajustes > Tela "
          "de Inicio > Manter a Dock visivel na tela inicial\n")
    autostart = (
        "[Desktop Entry]\nType=Application\nName=Dock e ponteiro MacBook\n"
        "Exec=sh -c \""
        "S=net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/; "
        "gsettings set $S hide-mode 'none'; "
        "gsettings set $S unhide-delay 0; "
        "gsettings set $S hide-delay 350; "
        "gsettings set $S icon-size 54; "
        "gsettings set $S zoom-enabled true; "
        "gsettings set $S zoom-percent 170; "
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
    # Vigia da Dock (v10.1): aberta na tela inicial, escondida com app
    # aberto/maximizado/tela cheia, reabre ao voltar pro desktop.
    write(".config/autostart/dock-vigia.desktop",
          "[Desktop Entry]\nType=Application\nName=Dock na tela inicial\n"
          f"Exec=python3 \"{PROJ}/apps/dock_vigia.py\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Semaforo em todas as janelas: reaplica tema+layout no login via
    # xfconf (vale na hora, mesmo se o xfwm4.xml tiver sido sobrescrito
    # pelo xfconfd) e regenera os botoes se faltarem.
    write(".config/autostart/semaforo-mac.desktop",
          "[Desktop Entry]\nType=Application\nName=Semaforo MacBook\n"
          "Exec=sh -c \""
          f"python3 \\\"{PROJ}/gerar-semaforo-v5.py\\\" >/dev/null 2>&1; "
          "xfconf-query -c xfwm4 -p /general/theme -s LiquidGlass 2>/dev/null || "
          "xfconf-query -c xfwm4 -p /general/theme -n -t string -s LiquidGlass; "
          "xfconf-query -c xfwm4 -p /general/button_layout -s 'CHM|' 2>/dev/null || "
          "xfconf-query -c xfwm4 -p /general/button_layout -n -t string -s 'CHM|'; "
          "xfconf-query -c xfwm4 -p /general/title_alignment -s center 2>/dev/null || "
          "xfconf-query -c xfwm4 -p /general/title_alignment -n -t string -s center\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    print("v10.2 aplicado: Biblioteca de Aplicativos, Dock aberta na "
          "tela inicial (vigia), semaforo em todas as janelas, ponteiro "
          "MacBook, Spotlight com o Muse")

if __name__ == "__main__":
    main()
