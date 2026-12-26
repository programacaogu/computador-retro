#!/usr/bin/env python3
"""Icones do Computador Retro: originais sobre fundinho branco.

Pedido do Gustavo (2026-12-15): tirar o efeito de macOS antigo
(brilho/reflexo/squircle de vidro) e deixar os aplicativos com os
icones normais, originais. Spotify, Canva, Maps, ChatGPT, YouTube,
Gmail, Firefox, Unity, WhatsApp, Telegram e Bambu Studio usam o icone original do
app (assets/icones-originais/, fontes em FONTES.md). Os apps do
sistema usam desenho proprio caprichado, sem gloss e sem reflexo.

Pedido do Gustavo (2026-12-24 15:10): "todos os apps devem ter um
fundinho branco, igual ao do iPad". Todo icone gerado aqui ganha o
squircle branco limpo atras do glifo/logo (sem gloss/reflexo velho),
preservando cores e desenho; icone que ja e branco ganha sombra e
borda sutis pra continuar legivel sobre o branco.

Pedido do Gustavo (2026-12-26 15:37): apps padrao ou copia os da
App Store se ja tiver, ou faz parecido no estilo dos padrao da
Apple. Notas/Lembretes/Atalhos/Arquivos/Calculadora/Relogio/
Clima/Traduzir/Musica sao artwork oficial Apple da App Store
(assets/icones-originais/); o resto e desenho squircle completo
estilo Apple, sem fundinho/borda branca. Calendario desenhado
com a data real da geracao (artwork da loja tem data fixa).

Pedido do Gustavo (2026-12-26 14:44): "Melhora esses icones padrao
pelo amor de Deus". Os icones do sistema foram redesenhados um a
um (engrenagem de verdade, pasta com profundidade, calculadora com
visor, lente com aneis, relogio com marcacoes, clima com ceu atras
da nuvem, fone desenhado a mao, carretel de filamento, lixeira
metalica...) e sao renderizados em supersampling (desenha em
1536 px, reduz pra 512 com LANCZOS) pra acabar o serrilhado.
Uso: gerar-icones-v9.py [HOME]"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HOME = next((a for a in sys.argv[1:] if not a.startswith("--")),
            os.path.expanduser("~"))
PROJ = os.path.dirname(os.path.abspath(__file__))
ORIGINAIS = os.path.join(PROJ, "assets", "icones-originais")

# apps com icone original do fabricante (arquivo em assets/icones-originais)
MARCA = ["spotify", "canva", "maps", "chatgpt", "youtube", "gmail",
         "firefox", "unity", "whatsapp", "telegram", "bambu"]
# apps padrao com artwork oficial Apple copiado da App Store
# (2026-12-26 15:37; fontes em assets/icones-originais/FONTES.md)
COPIADOS_APPLE = ["notas", "lembretes", "atalhos", "arquivos",
                  "calculadora", "relogio", "clima", "traduzir",
                  "musica"]
# apps do sistema: desenho proprio (funcao sistema abaixo)
SISTEMA = ["notas", "lembretes", "atalhos", "ajustes", "arquivos",
           "calculadora", "calendario", "camera", "galeria", "jogos",
           "relogio", "clima", "telefone", "traduzir", "terminal",
           "muse", "launchpad", "biblioteca", "navegador", "fotos", "musica",
           "airdrop", "android", "ipa", "launcher", "skydive", "muft",
           "lixeira", "appstore"]

def fonte(s, bold=True):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
              else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, s)
    return ImageFont.load_default()

# ------------------------------------------------------------------
# Helpers de desenho (tudo em fracoes do lado S da tela de trabalho,
# que e 4x o tamanho final: supersampling anti-serrilhado).
# ------------------------------------------------------------------
_grad_cache = {}

def _gradiente(S, topo, baixo):
    """Faixa 1 x S com gradiente vertical topo -> baixo (RGB)."""
    chave = (S, topo, baixo)
    if chave not in _grad_cache:
        faixa = Image.new("RGB", (1, S))
        px = faixa.load()
        for y in range(S):
            t = y / max(1, S - 1)
            px[0, y] = tuple(round(topo[i] + (baixo[i] - topo[i]) * t)
                             for i in range(3))
        _grad_cache[chave] = faixa
    return _grad_cache[chave]

def _caixa(S, x0, y0, x1, y1):
    return [S * x0, S * y0, S * x1, S * y1]

def _mascara(S, desenhar):
    m = Image.new("L", (S, S), 0)
    desenhar(ImageDraw.Draw(m))
    return m

def _pintar(img, mascara, topo, baixo=None):
    """Preenche a mascara com gradiente vertical (ou cor chapada).
    Trabalha so na caixa da forma: rapido ate no Core 2 Duo."""
    S = img.width
    if baixo is None:
        baixo = topo
    caixa = mascara.getbbox()
    if not caixa:
        return
    x0, y0, x1, y1 = caixa
    faixa = _gradiente(S, topo, baixo).crop((0, y0, 1, y1))
    img.paste(faixa.resize((x1 - x0, y1 - y0)), (x0, y0),
              mascara.crop(caixa))

def _sombra(img, mascara, dy=0.014, blur=0.014, alpha=95):
    """Sombra suave da silhueta, deslocada pra baixo (so na caixa)."""
    S = img.width
    caixa = mascara.getbbox()
    if not caixa:
        return
    raio = max(2, int(S * blur))
    margem = raio * 3 + abs(int(S * dy)) + 2
    x0 = max(0, caixa[0] - margem)
    y0 = max(0, caixa[1] - margem)
    x1 = min(S, caixa[2] + margem)
    y1 = min(S, caixa[3] + margem)
    sil = Image.new("RGBA", (x1 - x0, y1 - y0), (25, 32, 48, 0))
    sil.putalpha(mascara.crop((x0, y0, x1, y1)).point(
        lambda a: a * alpha // 255))
    sil = sil.filter(ImageFilter.GaussianBlur(raio))
    img.alpha_composite(sil, (x0, y0 + int(S * dy)))

def _squircle(img, caixa, topo, baixo, raio=0.235, sombra=True):
    S = img.width
    x0, y0, x1, y1 = caixa
    m = _mascara(S, lambda d: d.rounded_rectangle(
        _caixa(S, x0, y0, x1, y1), radius=S * (x1 - x0) * raio, fill=255))
    if sombra:
        _sombra(img, m)
    _pintar(img, m, topo, baixo)
    return m

def _retangulo(img, caixa, topo, baixo=None, raio=0.04, sombra=False):
    S = img.width
    x0, y0, x1, y1 = caixa
    m = _mascara(S, lambda d: d.rounded_rectangle(
        _caixa(S, x0, y0, x1, y1), radius=S * raio, fill=255))
    if sombra:
        _sombra(img, m)
    _pintar(img, m, topo, baixo)
    return m

def _circulo(img, cx, cy, r, topo, baixo=None, sombra=False):
    S = img.width
    m = _mascara(S, lambda d: d.ellipse(
        _caixa(S, cx - r, cy - r, cx + r, cy + r), fill=255))
    if sombra:
        _sombra(img, m)
    _pintar(img, m, topo, baixo)
    return m

def _elipse(img, caixa, topo, baixo=None, sombra=False):
    S = img.width
    m = _mascara(S, lambda d: d.ellipse(_caixa(S, *caixa), fill=255))
    if sombra:
        _sombra(img, m)
    _pintar(img, m, topo, baixo)
    return m

def _poligono(img, pontos, topo, baixo=None, sombra=False):
    S = img.width
    pts = [(S * x, S * y) for x, y in pontos]
    m = _mascara(S, lambda d: d.polygon(pts, fill=255))
    if sombra:
        _sombra(img, m)
    _pintar(img, m, topo, baixo)
    return m

def _linha(d, S, pontos, cor, largura):
    """Linha grossa com pontas e juntas redondas."""
    pts = [(S * x, S * y) for x, y in pontos]
    w = max(2, int(S * largura))
    d.line(pts, fill=cor, width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=cor)

def _arco_pontos(cx, cy, r, a0, a1, n=48):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]

def _girada(S, desenhar, angulo, centro=(0.5, 0.5)):
    """Camada com o desenho girado em torno do centro da tela.
    Gira so a caixa do desenho (rapido), nao a tela inteira."""
    camada = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    desenhar(camada, ImageDraw.Draw(camada))
    caixa = camada.getchannel("A").getbbox()
    if not caixa:
        return camada
    girada = camada.crop(caixa).rotate(angulo, resample=Image.BICUBIC,
                                       expand=True)
    cx, cy = (caixa[0] + caixa[2]) / 2, (caixa[1] + caixa[3]) / 2
    px, py = S * centro[0], S * centro[1]
    dx, dy = cx - px, cy - py
    a = math.radians(angulo)
    nx = px + math.cos(a) * dx + math.sin(a) * dy
    ny = py - math.sin(a) * dx + math.cos(a) * dy
    saida = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    saida.alpha_composite(girada, (round(nx - girada.width / 2),
                                   round(ny - girada.height / 2)))
    return saida

def _texto(d, S, pos, texto, tamanho, cor, bold=True, fonte_arq=None):
    f = (ImageFont.truetype(fonte_arq, int(S * tamanho)) if fonte_arq
         else fonte(int(S * tamanho), bold))
    d.text((S * pos[0], S * pos[1]), texto, font=f, fill=cor, anchor="mm")

W = (255, 255, 255, 255)

def sistema(chave, s=512):
    """Desenho proprio do app do sistema, fundo transparente.

    Desenha em 3x (1536 px pro tamanho final de 512) e reduz com
    LANCZOS: bordas lisas, sem serrilhado. Gradientes e sombras
    suaves dao profundidade sem gloss/reflexo de macOS antigo."""
    S = s * 3
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = 0.5

    if chave == "notas":  # folha branca, faixa amarela, linhas de texto
        papel = _squircle(img, (0.15, 0.05, 0.85, 0.95),
                          (255, 255, 255), (238, 240, 246), raio=0.10)
        faixa = _mascara(S, lambda dd: dd.rectangle(
            _caixa(S, 0.15, 0.05, 0.85, 0.29), fill=255))
        faixa = Image.composite(faixa, Image.new("L", (S, S), 0), papel)
        _pintar(img, faixa, (255, 214, 64), (255, 184, 0))
        d = ImageDraw.Draw(img)
        _linha(d, S, [(0.15, 0.29), (0.85, 0.29)], (226, 168, 0, 255), 0.008)
        for i, larg in enumerate((0.40, 0.40, 0.31, 0.24)):
            y = 0.45 + i * 0.135
            _linha(d, S, [(0.28, y), (0.28 + larg, y)],
                   (178, 184, 198, 255), 0.034)

    elif chave == "lembretes":  # cartao branco, aneis coloridos + linhas
        _squircle(img, (0.07, 0.07, 0.93, 0.93),
                  (255, 255, 255), (240, 242, 248), raio=0.16)
        d = ImageDraw.Draw(img)
        for i, cor in enumerate([(255, 149, 0), (52, 199, 89),
                                 (0, 122, 255), (255, 45, 85)]):
            y = 0.245 + i * 0.17
            d.ellipse(_caixa(S, 0.17, y - 0.055, 0.28, y + 0.055),
                      outline=cor + (255,), width=int(S * 0.021))
            larg = (0.38, 0.30, 0.42, 0.26)[i]
            _linha(d, S, [(0.37, y), (0.37 + larg, y)],
                   (168, 174, 190, 255), 0.040)

    elif chave == "atalhos":  # fundo escuro, formas coloridas sobrepostas
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (44, 44, 58), (12, 12, 20))
        formas = [((0.20, 0.20), (255, 45, 85), 0),
                  ((0.46, 0.20), (255, 159, 10), 0),
                  ((0.20, 0.46), (52, 199, 89), 0),
                  ((0.46, 0.46), (175, 82, 222), 0)]
        for (x, y), cor, _ in formas:
            camada = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            cd = ImageDraw.Draw(camada)
            cd.rounded_rectangle(_caixa(S, x, y, x + 0.34, y + 0.34),
                                 radius=S * 0.10, fill=cor + (205,))
            img.alpha_composite(camada)
        d = ImageDraw.Draw(img)

    elif chave == "ajustes":  # engrenagem metalica de verdade
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (236, 238, 244), (204, 208, 220))
        dentes, r_raiz, r_ponta = 9, 0.295, 0.395
        pontos = []
        for i in range(dentes):
            a = 2 * math.pi * i / dentes - math.pi / 2
            passo = 2 * math.pi / dentes
            for da, r in ((-0.50, r_raiz), (-0.30, r_raiz),
                          (-0.17, r_ponta), (0.17, r_ponta),
                          (0.30, r_raiz), (0.50, r_raiz)):
                ang = a + da * passo
                pontos.append((c + r * math.cos(ang), c + r * math.sin(ang)))
        engrenagem = _mascara(S, lambda dd: (
            dd.polygon([(S * x, S * y) for x, y in pontos], fill=255),
            dd.ellipse(_caixa(S, c - 0.315, c - 0.315, c + 0.315, c + 0.315),
                       fill=255)))
        _sombra(img, engrenagem, dy=0.012, alpha=80)
        _pintar(img, engrenagem, (196, 200, 214), (104, 110, 130))
        d = ImageDraw.Draw(img)
        d.ellipse(_caixa(S, c - 0.315, c - 0.315, c + 0.315, c + 0.315),
                  outline=(88, 94, 112, 160), width=int(S * 0.008))
        _circulo(img, c, c, 0.185, (150, 156, 174), (116, 122, 142))
        d = ImageDraw.Draw(img)
        d.ellipse(_caixa(S, c - 0.185, c - 0.185, c + 0.185, c + 0.185),
                  outline=(84, 90, 108, 200), width=int(S * 0.010))
        _circulo(img, c, c, 0.118, (226, 229, 238), (206, 210, 224))
        d = ImageDraw.Draw(img)
        d.ellipse(_caixa(S, c - 0.118, c - 0.118, c + 0.118, c + 0.118),
                  outline=(96, 102, 120, 220), width=int(S * 0.012))

    elif chave == "arquivos":  # pasta azul com aba, folha e profundidade
        _retangulo(img, (0.07, 0.20, 0.52, 0.44), (0, 116, 226), (0, 96, 205),
                   raio=0.045, sombra=True)
        _retangulo(img, (0.07, 0.30, 0.93, 0.86), (0, 122, 235), (0, 100, 212),
                   raio=0.055)
        folha = _girada(S, lambda cam, cd: cd.rounded_rectangle(
            _caixa(S, 0.24, 0.20, 0.76, 0.62), radius=S * 0.03,
            fill=(255, 255, 255, 255)), -4, centro=(0.5, 0.41))
        img.alpha_composite(folha)
        frente = _mascara(S, lambda dd: dd.rounded_rectangle(
            _caixa(S, 0.07, 0.40, 0.93, 0.86), radius=S * 0.055, fill=255))
        _sombra(img, frente, dy=-0.010, blur=0.010, alpha=70)
        _pintar(img, frente, (96, 196, 255), (28, 146, 250))
        d = ImageDraw.Draw(img)
        _linha(d, S, [(0.13, 0.435), (0.87, 0.435)],
               (190, 228, 255, 200), 0.010)

    elif chave == "calculadora":  # corpo escuro, visor e grade legivel
        _squircle(img, (0.13, 0.04, 0.87, 0.96),
                  (56, 56, 66), (16, 16, 22), raio=0.13)
        _retangulo(img, (0.23, 0.12, 0.77, 0.30), (38, 44, 40), (26, 32, 28),
                   raio=0.035)
        d = ImageDraw.Draw(img)
        _texto(d, S, (0.665, 0.212), "42", 0.115, (240, 248, 240, 255))
        rotulos = [["AC", "+/-", "%", "÷"], ["7", "8", "9", "×"],
                   ["4", "5", "6", "−"], ["1", "2", "3", "+"]]
        for r in range(4):
            for col in range(4):
                x, y = 0.262 + col * 0.159, 0.425 + r * 0.152
                if col == 3:
                    topo, baixo, tinta = (255, 178, 64), (245, 124, 0), W
                elif r == 0:
                    topo, baixo = (196, 198, 206), (158, 160, 172)
                    tinta = (24, 24, 30, 255)
                else:
                    topo, baixo, tinta = (104, 104, 116), (70, 70, 84), W
                _circulo(img, x, y, 0.066, topo, baixo)
                d = ImageDraw.Draw(img)
                _texto(d, S, (x, y + 0.004), rotulos[r][col],
                       0.052 if len(rotulos[r][col]) > 1 else 0.068, tinta)

    elif chave == "calendario":  # cartao branco, dia da semana e numero
        _squircle(img, (0.08, 0.08, 0.92, 0.92),
                  (255, 255, 255), (240, 241, 247), raio=0.16)
        d = ImageDraw.Draw(img)
        import datetime
        hoje = datetime.date.today()
        dia_semana = ("SEG", "TER", "QUA", "QUI", "SEX", "SÁB",
                      "DOM")[hoje.weekday()]
        _texto(d, S, (c, 0.245), dia_semana, 0.135, (255, 59, 48, 255))
        _texto(d, S, (c, 0.615), str(hoje.day), 0.42, (28, 28, 34, 255))

    elif chave == "camera":  # fundo cinza cheio estilo Camera Apple
        _squircle(img, (0.02, 0.02, 0.98, 0.98),
                  (242, 243, 248), (206, 210, 222))
        _poligono(img, [(0.34, 0.27), (0.41, 0.15), (0.59, 0.15),
                        (0.66, 0.27)], (150, 154, 168), (118, 122, 138),
                  sombra=True)
        _retangulo(img, (0.05, 0.25, 0.95, 0.82), (176, 180, 194),
                   (104, 108, 124), raio=0.07, sombra=True)
        _retangulo(img, (0.05, 0.25, 0.95, 0.36), (128, 132, 148),
                   (108, 112, 128), raio=0.05)
        _retangulo(img, (0.80, 0.36, 0.95, 0.82), (92, 96, 112),
                   (74, 78, 94), raio=0.05)
        d = ImageDraw.Draw(img)
        _retangulo(img, (0.13, 0.42, 0.24, 0.50), (40, 42, 54), (28, 30, 40),
                   raio=0.02)
        _retangulo(img, (0.83, 0.42, 0.915, 0.50), (255, 236, 170),
                   (250, 214, 110), raio=0.02)
        _circulo(img, 0.47, 0.575, 0.225, (52, 54, 66), (24, 25, 34),
                 sombra=True)
        _circulo(img, 0.47, 0.575, 0.185, (120, 126, 142), (74, 80, 96))
        _circulo(img, 0.47, 0.575, 0.150, (30, 34, 52), (10, 12, 24))
        _circulo(img, 0.47, 0.575, 0.098, (52, 120, 205), (16, 44, 110))
        _circulo(img, 0.47, 0.575, 0.048, (8, 14, 30), (4, 8, 20))
        d = ImageDraw.Draw(img)
        d.ellipse(_caixa(S, 0.395, 0.475, 0.465, 0.545),
                  fill=(190, 224, 255, 210))
        d.ellipse(_caixa(S, 0.505, 0.625, 0.545, 0.665),
                  fill=(120, 190, 255, 130))

    elif chave in ("galeria", "fotos"):  # petalas translucidas do Fotos
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (255, 255, 255), (242, 243, 249))
        cores = [(255, 59, 48), (255, 149, 0), (255, 204, 0),
                 (52, 199, 89), (0, 199, 190), (0, 122, 255),
                 (175, 82, 222), (255, 45, 85)]
        for i, cor in enumerate(cores):
            petala = _girada(S, lambda cam, cd, cor=cor: cd.ellipse(
                _caixa(S, 0.425, 0.13, 0.575, 0.47), fill=cor + (178,)),
                -i * 45)
            img.alpha_composite(petala)
        d = ImageDraw.Draw(img)

    elif chave == "jogos":  # fundo escuro cheio estilo Games Apple
        _squircle(img, (0.02, 0.02, 0.98, 0.98),
                  (44, 46, 72), (14, 15, 30))
        corpo = _mascara(S, lambda dd: (
            dd.rounded_rectangle(_caixa(S, 0.07, 0.28, 0.93, 0.70),
                                 radius=S * 0.16, fill=255),
            dd.line([(S * 0.20, S * 0.52), (S * 0.11, S * 0.80)],
                    fill=255, width=int(S * 0.185)),
            dd.line([(S * 0.80, S * 0.52), (S * 0.89, S * 0.80)],
                    fill=255, width=int(S * 0.185)),
            dd.ellipse(_caixa(S, 0.0175, 0.7075, 0.2025, 0.8925), fill=255),
            dd.ellipse(_caixa(S, 0.7975, 0.7075, 0.9825, 0.8925), fill=255)))
        _sombra(img, corpo)
        _pintar(img, corpo, (126, 130, 168), (74, 78, 112))
        d = ImageDraw.Draw(img)
        _linha(d, S, [(0.16, 0.335), (0.84, 0.335)], (170, 176, 205, 130),
               0.010)
        # D-pad
        _retangulo(img, (0.235, 0.395, 0.315, 0.625), (214, 218, 232),
                   (168, 174, 196), raio=0.022)
        _retangulo(img, (0.175, 0.455, 0.375, 0.565), (214, 218, 232),
                   (168, 174, 196), raio=0.022)
        # analogicos
        for x in (0.42, 0.58):
            _circulo(img, x, 0.60, 0.062, (28, 29, 42), (16, 17, 28))
            _circulo(img, x, 0.60, 0.040, (66, 68, 88), (44, 46, 64))
        # botoes coloridos em losango
        for (x, y), cor in zip([(0.745, 0.415), (0.825, 0.50),
                                (0.665, 0.50), (0.745, 0.585)],
                               [(255, 80, 80), (80, 210, 130),
                                (90, 170, 255), (255, 200, 60)]):
            _circulo(img, x, y, 0.042, tuple(min(255, v + 35) for v in cor),
                     cor)
        d = ImageDraw.Draw(img)
        for x in (0.465, 0.535):
            d.ellipse(_caixa(S, x - 0.016, 0.415, x + 0.016, 0.447),
                      fill=(190, 196, 218, 255))

    elif chave == "relogio":  # fundo preto, mostrador com marcacoes
        _squircle(img, (0.06, 0.06, 0.94, 0.94), (42, 42, 52), (8, 8, 12))
        _circulo(img, c, c, 0.365, (255, 255, 255), (232, 234, 242),
                 sombra=True)
        d = ImageDraw.Draw(img)
        for i in range(12):
            a = math.radians(i * 30 - 90)
            cardinal = i % 3 == 0
            r0 = 0.285 if cardinal else 0.305
            _linha(d, S, [(c + r0 * math.cos(a), c + r0 * math.sin(a)),
                          (c + 0.335 * math.cos(a), c + 0.335 * math.sin(a))],
                   (30, 30, 38, 255), 0.020 if cardinal else 0.011)
        _linha(d, S, [(c, c), (c - 0.150, c - 0.150)], (24, 24, 32, 255),
               0.034)
        _linha(d, S, [(c, c), (c + 0.190, c - 0.190)], (24, 24, 32, 255),
               0.026)
        _linha(d, S, [(c - 0.075, c + 0.155), (c + 0.115, c - 0.240)],
               (255, 149, 0, 255), 0.011)
        _circulo(img, c, c, 0.030, (255, 170, 40), (245, 130, 0))
        d = ImageDraw.Draw(img)

    elif chave == "clima":  # ceu azul, sol atras da nuvem branca
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (38, 128, 250), (104, 196, 255))
        _circulo(img, 0.345, 0.345, 0.175, (255, 226, 92), (255, 176, 0),
                 sombra=True)
        nuvem = _mascara(S, lambda dd: (
            dd.ellipse(_caixa(S, 0.30, 0.42, 0.68, 0.78), fill=255),
            dd.ellipse(_caixa(S, 0.52, 0.50, 0.88, 0.80), fill=255),
            dd.ellipse(_caixa(S, 0.16, 0.56, 0.48, 0.84), fill=255),
            dd.rounded_rectangle(_caixa(S, 0.18, 0.62, 0.86, 0.84),
                                 radius=S * 0.10, fill=255)))
        _sombra(img, nuvem, dy=0.016, alpha=85)
        _pintar(img, nuvem, (255, 255, 255), (208, 226, 246))
        d = ImageDraw.Draw(img)

    elif chave == "telefone":  # verde em gradiente, fone desenhado a mao
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (96, 224, 116), (26, 178, 66))
        def desenhar_fone(cam, fd):
            # fone na horizontal: faixa curva + conchas nas pontas
            _linha(fd, S, _arco_pontos(0.5, 0.42, 0.32, 180, 0),
                   (255, 255, 255, 255), 0.112)
            for x in (0.18, 0.82):
                fd.rounded_rectangle(
                    _caixa(S, x - 0.102, 0.42 - 0.152, x + 0.102, 0.42 + 0.152),
                    radius=S * 0.075, fill=(255, 255, 255, 255))
        fone = _girada(S, desenhar_fone, -45)
        sombra_fone = Image.new("RGBA", (S, S), (10, 60, 25, 0))
        sombra_fone.putalpha(fone.getchannel("A").point(lambda a: a * 70 // 255))
        sombra_fone = sombra_fone.filter(
            ImageFilter.GaussianBlur(int(S * 0.012)))
        img.alpha_composite(sombra_fone, (0, int(S * 0.014)))
        img.alpha_composite(fone)
        d = ImageDraw.Draw(img)

    elif chave == "traduzir":  # A e caractere limpos sobre azul
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (64, 92, 250), (0, 96, 230))
        d = ImageDraw.Draw(img)
        _texto(d, S, (0.365, 0.385), "A", 0.44, W)
        cjk = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
        _texto(d, S, (0.655, 0.665), "あ", 0.36, (168, 222, 255, 255),
               fonte_arq=cjk if os.path.exists(cjk) else None)

    elif chave == "terminal":  # fundo preto cheio estilo Terminal Mac
        _squircle(img, (0.02, 0.02, 0.98, 0.98),
                  (34, 34, 42), (8, 8, 12))
        _squircle(img, (0.06, 0.10, 0.94, 0.90),
                  (46, 46, 58), (14, 14, 20), raio=0.14)
        d = ImageDraw.Draw(img)
        for i, cor in enumerate([(255, 95, 86), (255, 189, 46),
                                 (39, 201, 63)]):
            d.ellipse(_caixa(S, 0.135 + i * 0.075, 0.175,
                             0.185 + i * 0.075, 0.225), fill=cor + (255,))
        _linha(d, S, [(0.27, 0.40), (0.44, 0.545), (0.27, 0.69)],
               (92, 235, 150, 255), 0.062)
        _retangulo(img, (0.52, 0.635, 0.75, 0.695), (92, 235, 150),
                   (64, 210, 124), raio=0.028)
        d = ImageDraw.Draw(img)

    elif chave == "muse":  # faisca de quatro pontas sobre roxo
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (150, 96, 255), (88, 48, 214))
        def faisca(cx, cy, r):
            # estrela de 4 pontas classica: pontas cardinais e
            # cintura concava nas diagonais (nada de petala)
            pts = []
            for i in range(4):
                a = math.radians(i * 90 - 90)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
                a2 = a + math.radians(45)
                pts.append((cx + r * 0.20 * math.cos(a2),
                            cy + r * 0.20 * math.sin(a2)))
            return pts
        _poligono(img, faisca(0.46, 0.54, 0.33), (255, 255, 255),
                  (226, 214, 255), sombra=True)
        _poligono(img, faisca(0.76, 0.26, 0.115), (255, 255, 255),
                  (230, 220, 255))
        d = ImageDraw.Draw(img)

    elif chave == "launchpad":  # grade de mini-apps sobre cinza (Mac)
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (108, 114, 132), (66, 70, 88))
        cores = [(255, 95, 86), (255, 189, 46), (39, 201, 63),
                 (10, 132, 255), (191, 90, 242), (255, 55, 95),
                 (0, 199, 190), (255, 149, 0), (100, 210, 255)]
        for i, cor in enumerate(cores):
            x = 0.155 + (i % 3) * 0.245
            y = 0.155 + (i // 3) * 0.245
            _retangulo(img, (x, y, x + 0.20, y + 0.20),
                       tuple(min(255, v + 30) for v in cor), cor, raio=0.05,
                       sombra=True)
            _circulo(img, x + 0.10, y + 0.10, 0.038, (255, 255, 255),
                     (235, 240, 250))
        d = ImageDraw.Draw(img)

    elif chave == "biblioteca":  # App Library: 3 grandes + miniatura
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (248, 249, 252), (224, 228, 238))
        grandes = [((0.14, 0.14), (10, 132, 255)),
                   ((0.52, 0.14), (52, 199, 89)),
                   ((0.14, 0.52), (255, 149, 0))]
        for (x, y), cor in grandes:
            _retangulo(img, (x, y, x + 0.34, y + 0.34),
                       tuple(min(255, v + 34) for v in cor), cor, raio=0.085,
                       sombra=True)
            _circulo(img, x + 0.17, y + 0.17, 0.062, (255, 255, 255),
                     (238, 242, 250))
        for i, cor in enumerate([(255, 55, 95), (191, 90, 242),
                                 (0, 199, 190), (255, 204, 0)]):
            x = 0.52 + (i % 2) * 0.185
            y = 0.52 + (i // 2) * 0.185
            _retangulo(img, (x, y, x + 0.155, y + 0.155),
                       tuple(min(255, v + 30) for v in cor), cor, raio=0.04,
                       sombra=True)
        d = ImageDraw.Draw(img)

    elif chave == "navegador":  # bussola estilo Safari
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (250, 252, 255), (226, 238, 252))
        _circulo(img, c, c, 0.385, (64, 160, 255), (0, 104, 235), sombra=True)
        _circulo(img, c, c, 0.345, (255, 255, 255), (228, 240, 252))
        d = ImageDraw.Draw(img)
        for i in range(12):
            a = math.radians(i * 30)
            cardinal = i % 3 == 0
            r0 = 0.285 if cardinal else 0.305
            _linha(d, S, [(c + r0 * math.cos(a), c + r0 * math.sin(a)),
                          (c + 0.330 * math.cos(a), c + 0.330 * math.sin(a))],
                   (120, 140, 168, 255), 0.014 if cardinal else 0.008)
        # agulha: metade vermelha NE, metade cinza SO
        _poligono(img, [(0.71, 0.29), (0.553, 0.553), (0.447, 0.447)],
                  (255, 95, 86), (235, 52, 42), sombra=True)
        _poligono(img, [(0.29, 0.71), (0.447, 0.447), (0.553, 0.553)],
                  (196, 204, 218), (150, 160, 180))
        _circulo(img, c, c, 0.034, (255, 255, 255), (220, 228, 240))
        d = ImageDraw.Draw(img)

    elif chave == "musica":  # nota desenhada sobre rosa/vermelho
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (255, 96, 120), (228, 28, 68))
        nota = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        nd = ImageDraw.Draw(nota)
        # hastes + trave inclinada
        nd.polygon([(S * 0.415, S * 0.30), (S * 0.755, S * 0.20),
                    (S * 0.755, S * 0.335), (S * 0.415, S * 0.435)],
                   fill=(255, 255, 255, 255))
        nd.rectangle(_caixa(S, 0.375, 0.30, 0.425, 0.72),
                     fill=(255, 255, 255, 255))
        nd.rectangle(_caixa(S, 0.705, 0.20, 0.755, 0.62),
                     fill=(255, 255, 255, 255))
        for (x, y) in ((0.335, 0.72), (0.665, 0.62)):
            cabeca = _girada(S, lambda cam, cd, x=x, y=y: cd.ellipse(
                _caixa(S, x - 0.105, y - 0.075, x + 0.105, y + 0.075),
                fill=(255, 255, 255, 255)), 18, centro=(x, y))
            nota.alpha_composite(cabeca)
        sombra_nota = Image.new("RGBA", (S, S), (90, 8, 30, 0))
        sombra_nota.putalpha(
            nota.getchannel("A").point(lambda a: a * 75 // 255))
        sombra_nota = sombra_nota.filter(
            ImageFilter.GaussianBlur(int(S * 0.012)))
        img.alpha_composite(sombra_nota, (0, int(S * 0.014)))
        img.alpha_composite(nota)
        d = ImageDraw.Draw(img)

    elif chave == "airdrop":  # arcos azuis sobre cartao claro
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (255, 255, 255), (236, 242, 252))
        d = ImageDraw.Draw(img)
        azul = (10, 132, 255, 255)
        for r in (0.355, 0.255, 0.155):
            _linha(d, S, _arco_pontos(c, 0.74, r, 205, 335), azul, 0.052)
        _poligono(img, [(0.385, 0.815), (0.615, 0.815), (0.5, 0.585)],
                  (64, 170, 255), (10, 132, 255), sombra=True)
        d = ImageDraw.Draw(img)

    elif chave == "android":  # fundo claro cheio, robozinho verde
        _squircle(img, (0.02, 0.02, 0.98, 0.98),
                  (240, 252, 244), (206, 240, 218))
        verde_t, verde_b = (92, 232, 152), (38, 198, 108)
        d = ImageDraw.Draw(img)
        for x0, x1 in ((0.355, 0.275), (0.645, 0.725)):
            _linha(d, S, [(x0, 0.205), (x1, 0.095)], verde_b + (255,), 0.030)
            _circulo(img, x1, 0.09, 0.026, verde_t, verde_b)
        cabeca = _mascara(S, lambda dd: dd.pieslice(
            _caixa(S, 0.23, 0.10, 0.77, 0.54), 180, 360, fill=255))
        _sombra(img, cabeca)
        _pintar(img, cabeca, verde_t, verde_b)
        _retangulo(img, (0.23, 0.40, 0.77, 0.78), verde_t, verde_b,
                   raio=0.045, sombra=True)
        for caixa in ((0.105, 0.42, 0.195, 0.70), (0.805, 0.42, 0.895, 0.70),
                      (0.335, 0.78, 0.435, 0.95), (0.565, 0.78, 0.665, 0.95)):
            _retangulo(img, caixa, verde_t, verde_b, raio=0.045, sombra=True)
        d = ImageDraw.Draw(img)
        for x in (0.385, 0.615):
            d.ellipse(_caixa(S, x - 0.032, 0.275, x + 0.032, 0.345),
                      fill=(255, 255, 255, 255))
        _linha(d, S, [(0.23, 0.405), (0.77, 0.405)], (24, 150, 78, 255),
               0.012)

    elif chave == "ipa":  # fundo claro cheio, iPhone com tela acesa
        _squircle(img, (0.02, 0.02, 0.98, 0.98),
                  (240, 244, 255), (214, 224, 248))
        d = ImageDraw.Draw(img)
        for y in (0.24, 0.34):
            _retangulo(img, (0.285, y, 0.315, y + 0.07), (90, 92, 104),
                       (64, 66, 78), raio=0.012)
        _retangulo(img, (0.685, 0.27, 0.715, 0.40), (90, 92, 104),
                   (64, 66, 78), raio=0.012)
        _squircle(img, (0.30, 0.04, 0.70, 0.96), (64, 66, 78), (18, 18, 24),
                  raio=0.16)
        _squircle(img, (0.335, 0.075, 0.665, 0.925),
                  (86, 148, 255), (168, 92, 255), raio=0.13, sombra=False)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle(_caixa(S, 0.445, 0.105, 0.555, 0.145),
                            radius=S * 0.02, fill=(12, 12, 18, 255))
        for i, cor in enumerate([(255, 255, 255), (255, 214, 64),
                                 (52, 224, 140), (255, 120, 160)]):
            x = 0.395 + (i % 2) * 0.125
            y = 0.26 + (i // 2) * 0.165
            _retangulo(img, (x, y, x + 0.095, y + 0.095),
                       tuple(min(255, v + 20) for v in cor), cor, raio=0.028)
        _retangulo(img, (0.375, 0.79, 0.625, 0.885), (255, 255, 255),
                   (232, 236, 248), raio=0.035)
        d = ImageDraw.Draw(img)
        for i, cor in enumerate([(52, 199, 89), (10, 132, 255),
                                 (255, 55, 95)]):
            _circulo(img, 0.435 + i * 0.065, 0.837, 0.023,
                     tuple(min(255, v + 30) for v in cor), cor)
        d = ImageDraw.Draw(img)

    elif chave == "launcher":  # grade de apps + selo de mais
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (30, 44, 72), (10, 18, 36))
        for i, cor in enumerate([(52, 199, 89), (10, 132, 255),
                                 (255, 159, 10), (191, 90, 242)]):
            x = 0.17 + (i % 2) * 0.31
            y = 0.17 + (i // 2) * 0.31
            _retangulo(img, (x, y, x + 0.26, y + 0.26),
                       tuple(min(255, v + 34) for v in cor), cor, raio=0.07,
                       sombra=True)
            _circulo(img, x + 0.13, y + 0.13, 0.05, (255, 255, 255),
                     (238, 242, 250))
        _circulo(img, 0.775, 0.775, 0.155, (255, 255, 255), (228, 234, 246),
                 sombra=True)
        d = ImageDraw.Draw(img)
        _linha(d, S, [(0.775, 0.70), (0.775, 0.85)], (13, 22, 38, 255), 0.042)
        _linha(d, S, [(0.70, 0.775), (0.85, 0.775)], (13, 22, 38, 255), 0.042)

    elif chave == "skydive":  # paraquedas segmentado em ceu azul
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (24, 110, 235), (96, 190, 255))
        d = ImageDraw.Draw(img)
        for x, y, r in ((0.24, 0.80, 0.09), (0.72, 0.86, 0.11)):
            d.ellipse(_caixa(S, x - r, y - r * 0.45, x + r, y + r * 0.45),
                      fill=(255, 255, 255, 90))
        copa = _mascara(S, lambda dd: dd.pieslice(
            _caixa(S, 0.14, 0.10, 0.86, 0.66), 180, 360, fill=255))
        _sombra(img, copa, alpha=70)
        for i in range(6):
            seg = _mascara(S, lambda dd, i=i: dd.pieslice(
                _caixa(S, 0.14, 0.10, 0.86, 0.66), 180 + i * 30,
                180 + (i + 1) * 30, fill=255))
            seg = Image.composite(seg, Image.new("L", (S, S), 0), copa)
            if i % 2:
                _pintar(img, seg, (255, 178, 64), (245, 124, 0))
            else:
                _pintar(img, seg, (255, 255, 255), (228, 236, 248))
        d = ImageDraw.Draw(img)
        for x in (0.17, 0.335, 0.5, 0.665, 0.83):
            y = 0.38 - 0.20 * (1 - abs(x - 0.5) * 2) ** 1.5
            _linha(d, S, [(x, y), (0.5, 0.70)], (255, 255, 255, 235), 0.013)
        _circulo(img, 0.5, 0.715, 0.052, (255, 214, 170), (240, 186, 130),
                 sombra=True)
        _retangulo(img, (0.452, 0.76, 0.548, 0.90), (255, 95, 86),
                   (225, 52, 42), raio=0.04, sombra=True)
        d = ImageDraw.Draw(img)

    elif chave == "muft":  # codigo + play sobre roxo (Muft Playground)
        _squircle(img, (0.06, 0.06, 0.94, 0.94),
                  (205, 110, 255), (140, 52, 230))
        d = ImageDraw.Draw(img)
        _linha(d, S, [(0.36, 0.32), (0.20, 0.50), (0.36, 0.68)], W, 0.058)
        _linha(d, S, [(0.64, 0.32), (0.80, 0.50), (0.64, 0.68)], W, 0.058)
        _linha(d, S, [(0.555, 0.30), (0.445, 0.70)],
               (240, 214, 255, 255), 0.048)
        _circulo(img, 0.79, 0.79, 0.145, (255, 255, 255), (232, 222, 252),
                 sombra=True)
        _poligono(img, [(0.745, 0.715), (0.745, 0.865), (0.875, 0.79)],
                  (178, 84, 245), (140, 52, 230))
        d = ImageDraw.Draw(img)

    elif chave == "bambu":  # reserva desenhada; o normal e o original (MARCA)
        # carretel pequeno no topo da coluna, de lado (nao de frente:
        # de frente vira alvo verde, reclamacao do Gustavo 2026-12-26)
        _circulo(img, 0.255, 0.175, 0.115, (0, 205, 92), (0, 150, 62),
                 sombra=True)
        _circulo(img, 0.255, 0.175, 0.082, (18, 82, 46), (10, 58, 32))
        _circulo(img, 0.255, 0.175, 0.034, (238, 244, 240), (205, 214, 206))
        d = ImageDraw.Draw(img)
        # filamento verde do carretel ate a cabeca de impressao
        curva = []
        for i in range(25):  # filamento em curva suave, sem quina
            u = i / 24
            x = (1-u)**2*0.345 + 2*(1-u)*u*0.56 + u**2*0.675
            y = (1-u)**2*0.125 + 2*(1-u)*u*0.045 + u**2*0.30
            curva.append((x, y))
        _linha(d, S, curva, (0, 190, 78, 255), 0.030)
        # coluna vertical e braco horizontal (grafite)
        _retangulo(img, (0.175, 0.24, 0.335, 0.84), (74, 80, 92),
                   (40, 45, 56), raio=0.045, sombra=True)
        _retangulo(img, (0.175, 0.24, 0.90, 0.375), (84, 90, 104),
                   (46, 52, 64), raio=0.045, sombra=True)
        d = ImageDraw.Draw(img)
        _linha(d, S, [(0.36, 0.307), (0.86, 0.307)], (24, 28, 36, 255),
               0.026)  # trilho do braco
        _circulo(img, 0.255, 0.307, 0.040, (0, 205, 92), (0, 150, 62))
        # cabeca de impressao pendurada no braco, detalhe verde Bambu
        _retangulo(img, (0.575, 0.30, 0.775, 0.53), (52, 58, 70),
                   (26, 30, 40), raio=0.05, sombra=True)
        _retangulo(img, (0.575, 0.30, 0.775, 0.375), (0, 205, 92),
                   (0, 158, 66), raio=0.05)
        _circulo(img, 0.675, 0.455, 0.052, (235, 242, 238), (198, 208, 200))
        _circulo(img, 0.675, 0.455, 0.028, (30, 36, 44), (18, 22, 28))
        # bico e fio de filamento descendo ate a peca
        _poligono(img, [(0.625, 0.53), (0.725, 0.53), (0.675, 0.615)],
                  (150, 158, 170), (104, 112, 126))
        d = ImageDraw.Draw(img)
        _linha(d, S, [(0.675, 0.615), (0.675, 0.665)], (0, 190, 78, 255),
               0.022)
        # peca verde sendo impressa, com linhas de camada
        _poligono(img, [(0.565, 0.745), (0.595, 0.665), (0.755, 0.665),
                        (0.785, 0.745)], (0, 215, 100), (0, 160, 68),
                  sombra=True)
        d = ImageDraw.Draw(img)
        for y in (0.692, 0.718):
            _linha(d, S, [(0.585, y), (0.765, y)], (0, 130, 54, 255), 0.014)
        # mesa de impressao em perspectiva + base da impressora
        _poligono(img, [(0.10, 0.745), (0.90, 0.745), (0.845, 0.825),
                        (0.155, 0.825)], (120, 130, 146), (82, 92, 108),
                  sombra=True)
        _retangulo(img, (0.155, 0.825, 0.845, 0.905), (58, 64, 76),
                   (32, 37, 48), raio=0.035, sombra=True)
        _circulo(img, 0.795, 0.865, 0.020, (0, 225, 110), (0, 180, 76))
        d = ImageDraw.Draw(img)

    elif chave == "lixeira":  # fundo cinza claro cheio estilo Lixeira Mac
        _squircle(img, (0.02, 0.02, 0.98, 0.98),
                  (244, 245, 250), (214, 218, 230))
        _circulo(img, 0.5, 0.195, 0.118, (255, 255, 255), (216, 222, 234),
                 sombra=True)
        d = ImageDraw.Draw(img)
        d.ellipse(_caixa(S, 0.382, 0.077, 0.618, 0.313),
                  outline=(168, 176, 194, 255), width=int(S * 0.010))
        d = ImageDraw.Draw(img)
        for pts in ([(0.44, 0.16), (0.50, 0.21), (0.45, 0.26)],
                    [(0.56, 0.15), (0.52, 0.22), (0.58, 0.25)]):
            _linha(d, S, pts, (196, 202, 216, 255), 0.010)
        corpo = _mascara(S, lambda dd: dd.polygon(
            [(S * 0.225, S * 0.30), (S * 0.775, S * 0.30),
             (S * 0.705, S * 0.92), (S * 0.295, S * 0.92)], fill=255))
        _sombra(img, corpo)
        _pintar(img, corpo, (226, 230, 238), (158, 164, 180))
        d = ImageDraw.Draw(img)
        for x_topo, x_base in ((0.32, 0.365), (0.41, 0.435), (0.50, 0.50),
                               (0.59, 0.565), (0.68, 0.635)):
            _linha(d, S, [(x_topo, 0.335), (x_base, 0.895)],
                   (120, 128, 146, 255), 0.020)
        for y, x0, x1 in ((0.52, 0.252, 0.748), (0.72, 0.275, 0.725)):
            _linha(d, S, [(x0, y), (x1, y)], (138, 146, 164, 200), 0.014)
        _linha(d, S, [(0.225, 0.30), (0.295, 0.92), (0.705, 0.92),
                      (0.775, 0.30)], (104, 112, 130, 255), 0.022)
        _elipse(img, (0.19, 0.215, 0.81, 0.385), (196, 202, 216),
                (140, 148, 166), sombra=True)
        _elipse(img, (0.245, 0.252, 0.755, 0.348), (84, 90, 106),
                (58, 64, 80))
        d = ImageDraw.Draw(img)

    elif chave == "appstore":  # squircle azul cheio, A de pincel/regua/lapis
        # estilo App Store da Apple (2026-12-26 19:09, "Faz a App
        # Store com a loja do Linux"): azul vivo, perna esquerda e
        # o pincel (ponta de cerdas embaixo), perna direita e a
        # regua (marcas de medida), travessao e o lapis deitado.
        _squircle(img, (0.02, 0.02, 0.98, 0.98),
                  (38, 165, 255), (0, 82, 235))
        camada = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        cd = ImageDraw.Draw(camada)
        branco = (255, 255, 255, 255)
        azul = (0, 96, 224, 255)
        # pernas do A: pincel (esquerda) e regua (direita)
        _linha(cd, S, [(0.50, 0.205), (0.285, 0.685)], branco, 0.082)
        _linha(cd, S, [(0.50, 0.205), (0.715, 0.725)], branco, 0.082)
        # cerdas do pincel: ponta afunilando pra baixo-esquerda
        cd.polygon([(S * 0.245, S * 0.665), (S * 0.330, S * 0.700),
                    (S * 0.250, S * 0.790)], fill=branco)
        _linha(cd, S, [(0.252, 0.700), (0.318, 0.728)], azul, 0.016)
        # marcas da regua na perna direita
        for t in (0.30, 0.50, 0.70, 0.88):
            x = 0.50 + (0.715 - 0.50) * t
            y = 0.205 + (0.725 - 0.205) * t
            _linha(cd, S, [(x - 0.030, y + 0.013),
                           (x + 0.006, y - 0.003)], azul, 0.014)
        # travessao: lapis deitado, ponta a direita
        _linha(cd, S, [(0.325, 0.585), (0.635, 0.585)], branco, 0.068)
        cd.polygon([(S * 0.630, S * 0.548), (S * 0.735, S * 0.585),
                    (S * 0.630, S * 0.622)], fill=branco)
        cd.polygon([(S * 0.705, S * 0.571), (S * 0.735, S * 0.585),
                    (S * 0.705, S * 0.599)], fill=azul)
        _linha(cd, S, [(0.362, 0.553), (0.362, 0.617)], azul, 0.015)
        _sombra(img, camada.getchannel("A"), dy=0.010, blur=0.010,
                alpha=80)
        img.alpha_composite(camada)
        d = ImageDraw.Draw(img)

    return img.resize((s, s), Image.LANCZOS)

def _decodificar_b64(caminho_png):
    """O snapshot do GitHub e UTF-8: so o .b64 viaja, o .png nao.
    Na atualizacao o .png VELHO continua na pasta do projeto e o
    .b64 novo chega ao lado — decodificar so quando o .png falta
    (regra antiga) servia o artwork velho pra sempre. Agora o .b64
    manda: decodifica e regrava o .png se o conteudo difere.
    Devolve os bytes decodificados (ou None sem .b64)."""
    if not os.path.exists(caminho_png + ".b64"):
        return None
    import base64
    with open(caminho_png + ".b64", "rb") as f:
        dados = base64.b64decode(f.read())
    atual = None
    try:
        with open(caminho_png, "rb") as f:
            atual = f.read()
    except OSError:
        pass
    if atual != dados:
        try:
            tmp = caminho_png + ".tmp"
            with open(tmp, "wb") as f:
                f.write(dados)
            os.replace(tmp, caminho_png)
        except OSError:
            pass  # pasta sem escrita: quem chama usa os bytes
    return dados

def icone(chave):
    """Icone original da marca, se houver; senao desenho do sistema."""
    caminho = os.path.join(ORIGINAIS, chave + ".png")
    if chave in MARCA + COPIADOS_APPLE:
        dados = _decodificar_b64(caminho)
        if dados is not None:
            import io
            return Image.open(io.BytesIO(dados)).convert("RGBA")
        if os.path.exists(caminho):
            return Image.open(caminho).convert("RGBA")
    return sistema(chave)

def fundinho_branco(img, s=512):
    """Squircle branco estilo iPad atras do icone, sem gloss.

    O glifo/logo entra aparado e encaixado em 80% do tile, com as
    cores e o desenho intactos. Sombra suave da silhueta + borda
    cinza bem leve: icone branco (Notas, Gmail...) continua
    legivel sobre o fundinho branco, e o tile se separa de fundo
    claro (Ajustes) sem virar moldura pesada. O tile e desenhado
    em 4x e reduzido, pra borda ficar lisa (sem serrilhado)."""
    img = img.convert("RGBA")
    caixa = img.getchannel("A").getbbox()
    if caixa:
        img = img.crop(caixa)
    dentro = int(s * 0.80)
    escala = min(dentro / img.width, dentro / img.height)
    img = img.resize((max(1, round(img.width * escala)),
                      max(1, round(img.height * escala))),
                     Image.LANCZOS)
    grande = s * 4
    tile = Image.new("RGBA", (grande, grande), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    margem = int(grande * 0.02)
    d.rounded_rectangle([margem, margem, grande - margem - 1,
                         grande - margem - 1],
                        radius=int(grande * 0.235), fill=(255, 255, 255, 255),
                        outline=(205, 212, 224, 255),
                        width=max(2, grande // 170))
    tile = tile.resize((s, s), Image.LANCZOS)
    x = (s - img.width) // 2
    y = (s - img.height) // 2
    sombra = Image.new("RGBA", img.size, (30, 40, 60, 0))
    sombra.putalpha(img.getchannel("A").point(lambda a: a * 78 // 255))
    sombra = sombra.filter(ImageFilter.GaussianBlur(max(2, s // 90)))
    tile.alpha_composite(sombra, (x, y + max(2, s // 110)))
    tile.alpha_composite(img, (x, y))
    return tile

def icone_inteiro(img, s=512):
    """Icone original completo (App Store/Bambu) ocupando o tile
    inteiro, sem a borda branca do fundinho: ele ja e um squircle
    pronto, a moldura branca sobrava (Gustavo, 2026-12-26 15:32:
    "Por tem uma borda branca?"). Mesmo tamanho optico do tile
    do sistema (96% do lado, margem de 2%)."""
    img = img.convert("RGBA")
    caixa = img.getchannel("A").getbbox()
    if caixa:
        img = img.crop(caixa)
    dentro = int(s * 0.96)
    escala = min(dentro / img.width, dentro / img.height)
    img = img.resize((max(1, round(img.width * escala)),
                      max(1, round(img.height * escala))),
                     Image.LANCZOS)
    tile = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    tile.alpha_composite(img, ((s - img.width) // 2,
                               (s - img.height) // 2))
    return tile

# ------------------------------------------------------------------
# Geracao incremental com carimbo (2026-12-26 17:44, PC real: os
# icones novos nao chegaram). Antes toda atualizacao redesenhava
# os 39 icones (~11 s aqui, bem mais no Core 2 Duo/HD lento) e,
# pior, se a geracao quebrava no meio ninguem sabia: o
# aplicar-visual ignorava o erro e a atualizacao anunciava
# sucesso com o fundinho velho na tela. Agora cada icone tem uma
# impressao digital (este arquivo + o .b64/.png de origem; o
# Calendario inclui a data) gravada em
# ~/.local/share/icons/liquidglass/geracao.json: so regenera o
# que mudou ou falta, falha sai com codigo != 0 e NAO carimba o
# icone que falhou (a proxima conferencia tenta de novo).
# Uso: gerar-icones-v9.py [HOME] [--forcar]
# ------------------------------------------------------------------
TAMANHOS = (48, 64, 128, 256)
CARIMBO = os.path.join(HOME, ".local/share/icons/liquidglass",
                       "geracao.json")

def _impressao(chave, hash_gerador):
    import datetime, hashlib
    h = hashlib.sha256(hash_gerador)
    if chave in MARCA + COPIADOS_APPLE:
        for sufixo in (".png.b64", ".png"):
            caminho = os.path.join(ORIGINAIS, chave + sufixo)
            if os.path.exists(caminho):
                with open(caminho, "rb") as f:
                    h.update(f.read())
                break
    if chave == "calendario":
        h.update(datetime.date.today().isoformat().encode())
    return h.hexdigest()

def _saidas(chave):
    return [os.path.join(HOME, f".local/share/icons/liquidglass/apps/{tam}",
                         f"{chave}.png") for tam in TAMANHOS]

def _gerar_um(chave):
    """Gera um icone em todos os tamanhos, escrita atomica
    (tmp + replace): leitor nunca pega PNG pela metade e o icone
    velho so sai de cena quando o novo esta pronto."""
    # tudo inteiro sem borda branca (marca, padrao copiado da
    # App Store e padrao desenhado squircle completo);
    # Unity e so o glifo, continua no fundinho
    if chave != "unity":
        grande = icone_inteiro(icone(chave))
    else:
        grande = fundinho_branco(icone(chave))
    for tam, destino in zip(TAMANHOS, _saidas(chave)):
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        tmp = destino + ".tmp"
        grande.resize((tam, tam), Image.LANCZOS).save(tmp, "PNG")
        os.replace(tmp, destino)
    return chave

def main(argv=None):
    import hashlib, json, time
    argv = sys.argv[1:] if argv is None else argv
    forcar = "--forcar" in argv
    inicio = time.time()
    with open(os.path.abspath(__file__), "rb") as f:
        hash_gerador = hashlib.sha256(f.read()).digest()
    try:
        with open(CARIMBO, encoding="utf-8") as f:
            carimbo = json.load(f)
        if not isinstance(carimbo, dict):
            carimbo = {}
    except Exception:
        carimbo = {}
    chaves = MARCA + SISTEMA
    impressoes = {c: _impressao(c, hash_gerador) for c in chaves}
    pendentes = [c for c in chaves if forcar
                 or carimbo.get(c) != impressoes[c]
                 or not all(os.path.exists(p) and os.path.getsize(p) > 0
                            for p in _saidas(c))]
    falhas = {}
    if pendentes:
        # Core 2 Duo tem 2 nucleos: desenhar em paralelo corta o
        # tempo quase pela metade sem perder qualidade. Se o
        # multiprocessing nao subir (ambiente restrito), serial.
        feitos = []
        try:
            import multiprocessing
            trabalhadores = min(2, os.cpu_count() or 1, len(pendentes))
            if trabalhadores < 2:
                raise RuntimeError("um nucleo so")
            with multiprocessing.Pool(trabalhadores) as pool:
                for chave, erro in pool.imap_unordered(
                        _gerar_um_seguro, pendentes):
                    (falhas.__setitem__(chave, erro) if erro
                     else feitos.append(chave))
        except Exception:
            for chave in pendentes:
                if chave in feitos or chave in falhas:
                    continue
                _c, erro = _gerar_um_seguro(chave)
                if erro:
                    falhas[chave] = erro
                else:
                    feitos.append(chave)
        for chave in feitos:
            carimbo[chave] = impressoes[chave]
        # carimbo so muda (e so muda o mtime, que a Tela de
        # Inicio vigia) quando algo foi de fato regenerado
        if feitos:
            os.makedirs(os.path.dirname(CARIMBO), exist_ok=True)
            tmp = CARIMBO + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(carimbo, f, ensure_ascii=False, indent=1)
            os.replace(tmp, CARIMBO)
    regenerados = len(pendentes) - len(falhas)
    print(f"icones: {regenerados} regenerado(s), "
          f"{len(chaves) - len(pendentes)} ja estavam certos, "
          f"{len(falhas)} falha(s) em {time.time() - inicio:.1f} s "
          f"(todos inteiros sem borda, Unity no fundinho)")
    print(f"ICONES_REGENERADOS={regenerados}")
    for chave, erro in sorted(falhas.items()):
        print(f"ERRO ao gerar o icone {chave}: {erro}",
              file=sys.stderr)
    return 1 if falhas else 0

def _gerar_um_seguro(chave):
    try:
        _gerar_um(chave)
        return chave, None
    except Exception as e:
        return chave, f"{type(e).__name__}: {e}"

if __name__ == "__main__":
    sys.exit(main())
