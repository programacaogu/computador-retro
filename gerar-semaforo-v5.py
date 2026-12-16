#!/usr/bin/env python3
"""Semaforo classico do MacBook/macOS (v5), tema XFWM original.

Botoes redondos vermelho/amarelo/verde no canto superior esquerdo de
todas as janelas: fechar, minimizar e maximizar. No hover (prelight)
aparecem os simbolos x, - e expandir; na janela inativa ficam cinza,
igual ao macOS. Layout do XFWM: CHM| (close, hide, maximize a esquerda).
"""
import os, sys
from PIL import Image, ImageDraw

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")
DEST = os.path.join(HOME, ".themes", "LiquidGlass", "xfwm4")

# cores classicas do semaforo
CORES = {
    "close":    (255, 95, 87),    # vermelho  #FF5F57
    "hide":     (254, 188, 46),   # amarelo   #FEBC2E
    "maximize": (40, 200, 64),    # verde     #28C840
}
BORDA = {
    "close":    (232, 72, 64),
    "hide":     (222, 160, 28),
    "maximize": (28, 168, 48),
}
CINZA = (209, 209, 214)
TITULO_ATIVO = (246, 246, 248)
TITULO_INATIVO = (236, 236, 240)
LINHA = (217, 217, 222)

def escurecer(cor, fator=0.82):
    return tuple(int(c * fator) for c in cor)

def botao(nome, estado):
    """Botao 21x29: circulo de 13px centrado, como no macOS."""
    ativo = estado in ("active", "prelight", "pressed")
    fundo = TITULO_ATIVO if ativo else TITULO_INATIVO
    img = Image.new("RGBA", (21, 29), fundo + (255,))
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(0, 28), (20, 28)], fill=LINHA + (255,))
    cx, cy, r = 10, 14, 6.5
    if not ativo:
        cor, borda = CINZA, escurecer(CINZA, 0.9)
    elif estado == "pressed":
        cor = escurecer(CORES[nome]); borda = escurecer(BORDA[nome])
    else:
        cor, borda = CORES[nome], BORDA[nome]
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=cor + (255,),
              outline=borda + (255,), width=1)
    if estado == "prelight":
        simbolo = (90, 40, 35, 255) if nome == "close" else (80, 70, 20, 255)
        if nome == "maximize":
            simbolo = (20, 80, 35, 255)
        if nome == "close":      # x
            d.line([(cx - 3, cy - 3), (cx + 3, cy + 3)], fill=simbolo, width=2)
            d.line([(cx - 3, cy + 3), (cx + 3, cy - 3)], fill=simbolo, width=2)
        elif nome == "hide":     # -
            d.line([(cx - 3.5, cy), (cx + 3.5, cy)], fill=simbolo, width=2)
        else:                    # expandir: duas setinhas diagonais
            d.polygon([(cx - 4, cy + 1), (cx - 4, cy - 4), (cx + 1, cy - 4)],
                      fill=simbolo)
            d.polygon([(cx + 4, cy - 1), (cx + 4, cy + 4), (cx - 1, cy + 4)],
                      fill=simbolo)
    return img

def peca(largura, altura, ativo, canto=None):
    fundo = TITULO_ATIVO if ativo else TITULO_INATIVO
    img = Image.new("RGBA", (largura, altura), fundo + (255,))
    d = ImageDraw.Draw(img, "RGBA")
    if altura == 29:  # faixa do titulo
        d.line([(0, 28), (largura - 1, 28)], fill=LINHA + (255,))
        if canto == "esquerdo":
            d.point([(0, 0), (1, 0), (0, 1)], fill=(0, 0, 0, 0))
            img.putpixel((0, 0), (0, 0, 0, 0)); img.putpixel((1, 0), (0, 0, 0, 0))
            img.putpixel((0, 1), (0, 0, 0, 0))
        if canto == "direito":
            img.putpixel((largura - 1, 0), (0, 0, 0, 0))
            img.putpixel((largura - 2, 0), (0, 0, 0, 0))
            img.putpixel((largura - 1, 1), (0, 0, 0, 0))
    else:  # bordas laterais/inferior: linha fina cinza
        borda = (205, 205, 212, 255)
        if largura == 5:
            x = 0 if canto == "esquerdo" else largura - 1
            d.line([(x, 0), (x, altura - 1)], fill=borda)
        elif altura == 5:
            d.line([(0, altura - 1), (largura - 1, altura - 1)], fill=borda)
        else:
            d.rectangle([0, 0, largura - 1, altura - 1], outline=borda)
    return img

def main():
    os.makedirs(DEST, exist_ok=True)
    # botoes do semaforo + menu/shade/stick neutros (nao usados no layout)
    for nome in ("close", "hide", "maximize", "menu", "shade", "stick"):
        for estado in ("active", "inactive", "prelight", "pressed"):
            base = nome if nome in CORES else "hide"
            img = botao(base, estado)
            if nome not in CORES:  # neutro cinza, sem chamar atencao
                img = botao("hide", "inactive")
            img.save(os.path.join(DEST, f"{nome}-{estado}.png"))
        if nome in ("maximize", "shade", "stick"):
            for estado in ("active", "inactive", "prelight", "pressed"):
                botao("maximize" if nome == "maximize" else "hide",
                      estado).save(os.path.join(
                          DEST, f"{nome}-toggled-{estado}.png"))
    # titulo e moldura
    for ativo, sufixo in [(True, "active"), (False, "inactive")]:
        for i in range(1, 6):
            peca(8, 29, ativo).save(os.path.join(DEST, f"title-{i}-{sufixo}.png"))
        peca(8, 29, ativo, "esquerdo").save(os.path.join(DEST, f"top-left-{sufixo}.png"))
        peca(8, 29, ativo, "direito").save(os.path.join(DEST, f"top-right-{sufixo}.png"))
        peca(5, 24, ativo, "esquerdo").save(os.path.join(DEST, f"left-{sufixo}.png"))
        peca(5, 24, ativo, "direito").save(os.path.join(DEST, f"right-{sufixo}.png"))
        peca(24, 5, ativo).save(os.path.join(DEST, f"bottom-{sufixo}.png"))
        peca(16, 16, ativo).save(os.path.join(DEST, f"bottom-left-{sufixo}.png"))
        peca(16, 16, ativo).save(os.path.join(DEST, f"bottom-right-{sufixo}.png"))
    with open(os.path.join(DEST, "themerc"), "w", encoding="utf-8") as f:
        f.write("""# LiquidGlass v5: semaforo classico do MacBook a esquerda
active_text_color=#1d1d1f
inactive_text_color=#8e8e93
button_offset=6
button_spacing=2
full_width_title=true
frame_border_top=0
maximized_offset=0
show_app_icon=false
title_horizontal_offset=0
title_shadow_active=false
title_shadow_inactive=false
title_vertical_offset_active=0
title_vertical_offset_inactive=0
shadow_delta_height=2
shadow_delta_width=0
shadow_delta_x=0
shadow_delta_y=-4
shadow_opacity=28
""")
    print("tema semaforo LiquidGlass gerado em", DEST)

if __name__ == "__main__":
    main()
