#!/usr/bin/env python3
"""Controles Liquid Glass do Computador Retro (v10.10).

Visual anterior a reforma de 2026-12-17, restaurado a pedido do
Gustavo ("Volta o visual de antes da reforma", a distorcao piorou):
botao redondo branco com sombra e contorno, selecao cinza na
lateral, busca em pilula cinza. SEM lente/distorcao.

Sliders, switches, controles segmentados, botoes em pilula e cartoes
bem arredondados, desenhados em Canvas do Tk. Pedido do Gustavo
(2026-12-16): SEM reflexos retro/gloss de macOS antigo — vidro
moderno limpo, so cor, borda fina e sombra suave.
"""
import tkinter as tk

# Paleta comum macOS/iPadOS (sidebar translucida sobre a aurora,
# conteudo branco, selecao suave, sem cinza Linux).
LATERAL = "#f1f1f6"      # sidebar
CONTEUDO = "#ffffff"     # area principal
PAGINA = "#f2f2f7"       # fundo de pagina (Ajustes)
SELECAO = "#dcdce6"      # selecao cinza da lateral (visual anterior)
HOVER = "#e9e9f0"
TEXTO = "#1d1d1f"
SUB = "#6e6e73"
BUSCA = "#eeeef3"        # pilula de busca, sem contorno
VIDRO = "#ffffff"        # circulo branco da toolbar
VIDRO_HOVER = "#f2f2f7"


def _rr(c, x1, y1, x2, y2, r, **kw):
    """Retangulo MUITO arredondado, com arcos de verdade (v10.6).

    O smooth polygon antigo achatava as pontas (a Ilha parecia um
    retangulo preto). Agora sao retangulos + 4 circulos nos cantos:
    com r = altura/2 a ponta vira semicirculo perfeito, igual a
    pilula da Ilha Dinamica original."""
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    fill = kw.get("fill", "")
    outline = kw.get("outline", "")
    width = kw.get("width", 1)
    tags = kw.get("tags")
    extra = {"tags": tags} if tags else {}
    ultimo = None
    if fill:
        if r > 0:
            ultimo = c.create_rectangle(x1 + r, y1, x2 - r, y2,
                                        fill=fill, outline="", **extra)
            ultimo = c.create_rectangle(x1, y1 + r, x2, y2 - r,
                                        fill=fill, outline="", **extra)
            for cx, cy in ((x1 + r, y1 + r), (x2 - r, y1 + r),
                           (x1 + r, y2 - r), (x2 - r, y2 - r)):
                ultimo = c.create_oval(cx - r, cy - r, cx + r, cy + r,
                                       fill=fill, outline="", **extra)
        else:
            ultimo = c.create_rectangle(x1, y1, x2, y2, fill=fill,
                                        outline="", **extra)
    if outline:
        if r > 0:
            for cx, cy, ini in ((x1 + r, y1 + r, 90), (x2 - r, y1 + r, 0),
                                (x2 - r, y2 - r, 270), (x1 + r, y2 - r, 180)):
                ultimo = c.create_arc(cx - r, cy - r, cx + r, cy + r,
                                      start=ini, extent=90, style="arc",
                                      outline=outline, width=width, **extra)
            for a, b in (((x1 + r, y1), (x2 - r, y1)),
                         ((x1 + r, y2), (x2 - r, y2)),
                         ((x1, y1 + r), (x1, y2 - r)),
                         ((x2, y1 + r), (x2, y2 - r))):
                ultimo = c.create_line(*a, *b, fill=outline, width=width,
                                       **extra)
        else:
            ultimo = c.create_rectangle(x1, y1, x2, y2, fill="",
                                        outline=outline, width=width,
                                        **extra)
    return ultimo


def somente_numeros(entrada):
    """Senha so pode numeros (v10.6, pedido do Gustavo): o campo
    aceita SOMENTE digitos 0-9 — letra/simbolo nao entra digitando
    nem colando (validate do Tk barra a insercao inteira)."""
    def validar(novo):
        return novo == "" or novo.isdigit()
    entrada.configure(validate="key",
                      validatecommand=(entrada.register(validar), "%P"))
    return entrada


def _mistura(cor1, cor2, t):
    a = [int(cor1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(cor2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * t):02x}"
                         for i in range(3))


# --- desenho em imagem 4x reduzida (2026-12-19, painel dos
# Ajustes): cartao, switch, segmentado e botao eram canvas 1x
# do Tk — contorno duro de 1px, sombra cinza deslocada embaixo
# e texto serrilhado, destoando da lateral ja suave. Agora os
# quatro sao desenhados em 4x com cache: gradiente delicado,
# sombra desfocada, fio de luz no topo e texto antisserrilhado,
# igual aos controles dos Ajustes do MacBook. Geometria e
# comportamento nao mudam.
_CACHE_LIQUID = {}
_FONTES_LIQUID = {}


def _rgb(cor):
    cor = {"white": "#ffffff", "black": "#000000"}.get(cor, cor)
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))


def _claro(cor):
    r, g, b = _rgb(cor)
    return (0.299 * r + 0.587 * g + 0.114 * b) > 140


def _fonte_pil(peso, px):
    chave = (peso, px)
    if chave not in _FONTES_LIQUID:
        from PIL import ImageFont
        fonte = None
        for fp in ("/usr/share/fonts/truetype/noto/NotoSans-"
                   + peso + ".ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            try:
                fonte = ImageFont.truetype(fp, px)
                break
            except Exception:
                pass
        _FONTES_LIQUID[chave] = fonte
    return _FONTES_LIQUID[chave]


def _grad_pil(img, caixa, raio, topo, base):
    """Gradiente vertical recortado no retangulo arredondado."""
    from PIL import Image, ImageDraw
    mascara = Image.new("L", img.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle(
        caixa, radius=raio, fill=255)
    grad = Image.new("RGB", img.size)
    gd = ImageDraw.Draw(grad)
    y1, y2 = caixa[1], caixa[3]
    for y in range(max(0, int(y1)), min(img.height, int(y2) + 1)):
        t = (y - y1) / max(y2 - y1, 1)
        gd.line([(caixa[0], y), (caixa[2], y)],
                fill=tuple(round(topo[i] + (base[i] - topo[i]) * t)
                           for i in range(3)))
    img.paste(grad, (0, 0), mascara)


def _sombra_pil(img, caixa, raio, alfa, desfoque, dy=0):
    from PIL import Image, ImageDraw, ImageFilter
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(camada).rounded_rectangle(
        [caixa[0], caixa[1] + dy, caixa[2], caixa[3] + dy],
        radius=raio, fill=(25, 25, 45, alfa))
    img.paste(Image.alpha_composite(
        img.convert("RGBA"),
        camada.filter(ImageFilter.GaussianBlur(desfoque))
    ).convert("RGB"), (0, 0))


def _texto_pil(d, x, centro_y, conteudo, fonte, cor, ancora="c"):
    if fonte is None:
        return 0
    caixa = d.textbbox((0, 0), conteudo, font=fonte)
    larg = caixa[2] - caixa[0]
    if ancora == "c":
        x -= larg / 2
    elif ancora == "r":
        x -= larg
    d.text((x - caixa[0], centro_y - (caixa[3] - caixa[1]) / 2
            - caixa[1]), conteudo, font=fonte, fill=cor)
    return larg


def _foto_cache(chave, desenhar):
    if chave in _CACHE_LIQUID:
        return _CACHE_LIQUID[chave]
    from PIL import ImageTk
    foto = ImageTk.PhotoImage(desenhar())
    if len(_CACHE_LIQUID) > 400:
        _CACHE_LIQUID.clear()
    _CACHE_LIQUID[chave] = foto
    return foto


class CartaoVidro(tk.Canvas):
    """Cartao bem arredondado com sombra suave, sem reflexo retro.

    Devolve `.corpo` (Frame) para empilhar o conteudo; a altura se
    ajusta sozinha ao conteudo.
    """

    def __init__(self, pai, fundo_pagina, fundo="#ffffff", borda="#e6e6ee",
                 raio=34, sombra="#d9d9e4", preencher=False):
        super().__init__(pai, bg=fundo_pagina, highlightthickness=0, bd=0,
                         height=60, cursor="arrow")
        self.fundo, self.borda, self.raio, self.sombra = fundo, borda, raio, sombra
        # preencher: o cartao ocupa a area que o pack der (janela
        # inteira/zoom), nao so a altura do conteudo
        self.preencher = preencher
        self.corpo = tk.Frame(self, bg=fundo)
        self._janela = self.create_window(14, 10, window=self.corpo, anchor="nw")
        self._ajuste_job = None
        self._ajuste_tamanho = None
        self.corpo.bind("<Configure>", self._agendar_ajuste)
        self.bind("<Configure>", self._agendar_ajuste)

    def _agendar_ajuste(self, _e=None):
        # Coalesce a rajada de Configure (abrir/trocar de aba/
        # zoom): redesenhar o cartao em 4x a cada evento deixava
        # a janela em branco por segundos no Relogio.
        if self._ajuste_job is not None:
            try:
                self.after_cancel(self._ajuste_job)
            except Exception:
                pass
        self._ajuste_job = self.after(40, self._ajustar)

    def _ajustar(self, _e=None):
        self._ajuste_job = None
        largura = self.winfo_width()
        if largura < 40:
            return
        self.itemconfigure(self._janela, width=largura - 28)
        altura = self.corpo.winfo_reqheight() + 20
        if self.preencher:
            altura = max(altura, self.winfo_height())
            self.itemconfigure(self._janela, height=altura - 20)
        elif abs(self.winfo_height() - altura) > 2:
            self.configure(height=altura)
        if (largura, altura) == self._ajuste_tamanho:
            return
        self._ajuste_tamanho = (largura, altura)
        self.delete("vidro")
        try:
            foto = self._img_cartao(largura, altura)
        except Exception:
            foto = None
        if foto is not None:
            self._foto = foto
            self.create_image(0, 0, anchor="nw", image=foto,
                              tags="vidro")
        else:
            w, h, r = largura - 2, altura - 4, self.raio
            _rr(self, 3, 5, w, h + 2, r, fill=self.sombra,
                outline="", tags="vidro")
            _rr(self, 1, 1, w - 2, h, r, fill=self.fundo,
                outline=self.borda, width=1, tags="vidro")
        self.tag_lower("vidro")

    def _img_cartao(self, largura, altura):
        fundo_pagina = self.cget("bg")
        chave = ("cartao", largura, altura, fundo_pagina,
                 self.fundo, self.borda, self.raio, self.sombra)

        def desenhar():
            from PIL import Image, ImageDraw
            # Cartao grande (zoom) em 2x: 4x de 1222x896 com blur
            # travava a janela por segundos; 2x continua suave.
            e = 4 if largura * altura < 700000 else 2
            img = Image.new("RGB", (largura * e, altura * e),
                            _rgb(fundo_pagina))
            caixa = [1 * e, 1 * e, (largura - 2) * e - 1,
                     (altura - 5) * e - 1]
            # sombra desfocada (antes retangulo cinza deslocado
            # desenhava uma linha dura embaixo do cartao)
            _sombra_pil(img, caixa, self.raio * e,
                        34 if _claro(fundo_pagina) else 90,
                        1.6 * e, dy=2 * e)
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle(caixa, radius=self.raio * e,
                                fill=_rgb(self.fundo))
            # borda fina que some embaixo + fio de luz no topo,
            # sem contorno duro igual em volta toda
            d.rounded_rectangle(
                caixa, radius=self.raio * e,
                outline=_rgb(self.borda) + (170,), width=3)
            d.line([(caixa[0] + self.raio * e, caixa[1] + 2),
                    (caixa[2] - self.raio * e, caixa[1] + 2)],
                   fill=(255, 255, 255,
                         120 if _claro(self.fundo) else 46),
                   width=3)
            return img.resize((largura, altura), Image.LANCZOS)

        return _foto_cache(chave, desenhar)


class SwitchVidro(tk.Canvas):
    """Switch estilo iOS: trilho de vidro, bolinha branca com sombra,
    desliza animado."""

    def __init__(self, pai, fundo, ligado=False, ao_mudar=None,
                 cor="#34c759"):
        super().__init__(pai, width=54, height=32, bg=fundo,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.ligado = bool(ligado)
        self.ao_mudar = ao_mudar
        self.cor = cor
        self._x = 38 if self.ligado else 16  # centro da bolinha
        self.bind("<Button-1>", self._alternar)
        self._desenhar()

    def _desenhar(self):
        self.delete("all")
        fundo = self.cget("bg")
        chave = ("switch", self._x, self.ligado, self.cor, fundo)

        def desenhar():
            from PIL import Image, ImageDraw, ImageFilter
            e, larg, alt = 4, 54, 32
            img = Image.new("RGB", (larg * e, alt * e),
                            _rgb(fundo))
            caixa = [2 * e, 3 * e, 52 * e - 1, 29 * e - 1]
            if self.ligado:
                topo = _rgb(_mistura(self.cor, "#ffffff", 0.16))
                base = _rgb(_mistura(self.cor, "#000000", 0.05))
            elif _claro(fundo):
                topo, base = (216, 216, 224), (199, 199, 210)
            else:
                topo, base = (84, 84, 94), (70, 70, 80)
            _grad_pil(img, caixa, 13 * e, topo, base)
            d = ImageDraw.Draw(img, "RGBA")
            # sombra interna no topo do trilho, sem contorno duro
            d.line([(15 * e, 3.7 * e), (39 * e, 3.7 * e)],
                   fill=(0, 0, 0, 36 if self.ligado else 26),
                   width=3)
            x = self._x * e
            r = 12 * e
            sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(sombra).ellipse(
                [x - r, 16 * e - r + 1.4 * e, x + r,
                 16 * e + r + 1.4 * e], fill=(25, 25, 45, 74))
            img.paste(Image.alpha_composite(
                img.convert("RGBA"),
                sombra.filter(ImageFilter.GaussianBlur(1.3 * e))
            ).convert("RGB"), (0, 0))
            # bolinha em gradiente branco com fio de luz no topo
            mascara = Image.new("L", img.size, 0)
            ImageDraw.Draw(mascara).ellipse(
                [x - r, 16 * e - r, x + r, 16 * e + r], fill=255)
            grad = Image.new("RGB", img.size)
            gd = ImageDraw.Draw(grad)
            for y in range(int(16 * e - r), int(16 * e + r) + 1):
                t = (y - (16 * e - r)) / max(2 * r, 1)
                gd.line([(x - r, y), (x + r, y)],
                        fill=tuple(round(255 + (238 - 255) * t)
                                   for _ in range(3)))
            img.paste(grad, (0, 0), mascara)
            d = ImageDraw.Draw(img, "RGBA")
            d.ellipse([x - r, 16 * e - r, x + r, 16 * e + r],
                      outline=(190, 190, 202, 150), width=3)
            return img.resize((larg, alt), Image.LANCZOS)

        try:
            self._foto = _foto_cache(chave, desenhar)
            self.create_image(0, 0, anchor="nw", image=self._foto)
        except Exception:
            trilho = self.cor if self.ligado else "#d8d8de"
            _rr(self, 2, 3, 52, 29, 13, fill=trilho, outline="")
            x = self._x
            self.create_oval(x - 12, 6, x + 12, 30,
                             fill="#c9c9d2", outline="")
            self.create_oval(x - 12, 4, x + 12, 28,
                             fill="#ffffff", outline="#e3e3ea")

    def _alternar(self, _e=None):
        self.ligado = not self.ligado
        alvo = 38 if self.ligado else 16
        passo = 4 if alvo > self._x else -4

        def animar():
            if (passo > 0 and self._x < alvo) or (passo < 0 and self._x > alvo):
                self._x += passo
                self._desenhar()
                self.after(16, animar)
            else:
                self._x = alvo
                self._desenhar()
        animar()
        if self.ao_mudar:
            self.ao_mudar(self.ligado)

    def get(self):
        return self.ligado


class SliderVidro(tk.Canvas):
    """Slider Liquid Glass limpo: trilho translucido, preenchimento
    azul, bolinha redonda com sombra que cresce ao arrastar.
    Sem faixa de reflexo retro por cima."""

    def __init__(self, pai, fundo, minimo=0, maximo=100, valor=50,
                 ao_mudar=None, cor="#0a84ff", altura=40):
        super().__init__(pai, height=altura, bg=fundo, highlightthickness=0,
                         bd=0, cursor="hand2")
        self.minimo, self.maximo = float(minimo), float(maximo)
        self.valor = float(valor)
        self.ao_mudar = ao_mudar
        self.cor = cor
        self._arrastando = False
        self.bind("<Configure>", lambda e: self._desenhar())
        self.bind("<Button-1>", self._mover)
        self.bind("<B1-Motion>", self._mover)
        self.bind("<ButtonRelease-1>", lambda e: (setattr(self, "_arrastando", False),
                                                  self._desenhar()))

    def _fracao(self):
        return (self.valor - self.minimo) / max(self.maximo - self.minimo, 1e-9)

    def _desenhar(self):
        # Slider inteiro em imagem 4x e reduzido: trilho fino com
        # pontas redondas, preenchimento azul sem degraus e
        # bolinha com sombra desfocada que nao corta na borda,
        # igual ao controle de zoom do Fotos do Mac. O desenho
        # antigo no canvas deixava um quadrado azul a esquerda
        # da bolinha e achatava a sombra no rodape.
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 60 or h < 20:
            return
        from PIL import Image, ImageDraw, ImageFilter, ImageTk
        E = 4
        fundo = self.cget("bg")
        rgb = tuple(int(fundo[i:i + 2], 16) for i in (1, 3, 5))
        im = Image.new("RGBA", (w * E, h * E), rgb + (255,))
        d = ImageDraw.Draw(im)
        y = h * E / 2
        x1, x2 = 14 * E, (w - 14) * E
        esp = 3 * E  # metade da espessura do trilho (6 px)
        d.rounded_rectangle((x1, y - esp, x2, y + esp), radius=esp,
                            fill=(227, 227, 234, 255))
        xf = x1 + (x2 - x1) * self._fracao()
        if xf > x1 + 2 * E:
            # Preenchimento com gradiente suave, recortado na
            # pilula (ponta esquerda redonda, sem quadrado).
            mascara = Image.new("L", im.size, 0)
            ImageDraw.Draw(mascara).rounded_rectangle(
                (x1, y - esp, xf, y + esp), radius=esp, fill=255)
            grad = Image.new("RGBA", im.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(grad)
            c1 = tuple(int(self.cor[i:i + 2], 16) for i in (1, 3, 5))
            c2 = (100, 210, 255)
            passos = max(2, int((xf - x1) / E))
            for i in range(passos):
                t = i / passos
                cor = tuple(round(c1[j] + (c2[j] - c1[j]) * t * 0.45)
                            for j in range(3))
                xa = x1 + (xf - x1) * i / passos
                xb = x1 + (xf - x1) * (i + 1) / passos + E
                gd.rectangle((xa, y - esp, xb, y + esp),
                             fill=cor + (255,))
            im.paste(grad, (0, 0), mascara)
            d = ImageDraw.Draw(im)
        r = (12.5 if self._arrastando else 11) * E
        sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra).ellipse(
            (xf - r, y - r + 1.5 * E, xf + r, y + r + 1.5 * E),
            fill=(0, 0, 0, 70))
        im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(1.6 * E)))
        d = ImageDraw.Draw(im)
        d.ellipse((xf - r, y - r, xf + r, y + r),
                  fill=(255, 255, 255, 255),
                  outline=(216, 216, 224, 255), width=E)
        self._foto = ImageTk.PhotoImage(
            im.resize((w, h), Image.LANCZOS))
        self.create_image(0, 0, anchor="nw", image=self._foto)

    def _mover(self, e):
        w = self.winfo_width()
        x1, x2 = 14, w - 14
        frac = min(1, max(0, (e.x - x1) / max(x2 - x1, 1)))
        self.valor = self.minimo + frac * (self.maximo - self.minimo)
        self._arrastando = True
        self._desenhar()
        if self.ao_mudar:
            self.ao_mudar(self.valor)

    def get(self):
        return self.valor

    def set(self, valor):
        self.valor = float(valor)
        self._desenhar()


class SegmentadoVidro(tk.Canvas):
    """Controle segmentado estilo iOS: pilula de vidro, opcao escolhida
    em pilula branca com sombra que desliza."""

    def __init__(self, pai, fundo, opcoes, escolhido=None, ao_mudar=None,
                 fonte=("Noto Sans", 12), altura=38):
        super().__init__(pai, height=altura, bg=fundo, highlightthickness=0,
                         bd=0, cursor="hand2")
        self.opcoes = list(opcoes)  # [(valor, rotulo)]
        self.escolhido = escolhido if escolhido is not None else self.opcoes[0][0]
        self.ao_mudar = ao_mudar
        self.fonte = fonte
        self._anim_x = None
        self.bind("<Configure>", lambda e: self._desenhar())
        self.bind("<Button-1>", self._clicar)

    def _larguras(self):
        w = self.winfo_width()
        return w / max(len(self.opcoes), 1)

    def _desenhar(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 80:
            return
        seg = self._larguras()
        indice = [v for v, _ in self.opcoes].index(self.escolhido) \
            if self.escolhido in [v for v, _ in self.opcoes] else 0
        x = self._anim_x if self._anim_x is not None else indice * seg
        fundo = self.cget("bg")
        chave = ("segmentado", w, h, tuple(self.opcoes), indice,
                 round(x, 1), fundo, self.fonte)

        def desenhar():
            from PIL import Image, ImageDraw
            e = 4
            claro = _claro(fundo)
            img = Image.new("RGB", (w * e, h * e), _rgb(fundo))
            caixa = [1 * e, 2 * e, (w - 1) * e - 1, (h - 2) * e - 1]
            _grad_pil(img, caixa, (h - 4) * e // 2,
                      (238, 238, 244) if claro else (58, 58, 66),
                      (226, 226, 234) if claro else (48, 48, 56))
            d = ImageDraw.Draw(img, "RGBA")
            # sombra interna no topo do trilho
            d.line([((h / 2) * e, 2.7 * e),
                    ((w - h / 2) * e, 2.7 * e)],
                   fill=(0, 0, 0, 30 if claro else 70), width=3)
            # separadores finos entre opcoes nao escolhidas
            for i in range(1, len(self.opcoes)):
                if i in (indice, indice + 1):
                    continue
                sx = i * seg * e
                d.line([(sx, 10 * e), (sx, (h - 10) * e)],
                       fill=(0, 0, 0, 34) if claro
                       else (255, 255, 255, 40), width=3)
            # pilula escolhida: gradiente, sombra desfocada e
            # fio de luz (antes sombra cinza deslocada do canvas)
            pilula = [(x + 3) * e, 4 * e, (x + seg - 3) * e - 1,
                      (h - 4) * e - 1]
            _sombra_pil(img, pilula, (h - 8) * e // 2,
                        52 if claro else 90, 1.2 * e, dy=1.2 * e)
            _grad_pil(img, pilula, (h - 8) * e // 2,
                      (255, 255, 255) if claro else (104, 104, 116),
                      (244, 244, 248) if claro else (92, 92, 104))
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle(
                pilula, radius=(h - 8) * e // 2,
                outline=(210, 210, 222, 140) if claro
                else (140, 140, 154, 90), width=3)
            px = round(self.fonte[1] * 1.5) * e
            for i, (_v, rotulo) in enumerate(self.opcoes):
                fnt = _fonte_pil("SemiBold" if i == indice
                                 else "Regular", px)
                texto = rotulo
                if fnt is not None:
                    while (texto and d.textbbox(
                            (0, 0), texto, font=fnt)[2]
                            > (seg - 18) * e):
                        texto = texto[:-2].rstrip() + "…"
                cor = ((29, 29, 31) if claro else (245, 245, 247)) \
                    if i == indice else \
                    ((110, 110, 115) if claro else (174, 174, 178))
                _texto_pil(d, (i * seg + seg / 2) * e, h * e / 2,
                           texto, fnt, cor)
            return img.resize((w, h), Image.LANCZOS)

        try:
            self._foto = _foto_cache(chave, desenhar)
            self.create_image(0, 0, anchor="nw", image=self._foto)
        except Exception:
            _rr(self, 1, 2, w - 1, h - 2, (h - 4) / 2,
                fill="#e9e9f0", outline="#dcdce6")
            _rr(self, x + 4, 4, x + seg - 2, h - 6, (h - 10) / 2,
                fill="#ffffff", outline="#e0e0ea")
            for i, (_v, rotulo) in enumerate(self.opcoes):
                self.create_text(
                    i * seg + seg / 2, h / 2, text=rotulo,
                    fill="#1d1d1f" if i == indice else "#6e6e73",
                    font=(self.fonte[0], self.fonte[1],
                          "bold" if i == indice else "normal"))

    def _clicar(self, e):
        seg = self._larguras()
        indice = min(len(self.opcoes) - 1, max(0, int(e.x // seg)))
        self.definir(self.opcoes[indice][0])

    def definir(self, valor):
        """Troca a opcao escolhida com o mesmo deslize do clique
        (ex.: setas do teclado andando pelas abas do Relogio)."""
        valores = [v for v, _ in self.opcoes]
        if valor not in valores or valor == self.escolhido:
            return
        seg = self._larguras()
        indice = valores.index(valor)
        atual = valores.index(self.escolhido)
        self._anim_x = atual * seg
        self.escolhido = valor
        alvo = indice * seg
        passo = (alvo - self._anim_x) / 6

        def animar(n=0):
            if n < 6:
                self._anim_x += passo
                self._desenhar()
                self.after(18, animar, n + 1)
            else:
                self._anim_x = None
                self._desenhar()
        animar()
        if self.ao_mudar:
            self.ao_mudar(valor)

    def get(self):
        return self.escolhido


class BotaoPilula(tk.Canvas):
    """Botao em pilula estilo Apple, cor limpa sem reflexo retro."""

    def _largura_texto(self, texto):
        # largura medida na fonte de verdade (antes len*9
        # apertava rotulos largos e sobrava nos curtos)
        try:
            fnt = _fonte_pil("SemiBold",
                             round(self.fonte[1] * 1.5) * 4)
            return max(124, round(fnt.getlength(texto) / 4) + 48)
        except Exception:
            return max(120, len(texto) * 9 + 44)

    def __init__(self, pai, fundo_pagina, texto, comando, cor="#0a84ff",
                 fg="#ffffff", fonte=("Noto Sans", 13, "bold")):
        self.fonte = fonte
        largura = self._largura_texto(texto)
        super().__init__(pai, width=largura, height=42, bg=fundo_pagina,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.texto, self.comando, self.cor, self.fg, self.fonte = \
            texto, comando, cor, fg, fonte
        self._desenhar()
        self.bind("<Button-1>", lambda e: self.comando())
        self.bind("<Enter>", lambda e: self._desenhar(_mistura(cor, "#ffffff", 0.12)))
        self.bind("<Leave>", lambda e: self._desenhar())

    def _desenhar(self, cor=None):
        self.delete("all")
        w, h = int(self["width"]), 42
        cor = cor or self.cor
        fundo = self.cget("bg")
        chave = ("botao", w, self.texto, cor, self.fg, fundo,
                 self.fonte)

        def desenhar():
            from PIL import Image, ImageDraw
            e = 4
            img = Image.new("RGB", (w * e, h * e), _rgb(fundo))
            caixa = [1 * e, 1 * e, (w - 1) * e - 1, (h - 2) * e - 1]
            _sombra_pil(img, caixa, 20 * e, 56, 1.4 * e, dy=1.4 * e)
            _grad_pil(img, caixa, 20 * e,
                      _rgb(_mistura(cor, "#ffffff", 0.14)),
                      _rgb(_mistura(cor, "#000000", 0.04)))
            d = ImageDraw.Draw(img, "RGBA")
            d.line([(22 * e, 1.7 * e), ((w - 22) * e, 1.7 * e)],
                   fill=(255, 255, 255, 110), width=3)
            fnt = _fonte_pil("SemiBold",
                             round(self.fonte[1] * 1.5) * e)
            _texto_pil(d, w * e / 2, h * e / 2, self.texto, fnt,
                       _rgb(self.fg))
            return img.resize((w, h), Image.LANCZOS)

        try:
            self._foto = _foto_cache(chave, desenhar)
            self.create_image(0, 0, anchor="nw", image=self._foto)
        except Exception:
            _rr(self, 1, 1, w - 1, h - 1, 20, fill=cor, outline="")
            self.create_text(w / 2, h / 2, text=self.texto,
                             fill=self.fg, font=self.fonte)

    def definir_texto(self, texto):
        """Troca o rotulo (ex.: Iniciar -> Pausar -> Continuar),
        reajustando a largura da pilula."""
        self.texto = texto
        self.configure(width=self._largura_texto(texto))
        self._desenhar()


class BotaoIconeVidro(tk.Canvas):
    """Botao redondo da toolbar (estilo macOS 26): circulo limpo,
    glifo no centro, escurece ao passar o mouse. Sem reflexo retro."""

    def __init__(self, pai, fundo_pagina, glifo, comando, tamanho=36,
                 cor="#ffffff", fg="#1d1d1f", fonte=("Noto Sans", 15)):
        # Palavra inteira (ex.: "Exportar" nas Notas) vira pílula de
        # vidro com a largura do texto, igual à toolbar do macOS 26;
        # glifo curto continua no círculo de sempre.
        self.pilula = len(glifo) > 2
        if self.pilula and fonte == ("Noto Sans", 15):
            fonte = ("Noto Sans", 11)
        largura = tamanho
        if self.pilula:
            import tkinter.font as tkfont
            largura = tkfont.Font(font=fonte).measure(glifo) + 24
        super().__init__(pai, width=largura, height=tamanho, bg=fundo_pagina,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.glifo, self.comando, self.tamanho = glifo, comando, tamanho
        self.largura = largura
        self.cor, self.fg, self.fonte = cor, fg, fonte
        self._desenhar()
        self.bind("<Button-1>", lambda e: self.comando())
        self.bind("<Enter>", lambda e: self._desenhar(
            VIDRO_HOVER if self.cor == "#ffffff" else self.cor))
        self.bind("<Leave>", lambda e: self._desenhar())

    def _desenhar(self, cor=None):
        self.delete("all")
        t, w = self.tamanho, self.largura
        cor = cor or self.cor
        # Visual anterior: circulo/pilula branco com sombra suave
        # deslocada e contorno cinza clarinho.
        _rr(self, 2, 3, w - 1, t - 1, (t - 4) / 2,
            fill="#d9d9e2", outline="")
        _rr(self, 1, 1, w - 2, t - 3, (t - 4) / 2,
            fill=cor, outline="#dcdce6")
        self.create_text(w / 2, t / 2, text=self.glifo, fill=self.fg,
                         font=self.fonte)


class LinhaLateral(tk.Canvas):
    """Linha da barra lateral estilo Finder/Notas: pilula arredondada
    quando selecionada, so o nome limpo + contador a direita.
    Sem inicial antes do nome (pedido do Gustavo, 2026-12-16):
    o parametro icone e aceito por compatibilidade e ignorado."""

    def __init__(self, pai, fundo, icone, nome, contador=None,
                 selecionada=False, comando=None, cor_icone="#0a84ff",
                 altura=38):
        super().__init__(pai, height=altura, bg=fundo, highlightthickness=0,
                         bd=0, cursor="hand2")
        self.icone, self.nome, self.contador = icone, nome, contador
        self.selecionada, self.comando = selecionada, comando
        self.cor_icone, self.fundo = cor_icone, fundo
        self.bind("<Configure>", lambda e: self._desenhar())
        self.bind("<Button-1>", lambda e: self.comando and self.comando())
        self.bind("<Enter>", lambda e: self._desenhar(hover=True))
        self.bind("<Leave>", lambda e: self._desenhar())

    def _desenhar(self, hover=False):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 60:
            return
        if self.selecionada:
            _rr(self, 6, 2, w - 6, h - 2, (h - 4) / 2,
                fill=SELECAO, outline="")
        elif hover:
            _rr(self, 6, 2, w - 6, h - 2, (h - 4) / 2,
                fill=HOVER, outline="")
        self.create_text(18, h / 2, text=self.nome, anchor="w",
                         fill="#1d1d1f",
                         font=("Noto Sans", 13,
                               "bold" if self.selecionada else "normal"))
        if self.contador is not None:
            self.create_text(w - 18, h / 2, text=str(self.contador),
                             anchor="e", fill="#8e8e93",
                             font=("Noto Sans", 11))

    def selecionar(self, valor):
        self.selecionada = bool(valor)
        self._desenhar()


def campo_busca(pai, fundo, placeholder="Buscar", ao_mudar=None,
                altura=38):
    """Busca em pilula de vidro estilo macOS. Devolve (frame, entry).

    A pílula é desenhada em Canvas com pontas em semicírculo de
    verdade (antes era um Frame cinza quadrado — "Olha os cantos",
    Gustavo, 2026-12-16). O Entry vai dentro, com o mesmo fundo."""
    caixa = tk.Frame(pai, bg=fundo)
    pilula = tk.Canvas(caixa, height=altura, bg=fundo,
                       highlightthickness=0, bd=0)
    pilula.pack(fill="x")
    # Pilula fina (Notas, foto 08:00): fonte 13 igual ao macOS;
    # a de 38 dos outros apps continua 12, como estava.
    # Fundo do campo = cor do centro do gradiente da pilula,
    # pra nao marcar costura retangular sobre ela.
    entrada = tk.Entry(pilula,
                       font=("Noto Sans", 13 if altura < 38 else 12),
                       relief="flat",
                       bg="#ececf2", fg="#1d1d1f",
                       insertbackground="#1d1d1f",
                       highlightthickness=0, bd=0)
    janela_entrada = pilula.create_window(
        36 if altura < 38 else 38, altura / 2, window=entrada,
        anchor="w", height=24)

    _foco = {"ligado": False}
    _refs_pilula = []

    def _desenhar_pilula(_e=None):
        # Pilula inteira em imagem 4x reduzida: gradiente
        # delicado, fio de luz no topo, lupa antisserrilhada de
        # pontas redondas e, com foco, fundo branco com anel
        # azul suave igual ao macOS (antes canvas 1x chapado
        # com lupa oval serrilhada).
        largura = pilula.winfo_width()
        if largura < 80:
            return
        from PIL import Image, ImageDraw, ImageFilter, ImageTk
        E = 4
        focado = _foco["ligado"]
        im = Image.new("RGBA", (largura * E, altura * E),
                       (0, 0, 0, 0))
        # fundo da janela (cor do pai) atras da pilula
        try:
            _rgb = pilula.winfo_rgb(fundo)
            _fundo = tuple(v // 256 for v in _rgb)
        except Exception:
            _fundo = (255, 255, 255)
        im.paste(_fundo + (255,), (0, 0, largura * E, altura * E))
        mascara = Image.new("L", im.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            (1 * E, 1 * E, (largura - 1) * E - 1,
             (altura - 1) * E - 1),
            radius=(altura - 2) * E // 2, fill=255)
        # gradiente bem raso: o retangulo do Entry (cor do
        # centro) nao pode marcar costura sobre a pilula
        topo, base = ((255, 255, 255), (252, 252, 255)) if focado \
            else ((237, 237, 242), (235, 235, 241))
        grad = Image.new("RGBA", im.size)
        gd = ImageDraw.Draw(grad)
        for y in range(altura * E):
            t = y / max(1, altura * E - 1)
            gd.line([(0, y), (largura * E, y)], fill=(
                round(topo[0] + (base[0] - topo[0]) * t),
                round(topo[1] + (base[1] - topo[1]) * t),
                round(topo[2] + (base[2] - topo[2]) * t), 255))
        im.paste(grad, (0, 0), mascara)
        d = ImageDraw.Draw(im, "RGBA")
        if focado:
            # anel azul desfocado + fio azul no contorno
            anel = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(anel).rounded_rectangle(
                (1 * E, 1 * E, (largura - 1) * E - 1,
                 (altura - 1) * E - 1),
                radius=(altura - 2) * E // 2,
                outline=(0, 113, 227, 160), width=2 * E)
            im.alpha_composite(
                anel.filter(ImageFilter.GaussianBlur(E)))
            d = ImageDraw.Draw(im, "RGBA")
            d.rounded_rectangle(
                (1 * E, 1 * E, (largura - 1) * E - 1,
                 (altura - 1) * E - 1),
                radius=(altura - 2) * E // 2,
                outline=(0, 113, 227, 255), width=E)
        else:
            d.line([(altura * E // 2, 1.6 * E),
                    ((largura - altura // 2) * E, 1.6 * E)],
                   fill=(255, 255, 255, 130), width=E)
        # lupa desenhada, centrada na altura real da pilula
        c = altura / 2
        raio = 6.5 if altura < 38 else 6
        cx = 20 if altura < 38 else 20
        cor_lupa = (110, 110, 115, 255)
        d.ellipse(((cx - raio) * E, (c - raio) * E,
                   (cx + raio) * E, (c + raio) * E),
                  outline=cor_lupa, width=round(1.8 * E))
        x1, y1 = cx + raio * 0.72, c + raio * 0.72
        x2, y2 = cx + raio + 3.5, c + raio + 3.5
        d.line([(x1 * E, y1 * E), (x2 * E, y2 * E)],
               fill=cor_lupa, width=round(1.8 * E))
        for px, py in ((x1, y1), (x2, y2)):
            r_ = 0.9
            d.ellipse(((px - r_) * E, (py - r_) * E,
                       (px + r_) * E, (py + r_) * E),
                      fill=cor_lupa)
        ph = ImageTk.PhotoImage(
            im.resize((largura, altura), Image.LANCZOS))
        _refs_pilula[:] = [ph]
        pilula.delete("pilula")
        pilula.create_image(largura / 2, altura / 2, image=ph,
                            tags="pilula")
        pilula.itemconfigure(
            janela_entrada,
            width=largura - (48 if altura < 38 else 52))
        pilula.tag_lower("pilula")

    pilula.bind("<Configure>", _desenhar_pilula)
    pilula.bind("<Button-1>", lambda e: entrada.focus_set())
    entrada.insert(0, placeholder)
    entrada.config(fg="#8e8e93")

    def focar(_e):
        _foco["ligado"] = True
        entrada.config(bg="#ffffff")
        _desenhar_pilula()
        if entrada.get() == placeholder:
            entrada.delete(0, "end")
            entrada.config(fg="#1d1d1f")

    def desfocar(_e):
        _foco["ligado"] = False
        entrada.config(bg="#ececf2")
        _desenhar_pilula()
        if not entrada.get():
            entrada.insert(0, placeholder)
            entrada.config(fg="#8e8e93")

    def mudou(_e):
        if ao_mudar:
            texto = entrada.get()
            ao_mudar("" if texto == placeholder else texto)

    entrada.bind("<FocusIn>", focar)
    entrada.bind("<FocusOut>", desfocar)
    entrada.bind("<KeyRelease>", mudou)
    entrada.placeholder = placeholder
    return caixa, entrada


def texto_busca(entrada):
    texto = entrada.get()
    return "" if texto == getattr(entrada, "placeholder", None) else texto


