#!/usr/bin/env python3
"""Icones v9 estilo MacBook (squircle Liquid Glass) dos apps padrao.
Uso: gerar-icones-v9.py [HOME]"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")

def fonte(s, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else \
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, s) if os.path.exists(p) else ImageFont.load_default()

def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))

# chave: (cor topo, cor base, glifo)
ICONES = {
 "notas":((255,214,64),(255,170,0),"notas"), "lembretes":((255,255,255),(240,240,245),"lista"),
 "atalhos":((90,200,250),(0,122,255),"atalhos"), "spotify":((30,215,96),(18,160,70),"spotify"),
 "ajustes":((200,200,210),(130,130,145),"engrenagem"), "arquivos":((100,200,255),(0,122,255),"pasta"),
 "calculadora":((70,70,80),(20,20,28),"calc"), "calendario":((255,255,255),(245,245,248),"cal"),
 "camera":((90,90,100),(40,40,50),"camera"), "chatgpt":((16,163,150),(10,120,110),"chat"),
 "galeria":((255,255,255),(240,240,245),"flor"), "gmail":((255,255,255),(245,245,248),"gmail"),
 "jogos":((90,90,220),(50,40,160),"controle"), "maps":((120,230,160),(40,180,90),"pin"),
 "relogio":((40,40,50),(10,10,16),"relogio"), "firefox":((255,150,40),(230,70,20),"firefox"),
 "clima":((80,170,255),(0,100,220),"clima"), "telefone":((90,230,120),(30,180,70),"fone"),
 "traduzir":((70,120,255),(30,60,200),"traduzir"), "youtube":((255,60,60),(200,0,0),"youtube"),
 "terminal":((50,50,60),(15,15,22),"terminal"), "unity":((60,60,70),(25,25,32),"unity"),
 "canva":((0,200,200),(130,60,220),"canva"), "muse":((150,90,255),(70,40,200),"muse"),
 "launchpad":((120,120,135),(70,70,85),"grade"), "navegador":((100,200,255),(0,110,230),"globo"),
 "fotos":((255,255,255),(240,240,245),"flor"), "musica":((255,90,120),(220,30,80),"musica"),
}

def glifo(d, kind, s):
    w=max(6,s//24); W=(255,255,255,255)
    c=s/2
    if kind=="notas":
        d.rounded_rectangle([s*.24,s*.2,s*.76,s*.8],radius=s//16,fill=W)
        d.rectangle([s*.24,s*.2,s*.76,s*.36],fill=(255,204,0,255))
        for i in range(3):
            y=s*(.48+i*.12); d.line([(s*.34,y),(s*.66,y)],fill=(170,170,180,255),width=w//2+2)
    elif kind=="lista":
        for i,col in enumerate([(255,149,0),(52,199,89),(0,122,255)]):
            y=s*(.32+i*.18); d.ellipse([s*.24,y-s*.045,s*.33,y+s*.045],fill=col+(255,))
            d.line([(s*.42,y),(s*.76,y)],fill=(120,120,135,255),width=w)
    elif kind=="atalhos":
        for (x,y,col) in [(.38,.38,(255,90,120)),(.62,.38,(255,180,0)),(.38,.62,(60,200,120)),(.62,.62,(160,90,255))]:
            d.rounded_rectangle([s*x-s*.13,s*y-s*.13,s*x+s*.13,s*y+s*.13],radius=s//14,fill=col+(235,))
    elif kind=="spotify":
        d.ellipse([s*.2,s*.2,s*.8,s*.8],fill=(18,18,18,255))
        for i in range(3):
            r=s*(.2-i*.055); y=c-s*.04+i*s*.1
            d.arc([c-r,y-r*.7,c+r,y+r*.7],200,340,fill=(30,215,96,255),width=w)
    elif kind=="engrenagem":
        for i in range(8):
            a=i*math.pi/4
            x,y=c+math.cos(a)*s*.26,c+math.sin(a)*s*.26
            d.rounded_rectangle([x-s*.07,y-s*.07,x+s*.07,y+s*.07],radius=s//20,fill=(90,90,105,255))
        d.ellipse([s*.3,s*.3,s*.7,s*.7],fill=(150,150,165,255))
        d.ellipse([s*.42,s*.42,s*.58,s*.58],fill=(240,240,245,255))
    elif kind=="pasta":
        d.rounded_rectangle([s*.16,s*.3,s*.84,s*.76],radius=s//16,fill=W)
        d.rounded_rectangle([s*.16,s*.24,s*.48,s*.4],radius=s//20,fill=W)
        d.line([(s*.16,s*.44),(s*.84,s*.44)],fill=(90,170,240,255),width=w)
    elif kind=="calc":
        for r in range(3):
            for col in range(3):
                x,y=s*(.3+col*.16),s*(.34+r*.16)
                d.ellipse([x,y,x+s*.09,y+s*.09],fill=W)
        d.ellipse([s*.68,s*.34,s*.77,s*.43],fill=(255,159,10,255))
    elif kind=="cal":
        d.rounded_rectangle([s*.2,s*.22,s*.8,s*.8],radius=s//14,fill=W)
        d.rectangle([s*.2,s*.22,s*.8,s*.4],fill=(255,59,48,255))
        d.text((c,s*.62),"15",font=fonte(int(s*.3)),fill=(40,40,50,255),anchor="mm")
    elif kind=="camera":
        d.rounded_rectangle([s*.16,s*.32,s*.84,s*.74],radius=s//14,fill=(200,200,210,255))
        d.ellipse([s*.36,s*.38,s*.64,s*.68],fill=(30,30,40,255))
        d.ellipse([s*.43,s*.45,s*.57,s*.61],fill=(90,170,255,255))
        d.ellipse([s*.7,s*.38,s*.78,s*.46],fill=(255,220,80,255))
    elif kind=="chat":
        d.text((c,c),"✦",font=fonte(int(s*.52)),fill=W,anchor="mm")
    elif kind=="flor":
        cores=[(255,90,120),(255,170,0),(255,220,60),(90,210,120),(70,160,255),(170,100,255)]
        for i,col in enumerate(cores):
            a=i*math.pi/3
            x,y=c+math.cos(a)*s*.17,c+math.sin(a)*s*.17
            d.ellipse([x-s*.13,y-s*.13,x+s*.13,y+s*.13],fill=col+(220,))
        d.ellipse([c-s*.08,c-s*.08,c+s*.08,c+s*.08],fill=W)
    elif kind=="gmail":
        d.rounded_rectangle([s*.18,s*.3,s*.82,s*.72],radius=s//18,fill=W)
        d.line([(s*.2,s*.34),(c,s*.58),(s*.8,s*.34)],fill=(234,67,53,255),width=w+2)
        d.line([(s*.2,s*.7),(s*.2,s*.36)],fill=(66,133,244,255),width=w)
        d.line([(s*.8,s*.7),(s*.8,s*.36)],fill=(52,168,83,255),width=w)
    elif kind=="controle":
        d.rounded_rectangle([s*.14,s*.36,s*.86,s*.68],radius=s//6,fill=W)
        d.line([(s*.32,s*.44),(s*.32,s*.6)],fill=(60,60,80,255),width=w)
        d.line([(s*.24,s*.52),(s*.4,s*.52)],fill=(60,60,80,255),width=w)
        for x,y,col in [(.66,.47,(255,80,80)),(.75,.57,(80,200,120))]:
            d.ellipse([s*x-s*.04,s*y-s*.04,s*x+s*.04,s*y+s*.04],fill=col+(255,))
    elif kind=="pin":
        d.pieslice([s*.3,s*.16,s*.7,s*.56],0,360,fill=(255,59,48,255))
        d.polygon([(s*.36,s*.48),(s*.64,s*.48),(c,s*.84)],fill=(255,59,48,255))
        d.ellipse([s*.42,s*.28,s*.58,s*.44],fill=W)
    elif kind=="relogio":
        d.ellipse([s*.18,s*.18,s*.82,s*.82],fill=W)
        d.line([(c,c),(c,s*.3)],fill=(30,30,40,255),width=w)
        d.line([(c,c),(s*.66,c+s*.06)],fill=(255,149,0,255),width=w)
        d.ellipse([c-s*.035,c-s*.035,c+s*.035,c+s*.035],fill=(30,30,40,255))
    elif kind=="firefox":
        d.ellipse([s*.2,s*.2,s*.8,s*.8],fill=(0,110,220,255))
        d.arc([s*.14,s*.14,s*.86,s*.86],300,140,fill=(255,120,20,255),width=int(s*.13))
        d.ellipse([s*.3,s*.34,s*.62,s*.6],fill=(120,200,255,255))
    elif kind=="clima":
        d.ellipse([s*.2,s*.2,s*.52,s*.52],fill=(255,204,0,255))
        d.ellipse([s*.34,s*.44,s*.8,s*.72],fill=W)
        d.ellipse([s*.24,s*.52,s*.6,s*.76],fill=W)
    elif kind=="fone":
        d.text((c,c),"☎",font=fonte(int(s*.5)),fill=W,anchor="mm")
    elif kind=="traduzir":
        d.text((s*.36,s*.42),"A",font=fonte(int(s*.4)),fill=W,anchor="mm")
        d.text((s*.66,s*.62),"あ",font=fonte(int(s*.34)),fill=(180,220,255,255),anchor="mm")
    elif kind=="youtube":
        d.rounded_rectangle([s*.16,s*.28,s*.84,s*.74],radius=s//8,fill=W)
        d.polygon([(s*.42,s*.4),(s*.42,s*.62),(s*.64,s*.51)],fill=(255,0,0,255))
    elif kind=="terminal":
        d.text((c,c),">_",font=fonte(int(s*.4)),fill=(80,230,140,255),anchor="mm")
    elif kind=="unity":
        d.polygon([(c,s*.2),(s*.76,s*.36),(s*.76,s*.66),(c,s*.82),(s*.24,s*.66),(s*.24,s*.36)],
                  outline=W,width=w)
        d.line([(c,s*.2),(c,s*.52),(s*.76,s*.36)],fill=W,width=w//2+2)
        d.line([(c,s*.52),(s*.24,s*.36)],fill=W,width=w//2+2)
        d.line([(c,s*.52),(c,s*.82)],fill=W,width=w//2+2)
    elif kind=="canva":
        d.text((c,c),"C",font=fonte(int(s*.56)),fill=W,anchor="mm")
    elif kind=="muse":
        d.text((c,c),"✦",font=fonte(int(s*.58)),fill=W,anchor="mm")
    elif kind=="grade":
        for r in range(3):
            for col in range(3):
                x,y=s*(.26+col*.2),s*(.26+r*.2)
                d.rounded_rectangle([x,y,x+s*.13,y+s*.13],radius=s//24,fill=W)
    elif kind=="globo":
        d.ellipse([s*.22,s*.22,s*.78,s*.78],outline=W,width=w)
        d.ellipse([s*.38,s*.22,s*.62,s*.78],outline=W,width=w//2+2)
        d.line([(s*.22,c),(s*.78,c)],fill=W,width=w//2+2)
    elif kind=="musica":
        d.text((c,c),"♪",font=fonte(int(s*.56)),fill=W,anchor="mm")

def icone(chave, s=256):
    topo, base, kind = ICONES[chave]
    img = Image.new("RGB",(s,s))
    d = ImageDraw.Draw(img)
    for y in range(s): d.line([(0,y),(s,y)],fill=lerp(topo,base,y/max(s-1,1)))
    img = img.convert("RGBA"); d = ImageDraw.Draw(img)
    glifo(d, kind, s)
    brilho = Image.new("RGBA",(s,s),(0,0,0,0)); bd = ImageDraw.Draw(brilho)
    bd.ellipse([-s*.25,-s*.55,s*1.25,s*.42],fill=(255,255,255,64))
    bd.rounded_rectangle([3,3,s-4,s-4],radius=int(s*.28),outline=(255,255,255,140),width=max(2,s//90))
    img.alpha_composite(brilho.filter(ImageFilter.GaussianBlur(s//90+1)))
    mascara = Image.new("L",(s,s),0)
    ImageDraw.Draw(mascara).rounded_rectangle([2,2,s-3,s-3],radius=int(s*.28),fill=255)
    img.putalpha(mascara)
    return img

def main():
    for chave in ICONES:
        grande = icone(chave, 256)
        for tam in (48,64,128,256):
            pasta = os.path.join(HOME,f".local/share/icons/liquidglass/apps/{tam}")
            os.makedirs(pasta,exist_ok=True)
            grande.resize((tam,tam),Image.LANCZOS).save(os.path.join(pasta,f"{chave}.png"))
    print(f"icones v9 gerados: {len(ICONES)} apps")

if __name__ == "__main__":
    main()
