#!/usr/bin/env python3
"""Visual v4 original, estilo macOS chic e menos Linux:
icones flat modernos SEM reflexo antigo e SEM fundo preto (alpha
transparente de verdade nos cantos), barra superior unica com todos
os botoes dentro dela, dock de vidro claro, Spotlight limpo."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")

def font(size, bold=True):
    nome = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    p = f"/usr/share/fonts/truetype/dejavu/{nome}"
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def glyph(d, kind, s):
    w = max(6, s // 24); white = (255, 255, 255, 255)
    if kind == "browser":
        d.ellipse([s*.24, s*.24, s*.76, s*.76], outline=white, width=w)
        d.polygon([(s*.63, s*.37), (s*.52, s*.52), (s*.37, s*.63), (s*.48, s*.48)],
                  fill=(255, 90, 90, 255))
    elif kind == "files":
        d.rounded_rectangle([s*.18, s*.32, s*.82, s*.74], radius=s//16, fill=white)
        d.rounded_rectangle([s*.18, s*.25, s*.50, s*.40], radius=s//20, fill=white)
    elif kind == "calculator":
        for r in range(3):
            for c in range(3):
                x, y = s*(.30+c*.16), s*(.32+r*.16)
                d.ellipse([x, y, x+s*.085, y+s*.085], fill=white)
        d.ellipse([s*.30, s*.80, s*.70, s*.885], fill=(255, 159, 10, 255))
    elif kind == "terminal":
        d.text((s*.50, s*.50), ">_", font=font(int(s*.36)), fill=white, anchor="mm")
    elif kind == "editor":
        d.rounded_rectangle([s*.29, s*.20, s*.71, s*.80], radius=s//22, fill=white)
        for i in range(4):
            y = s*(.37+i*.11)
            d.line([(s*.37, y), (s*.63, y)], fill=(140, 150, 165, 255), width=max(4, s//44))
    elif kind == "games":
        d.rounded_rectangle([s*.16, s*.37, s*.84, s*.67], radius=min(s//7, int(s*.14)), fill=white)
        d.line([(s*.32, s*.46), (s*.32, s*.58)], fill=(70, 60, 110, 255), width=w)
        d.line([(s*.26, s*.52), (s*.38, s*.52)], fill=(70, 60, 110, 255), width=w)
        for x, y, c in [(.66, .46, (255, 90, 90, 255)), (.74, .54, (70, 205, 130, 255))]:
            d.ellipse([s*x-s*.034, s*y-s*.034, s*x+s*.034, s*y+s*.034], fill=c)
    elif kind == "reminders":
        d.rounded_rectangle([s*.24, s*.22, s*.76, s*.78], radius=s//18, fill=white)
        for i, c in enumerate([(255, 159, 10, 255), (48, 209, 88, 255), (10, 132, 255, 255)]):
            y = s*(.36+i*.16)
            d.ellipse([s*.32, y, s*.40, y+s*.08], fill=c)
            d.line([(s*.47, y+s*.04), (s*.68, y+s*.04)], fill=(150, 150, 160, 255), width=w)
    elif kind == "settings":
        cx = cy = s/2
        for a in range(0, 360, 45):
            x, y = cx+math.cos(math.radians(a))*s*.23, cy+math.sin(math.radians(a))*s*.23
            d.line([(cx, cy), (x, y)], fill=white, width=int(w*1.6))
        d.ellipse([s*.35, s*.35, s*.65, s*.65], fill=white)
        d.ellipse([s*.44, s*.44, s*.56, s*.56], fill=(130, 140, 155, 255))
    elif kind == "calendar":
        d.rounded_rectangle([s*.22, s*.24, s*.78, s*.78], radius=s//18, fill=white)
        d.rounded_rectangle([s*.22, s*.24, s*.78, s*.42], radius=s//18, fill=(255, 69, 58, 255))
        d.rectangle([s*.22, s*.36, s*.78, s*.42], fill=(255, 69, 58, 255))
        d.text((s*.50, s*.63), "14", font=font(int(s*.28)), fill=(40, 40, 45, 255), anchor="mm")
    elif kind == "photos":
        d.ellipse([s*.59, s*.25, s*.75, s*.41], fill=(255, 214, 10, 255))
        d.polygon([(s*.18, s*.76), (s*.42, s*.45), (s*.58, s*.62), (s*.68, s*.51), (s*.84, s*.76)],
                  fill=white)
    elif kind == "music":
        d.text((s*.52, s*.50), "♪", font=font(int(s*.52)), fill=white, anchor="mm")
    elif kind == "software":
        d.rounded_rectangle([s*.27, s*.35, s*.73, s*.78], radius=s//16, outline=white, width=w)
        d.arc([s*.37, s*.19, s*.63, s*.49], 180, 360, fill=white, width=w)
    elif kind == "screens":
        d.rounded_rectangle([s*.16, s*.32, s*.57, s*.67], radius=s//22, outline=white, width=w)
        d.rounded_rectangle([s*.48, s*.24, s*.86, s*.59], radius=s//22, fill=white)
    elif kind == "help":
        d.text((s*.50, s*.50), "?", font=font(int(s*.54)), fill=white, anchor="mm")
    elif kind == "office":
        d.rounded_rectangle([s*.29, s*.20, s*.71, s*.80], radius=s//22, fill=white)
        d.text((s*.50, s*.50), "A", font=font(int(s*.36)), fill=(0, 113, 227, 255), anchor="mm")
    elif kind == "search":
        d.ellipse([s*.26, s*.26, s*.66, s*.66], outline=white, width=int(w*1.3))
        d.line([(s*.62, s*.62), (s*.80, s*.80)], fill=white, width=int(w*1.6))
    elif kind == "home":
        d.ellipse([s*.24, s*.24, s*.76, s*.76], outline=white, width=int(w*1.2))
        d.ellipse([s*.42, s*.42, s*.58, s*.58], fill=white)

APPS = [
    ("navegador", "Navegador", "falkon", "browser", (50, 170, 255), (10, 110, 235), "Network;WebBrowser;"),
    ("arquivos", "Arquivos", "thunar", "files", (90, 200, 255), (30, 140, 245), "FileManager;"),
    ("calculadora", "Calculadora", "python3 /usr/share/computador-retro/apps/calculadora.py",
     "calculator", (60, 60, 67), (28, 28, 30), "Utility;Calculator;"),
    ("terminal", "Terminal", "xfce4-terminal", "terminal", (55, 55, 62), (20, 20, 24), "System;"),
    ("editor", "Editor", "mousepad", "editor", (255, 204, 0), (255, 159, 10), "Utility;TextEditor;"),
    ("jogos", "Jogos Retro", "retroarch", "games", (175, 82, 222), (110, 50, 200), "Game;"),
    ("lembretes", "Lembretes", "python3 /usr/share/computador-retro/apps/lembretes.py",
     "reminders", (255, 255, 255), (232, 232, 238), "Utility;"),
    ("ajustes", "Ajustes", "python3 /usr/share/computador-retro/apps/ajustes.py",
     "settings", (200, 205, 215), (130, 140, 155), "Settings;"),
    ("calendario", "Calendário", "gnome-calendar", "calendar", (255, 255, 255), (232, 235, 242), "Office;"),
    ("fotos", "Fotos", "ristretto", "photos", (100, 220, 180), (30, 175, 185), "Graphics;"),
    ("musica", "Música", "xfce4-terminal", "music", (255, 100, 165), (225, 45, 105), "Audio;"),
    ("programas", "Programas", "xfce4-appfinder", "software", (80, 195, 255), (35, 115, 235), "Utility;"),
    ("multi-tela", "Multi-tela", "arandr", "screens", (90, 225, 205), (30, 165, 175), "Settings;"),
    ("documentos", "Documentos", "libreoffice", "office", (110, 185, 255), (40, 105, 220), "Office;"),
    ("ajuda", "Ajuda", "mousepad ~/AJUDA-Computador-Retro.md", "help", (160, 215, 255), (70, 145, 235), "Utility;"),
    ("busca", "Spotlight", "rofi -show drun", "search", (120, 130, 150), (80, 90, 110), "Utility;"),
    ("inicio", "Início", "xfce4-appfinder", "home", (90, 200, 255), (140, 90, 240), "Utility;"),
]

def make_icon(size, top, bottom, kind):
    """Flat moderno, sem reflexo, cantos 100% transparentes."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = Image.new("RGB", (size, size))
    gd = ImageDraw.Draw(grad)
    for y in range(size):
        gd.line([(0, y), (size, y)], fill=lerp(top, bottom, y / max(size - 1, 1)))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [2, 2, size - 3, size - 3], radius=int(size * 0.27), fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    glyph(d, kind, size)
    # reaplica a mascara: nada fora do squircle, nada de fundo preto
    alpha = img.split()[3]
    img.putalpha(Image.composite(alpha, Image.new("L", (size, size), 0), mask))
    return img

def main():
    base = os.path.join(HOME, ".local/share/icons/LiquidGlass")
    for size in (48, 64, 128, 256):
        os.makedirs(os.path.join(base, f"{size}x{size}/apps"), exist_ok=True)
    with open(os.path.join(base, "index.theme"), "w", encoding="utf-8") as f:
        f.write("[Icon Theme]\nName=LiquidGlass\nComment=Icones flat estilo macOS, originais\n"
                "Inherits=Papirus,Adwaita,hicolor\nDirectories=" +
                ",".join(f"{s}x{s}/apps" for s in (48, 64, 128, 256)) + "\n\n" +
                "\n".join(f"[{s}x{s}/apps]\nSize={s}\nContext=Applications\nType=Fixed\n"
                          for s in (48, 64, 128, 256)))
    for app_id, name, exe, kind, top, bottom, cats in APPS:
        for size in (48, 64, 128, 256):
            make_icon(size, top, bottom, kind).save(
                os.path.join(base, f"{size}x{size}/apps/liquid-{app_id}.png"))
    apps_dir = os.path.join(HOME, ".local/share/applications")
    os.makedirs(apps_dir, exist_ok=True)
    for app_id, name, exe, kind, top, bottom, cats in APPS:
        with open(os.path.join(apps_dir, f"liquid-{app_id}.desktop"), "w", encoding="utf-8") as f:
            f.write(f"[Desktop Entry]\nType=Application\nName={name}\nExec={exe}\n"
                    f"Icon=liquid-{app_id}\nCategories={cats}\nTerminal=false\n"
                    f"StartupWMClass=liquid-{app_id}\n")

    # CSS claro e chic, menos Linux
    os.makedirs(os.path.join(HOME, ".config/gtk-3.0"), exist_ok=True)
    with open(os.path.join(HOME, ".config/gtk-3.0/gtk.css"), "w", encoding="utf-8") as f:
        f.write("""
window, .window-frame { border-radius: 16px; }
headerbar, .titlebar { border-radius: 16px 16px 0 0; padding: 3px 10px;
  background-image: linear-gradient(to bottom, #f6f6f8, #ececf0);
  border-bottom: 1px solid #d9d9de; color: #1d1d1f; }
button { border-radius: 10px; padding: 5px 13px; }
entry, searchentry { border-radius: 10px; }
.xfce4-panel { background-color: rgba(246,246,248,0.92); color: #1d1d1f;
  border-bottom: 1px solid rgba(0,0,0,0.08); font-size: 12px; }
.xfce4-panel button { background: transparent; border: none; box-shadow: none;
  border-radius: 8px; padding: 2px 7px; color: #1d1d1f; }
.xfce4-panel button:hover { background-color: rgba(0,0,0,0.07); }
* { font-family: "Noto Sans", sans-serif; }
""")
    # pagina inicial do navegador estilo macOS
    with open(os.path.join(HOME, "inicio.html"), "w", encoding="utf-8") as f:
        f.write("""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<title>Computador Retrô</title>
<body style="font-family:-apple-system,'Noto Sans',sans-serif;background:linear-gradient(160deg,#f5f5f7,#e8eefc);color:#1d1d1f;margin:0;padding:70px 40px;text-align:center">
<h1 style="font-size:52px;font-weight:700;margin:0">Computador Retrô</h1>
<p style="color:#6e6e73;font-size:20px">Emuladores, Spotlight com Ctrl+Espaço, Ajustes com memória virtual e Modo Game.</p>
<div style="display:flex;gap:18px;justify-content:center;margin-top:44px;flex-wrap:wrap">
<div style="background:white;border-radius:22px;padding:26px 34px;box-shadow:0 8px 30px rgba(0,0,0,.08)">Jogos<br><b>Jogos Retro</b><br><span style="color:#6e6e73">clique num jogo e jogue</span></div>
<div style="background:white;border-radius:22px;padding:26px 34px;box-shadow:0 8px 30px rgba(0,0,0,.08)">Spotlight<br><b>Spotlight</b><br><span style="color:#6e6e73">busque qualquer app</span></div>
<div style="background:white;border-radius:22px;padding:26px 34px;box-shadow:0 8px 30px rgba(0,0,0,.08)">Ajustes<br><b>Ajustes</b><br><span style="color:#6e6e73">desempenho, visual ou game</span></div>
</div></body></html>
""")

    # icones de painel transparentes: lupa e engrenagem escuras, sem quadrado
    for size in (48, 64, 128, 256):
        dark = (45, 45, 52, 255); w = max(3, size // 14)
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse([size*.22, size*.22, size*.66, size*.66], outline=dark, width=w)
        d.line([(size*.60, size*.60), (size*.82, size*.82)], fill=dark, width=int(w*1.4))
        im.save(os.path.join(base, f"{size}x{size}/apps/liquid-busca-painel.png"))
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for a in range(0, 360, 45):
            x = size/2 + math.cos(math.radians(a))*size*.26
            y = size/2 + math.sin(math.radians(a))*size*.26
            d.line([(size/2, size/2), (x, y)], fill=dark, width=int(w*1.7))
        d.ellipse([size*.33, size*.33, size*.67, size*.67], fill=dark)
        d.ellipse([size*.43, size*.43, size*.57, size*.57], fill=(0, 0, 0, 0))
        im.save(os.path.join(base, f"{size}x{size}/apps/liquid-ajustes-painel.png"))
    print("visual v4 aplicado em", HOME)

if __name__ == "__main__":
    main()
