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
VIDRO = "#1a2a3d"
TEXTO = "#f5f7fa"
SUAVE = "#a9b8c8"
AZUL = "#0a84ff"
VERDE = "#30d158"
VERMELHO = "#ff453a"


def arredondado(canvas, x0, y0, x1, y1, raio, **kw):
    pontos = [x0 + raio, y0, x1 - raio, y0, x1, y0, x1, y0 + raio,
              x1, y1 - raio, x1, y1, x1 - raio, y1, x0 + raio, y1,
              x0, y1, x0, y1 - raio, x0, y0 + raio, x0, y0]
    return canvas.create_polygon(pontos, smooth=True, **kw)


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
        self.fila = queue.Queue()
        self.parar = threading.Event()
        self.trabalhando = False
        self.ultimo_pedido = ""
        self._miniatura = None

        c = tk.Canvas(self.r, width=largura, height=altura,
                      bg="#000000", highlightthickness=0)
        c.pack(fill="both", expand=True)
        self.canvas = c
        arredondado(c, 2, 2, largura - 2, altura - 2, 34,
                    fill=FUNDO, outline="#3a5068", width=1)

        # cabecalho: ponto verde + nome + estado + miniatura da tela
        c.create_oval(24, 24, 36, 36, fill=VERDE, outline="")
        c.create_text(46, 30, text="Skydive", anchor="w", fill=TEXTO,
                      font=("Noto Sans", 17, "bold"))
        self.estado = c.create_text(46, 54, anchor="w", fill=SUAVE,
                                    font=("Noto Sans", 11),
                                    text="Vendo a tela · pronto")
        self.mini_id = c.create_image(largura - 24, 18, anchor="ne")
        c.create_text(largura - 24, 112, anchor="ne", fill=SUAVE,
                      font=("Noto Sans", 9), text="sua tela ao vivo")

        # passos ao vivo (streaming, sem travar a pilula)
        self.passos = tk.Text(self.r, bg=VIDRO, fg=TEXTO, bd=0,
                              font=("Noto Sans", 11), wrap="word",
                              highlightthickness=0, padx=12, pady=8)
        self.passos.place(x=20, y=128, width=largura - 40, height=128)
        self.passos.insert("end",
                           "Aperta Voz e só fala: eu entendo, executo e respondo falando. Ou digita. Ex.: "
                           "tela. Ex.: abre a calculadora e calcula "
                           "250 + 10%")
        self.passos.config(state="disabled")

        # campo de texto em pilula
        self.campo_fundo = arredondado(c, 20, 268, largura - 20, 312, 22,
                                       fill="#ffffff", outline="")
        self.campo = tk.Entry(self.r, font=("Noto Sans", 13), bd=0,
                              bg="#ffffff", fg="#1d1d1f",
                              insertbackground="#1d1d1f",
                              highlightthickness=0)
        self.campo.place(x=38, y=279, width=largura - 76, height=22)
        self.campo.bind("<Return>", lambda e: self.executar())
        # janela flutuante sem moldura: clique precisa forcar o foco
        # do teclado nela, senao digitar nao entra no campo
        self.campo.bind("<Button-1>",
                        lambda e: (self.r.focus_force(),
                                   self.campo.focus_force()))
        c.bind("<Button-1>", lambda e: self.r.focus_force(), add="+")
        if comando_inicial:
            self.campo.insert(0, comando_inicial)

        # botoes redondinhos, sem emoji, sem reflexo retro
        self._botao(20, 322, 96, "Voz", VIDRO, TEXTO, self.voz)
        self.btn_executar = self._botao(128, 322, 220, "Executar",
                                        AZUL, "white", self.executar)
        self.btn_parar = self._botao(360, 322, 100, "Parar",
                                     VERMELHO, "white", self.parar_agora)
        self.btn_confirmar = None

        # arrastar a pilula pelo cabecalho
        c.bind("<Button-1>", self._arrastar_inicio)
        c.bind("<B1-Motion>", self._arrastar)

        self.r.after(300, lambda: (self.r.focus_force(),
                                   self.campo.focus_force()))
        threading.Thread(target=self._miniatura_loop, daemon=True).start()
        self.r.after(60, self._drenar_fila)
        if comando_inicial:
            self.r.after(700, self.executar)

    def _botao(self, x, y, largura, texto, fundo, fg, comando):
        btn = tk.Button(self.r, text=texto, command=comando, bd=0,
                        bg=fundo, fg=fg, activebackground=fundo,
                        activeforeground=fg, relief="flat",
                        font=("Noto Sans", 12, "bold"), cursor="hand2",
                        highlightthickness=0)
        btn.place(x=x, y=y, width=largura, height=30)
        return btn

    def _arrastar_inicio(self, evento):
        self._dx = evento.x_root - self.r.winfo_x()
        self._dy = evento.y_root - self.r.winfo_y()

    def _arrastar(self, evento):
        self.r.geometry(f"+{evento.x_root - self._dx}"
                        f"+{evento.y_root - self._dy}")

    # ---------- vendo a tela: miniatura real, atualizada ----------
    def _miniatura_loop(self):
        caminho = os.path.join("/tmp", f"skydive-tela-{os.getpid()}.png")
        while True:
            try:
                subprocess.run(["scrot", "-z", "-o", caminho],
                               capture_output=True, timeout=5)
                from PIL import Image, ImageTk
                img = Image.open(caminho).convert("RGB")
                img.thumbnail((150, 88))
                foto = ImageTk.PhotoImage(img)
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
            self._estado("Vendo a tela · pronto")
            self._mostrar("Modo voz desligado.")
            return
        self.modo_voz = True
        self.parar.clear()
        self._estado("Ouvindo voce...")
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
        pedido = self.campo.get().strip() or self.ultimo_pedido
        if not pedido:
            return
        self.ultimo_pedido = pedido
        self.campo.delete(0, "end")
        self.parar.clear()
        self.trabalhando = True
        if self.btn_confirmar:
            self.btn_confirmar.destroy()
            self.btn_confirmar = None
        self._mostrar(f"Pedido: {pedido}")
        self._estado("Vendo a tela · trabalhando")
        threading.Thread(target=self._trabalhar,
                         args=(pedido, confirmar), daemon=True).start()

    def _trabalhar(self, pedido, confirmar):
        try:
            import agente

            def progresso(titulo, estado, resultado=""):
                self.fila.put(("passo", titulo, estado, resultado))

            resumo = agente.executar_skydive(
                pedido, progresso=progresso,
                parar=self.parar.is_set, confirmar=confirmar)
            if resumo is None:
                # conversa normal: agente otimizado (cache, sem travar)
                sys.path.insert(0, os.path.join(PROJ, "apps"))
                import apps_v9
                resumo = apps_v9.muse_responder(pedido)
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
        self._estado("Parando...")
        self._mostrar("Parar apertado. Interrompo no proximo passo.")

    # ---------- UI ----------
    def _estado(self, texto):
        self.canvas.itemconfig(self.estado, text=texto)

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
                            128, 322, 220, "Confirmar e fazer",
                            VERDE, "white",
                            lambda: self.executar(confirmar=True))
                elif tipo == "mostrar":
                    self._mostrar(item[1])
                elif tipo == "pedido_voz":
                    self.campo.delete(0, "end")
                    self.campo.insert(0, item[1])
                    self.executar()
                elif tipo == "fim":
                    self.trabalhando = False
                    self._estado("Ouvindo voce..." if getattr(
                        self, "modo_voz", False)
                        else "Vendo a tela · pronto")
                    self._acrescentar(item[1])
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
