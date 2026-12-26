#!/usr/bin/env python3
"""Modo Skydive do Computador Retro (v10.7).

O Skydive oficial e do app ChatGPT para macOS (so Mac, planos
Pro/Business Premium, macOS 26+) e nao roda aqui — este sistema
nao e macOS. Esta e a versao propria, equivalente funcional:
pilula flutuante de vidro que ve a tela (miniatura ao vivo),
ouve o pedido (texto; voz quando houver microfone + reconhecedor)
e o Muse EXECUTA no desktop de verdade — abre apps, clica,
digita e navega entre janelas — mostrando cada passo ao vivo,
com botao Parar e confirmação antes de apagar/instalar/enviar.

Abertura otimizada: importa so o tkinter; o motor do agente e a
miniatura carregam em thread, sem travar a pilula.
Uso: skydive.py [comando inicial]
"""
import os, queue, subprocess, sys, threading, time
import tkinter as tk

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "apps"))

FUNDO = "#101c2a"
VIDRO = "#1b2c40"
TEXTO = "#f5f7fa"
SUAVE = "#a9b8c8"
AZUL = "#0a84ff"
VERDE = "#30d158"
VERMELHO = "#ff453a"
LARANJA = "#ff9f0a"
RAIO = 24            # curvatura da janela estreita (escala do sistema)
DICA = "Pede alguma coisa…"


def arredondado(canvas, x0, y0, x1, y1, raio, **kw):
    pontos = [x0 + raio, y0, x1 - raio, y0, x1, y0, x1, y0 + raio,
              x1, y1 - raio, x1, y1, x1 - raio, y1, x0 + raio, y1,
              x0, y1, x0, y1 - raio, x0, y0 + raio, x0, y0]
    return canvas.create_polygon(pontos, smooth=True, **kw)


def _rgb(cor):
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))


def _misturar(cor, outra, t):
    a, b = _rgb(cor), _rgb(outra)
    return tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))


def _fundo_vidro(largura, altura):
    """Pílula de vidro escuro desenhada em PIL 3x: degradê fosco,
    fio de luz no topo, hairline em volta, cartão dos passos e
    lugar da miniatura já arredondados. Cache: desenha uma vez."""
    from PIL import Image, ImageDraw, ImageTk
    e = 3
    im = Image.new("RGB", (largura * e, altura * e), _rgb(FUNDO))
    d = ImageDraw.Draw(im, "RGBA")
    topo, base = _rgb("#1a2e44"), _rgb("#0d1826")
    for yy in range(altura * e):
        t = yy / max(1, altura * e - 1)
        d.line([(0, yy), (largura * e, yy)],
               fill=tuple(round(topo[k] + (base[k] - topo[k]) * t)
                          for k in range(3)))
    # cartão dos passos (o texto mora recuado dentro dele)
    d.rounded_rectangle([20 * e, 128 * e, 460 * e - 1, 256 * e - 1],
                        radius=16 * e, fill=_rgb(VIDRO),
                        outline=(255, 255, 255, 26), width=e)
    # lugar da miniatura da tela, antes da primeira captura
    d.rounded_rectangle([312 * e, 16 * e, 456 * e - 1, 106 * e - 1],
                        radius=10 * e, fill=_rgb("#132335"),
                        outline=(255, 255, 255, 30), width=e)
    # hairline + fio de luz: o desenho casa com o recorte XShape
    d.rounded_rectangle([0, 0, largura * e - 1, altura * e - 1],
                        radius=RAIO * e, outline=(255, 255, 255, 46),
                        width=e)
    d.arc([e, e, largura * e - e, 2 * RAIO * e], start=180, end=360,
          fill=(255, 255, 255, 36), width=e)
    return ImageTk.PhotoImage(
        im.resize((largura, altura), Image.LANCZOS))


def _imagem_botao(largura, altura, fundo, texto, fg,
                  hover=False, apertado=False):
    """Botão em pílula de vidro (PIL 3x, cache por estado)."""
    from PIL import Image, ImageDraw, ImageFont, ImageTk
    e = 3
    base = _misturar(fundo, "#ffffff", 0.14 if hover else 0.0)
    if apertado:
        base = _misturar(fundo, "#000000", 0.16)
    topo = tuple(min(255, c + 16) for c in base)
    im = Image.new("RGBA", (largura * e, altura * e), (0, 0, 0, 0))
    mascara = Image.new("L", (largura * e, altura * e), 0)
    ImageDraw.Draw(mascara).rounded_rectangle(
        [0, 0, largura * e - 1, altura * e - 1],
        radius=(altura // 2) * e, fill=255)
    corpo = Image.new("RGB", (largura * e, altura * e), base)
    dc = ImageDraw.Draw(corpo)
    for yy in range(altura * e):
        t = yy / max(1, altura * e - 1)
        dc.line([(0, yy), (largura * e, yy)],
                fill=tuple(round(topo[k] + (base[k] - topo[k]) * t)
                           for k in range(3)))
    im.paste(corpo, (0, 0), mascara)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([0, 0, largura * e - 1, altura * e - 1],
                        radius=(altura // 2) * e,
                        outline=(255, 255, 255, 70), width=e)
    fonte = None
    for fp in ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            fonte = ImageFont.truetype(fp, 12 * e)
            break
        except Exception:
            pass
    caixa = d.textbbox((0, 0), texto, font=fonte)
    d.text(((largura * e - (caixa[2] - caixa[0])) / 2 - caixa[0],
            (altura * e - (caixa[3] - caixa[1])) / 2 - caixa[1]),
           texto, font=fonte, fill=_rgb(fg))
    return ImageTk.PhotoImage(
        im.resize((largura, altura), Image.LANCZOS))


class Skydive:
    def __init__(self, comando_inicial=""):
        self.r = tk.Tk()
        self.r.title("Skydive")
        try:
            # splash flutua sem moldura E recebe teclado (overrideredirect
            # puro o xfwm nao foca: digitar nao entrava no campo)
            self.r.attributes("-type", "splash")
        except Exception:
            self.r.overrideredirect(True)
        self.r.attributes("-topmost", True)
        try:
            self.r.attributes("-alpha", 0.96)
        except Exception:
            pass
        largura, altura = 480, 360
        tela_w = self.r.winfo_screenwidth()
        tela_h = self.r.winfo_screenheight()
        self.r.geometry(f"{largura}x{altura}+{tela_w - largura - 24}"
                        f"+{tela_h - altura - 96}")
        self.r.configure(bg=FUNDO, cursor="left_ptr")
        # cantos recortados de verdade (XShape, raio da escala do
        # sistema): sem o quadrado preto nos cantos da pilula
        try:
            import macbook
            self.r.withdraw()
            self.r.update_idletasks()
            macbook.aplicar_cantos_arredondados(
                self.r, largura, altura, RAIO)
            macbook.marcar_pid_x(self.r)
            self.r.deiconify()
        except Exception:
            pass
        self.fila = queue.Queue()
        self.parar = threading.Event()
        self.trabalhando = False
        self.modo_voz = False
        self.ultimo_pedido = ""
        self._miniatura = None
        self._dica_ativa = False
        self._arrastando = False

        c = tk.Canvas(self.r, width=largura, height=altura,
                      bg=FUNDO, highlightthickness=0,
                      cursor="left_ptr")
        c.pack(fill="both", expand=True)
        self.canvas = c
        self._fundo_img = _fundo_vidro(largura, altura)
        c.create_image(0, 0, anchor="nw", image=self._fundo_img)

        # cabecalho: ponto de estado + nome + estado + miniatura
        self._halo = c.create_oval(21, 24, 39, 42, fill="#1d3a2a",
                                   outline="")
        self._ponto = c.create_oval(25, 28, 35, 38, fill=VERDE,
                                    outline="")
        c.create_text(48, 30, text="Skydive", anchor="w", fill=TEXTO,
                      font=("Noto Sans", 17, "bold"))
        self.estado = c.create_text(48, 56, anchor="w", fill=SUAVE,
                                    font=("Noto Sans", 11),
                                    text="Vendo a tela · pronto")
        # estado da IA + 1 clique pro Configurar Muse (2026-12-26:
        # sem isso o Gustavo nao sabia que faltava chave, e a
        # resposta enlatada parecia "Skydive sem IA")
        self.estado_ia = c.create_text(48, 76, anchor="w", fill=SUAVE,
                                       font=("Noto Sans", 10),
                                       text="")
        self.btn_config_ia = None  # criado apos _botao existir
        # fechar: circulo discreto com X desenhado (antes nao havia
        # como fechar a pilula, nem Esc fechava)
        self._fechar_id = c.create_oval(268, 17, 294, 43,
                                        fill="#24374d", outline="",
                                        tags="fechar")
        for x0, y0, x1, y1 in ((277, 26, 285, 34), (285, 26, 277, 34)):
            c.create_line(x0, y0, x1, y1, fill=SUAVE, width=2,
                          capstyle="round", tags="fechar")
        c.tag_bind("fechar", "<Enter>", lambda e: (
            c.itemconfig(self._fechar_id, fill=VERMELHO),
            c.configure(cursor="hand2")))
        c.tag_bind("fechar", "<Leave>", lambda e: (
            c.itemconfig(self._fechar_id, fill="#24374d"),
            c.configure(cursor="left_ptr")))
        c.tag_bind("fechar", "<Button-1>", lambda e: self.fechar())
        self.mini_id = c.create_image(456, 16, anchor="ne")
        c.create_text(384, 114, fill=SUAVE, font=("Noto Sans", 9),
                      text="sua tela ao vivo")

        # passos ao vivo (streaming, sem travar a pilula), recuados
        # no cartao arredondado do fundo, com thumb fino desenhado
        self.passos = tk.Text(self.r, bg=VIDRO, fg=TEXTO, bd=0,
                              font=("Noto Sans", 11), wrap="word",
                              highlightthickness=0, padx=4, pady=2,
                              spacing1=2, spacing3=4,
                              selectbackground="#2c4a6e",
                              selectforeground=TEXTO,
                              cursor="left_ptr",
                              yscrollcommand=self._rolagem_passos)
        self.passos.place(x=34, y=140, width=404, height=104)
        self.passos.insert(
            "end",
            "Aperta Voz e só fala: eu entendo, executo e respondo "
            "falando. Ou digita aqui embaixo. Ex.: abre a "
            "calculadora e calcula 250 + 10%")
        self.passos.config(state="disabled")
        self._thumb = arredondado(c, 448, 140, 453, 244, 2,
                                  fill="#3d5875", outline="")
        for seq, delta in (("<Button-4>", -2), ("<Button-5>", 2)):
            self.passos.bind(
                seq, lambda e, d=delta: self.passos.yview_scroll(
                    d, "units"))

        # campo de texto em pilula branca, com dica e anel de foco
        self.campo_fundo = arredondado(c, 20, 266, largura - 20, 310,
                                       22, fill="#ffffff", outline="")
        self.campo = tk.Entry(self.r, font=("Noto Sans", 13), bd=0,
                              bg="#ffffff", fg="#1d1d1f",
                              insertbackground="#1d1d1f",
                              highlightthickness=0, cursor="xterm")
        self.campo.place(x=38, y=277, width=largura - 76, height=22)
        self.campo.bind("<Return>", lambda e: self.executar())
        self.campo.bind("<Escape>", lambda e: self.fechar())
        self.campo.bind("<FocusIn>", lambda e: self._campo_foco(True))
        self.campo.bind("<FocusOut>",
                        lambda e: self._campo_foco(False))
        self.campo.bind("<KeyPress>", self._campo_tecla)
        # janela flutuante sem moldura: clique precisa forcar o foco
        # do teclado nela, senao digitar nao entra no campo
        self.campo.bind("<Button-1>",
                        lambda e: (self.r.focus_force(),
                                   self.campo.focus_force()))
        if comando_inicial:
            self.campo.insert(0, comando_inicial)
        else:
            self._mostrar_dica()
        self.r.bind("<Escape>", lambda e: self.fechar())

        # botoes em pilula de vidro, sem emoji, sem reflexo retro
        self.btn_voz = self._botao(20, 320, 96, "Voz", "#24374d",
                                   TEXTO, self.voz)
        self.btn_executar = self._botao(128, 320, 220, "Executar",
                                        AZUL, "#ffffff", self.executar)
        self.btn_parar = self._botao(360, 320, 100, "Parar",
                                     VERMELHO, "#ffffff",
                                     self.parar_agora)
        self.btn_confirmar = None
        self.btn_config_ia = self._botao(48, 88, 168, "Configurar IA",
                                         "#24374d", TEXTO,
                                         self.abrir_config_ia,
                                         fundo_canvas="#16283a")
        self._atualizar_estado_ia()

        # arrastar a pilula pelo cabecalho (sem roubar o clique do
        # fechar nem da miniatura)
        c.bind("<Button-1>", self._arrastar_inicio)
        c.bind("<B1-Motion>", self._arrastar)
        c.bind("<ButtonRelease-1>",
               lambda e: setattr(self, "_arrastando", False))

        self.r.after(300, lambda: (self.r.focus_force(),
                                   self.campo.focus_force()))
        threading.Thread(target=self._miniatura_loop, daemon=True).start()
        self.r.after(60, self._drenar_fila)
        if comando_inicial:
            self.r.after(700, self.executar)

    def _botao(self, x, y, largura, texto, fundo, fg, comando,
               fundo_canvas=None):
        """Pilula de vidro desenhada (antes: botao quadrado do Tk).
        Hover clareia, apertar escurece e encolhe o miolo.
        fundo_canvas: cor do degrade atras (cantos do canvas)."""
        altura = 32
        btn = tk.Canvas(self.r, width=largura, height=altura, bd=0,
                        bg=fundo_canvas or FUNDO,
                        highlightthickness=0, cursor="hand2")
        btn.place(x=x, y=y, width=largura, height=altura)
        estado = {"fundo": fundo, "texto": texto, "hover": False,
                  "apertado": False, "imgs": {}}

        def redesenhar():
            chave = (estado["fundo"], estado["texto"],
                     estado["hover"], estado["apertado"])
            if chave not in estado["imgs"]:
                estado["imgs"][chave] = _imagem_botao(
                    largura, altura, estado["fundo"],
                    estado["texto"], fg, estado["hover"],
                    estado["apertado"])
            btn.delete("all")
            btn.create_image(largura // 2, altura // 2,
                             image=estado["imgs"][chave])

        btn._redesenhar = redesenhar
        btn._estado_botao = estado
        btn.bind("<Enter>", lambda e: (estado.update(hover=True),
                                       redesenhar()))
        btn.bind("<Leave>", lambda e: (estado.update(
            hover=False, apertado=False), redesenhar()))
        btn.bind("<Button-1>", lambda e: (estado.update(
            apertado=True), redesenhar()))
        btn.bind("<ButtonRelease-1>", lambda e: (
            estado.update(apertado=False), redesenhar(),
            comando() if estado["hover"] else None))
        redesenhar()
        return btn

    def _arrastar_inicio(self, evento):
        self.r.focus_force()
        self._arrastando = evento.y < 124 and evento.x < 260
        self._dx = evento.x_root - self.r.winfo_x()
        self._dy = evento.y_root - self.r.winfo_y()

    def _arrastar(self, evento):
        if not self._arrastando:
            return
        self.r.geometry(f"+{evento.x_root - self._dx}"
                        f"+{evento.y_root - self._dy}")

    # ---------- campo: dica, anel de foco, texto de verdade ----------
    def _mostrar_dica(self):
        self._dica_ativa = True
        self.campo.config(fg="#8e8e93")
        self.campo.delete(0, "end")
        self.campo.insert(0, DICA)
        self.campo.icursor(0)

    def _campo_tecla(self, evento):
        # a dica fica ate a primeira tecla de verdade (focar nao
        # apaga: a pilula abre focada e a dica precisa aparecer)
        if not self._dica_ativa:
            return None
        if evento.keysym in ("BackSpace", "Delete", "Left",
                             "Right", "Home", "End"):
            return "break"
        if evento.char and evento.char.isprintable():
            self._campo_limpar()
        return None

    def _campo_texto(self):
        if self._dica_ativa:
            return ""
        return self.campo.get().strip()

    def _campo_limpar(self):
        self._dica_ativa = False
        self.campo.config(fg="#1d1d1f")
        self.campo.delete(0, "end")

    def _campo_foco(self, focado):
        self.canvas.itemconfig(
            self.campo_fundo,
            outline=AZUL if focado else "", width=2 if focado else 1)
        if not focado and not self._campo_texto():
            self._mostrar_dica()

    def _rolagem_passos(self, primeiro, ultimo):
        # thumb fino a direita do cartao, so quando ha o que rolar
        try:
            a, b = float(primeiro), float(ultimo)
        except Exception:
            return
        if b - a >= 0.999:
            self.canvas.coords(self._thumb, 0, 0, 0, 0)
            return
        y0 = 140 + a * 104
        y1 = max(y0 + 24, 140 + b * 104)
        pontos = [450, y0, 451, y0, 453, y0, 453, y0 + 2,
                  453, y1 - 2, 453, y1, 451, y1, 450, y1,
                  448, y1, 448, y1 - 2, 448, y0 + 2, 448, y0]
        self.canvas.coords(self._thumb, *pontos)

    def fechar(self):
        self.modo_voz = False
        self.parar.set()
        self.r.destroy()

    # ---------- vendo a tela: miniatura real, atualizada ----------
    def _miniatura_loop(self):
        caminho = os.path.join("/tmp", f"skydive-tela-{os.getpid()}.png")
        while True:
            try:
                subprocess.run(["scrot", "-z", "-o", caminho],
                               capture_output=True, timeout=5)
                from PIL import Image, ImageDraw, ImageTk
                img = Image.open(caminho).convert("RGB")
                # 144x90 = proporcao da tela, cantos arredondados
                # com fio de borda, igual ao lugar no fundo
                img = img.resize((144, 90), Image.LANCZOS)
                mascara = Image.new("L", (144, 90), 0)
                ImageDraw.Draw(mascara).rounded_rectangle(
                    [0, 0, 143, 89], radius=10, fill=255)
                saida = Image.new("RGBA", (144, 90), (0, 0, 0, 0))
                saida.paste(img, (0, 0), mascara)
                ImageDraw.Draw(saida, "RGBA").rounded_rectangle(
                    [0, 0, 143, 89], radius=10,
                    outline=(255, 255, 255, 64), width=1)
                foto = ImageTk.PhotoImage(saida)
                self.fila.put(("miniatura", foto))
            except Exception:
                pass
            time.sleep(1.6)

    # ---------- voz de verdade: fala, entende, executa, responde falando ----------
    def voz(self):
        """Liga/desliga o modo maos-livres: ouve, transcreve (nuvem
        gratis com troca de IA, ou Vosk local), executa e RESPONDE
        FALANDO, em conversa continua ate apertar Parar."""
        if getattr(self, "modo_voz", False):
            self.modo_voz = False
            self.parar.set()
            self._atualizar_botao_voz()
            self._estado("Vendo a tela · pronto")
            self._mostrar("Modo voz desligado.")
            return
        self.modo_voz = True
        self.parar.clear()
        self._atualizar_botao_voz()
        self._estado("Ouvindo você…")
        self._mostrar("Pode falar, Gustavo. Eu ouço, executo e "
                      "respondo falando. Aperta Parar pra sair.")
        threading.Thread(target=self._conversa_voz, daemon=True).start()

    def _conversa_voz(self):
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        import voz as modulo_voz
        cfg = {}
        try:
            import apps_v9
            cfg = apps_v9.muse_config()
        except Exception:
            pass
        while getattr(self, "modo_voz", False) and not self.parar.is_set():
            wav = os.path.join("/tmp", f"skydive-voz-{os.getpid()}.wav")
            if not modulo_voz.gravar(wav, segundos=7,
                                     parar=self.parar.is_set):
                self.fila.put(("mostrar",
                    "Não achei microfone neste computador. No UTM SE "
                    "o microfone do iPad pode não passar pra máquina; "
                    "se não passar, manda o pedido por texto aqui ou "
                    "por áudio no WhatsApp pro Muse."))
                self.modo_voz = False
                self.fila.put(("voz_desligada",))
                return
            texto, origem, avisos = modulo_voz.transcrever(
                wav, cfg, avisar=lambda a: self.fila.put(("acrescentar", a)))
            if not texto:
                continue
            pedido = modulo_voz.normalizar_comando(texto)
            self.fila.put(("acrescentar", f"Você falou: {texto}"))
            self.fila.put(("pedido_voz", pedido))
            # espera executar e responder falando antes de ouvir de novo
            while self.trabalhando and not self.parar.is_set():
                time.sleep(0.3)
            time.sleep(0.5)

    # ---------- execucao em thread, passos ao vivo ----------
    def executar(self, confirmar=False):
        if self.trabalhando:
            return
        pedido = self._campo_texto() or self.ultimo_pedido
        if not pedido:
            return
        self.ultimo_pedido = pedido
        self._mostrar_dica()
        self.parar.clear()
        self.trabalhando = True
        if self.btn_confirmar:
            self.btn_confirmar.destroy()
            self.btn_confirmar = None
        self._mostrar(f"Pedido: {pedido}")
        self._estado("Vendo a tela · trabalhando")
        threading.Thread(target=self._trabalhar,
                         args=(pedido, confirmar), daemon=True).start()

    # ---------- IA de verdade (nuvem configuravel) ----------
    def abrir_config_ia(self):
        try:
            import ias_nuvem
            ias_nuvem.abrir_configurar()
            self._mostrar(
                "Abri o Configurar Muse: pega uma chave grátis "
                "(botão Pegar chave grátis), cola no cartão do "
                "provedor e aperta Salvar fila de IAs. Depois volta "
                "aqui e pede de novo — sem reiniciar nada.")
        except Exception as e:
            self._mostrar(f"Não consegui abrir o Configurar Muse "
                          f"({type(e).__name__}: {e}).")

    def _atualizar_estado_ia(self):
        try:
            import ias_nuvem
            est = ias_nuvem.estado()
        except Exception:
            est = {"configurada": False, "provedores": []}
        if est["configurada"]:
            texto = "IA na nuvem: " + " → ".join(est["provedores"])
            cor = VERDE
        else:
            texto = "Sem IA configurada · ações locais ok"
            cor = LARANJA
        self.canvas.itemconfig(self.estado_ia, text=texto, fill=cor)
        if self.btn_config_ia is not None:
            estado_btn = self.btn_config_ia._estado_botao
            estado_btn["fundo"] = "#24374d" if est["configurada"] \
                else AZUL
            estado_btn["texto"] = "Configurar IA"
            self.btn_config_ia._redesenhar()
        return est

    def _trabalhar(self, pedido, confirmar):
        try:
            import agente

            def progresso(titulo, estado, resultado=""):
                self.fila.put(("passo", titulo, estado, resultado))

            # 1) acao local real (abre app, clica, cria, calcula...)
            resumo = agente.executar_skydive(
                pedido, progresso=progresso,
                parar=self.parar.is_set, confirmar=confirmar)
            # 2) fato local (hora/data/memoria), sem IA
            if resumo is None:
                resumo = agente.resposta_local(pedido)
            # 3) conversa/pensar: IA na nuvem configurada, ou aviso
            #    honesto do que falta. Nunca enlatado fingindo IA.
            #    (antes caia no apps_v9.muse_responder: import
            #    pesado no Core 2 Duo e, sem chave/sem internet,
            #    frase pronta de "modo offline" sem botao nenhum)
            if resumo is None:
                import ias_nuvem
                self.fila.put(("estado", "Perguntando pra IA…"))
                resposta, provedor, avisos, motivo = \
                    ias_nuvem.perguntar(
                        pedido,
                        avisar=lambda a: self.fila.put(
                            ("acrescentar", a)))
                if resposta:
                    prefixo = "\n".join(avisos + [""]) if avisos else ""
                    resumo = f"{prefixo}IA ({provedor}): {resposta}"
                elif motivo == "sem_chave":
                    resumo = ias_nuvem.MSG_SEM_CHAVE
                else:
                    detalhe = " ".join(avisos)
                    resumo = (f"{detalhe} {ias_nuvem.MSG_FALHOU}"
                              if detalhe else ias_nuvem.MSG_FALHOU)
            self.fila.put(("fim", resumo))
        except Exception as e:
            self.fila.put(("fim", f"Deu erro: {type(e).__name__}: {e}"))

    def _responder_falando(self, texto):
        try:
            sys.path.insert(0, os.path.join(PROJ, "apps"))
            import voz as modulo_voz
            modulo_voz.falar(texto)
        except Exception:
            pass

    def parar_agora(self):
        self.modo_voz = False
        self.parar.set()
        self._atualizar_botao_voz()
        self._estado("Parando…")
        self._mostrar("Parar apertado. Interrompo no próximo passo.")

    # ---------- UI ----------
    def _atualizar_botao_voz(self):
        estado = self.btn_voz._estado_botao
        estado["fundo"] = VERDE if self.modo_voz else "#24374d"
        self.btn_voz._redesenhar()

    def _estado(self, texto):
        self.canvas.itemconfig(self.estado, text=texto)
        if texto.startswith("Ouvindo"):
            cor, halo = VERDE, "#1d3a2a"
        elif "trabalhando" in texto:
            cor, halo = AZUL, "#1c3350"
        elif texto.startswith("Parando"):
            cor, halo = LARANJA, "#3d2c17"
        else:
            cor, halo = VERDE, "#1d3a2a"
        self.canvas.itemconfig(self._ponto, fill=cor)
        self.canvas.itemconfig(self._halo, fill=halo)

    def _mostrar(self, texto):
        self.passos.config(state="normal")
        self.passos.delete("1.0", "end")
        self.passos.insert("end", texto)
        self.passos.config(state="disabled")

    def _acrescentar(self, texto):
        self.passos.config(state="normal")
        self.passos.insert("end", "\n" + texto)
        self.passos.see("end")
        self.passos.config(state="disabled")

    def _drenar_fila(self):
        try:
            while True:
                item = self.fila.get_nowait()
                tipo = item[0]
                if tipo == "miniatura":
                    self._miniatura = item[1]
                    self.canvas.itemconfig(self.mini_id,
                                           image=self._miniatura)
                elif tipo == "passo":
                    _, titulo, estado, resultado = item
                    marca = {"fazendo": "Fazendo:", "feito": "Pronto:",
                             "esperando": "Pausa:",
                             "parado": "Parado:",
                             "erro": "Erro:"}.get(estado, "")
                    self._acrescentar(f"{marca} {titulo}"
                                      + (f" — {resultado}"
                                         if resultado else ""))
                    if estado == "esperando" and not self.btn_confirmar:
                        self.btn_confirmar = self._botao(
                            128, 320, 220, "Confirmar e fazer",
                            VERDE, "#ffffff",
                            lambda: self.executar(confirmar=True))
                elif tipo == "mostrar":
                    self._mostrar(item[1])
                elif tipo == "estado":
                    self._estado(item[1])
                elif tipo == "voz_desligada":
                    self._atualizar_botao_voz()
                    self._estado("Vendo a tela · pronto")
                elif tipo == "pedido_voz":
                    self._campo_limpar()
                    self.campo.insert(0, item[1])
                    self.executar()
                elif tipo == "fim":
                    self.trabalhando = False
                    # chave pode ter sido salva com a pilula aberta
                    self._atualizar_estado_ia()
                    self._estado("Ouvindo você…" if getattr(
                        self, "modo_voz", False)
                        else "Vendo a tela · pronto")
                    self._acrescentar(item[1])
                    # le do comeco (Pedido -> resposta): rolado pro
                    # fim, a primeira linha do aviso cortava
                    self.passos.see("1.0")
                    self.campo.focus_set()
                    if getattr(self, "modo_voz", False):
                        threading.Thread(target=self._responder_falando,
                                         args=(item[1],),
                                         daemon=True).start()
                elif tipo == "acrescentar":
                    self._acrescentar(item[1])
        except queue.Empty:
            pass
        self.r.after(60, self._drenar_fila)


if __name__ == "__main__":
    Skydive(" ".join(sys.argv[1:])).r.mainloop()
