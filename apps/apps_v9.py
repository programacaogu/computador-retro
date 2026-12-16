#!/usr/bin/env python3
"""Apps padrao do Computador Retro, estilo MacBook, em portugues.

Nativos (este arquivo): Notas, Atalhos, Calendario, Camera, Galeria,
Relogio, Clima, Traduzir, Telefone, Unity, Biblioteca de Aplicativos
(no lugar da antiga aba de apps/Launchpad) e Spotlight igual ao da
Apple com o Muse dentro. Web apps (Spotify, ChatGPT, Gmail, Maps,
YouTube, Canva) abrem pelo abrir-webapp em janela propria.
Sem login automatico.
Uso: apps_v9.py <app> [argumentos]
"""
import calendar as calmod, datetime, json, math, os, re, subprocess, sys
import threading, urllib.parse, urllib.request

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HOME, ".local/share/computador-retro")
CONF = os.path.join(HOME, ".config/computador-retro")
os.makedirs(DATA, exist_ok=True); os.makedirs(CONF, exist_ok=True)
import sys as _sys
_sys.path.insert(0, os.path.join(PROJ, "apps"))

def sh(cmd): subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, start_new_session=True)
def py(app, *a): return f'python3 "{PROJ}/apps/apps_v9.py" {app} ' + " ".join(a)
def web(nome, url): return f'"{PROJ}/abrir-webapp" {nome} "{url}"'

# nome, icone, comando, tipo
APPS = [
 ("Notas","notas",py("notas"),"nativo"),
 ("Lembretes","lembretes",f'python3 "{PROJ}/apps/lembretes.py"',"nativo"),
 ("Atalhos","atalhos",py("atalhos"),"nativo"),
 ("Spotify","spotify",web("spotify","https://open.spotify.com/"),"web"),
 ("Configurações","ajustes",f'python3 "{PROJ}/apps/ajustes.py"',"nativo"),
 ("Arquivos","arquivos",py("arquivos"),"nativo"),
 ("Calculadora","calculadora",f'python3 "{PROJ}/apps/calculadora.py"',"nativo"),
 ("Calendário","calendario",py("calendario"),"nativo"),
 ("Câmera","camera",py("camera"),"nativo"),
 ("ChatGPT","chatgpt",web("chatgpt","https://chatgpt.com/"),"web"),
 ("Galeria","galeria",py("galeria"),"nativo"),
 ("Gmail","gmail",web("gmail","https://mail.google.com/"),"web"),
 ("Games","jogos","retroarch","nativo"),
 ("Maps","maps",web("maps","https://www.google.com/maps"),"web"),
 ("Relógio","relogio",py("relogio"),"nativo"),
 ("Firefox","firefox",f'"{PROJ}/abrir-firefox"',"nativo"),
 ("Clima","clima",py("clima"),"nativo"),
 ("Telefone","telefone",py("telefone"),"nativo"),
 ("Traduzir","traduzir",py("traduzir"),"nativo"),
 ("YouTube","youtube",web("youtube","https://www.youtube.com/"),"web"),
 ("Terminal","terminal","xfce4-terminal","nativo"),
 ("Unity","unity",py("unity"),"instalador"),
 ("Canva","canva",f'"{PROJ}/abrir-canva"',"web"),
 ("AirDrop","airdrop",f'python3 "{PROJ}/apps/airdrop.py"',"nativo"),
 ("Android (.apk)","android",f'python3 "{PROJ}/apps/android.py" apk',"instalador"),
 ("iPhone (.ipa)","ipa",f'python3 "{PROJ}/apps/android.py" ipa',"info"),
 ("Muse","muse",py("muse"),"agente"),
]
APP_BY_KEY = {a[1]: a for a in APPS}

# Biblioteca de Aplicativos (estilo App Library do iOS): grupos por uso
CATEGORIAS = [
 ("Sugestões", None),  # recentes + principais, montado na hora
 ("Produtividade", ["notas", "lembretes", "calendario", "arquivos",
                    "gmail", "atalhos", "ajustes"]),
 ("Criatividade", ["canva", "galeria", "camera", "unity"]),
 ("Entretenimento", ["spotify", "youtube", "jogos"]),
 ("Social", ["telefone", "gmail", "chatgpt", "airdrop"]),
 ("Utilitários", ["calculadora", "relogio", "clima", "traduzir",
                  "maps", "terminal", "firefox", "android", "ipa", "muse"]),
]
CATEGORIA_DE = {}
for _grupo, _chaves in CATEGORIAS:
    for _c in (_chaves or []):
        CATEGORIA_DE.setdefault(_c, _grupo)

def recentes():
    try:
        with open(os.path.join(DATA, "recentes.json"), encoding="utf-8") as f:
            return [c for c in json.load(f) if c in APP_BY_KEY]
    except Exception:
        return []

def abrir_app(chave):
    a = APP_BY_KEY.get(chave)
    if a:
        sh(a[2])
        try:
            lista = [chave] + [c for c in recentes() if c != chave]
            with open(os.path.join(DATA, "recentes.json"), "w",
                      encoding="utf-8") as f:
                json.dump(lista[:8], f)
        except Exception:
            pass
        return a[0]
    return None

def icone_app(chave, tamanho=72):
    """PhotoImage do icone original do app (ou None)."""
    from PIL import Image, ImageTk
    for base in (os.path.join(HOME, ".local/share/icons/liquidglass/apps/128"),
                 os.path.join(PROJ, "assets/icones-originais")):
        caminho = os.path.join(base, chave + ".png")
        if os.path.exists(caminho):
            return ImageTk.PhotoImage(
                Image.open(caminho).convert("RGBA").resize((tamanho, tamanho)))
    return None

# ---------------- janela base estilo Mac ----------------
def janela(titulo, w=880, h=600):
    import tkinter as tk
    r = tk.Tk(); r.title(titulo); r.geometry(f"{w}x{h}")
    r.configure(bg="#f2f2f7"); r.minsize(520, 380)
    r.resizable(True, True)  # semaforo: verde de maximizar ativo
    return r

def cabecalho(r, titulo, subtitulo=""):
    import tkinter as tk
    f = tk.Frame(r, bg="#f2f2f7"); f.pack(fill="x", padx=26, pady=(20, 6))
    tk.Label(f, text=titulo, font=("Noto Sans", 26, "bold"),
             bg="#f2f2f7", fg="#1d1d1f").pack(anchor="w")
    if subtitulo:
        tk.Label(f, text=subtitulo, font=("Noto Sans", 12),
                 bg="#f2f2f7", fg="#6e6e73").pack(anchor="w")
    return f

def botao(pai, texto, cmd, cor="#0071e3", fg="white"):
    from liquid import BotaoPilula
    fundo = pai.cget("bg") if hasattr(pai, "cget") else "#f2f2f7"
    return BotaoPilula(pai, fundo, texto, cmd, cor=cor, fg=fg)

def cartao(pai):
    from liquid import CartaoVidro
    c = CartaoVidro(pai, "#f2f2f7", fundo="#ffffff", borda="#e4e4ee")
    c.pack(fill="both", expand=True, padx=26, pady=14)
    return c.corpo

def load_json(nome, padrao):
    try:
        with open(os.path.join(DATA, nome), encoding="utf-8") as f:
            return json.load(f)
    except Exception: return padrao

def save_json(nome, dados):
    with open(os.path.join(DATA, nome), "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)

# ---------------- Notas (estilo macOS) ----------------
PASTAS_NOTAS = ["Notas", "Ideias", "Trabalho"]

def _data_nota(iso):
    """'hoje 14:32', 'ontem', '12 de dez' — como na lista do macOS."""
    try:
        d = datetime.datetime.fromisoformat(iso)
    except Exception:
        return ""
    hoje = datetime.date.today()
    if d.date() == hoje:
        return d.strftime("%H:%M")
    if d.date() == hoje - datetime.timedelta(days=1):
        return "ontem"
    meses = ["jan", "fev", "mar", "abr", "mai", "jun",
             "jul", "ago", "set", "out", "nov", "dez"]
    return f"{d.day} de {meses[d.month - 1]}"

def app_notas():
    """Notas igual ao macOS: sidebar de pastas (Todas/Notas/Ideias/
    Trabalho, pastas de verdade que filtram), busca, lista com titulo,
    data e preview, editor limpo com a data no topo, toolbar de vidro
    (nova, fixar, mover de pasta, exportar .txt, apagar) e autosave.
    notas.json antigo continua valendo: ganha pasta/data/fixada."""
    import tkinter as tk
    from tkinter import filedialog
    from liquid import BotaoIconeVidro, LinhaLateral, campo_busca, texto_busca
    r = janela("Notas", 980, 640)
    notas = load_json("notas.json", [{"t": "Bem-vindo às Notas",
        "x": "Bem-vindo às Notas\nSuas notas ficam salvas neste "
             "computador.\nEscreva aqui o que quiser."}])
    if not isinstance(notas, list):
        notas = []
    for n in notas:  # compatibilidade com o formato antigo {t, x}
        n.setdefault("t", "Sem título"); n.setdefault("x", "")
        if n.get("pasta") not in PASTAS_NOTAS:
            n["pasta"] = "Notas"
        n.setdefault("data", ""); n.setdefault("fixada", False)
    estado = {"pasta": "Todas", "atual": None, "busca": "", "timer": None}

    AMARELO, LADO, FUNDO = "#e8a100", "#ececf1", "#f2f2f7"
    corpo = tk.Frame(r, bg=FUNDO); corpo.pack(fill="both", expand=True)

    # ---- sidebar de pastas ----
    lado = tk.Frame(corpo, bg=LADO, width=210)
    lado.pack(side="left", fill="y"); lado.pack_propagate(False)
    tk.Label(lado, text="Notas", font=("Noto Sans", 20, "bold"), bg=LADO,
             fg="#1d1d1f").pack(anchor="w", padx=18, pady=(18, 2))
    tk.Label(lado, text="Neste computador", font=("Noto Sans", 11),
             bg=LADO, fg="#8e8e93").pack(anchor="w", padx=18, pady=(0, 12))
    linhas_pasta = {}

    def contar(pasta):
        return len(notas) if pasta == "Todas" else \
            sum(1 for n in notas if n["pasta"] == pasta)

    def desenhar_pastas():
        for pasta, linha in linhas_pasta.items():
            linha.contador = contar(pasta)
            linha.selecionar(estado["pasta"] == pasta)

    for pasta, icone in [("Todas", "🗒"), ("Notas", "📁"),
                         ("Ideias", "💡"), ("Trabalho", "💼")]:
        nome = "Todas" if pasta == "Todas" else pasta
        linha = LinhaLateral(lado, LADO, icone, nome, contar(pasta),
                             selecionada=(pasta == "Todas"),
                             comando=lambda p=pasta: trocar_pasta(p),
                             cor_icone=AMARELO)
        linha.pack(fill="x", padx=8, pady=1)
        linhas_pasta[pasta] = linha

    # ---- coluna da lista ----
    coluna = tk.Frame(corpo, bg="white", width=280)
    coluna.pack(side="left", fill="y"); coluna.pack_propagate(False)
    busca_caixa, busca = campo_busca(coluna, "white", "Buscar",
                                     lambda t: filtrar(t))
    busca_caixa.pack(fill="x", padx=14, pady=(16, 10))
    titulo_lista = tk.Label(coluna, text="Todas as Notas",
                            font=("Noto Sans", 17, "bold"), bg="white",
                            fg="#1d1d1f", anchor="w")
    titulo_lista.pack(fill="x", padx=16)
    contagem = tk.Label(coluna, text="", font=("Noto Sans", 11),
                        bg="white", fg="#8e8e93", anchor="w")
    contagem.pack(fill="x", padx=16, pady=(0, 8))
    tela_lista = tk.Canvas(coluna, bg="white", highlightthickness=0)
    tela_lista.pack(fill="both", expand=True)
    lista = tk.Frame(tela_lista, bg="white")
    janela_lista = tela_lista.create_window(0, 0, window=lista, anchor="nw")
    lista.bind("<Configure>", lambda e: (
        tela_lista.configure(scrollregion=tela_lista.bbox("all")),
        tela_lista.itemconfigure(janela_lista, width=tela_lista.winfo_width())))
    tela_lista.bind("<Configure>", lambda e:
                    tela_lista.itemconfigure(janela_lista, width=e.width))
    for alvo in (tela_lista, lista):
        alvo.bind("<MouseWheel>", lambda e: tela_lista.yview_scroll(
            -1 if e.delta > 0 else 1, "units"))
        alvo.bind("<Button-4>", lambda e: tela_lista.yview_scroll(-1, "units"))
        alvo.bind("<Button-5>", lambda e: tela_lista.yview_scroll(1, "units"))

    # ---- editor + toolbar de vidro ----
    direita = tk.Frame(corpo, bg="white")
    direita.pack(side="left", fill="both", expand=True)
    tk.Frame(corpo, bg="#e3e3e8", width=1).pack(side="left", fill="y",
                                                 before=direita)
    barra = tk.Frame(direita, bg=FUNDO)
    barra.pack(fill="x", padx=14, pady=10)
    estado_salvo = tk.Label(barra, text="", font=("Noto Sans", 11),
                            bg=FUNDO, fg="#8e8e93")
    estado_salvo.pack(side="left", padx=4)
    data_editor = tk.Label(direita, text="", font=("Noto Sans", 11),
                           bg="white", fg="#8e8e93")
    data_editor.pack(pady=(6, 0))
    txt = tk.Text(direita, font=("Noto Sans", 14), relief="flat", bg="white",
                  fg="#1d1d1f", insertbackground="#1d1d1f", wrap="word",
                  padx=28, pady=12, highlightthickness=0, undo=True)
    txt.pack(fill="both", expand=True)
    txt.tag_configure("titulo", font=("Noto Sans", 21, "bold"),
                      spacing3=8)

    def visiveis():
        q = estado["busca"].lower()
        itens = [n for n in notas
                 if (estado["pasta"] == "Todas" or n["pasta"] == estado["pasta"])
                 and (not q or q in (n["t"] + "\n" + n["x"]).lower())]
        return sorted(itens, key=lambda n: (0 if n["fixada"] else 1,
                                            _ordenar_data(n)))

    def _ordenar_data(n):
        # fixadas primeiro; depois mais recente primeiro (sem data = fim)
        try:
            return -datetime.datetime.fromisoformat(n["data"]).timestamp()
        except Exception:
            return 0

    def preview(n):
        linhas = [l.strip() for l in n["x"].split("\n")[1:] if l.strip()]
        return (linhas[0][:44] if linhas else "Nenhum texto adicional")

    def desenhar_lista():
        for w in lista.winfo_children():
            w.destroy()
        itens = visiveis()
        titulo_lista.config(text="Todas as Notas" if estado["pasta"] == "Todas"
                            else estado["pasta"])
        contagem.config(text=f"{len(itens)} nota" + ("s" if len(itens) != 1 else ""))
        if not itens:
            tk.Label(lista, text="Nenhuma nota aqui.\nToque em ✎ pra criar.",
                     font=("Noto Sans", 12), bg="white", fg="#8e8e93",
                     justify="center").pack(pady=36)
        for n in itens:
            sel = n is estado["atual"]
            fundo = "#fdf3d7" if sel else "white"
            linha = tk.Frame(lista, bg=fundo, cursor="hand2")
            linha.pack(fill="x", padx=8, pady=1)
            tk.Label(linha, text=("📌 " if n["fixada"] else "") +
                     (n["t"] or "Sem título"),
                     font=("Noto Sans", 13, "bold"), bg=fundo,
                     fg="#1d1d1f", anchor="w").pack(fill="x", padx=12,
                                                    pady=(8, 0))
            tk.Label(linha, text=f"{_data_nota(n['data'])}  {preview(n)}"
                     if n["data"] else preview(n),
                     font=("Noto Sans", 11), bg=fundo, fg="#8e8e93",
                     anchor="w").pack(fill="x", padx=12, pady=(0, 8))
            tk.Frame(lista, bg="#ececf1", height=1).pack(fill="x", padx=20)
            for w in (linha,) + tuple(linha.winfo_children()):
                w.bind("<Button-1>", lambda e, nota=n: abrir(nota))

    def aplicar_titulo():
        txt.tag_remove("titulo", "1.0", "end")
        txt.tag_add("titulo", "1.0", "1.end")

    def abrir(n):
        salvar_agora()
        estado["atual"] = n
        txt.delete("1.0", "end"); txt.insert("1.0", n["x"])
        aplicar_titulo()
        data_editor.config(text=_data_nota(n["data"]) and
                           ("Editada " + _data_nota(n["data"])) or "")
        desenhar_lista(); desenhar_pastas()

    def salvar_agora():
        n = estado["atual"]
        if n is None:
            return
        texto = txt.get("1.0", "end").rstrip("\n")
        if texto != n["x"]:
            n["x"] = texto
            n["t"] = texto.split("\n")[0][:40] or "Sem título"
            n["data"] = datetime.datetime.now().isoformat(timespec="seconds")
            save_json("notas.json", notas)
            estado_salvo.config(text="Salvo ✓")
            data_editor.config(text="Editada agora")

    def agendar_salvar(_e=None):
        aplicar_titulo()
        estado_salvo.config(text="Editando…")
        if estado["timer"]:
            r.after_cancel(estado["timer"])
        estado["timer"] = r.after(500, lambda: (salvar_agora(),
                                                desenhar_lista(),
                                                desenhar_pastas()))

    def nova():
        salvar_agora()
        pasta = estado["pasta"] if estado["pasta"] in PASTAS_NOTAS else "Notas"
        n = {"t": "Nova nota", "x": "", "pasta": pasta, "fixada": False,
             "data": datetime.datetime.now().isoformat(timespec="seconds")}
        notas.insert(0, n); save_json("notas.json", notas)
        abrir(n); txt.focus_set()

    def apagar():
        n = estado["atual"]
        if n is None:
            return
        notas.remove(n); estado["atual"] = None
        save_json("notas.json", notas)
        itens = visiveis()
        if itens:
            abrir(itens[0])
        else:
            txt.delete("1.0", "end"); data_editor.config(text="")
            desenhar_lista(); desenhar_pastas()

    def fixar():
        n = estado["atual"]
        if n is not None:
            n["fixada"] = not n["fixada"]
            save_json("notas.json", notas); desenhar_lista()

    def mover(evento=None):
        n = estado["atual"]
        if n is None:
            return
        menu = tk.Menu(r, tearoff=0, font=("Noto Sans", 12))
        for pasta in PASTAS_NOTAS:
            menu.add_command(
                label=("✓ " if n["pasta"] == pasta else "   ") + pasta,
                command=lambda p=pasta: (n.update(pasta=p),
                                         save_json("notas.json", notas),
                                         desenhar_lista(), desenhar_pastas()))
        menu.tk_popup(r.winfo_pointerx(), r.winfo_pointery())

    def exportar():
        n = estado["atual"]
        if n is None:
            return
        salvar_agora()
        destino = filedialog.asksaveasfilename(
            parent=r, title="Exportar nota", defaultextension=".txt",
            initialfile=(n["t"] or "nota")[:40] + ".txt",
            initialdir=os.path.join(HOME, "Documents"),
            filetypes=[("Texto", "*.txt")])
        if destino:
            with open(destino, "w", encoding="utf-8") as f:
                f.write(n["x"] + "\n")
            estado_salvo.config(text="Exportada ✓")

    def trocar_pasta(pasta):
        salvar_agora(); estado["pasta"] = pasta
        itens = visiveis()
        if itens and estado["atual"] not in itens:
            abrir(itens[0])
        else:
            desenhar_lista(); desenhar_pastas()

    def filtrar(texto):
        estado["busca"] = texto
        desenhar_lista()

    for glifo, cmd, dica in [("🗑", apagar, "Apagar"),
                             ("⬆", exportar, "Exportar .txt"),
                             ("📁", mover, "Mover de pasta"),
                             ("📌", fixar, "Fixar no topo"),
                             ("✎", nova, "Nova nota")]:
        BotaoIconeVidro(barra, FUNDO, glifo, cmd).pack(side="right", padx=4)
    txt.bind("<KeyRelease>", agendar_salvar)
    r.bind("<Control-n>", lambda e: nova())
    r.protocol("WM_DELETE_WINDOW", lambda: (salvar_agora(), r.destroy()))
    itens = visiveis()
    if itens:
        abrir(itens[0])
    else:
        desenhar_lista(); desenhar_pastas()
    r.mainloop()

# ---------------- Arquivos (estilo Finder) ----------------
def _tamanho_legivel(n):
    if n >= 1e9:
        return f"{n / 1e9:.1f}".replace(".", ",") + " GB"
    if n >= 1e6:
        return f"{n / 1e6:.1f}".replace(".", ",") + " MB"
    if n >= 1e3:
        return f"{n / 1e3:.0f} KB"
    return f"{n} B"

def app_arquivos():
    """Arquivos estilo Finder: sidebar de Favoritos, toolbar de vidro
    (voltar, subir, busca, nova pasta), lista com icone/nome/tamanho/
    data, clique duplo abre (pasta navega, arquivo abre no app dele).
    O Thunar continua a um clique, pra quem quiser ele."""
    import tkinter as tk
    from liquid import BotaoIconeVidro, LinhaLateral, campo_busca
    r = janela("Arquivos", 980, 640)
    LADO, FUNDO = "#ececf1", "#f2f2f7"
    favoritos = [("🏠", "Início", HOME),
                 ("🖥", "Área de Trabalho", os.path.join(HOME, "Desktop")),
                 ("📄", "Documentos", os.path.join(HOME, "Documents")),
                 ("⬇", "Downloads", os.path.join(HOME, "Downloads")),
                 ("🖼", "Imagens", os.path.join(HOME, "Pictures")),
                 ("🎵", "Música", os.path.join(HOME, "Music")),
                 ("🎬", "Vídeos", os.path.join(HOME, "Videos")),
                 ("🎮", "Jogos", os.path.join(PROJ, "jogos"))]
    estado = {"pasta": HOME, "historico": [], "busca": "", "sel": None}
    corpo = tk.Frame(r, bg=FUNDO); corpo.pack(fill="both", expand=True)
    lado = tk.Frame(corpo, bg=LADO, width=215)
    lado.pack(side="left", fill="y"); lado.pack_propagate(False)
    tk.Label(lado, text="Favoritos", font=("Noto Sans", 12, "bold"),
             bg=LADO, fg="#8e8e93").pack(anchor="w", padx=18, pady=(18, 6))
    linhas_fav = {}
    for icone, nome, caminho in favoritos:
        linha = LinhaLateral(lado, LADO, icone, nome, None,
                             comando=lambda c=caminho: ir(c),
                             cor_icone="#0a84ff")
        linha.pack(fill="x", padx=8, pady=1)
        linhas_fav[caminho] = linha
    direita = tk.Frame(corpo, bg="white")
    direita.pack(side="left", fill="both", expand=True)
    barra = tk.Frame(direita, bg=FUNDO); barra.pack(fill="x", padx=14, pady=10)
    titulo = tk.Label(barra, text="Início", font=("Noto Sans", 17, "bold"),
                      bg=FUNDO, fg="#1d1d1f")
    caminho_lbl = tk.Label(direita, text="", font=("Noto Sans", 11),
                           bg="white", fg="#8e8e93", anchor="w")
    caminho_lbl.pack(fill="x", padx=18)
    tela = tk.Canvas(direita, bg="white", highlightthickness=0)
    tela.pack(fill="both", expand=True, padx=6)
    lista = tk.Frame(tela, bg="white")
    jan = tela.create_window(0, 0, window=lista, anchor="nw")
    lista.bind("<Configure>", lambda e: (
        tela.configure(scrollregion=tela.bbox("all")),
        tela.itemconfigure(jan, width=tela.winfo_width())))
    tela.bind("<Configure>", lambda e: tela.itemconfigure(jan, width=e.width))
    for alvo in (tela, lista):
        alvo.bind("<Button-4>", lambda e: tela.yview_scroll(-1, "units"))
        alvo.bind("<Button-5>", lambda e: tela.yview_scroll(1, "units"))
    rodape = tk.Label(direita, text="", font=("Noto Sans", 11), bg=FUNDO,
                      fg="#6e6e73", anchor="w")
    rodape.pack(fill="x", padx=18, pady=6)

    def icone_de(caminho):
        if os.path.isdir(caminho):
            return "📁"
        ext = os.path.splitext(caminho)[1].lower()
        return {".png": "🖼", ".jpg": "🖼", ".jpeg": "🖼", ".gif": "🖼",
                ".mp3": "🎵", ".wav": "🎵", ".mp4": "🎬", ".mkv": "🎬",
                ".pdf": "📕", ".txt": "📄", ".md": "📄", ".zip": "🗜",
                ".stl": "🧊", ".3mf": "🧊", ".py": "🐍", ".exe": "🪟",
                ".nes": "🎮", ".smc": "🎮", ".gba": "🎮", ".iso": "💿",
                }.get(ext, "📄")

    def desenhar():
        for w in lista.winfo_children():
            w.destroy()
        pasta = estado["pasta"]
        nome = next((n for _i, n, c in favoritos if c == pasta),
                    os.path.basename(pasta) or pasta)
        titulo.config(text=nome)
        caminho_lbl.config(text=pasta.replace(HOME, "~"))
        for caminho, linha in linhas_fav.items():
            linha.selecionar(caminho == pasta)
        try:
            nomes = sorted(os.listdir(pasta),
                           key=lambda n: (not os.path.isdir(
                               os.path.join(pasta, n)), n.lower()))
        except Exception:
            nomes = []
        q = estado["busca"].lower()
        nomes = [n for n in nomes if not n.startswith(".")
                 and (not q or q in n.lower())]
        if not nomes:
            tk.Label(lista, text="Pasta vazia", font=("Noto Sans", 13),
                     bg="white", fg="#8e8e93").pack(pady=40)
        for nome_item in nomes:
            caminho = os.path.join(pasta, nome_item)
            sel = estado["sel"] == caminho
            fundo = "#e3efff" if sel else "white"
            linha = tk.Frame(lista, bg=fundo, cursor="hand2")
            linha.pack(fill="x", padx=8, pady=1)
            tk.Label(linha, text=icone_de(caminho), font=("Noto Sans", 16),
                     bg=fundo).pack(side="left", padx=(10, 8), pady=5)
            tk.Label(linha, text=nome_item, font=("Noto Sans", 13),
                     bg=fundo, fg="#1d1d1f").pack(side="left")
            try:
                st = os.stat(caminho)
                info = ("—" if os.path.isdir(caminho)
                        else _tamanho_legivel(st.st_size))
                info += "   " + datetime.datetime.fromtimestamp(
                    st.st_mtime).strftime("%d/%m/%Y")
            except Exception:
                info = ""
            tk.Label(linha, text=info, font=("Noto Sans", 11), bg=fundo,
                     fg="#8e8e93").pack(side="right", padx=14)
            for w in (linha,) + tuple(linha.winfo_children()):
                w.bind("<Button-1>", lambda e, c=caminho:
                       (estado.update(sel=c), desenhar()))
                w.bind("<Double-Button-1>", lambda e, c=caminho: abrir(c))
        rodape.config(text=f"{len(nomes)} itens")

    def ir(pasta):
        if pasta != estado["pasta"]:
            estado["historico"].append(estado["pasta"])
        os.makedirs(pasta, exist_ok=True)
        estado.update(pasta=pasta, sel=None, busca="")
        desenhar()

    def abrir(caminho):
        if os.path.isdir(caminho):
            ir(caminho)
        else:
            sh(f'xdg-open "{caminho}"')

    def voltar():
        if estado["historico"]:
            estado.update(pasta=estado["historico"].pop(), sel=None)
            desenhar()

    def nova_pasta():
        base = os.path.join(estado["pasta"], "Nova pasta")
        destino, i = base, 2
        while os.path.exists(destino):
            destino = f"{base} {i}"; i += 1
        os.makedirs(destino, exist_ok=True)
        estado["sel"] = destino; desenhar()

    BotaoIconeVidro(barra, FUNDO, "‹", voltar).pack(side="left", padx=3)
    BotaoIconeVidro(barra, FUNDO, "↑",
                    lambda: ir(os.path.dirname(estado["pasta"]) or "/")
                    ).pack(side="left", padx=3)
    titulo.pack(side="left", padx=12)
    busca_caixa, _busca = campo_busca(
        barra, FUNDO, "Buscar",
        lambda t: (estado.update(busca=t), desenhar()))
    busca_caixa.configure(width=200); busca_caixa.pack(side="right", padx=6)
    BotaoIconeVidro(barra, FUNDO, "📁", nova_pasta).pack(side="right", padx=3)
    botao(barra, "Abrir no Thunar",
          lambda: sh(f'GTK_CSD=0 thunar "{estado["pasta"]}"'),
          "#e8e8ed", "#1d1d1f").pack(side="right", padx=6)
    desenhar(); r.mainloop()

# ---------------- Atalhos ----------------
def app_atalhos():
    import tkinter as tk
    r = janela("Atalhos"); cabecalho(r,"Atalhos","Automações rápidas, um clique e pronto")
    grade = tk.Frame(r, bg="#f2f2f7"); grade.pack(fill="both",expand=True,padx=26,pady=12)
    acoes = [
      ("🎮 Modo Game","Emulador em primeiro plano",f'python3 "{PROJ}/apps/ajustes.py" --fifa'),
      ("🔍 Spotlight / Muse","Buscar e pedir pro agente",py("muse")),
      ("📸 Captura de tela","Salva em Imagens","scrot ~/Pictures/captura-$(date +%H%M%S).png || import -window root ~/Pictures/captura.png"),
      ("🔄 Atualizar sistema","Pesquisa o GitHub agora",f'"{PROJ}/atualizar-sistema.sh"'),
      ("🔒 Bloquear tela","Tela de bloqueio aurora",f'python3 "{PROJ}/apps/tela-bloqueio.py"'),
      ("🧹 Limpar cache","Libera memória","sync; rm -rf ~/.cache/thumbnails/* 2>/dev/null; true"),
      ("🌐 Abrir o Canva","Design em janela própria",f'"{PROJ}/abrir-canva"'),
      ("🖥️ Segunda tela","Configurar monitores",f'bash "{PROJ}/apps/multi-tela.sh"'),
      ("🎵 Spotify","Música em janela própria",web("spotify","https://open.spotify.com/")),
      ("✉️ Gmail","E-mail em janela própria",web("gmail","https://mail.google.com/")),
      ("▶️ YouTube","Vídeos em janela própria",web("youtube","https://www.youtube.com/")),
      ("🗺️ Maps","Mapas em janela própria",web("maps","https://www.google.com/maps")),
    ]
    for i,(t,s,cmd) in enumerate(acoes):
        f = tk.Frame(grade,bg="white",highlightbackground="#e3e3e8",highlightthickness=1)
        f.grid(row=i//3,column=i%3,sticky="nsew",padx=7,pady=7)
        grade.columnconfigure(i%3,weight=1); grade.rowconfigure(i//3,weight=1)
        tk.Label(f,text=t,font=("Noto Sans",14,"bold"),bg="white",fg="#1d1d1f").pack(anchor="w",padx=16,pady=(14,2))
        tk.Label(f,text=s,font=("Noto Sans",11),bg="white",fg="#6e6e73").pack(anchor="w",padx=16)
        botao(f,"Executar",lambda c=cmd: sh(c)).pack(anchor="w",padx=16,pady=14)
    r.mainloop()

# ---------------- Calendário ----------------
def app_calendario():
    import tkinter as tk
    r = janela("Calendário"); hoje = datetime.date.today()
    estado = {"ano":hoje.year,"mes":hoje.month}
    eventos = load_json("eventos.json",{})
    cab = cabecalho(r,"Calendário")
    titulo = tk.Label(r,font=("Noto Sans",18,"bold"),bg="#f2f2f7",fg="#1d1d1f")
    titulo.pack(pady=(4,8))
    grade = tk.Frame(r,bg="white",highlightbackground="#e3e3e8",highlightthickness=1)
    grade.pack(fill="both",expand=True,padx=26,pady=6)
    rodape = tk.Frame(r,bg="#f2f2f7"); rodape.pack(fill="x",padx=26,pady=14)
    entrada = tk.Entry(rodape,font=("Noto Sans",12),relief="flat",bg="white",
                       highlightthickness=1,highlightbackground="#d2d2d7")
    entrada.pack(side="left",fill="x",expand=True,ipady=8)
    entrada.insert(0,"Novo evento hoje…")
    def desenhar():
        for w in grade.winfo_children(): w.destroy()
        a,m = estado["ano"],estado["mes"]
        titulo.config(text=f"{calmod.month_name[m]} de {a}".replace(
            calmod.month_name[m], ["","Janeiro","Fevereiro","Março","Abril","Maio","Junho",
            "Julho","Agosto","Setembro","Outubro","Novembro","Dezembro"][m]))
        for i,d in enumerate(["dom","seg","ter","qua","qui","sex","sáb"]):
            tk.Label(grade,text=d,font=("Noto Sans",11,"bold"),bg="white",fg="#6e6e73").grid(row=0,column=i,pady=8)
            grade.columnconfigure(i,weight=1)
        for sem,semana in enumerate(calmod.monthcalendar(a,m)):
            grade.rowconfigure(sem+1,weight=1)
            for i,dia in enumerate(semana):
                if not dia: continue
                chave=f"{a}-{m:02d}-{dia:02d}"
                ev = eventos.get(chave,[])
                bg = "#0071e3" if (a,m,dia)==(hoje.year,hoje.month,hoje.day) else "white"
                fg = "white" if bg=="#0071e3" else "#1d1d1f"
                f=tk.Frame(grade,bg=bg); f.grid(row=sem+1,column=i,sticky="nsew",padx=3,pady=3)
                tk.Label(f,text=str(dia),font=("Noto Sans",14,"bold"),bg=bg,fg=fg).pack()
                if ev: tk.Label(f,text="• "+ev[0][:16],font=("Noto Sans",9),bg=bg,
                                fg=fg if bg!="#0071e3" else "white").pack()
    def mudar(delta):
        m=estado["mes"]+delta
        estado["ano"]+= (m-1)//12; estado["mes"]=(m-1)%12+1; desenhar()
    botao(rodape,"‹",lambda:mudar(-1),"#e8e8ed","#1d1d1f").pack(side="left",padx=(10,4))
    botao(rodape,"›",lambda:mudar(1),"#e8e8ed","#1d1d1f").pack(side="left")
    def add():
        t=entrada.get().strip()
        if t and t!="Novo evento hoje…":
            eventos.setdefault(hoje.isoformat(),[]).append(t)
            save_json("eventos.json",eventos); entrada.delete(0,"end"); desenhar()
    botao(rodape,"Adicionar hoje",add).pack(side="left",padx=10)
    desenhar(); r.mainloop()

# ---------------- Câmera ----------------
def app_camera():
    import tkinter as tk
    r = janela("Câmera"); cabecalho(r,"Câmera")
    c = cartao(r)
    tem = os.path.exists("/dev/video0")
    msg = ("Câmera encontrada. Toque em Abrir câmera." if tem else
           "Nenhuma câmera foi encontrada neste computador.\n\n"
           "No UTM SE do iPad a câmera não é passada pra máquina virtual, "
           "então aqui ela não aparece. Num PC com webcam, este app abre a câmera de verdade.")
    tk.Label(c,text="📷",font=("Noto Sans",64),bg="white").pack(pady=(50,10))
    tk.Label(c,text=msg,font=("Noto Sans",13),bg="white",fg="#1d1d1f",
             wraplength=620,justify="center").pack(padx=30)
    def abrir():
        for cmd in ["cheese","guvcview","ffplay -f v4l2 /dev/video0"]:
            if subprocess.call(f"command -v {cmd.split()[0]}",shell=True,
                               stdout=subprocess.DEVNULL)==0:
                sh(cmd); return
        sh("xdg-open https://webcamtests.com/")
    botao(c,"Abrir câmera",abrir).pack(pady=26)
    r.mainloop()

# ---------------- Galeria ----------------
def app_galeria():
    import tkinter as tk
    from PIL import Image, ImageTk
    r = janela("Galeria",980,640); cabecalho(r,"Galeria","Suas fotos e papéis de parede")
    pastas=[os.path.join(HOME,"Pictures"),os.path.join(HOME,"Pictures/papeis-de-parede"),
            os.path.join(PROJ,"assets")]
    arquivos=[]
    for p in pastas:
        if os.path.isdir(p):
            for n in sorted(os.listdir(p)):
                if n.lower().endswith((".jpg",".jpeg",".png",".webp")):
                    arquivos.append(os.path.join(p,n))
    canvas=tk.Canvas(r,bg="#f2f2f7",highlightthickness=0)
    canvas.pack(fill="both",expand=True,padx=20,pady=10)
    frame=tk.Frame(canvas,bg="#f2f2f7"); canvas.create_window((0,0),window=frame,anchor="nw")
    refs=[]
    def ampliar(caminho):
        top=tk.Toplevel(r); top.title(os.path.basename(caminho)); top.configure(bg="black"); top.resizable(True, True)
        im=Image.open(caminho); im.thumbnail((1100,700))
        ph=ImageTk.PhotoImage(im); refs.append(ph)
        tk.Label(top,image=ph,bg="black").pack()
    for i,caminho in enumerate(arquivos[:60]):
        try:
            im=Image.open(caminho); im.thumbnail((200,150))
            ph=ImageTk.PhotoImage(im); refs.append(ph)
        except Exception: continue
        b=tk.Button(frame,image=ph,relief="flat",bg="white",bd=0,cursor="hand2",
                    command=lambda c=caminho: ampliar(c))
        b.grid(row=i//4,column=i%4,padx=8,pady=8)
    if not arquivos:
        tk.Label(frame,text="Nenhuma foto ainda. Coloque imagens em Imagens.",
                 font=("Noto Sans",13),bg="#f2f2f7").pack(pady=40)
    frame.update_idletasks(); canvas.config(scrollregion=canvas.bbox("all"))
    r.mainloop()

# ---------------- Relógio (estilo macOS) ----------------
def app_relogio():
    """Relogio Mundial / Cronometro (com voltas) / Timer (anel de
    progresso, presets, aviso na Ilha Dinamica), abas segmentadas de
    vidro como no macOS."""
    import tkinter as tk, time
    from liquid import BotaoIconeVidro, SegmentadoVidro
    r = janela("Relógio", 860, 620)
    cab = tk.Frame(r, bg="#f2f2f7"); cab.pack(fill="x", padx=26, pady=(18, 4))
    tk.Label(cab, text="Relógio", font=("Noto Sans", 26, "bold"),
             bg="#f2f2f7", fg="#1d1d1f").pack(side="left")
    abas = SegmentadoVidro(cab, "#f2f2f7",
                           [("mundial", "Mundial"), ("crono", "Cronômetro"),
                            ("timer", "Timer")],
                           escolhido="mundial",
                           ao_mudar=lambda v: mostrar(v))
    abas.configure(width=380); abas.pack(side="right")
    corpo = cartao(r)
    paineis = {}
    for nome in ("mundial", "crono", "timer"):
        paineis[nome] = tk.Frame(corpo, bg="white")
    atual = ["mundial"]

    def mostrar(nome):
        paineis[atual[0]].pack_forget()
        paineis[nome].pack(fill="both", expand=True)
        atual[0] = nome

    # ---- Mundial ----
    pm = paineis["mundial"]
    grande = tk.Label(pm, font=("Noto Sans", 64, "bold"), bg="white",
                      fg="#1d1d1f"); grande.pack(pady=(28, 0))
    data = tk.Label(pm, font=("Noto Sans", 15), bg="white", fg="#6e6e73")
    data.pack(pady=(0, 18))
    cidades = [("São Paulo", -3), ("Nova York", -4), ("Londres", 0),
               ("Paris", 1), ("Tóquio", 9)]
    linhas_cidade = []
    for nome, _off in cidades:
        linha = tk.Frame(pm, bg="white"); linha.pack(fill="x", padx=70)
        ponto = tk.Label(linha, text="●", font=("Noto Sans", 12),
                         bg="white", fg="#ff9f0a"); ponto.pack(side="left")
        tk.Label(linha, text=nome, font=("Noto Sans", 15), bg="white",
                 fg="#1d1d1f").pack(side="left", padx=10)
        hora = tk.Label(linha, font=("Noto Sans", 22, "bold"), bg="white",
                        fg="#1d1d1f"); hora.pack(side="right")
        tk.Frame(pm, bg="#ececf1", height=1).pack(fill="x", padx=70, pady=4)
        linhas_cidade.append((ponto, hora))

    # ---- Cronômetro ----
    pc = paineis["crono"]
    mostrador = tk.Label(pc, text="00:00,00", font=("Noto Sans", 64, "bold"),
                         bg="white", fg="#1d1d1f")
    mostrador.pack(pady=(36, 10))
    crono = {"inicio": None, "acum": 0.0, "voltas": []}
    bar_c = tk.Frame(pc, bg="white"); bar_c.pack()
    voltas_txt = tk.Label(pc, text="", font=("Noto Sans", 13), bg="white",
                          fg="#6e6e73", justify="left")
    voltas_txt.pack(pady=16)

    def fmt_crono(t):
        return f"{int(t // 60):02d}:{int(t % 60):02d},{int(t * 100) % 100:02d}"

    def tempo_crono():
        return crono["acum"] + (time.time() - crono["inicio"]
                                if crono["inicio"] else 0)

    btn_crono = botao(bar_c, "Iniciar", lambda: alternar_crono())
    btn_crono.pack(side="left", padx=6)

    def alternar_crono():
        if crono["inicio"] is None:
            crono["inicio"] = time.time()
        else:
            crono["acum"] += time.time() - crono["inicio"]
            crono["inicio"] = None

    def volta():
        if crono["inicio"] is not None:
            crono["voltas"].append(tempo_crono())
            voltas_txt.config(text="\n".join(
                f"Volta {i + 1}   {fmt_crono(v)}"
                for i, v in enumerate(crono["voltas"][-6:])))

    botao(bar_c, "Volta", volta, "#e8e8ed", "#1d1d1f").pack(side="left", padx=6)
    botao(bar_c, "Zerar", lambda: (crono.update(inicio=None, acum=0.0,
                                                voltas=[]),
                                   voltas_txt.config(text="")),
          "#e8e8ed", "#1d1d1f").pack(side="left", padx=6)

    # ---- Timer ----
    pt = paineis["timer"]
    anel = tk.Canvas(pt, width=240, height=240, bg="white",
                     highlightthickness=0)
    anel.pack(pady=(18, 4))
    timer = {"total": 300, "restante": 300.0, "rodando": False,
             "fim": None, "avisou": False}
    presets = tk.Frame(pt, bg="white"); presets.pack(pady=6)
    for minutos in (1, 5, 10, 15, 30):
        botao(presets, f"{minutos} min",
              lambda m=minutos: definir_timer(m * 60),
              "#e8e8ed", "#1d1d1f").pack(side="left", padx=4)
    bar_t = tk.Frame(pt, bg="white"); bar_t.pack(pady=8)
    btn_timer = botao(bar_t, "Iniciar", lambda: alternar_timer())
    btn_timer.pack(side="left", padx=6)
    botao(bar_t, "Cancelar", lambda: definir_timer(timer["total"]),
          "#e8e8ed", "#1d1d1f").pack(side="left", padx=6)

    def definir_timer(segundos):
        timer.update(total=segundos, restante=float(segundos),
                     rodando=False, fim=None, avisou=False)

    def alternar_timer():
        if timer["rodando"]:
            timer["restante"] = max(0.0, timer["fim"] - time.time())
            timer["rodando"] = False
        else:
            if timer["restante"] <= 0:
                timer["restante"] = float(timer["total"])
            timer["fim"] = time.time() + timer["restante"]
            timer["rodando"] = True; timer["avisou"] = False

    def desenhar_anel():
        anel.delete("all")
        restante = (max(0.0, timer["fim"] - time.time())
                    if timer["rodando"] else timer["restante"])
        fracao = restante / timer["total"] if timer["total"] else 0
        anel.create_oval(18, 18, 222, 222, outline="#ececf1", width=14)
        if fracao > 0:
            anel.create_arc(18, 18, 222, 222, start=90,
                            extent=-360 * fracao, style="arc",
                            outline="#ff9f0a", width=14)
        anel.create_text(120, 112, text=fmt_crono(restante)[:5],
                         font=("Noto Sans", 44, "bold"), fill="#1d1d1f")
        anel.create_text(120, 152, text="restantes", font=("Noto Sans", 12),
                         fill="#8e8e93")
        if timer["rodando"] and restante <= 0 and not timer["avisou"]:
            timer["avisou"] = True; timer["rodando"] = False
            timer["restante"] = 0.0
            r.bell()
            try:  # aviso na Ilha Dinâmica, se ela estiver ligada
                sys.path.insert(0, os.path.join(PROJ, "apps"))
                import ilha
                ilha.enviar("timer", "Timer terminou", "Hora de voltar!")
            except Exception:
                pass

    def tick():
        agora = datetime.datetime.now()
        grande.config(text=agora.strftime("%H:%M:%S"))
        dias = ["segunda-feira", "terça-feira", "quarta-feira",
                "quinta-feira", "sexta-feira", "sábado", "domingo"]
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
                 "julho", "agosto", "setembro", "outubro", "novembro",
                 "dezembro"]
        data.config(text=f"{dias[agora.weekday()]}, {agora.day} de "
                         f"{meses[agora.month - 1]} de {agora.year}")
        utc = datetime.datetime.now(datetime.timezone.utc)
        for (ponto, hora), (_nome, off) in zip(linhas_cidade, cidades):
            local = utc + datetime.timedelta(hours=off)
            hora.config(text=local.strftime("%H:%M"))
            ponto.config(fg="#ff9f0a" if 6 <= local.hour < 18 else "#5e5ce6")
        mostrador.config(text=fmt_crono(tempo_crono()))
        desenhar_anel()
        r.after(100, tick)

    mostrar("mundial"); tick(); r.mainloop()

# ---------------- Clima (Open-Meteo, gratis, sem chave) ----------------
def app_clima():
    import tkinter as tk
    r=janela("Clima"); cabecalho(r,"Clima")
    topo=tk.Frame(r,bg="#f2f2f7"); topo.pack(fill="x",padx=26)
    entrada=tk.Entry(topo,font=("Noto Sans",13),relief="flat",bg="white",
                     highlightthickness=1,highlightbackground="#d2d2d7")
    entrada.pack(side="left",fill="x",expand=True,ipady=9); entrada.insert(0,"São Paulo")
    c=cartao(r)
    cidade=tk.Label(c,font=("Noto Sans",22,"bold"),bg="white",fg="#1d1d1f"); cidade.pack(pady=(34,0))
    temp=tk.Label(c,text="…",font=("Noto Sans",76,"bold"),bg="white",fg="#1d1d1f"); temp.pack()
    desc=tk.Label(c,font=("Noto Sans",14),bg="white",fg="#6e6e73"); desc.pack()
    dias=tk.Frame(c,bg="white"); dias.pack(pady=26)
    codigos={0:"Céu limpo ☀️",1:"Quase limpo 🌤️",2:"Parcialmente nublado ⛅",3:"Nublado ☁️",
             45:"Neblina 🌫️",48:"Neblina 🌫️",51:"Garoa 🌦️",53:"Garoa 🌦️",55:"Garoa 🌦️",
             61:"Chuva 🌧️",63:"Chuva 🌧️",65:"Chuva forte 🌧️",80:"Pancadas 🌦️",
             81:"Pancadas 🌧️",82:"Pancadas fortes ⛈️",95:"Tempestade ⛈️"}
    def buscar():
        nome=entrada.get().strip() or "São Paulo"
        desc.config(text="Buscando…")
        def trabalho():
            try:
                q=urllib.parse.quote(nome)
                with urllib.request.urlopen(
                    f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=1&language=pt",timeout=12) as resp:
                    geo=json.load(resp)["results"][0]
                url=("https://api.open-meteo.com/v1/forecast?"
                     f"latitude={geo['latitude']}&longitude={geo['longitude']}"
                     "&current=temperature_2m,weather_code,relative_humidity_2m,wind_speed_10m"
                     "&daily=temperature_2m_max,temperature_2m_min,weather_code"
                     "&timezone=auto&forecast_days=5")
                with urllib.request.urlopen(url,timeout=12) as resp: dados=json.load(resp)
                atual=dados["current"]; diario=dados["daily"]
                def mostrar():
                    cidade.config(text=f"{geo['name']}, {geo.get('country','')}")
                    temp.config(text=f"{round(atual['temperature_2m'])}°")
                    desc.config(text=f"{codigos.get(atual['weather_code'],'—')}  ·  "
                        f"Umidade {atual['relative_humidity_2m']}%  ·  Vento {round(atual['wind_speed_10m'])} km/h")
                    for w in dias.winfo_children(): w.destroy()
                    for i in range(5):
                        f=tk.Frame(dias,bg="#f2f2f7"); f.pack(side="left",padx=6,ipadx=12,ipady=10)
                        d=datetime.date.fromisoformat(diario["time"][i])
                        tk.Label(f,text=["seg","ter","qua","qui","sex","sáb","dom"][d.weekday()],
                                 font=("Noto Sans",11,"bold"),bg="#f2f2f7",fg="#6e6e73").pack()
                        tk.Label(f,text=codigos.get(diario["weather_code"][i],"—").split()[-1],
                                 font=("Noto Sans",18),bg="#f2f2f7").pack()
                        tk.Label(f,text=f"{round(diario['temperature_2m_min'][i])}° / {round(diario['temperature_2m_max'][i])}°",
                                 font=("Noto Sans",12,"bold"),bg="#f2f2f7").pack()
                r.after(0,mostrar)
            except Exception:
                r.after(0,lambda: desc.config(text="Sem internet ou cidade não encontrada. Tente de novo."))
        threading.Thread(target=trabalho,daemon=True).start()
    botao(topo,"Buscar",buscar).pack(side="left",padx=(10,0))
    entrada.bind("<Return>",lambda e: buscar())
    buscar(); r.mainloop()

# ---------------- Traduzir (MyMemory, gratis) ----------------
def app_traduzir():
    import tkinter as tk
    r=janela("Traduzir"); cabecalho(r,"Traduzir","Português ⇄ Inglês, grátis")
    c=cartao(r)
    idiomas={"Português":"pt","Inglês":"en","Espanhol":"es","Francês":"fr","Alemão":"de","Japonês":"ja"}
    estado={"de":"pt","para":"en"}
    bar=tk.Frame(c,bg="white"); bar.pack(fill="x",padx=20,pady=16)
    rotulo=tk.Label(bar,text="Português  →  Inglês",font=("Noto Sans",14,"bold"),bg="white")
    rotulo.pack(side="left")
    def trocar():
        estado["de"],estado["para"]=estado["para"],estado["de"]
        nomes={v:k for k,v in idiomas.items()}
        rotulo.config(text=f"{nomes[estado['de']]}  →  {nomes[estado['para']]}")
    botao(bar,"⇄ Trocar",trocar,"#e8e8ed","#1d1d1f").pack(side="right")
    origem=tk.Text(c,font=("Noto Sans",16),height=5,relief="flat",bg="#f2f2f7",wrap="word",padx=14,pady=12)
    origem.pack(fill="x",padx=20); origem.insert("1.0","Olá, tudo bem?")
    destino=tk.Text(c,font=("Noto Sans",16),height=5,relief="flat",bg="#eef6ff",wrap="word",padx=14,pady=12)
    destino.pack(fill="x",padx=20,pady=14)
    def traduzir():
        texto=origem.get("1.0","end").strip()
        if not texto: return
        destino.delete("1.0","end"); destino.insert("1.0","Traduzindo…")
        def trabalho():
            resultado=None
            q=urllib.parse.quote(texto)
            # servico gratuito 1: Google Translate (endpoint publico)
            try:
                url=("https://translate.googleapis.com/translate_a/single"
                     f"?client=gtx&sl={estado['de']}&tl={estado['para']}&dt=t&q={q}")
                req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
                with urllib.request.urlopen(req,timeout=15) as resp: dados=json.load(resp)
                resultado="".join(p[0] for p in dados[0] if p[0]) or None
            except Exception: pass
            # servico gratuito 2: MyMemory
            if not resultado:
                try:
                    url=(f"https://api.mymemory.translated.net/get?q={q}"
                         f"&langpair={estado['de']}|{estado['para']}")
                    with urllib.request.urlopen(url,timeout=15) as resp: dados=json.load(resp)
                    t=dados["responseData"]["translatedText"]
                    resultado=None if "MYMEMORY WARNING" in t else t
                except Exception: pass
            if not resultado:
                resultado=("Os servicos gratuitos de traducao nao responderam agora "
                           "(limite do dia ou sem internet). Tente de novo mais tarde.")
            r.after(0,lambda:(destino.delete("1.0","end"),destino.insert("1.0",resultado)))
        threading.Thread(target=trabalho,daemon=True).start()
    botao(c,"Traduzir",traduzir).pack(pady=(0,20))
    traduzir(); r.mainloop()

# ---------------- Telefone ----------------
def app_telefone():
    import tkinter as tk
    r=janela("Telefone",560,680); cabecalho(r,"Telefone")
    numero=tk.Label(r,text="",font=("Noto Sans",30,"bold"),bg="#f2f2f7",fg="#1d1d1f")
    numero.pack(pady=10)
    grade=tk.Frame(r,bg="#f2f2f7"); grade.pack()
    for i,tecla in enumerate("123456789*0#"):
        b=tk.Button(grade,text=tecla,font=("Noto Sans",20,"bold"),bg="white",fg="#1d1d1f",
                    relief="flat",width=5,height=2,cursor="hand2",bd=0,
                    command=lambda t=tecla: numero.config(text=numero.cget("text")+t))
        b.grid(row=i//3,column=i%3,padx=8,pady=8)
    aviso=tk.Label(r,text="Este computador não tem chip de celular: no UTM SE do iPad "
                   "não dá pra fazer ligação de telefone comum.\nUse as chamadas pela internet abaixo:",
                   font=("Noto Sans",12),bg="#f2f2f7",fg="#6e6e73",wraplength=480,justify="center")
    aviso.pack(pady=16)
    bar=tk.Frame(r,bg="#f2f2f7"); bar.pack(pady=(0,20))
    botao(bar,"WhatsApp",lambda: sh(web("whatsapp","https://web.whatsapp.com/")),"#25d366").pack(side="left",padx=5)
    botao(bar,"Telegram",lambda: sh(web("telegram","https://web.telegram.org/")),"#229ed9").pack(side="left",padx=5)
    botao(bar,"Apagar",lambda: numero.config(text=numero.cget("text")[:-1]),"#e8e8ed","#1d1d1f").pack(side="left",padx=5)
    r.mainloop()

# ---------------- Unity ----------------
def app_unity():
    import tkinter as tk
    r=janela("Unity"); cabecalho(r,"Unity","Criar jogos em 3D")
    c=cartao(r)
    tk.Label(c,text="⬛",font=("Noto Sans",54),bg="white").pack(pady=(40,6))
    tk.Label(c,text="O Unity Hub tem versão oficial pra Linux e instala por aqui.\n"
             "Ele é grande (o Hub tem centenas de MB e o editor, vários GB),\n"
             "então não vem dentro do sistema: instala quando você quiser, no Wi-Fi.\n"
             "No UTM SE do iPad ele fica bem lento; num PC roda melhor.",
             font=("Noto Sans",13),bg="white",fg="#1d1d1f",justify="center").pack(padx=30)
    bar=tk.Frame(c,bg="white"); bar.pack(pady=28)
    import shutil
    hub = shutil.which("unityhub") or (
        os.path.join(HOME, ".local/unity/UnityHub.AppImage")
        if os.path.exists(os.path.join(HOME, ".local/unity/UnityHub.AppImage"))
        else None)
    if hub:  # ja instalado: abre direto, sem passar pelo instalador
        botao(bar,"Abrir o Unity Hub",lambda: sh(f'"{hub}"')).pack(side="left",padx=6)
    else:
        botao(bar,"Instalar o Unity Hub",lambda: sh(
            f'xfce4-terminal --hold -e bash "{PROJ}/instalar-unity.sh"')).pack(side="left",padx=6)
    botao(bar,"Aprender Unity (web)",lambda: sh(
        web("unity-learn","https://learn.unity.com/")),"#e8e8ed","#1d1d1f").pack(side="left",padx=6)
    r.mainloop()

# ---------------- Biblioteca de Aplicativos ----------------
def app_biblioteca():
    """Biblioteca de Aplicativos estilo App Library do iOS: busca no
    topo, grupos por categoria com os icones originais, Sugestoes com
    os recentes. Substitui a antiga aba de apps (Launchpad)."""
    import tkinter as tk
    r = janela("Biblioteca de Aplicativos", 1060, 700)
    r.configure(bg="#0d1626")
    tk.Label(r, text="Biblioteca de Aplicativos", font=("Noto Sans", 26, "bold"),
             bg="#0d1626", fg="white").pack(pady=(22, 10))
    busca_fundo = tk.Canvas(r, height=46, bg="#0d1626",
                            highlightthickness=0, bd=0)
    busca_fundo.pack(fill="x", padx=120)
    def _pilula_busca(e):
        from liquid import _rr
        busca_fundo.delete("pilula")
        _rr(busca_fundo, 1, 1, e.width - 1, 45, 22, fill="#1c2a44",
            outline="#3a4f78", tags="pilula")
        _rr(busca_fundo, 8, 3, e.width - 8, 18, 8, fill="#26365a",
            outline="", tags="pilula")
    busca_fundo.bind("<Configure>", _pilula_busca)
    busca = tk.Entry(busca_fundo, font=("Noto Sans", 14), relief="flat",
                     bg="#1c2a44", fg="white", insertbackground="white",
                     bd=0, highlightthickness=0)
    busca_fundo.create_window(26, 23, window=busca, anchor="w", width=760)
    busca.insert(0, "🔍  Buscar na biblioteca")
    busca.bind("<FocusIn>", lambda e: busca.delete(0, "end")
               if busca.get().startswith("🔍") else None)
    busca.focus_set()
    tela = tk.Canvas(r, bg="#0d1626", highlightthickness=0)
    barra = tk.Scrollbar(r, orient="vertical", command=tela.yview)
    corpo = tk.Frame(tela, bg="#0d1626")
    corpo.bind("<Configure>",
               lambda e: tela.configure(scrollregion=tela.bbox("all")))
    tela.create_window((0, 0), window=corpo, anchor="nw", width=1000)
    tela.configure(yscrollcommand=barra.set)
    tela.pack(side="left", fill="both", expand=True, padx=(30, 0), pady=14)
    barra.pack(side="right", fill="y", pady=14)
    refs = []

    def celula(pai, chave, linha, coluna):
        nome, _c, cmd, _t = APP_BY_KEY[chave]
        f = tk.Frame(pai, bg="#16233c", highlightbackground="#2e4468",
                     highlightthickness=1)
        f.grid(row=linha, column=coluna, sticky="nsew", padx=6, pady=6)
        ph = icone_app(chave, 56)
        if ph:
            refs.append(ph)
            tk.Button(f, image=ph, relief="flat", bg="#16233c", bd=0,
                      cursor="hand2", highlightthickness=0,
                      activebackground="#16233c",
                      command=lambda c=chave: (abrir_app(c), r.destroy())).pack(pady=(12, 2))
        else:
            tk.Button(f, text=nome[0], font=("Noto Sans", 26, "bold"),
                      relief="flat", bg="#16233c", fg="white", bd=0,
                      cursor="hand2",
                      command=lambda c=chave: (abrir_app(c), r.destroy())).pack(pady=(12, 2))
        tk.Label(f, text=nome, font=("Noto Sans", 10, "bold"), bg="#16233c",
                 fg="white").pack(pady=(0, 10))

    def desenhar(*_):
        for w in corpo.winfo_children():
            w.destroy()
        q = busca.get().strip().lower()
        if q.startswith("🔍"):
            q = ""
        if q:  # busca: um grupo so com o que casou
            achados = [a[1] for a in APPS
                       if q in a[0].lower() or q in a[1]
                       or q in CATEGORIA_DE.get(a[1], "").lower()]
            grupos = [("Resultados", achados)] if achados else []
            if not achados:
                tk.Label(corpo, text="Nenhum aplicativo encontrado.",
                         font=("Noto Sans", 13), bg="#0d1626",
                         fg="#aebad0").pack(pady=40)
        else:
            sugestoes = recentes() or ["spotify", "canva", "notas",
                                       "youtube", "jogos", "muse"]
            grupos = [("Sugestões", sugestoes[:6])] + \
                     [(g, c) for g, c in CATEGORIAS if c]
        for grupo, chaves in grupos:
            tk.Label(corpo, text=grupo, font=("Noto Sans", 16, "bold"),
                     bg="#0d1626", fg="white").pack(anchor="w", padx=8,
                                                     pady=(14, 2))
            grade = tk.Frame(corpo, bg="#0d1626")
            grade.pack(fill="x", padx=2)
            for col in range(6):
                grade.columnconfigure(col, weight=1, minsize=150)
            for i, chave in enumerate(chaves):
                celula(grade, chave, i // 6, i % 6)
        corpo.update_idletasks()
        tela.configure(scrollregion=tela.bbox("all"))

    busca.bind("<KeyRelease>", desenhar)
    r.bind("<Escape>", lambda e: r.destroy())
    desenhar()
    r.mainloop()

# nome antigo continua funcionando, mas abre a Biblioteca
app_launchpad = app_biblioteca

# ---------------- Muse: Spotlight + agente ----------------
MUSE_CONF = os.path.join(CONF, "muse.json")
def muse_config():
    try:
        with open(MUSE_CONF, encoding="utf-8") as f: return json.load(f)
    except Exception:
        return {"modo":"offline","provedor":"groq","chave":"","modelo_local":"llama3.2:1b"}

def muse_salvar(cfg):
    with open(MUSE_CONF,"w",encoding="utf-8") as f: json.dump(cfg,f,ensure_ascii=False,indent=1)
    os.chmod(MUSE_CONF,0o600)

SINONIMOS = {"ajustes":"ajustes","configuracoes":"ajustes","configurações":"ajustes",
 "arquivo":"arquivos","arquivos":"arquivos","foto":"galeria","fotos":"galeria",
 "musica":"spotify","música":"spotify","jogo":"jogos","jogos":"jogos","games":"jogos",
 "mapa":"maps","mapas":"maps","email":"gmail","e-mail":"gmail","correio":"gmail",
 "navegador":"firefox","internet":"firefox","video":"youtube","vídeo":"youtube",
 "videos":"youtube","desenho":"canva","design":"canva","nota":"notas",
 "lembrete":"lembretes","calendario":"calendario","calendário":"calendario",
 "calculadora":"calculadora","relogio":"relogio","relógio":"relogio",
 "tempo":"clima","clima":"clima","tradutor":"traduzir","traduzir":"traduzir",
 "camera":"camera","câmera":"camera","telefone":"telefone","terminal":"terminal",
 "unity":"unity","chatgpt":"chatgpt","chat":"chatgpt","spotify":"spotify",
 "youtube":"youtube","gmail":"gmail","canva":"canva","firefox":"firefox",
 "atalhos":"atalhos","notas":"notas","galeria":"galeria","muse":"muse",
 "airdrop":"airdrop","localsend":"airdrop","arquivo pelo wifi":"airdrop"}

def agente_offline(texto):
    """Agente basico que funciona sem chave e sem download. Retorna resposta."""
    t = texto.strip().lower()
    # abrir app
    m = re.match(r"(?:abre|abrir|abra|inicia|iniciar|roda|rodar|liga|ligar)\s+(?:o\s+|a\s+)?(.+)", t)
    alvo = m.group(1).strip() if m else None
    if alvo:
        chave = SINONIMOS.get(alvo) or SINONIMOS.get(alvo.split()[0])
        if chave and chave != "muse":
            nome = abrir_app(chave)
            return f"Abrindo {nome} pra você. ✅"
    if t in SINONIMOS and SINONIMOS[t] != "muse":
        return f"Abrindo {abrir_app(SINONIMOS[t])} pra você. ✅"
    # calculo
    expr = re.sub(r"^(quanto\s+(é|e)\s+|quanto\s+|calcula\s+|calcular\s+|calcule\s+)","",t)
    expr = expr.replace("x","*").replace("×","*").replace("÷","/").replace(",",".").strip(" ?")
    if re.fullmatch(r"[0-9\.\+\-\*/\(\) ]+", expr) and re.search(r"[\+\-\*/]", expr):
        try:
            valor = eval(expr, {"__builtins__":{}}, {})
            return f"{expr.replace('*','×').replace('/','÷')} = {valor:g}" if isinstance(valor,(int,float)) else str(valor)
        except Exception: pass
    if "hora" in t and ("que" in t or "quantas" in t):
        return "Agora são " + datetime.datetime.now().strftime("%H:%M") + ". 🕐"
    if "dia" in t and ("hoje" in t or "que" in t):
        dias=["segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado","domingo"]
        h=datetime.date.today()
        return f"Hoje é {dias[h.weekday()]}, {h.strftime('%d/%m/%Y')}. 📅"
    m = re.match(r"(?:lembra|lembrete|me lembra)(?:\s+de)?\s+(.+)", t)
    if m:
        lembretes = load_json("lembretes-muse.json",[])
        lembretes.append({"texto":m.group(1),"quando":datetime.datetime.now().isoformat()})
        save_json("lembretes-muse.json",lembretes)
        return f"Anotado! Vou te lembrar de: {m.group(1)} 📌 (fica salvo no app Lembretes)"
    m = re.match(r"(?:pesquisa|pesquisar|procura|procurar|busca|buscar)\s+(.+)", t)
    if m:
        q=urllib.parse.quote(m.group(1))
        sh(web("busca", f"https://www.google.com/search?q={q}"))
        return f"Pesquisando “{m.group(1)}” na web pra você. 🔍"
    if "clima" in t or "tempo" in t and "vai" in t:
        abrir_app("clima"); return "Abrindo o Clima pra você ver a previsão. 🌤️"
    if any(p in t for p in ["memória","memoria","ram","espaço","espaco","armazenamento"]):
        try:
            mem=open("/proc/meminfo").read()
            total=int(re.search(r"MemTotal:\s+(\d+)",mem).group(1))//1024
            livre=int(re.search(r"MemAvailable:\s+(\d+)",mem).group(1))//1024
            st=os.statvfs(HOME); disco=st.f_bavail*st.f_frsize//(1024**3)
            return f"RAM: {livre} MB livres de {total} MB. Disco livre: {disco} GB. 💾"
        except Exception: pass
    if "atualiz" in t:
        sh(f'"{PROJ}/atualizar-sistema.sh"')
        return "Pesquisando atualização no GitHub agora. 🔄"
    if any(p in t for p in ["oi","olá","ola","e aí","e ai"]) and len(t)<12:
        return "Oi, Gustavo! Sou o Muse, seu agente. Peça pra abrir um app, calcular, pesquisar ou anotar um lembrete. 😊"
    if "quem é você" in t or "quem e voce" in t or "seu nome" in t:
        return "Sou o Muse, o agente do Computador Retrô. Funciono offline, na nuvem com sua chave grátis, ou local com modelo baixado. 🤖"
    if "obrigado" in t or "valeu" in t:
        return "De nada, mano! Precisando, é só chamar. 💪"
    return None

def agente_nuvem(texto, cfg):
    chave=cfg.get("chave","").strip()
    if not chave: return None
    prov=cfg.get("provedor","groq")
    sistema=("Você é o Muse, agente amigável do Computador Retrô do Gustavo. "
             "Responda em português, curto e direto.")
    try:
        if prov=="gemini":
            url=("https://generativelanguage.googleapis.com/v1beta/models/"
                 f"gemini-2.0-flash:generateContent?key={chave}")
            corpo=json.dumps({"contents":[{"parts":[{"text":sistema+"\n"+texto}]}]}).encode()
            req=urllib.request.Request(url,data=corpo,headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=30) as r: d=json.load(r)
            return d["candidates"][0]["content"]["parts"][0]["text"].strip()
        base,modelo = (("https://api.groq.com/openai/v1/chat/completions","llama-3.3-70b-versatile")
                       if prov=="groq" else
                       ("https://openrouter.ai/api/v1/chat/completions","meta-llama/llama-3.3-70b-instruct:free"))
        corpo=json.dumps({"model":modelo,"messages":[
            {"role":"system","content":sistema},{"role":"user","content":texto}]}).encode()
        req=urllib.request.Request(base,data=corpo,headers={
            "Content-Type":"application/json","Authorization":f"Bearer {chave}"})
        with urllib.request.urlopen(req,timeout=30) as r: d=json.load(r)
        return d["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"Não consegui falar com a nuvem ({type(e).__name__}). Confira a chave e a internet, ou use o modo offline."

def agente_local(texto, cfg):
    try:
        corpo=json.dumps({"model":cfg.get("modelo_local","llama3.2:1b"),
                          "prompt":texto,"stream":False}).encode()
        req=urllib.request.Request("http://localhost:11434/api/generate",data=corpo,
                                   headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=120) as r: d=json.load(r)
        return d.get("response","").strip() or None
    except Exception:
        return ("O modelo local ainda não está rodando. Abra Configurar Muse e "
                "toque em Instalar modelo local, ou use o modo offline/nuvem.")

def muse_responder(texto):
    # v10.2: agente autonomo (plano + execucao) primeiro, em qualquer modo
    try:
        import agente
        _etapas, resumo = agente.executar(texto)
        if resumo:
            return resumo
    except Exception:
        pass
    r = agente_offline(texto)
    if r: return r
    cfg = muse_config()
    if cfg.get("modo")=="nuvem":
        return agente_nuvem(texto,cfg) or "Cole sua chave grátis em Configurar Muse pra eu responder na nuvem."
    if cfg.get("modo")=="local":
        return agente_local(texto,cfg)
    return ("No modo offline eu abro apps, calculo, pesquiso, anoto lembretes e mostro "
            "hora/data/memória. Pra conversar de verdade, configure a nuvem grátis ou o "
            "modelo local em Configurar Muse. 🤖")

def _arquivos_busca(q, limite=5):
    """Arquivos do usuario que casam com a busca (pastas comuns)."""
    achados = []
    for pasta in ("Documents", "Pictures", "Downloads", "Desktop"):
        base = os.path.join(HOME, pasta)
        for raiz, dirs, arquivos in os.walk(base):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            if raiz.count(os.sep) - base.count(os.sep) > 2:
                dirs[:] = []
            for nome in arquivos:
                if q in nome.lower():
                    achados.append(os.path.join(raiz, nome))
                    if len(achados) >= limite:
                        return achados
    return achados

def app_spotlight():
    """Spotlight escorado na lateral da tela (v10.2, pedido do
    Gustavo): painel de vidro deslizando da borda direita, busca
    estilo Apple + resultados + chat com o Muse agente, que mostra
    o plano em etapas e executa sozinho (confirmacao so para apagar,
    instalar pacote e enviar). Setas navegam, Enter abre/pede,
    Esc fecha. Ctrl+Espaco abre."""
    import tkinter as tk
    r = tk.Tk(); r.title("Spotlight")
    try:
        r.attributes("-type", "splash")
    except Exception:
        r.overrideredirect(True)
    r.attributes("-topmost", True)
    try: r.attributes("-alpha", 0.98)
    except Exception: pass
    tela_w, tela_h = r.winfo_screenwidth(), r.winfo_screenheight()
    largura = 430
    altura = tela_h - 24
    destino_x = tela_w - largura - 12
    estado = {"x": tela_w + 10}
    r.geometry(f"{largura}x{altura}+{estado['x']}+12")
    FUNDO, LINHA, TEXTO, SUB, SEL = "#f2f2f7", "#dcdce6", "#1d1d1f", "#6e6e73", "#0a84ff"
    r.configure(bg=FUNDO)

    def deslizar():
        estado["x"] += (destino_x - estado["x"]) * 0.28
        if abs(destino_x - estado["x"]) < 2:
            estado["x"] = destino_x
        r.geometry(f"{largura}x{altura}+{int(estado['x'])}+12")
        if estado["x"] != destino_x:
            r.after(16, deslizar)
    r.after(30, deslizar)

    topo = tk.Frame(r, bg=FUNDO); topo.pack(fill="x", padx=20, pady=(20, 6))
    tk.Label(topo, text="✦ Spotlight", font=("Noto Sans", 13, "bold"),
             bg=FUNDO, fg=SUB).pack(side="left")
    tk.Label(topo, text="Esc fecha", font=("Noto Sans", 10),
             bg=FUNDO, fg=SUB).pack(side="right")
    caixa = tk.Frame(r, bg="white", highlightbackground=LINHA,
                     highlightthickness=1)
    caixa.pack(fill="x", padx=18, pady=6)
    tk.Label(caixa, text="🔍", font=("Noto Sans", 16), bg="white",
             fg=SUB).pack(side="left", padx=(10, 2), pady=8)
    entrada = tk.Entry(caixa, font=("Noto Sans", 16), relief="flat",
                       bg="white", fg=TEXTO, insertbackground=TEXTO, bd=0,
                       highlightthickness=0)
    entrada.pack(side="left", fill="x", expand=True, padx=6)
    entrada.insert(0, "Buscar ou pedir pro Muse…")
    entrada.config(fg=SUB)
    def focar(_e=None):
        if entrada.get().startswith("Buscar ou pedir"):
            entrada.delete(0, "end"); entrada.config(fg=TEXTO)
    entrada.bind("<FocusIn>", focar)
    entrada.focus_set()
    tk.Label(r, text="Ex.: “cria um projeto PES27 e me lembra de treinar”",
             font=("Noto Sans", 10), bg=FUNDO, fg=SUB).pack(
                 anchor="w", padx=22, pady=(2, 4))
    lista = tk.Frame(r, bg=FUNDO)
    lista.pack(fill="both", expand=True, padx=10, pady=6)
    refs, itens, sel = [], [], [0]

    def fechar(*_):
        r.destroy()

    def limpar():
        for w in lista.winfo_children(): w.destroy()
        itens.clear()

    def executar(item):
        tipo, alvo = item
        if tipo == "app":
            fechar(); abrir_app(alvo)
        elif tipo == "arquivo":
            fechar(); sh(f'xdg-open "{alvo}"')
        elif tipo == "acao":
            perguntar_muse(entrada.get().strip())

    def mostrar_plano(texto, confirmar=False):
        """Muse agente: plano em etapas com progresso ao vivo."""
        import agente
        limpar()
        tk.Label(lista, text="✦ Muse trabalhando pra você",
                 font=("Noto Sans", 13, "bold"), bg=FUNDO,
                 fg=TEXTO).pack(anchor="w", padx=12, pady=(6, 2))
        tk.Label(lista, text=f"“{texto}”", font=("Noto Sans", 11),
                 bg=FUNDO, fg=SUB, wraplength=370,
                 justify="left").pack(anchor="w", padx=12, pady=(0, 8))
        linhas = {}
        etapas_prev = agente.montar_plano(texto)
        for e in etapas_prev:
            rot = tk.Label(lista, text=f"•  {e.titulo}",
                           font=("Noto Sans", 12), bg=FUNDO, fg=TEXTO,
                           wraplength=370, justify="left", anchor="w")
            rot.pack(fill="x", padx=12, pady=3)
            linhas[e.titulo] = rot
        resumo_rot = tk.Label(lista, text="", font=("Noto Sans", 12),
                              bg="white", fg=TEXTO, wraplength=360,
                              justify="left", anchor="w",
                              highlightbackground=LINHA,
                              highlightthickness=1)
        resumo_rot.pack(fill="x", padx=12, pady=10, ipadx=10, ipady=8)
        botao_conf = [None]

        def progresso(etapa):
            icone = {"fazendo": "⏳", "feito": "✅", "esperando": "⏸",
                     "erro": "❌"}.get(etapa.estado, "•")
            def aplicar():
                rot = linhas.get(etapa.titulo)
                if rot:
                    rot.config(text=f"{icone}  {etapa.titulo}")
            r.after(0, aplicar)

        def trabalho():
            _etapas, resumo = agente.executar(
                texto, confirmar=confirmar, progresso=progresso)
            def aplicar():
                resumo_rot.config(text=resumo or "Pronto!")
                if resumo and "confirmacao" in resumo and not confirmar:
                    b = botao(lista, "Confirmar e fazer",
                              lambda: mostrar_plano(texto, confirmar=True))
                    b.pack(padx=12, pady=4)
                    botao_conf[0] = b
            r.after(0, aplicar)
        threading.Thread(target=trabalho, daemon=True).start()

    def perguntar_muse(texto):
        import agente
        if agente.montar_plano(texto):
            mostrar_plano(texto)
            return
        limpar()
        tk.Label(lista, text="✦ Muse", font=("Noto Sans", 12, "bold"),
                 bg=FUNDO, fg=SUB).pack(anchor="w", padx=12, pady=(4, 2))
        resp = tk.Label(lista, text="Pensando…", font=("Noto Sans", 13),
                        bg=FUNDO, fg=TEXTO, wraplength=370, justify="left")
        resp.pack(anchor="w", padx=12, pady=(0, 10))
        def trabalho():
            resposta = muse_responder(texto)
            r.after(0, lambda: resp.config(text=resposta))
        threading.Thread(target=trabalho, daemon=True).start()

    def desenhar(*_):
        limpar(); sel[0] = 0
        q = entrada.get().strip().lower()
        if q.startswith("buscar ou pedir"): q = ""
        linhas = []
        if q:
            for nome, chave, _cmd, _t in APPS:
                if q in nome.lower() or q in chave:
                    linhas.append(("Aplicativos", nome,
                                   CATEGORIA_DE.get(chave, "Aplicativo"),
                                   chave, ("app", chave)))
            for caminho in _arquivos_busca(q):
                linhas.append(("Arquivos", os.path.basename(caminho),
                               os.path.dirname(caminho).replace(HOME, "~"),
                               "arquivos", ("arquivo", caminho)))
            linhas.append(("Muse agente",
                           f"Pedir ao Muse: “{entrada.get().strip()}”",
                           "Ele faz sozinho, com plano na tela", "muse",
                           ("acao", None)))
        else:
            for chave in (recentes() or ["spotify", "canva", "notas",
                                         "jogos"])[:5]:
                linhas.append(("Sugestões", APP_BY_KEY[chave][0],
                               CATEGORIA_DE.get(chave, ""), chave,
                               ("app", chave)))
            linhas.append(("Muse agente", "Criar um projeto PES27",
                           "O Muse cria o jogo e roda o teste", "muse",
                           ("acao", None)))
        categoria_atual = None
        for categoria, rotulo, sub, chave_icone, item in linhas[:12]:
            if categoria != categoria_atual:
                categoria_atual = categoria
                tk.Label(lista, text=categoria.upper(),
                         font=("Noto Sans", 10, "bold"), bg=FUNDO,
                         fg=SUB).pack(anchor="w", padx=12, pady=(10, 2))
            indice = len(itens); itens.append(item)
            linha = tk.Frame(lista, bg=FUNDO, cursor="hand2")
            linha.pack(fill="x", padx=4)
            ph = icone_app(chave_icone, 34)
            if ph:
                refs.append(ph)
                ic = tk.Label(linha, image=ph, bg=FUNDO)
            else:
                ic = tk.Label(linha, text="●", font=("Noto Sans", 16),
                              bg=FUNDO, fg=SUB)
            ic.pack(side="left", padx=(8, 10), pady=4)
            caixa2 = tk.Frame(linha, bg=FUNDO)
            caixa2.pack(side="left", fill="x", expand=True)
            t1 = tk.Label(caixa2, text=rotulo, font=("Noto Sans", 13),
                          bg=FUNDO, fg=TEXTO, anchor="w",
                          wraplength=320, justify="left")
            t1.pack(anchor="w")
            t2 = tk.Label(caixa2, text=sub, font=("Noto Sans", 10),
                          bg=FUNDO, fg=SUB, anchor="w")
            t2.pack(anchor="w")
            linha._pecas = (linha, ic, caixa2, t1, t2)
            def clicar(_e, i=indice):
                if itens[i][0] == "acao" and not entrada.get().strip() \
                        or entrada.get().startswith("Buscar ou pedir"):
                    mostrar_plano("cria um projeto PES27 e me lembra de "
                                  "treinar o time")
                else:
                    executar(itens[i])
            for w in linha._pecas:
                w.bind("<Button-1>", clicar)
                w.bind("<Enter>", lambda _e, i=indice: selecionar(i))
        destacar()

    def destacar():
        linhas = [w for w in lista.winfo_children()
                  if hasattr(w, "_pecas")]
        for i, linha in enumerate(linhas):
            cor = SEL if i == sel[0] else FUNDO
            for w in linha._pecas:
                w.configure(bg=cor)
            linha._pecas[3].configure(
                fg="white" if i == sel[0] else TEXTO)
            linha._pecas[4].configure(
                fg="#d6e9ff" if i == sel[0] else SUB)

    def selecionar(i):
        if itens:
            sel[0] = max(0, min(i, len(itens) - 1)); destacar()

    def mover(delta):
        selecionar(sel[0] + delta)
        return "break"

    def confirmar(_e=None):
        texto = entrada.get().strip()
        if itens and sel[0] < len(itens) and \
                not texto.startswith("Buscar ou pedir"):
            executar(itens[sel[0]])
        elif texto and not texto.startswith("Buscar ou pedir"):
            perguntar_muse(texto)
        return "break"

    entrada.bind("<KeyRelease>", lambda e: desenhar()
                 if e.keysym not in ("Up", "Down", "Return", "Escape")
                 else None)
    r.bind("<Up>", lambda e: mover(-1))
    r.bind("<Down>", lambda e: mover(1))
    r.bind("<Return>", confirmar)
    r.bind("<Escape>", fechar)
    desenhar()
    r.after(200, lambda: (r.lift(), r.focus_force(), entrada.focus_force()))
    r.mainloop()


def app_muse(modo_inicial="spotlight"):
    if modo_inicial == "configurar":
        import tkinter as tk
        r = janela("Configurar Muse", 720, 640)
        r.withdraw()
        muse_setup(r)
        r.mainloop()
    else:
        app_spotlight()

def muse_setup(pai=None):
    import tkinter as tk
    r=tk.Toplevel(pai) if pai else janela("Configurar Muse",720,640)
    r.title("Configurar Muse"); r.geometry("720x640"); r.configure(bg="#f2f2f7")
    cfg=muse_config()
    tk.Label(r,text="Configurar o Muse",font=("Noto Sans",24,"bold"),
             bg="#f2f2f7",fg="#1d1d1f").pack(pady=(22,4))
    tk.Label(r,text="Escolha como o agente pensa. Dá pra trocar quando quiser.",
             font=("Noto Sans",12),bg="#f2f2f7",fg="#6e6e73").pack()
    modo=tk.StringVar(value=cfg.get("modo","offline"))
    opcoes=[("offline","Offline (já funciona)","Abre apps, calcula, pesquisa, lembretes. Sem chave, sem download."),
            ("nuvem","Nuvem grátis (recomendado)","Groq, Gemini ou OpenRouter com sua chave grátis. Conversa de verdade."),
            ("local","Local no computador","Baixa um modelo leve (Ollama, ~1 GB). Funciona sem internet, mais lento.")]
    for valor,titulo,desc in opcoes:
        f=tk.Frame(r,bg="white",highlightbackground="#e3e3e8",highlightthickness=1)
        f.pack(fill="x",padx=30,pady=6)
        tk.Radiobutton(f,text=titulo,variable=modo,value=valor,font=("Noto Sans",14,"bold"),
                       bg="white",fg="#1d1d1f",activebackground="white").pack(anchor="w",padx=14,pady=(10,0))
        tk.Label(f,text=desc,font=("Noto Sans",11),bg="white",fg="#6e6e73").pack(anchor="w",padx=36,pady=(0,10))
    prov=tk.StringVar(value=cfg.get("provedor","groq"))
    bar=tk.Frame(r,bg="#f2f2f7"); bar.pack(fill="x",padx=30,pady=8)
    tk.Label(bar,text="Nuvem:",font=("Noto Sans",12,"bold"),bg="#f2f2f7").pack(side="left")
    for p in ["groq","gemini","openrouter"]:
        tk.Radiobutton(bar,text=p.capitalize(),variable=prov,value=p,bg="#f2f2f7",
                       font=("Noto Sans",12),activebackground="#f2f2f7").pack(side="left",padx=6)
    chave=tk.Entry(r,font=("Noto Sans",12),relief="flat",bg="white",show="•",
                   highlightthickness=1,highlightbackground="#d2d2d7")
    chave.pack(fill="x",padx=30,ipady=9)
    if cfg.get("chave"): chave.insert(0,cfg["chave"])
    tk.Label(r,text="Cole sua chave grátis aqui. Ela fica salva só neste computador.",
             font=("Noto Sans",11),bg="#f2f2f7",fg="#6e6e73").pack(pady=6)
    status=tk.Label(r,text="",font=("Noto Sans",12,"bold"),bg="#f2f2f7",fg="#248a3d")
    status.pack()
    def salvar():
        novo={"modo":modo.get(),"provedor":prov.get(),"chave":chave.get().strip(),
              "modelo_local":cfg.get("modelo_local","llama3.2:1b")}
        muse_salvar(novo); status.config(text="Salvo! O Muse já usa essa configuração. ✅")
    bar2=tk.Frame(r,bg="#f2f2f7"); bar2.pack(pady=14)
    botao(bar2,"Salvar",salvar).pack(side="left",padx=5)
    botao(bar2,"Instalar modelo local",lambda: sh(
        f'xfce4-terminal --hold -e bash "{PROJ}/instalar-muse-local.sh"'),
        "#e8e8ed","#1d1d1f").pack(side="left",padx=5)
    if not pai: r.mainloop()

def main():
    app=sys.argv[1] if len(sys.argv)>1 else "muse"
    funcoes={"notas":app_notas,"atalhos":app_atalhos,"calendario":app_calendario,
             "camera":app_camera,"galeria":app_galeria,"relogio":app_relogio,
             "clima":app_clima,"arquivos":app_arquivos,"traduzir":app_traduzir,"telefone":app_telefone,
             "unity":app_unity,"launchpad":app_biblioteca,
             "biblioteca":app_biblioteca,"spotlight":app_spotlight,
             "muse":lambda: app_muse(sys.argv[2] if len(sys.argv)>2 else "spotlight"),
             "configurar-muse":lambda: app_muse("configurar"),
             "airdrop":lambda: sh(f'python3 "{PROJ}/apps/airdrop.py"')}
    if app in funcoes: funcoes[app]()
    elif app in APP_BY_KEY: abrir_app(app)
    else: print("App desconhecido:",app); sys.exit(1)

if __name__=="__main__":
    main()
