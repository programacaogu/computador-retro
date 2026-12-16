#!/usr/bin/env python3
"""Calculadora estilo macOS atual, original: botoes redondos,
operadores laranja, visor com a expressao, historico ao lado
(clique num resultado pra reusar, da pra limpar). Teclado funciona."""
import json, os, tkinter as tk

HISTORICO = os.path.expanduser(
    "~/.config/computador-retro/calculadora-historico.json")

BG = "#1c1c1e"; DISPLAY = "#ffffff"; SUB = "#8e8e93"
NUM = "#333336"; NUM_TXT = "#ffffff"; FUNC = "#a5a5a5"; FUNC_TXT = "#000000"
OP = "#ff9f0a"; OP_TXT = "#ffffff"

class Calculadora(tk.Tk):
    def __init__(self):
        super().__init__(className="liquid-calculadora")
        self.title("Calculadora")
        self.configure(bg=BG)
        self.geometry("332x585+470+90")
        # redimensionavel para o XFWM mostrar o botao verde do semaforo
        # (e pro historico caber ao lado quando aberto)
        self.resizable(True, True)
        self.minsize(332, 585); self.maxsize(960, 820)
        self.historico = self._ler_historico()
        self.historico_aberto = False
        self.valor = "0"; self.acumulado = None; self.operador = None
        self.esperando = False; self.expressao = ""
        corpo = tk.Frame(self, bg=BG); corpo.pack(fill="both", expand=True)
        esquerda = tk.Frame(corpo, bg=BG); esquerda.pack(side="left")
        topo = tk.Frame(esquerda, bg=BG); topo.pack(fill="x", padx=20, pady=(14, 0))
        relogio_btn = tk.Label(topo, text="🕘", bg="#2c2c2e", fg=DISPLAY,
                               font=("Noto Sans", 15), cursor="hand2",
                               padx=10, pady=4)
        relogio_btn.pack(side="left")
        relogio_btn.bind("<Button-1>", lambda e: self.alternar_historico())
        tk.Label(topo, text="Histórico", bg=BG, fg=SUB,
                 font=("Noto Sans", 12)).pack(side="left", padx=8)
        self.painel = tk.Frame(corpo, bg="#242426", width=240)
        self.painel.pack_propagate(False)
        cab = tk.Frame(self.painel, bg="#242426"); cab.pack(fill="x", padx=16, pady=14)
        tk.Label(cab, text="Histórico", bg="#242426", fg=DISPLAY,
                 font=("Noto Sans", 16, "bold")).pack(side="left")
        limpar = tk.Label(cab, text="Limpar", bg="#242426", fg=OP,
                          font=("Noto Sans", 12), cursor="hand2")
        limpar.pack(side="right")
        limpar.bind("<Button-1>", lambda e: self.limpar_historico())
        self.lista_hist = tk.Frame(self.painel, bg="#242426")
        self.lista_hist.pack(fill="both", expand=True, padx=8)
        self.visor_sub = tk.Label(esquerda, text="", bg=BG, fg=SUB,
                                  font=("Noto Sans", 15), anchor="e")
        self.visor_sub.pack(fill="x", padx=28, pady=(10, 0))
        self.visor = tk.Label(esquerda, text="0", bg=BG, fg=DISPLAY,
                              font=("Noto Sans", 50), anchor="e")
        self.visor.pack(fill="x", padx=28, pady=(0, 8))
        grade = tk.Frame(esquerda, bg=BG); grade.pack(padx=18, pady=6)
        botoes = [
            [("AC", "func"), ("±", "func"), ("%", "func"), ("÷", "op")],
            [("7", "num"), ("8", "num"), ("9", "num"), ("×", "op")],
            [("4", "num"), ("5", "num"), ("6", "num"), ("−", "op")],
            [("1", "num"), ("2", "num"), ("3", "num"), ("+", "op")],
            [("0", "zero"), (",", "num"), ("=", "op")],
        ]
        for r, linha in enumerate(botoes):
            c = 0
            for texto, tipo in linha:
                largura = 142 if tipo == "zero" else 65
                canvas = tk.Canvas(grade, width=largura, height=54, bg=BG,
                                   highlightthickness=0, cursor="hand2")
                cor = {"num": NUM, "zero": NUM, "func": FUNC, "op": OP}[tipo]
                cor_txt = {"num": NUM_TXT, "zero": NUM_TXT,
                           "func": FUNC_TXT, "op": OP_TXT}[tipo]
                canvas.create_oval(2, 4, largura - 2, 54, fill="#101012", outline="")
                canvas.create_oval(2, 2, largura - 2, 52, fill=cor, outline="")
                canvas.create_oval(10, 5, largura - 22, 20, fill=cor,
                                   outline="")  # brilho de vidro
                if tipo == "zero":
                    canvas.create_rectangle(36, 2, largura - 36, 52, fill=cor, outline="")
                    canvas.create_text(36, 27, text=texto, fill=cor_txt,
                                       font=("Noto Sans", 26))
                else:
                    canvas.create_text(largura // 2, 27, text=texto, fill=cor_txt,
                                       font=("Noto Sans", 26))
                canvas.grid(row=r, column=c, columnspan=2 if tipo == "zero" else 1,
                            padx=6, pady=6)
                canvas.bind("<Button-1>", lambda e, t=texto: self.tecla(t))
                c += 2 if tipo == "zero" else 1
        self.bind("<Key>", self.teclado)

    def _ler_historico(self):
        try:
            with open(HISTORICO, encoding="utf-8") as f:
                dados = json.load(f)
            return dados if isinstance(dados, list) else []
        except Exception:
            return []

    def _salvar_historico(self):
        try:
            os.makedirs(os.path.dirname(HISTORICO), exist_ok=True)
            with open(HISTORICO, "w", encoding="utf-8") as f:
                json.dump(self.historico[:50], f, ensure_ascii=False)
        except Exception:
            pass

    def alternar_historico(self):
        self.historico_aberto = not self.historico_aberto
        if self.historico_aberto:
            self.painel.pack(side="left", fill="y")
            self.geometry(f"{self.winfo_width() + 240}x{self.winfo_height()}")
            self.desenhar_historico()
        else:
            self.painel.pack_forget()
            self.geometry(f"{max(332, self.winfo_width() - 240)}x{self.winfo_height()}")

    def desenhar_historico(self):
        for w in self.lista_hist.winfo_children():
            w.destroy()
        if not self.historico:
            tk.Label(self.lista_hist, text="Nenhuma conta ainda.",
                     bg="#242426", fg=SUB, font=("Noto Sans", 12)).pack(pady=20)
        for item in self.historico[:30]:
            linha = tk.Frame(self.lista_hist, bg="#242426", cursor="hand2")
            linha.pack(fill="x", padx=8, pady=3)
            tk.Label(linha, text=item.get("expressao", ""), bg="#242426",
                     fg=SUB, font=("Noto Sans", 12), anchor="e").pack(fill="x")
            tk.Label(linha, text=item.get("resultado", ""), bg="#242426",
                     fg=DISPLAY, font=("Noto Sans", 20, "bold"),
                     anchor="e").pack(fill="x")
            for w in (linha,) + tuple(linha.winfo_children()):
                w.bind("<Button-1>", lambda e, i=item: self.reusar(i))

    def reusar(self, item):
        self.valor = str(item.get("valor", "0"))
        self.acumulado = None; self.operador = None
        self.expressao = item.get("expressao", "")
        self.esperando = True; self.mostrar()

    def limpar_historico(self):
        self.historico = []; self._salvar_historico()
        self.desenhar_historico()

    def registrar(self, expressao, resultado):
        self.historico.insert(0, {
            "expressao": expressao,
            "resultado": resultado.replace(".", ","),
            "valor": resultado})
        self.historico = self.historico[:50]
        self._salvar_historico()
        if self.historico_aberto:
            self.desenhar_historico()

    def mostrar(self):
        texto = self.valor.replace(".", ",")
        self.visor.config(text=texto)
        self.visor.config(font=("Noto Sans", 50 if len(texto) <= 8 else 38))
        self.visor_sub.config(text=self.expressao)

    def numero(self):
        try: return float(self.valor)
        except ValueError: return 0.0

    def formatar(self, n):
        if n == int(n) and abs(n) < 1e15:
            return str(int(n))
        return ("%.10f" % n).rstrip("0").rstrip(".")

    def calcular(self, a, b, op):
        if op == "+": return a + b
        if op == "−": return a - b
        if op == "×": return a * b
        if op == "÷":
            if b == 0: raise ZeroDivisionError
            return a / b
        return b

    def tecla(self, t):
        if t.isdigit():
            if self.esperando or self.valor == "0":
                self.valor = t; self.esperando = False
            elif len(self.valor) < 12:
                self.valor += t
        elif t == ",":
            if self.esperando:
                self.valor = "0."; self.esperando = False
            elif "." not in self.valor:
                self.valor += "."
        elif t == "AC":
            self.valor = "0"; self.acumulado = None
            self.operador = None; self.expressao = ""; self.esperando = False
        elif t == "±":
            self.valor = self.formatar(-self.numero())
        elif t == "%":
            self.valor = self.formatar(self.numero() / 100.0)
        elif t in "+−×÷":
            atual = self.numero()
            if self.acumulado is not None and self.operador and not self.esperando:
                try:
                    atual = self.calcular(self.acumulado, atual, self.operador)
                except ZeroDivisionError:
                    self.valor = "Erro"; self.expressao = "Não dá para dividir por zero"
                    self.acumulado = None; self.operador = None; self.mostrar(); return
                self.valor = self.formatar(atual)
            self.acumulado = atual; self.operador = t; self.esperando = True
            self.expressao = f"{self.formatar(atual).replace('.', ',')} {t}"
        elif t == "=":
            if self.acumulado is not None and self.operador:
                atual = self.numero()
                try:
                    resultado = self.calcular(self.acumulado, atual, self.operador)
                except ZeroDivisionError:
                    self.valor = "Erro"; self.expressao = "Não dá para dividir por zero"
                    self.acumulado = None; self.operador = None; self.mostrar(); return
                self.expressao = (f"{self.formatar(self.acumulado).replace('.', ',')} "
                                  f"{self.operador} {self.formatar(atual).replace('.', ',')} =")
                self.valor = self.formatar(resultado)
                self.registrar(self.expressao, self.valor)
                self.acumulado = None; self.operador = None; self.esperando = True
        self.mostrar()

    def teclado(self, evento):
        mapa = {"Return": "=", "equal": "=", "plus": "+", "minus": "−",
                "asterisk": "×", "slash": "÷", "Escape": "AC",
                "period": ",", "comma": ",", "percent": "%"}
        if evento.keysym in ("h", "H"):
            self.alternar_historico()
        elif evento.char.isdigit():
            self.tecla(evento.char)
        elif evento.keysym in mapa:
            self.tecla(mapa[evento.keysym])
        elif evento.keysym == "BackSpace":
            self.valor = self.valor[:-1] or "0"; self.mostrar()

if __name__ == "__main__":
    Calculadora().mainloop()
