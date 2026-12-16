#!/usr/bin/env python3
"""v8 MacBook: suave, arredondado, sem cara de terminal.

- Papel de parede aurora do Gustavo como padrao (desktop + bloqueio)
- Desktop limpa, sem icones tecnicos; terminal escondido da dock
- Cantos bem arredondados, compositor com fade suave, dock com zoom
Uso: aplicar-visual-macbook-v8.py [HOME]
"""
import base64, os, shutil, sys

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")
PROJ = os.path.dirname(os.path.abspath(__file__))

def write(rel, text):
    p = os.path.join(HOME, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p

def main():
    pics = os.path.join(HOME, "Pictures")
    os.makedirs(os.path.join(pics, "papeis-de-parede"), exist_ok=True)
    wall = None
    for src_name, dst_name in [
            ("papel-de-parede-aurora-1890.jpg", "papel-de-parede-aurora.jpg"),
            ("papel-de-parede-aurora.jpg", "papel-de-parede-aurora-original.jpg")]:
        src = os.path.join(PROJ, "assets", src_name)
        if not os.path.exists(src) and os.path.exists(src + ".b64"):
            with open(src + ".b64", "rb") as f:
                data = base64.b64decode(f.read())
            with open(src, "wb") as f:
                f.write(data)
        if os.path.exists(src):
            dst = os.path.join(pics, dst_name)
            shutil.copyfile(src, dst)
            shutil.copyfile(src, os.path.join(pics, "papeis-de-parede", dst_name))
            if wall is None:
                wall = dst
    if wall is None:
        print("AVISO: aurora nao encontrada em assets/")
        return

    # Desktop limpa: aurora em todos os monitores/areas, sem icones
    mons = ["monitor0", "monitorscreen", "monitorVirtual1", "monitorHDMI1",
            "monitoreDP1", "monitorDP1", "monitorVGA1", "monitorVirtual-1"]
    backdrop = ""
    for mon in mons:
        backdrop += f'      <property name="{mon}" type="empty">\n'
        for ws in range(4):
            backdrop += (f'        <property name="workspace{ws}" type="empty">'
                         f'<property name="color-style" type="int" value="0"/>'
                         f'<property name="image-style" type="int" value="5"/>'
                         f'<property name="last-image" type="string" value="{wall}"/>'
                         f'</property>\n')
        backdrop += "      </property>\n"
    write(".config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml",
          f"""<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-desktop" version="1.0">
  <property name="backdrop" type="empty">
    <property name="screen0" type="empty">
{backdrop}    </property>
  </property>
  <property name="desktop-icons" type="empty">
    <property name="style" type="int" value="0"/>
    <property name="icon-size" type="uint" value="64"/>
    <property name="show-home" type="bool" value="false"/>
    <property name="show-trash" type="bool" value="false"/>
    <property name="show-filesystem" type="bool" value="false"/>
    <property name="show-removable" type="bool" value="false"/>
  </property>
  <property name="desktop-menu" type="empty">
    <property name="show" type="bool" value="false"/>
  </property>
</channel>
""")

    # Janelas: semaforo a esquerda, compositor suave (fade, sombra leve)
    write(".config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml",
          """<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfwm4" version="1.0">
  <property name="general" type="empty">
    <property name="theme" type="string" value="LiquidGlass"/>
    <property name="button_layout" type="string" value="CHM|"/>
    <property name="title_alignment" type="string" value="center"/>
    <property name="use_compositing" type="bool" value="true"/>
    <property name="show_dock_shadow" type="bool" value="false"/>
    <property name="show_frame_shadow" type="bool" value="true"/>
    <property name="show_popup_shadow" type="bool" value="true"/>
    <property name="frame_opacity" type="int" value="96"/>
    <property name="inactive_opacity" type="int" value="100"/>
    <property name="move_opacity" type="int" value="92"/>
    <property name="resize_opacity" type="int" value="92"/>
    <property name="shadow_opacity" type="int" value="35"/>
    <property name="shadow_delta_x" type="int" value="0"/>
    <property name="shadow_delta_y" type="int" value="6"/>
    <property name="shadow_delta_height" type="int" value="4"/>
    <property name="workspace_count" type="int" value="4"/>
    <property name="wrap_windows" type="bool" value="true"/>
    <property name="snap_to_border" type="bool" value="true"/>
    <property name="snap_to_windows" type="bool" value="true"/>
    <property name="focus_delay" type="int" value="120"/>
    <property name="raise_delay" type="int" value="120"/>
  </property>
</channel>
""")

    # CSS: tudo bem arredondado, vidro suave, nada de cara nerd
    write(".config/gtk-3.0/gtk.css", """
/* v8 MacBook: suave e arredondado */
window, .window-frame { border-radius: 22px; }
headerbar, .titlebar { border-radius: 22px 22px 0 0; padding: 6px 12px;
  background-image: linear-gradient(to bottom, alpha(@theme_bg_color,0.92), alpha(@theme_bg_color,0.82)); }
button { border-radius: 99px; padding: 7px 16px; transition: all 180ms ease; }
entry, spinbutton, combobox button { border-radius: 99px; padding: 7px 14px; }
menu, .menu, popover { border-radius: 20px; padding: 8px; }
menuitem, modelbutton { border-radius: 12px; padding: 6px 12px; }
tooltip { border-radius: 14px; }
scrollbar slider { border-radius: 99px; min-width: 8px; min-height: 8px; }
notebook tab { border-radius: 14px 14px 0 0; padding: 6px 14px; }
.xfce4-panel { background-color: rgba(20,28,48,0.42); color: #ffffff;
  border-radius: 0 0 18px 18px; }
.xfce4-panel button { border-radius: 99px; color: #ffffff; }
* { font-family: "Noto Sans", sans-serif; }
""")

    # Dock amigavel, sem terminal: Arquivos, Navegador, Fotos, Musica,
    # Lembretes, Calendario, Calculadora, Jogos, Ajustes
    launchers = os.path.join(HOME, ".config/plank/dock1/launchers")
    if os.path.isdir(launchers):
        for old in os.listdir(launchers):
            os.remove(os.path.join(launchers, old))
    else:
        os.makedirs(launchers, exist_ok=True)
    for app in ["arquivos", "navegador", "canva", "fotos", "musica", "lembretes",
                "calendario", "calculadora", "jogos", "ajustes"]:
        write(f".config/plank/dock1/launchers/liquid-{app}.dockitem",
              "[PlankDockItemPreferences]\n"
              f"Launcher=file://{HOME}/.local/share/applications/liquid-{app}.desktop\n")

    # Terminal continua existindo, mas escondido das listas de apps
    term = os.path.join(HOME, ".local/share/applications/liquid-terminal.desktop")
    if os.path.exists(term):
        with open(term, encoding="utf-8") as f:
            txt = f.read()
        if "NoDisplay" not in txt:
            with open(term, "w", encoding="utf-8") as f:
                f.write(txt.rstrip() + "\nNoDisplay=true\n")

    # Tela de bloqueio com a aurora (config do xfce4-screensaver + app proprio)
    write(".config/xfce4/xfconf/xfce-perchannel-xml/xfce4-screensaver.xml",
          f"""<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-screensaver" version="1.0">
  <property name="lock" type="empty">
    <property name="enabled" type="bool" value="true"/>
  </property>
  <property name="saver" type="empty">
    <property name="enabled" type="bool" value="true"/>
    <property name="mode" type="int" value="1"/>
    <property name="image" type="string" value="{wall}"/>
  </property>
</channel>
""")
    write(".config/computador-retro/papel-parede.txt", wall + "\n")
    print("v8 MacBook aplicado: aurora padrao, desktop limpa, dock sem terminal")

if __name__ == "__main__":
    main()
