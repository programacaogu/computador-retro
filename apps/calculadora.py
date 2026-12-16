#!/usr/bin/env python3
"""Calculadora estilo macOS atual, original: botoes redondos,
operadores laranja, visor com a expressao, historico ao lado
(clique num resultado pra reusar, da pra limpar). Teclado funciona."""
import json, os, sys, tkinter as tk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from macbook import tema_tk, semaforo
except Exception:
    tema_tk=lambda r: r
    semaforo=None

HISTORICO = os.path.expanduser(
    "~/.config/computador-retro/calculadora-historico.json")

BG = "#1c1c1e"; DISPLAY = "#ffffff"; SUB = "#8e8e93"
NUM = "#333336"; NUM_TXT = "#ffffff"; FUNC = "#a5a5a5"; FUNC_TXT = "#000000"
OP = "#ff9f0a"; OP_TXT = "#ffffff"

class Calculadora(tk.Tk):
    def __init__(self):
        super().__init__(className="liquid-calculadora")
        try: tema_tk(self)
        except Exception: pass
        self.title("Calculadora")
        self.configure(bg=BG)
        self.geometry("332x600+470+90")
        # redimensionavel para o XFWM mostrar o botao verde do semaforo
        # (e pro historico caber ao lado quando aberto)
        self.resizable(True, True)
        self.minsize(332, 600); self.maxsize(960, 820)
        self.historico = self._ler_historico()
        self.historico_aberto = False
        self.valor = "0"; self.acumulado = None; self.operador = None
        self.esperando = False; self.expressao = ""
        # Última conta fechada com "=", pra repetir ao apertar "="
        # de novo, igual à Calculadora do macOS (5 + 3 = = -> 11).
        self.ultima = None
        corpo = tk.Frame(self, bg=BG); corpo.pack(fill="both", expand=True)
        esquerda = tk.Frame(corpo, bg=BG); esquerda.pack(side="left")
        topo = tk.Frame(esquerda, bg=BG); topo.pack(fill="x", padx=20, pady=(14, 0))
        # Semáforo MacBook no topo da janela (fechar/minimizar/zoom),
        # igual ao das outras janelas do sistema.
        self._zoom = False
        if semaforo is not None:
            semaforo(topo, BG, ao_fechar=self.destroy,
                     ao_minimizar=self.iconify,
                     ao_maximizar=self.alternar_zoom).pack(side="left",
                                                           padx=(0, 10))
        relogio_btn = tk.Label(topo, text="Histórico", bg="#2c2c2e", fg=DISPLAY,
                               font=("Noto Sans", 15), cursor="hand2",
                               padx=10, pady=4)
        relogio_btn.pack(side="left")
        relogio_btn.bind("<Button-1>", lambda e: self.alternar_historico())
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
        self.botoes = {}
        for r, linha in enumerate(botoes):
            c = 0
            for texto, tipo in linha:
                # Circulos de verdade (58 px), como no macOS; o zero e
                # uma pilula com a mesma altura dos circulos.
                largura = 134 if tipo == "zero" else 62
                canvas = tk.Canvas(grade, width=largura, height=62, bg=BG,
                                   highlightthickness=0, cursor="hand2")
                self.botoes[texto] = (canvas, tipo)
                self.desenhar_botao(texto)
                canvas.grid(row=r, column=c, columnspan=2 if tipo == "zero" else 1,
                            padx=5, pady=5)
                canvas.bind("<Button-1>",
                            lambda e, t=texto: self.pressionar(t))
                c += 2 if tipo == "zero" else 1
        self.bind("<Key>", self.teclado)

    def desenhar_botao(self, texto, pressionado=False):
        canvas, tipo = self.botoes[texto]
        largura = 134 if tipo == "zero" else 62
        # Operador ativo inverte (fundo branco, simbolo laranja),
        # igual a Calculadora do macOS.
        ativo = tipo == "op" and self.operador == texto and self.esperando
        if ativo:
            cor, cor_txt, borda = "#ffffff", OP, "#e8e8e8"
        elif pressionado:
            cor = {"num": "#5a5a5e", "zero": "#5a5a5e",
                   "func": "#d6d6d6", "op": "#ffb340"}[tipo]
            cor_txt = {"num": NUM_TXT, "zero": NUM_TXT,
                       "func": FUNC_TXT, "op": OP_TXT}[tipo]
            borda = cor
        else:
            cor = {"num": NUM, "zero": NUM, "func": FUNC, "op": OP}[tipo]
            cor_txt = {"num": NUM_TXT, "zero": NUM_TXT,
                       "func": FUNC_TXT, "op": OP_TXT}[tipo]
            borda = {"num": "#45454a", "zero": "#45454a",
                     "func": "#c2c2c2", "op": "#ffb65c"}[tipo]
        rotulo = texto
        if texto == "AC" and (self.valor != "0" or self.expressao):
            rotulo = "C"  # com algo digitado, limpa so a entrada
        canvas.delete("all")
        canvas.create_oval(2, 4, 60, 62, fill="#101012", outline="")
        if tipo == "zero":
            canvas.create_oval(largura - 60, 4, largura - 2, 62,
                               fill="#101012", outline="")
            canvas.create_rectangle(31, 4, largura - 31, 62,
                                    fill="#101012", outline="")
            canvas.create_oval(2, 2, 60, 60, fill=cor, outline=borda)
            canvas.create_oval(largura - 60, 2, largura - 2, 60,
                               fill=cor, outline=borda)
            canvas.create_rectangle(31, 2, largura - 31, 60,
                                    fill=cor, outline="")
            canvas.create_line(31, 2, largura - 31, 2, fill=borda)
            canvas.create_line(31, 60, largura - 31, 60, fill=borda)
            canvas.create_text(31, 31, text=rotulo, fill=cor_txt,
                               font=("Noto Sans", 25))
        else:
            canvas.create_oval(2, 2, 60, 60, fill=cor, outline=borda)
            # Fio de luz no topo do vidro, discreto.
            canvas.create_arc(6, 5, 56, 55, start=35, extent=110,
                              style="arc", outline=borda, width=1)
            fonte = 21 if len(rotulo) > 1 else 25
            canvas.create_text(31, 31, text=rotulo, fill=cor_txt,
                               font=("Noto Sans", fonte))

    def pressionar(self, texto):
        self.desenhar_botao(texto, pressionado=True)
        rotulo = texto
        if texto == "AC" and (self.valor != "0" or self.expressao):
            rotulo = "C"
        self.tecla(rotulo)
        self.after(120, lambda: self.desenhar_botao(texto))

    def alternar_zoom(self):
        """Botão verde do semáforo: alterna tamanho normal/ampliado."""
        self._zoom = not self._zoom
        largura = 572 if self.historico_aberto else 332
        if self._zoom:
            self.geometry(f"{largura + 120}x700")
        else:
            self.geometry(f"{largura}x600")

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
        self.acumulado = None; self.operador = None; self.ultima = None
        self.expressao = item.get("expressao", "")
        self.esperando = True; self.mostrar()

    def limpar_historico(self):
        self.historico = []; self._salvar_historico()
        self.desenhar_historico()

    def registrar(self, expressao, resultado):
        self.historico.insert(0, {
            "expressao": expressao,
            "resultado": self.agrupar(resultado),
            "valor": resultado})
        self.historico = self.historico[:50]
        self._salvar_historico()
        if self.historico_aberto:
            self.desenhar_historico()

    def agrupar(self, texto):
        """Exibição pt-BR igual à Calculadora do macOS: milhares
        agrupados com ponto e decimal com vírgula (1.234.567,89).
        Só muda o que aparece no visor; o valor interno continua
        com ponto decimal para o cálculo."""
        texto = str(texto)
        if texto in ("Erro", "-", ""):
            return texto
        sinal = ""
        if texto.startswith("-"):
            sinal, texto = "-", texto[1:]
        inteiro, sep, decimal = texto.partition(".")
        if inteiro.isdigit() and len(inteiro) > 3:
            grupos = []
            while inteiro:
                grupos.append(inteiro[-3:])
                inteiro = inteiro[:-3]
            inteiro = ".".join(reversed(grupos))
        return sinal + inteiro + ("," + decimal if sep else "")

    def mostrar(self):
        texto = self.agrupar(self.valor)
        self.visor.config(text=texto)
        tamanho = 50 if len(texto) <= 8 else 38 if len(texto) <= 11 else 30
        self.visor.config(font=("Noto Sans", tamanho))
        # Enquanto digita o segundo número, o visor de cima mostra a
        # conta inteira (250 + 10), igual à Calculadora do macOS;
        # antes ficava só "250 +" até apertar "=".
        if (self.operador and self.acumulado is not None
                and not self.esperando):
            sub = (f"{self.agrupar(self.formatar(self.acumulado))} "
                   f"{self.operador} {texto}")
        else:
            sub = self.expressao
        self.visor_sub.config(text=sub)
        for t in ("AC", "+", "−", "×", "÷"):
            if t in self.botoes:
                self.desenhar_botao(t)

    def numero(self):
        try: return float(self.valor)
        except ValueError: return 0.0

    def formatar(self, n):
        if n == int(n) and abs(n) < 1e15:
            return str(int(n))
        # %.10g arredonda o ruído de ponto flutuante (1234567.89 nao
        # vira 1234567.8899999999 no visor, igual a Calculadora do
        # macOS mostra so as casas que importam).
        return "%.10g" % n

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
        elif t == "C":
            self.valor = "0"; self.esperando = False
        elif t == "AC":
            self.valor = "0"; self.acumulado = None
            self.operador = None; self.expressao = ""; self.esperando = False
            self.ultima = None
        elif t == "±":
            self.valor = self.formatar(-self.numero())
        elif t == "%":
            # % igual à Calculadora do macOS: com + ou − pendente, é
            # porcentagem do valor base (250 + 10% mostra 25 e o "="
            # fecha 275); sozinho ou com ×/÷, é só dividir por 100.
            if (self.operador in ("+", "−")
                    and self.acumulado is not None
                    and not self.esperando):
                self.valor = self.formatar(
                    self.acumulado * self.numero() / 100.0)
            else:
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
            self.expressao = f"{self.agrupar(self.formatar(atual))} {t}"
        elif t == "=":
            if self.acumulado is not None and self.operador:
                base, op, atual = self.acumulado, self.operador, self.numero()
            elif self.ultima is not None:
                # "=" de novo repete a última operação sobre o
                # resultado, igual à Calculadora do macOS:
                # 125 + 375 = 500, "=" de novo -> 875, e assim por diante.
                op, atual = self.ultima
                base = self.numero()
            else:
                base = op = atual = None
            if op is not None:
                try:
                    resultado = self.calcular(base, atual, op)
                except ZeroDivisionError:
                    self.valor = "Erro"; self.expressao = "Não dá para dividir por zero"
                    self.acumulado = None; self.operador = None
                    self.ultima = None; self.mostrar(); return
                self.expressao = (f"{self.agrupar(self.formatar(base))} "
                                  f"{op} {self.agrupar(self.formatar(atual))} =")
                self.valor = self.formatar(resultado)
                self.registrar(self.expressao, self.valor)
                self.ultima = (op, atual)
                self.acumulado = None; self.operador = None; self.esperando = True
        self.mostrar()

    def teclado(self, evento):
        mapa = {"Return": "=", "equal": "=", "plus": "+", "minus": "−",
                "asterisk": "×", "slash": "÷", "Escape": "AC",
                "period": ",", "comma": ",", "percent": "%"}
        if evento.keysym in ("h", "H"):
            self.alternar_historico()
        elif evento.char.isdigit():
            # Pelo teclado o botão acende igual ao clique, como na
            # Calculadora do MacBook (antes só o visor mudava).
            self.pressionar(evento.char)
        elif evento.keysym in mapa:
            self.pressionar(mapa[evento.keysym])
        elif evento.keysym in ("BackSpace", "Delete"):
            if not self.esperando:
                self.valor = self.valor[:-1]
                if self.valor in ("", "-"):
                    self.valor = "0"
                self.mostrar()

if __name__ == "__main__":
    Calculadora().mainloop()
