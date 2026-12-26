#!/usr/bin/env python3
"""Tela de instalação do Computador Retrô — com porcentagem de verdade.

Pedido do Gustavo (2026-12-16, enquanto a primeira instalação no
UTM SE estava há meia hora em "running" sem mostrar nada):
"não dá pra você ter configurado pra ele instalar depois de iniciar,
me deixando nessa agonia sem nem porcentagem?"

Esta tela mostra: porcentagem GRANDE, barra de progresso, etapa
atual em português simples (baixando / instalando / configurando),
tempo decorrido real e relógio real de Brasília. Ela só LÊ um
arquivo de estado JSON escrito por quem instala
(utm-se/instalar-primeiro-boot.py no primeiro boot, ou
instalar-opcionais.sh já dentro da tela bonita):

  {"porcentagem": 37.5, "etapa": "Baixando o sistema",
   "detalhe": "pacote 41 de 118", "inicio": 1797460000,
   "pronto": false, "erro": ""}

Uso: tela_instalacao.py [--estado CAMINHO]
Padrão: /tmp/computador-retro-instalacao.json
Sem modo demo: relógio e tempo decorrido são sempre reais.

Polimento visual 2026-12-25 (ordem dele 02:27: só visual): janela
centrada na tela, cartão de vidro escuro desenhado em PIL (aurora
desfocada atrás do cartão, degradê, fio de luz no topo, hairline,
sombra macia, raio 28 da escala do sistema), ícone de instalação
no fundinho branco estilo iPad, barra em pílula com degradê (azul
instalando, verde pronto, laranja no erro), etapa/erro/detalhe com
quebra de linha dentro do cartão (antes o erro longo vazava dos
dois lados), subtítulo coerente com o estado (antes "Pronto!"
vinha com "Instalando" em cima), rodapé em pílula discreta, cursor
seta (nunca o X do X11) e redesenho só quando algo visível muda
(antes redesenhava a aurora inteira a cada 500 ms — pesado pro
Core 2 Duo/UTM SE e piscava). Só visual: lê o mesmo arquivo de
estado, mostra os mesmos textos e números reais de antes.
"""
import argparse, datetime, json, os, time
import tkinter as tk

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO_PADRAO = "/tmp/computador-retro-instalacao.json"
RAIO_CARTAO = 28  # RAIO_JANELA da escala do sistema (apps/macbook.py)


def ler_estado(caminho):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"porcentagem": 0, "etapa": "Preparando a instalação",
                "detalhe": "esperando o instalador começar",
                "inicio": time.time(), "pronto": False, "erro": ""}


def fmt_decorrido(segundos):
    segundos = max(0, int(segundos))
    h, resto = divmod(segundos, 3600)
    m, s = divmod(resto, 60)
    if h:
        return f"{h} h {m:02d} min"
    if m:
        return f"{m} min {s:02d} s"
    return f"{s} s"


class TelaInstalacao(tk.Tk):
    def __init__(self, caminho_estado):
        super().__init__()
        self.caminho = caminho_estado
        self.title("Instalando o Computador Retrô")
        larg, alt = 1280, 800
        x = max(0, (self.winfo_screenwidth() - larg) // 2)
        y = max(0, (self.winfo_screenheight() - alt) // 2)
        self.geometry(f"{larg}x{alt}+{x}+{y}")
        self.minsize(900, 600)
        self.configure(bg="#0b1026", cursor="arrow")
        self.canvas = tk.Canvas(self, highlightthickness=0,
                                bg="#0b1026", cursor="arrow")
        self.canvas.pack(fill="both", expand=True)
        self._foto = None
        self._foto_barra = None
        self._cache_fundo = None   # (w, h, PhotoImage)
        self._cache_barra = None   # (largura, pct_int, cor, PhotoImage)
        self._ultimo_desenho = None
        self._carregar_fundo()
        self.bind("<Configure>", lambda e: self.desenhar(forcar=True))
        self.after(200, self.atualizar)

    def _carregar_fundo(self):
        # Aurora do Gustavo atrás, se o Pillow estiver disponível.
        try:
            from PIL import Image, ImageTk
            caminho = os.path.join(
                PROJ, "assets", "papel-de-parede-aurora-1890.jpg")
            self._img_fundo = Image.open(caminho).convert("RGB")
            self._Image = Image
            self._ImageTk = ImageTk
        except Exception:
            self._img_fundo = None

    # ---------- fundo + cartão de vidro (PIL, 1x por tamanho) ----------
    def _geometria(self, w, h):
        cw = min(860, w - 160)
        ch = min(600, h - 120)
        return cw, ch, w // 2 - cw // 2, h // 2 - ch // 2

    def _montar_fundo(self, w, h):
        """Aurora recortada sem distorcer + cartão de vidro escuro
        (aurora desfocada e escurecida atrás, degradê, fio de luz,
        hairline, sombra) + ícone no fundinho branco. Cacheado por
        tamanho: montar de novo só quando a janela muda de tamanho."""
        if self._cache_fundo and self._cache_fundo[:2] == (w, h):
            return self._cache_fundo[2]
        Image = self._Image
        from PIL import ImageDraw, ImageFilter, ImageEnhance
        img = self._img_fundo
        escala = max(w / img.width, h / img.height)
        nova = img.resize((round(img.width * escala),
                           round(img.height * escala)),
                          Image.LANCZOS)
        esq = (nova.width - w) // 2
        topo = (nova.height - h) // 2
        fundo = nova.crop((esq, topo, esq + w, topo + h))
        fundo = ImageEnhance.Brightness(fundo).enhance(0.62)

        cw, ch, x0, y0 = self._geometria(w, h)
        x1, y1 = x0 + cw, y0 + ch
        # sombra macia do cartão
        sombra = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [x0, y0 + 14, x1, y1 + 14], RAIO_CARTAO,
            fill=(0, 0, 0, 150))
        fundo.paste(Image.alpha_composite(
            fundo.convert("RGBA"),
            sombra.filter(ImageFilter.GaussianBlur(22))).convert("RGB"),
            (0, 0))
        # vidro: aurora desfocada + véu escuro em degradê vertical
        vidro = fundo.crop((x0, y0, x1, y1)).filter(
            ImageFilter.GaussianBlur(28))
        veu = Image.new("L", (1, ch))
        for i in range(ch):
            veu.putpixel((0, i), int(196 - 34 * i / max(ch - 1, 1)))
        veu = veu.resize((cw, ch))
        vidro = Image.composite(
            Image.new("RGB", (cw, ch), (13, 18, 44)), vidro, veu)
        mascara = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            [0, 0, cw - 1, ch - 1], RAIO_CARTAO, fill=255)
        fundo.paste(vidro, (x0, y0), mascara)
        d = ImageDraw.Draw(fundo, "RGBA")
        d.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], RAIO_CARTAO,
                            outline=(255, 255, 255, 64), width=1)
        # fio de luz no topo do cartão (Liquid Glass discreto)
        d.line([x0 + RAIO_CARTAO, y0 + 1, x1 - RAIO_CARTAO, y0 + 1],
               fill=(255, 255, 255, 110), width=1)
        self._desenhar_icone(d, fundo, w // 2, y0 + 30)
        foto = self._ImageTk.PhotoImage(fundo)
        self._cache_fundo = (w, h, foto)
        return foto

    def _desenhar_icone(self, d, fundo, cx, topo):
        """Ícone de instalação: seta pra baixo entrando na bandeja,
        desenhada no squircle branco estilo iPad (fundinho branco
        de 2026-12-24), com hairline e sombra macia."""
        from PIL import Image, ImageDraw, ImageFilter
        lado, raio = 76, 18
        x0, y0 = cx - lado // 2, topo
        sombra = Image.new("RGBA", fundo.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [x0, y0 + 5, x0 + lado, y0 + lado + 5], raio,
            fill=(0, 0, 0, 110))
        fundo.paste(Image.alpha_composite(
            fundo.convert("RGBA"),
            sombra.filter(ImageFilter.GaussianBlur(8))).convert("RGB"),
            (0, 0))
        d = ImageDraw.Draw(fundo, "RGBA")
        d.rounded_rectangle([x0, y0, x0 + lado - 1, y0 + lado - 1],
                            raio, fill=(255, 255, 255, 255),
                            outline=(0, 0, 0, 28), width=1)
        azul = (10, 110, 240, 255)
        # seta pra baixo
        d.line([cx, y0 + 16, cx, y0 + 42], fill=azul, width=7)
        d.polygon([(cx - 13, y0 + 34), (cx + 13, y0 + 34),
                   (cx, y0 + 52)], fill=azul)
        # bandeja
        d.line([cx - 20, y0 + 52, cx - 20, y0 + 62], fill=azul,
               width=6)
        d.line([cx + 20, y0 + 52, cx + 20, y0 + 62], fill=azul,
               width=6)
        d.line([cx - 20, y0 + 62, cx + 20, y0 + 62], fill=azul,
               width=6)

    def _montar_barra(self, largura, pct, cor):
        """Barra em pílula PIL 3x: trilho translúcido, preenchimento
        em degradê com fio de luz. Cacheada por % inteiro e cor."""
        chave = (largura, int(pct), cor)
        if self._cache_barra and self._cache_barra[:3] == chave:
            return self._cache_barra[3]
        Image = self._Image
        from PIL import ImageDraw
        E, alt = 3, 14
        img = Image.new("RGBA", (largura * E, alt * E), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, largura * E - 1, alt * E - 1],
                            alt * E // 2, fill=(255, 255, 255, 38))
        if pct > 0:
            fw = max(alt, round(largura * pct / 100)) * E
            cores = {"azul": ((10, 132, 255), (64, 200, 224)),
                     "verde": ((48, 209, 88), (52, 199, 89)),
                     "laranja": ((255, 159, 10), (255, 190, 60))}[cor]
            grad = Image.new("RGB", (fw, 1))
            for i in range(fw):
                t = i / max(fw - 1, 1)
                grad.putpixel((i, 0), tuple(
                    round(a + (b - a) * t)
                    for a, b in zip(cores[0], cores[1])))
            grad = grad.resize((fw, alt * E))
            mascara = Image.new("L", (fw, alt * E), 0)
            ImageDraw.Draw(mascara).rounded_rectangle(
                [0, 0, fw - 1, alt * E - 1], alt * E // 2, fill=255)
            img.paste(grad, (0, 0), mascara)
            d = ImageDraw.Draw(img, "RGBA")
            d.line([alt * E // 2, E, fw - alt * E // 2, E],
                   fill=(255, 255, 255, 90), width=E)
        foto = self._ImageTk.PhotoImage(
            img.resize((largura, alt), Image.LANCZOS))
        self._cache_barra = chave + (foto,)
        return foto

    # ---------- desenho ----------
    def desenhar(self, forcar=False):
        estado = ler_estado(self.caminho)
        pct = max(0.0, min(100.0, float(estado.get("porcentagem", 0))))
        pronto = bool(estado.get("pronto")) or pct >= 100
        erro = str(estado.get("erro") or "")
        etapa = "Pronto!" if pronto else str(
            estado.get("etapa") or "Instalando")
        detalhe = str(estado.get("detalhe") or "")
        inicio = float(estado.get("inicio") or time.time())
        decorrido = fmt_decorrido(time.time() - inicio)
        agora = datetime.datetime.now().strftime("%H:%M")
        c = self.canvas
        w, h = max(c.winfo_width(), 900), max(c.winfo_height(), 600)
        # Só redesenha quando algo visível muda (sem piscar nem
        # gastar CPU do Core 2 Duo/UTM SE à toa).
        assinatura = (w, h, int(pct), pronto, erro, etapa, detalhe,
                      decorrido, agora)
        if not forcar and assinatura == self._ultimo_desenho:
            return
        self._ultimo_desenho = assinatura

        c.delete("all")
        cw, ch, x0, y0 = self._geometria(w, h)
        x1, y1 = x0 + cw, y0 + ch
        cx = w // 2
        if self._img_fundo is not None:
            try:
                self._foto = self._montar_fundo(w, h)
                c.create_image(0, 0, anchor="nw", image=self._foto)
            except Exception:
                self._foto = None
        if self._foto is None:  # sem Pillow: cartão chapado de antes
            self._redondo(x0, y0, x1, y1, RAIO_CARTAO, fill="#101736",
                          outline="#3a4a8a", width=1)

        c.create_text(cx, y0 + 142, text="Computador Retrô",
                      fill="#ffffff", font=("Noto Sans", 34, "bold"))
        subtitulo = ("Instalação concluída" if pronto else
                     "Algo parou a instalação" if erro else
                     "Instalando — você já pode acompanhar tudo")
        c.create_text(cx, y0 + 184, text=subtitulo,
                      fill="#b9c4ff", font=("Noto Sans", 17))

        # Porcentagem grande
        c.create_text(cx, y0 + 272, text=f"{pct:.0f}%",
                      fill="#ffffff", font=("Noto Sans", 104, "bold"))

        # Barra de progresso em pílula
        bx0, bx1, by = cx - 320, cx + 320, y0 + 344
        cor = "verde" if pronto else "laranja" if erro else "azul"
        if self._img_fundo is not None:
            try:
                self._foto_barra = self._montar_barra(
                    bx1 - bx0, pct, cor)
                c.create_image(bx0, by, anchor="nw",
                               image=self._foto_barra)
            except Exception:
                self._foto_barra = None
        if self._foto_barra is None:
            self._redondo(bx0, by, bx1, by + 14, 7, fill="#26305e",
                          outline="")
            if pct > 0:
                largura = max(14, int((bx1 - bx0) * pct / 100))
                self._redondo(bx0, by, bx0 + largura, by + 14, 7,
                              fill={"azul": "#0a84ff",
                                    "verde": "#34c759",
                                    "laranja": "#ff9f0a"}[cor],
                              outline="")

        # Etapa/erro e detalhe com quebra dentro do cartão
        largura_texto = cw - 140
        c.create_text(cx, by + 52, text=erro or etapa,
                      fill="#ff9f0a" if erro else "#ffffff",
                      font=("Noto Sans", 22, "bold"),
                      width=largura_texto, justify="center")
        if detalhe and not erro:
            c.create_text(cx, by + 92, text=detalhe, fill="#b9c4ff",
                          font=("Noto Sans", 16),
                          width=largura_texto, justify="center")
        if not pronto and not erro:
            c.create_text(cx, y1 - 88,
                          text="Não desligue o iPad. Pode deixar o UTM SE "
                               "aberto que ele avisa quando terminar.",
                          fill="#8e9bd8", font=("Noto Sans", 14),
                          width=cw - 90, justify="center")
        # Rodapé em pílula discreta: tempo decorrido real + relógio real
        rodape = (f"Tempo decorrido: {decorrido}   •   "
                  f"Agora são {agora} (Brasília)")
        item = c.create_text(cx, y1 - 40, text=rodape,
                             fill="#aebaff", font=("Noto Sans", 15))
        tx0, ty0, tx1, ty1 = c.bbox(item)
        # hairline da pílula bem discreta (Tk não tem alfa: cinza-azul)
        self._redondo(tx0 - 20, ty0 - 7, tx1 + 20, ty1 + 7,
                      (ty1 - ty0) // 2 + 7, fill="",
                      outline="#46538f", width=1)
        c.tag_raise(item)

    def _redondo(self, x0, y0, x1, y1, r, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
               x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
               x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        self.canvas.create_polygon(pts, smooth=True, **kw)

    def atualizar(self):
        self.desenhar()
        self.after(500, self.atualizar)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--estado", default=ESTADO_PADRAO)
    args = ap.parse_args()
    TelaInstalacao(args.estado).mainloop()
