#!/usr/bin/env python3
"""Controles Liquid Glass do Computador Retro (v10.6).

Sliders, switches, controles segmentados, botoes em pilula e cartoes
bem arredondados, desenhados em Canvas do Tk. Pedido do Gustavo
(2026-12-16): SEM reflexos retro/gloss de macOS antigo — vidro
moderno limpo, so cor, borda fina e sombra suave.
"""
import tkinter as tk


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


class CartaoVidro(tk.Canvas):
    """Cartao bem arredondado com sombra suave, sem reflexo retro.

    Devolve `.corpo` (Frame) para empilhar o conteudo; a altura se
    ajusta sozinha ao conteudo.
    """

    def __init__(self, pai, fundo_pagina, fundo="#ffffff", borda="#e6e6ee",
                 raio=34, sombra="#d9d9e4"):
        super().__init__(pai, bg=fundo_pagina, highlightthickness=0, bd=0,
                         height=60)
        self.fundo, self.borda, self.raio, self.sombra = fundo, borda, raio, sombra
        self.corpo = tk.Frame(self, bg=fundo)
        self._janela = self.create_window(14, 10, window=self.corpo, anchor="nw")
        self.corpo.bind("<Configure>", self._ajustar)
        self.bind("<Configure>", self._ajustar)

    def _ajustar(self, _e=None):
        largura = self.winfo_width()
        if largura < 40:
            return
        self.itemconfigure(self._janela, width=largura - 28)
        altura = self.corpo.winfo_reqheight() + 20
        if abs(self.winfo_height() - altura) > 2:
            self.configure(height=altura)
        self.delete("vidro")
        w, h, r = largura - 2, altura - 4, self.raio
        _rr(self, 3, 5, w, h + 2, r, fill=self.sombra, outline="", tags="vidro")
        _rr(self, 1, 1, w - 2, h, r, fill=self.fundo, outline=self.borda,
            width=1, tags="vidro")
        self.tag_lower("vidro")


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
        trilho = self.cor if self.ligado else "#d8d8de"
        _rr(self, 2, 3, 52, 29, 13, fill=trilho, outline="")
        x = self._x
        self.create_oval(x - 12, 6, x + 12, 30, fill="#c9c9d2", outline="")
        self.create_oval(x - 12, 4, x + 12, 28, fill="#ffffff",
                         outline="#e3e3ea")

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
        self.delete("all")
        w = self.winfo_width()
        if w < 60:
            return
        y = self.winfo_height() // 2
        x1, x2 = 16, w - 16
        # trilho de vidro
        _rr(self, x1, y - 6, x2, y + 6, 6, fill="#e4e4ec", outline="#d2d2dc")
        # preenchimento azul limpo
        xf = x1 + (x2 - x1) * self._fracao()
        if xf > x1 + 4:
            passos = 24
            for i in range(passos):
                t = i / passos
                xa = x1 + (xf - x1) * t
                xb = x1 + (xf - x1) * (i + 1) / passos + 1
                _rr(self, xa, y - 6, xb, y + 6, 6,
                    fill=_mistura(self.cor, "#64d2ff", t * 0.55), outline="")
        # bolinha de vidro
        r = 15 if self._arrastando else 13
        self.create_oval(xf - r, y - r + 3, xf + r, y + r + 3,
                         fill="#c6c6d0", outline="")
        self.create_oval(xf - r, y - r, xf + r, y + r, fill="#ffffff",
                         outline="#dcdce6")

    def _mover(self, e):
        w = self.winfo_width()
        x1, x2 = 16, w - 16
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
        _rr(self, 1, 2, w - 1, h - 2, (h - 4) / 2, fill="#e9e9f0",
            outline="#dcdce6")
        seg = self._larguras()
        indice = [v for v, _ in self.opcoes].index(self.escolhido) \
            if self.escolhido in [v for v, _ in self.opcoes] else 0
        x_alvo = indice * seg
        x = self._anim_x if self._anim_x is not None else x_alvo
        _rr(self, x + 4, 6, x + seg - 2, h - 4, (h - 10) / 2, fill="#d4d4de",
            outline="")
        _rr(self, x + 4, 4, x + seg - 2, h - 6, (h - 10) / 2, fill="#ffffff",
            outline="#e0e0ea")
        for i, (_v, rotulo) in enumerate(self.opcoes):
            self.create_text(i * seg + seg / 2, h / 2, text=rotulo,
                             fill="#1d1d1f" if i == indice else "#6e6e73",
                             font=(self.fonte[0], self.fonte[1],
                                   "bold" if i == indice else "normal"))

    def _clicar(self, e):
        seg = self._larguras()
        indice = min(len(self.opcoes) - 1, max(0, int(e.x // seg)))
        valor = self.opcoes[indice][0]
        if valor == self.escolhido:
            return
        atual = [v for v, _ in self.opcoes].index(self.escolhido)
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

    def __init__(self, pai, fundo_pagina, texto, comando, cor="#0a84ff",
                 fg="#ffffff", fonte=("Noto Sans", 13, "bold")):
        largura = max(120, len(texto) * 9 + 44)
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
        _rr(self, 2, 4, w - 2, h - 1, 20, fill="#cfcfda", outline="")
        _rr(self, 1, 1, w - 3, h - 4, 20, fill=cor, outline="")
        self.create_text(w / 2 - 1, h / 2 - 2, text=self.texto, fill=self.fg,
                         font=self.fonte)

    def definir_texto(self, texto):
        """Troca o rotulo (ex.: Iniciar -> Pausar -> Continuar),
        reajustando a largura da pilula."""
        self.texto = texto
        self.configure(width=max(120, len(texto) * 9 + 44))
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
            largura = tkfont.Font(font=fonte).measure(glifo) + 16
        super().__init__(pai, width=largura, height=tamanho, bg=fundo_pagina,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.glifo, self.comando, self.tamanho = glifo, comando, tamanho
        self.largura = largura
        self.cor, self.fg, self.fonte = cor, fg, fonte
        self._desenhar()
        self.bind("<Button-1>", lambda e: self.comando())
        self.bind("<Enter>", lambda e: self._desenhar(
            _mistura(self.cor, "#1d1d1f", 0.08)))
        self.bind("<Leave>", lambda e: self._desenhar())

    def _desenhar(self, cor=None):
        self.delete("all")
        t, w = self.tamanho, self.largura
        cor = cor or self.cor
        if self.pilula:
            r = (t - 5) / 2
            for dy, preenchimento, contorno in (
                    (3, "#cfcfda", ""), (0, cor, "#e0e0ea")):
                self.create_polygon(
                    1 + r, 1 + dy, w - 1 - r, 1 + dy, w - 1, 1 + dy + r,
                    w - 1 - r, t - 4 + dy, 1 + r, t - 4 + dy, 1, 1 + dy + r,
                    smooth=True, fill=preenchimento, outline=contorno)
        else:
            self.create_oval(2, 4, t - 2, t - 1, fill="#cfcfda", outline="")
            self.create_oval(1, 1, t - 3, t - 4, fill=cor, outline="#e0e0ea")
        self.create_text(w / 2 - 1, t / 2 - 2, text=self.glifo, fill=self.fg,
                         font=self.fonte)


class LinhaLateral(tk.Canvas):
    """Linha da barra lateral estilo Finder/Notas: pilula arredondada
    quando selecionada, icone + nome + contador a direita."""

    def __init__(self, pai, fundo, icone, nome, contador=None,
                 selecionada=False, comando=None, cor_icone="#0a84ff",
                 altura=34):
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
            _rr(self, 6, 2, w - 6, h - 2, (h - 4) / 2, fill="#dcdce6", outline="")
        elif hover:
            _rr(self, 6, 2, w - 6, h - 2, (h - 4) / 2,
                fill=_mistura(self.fundo, "#1d1d1f", 0.05), outline="")
        self.create_text(24, h / 2, text=self.icone, fill=self.cor_icone,
                         font=("Noto Sans", 14))
        self.create_text(42, h / 2, text=self.nome, anchor="w",
                         fill="#1d1d1f",
                         font=("Noto Sans", 12,
                               "bold" if self.selecionada else "normal"))
        if self.contador is not None:
            self.create_text(w - 18, h / 2, text=str(self.contador),
                             anchor="e", fill="#8e8e93",
                             font=("Noto Sans", 11))

    def selecionar(self, valor):
        self.selecionada = bool(valor)
        self._desenhar()


def campo_busca(pai, fundo, placeholder="Buscar", ao_mudar=None):
    """Busca em pilula de vidro estilo macOS. Devolve (frame, entry)."""
    caixa = tk.Frame(pai, bg=fundo)
    pilula = tk.Frame(caixa, bg="#e4e4ec", highlightthickness=1,
                      highlightbackground="#dcdce6")
    pilula.pack(fill="x", ipady=2)
    tk.Label(pilula, text="⌕", bg="#e4e4ec", fg="#8e8e93",
             font=("Noto Sans", 14)).pack(side="left", padx=(10, 2))
    entrada = tk.Entry(pilula, font=("Noto Sans", 12), relief="flat",
                       bg="#e4e4ec", fg="#1d1d1f", insertbackground="#1d1d1f",
                       highlightthickness=0)
    entrada.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 10))
    entrada.insert(0, placeholder)
    entrada.config(fg="#8e8e93")

    def focar(_e):
        if entrada.get() == placeholder:
            entrada.delete(0, "end")
            entrada.config(fg="#1d1d1f")

    def desfocar(_e):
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
