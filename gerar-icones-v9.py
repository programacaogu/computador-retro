#!/usr/bin/env python3
"""Icones do Computador Retro: originais sobre fundinho branco.

Pedido do Gustavo (2026-12-15): tirar o efeito de macOS antigo
(brilho/reflexo/squircle de vidro) e deixar os aplicativos com os
icones normais, originais. Spotify, Canva, Maps, ChatGPT, YouTube,
Gmail, Firefox, Unity, WhatsApp e Telegram usam o icone original do
app (assets/icones-originais/, fontes em FONTES.md). Os apps do
sistema usam desenho flat moderno, sem gloss e sem reflexo.

Pedido do Gustavo (2026-12-24 15:10): "todos os apps devem ter um
fundinho branco, igual ao do iPad". Todo icone gerado aqui ganha o
squircle branco limpo atras do glifo/logo (sem gloss/reflexo velho),
preservando cores e desenho; icone que ja e branco ganha sombra e
borda sutis pra continuar legivel sobre o branco.
Uso: gerar-icones-v9.py [HOME]"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")
PROJ = os.path.dirname(os.path.abspath(__file__))
ORIGINAIS = os.path.join(PROJ, "assets", "icones-originais")

# apps com icone original do fabricante (arquivo em assets/icones-originais)
MARCA = ["spotify", "canva", "maps", "chatgpt", "youtube", "gmail",
         "firefox", "unity", "whatsapp", "telegram"]
# apps do sistema: desenho flat limpo
SISTEMA = ["notas", "lembretes", "atalhos", "ajustes", "arquivos",
           "calculadora", "calendario", "camera", "galeria", "jogos",
           "relogio", "clima", "telefone", "traduzir", "terminal",
           "muse", "launchpad", "biblioteca", "navegador", "fotos", "musica",
           "airdrop", "android", "ipa", "launcher", "skydive", "muft", "bambu",
           "lixeira"]

def fonte(s, bold=True):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
              else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, s)
    return ImageFont.load_default()

def sistema(chave, s=512):
    """Desenho flat moderno, sem gloss/reflexo, fundo transparente."""
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s / 2
    W = (255, 255, 255, 255)
    if chave == "notas":  # folha branca, topo amarelo (como o Notas)
        d.rounded_rectangle([s*.18, s*.08, s*.82, s*.92], radius=s//18, fill=W)
        d.rounded_rectangle([s*.18, s*.08, s*.82, s*.30], radius=s//18,
                            fill=(255, 204, 0, 255))
        d.rectangle([s*.18, s*.22, s*.82, s*.30], fill=(255, 204, 0, 255))
        for i in range(4):
            y = s*(.44 + i*.12)
            d.line([(s*.30, y), (s*.70, y)], fill=(190, 190, 200, 255),
                   width=max(4, s//64))
    elif chave == "lembretes":  # lista com bolinhas coloridas, fundo branco
        d.rounded_rectangle([s*.10, s*.10, s*.90, s*.90], radius=s//10, fill=W)
        for i, col in enumerate([(255, 149, 0), (52, 199, 89), (0, 122, 255),
                                 (255, 45, 85)]):
            y = s*(.28 + i*.16)
            d.ellipse([s*.20, y-s*.045, s*.29, y+s*.045], fill=col+(255,))
            d.line([(s*.38, y), (s*.80, y)], fill=(170, 170, 182, 255),
                   width=max(5, s//48))
    elif chave == "atalhos":  # quatro formas coloridas entrelacadas
        for (x, y, col) in [(.36, .36, (255, 45, 85)), (.64, .36, (255, 170, 0)),
                            (.36, .64, (52, 199, 89)), (.64, .64, (175, 82, 222))]:
            d.rounded_rectangle([s*x-s*.17, s*y-s*.17, s*x+s*.17, s*y+s*.17],
                                radius=s//9, fill=col+(255,))
    elif chave == "ajustes":  # engrenagem cinza flat
        for i in range(8):
            a = i*math.pi/4
            x, y = c+math.cos(a)*s*.30, c+math.sin(a)*s*.30
            d.rounded_rectangle([x-s*.10, y-s*.10, x+s*.10, y+s*.10],
                                radius=s//22, fill=(120, 120, 135, 255))
        d.ellipse([s*.24, s*.24, s*.76, s*.76], fill=(150, 150, 165, 255))
        d.ellipse([s*.40, s*.40, s*.60, s*.60], fill=(245, 245, 248, 255))
    elif chave == "arquivos":  # pasta azul flat
        d.rounded_rectangle([s*.08, s*.22, s*.52, s*.42], radius=s//20,
                            fill=(0, 145, 255, 255))
        d.rounded_rectangle([s*.08, s*.34, s*.92, s*.82], radius=s//16,
                            fill=(56, 178, 255, 255))
    elif chave == "calculadora":  # corpo escuro flat, botoes redondos
        d.rounded_rectangle([s*.16, s*.08, s*.84, s*.92], radius=s//12,
                            fill=(28, 28, 32, 255))
        for r in range(4):
            for col in range(3):
                x, y = s*(.27+col*.17), s*(.24+r*.17)
                cor = (255, 159, 10, 255) if col == 2 else (90, 90, 100, 255)
                d.ellipse([x, y, x+s*.11, y+s*.11], fill=cor)
    elif chave == "calendario":  # folha branca, topo vermelho, dia
        d.rounded_rectangle([s*.12, s*.12, s*.88, s*.88], radius=s//14, fill=W)
        d.rounded_rectangle([s*.12, s*.12, s*.88, s*.36], radius=s//14,
                            fill=(255, 59, 48, 255))
        d.rectangle([s*.12, s*.28, s*.88, s*.36], fill=(255, 59, 48, 255))
        d.text((c, s*.63), "15", font=fonte(int(s*.34)),
               fill=(35, 35, 42, 255), anchor="mm")
    elif chave == "camera":  # corpo cinza flat, lente
        d.rounded_rectangle([s*.08, s*.26, s*.92, s*.78], radius=s//12,
                            fill=(110, 110, 122, 255))
        d.rounded_rectangle([s*.36, s*.16, s*.64, s*.30], radius=s//24,
                            fill=(110, 110, 122, 255))
        d.ellipse([s*.34, s*.34, s*.66, s*.70], fill=(25, 25, 34, 255))
        d.ellipse([s*.43, s*.43, s*.57, s*.61], fill=(70, 150, 230, 255))
        d.ellipse([s*.76, s*.34, s*.85, s*.43], fill=(255, 214, 64, 255))
    elif chave in ("galeria", "fotos"):  # flor colorida de fotos, fundo branco
        d.rounded_rectangle([s*.10, s*.10, s*.90, s*.90], radius=s//10, fill=W)
        cores = [(255, 90, 120), (255, 170, 0), (255, 214, 64),
                 (90, 210, 120), (70, 160, 255), (170, 100, 255)]
        for i, col in enumerate(cores):
            a = i*math.pi/3
            x, y = c+math.cos(a)*s*.18, c+math.sin(a)*s*.18
            d.ellipse([x-s*.14, y-s*.14, x+s*.14, y+s*.14], fill=col+(255,))
        d.ellipse([c-s*.07, c-s*.07, c+s*.07, c+s*.07], fill=W)
    elif chave == "jogos":  # controle flat
        d.rounded_rectangle([s*.06, s*.30, s*.94, s*.72], radius=s//5,
                            fill=(52, 52, 66, 255))
        w = max(6, s//28)
        d.line([(s*.28, s*.40), (s*.28, s*.62)], fill=W, width=w)
        d.line([(s*.17, s*.51), (s*.39, s*.51)], fill=W, width=w)
        for x, y, col in [(.68, .43, (255, 80, 80)), (.79, .56, (80, 210, 130)),
                          (.57, .56, (90, 170, 255)), (.68, .68, (255, 200, 60))]:
            d.ellipse([s*x-s*.045, s*y-s*.045, s*x+s*.045, s*y+s*.045],
                      fill=col+(255,))
    elif chave == "relogio":  # mostrador branco, aro preto
        d.ellipse([s*.08, s*.08, s*.92, s*.92], fill=(20, 20, 26, 255))
        d.ellipse([s*.14, s*.14, s*.86, s*.86], fill=W)
        w = max(6, s//30)
        d.line([(c, c), (c, s*.28)], fill=(25, 25, 34, 255), width=w)
        d.line([(c, c), (s*.68, c+s*.08)], fill=(255, 149, 0, 255), width=w)
        d.ellipse([c-s*.035, c-s*.035, c+s*.035, c+s*.035],
                  fill=(25, 25, 34, 255))
    elif chave == "clima":  # sol + nuvem flat, sem caixa
        d.ellipse([s*.10, s*.12, s*.54, s*.56], fill=(255, 204, 0, 255))
        d.ellipse([s*.30, s*.42, s*.88, s*.80], fill=W)
        d.ellipse([s*.16, s*.54, s*.62, s*.86], fill=W)
        d.rectangle([s*.30, s*.62, s*.80, s*.80], fill=W)
    elif chave == "telefone":  # circulo verde, fone branco
        d.ellipse([s*.08, s*.08, s*.92, s*.92], fill=(52, 199, 89, 255))
        d.text((c, c), "☎", font=fonte(int(s*.52)), fill=W, anchor="mm")
    elif chave == "traduzir":  # circulo azul, A e caractere
        d.ellipse([s*.08, s*.08, s*.92, s*.92], fill=(0, 110, 235, 255))
        d.text((s*.38, s*.42), "A", font=fonte(int(s*.42)), fill=W, anchor="mm")
        cjk = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
        f = (ImageFont.truetype(cjk, int(s*.34)) if os.path.exists(cjk)
             else fonte(int(s*.34)))
        d.text((s*.66, s*.64), "あ", font=f,
               fill=(190, 225, 255, 255), anchor="mm")
    elif chave == "terminal":  # janela escura flat, prompt verde
        d.rounded_rectangle([s*.08, s*.14, s*.92, s*.86], radius=s//14,
                            fill=(24, 24, 30, 255))
        d.text((c, c), ">_", font=fonte(int(s*.40)),
               fill=(80, 230, 140, 255), anchor="mm")
    elif chave == "muse":  # estrela roxa flat
        d.ellipse([s*.08, s*.08, s*.92, s*.92], fill=(110, 70, 230, 255))
        d.text((c, c), "✦", font=fonte(int(s*.56)), fill=W, anchor="mm")
    elif chave in ("launchpad", "biblioteca"):  # grade de apps flat (App Library)
        for r in range(3):
            for col in range(3):
                x, y = s*(.16+col*.26), s*(.16+r*.26)
                cores = [(255, 90, 120), (255, 170, 0), (90, 210, 120),
                         (70, 160, 255), (170, 100, 255), (255, 80, 80),
                         (0, 190, 200), (255, 214, 64), (120, 120, 135)]
                d.rounded_rectangle([x, y, x+s*.18, y+s*.18], radius=s//22,
                                    fill=cores[r*3+col]+(255,))
    elif chave == "navegador":  # globo azul flat
        d.ellipse([s*.10, s*.10, s*.90, s*.90], fill=(0, 140, 255, 255))
        w = max(4, s//56)
        d.ellipse([s*.30, s*.10, s*.70, s*.90], outline=W, width=w)
        d.line([(s*.10, c), (s*.90, c)], fill=W, width=w)
    elif chave == "airdrop":  # arcos azuis + triangulo, estilo AirDrop
        d.rounded_rectangle([s*.08, s*.08, s*.92, s*.92], radius=s//5, fill=W)
        azul = (10, 132, 255, 255)
        for raio in (.36, .26, .16):
            d.arc([c-s*raio, c-s*raio, c+s*raio, c+s*raio], start=200, end=340,
                  fill=azul, width=max(8, s//26))
        d.polygon([(c-s*.13, s*.78), (c+s*.13, s*.78), (c, s*.52)], fill=azul)
    elif chave == "musica":  # circulo rosa, nota branca
        d.ellipse([s*.08, s*.08, s*.92, s*.92], fill=(250, 45, 85, 255))
        d.text((c, c), "♪", font=fonte(int(s*.56)), fill=W, anchor="mm")

    elif chave == "launcher":  # grade de icones + sinal de mais, flat
        d.rounded_rectangle([s*.08, s*.08, s*.92, s*.92], radius=s//5,
                            fill=(13, 22, 38, 255))
        for r in range(2):
            for col in range(2):
                x, y = s*(.20+col*.30), s*(.20+r*.30)
                cores = [(52, 199, 89), (10, 132, 255),
                         (255, 159, 10), (191, 90, 242)]
                d.rounded_rectangle([x, y, x+s*.22, y+s*.22],
                                    radius=s//14,
                                    fill=cores[r*2+col]+(255,))
        d.ellipse([s*.62, s*.62, s*.94, s*.94], fill=(255, 255, 255, 255))
        w = max(8, s//30)
        d.line([(s*.78, s*.70), (s*.78, s*.86)], fill=(13, 22, 38, 255),
               width=w)
        d.line([(s*.70, s*.78), (s*.86, s*.78)], fill=(13, 22, 38, 255),
               width=w)
    elif chave == "skydive":  # paraquedas branco em ceu azul, flat
        d.rounded_rectangle([s*.08, s*.08, s*.92, s*.92], radius=s//5,
                            fill=(10, 90, 200, 255))
        d.pieslice([s*.18, s*.16, s*.82, s*.72], 180, 360, fill=W)
        w = max(6, s//42)
        for x in (.22, .50, .78):
            d.line([(s*x, s*.42), (c, s*.68)], fill=W, width=w)
        d.ellipse([c-s*.07, s*.64, c+s*.07, s*.78], fill=W)
    elif chave == "muft":  # Muft Playground: roxo, M branco + play
        d.rounded_rectangle([s*.08, s*.08, s*.92, s*.92], radius=s//5,
                            fill=(191, 90, 242, 255))
        d.text((c - s*.06, c), "M", font=fonte(int(s*.52)), fill=W,
               anchor="mm")
        d.polygon([(s*.66, s*.62), (s*.66, s*.86), (s*.86, s*.74)],
                  fill=W)
    elif chave == "android":  # robozinho verde flat
        verde = (61, 220, 132, 255)
        d.rounded_rectangle([s*.24, s*.34, s*.76, s*.78], radius=s//12, fill=verde)
        d.pieslice([s*.24, s*.14, s*.76, s*.52], 180, 360, fill=verde)
        d.line([(s*.34, s*.18), (s*.26, s*.08)], fill=verde, width=max(6, s//42))
        d.line([(s*.66, s*.18), (s*.74, s*.08)], fill=verde, width=max(6, s//42))
        for x in (.38, .62):
            d.ellipse([s*(x-.035), s*.28, s*(x+.035), s*.35], fill=W)
        d.rounded_rectangle([s*.12, s*.38, s*.21, s*.66], radius=s//24, fill=verde)
        d.rounded_rectangle([s*.79, s*.38, s*.88, s*.66], radius=s//24, fill=verde)
        d.rounded_rectangle([s*.34, s*.78, s*.44, s*.94], radius=s//24, fill=verde)
        d.rounded_rectangle([s*.56, s*.78, s*.66, s*.94], radius=s//24, fill=verde)
    elif chave == "ipa":  # iPhone flat com A de app
        d.rounded_rectangle([s*.30, s*.06, s*.70, s*.94], radius=s//14,
                            fill=(28, 28, 30, 255))
        d.rounded_rectangle([s*.34, s*.14, s*.66, s*.86], radius=s//20,
                            fill=(240, 240, 245, 255))
        d.rounded_rectangle([s*.44, s*.09, s*.56, s*.12], radius=s//40,
                            fill=(90, 90, 96, 255))
        d.text((c, s*.50), "A", font=fonte(int(s*.34)),
               fill=(0, 113, 227, 255), anchor="mm")
    elif chave == "bambu":  # carretel de filamento verde (Bambu Studio)
        verde = (0, 174, 66, 255)
        escuro = (0, 120, 52, 255)
        d.ellipse([s*.14, s*.14, s*.86, s*.86], fill=verde)
        d.ellipse([s*.24, s*.24, s*.76, s*.76], fill=escuro)
        for raio in (.20, .155, .11):
            d.ellipse([c-s*raio, c-s*raio, c+s*raio, c+s*raio],
                      outline=(140, 240, 180, 255), width=max(5, s//64))
        d.ellipse([c-s*.075, c-s*.075, c+s*.075, c+s*.075], fill=W)
        # ponta do filamento saindo do carretel
        d.line([(s*.72, s*.30), (s*.92, s*.16)], fill=verde,
               width=max(8, s//36))
    elif chave == "lixeira":  # cesto de arame cinza, como a do MacBook
        cinza = (174, 174, 178, 255)
        claro = (229, 229, 234, 255)
        # corpo afunilando pra baixo, fundo claro translucido
        d.polygon([(s*.24, s*.30), (s*.76, s*.30), (s*.70, s*.90),
                   (s*.30, s*.90)], fill=claro)
        w = max(6, s//36)
        # arames verticais seguindo o funil
        for x_topo, x_base in ((.34, .38), (.50, .50), (.66, .62)):
            d.line([(s*x_topo, s*.32), (s*x_base, s*.88)],
                   fill=cinza, width=w)
        # contorno do corpo e base
        d.line([(s*.24, s*.30), (s*.30, s*.90), (s*.70, s*.90),
                (s*.76, s*.30)], fill=cinza, width=w, joint="curve")
        # boca: elipse do aro
        d.ellipse([s*.20, s*.20, s*.80, s*.36], outline=cinza,
                  width=w)
        d.ellipse([s*.20, s*.20, s*.80, s*.36], fill=None)
    return img

def icone(chave):
    """Icone original da marca, se houver; senao desenho flat do sistema."""
    caminho = os.path.join(ORIGINAIS, chave + ".png")
    if chave in MARCA and not os.path.exists(caminho) \
            and os.path.exists(caminho + ".b64"):
        import base64
        with open(caminho + ".b64", "rb") as f:
            dados = base64.b64decode(f.read())
        with open(caminho, "wb") as f:
            f.write(dados)
    if chave in MARCA and os.path.exists(caminho):
        return Image.open(caminho).convert("RGBA")
    return sistema(chave)

def fundinho_branco(img, s=512):
    """Squircle branco estilo iPad atras do icone, sem gloss.

    O glifo/logo entra aparado e encaixado em 80% do tile, com as
    cores e o desenho intactos. Sombra suave da silhueta + borda
    cinza bem leve: icone branco (Notas, Gmail...) continua
    legivel sobre o fundinho branco, e o tile se separa de fundo
    claro (Ajustes) sem virar moldura pesada."""
    img = img.convert("RGBA")
    caixa = img.getchannel("A").getbbox()
    if caixa:
        img = img.crop(caixa)
    dentro = int(s * 0.80)
    escala = min(dentro / img.width, dentro / img.height)
    img = img.resize((max(1, round(img.width * escala)),
                      max(1, round(img.height * escala))),
                     Image.LANCZOS)
    tile = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    margem = int(s * 0.02)
    d.rounded_rectangle([margem, margem, s - margem - 1, s - margem - 1],
                        radius=int(s * 0.235), fill=(255, 255, 255, 255),
                        outline=(205, 212, 224, 255),
                        width=max(2, s // 170))
    x = (s - img.width) // 2
    y = (s - img.height) // 2
    sombra = Image.new("RGBA", img.size, (30, 40, 60, 0))
    sombra.putalpha(img.getchannel("A").point(lambda a: a * 78 // 255))
    sombra = sombra.filter(ImageFilter.GaussianBlur(max(2, s // 90)))
    tile.alpha_composite(sombra, (x, y + max(2, s // 110)))
    tile.alpha_composite(img, (x, y))
    return tile

def main():
    for chave in MARCA + SISTEMA:
        grande = fundinho_branco(icone(chave))
        for tam in (48, 64, 128, 256):
            pasta = os.path.join(HOME, f".local/share/icons/liquidglass/apps/{tam}")
            os.makedirs(pasta, exist_ok=True)
            grande.resize((tam, tam), Image.LANCZOS).save(
                os.path.join(pasta, f"{chave}.png"))
    print(f"icones gerados com fundinho branco: "
          f"{len(MARCA)+len(SISTEMA)} apps "
          f"({len(MARCA)} de marca, sem gloss/reflexo)")

if __name__ == "__main__":
    main()
