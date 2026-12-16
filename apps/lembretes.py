#!/usr/bin/env python3
"""Lembretes estilo macOS: sidebar de listas (Hoje, Todos, Lembretes,
Compras, Trabalho), circulo pra concluir, contadores, campo de novo
lembrete no rodape, limpar concluidos. O lembretes.json antigo (lista
de textos) continua valendo: vira itens da lista Lembretes."""
import datetime, json, os, sys, tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liquid import BotaoIconeVidro, BotaoPilula, LinhaLateral

ARQUIVO = os.path.expanduser("~/.config/computador-retro/lembretes.json")
LISTAS = [("Hoje", "📅", "#0a84ff"), ("Todos", "🗂", "#5e5ce6"),
          ("Lembretes", "📋", "#ff9500"), ("Compras", "🛒", "#30d158"),
          ("Trabalho", "💼", "#bf5af2")]


def carregar():
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            dados = json.load(f)
    except Exception:
        return []
    itens = []
    for item in dados if isinstance(dados, list) else []:
        if isinstance(item, str):  # formato antigo
            itens.append({"texto": item, "feito": False,
                          "lista": "Lembretes",
                          "data": datetime.datetime.now().isoformat(
                              timespec="seconds")})
        elif isinstance(item, dict) and item.get("texto"):
            itens.append({"texto": item["texto"],
                          "feito": bool(item.get("feito")),
                          "lista": item.get("lista", "Lembretes"),
                          "data": item.get("data", "")})
    return itens


def salvar(itens):
    os.makedirs(os.path.dirname(ARQUIVO), exist_ok=True)
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)


def main():
    itens = carregar()
    estado = {"lista": "Hoje"}
    janela = tk.Tk(className="liquid-lembretes")
    janela.title("Lembretes")
    janela.geometry("860x600")
    janela.minsize(640, 440)
    janela.resizable(True, True)  # semaforo: verde de maximizar ativo
    janela.configure(bg="#f2f2f7")
    LADO, FUNDO = "#ececf1", "#f2f2f7"
    corpo = tk.Frame(janela, bg=FUNDO); corpo.pack(fill="both", expand=True)

    lado = tk.Frame(corpo, bg=LADO, width=215)
    lado.pack(side="left", fill="y"); lado.pack_propagate(False)
    tk.Label(lado, text="Lembretes", font=("Noto Sans", 20, "bold"),
             bg=LADO, fg="#1d1d1f").pack(anchor="w", padx=18, pady=(18, 12))
    linhas = {}

    def pendentes(lista):
        hoje = datetime.date.today().isoformat()
        if lista == "Hoje":
            return sum(1 for i in itens if not i["feito"]
                       and i["data"][:10] == hoje)
        if lista == "Todos":
            return sum(1 for i in itens if not i["feito"])
        return sum(1 for i in itens if not i["feito"] and i["lista"] == lista)

    def visiveis():
        hoje = datetime.date.today().isoformat()
        lista = estado["lista"]
        if lista == "Hoje":
            sel = [i for i in itens if i["data"][:10] == hoje]
        elif lista == "Todos":
            sel = list(itens)
        else:
            sel = [i for i in itens if i["lista"] == lista]
        return sorted(sel, key=lambda i: i["feito"])  # pendentes primeiro

    direita = tk.Frame(corpo, bg="white")
    direita.pack(side="left", fill="both", expand=True)
    titulo = tk.Label(direita, text="Hoje", font=("Noto Sans", 26, "bold"),
                      bg="white", fg="#ff9500", anchor="w")
    titulo.pack(fill="x", padx=26, pady=(20, 2))
    subtitulo = tk.Label(direita, text="", font=("Noto Sans", 12),
                         bg="white", fg="#8e8e93", anchor="w")
    subtitulo.pack(fill="x", padx=26)
    tela = tk.Canvas(direita, bg="white", highlightthickness=0)
    tela.pack(fill="both", expand=True, padx=10, pady=8)
    lista_frame = tk.Frame(tela, bg="white")
    jan = tela.create_window(0, 0, window=lista_frame, anchor="nw")
    lista_frame.bind("<Configure>", lambda e: (
        tela.configure(scrollregion=tela.bbox("all")),
        tela.itemconfigure(jan, width=tela.winfo_width())))
    tela.bind("<Configure>", lambda e: tela.itemconfigure(jan, width=e.width))
    for alvo in (tela, lista_frame):
        alvo.bind("<Button-4>", lambda e: tela.yview_scroll(-1, "units"))
        alvo.bind("<Button-5>", lambda e: tela.yview_scroll(1, "units"))

    rodape = tk.Frame(direita, bg=FUNDO)
    rodape.pack(fill="x", padx=18, pady=12)
    entrada = tk.Entry(rodape, font=("Noto Sans", 13), relief="flat",
                       bg="white", fg="#1d1d1f", insertbackground="#1d1d1f",
                       highlightthickness=1, highlightbackground="#dcdce6")
    entrada.pack(side="left", fill="x", expand=True, ipady=9, padx=(0, 10))
    entrada.insert(0, "Novo lembrete")
    entrada.config(fg="#8e8e93")

    def desenhar():
        for nome, linha in linhas.items():
            linha.contador = pendentes(nome)
            linha.selecionar(estado["lista"] == nome)
        cor = dict((n, c) for n, _i, c in LISTAS)[estado["lista"]]
        titulo.config(text=estado["lista"], fg=cor)
        feitos = sum(1 for i in visiveis() if i["feito"])
        subtitulo.config(text=f"{pendentes(estado['lista'])} pendentes"
                         + (f" · {feitos} concluídos" if feitos else ""))
        for w in lista_frame.winfo_children():
            w.destroy()
        if not visiveis():
            tk.Label(lista_frame, text="Nada por aqui. 🎉",
                     font=("Noto Sans", 14), bg="white",
                     fg="#8e8e93").pack(pady=40)
        for item in visiveis():
            linha = tk.Frame(lista_frame, bg="white")
            linha.pack(fill="x", padx=10, pady=2)
            circulo = tk.Canvas(linha, width=26, height=26, bg="white",
                                highlightthickness=0, cursor="hand2")
            circulo.pack(side="left", padx=(6, 10), pady=6)
            if item["feito"]:
                circulo.create_oval(3, 3, 23, 23, fill=cor, outline=cor)
                circulo.create_text(13, 13, text="✓", fill="white",
                                    font=("Noto Sans", 13, "bold"))
            else:
                circulo.create_oval(3, 3, 23, 23, outline="#c7c7cc", width=2)
            circulo.bind("<Button-1>", lambda e, i=item: alternar(i))
            tk.Label(linha, text=item["texto"], font=("Noto Sans", 14),
                     bg="white",
                     fg="#aeaeb2" if item["feito"] else "#1d1d1f",
                     anchor="w").pack(side="left", fill="x", expand=True)
            if estado["lista"] in ("Hoje", "Todos"):
                tk.Label(linha, text=item["lista"], font=("Noto Sans", 11),
                         bg="white", fg="#aeaeb2").pack(side="right", padx=6)
            apagar = tk.Label(linha, text="🗑", bg="white", fg="#c7c7cc",
                              font=("Noto Sans", 13), cursor="hand2")
            apagar.pack(side="right", padx=8)
            apagar.bind("<Button-1>", lambda e, i=item: remover(i))
            tk.Frame(lista_frame, bg="#ececf1", height=1).pack(fill="x",
                                                               padx=52)

    def alternar(item):
        item["feito"] = not item["feito"]
        salvar(itens); desenhar()

    def remover(item):
        itens.remove(item); salvar(itens); desenhar()

    def adicionar(_e=None):
        texto = entrada.get().strip()
        if not texto or texto == "Novo lembrete":
            return
        lista = estado["lista"] if estado["lista"] not in ("Hoje", "Todos") \
            else "Lembretes"
        itens.append({"texto": texto, "feito": False, "lista": lista,
                      "data": datetime.datetime.now().isoformat(
                          timespec="seconds")})
        salvar(itens)
        entrada.delete(0, "end"); desenhar()

    def limpar_concluidos():
        itens[:] = [i for i in itens if not i["feito"]]
        salvar(itens); desenhar()

    for nome, icone, cor in LISTAS:
        linha = LinhaLateral(
            lado, LADO, icone, nome, pendentes(nome),
            selecionada=(nome == "Hoje"),
            comando=lambda n=nome: (estado.update(lista=n), desenhar()),
            cor_icone=cor)
        linha.pack(fill="x", padx=8, pady=1)
        linhas[nome] = linha
    BotaoPilula(lado, LADO, "Limpar concluídos", limpar_concluidos,
                cor="#e8e8ed", fg="#1d1d1f",
                fonte=("Noto Sans", 12)).pack(padx=14, pady=18, anchor="w")
    entrada.bind("<FocusIn>", lambda e: entrada.get() == "Novo lembrete"
                 and (entrada.delete(0, "end"), entrada.config(fg="#1d1d1f")))
    entrada.bind("<Return>", adicionar)
    BotaoIconeVidro(rodape, FUNDO, "＋", adicionar,
                    cor="#ff9500", fg="white").pack(side="right")
    desenhar()
    janela.mainloop()


if __name__ == "__main__":
    main()
