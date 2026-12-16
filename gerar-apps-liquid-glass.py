#!/usr/bin/env python3
"""Gera visual Apple/Liquid Glass original da v3: icones squircle de vidro,
papeis de parede, tema da dock, CSS e atalhos .desktop na home indicada."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")

def font(size, bold=True):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for n in names:
        p = f"/usr/share/fonts/truetype/dejavu/{n}"
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def squircle_mask(size, radius_ratio=0.28):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([2, 2, size - 3, size - 3], radius=int(size * radius_ratio), fill=255)
    return m

def gradient(size, top, bottom):
    img = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(img)
    for y in range(size):
        d.line([(0, y), (size, y)], fill=lerp(top, bottom, y / max(size - 1, 1)))
    return img

def glass_finish(img):
    size = img.width
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # brilho superior de vidro
    d.ellipse([-size * 0.25, -size * 0.55, size * 1.25, size * 0.42], fill=(255, 255, 255, 78))
    d.rounded_rectangle([3, 3, size - 4, size - 4], radius=int(size * 0.28),
                        outline=(255, 255, 255, 150), width=max(2, size // 90))
    overlay = overlay.filter(ImageFilter.GaussianBlur(size // 90 + 1))
    out = img.convert("RGBA")
    out.alpha_composite(overlay)
    out.putalpha(squircle_mask(size))
    return out

def draw_glyph(d, kind, s):
    w = max(7, s // 22)
    white = (255, 255, 255, 255)
    if kind == "browser":
        d.ellipse([s*.24, s*.24, s*.76, s*.76], outline=white, width=w)
        d.polygon([(s*.62, s*.38), (s*.52, s*.52), (s*.38, s*.62), (s*.48, s*.48)], fill=(255,90,90,255))
        d.ellipse([s*.47, s*.47, s*.53, s*.53], fill=white)
    elif kind == "files":
        d.rounded_rectangle([s*.18, s*.30, s*.82, s*.74], radius=s//18, fill=(255,255,255,235))
        d.rounded_rectangle([s*.18, s*.24, s*.48, s*.38], radius=s//22, fill=(255,255,255,235))
        d.line([(s*.18, s*.42), (s*.82, s*.42)], fill=(90,170,240,255), width=w)
    elif kind == "calculator":
        for r in range(3):
            for c in range(3):
                x, y = s*(.28+c*.17), s*(.30+r*.17)
                d.ellipse([x, y, x+s*.09, y+s*.09], fill=white)
        d.rectangle([s*.28, s*.78, s*.72, s*.86], fill=(255,180,60,255))
    elif kind == "terminal":
        d.text((s*.30, s*.34), ">_", font=font(int(s*.34)), fill=white, anchor="mm")
        d.text((s*.62, s*.34), "", font=font(10), fill=white)
    elif kind == "editor":
        d.rounded_rectangle([s*.28, s*.20, s*.72, s*.80], radius=s//24, fill=(255,255,255,240))
        for i in range(4):
            y = s*(.36+i*.11)
            d.line([(s*.36, y), (s*.64, y)], fill=(120,130,150,255), width=max(4, s//42))
    elif kind == "games":
        d.rounded_rectangle([s*.16, s*.36, s*.84, s*.68], radius=s//7, fill=(255,255,255,240))
        d.line([(s*.32, s*.46), (s*.32, s*.58)], fill=(60,60,80,255), width=w)
        d.line([(s*.26, s*.52), (s*.38, s*.52)], fill=(60,60,80,255), width=w)
        for x, y, c in [(.66,.46,(255,90,90,255)),(.74,.54,(80,200,120,255))]:
            d.ellipse([s*x-s*.035, s*y-s*.035, s*x+s*.035, s*y+s*.035], fill=c)
    elif kind == "reminders":
        for i, c in enumerate([(255,150,50,255),(80,200,120,255),(90,160,255,255)]):
            y = s*(.30+i*.18)
            d.ellipse([s*.24, y, s*.34, y+s*.10], fill=c)
            d.line([(s*.42, y+s*.05), (s*.76, y+s*.05)], fill=white, width=w)
    elif kind == "settings":
        cx = cy = s/2
        for a in range(0, 360, 45):
            x, y = cx+math.cos(math.radians(a))*s*.24, cy+math.sin(math.radians(a))*s*.24
            d.line([(cx, cy), (x, y)], fill=white, width=int(w*1.5))
        d.ellipse([s*.34, s*.34, s*.66, s*.66], fill=white)
        d.ellipse([s*.43, s*.43, s*.57, s*.57], fill=(120,130,150,255))
    elif kind == "calendar":
        d.rounded_rectangle([s*.22, s*.24, s*.78, s*.78], radius=s//20, fill=(255,255,255,245))
        d.rectangle([s*.22, s*.24, s*.78, s*.40], fill=(255,80,80,255))
        d.text((s*.50, s*.62), "14", font=font(int(s*.30)), fill=(50,50,60,255), anchor="mm")
    elif kind == "photos":
        d.ellipse([s*.60, s*.24, s*.76, s*.40], fill=(255,205,60,255))
        d.polygon([(s*.18,s*.76),(s*.42,s*.44),(s*.58,s*.62),(s*.68,s*.50),(s*.84,s*.76)], fill=(255,255,255,240))
    elif kind == "music":
        d.text((s*.52, s*.50), "♪", font=font(int(s*.52)), fill=white, anchor="mm")
    elif kind == "software":
        d.rounded_rectangle([s*.26, s*.34, s*.74, s*.78], radius=s//18, outline=white, width=w)
        d.arc([s*.36, s*.18, s*.64, s*.48], 180, 360, fill=white, width=w)
    elif kind == "screens":
        d.rounded_rectangle([s*.16, s*.30, s*.58, s*.66], radius=s//24, outline=white, width=w)
        d.rounded_rectangle([s*.48, s*.22, s*.86, s*.58], radius=s//24, fill=(255,255,255,225))
    elif kind == "canva":
        d.text((s*.50, s*.52), "C", font=font(int(s*.58)), fill=white, anchor="mm")
    elif kind == "help":
        d.text((s*.50, s*.50), "?", font=font(int(s*.55)), fill=white, anchor="mm")
    elif kind == "office":
        d.rounded_rectangle([s*.28, s*.20, s*.72, s*.80], radius=s//24, fill=(255,255,255,240))
        d.text((s*.50, s*.50), "A", font=font(int(s*.36)), fill=(40,110,220,255), anchor="mm")

APPS = [
    # id, nome, exec, glyph, cor topo, cor baixo, categorias
    ("navegador", "Navegador", "falkon", "browser", (70,180,255), (30,90,230), "Network;WebBrowser;"),
    ("arquivos", "Arquivos", "thunar", "files", (110,205,255), (40,130,240), "FileManager;"),
    ("calculadora", "Calculadora", "galculator", "calculator", (70,75,95), (25,28,40), "Utility;Calculator;"),
    ("terminal", "Terminal", "xfce4-terminal", "terminal", (55,60,75), (15,18,28), "System;TerminalEmulator;"),
    ("editor", "Editor", "mousepad", "editor", (255,205,90), (245,150,40), "Utility;TextEditor;"),
    ("jogos", "Jogos Retro", "retroarch", "games", (190,90,255), (95,45,210), "Game;Emulator;"),
    ("lembretes", "Lembretes", "python3 /usr/share/computador-retro/apps/lembretes.py", "reminders", (255,170,80), (245,105,45), "Utility;"),
    ("ajustes", "Ajustes", "xfce4-settings-manager", "settings", (185,195,210), (110,125,150), "Settings;"),
    ("calendario", "Calendário", "gnome-calendar", "calendar", (255,255,255), (225,232,245), "Office;Calendar;"),
    ("fotos", "Fotos", "ristretto", "photos", (120,225,190), (35,165,190), "Graphics;Viewer;"),
    ("musica", "Música", "xfce4-terminal -e 'echo Música: coloque suas músicas em ~/Music'", "music", (255,110,170), (220,45,105), "Audio;Music;"),
    ("programas", "Programas", "xfce4-appfinder", "software", (90,200,255), (45,110,235), "Utility;"),
    ("multi-tela", "Multi-tela", "arandr", "screens", (110,230,210), (35,160,175), "Settings;"),
    ("documentos", "Documentos", "libreoffice", "office", (120,190,255), (45,105,220), "Office;"),
    ("ajuda", "Ajuda", "mousepad ~/AJUDA-Computador-Retro.md", "help", (170,220,255), (80,150,235), "Utility;"),
    ("canva", "Canva", "/usr/share/computador-retro/abrir-canva", "canva", (0,196,204), (125,42,232), "Graphics;Network;"),
]

def make_icons():
    base = os.path.join(HOME, ".local/share/icons/LiquidGlass")
    for size in (48, 64, 128, 256):
        os.makedirs(os.path.join(base, f"{size}x{size}/apps"), exist_ok=True)
    with open(os.path.join(base, "index.theme"), "w", encoding="utf-8") as f:
        f.write("[Icon Theme]\nName=LiquidGlass\nComment=Icones squircle de vidro originais\n"
                "Inherits=Papirus,Adwaita,hicolor\nDirectories=" +
                ",".join(f"{s}x{s}/apps" for s in (48,64,128,256)) + "\n\n" +
                "\n".join(f"[{s}x{s}/apps]\nSize={s}\nContext=Applications\nType=Fixed\n" for s in (48,64,128,256)))
    for app_id, name, exe, glyph, top, bottom, cats in APPS:
        for size in (48, 64, 128, 256):
            img = gradient(size, top, bottom).convert("RGBA")
            d = ImageDraw.Draw(img, "RGBA")
            draw_glyph(d, glyph, size)
            img = glass_finish(img)
            img.save(os.path.join(base, f"{size}x{size}/apps/liquid-{app_id}.png"))
    # atalhos .desktop com os icones novos
    apps_dir = os.path.join(HOME, ".local/share/applications")
    os.makedirs(apps_dir, exist_ok=True)
    for app_id, name, exe, glyph, top, bottom, cats in APPS:
        with open(os.path.join(apps_dir, f"liquid-{app_id}.desktop"), "w", encoding="utf-8") as f:
            f.write(f"[Desktop Entry]\nType=Application\nName={name}\nExec={exe}\n"
                    f"Icon=liquid-{app_id}\nCategories={cats}\nTerminal=false\n")

def wallpaper(path, stops, orbs, seed=0):
    W, H = 1920, 1200
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        seg = min(int(t * (len(stops) - 1)), len(stops) - 2)
        local = t * (len(stops) - 1) - seg
        d.line([(0, y), (W, y)], fill=lerp(stops[seg], stops[seg + 1], local))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i, (cx, cy, r, color, alpha) in enumerate(orbs):
        ld.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color + (alpha,))
        ld.ellipse([cx-r*.55, cy-r*.75, cx+r*.15, cy-r*.05], fill=(255,255,255,55))
        ld.arc([cx-r, cy-r, cx+r, cy+r], 200+seed*20, 330+seed*20, fill=(255,255,255,120), width=5)
    layer = layer.filter(ImageFilter.GaussianBlur(38))
    img = img.convert("RGBA"); img.alpha_composite(layer)
    img.convert("RGB").save(path, quality=92)

def make_wallpapers():
    pics = os.path.join(HOME, "Pictures/papeis-de-parede")
    os.makedirs(pics, exist_ok=True)
    specs = [
        ("liquid-azul.jpg", [(35,110,235),(40,190,225),(150,90,230)],
         [(420,330,330,(90,210,255),150),(1450,820,430,(255,120,200),120),(1600,240,240,(255,220,130),110)]),
        ("liquid-rosa.jpg", [(245,110,175),(170,90,235),(60,120,240)],
         [(480,850,380,(255,190,220),140),(1500,330,360,(120,220,255),130),(1050,950,260,(255,230,160),110)]),
        ("liquid-verde.jpg", [(25,175,150),(45,205,190),(35,110,220)],
         [(430,320,320,(170,255,220),140),(1480,850,420,(90,190,255),125),(1580,260,230,(255,255,190),100)]),
        ("liquid-noite.jpg", [(18,25,70),(55,45,130),(20,90,160)],
         [(460,360,330,(110,140,255),150),(1460,830,430,(190,110,255),120),(1600,250,240,(140,230,255),110)]),
    ]
    for i, (name, stops, orbs) in enumerate(specs):
        wallpaper(os.path.join(pics, name), stops, orbs, seed=i)
    # padrao
    wallpaper(os.path.join(HOME, "Pictures/papel-de-parede-liquid-glass.jpg"),
              specs[0][1], specs[0][2], seed=0)

def write_configs():
    os.makedirs(os.path.join(HOME, ".config/gtk-3.0"), exist_ok=True)
    with open(os.path.join(HOME, ".config/gtk-3.0/gtk.css"), "w", encoding="utf-8") as f:
        f.write("""
/* Liquid Glass v3: vidro translucido, cantos redondos, sombra suave */
window, .window-frame { border-radius: 18px; }
headerbar, .titlebar { border-radius: 18px 18px 0 0; padding: 4px 10px;
  background-image: linear-gradient(to bottom, alpha(@theme_bg_color,0.88), alpha(@theme_bg_color,0.78)); }
button { border-radius: 12px; padding: 6px 14px; }
entry, spinbutton { border-radius: 12px; padding: 6px 10px; }
menu, .menu, popover { border-radius: 16px; padding: 6px; }
tooltip { border-radius: 12px; }
scrollbar slider { border-radius: 99px; min-width: 8px; min-height: 8px; }
* { font-family: "Noto Sans", sans-serif; }
""")
    with open(os.path.join(HOME, ".config/gtk-3.0/settings.ini"), "w", encoding="utf-8") as f:
        f.write("[Settings]\ngtk-theme-name=Materia-light-compact\ngtk-icon-theme-name=LiquidGlass\n"
                "gtk-font-name=Noto Sans 10\ngtk-cursor-theme-name=Adwaita\n")
    # tema da dock: vidro translucido
    theme = os.path.join(HOME, ".local/share/plank/themes/LiquidGlass")
    os.makedirs(theme, exist_ok=True)
    with open(os.path.join(theme, "dock.theme"), "w", encoding="utf-8") as f:
        f.write("""[PlankTheme]
TopRoundness=22
BottomRoundness=22
LineWidth=1
OuterStrokeColor=255;;255;;255;;150
FillStartColor=240;;248;;255;;95
FillEndColor=190;;220;;255;;70
InnerStrokeColor=255;;255;;255;;90
[PlankDockTheme]
HorizPadding=4
TopPadding=3
BottomPadding=3
ItemPadding=3
IndicatorSize=5
IconShadowSize=2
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
GlowSize=30
GlowTime=10000
GlowPulseTime=2000
UrgentHueShift=150
ItemMoveTime=450
CascadeHide=true
BadgeEnabled=true
""")
    # Spotlight / rofi mais liquid
    os.makedirs(os.path.join(HOME, ".config/rofi"), exist_ok=True)
    with open(os.path.join(HOME, ".config/rofi/config.rasi"), "w", encoding="utf-8") as f:
        f.write("""
configuration {
  modi: "drun,run,filebrowser";
  show-icons: true;
  icon-theme: "LiquidGlass";
  display-drun: "Buscar";
  drun-display-format: "{name}";
  font: "Noto Sans 13";
}
* {
  fg: #1c2733;
  accent: #2f7df6;
  background-color: transparent;
  text-color: @fg;
}
window {
  width: 680px;
  border-radius: 26px;
  border: 1px;
  border-color: rgba ( 255, 255, 255, 75 % );
  background-color: rgba ( 245, 250, 255, 88 % );
  padding: 20px;
}
mainbox { spacing: 14px; }
inputbar { spacing: 10px; padding: 8px 6px; }
prompt { text-color: @accent; font: "Noto Sans Bold 15"; }
entry {
  placeholder: "Buscar aplicativos e arquivos";
  font: "Noto Sans 17";
}
listview { lines: 7; spacing: 6px; }
element {
  padding: 9px 12px;
  border-radius: 16px;
  spacing: 14px;
  background-color: rgba ( 255, 255, 255, 38 % );
}
element selected { background-color: rgba ( 47, 125, 246, 18 % ); }
element-icon { size: 44px; }
element-text { vertical-align: 0.5; }
""")
    os.makedirs(os.path.join(HOME, ".local/bin"), exist_ok=True)
    with open(os.path.join(HOME, ".local/bin/spotlight"), "w", encoding="utf-8") as f:
        f.write("#!/bin/sh\nexec rofi -show drun\n")
    os.chmod(os.path.join(HOME, ".local/bin/spotlight"), 0o755)

if __name__ == "__main__":
    make_icons(); make_wallpapers(); write_configs()
    print("visual v3 gerado em", HOME)
