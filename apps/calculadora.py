#!/usr/bin/env python3
"""Calculadora estilo Apple (macOS/iOS), original: botoes redondos,
operadores laranja, visor limpo. Aritmetica completa e segura."""
import tkinter as tk

BG = "#1c1c1e"; DISPLAY = "#ffffff"; SUB = "#8e8e93"
NUM = "#333336"; NUM_TXT = "#ffffff"; FUNC = "#a5a5a5"; FUNC_TXT = "#000000"
OP = "#ff9f0a"; OP_TXT = "#ffffff"

class Calculadora(tk.Tk):
    def __init__(self):
        super().__init__(className="liquid-calculadora")
        self.title("Calculadora")
        self.configure(bg=BG)
        self.geometry("332x512+470+120")
        # redimensionavel para o XFWM mostrar o botao verde do semaforo
        self.resizable(True, True)
        self.minsize(332, 512); self.maxsize(460, 680)
        self.valor = "0"; self.acumulado = None; self.operador = None
        self.esperando = False; self.expressao = ""
        self.visor_sub = tk.Label(self, text="", bg=BG, fg=SUB,
                                  font=("Noto Sans", 15), anchor="e")
        self.visor_sub.pack(fill="x", padx=28, pady=(22, 0))
        self.visor = tk.Label(self, text="0", bg=BG, fg=DISPLAY,
                              font=("Noto Sans", 50), anchor="e")
        self.visor.pack(fill="x", padx=28, pady=(0, 8))
        grade = tk.Frame(self, bg=BG); grade.pack(padx=18, pady=6)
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
                self.acumulado = None; self.operador = None; self.esperando = True
        self.mostrar()

    def teclado(self, evento):
        mapa = {"Return": "=", "equal": "=", "plus": "+", "minus": "−",
                "asterisk": "×", "slash": "÷", "Escape": "AC",
                "period": ",", "comma": ",", "percent": "%"}
        if evento.char.isdigit():
            self.tecla(evento.char)
        elif evento.keysym in mapa:
            self.tecla(mapa[evento.keysym])
        elif evento.keysym == "BackSpace":
            self.valor = self.valor[:-1] or "0"; self.mostrar()

if __name__ == "__main__":
    Calculadora().mainloop()
