#!/usr/bin/env python3
"""Ponteiro estilo MacBook: seta preta com contorno branco, mao, texto.
Gera tema Xcursor em ~/.local/share/icons/MacCursor sem precisar de
xcursorgen (escreve o formato Xcursor direto). Uso: [HOME]"""
import os, struct, sys
from PIL import Image, ImageDraw

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")

def seta(s):
    img = Image.new("RGBA",(s,s),(0,0,0,0)); d = ImageDraw.Draw(img)
    # seta classica do Mac: ponta em cima-esquerda, cauda curta
    pts = [(0.08,0.04),(0.08,0.78),(0.30,0.58),(0.42,0.92),(0.56,0.86),
           (0.44,0.54),(0.72,0.54)]
    pts = [(x*s,y*s) for x,y in pts]
    d.polygon(pts, fill=(0,0,0,255), outline=(255,255,255,255), width=max(2,s//16))
    return img, int(0.08*s), int(0.04*s)

def mao(s):
    img = Image.new("RGBA",(s,s),(0,0,0,0)); d = ImageDraw.Draw(img)
    # mao simplificada: dedo indicador + palma, branco com contorno preto
    d.rounded_rectangle([s*.40,s*.06,s*.56,s*.52],radius=max(1,min(s//10,4)),fill=(255,255,255,255),
                        outline=(0,0,0,255),width=max(2,s//20))
    for i,x in enumerate([.58,.72,.84]):
        d.rounded_rectangle([s*x,s*(.30+i*.05),s*(x+.13),s*.58],radius=1,
                            fill=(255,255,255,255),outline=(0,0,0,255),width=max(2,s//20))
    d.rounded_rectangle([s*.30,s*.46,s*.95,s*.92],radius=max(1,min(s//6,6)),fill=(255,255,255,255),
                        outline=(0,0,0,255),width=max(2,s//20))
    d.rounded_rectangle([s*.40,s*.06,s*.56,s*.52],radius=max(1,min(s//10,4)),fill=(255,255,255,255),
                        outline=(0,0,0,255),width=max(2,s//20))
    return img, int(0.48*s), int(0.06*s)

def texto(s):
    img = Image.new("RGBA",(s,s),(0,0,0,0)); d = ImageDraw.Draw(img)
    w = max(2,s//14)
    d.line([(s*.5,s*.12),(s*.5,s*.88)],fill=(0,0,0,255),width=w)
    d.line([(s*.34,s*.12),(s*.66,s*.12)],fill=(0,0,0,255),width=w)
    d.line([(s*.34,s*.88),(s*.66,s*.88)],fill=(0,0,0,255),width=w)
    return img, s//2, s//2

def espera(s):
    img, hx, hy = seta(s); d = ImageDraw.Draw(img)
    d.ellipse([s*.52,s*.52,s*.94,s*.94],fill=(255,255,255,255),outline=(0,0,0,255),width=max(2,s//20))
    d.line([(s*.73,s*.73),(s*.73,s*.60)],fill=(0,0,0,255),width=max(2,s//18))
    d.line([(s*.73,s*.73),(s*.84,s*.78)],fill=(0,0,0,255),width=max(2,s//18))
    return img, hx, hy

CURSORS = {
 "left_ptr": seta, "arrow": seta, "default": seta, "top_left_arrow": seta,
 "hand2": mao, "hand1": mao, "pointer": mao, "grab": mao,
 "xterm": texto, "text": texto, "ibeam": texto,
 "watch": espera, "wait": espera, "progress": espera, "left_ptr_watch": espera,
}

def escrever_xcursor(caminho, desenhar, tamanhos=(24,32,48)):
    imagens = []
    for s in tamanhos:
        grande, hx, hy = desenhar(192)  # supersampling: detalhes pequenos ok
        img = grande.resize((s, s), Image.LANCZOS)
        hx, hy = hx * s // 192, hy * s // 192
        pixels = b""
        for (r,g,b,a) in img.getdata():
            # ARGB premultiplicado, little-endian
            pixels += struct.pack("<I", (a<<24)|((r*a//255)<<16)|((g*a//255)<<8)|(b*a//255))
        imagens.append((s,s,hx,hy,pixels))
    n = len(imagens)
    cab = struct.pack("<IIII", 0x72756358, 16, 0x00010000, n)  # 'Xcur'
    pos = 16 + 12*n
    toc = b""; corpo = b""
    for (w,h,hx,hy,pixels) in imagens:
        toc += struct.pack("<III", 0xfffd0002, w, pos)
        chunk = struct.pack("<IIIIIIIII", 36, 0xfffd0002, w, 1, w, h, hx, hy, 50) + pixels
        corpo += chunk; pos += len(chunk)
    with open(caminho,"wb") as f: f.write(cab+toc+corpo)

def main():
    base = os.path.join(HOME,".local/share/icons/MacCursor")
    pasta = os.path.join(base,"cursors"); os.makedirs(pasta,exist_ok=True)
    for nome, desenhar in CURSORS.items():
        escrever_xcursor(os.path.join(pasta,nome), desenhar)
    with open(os.path.join(base,"index.theme"),"w",encoding="utf-8") as f:
        f.write("[Icon Theme]\nName=MacCursor\nComment=Ponteiro estilo MacBook\n"
                "Inherits=Adwaita\n")
    # padrao do usuario
    padrao = os.path.join(HOME,".local/share/icons/default")
    os.makedirs(padrao,exist_ok=True)
    with open(os.path.join(padrao,"index.theme"),"w",encoding="utf-8") as f:
        f.write("[Icon Theme]\nName=Default\nInherits=MacCursor\n")
    with open(os.path.join(HOME,".Xresources"),"a",encoding="utf-8") as f:
        f.write("Xcursor.theme: MacCursor\nXcursor.size: 32\n")
    print("cursor MacCursor gerado:", len(CURSORS), "ponteiros")

if __name__ == "__main__":
    main()
