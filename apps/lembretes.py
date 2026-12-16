#!/usr/bin/env python3
"""Lembretes estilo macOS: sidebar de listas (Hoje, Todos, Lembretes,
Compras, Trabalho), circulo pra concluir, contadores, campo de novo
lembrete no rodape, limpar concluidos. Embaixo de cada item vai a
data relativa (hoje/amanhã/ontem ou dd/mm, com a hora), vermelha
quando o lembrete pendente já passou, igual ao macOS; concluído fica
cinza e riscado. Busca em pílula no topo da lateral, sem acento
("reuniao" acha "Reunião"), procurando em todas as listas. As setas ↑/↓ movem a seleção
(destacada em azul clarinho) e Espaço conclui/reabre o selecionado,
igual aos Lembretes do MacBook. O
lembretes.json antigo (lista de textos) continua valendo: vira
itens da lista Lembretes."""
import datetime, json, os, sys, tkinter as tk, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from macbook import tema_tk, semaforo
except Exception:
    tema_tk=lambda r: r
    semaforo=None
from liquid import BotaoIconeVidro, BotaoPilula, LinhaLateral

ARQUIVO = os.path.expanduser("~/.config/computador-retro/lembretes.json")
LISTAS = [("Hoje", "H", "#0a84ff"), ("Todos", "T", "#5e5ce6"),
          ("Lembretes", "L", "#ff9500"), ("Compras", "C", "#30d158"),
          ("Trabalho", "T", "#bf5af2")]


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


def formatar_data(item, agora=None):
    """(texto, cor) da linha de data embaixo do lembrete, estilo macOS:
    'hoje às 14:00', 'amanhã às 09:30', 'ontem às 18:00' ou
    '20/12 às 10:00'; vermelha se pendente e já passou, cinza senão.
    Sem data legível, devolve ('', cinza) e a linha nem aparece."""
    try:
        quando = datetime.datetime.fromisoformat(item.get("data", ""))
    except Exception:
        return "", "#8e8e93"
    agora = agora or datetime.datetime.now()
    dias = (quando.date() - agora.date()).days
    if dias == 0:
        rotulo = "hoje"
    elif dias == 1:
        rotulo = "amanhã"
    elif dias == -1:
        rotulo = "ontem"
    else:
        rotulo = quando.strftime("%d/%m")
    texto = f"{rotulo} às {quando:%H:%M}"
    atrasado = not item.get("feito") and quando < agora
    return texto, "#ff3b30" if atrasado else "#8e8e93"


def sem_acento(texto):
    """Minúsculas sem acento, pra busca igual à do macOS:
    'reuniao' acha 'Reunião' e 'cassia' acha 'Cássia'."""
    return "".join(c for c in unicodedata.normalize("NFKD", str(texto))
                   if not unicodedata.combining(c)).lower()


def salvar(itens):
    os.makedirs(os.path.dirname(ARQUIVO), exist_ok=True)
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)


def main():
    itens = carregar()
    estado = {"lista": "Hoje", "busca": "", "sel": 0}
    janela = tema_tk(tk.Tk(className="liquid-lembretes"))
    janela.title("Lembretes")
    # abre centralizada, abaixo da barra de menus, igual a app de MacBook
    x = max(0, (janela.winfo_screenwidth() - 860) // 2)
    y = max(40, (janela.winfo_screenheight() - 600) // 2)
    janela.geometry(f"860x600+{x}+{y}")
    janela.minsize(640, 440)
    janela.resizable(True, True)  # semaforo: verde de maximizar ativo
    janela.configure(bg="#f2f2f7")
    LADO, FUNDO = "#ececf1", "#f2f2f7"
    corpo = tk.Frame(janela, bg=FUNDO); corpo.pack(fill="both", expand=True)

    lado = tk.Frame(corpo, bg=LADO, width=215)
    lado.pack(side="left", fill="y"); lado.pack_propagate(False)
    # semaforo MacBook no topo da lateral (fechar/minimizar/zoom),
    # igual ao dos Ajustes e das outras janelas do sistema
    if semaforo is not None:
        def _zoom():
            try:
                janela.attributes("-zoomed",
                                  not janela.attributes("-zoomed"))
            except Exception:
                janela.geometry(f"860x600+{x}+{y}")
        semaforo(lado, LADO, ao_fechar=janela.destroy,
                 ao_minimizar=janela.iconify,
                 ao_maximizar=_zoom).pack(anchor="w", padx=14,
                                          pady=(14, 2))
    tk.Label(lado, text="Lembretes", font=("Noto Sans", 20, "bold"),
             bg=LADO, fg="#1d1d1f").pack(anchor="w", padx=18, pady=(6, 10))
    # Busca em pílula no topo da lateral, igual aos Lembretes do
    # macOS: filtra ao digitar, sem acento, em todas as listas.
    pilula = tk.Frame(lado, bg="#dcdce4")
    pilula.pack(fill="x", padx=14, pady=(0, 12))
    tk.Label(pilula, text="⌕", font=("Noto Sans", 15), bg="#dcdce4",
             fg="#8e8e93").pack(side="left", padx=(10, 2), pady=3)
    busca = tk.Entry(pilula, font=("Noto Sans", 13), relief="flat",
                     bg="#dcdce4", fg="#8e8e93",
                     insertbackground="#1d1d1f", highlightthickness=0)
    busca.pack(side="left", fill="x", expand=True, pady=6, padx=(0, 10))
    busca.insert(0, "Buscar")

    def _busca_mudou(_e=None):
        texto = busca.get().strip()
        estado["busca"] = "" if texto == "Buscar" else texto
        desenhar()

    busca.bind("<FocusIn>", lambda e: busca.get() == "Buscar"
               and (busca.delete(0, "end"), busca.config(fg="#1d1d1f")))
    busca.bind("<FocusOut>", lambda e: not busca.get().strip()
               and (busca.insert(0, "Buscar"), busca.config(fg="#8e8e93"),
                    _busca_mudou()))
    busca.bind("<KeyRelease>", _busca_mudou)
    busca.bind("<Escape>", lambda e: (busca.delete(0, "end"),
                                      _busca_mudou()))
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
        if estado["busca"]:
            termo = sem_acento(estado["busca"])
            sel = [i for i in itens
                   if termo in sem_acento(i["texto"] + " " + i["lista"])]
            return sorted(sel, key=lambda i: i["feito"])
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
        buscando = bool(estado["busca"])
        for nome, linha in linhas.items():
            linha.contador = pendentes(nome)
            linha.selecionar(not buscando and estado["lista"] == nome)
        cor = dict((n, c) for n, _i, c in LISTAS)[estado["lista"]]
        if buscando:
            titulo.config(text="Busca", fg="#1d1d1f")
            total = len(visiveis())
            subtitulo.config(
                text=f"{total} resultado" + ("" if total == 1 else "s")
                + f" para “{estado['busca']}”")
        else:
            titulo.config(text=estado["lista"], fg=cor)
            feitos = sum(1 for i in visiveis() if i["feito"])
            n = pendentes(estado['lista'])
            # singular/plural certo, igual ao macOS: "1 pendente ·
            # 1 concluído", nunca "1 pendentes"
            subtitulo.config(
                text=f"{n} pendente" + ("" if n == 1 else "s")
                + (f" · {feitos} concluído" + ("" if feitos == 1 else "s")
                   if feitos else ""))
        for w in lista_frame.winfo_children():
            w.destroy()
        if not visiveis():
            tk.Label(lista_frame,
                     text=(f"Nenhum lembrete com “{estado['busca']}”."
                           if buscando else "Nada por aqui."),
                     font=("Noto Sans", 14), bg="white",
                     fg="#8e8e93").pack(pady=40)
        lista_vis = visiveis()
        if lista_vis:
            estado["sel"] = max(0, min(estado["sel"], len(lista_vis) - 1))
        for indice, item in enumerate(lista_vis):
            fundo = "#e3edfd" if indice == estado["sel"] else "white"
            linha = tk.Frame(lista_frame, bg=fundo)
            linha.pack(fill="x", padx=10, pady=2)
            circulo = tk.Canvas(linha, width=26, height=26, bg=fundo,
                                highlightthickness=0, cursor="hand2")
            circulo.pack(side="left", padx=(6, 10), pady=6)
            if item["feito"]:
                circulo.create_oval(3, 3, 23, 23, fill=cor, outline=cor)
                circulo.create_text(13, 13, text="✓", fill="white",
                                    font=("Noto Sans", 13, "bold"))
            else:
                circulo.create_oval(3, 3, 23, 23, outline="#c7c7cc", width=2)
            circulo.bind("<Button-1>", lambda e, i=item: alternar(i))
            linha.bind("<Button-1>",
                       lambda e, n=indice: (estado.update(sel=n),
                                            desenhar()))
            coluna = tk.Frame(linha, bg=fundo)
            coluna.pack(side="left", fill="x", expand=True, pady=4)
            fonte = ("Noto Sans", 14, "overstrike") if item["feito"] \
                else ("Noto Sans", 14)
            tk.Label(coluna, text=item["texto"], font=fonte, bg=fundo,
                     fg="#aeaeb2" if item["feito"] else "#1d1d1f",
                     anchor="w").pack(fill="x")
            texto_data, cor_data = formatar_data(item)
            if texto_data:
                tk.Label(coluna, text=texto_data,
                         font=("Noto Sans", 11), bg=fundo,
                         fg="#aeaeb2" if item["feito"] else cor_data,
                         anchor="w").pack(fill="x")
            if buscando or estado["lista"] in ("Hoje", "Todos"):
                tk.Label(linha, text=item["lista"], font=("Noto Sans", 11),
                         bg=fundo, fg="#aeaeb2").pack(side="right", padx=6)
            apagar = tk.Label(linha, text="Apagar", bg=fundo, fg="#c7c7cc",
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
            comando=lambda n=nome: (estado.update(lista=n, busca=""),
                                    busca.delete(0, "end"),
                                    busca.insert(0, "Buscar"),
                                    busca.config(fg="#8e8e93"), desenhar()),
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

    def _digitando():
        foco = janela.focus_get()
        return foco is not None and foco.winfo_class() in ("Entry", "Button")

    def _mover(delta):
        if _digitando() or not visiveis():
            return
        estado["sel"] = max(0, min(estado["sel"] + delta,
                                   len(visiveis()) - 1))
        desenhar()

    def _alternar_selecionado(_e=None):
        if _digitando() or not visiveis():
            return
        alternar(visiveis()[estado["sel"]])

    janela.bind("<Down>", lambda e: _mover(1))
    janela.bind("<Up>", lambda e: _mover(-1))
    janela.bind("<space>", _alternar_selecionado)
    desenhar()
    janela.mainloop()


if __name__ == "__main__":
    main()
