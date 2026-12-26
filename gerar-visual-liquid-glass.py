#!/usr/bin/env python3
"""Visual Liquid Glass do Computador Retro (v2).

Gera um papel de parede ORIGINAL em estilo Apple (gradiente vibrante,
orbes e aneis de vidro, sem copiar nenhum arquivo da Apple) e escreve
as configuracoes padrao numa home alvo:
  - dock Plank translucida "LiquidGlass", icones grandes (72px) com zoom
  - barra superior fina (24px), relogio e bateria
  - icones da area de trabalho grandes (64px)
  - tema claro vibrante, CSS de vidro, rofi/Spotlight arredondado
Uso: gerar-visual-liquid-glass.py [home-alvo]
"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter

HOME = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~"))
WALL_REL = "Pictures/papel-de-parede-liquid-glass.png"

def wallpaper(path, W=2560, H=1600):
    random.seed(42)
    # Base: gradiente diagonal indigo -> azul -> turquesa
    base = Image.new("RGB", (W, H))
    px = base.load()
    stops = [(0.0, (24, 18, 92)), (0.35, (38, 64, 196)), (0.65, (0, 150, 214)), (1.0, (0, 210, 190))]
    for y in range(H):
        for x in range(0, W, 4):
            t = (x / W * 0.55 + y / H * 0.45)
            for i in range(len(stops) - 1):
                if stops[i][0] <= t <= stops[i + 1][0]:
                    f = (t - stops[i][0]) / (stops[i + 1][0] - stops[i][0])
                    c = tuple(int(stops[i][1][k] + (stops[i + 1][1][k] - stops[i][1][k]) * f) for k in range(3))
                    break
            for dx in range(4):
                if x + dx < W:
                    px[x + dx, y] = c
    img = base.convert("RGBA")
    # Orbes coloridos bem desfocados (mesh gradient estilo Apple)
    orbs = [
        (0.82, 0.16, 0.46, (255, 122, 89)),   # coral
        (0.96, 0.52, 0.40, (255, 64, 160)),   # rosa
        (0.55, 0.78, 0.44, (124, 58, 237)),   # violeta
        (0.10, 0.88, 0.42, (0, 230, 170)),    # menta
        (0.22, 0.10, 0.34, (64, 190, 255)),   # ceu
        (0.62, 0.30, 0.30, (255, 196, 64)),   # ambar
    ]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for cx, cy, r, c in orbs:
        R = r * W
        d.ellipse([cx * W - R, cy * H - R, cx * W + R, cy * H + R], fill=c + (205,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(190)))
    # Aneis / bolhas de vidro com brilho na borda
    glass = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glass)
    rings = [(0.74, 0.62, 330), (0.30, 0.34, 210), (0.88, 0.86, 170), (0.12, 0.55, 120), (0.52, 0.14, 95)]
    for cx, cy, r in rings:
        x, y = cx * W, cy * H
        g.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 26))
        g.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, 150), width=5)
        # arco de brilho no canto superior esquerdo
        g.arc([x - r + 14, y - r + 14, x + r - 14, y + r - 14], start=115, end=215,
              fill=(255, 255, 255, 230), width=10)
        g.ellipse([x - r * 0.55, y - r * 0.72, x - r * 0.12, y - r * 0.42], fill=(255, 255, 255, 70))
    img.alpha_composite(glass.filter(ImageFilter.GaussianBlur(2)))
    # Feixe de luz diagonal suave
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    b = ImageDraw.Draw(beam)
    b.polygon([(W * 0.45, 0), (W * 0.78, 0), (W * 0.30, H), (W * 0.02, H)], fill=(255, 255, 255, 34))
    img.alpha_composite(beam.filter(ImageFilter.GaussianBlur(90)))
    # Vinheta leve para dar profundidade
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W * 0.25, -H * 0.25, W * 1.25, H * 1.25], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(260))
    dark = Image.new("RGBA", (W, H), (8, 6, 40, 110))
    img = Image.composite(img, Image.alpha_composite(img, dark), vig)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert("RGB").save(path)
    return path

def write(rel, content):
    p = os.path.join(HOME, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return p

def main():
    wall = wallpaper(os.path.join(HOME, WALL_REL))
    print("wallpaper:", wall, os.path.getsize(wall))

    # ---- Dock Liquid Glass (Plank) ----
    # v10.2: Dock moderna Liquid Glass - pilula de vidro translucida,
    # borda com brilho de refracao (stroke externo claro + interno
    # quase branco), preenchimento em gradiente azulado bem leve.
    write(".local/share/plank/themes/LiquidGlass/dock.theme", """[PlankTheme]
TopRoundness=30
BottomRoundness=30
LineWidth=1
OuterStrokeColor=255;;255;;255;;205
FillStartColor=255;;255;;255;;72
FillEndColor=170;;215;;255;;38
InnerStrokeColor=255;;255;;255;;80

[PlankDockTheme]
HorizPadding=2.6
TopPadding=1.8
BottomPadding=2.0
ItemPadding=3.0
IndicatorSize=5
IconShadowSize=1.4
UrgentBounceHeight=1.6666666666666667
LaunchBounceHeight=0.625
FadeOpacity=1
ClickTime=300
UrgentBounceTime=600
LaunchBounceTime=600
ActiveTime=300
SlideTime=300
FadeTime=250
HideTime=250
GlowSize=0
GlowTime=10000
GlowPulseTime=2000
UrgentHueShift=150
ItemMoveTime=450
CascadeHide=true
BadgeColor=0;;0;;0;;0
""")
    apps = ["org.kde.falkon", "thunar", "galculator", "org.xfce.mousepad",
            "xfce4-terminal", "retroarch", "org.gnome.Calendar", "org.gnome.Todo"]
    items = ", ".join("'%s.dockitem'" % a for a in apps)
    write(".config/plank/dock1/settings", f"""[PlankDockPreferences]
Alignment=3
AutoPinning=false
CurrentWorkspaceOnly=false
DockItems=[{items}]
HideMode=0
IconSize=68
LockItems=false
Monitor=
Offset=0
PinnedOnly=false
Position=3
PressureReveal=false
ShowDockItem=false
Theme=LiquidGlass
TooltipsEnabled=true
UnhideDelay=0
ZoomEnabled=true
ZoomPercent=155
""")
    for a in apps:
        write(f".config/plank/dock1/launchers/{a}.dockitem",
              "[PlankDockItemPreferences]\nLauncher=file:///usr/share/applications/%s.desktop\n" % a)

    # ---- Barra superior fina (24px) com relogio e bateria ----
    write(".config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml", """<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-panel" version="1.0">
  <property name="configver" type="int" value="2"/>
  <property name="panels" type="array">
    <value type="int" value="1"/>
    <property name="dark-mode" type="bool" value="false"/>
    <property name="panel-1" type="empty">
      <property name="position" type="string" value="p=6;x=0;y=0"/>
      <property name="length" type="uint" value="100"/>
      <property name="position-locked" type="bool" value="true"/>
      <property name="icon-size" type="uint" value="15"/>
      <property name="size" type="uint" value="24"/>
      <property name="background-style" type="uint" value="1"/>
      <property name="background-color" type="array">
        <value type="double" value="1"/>
        <value type="double" value="1"/>
        <value type="double" value="1"/>
        <value type="double" value="0.55"/>
      </property>
      <property name="plugin-ids" type="array">
        <value type="int" value="1"/>
        <value type="int" value="2"/>
        <value type="int" value="3"/>
        <value type="int" value="4"/>
        <value type="int" value="5"/>
        <value type="int" value="6"/>
      </property>
    </property>
  </property>
  <property name="plugins" type="empty">
    <property name="plugin-1" type="string" value="applicationsmenu">
      <property name="button-title" type="string" value="Computador Retro"/>
      <property name="show-button-title" type="bool" value="true"/>
      <property name="show-menu-icons" type="bool" value="true"/>
    </property>
    <property name="plugin-2" type="string" value="separator">
      <property name="expand" type="bool" value="true"/>
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-3" type="string" value="battery">
      <property name="display-label" type="bool" value="true"/>
    </property>
    <property name="plugin-4" type="string" value="pulseaudio">
      <property name="enable-keyboard-shortcuts" type="bool" value="true"/>
    </property>
    <property name="plugin-5" type="string" value="clock">
      <property name="mode" type="uint" value="2"/>
      <property name="digital-time-format" type="string" value="%H:%M"/>
      <property name="digital-date-format" type="string" value="%d/%m"/>
      <property name="digital-layout" type="uint" value="3"/>
    </property>
    <property name="plugin-6" type="string" value="actions">
      <property name="appearance" type="uint" value="0"/>
    </property>
  </property>
</channel>
""")

    # ---- Area de trabalho: wallpaper padrao + icones grandes ----
    # Caminho gravado de forma portatil; o aplicar-visual troca pela home real.
    wall_abs = os.path.join(HOME, WALL_REL)
    # Todos os nomes de monitor provaveis (Xvfb usa "screen"), 4 areas
    mons = ["monitor0", "monitorscreen", "monitorVirtual1", "monitorHDMI1",
            "monitoreDP1", "monitorDP1", "monitorVGA1", "monitorHDMI-1",
            "monitorVGA-1", "monitoreDP-1", "monitorDP-1",
            "monitorVirtual-1"]
    backdrop = ""
    for mon in mons:
        backdrop += f'      <property name="{mon}" type="empty">\n'
        for ws in range(4):
            backdrop += (f'        <property name="workspace{ws}" type="empty">'
                         f'<property name="color-style" type="int" value="0"/>'
                         f'<property name="image-style" type="int" value="5"/>'
                         f'<property name="last-image" type="string" value="{wall_abs}"/>'
                         f'</property>\n')
        backdrop += "      </property>\n"
    write(".config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-desktop" version="1.0">
  <property name="backdrop" type="empty">
    <property name="screen0" type="empty">
{backdrop}    </property>
  </property>
  <property name="desktop-icons" type="empty">
    <property name="icon-size" type="uint" value="64"/>
    <property name="show-home" type="bool" value="true"/>
    <property name="show-trash" type="bool" value="true"/>
    <property name="show-filesystem" type="bool" value="false"/>
    <property name="show-removable" type="bool" value="true"/>
    <property name="tooltip-size" type="double" value="64"/>
  </property>
  <property name="desktop-menu" type="empty">
    <property name="show" type="bool" value="true"/>
  </property>
</channel>
""")

    # ---- Tema claro vibrante, fonte menor na barra, icones Papirus ----
    write(".config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml", """<?xml version="1.0" encoding="UTF-8"?>
<channel name="xsettings" version="1.0">
  <property name="Net" type="empty">
    <property name="ThemeName" type="string" value="Materia-light"/>
    <property name="IconThemeName" type="string" value="Papirus"/>
    <property name="DoubleClickTime" type="int" value="400"/>
  </property>
  <property name="Gtk" type="empty">
    <property name="FontName" type="string" value="Noto Sans 10"/>
    <property name="MonospaceFontName" type="string" value="Noto Sans Mono 10"/>
    <property name="DecorationLayout" type="string" value="close,minimize,maximize:menu"/>
    <property name="ToolbarIconSize" type="int" value="4"/>
  </property>
  <property name="Xft" type="empty">
    <property name="Antialias" type="int" value="1"/>
    <property name="Hinting" type="int" value="1"/>
    <property name="HintStyle" type="string" value="hintslight"/>
    <property name="RGBA" type="string" value="rgb"/>
  </property>
</channel>
""")
    write(".config/gtk-3.0/settings.ini", """[Settings]
gtk-theme-name=Materia-light
gtk-icon-theme-name=Papirus
gtk-font-name=Noto Sans 10
gtk-toolbar-icon-size=GTK_ICON_SIZE_LARGE_TOOLBAR
""")
    write(".config/gtk-3.0/gtk.css", """/* Liquid Glass: vidro claro, cantos redondos, acento vibrante */
.xfce4-panel {
  background-color: rgba(255,255,255,0.55);
  color: #1b1b2f;
  font-size: 12px;
  border-bottom: 1px solid rgba(255,255,255,0.65);
  box-shadow: 0 2px 14px rgba(20,20,80,0.18);
}
.xfce4-panel button { border-radius: 9px; padding: 1px 8px; }
.xfce4-panel label { color: #1b1b2f; font-weight: 600; }
.xfce4-panel button:hover { background-color: rgba(255,255,255,0.75); }
window, .window-frame { border-radius: 16px; }
button { border-radius: 11px; padding: 6px 14px; }
entry { border-radius: 11px; padding: 6px 10px; }
* { font-family: "Noto Sans", sans-serif; }
""")

    # ---- Spotlight (rofi) vidro arredondado, icones grandes ----
    write(".config/rofi/config.rasi", """configuration {
  modi: "drun,run,filebrowser";
  show-icons: true;
  icon-theme: "Papirus";
  display-drun: "Buscar";
  drun-display-format: "{name}";
  font: "Noto Sans 14";
}
window {
  width: 680px;
  border-radius: 24px;
  padding: 20px;
  background-color: rgba(250,252,255,0.92);
  border: 1px;
  border-color: rgba(255,255,255,0.9);
}
inputbar { children: [entry]; padding: 10px 14px; border-radius: 16px;
           background-color: rgba(230,238,255,0.9); }
entry { placeholder: "Buscar aplicativos e arquivos"; }
listview { lines: 7; spacing: 6px; padding: 12px 4px 4px 4px; }
element { children: [element-icon, element-text]; padding: 9px 12px; border-radius: 14px; }
element-icon { size: 40px; }
element selected { background-color: rgba(10,132,255,0.88); text-color: white; }
""")
    write(".local/bin/spotlight", "#!/usr/bin/env bash\nexec rofi -show drun\n")
    os.chmod(os.path.join(HOME, ".local/bin/spotlight"), 0o755)
    # Pastas de jogos e Desktop
    for d in ["Desktop", "jogos/nes", "jogos/snes", "jogos/gameboy", "jogos/gba",
              "jogos/n64", "jogos/nds", "jogos/ps1", "jogos/ps2", "jogos/psp",
              "jogos/gamecube-wii", "jogos/mega-drive", "jogos/dreamcast",
              "jogos/windows", "jogos/android"]:
        os.makedirs(os.path.join(HOME, d), exist_ok=True)
    # Plank le gsettings/dconf (o arquivo settings e legado): grava no
    # banco dconf da home alvo para a dock ja nascer Liquid Glass.
    import subprocess
    dock_items = "[" + ", ".join("'%s.dockitem'" % a for a in apps) + "]"
    keyfile = f"""[/]
alignment='center'
auto-pinning=false
current-workspace-only=false
dock-items={dock_items}
hide-mode='none'
icon-size=68
items-alignment='center'
lock-items=false
monitor=''
offset=0
pinned-only=false
position='bottom'
pressure-reveal=false
show-dock-item=false
theme='LiquidGlass'
tooltips-enabled=true
unhide-delay=0
zoom-enabled=true
zoom-percent=155
"""
    env = dict(os.environ, HOME=HOME, XDG_CONFIG_HOME=os.path.join(HOME, ".config"))
    try:
        subprocess.run(["dbus-run-session", "--", "dconf", "load", "/net/launchpad/plank/docks/dock1/"],
                       input=keyfile.encode(), env=env, check=False, timeout=20)
    except Exception as e:
        print("aviso dconf plank:", e)
    # Autostart: reaplica no login e sobe a dock
    write(".config/autostart/liquid-glass-dock.desktop", """[Desktop Entry]
Type=Application
Name=Dock Liquid Glass
Exec=sh -c "gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ theme LiquidGlass; gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ icon-size 68; gsettings set net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/ zoom-enabled true; plank"
X-GNOME-Autostart-enabled=true
""")
    print("visual v2 escrito em", HOME)

if __name__ == "__main__":
    main()
