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
 ("ChatGPT","chatgpt",py("chatgpt"),"nativo"),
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
 ("Terminal","terminal",f'python3 "{PROJ}/apps/terminal.py"',"nativo"),
 ("Unity","unity",py("unity"),"instalador"),
 ("Canva","canva",f'"{PROJ}/abrir-canva"',"web"),
 ("AirDrop","airdrop",f'python3 "{PROJ}/apps/airdrop.py"',"nativo"),
 ("Android (.apk)","android",f'python3 "{PROJ}/apps/android.py" apk',"instalador"),
 ("iPhone (.ipa)","ipa",f'python3 "{PROJ}/apps/android.py" ipa',"info"),
 ("Launcher","launcher",f'python3 "{PROJ}/apps/launcher.py"',"nativo"),
 ("Muse","muse",py("muse"),"agente"),
 ("Skydive","skydive",f'python3 "{PROJ}/apps/skydive.py"',"agente"),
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
                  "maps", "terminal", "firefox", "android", "ipa", "launcher", "muse", "skydive"]),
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
    try:
        from macbook import tema_tk; tema_tk(r)
    except Exception: pass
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

def _data_editor(iso):
    """Data completa centralizada no topo do editor, como no macOS:
    '16 de dezembro de 2026 às 04:52'."""
    try:
        d = datetime.datetime.fromisoformat(iso)
    except Exception:
        return ""
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
             "julho", "agosto", "setembro", "outubro", "novembro",
             "dezembro"]
    return (f"{d.day} de {meses[d.month - 1]} de {d.year} "
            f"às {d:%H:%M}")

def _grupo_nota(n, hoje=None):
    """Seção da lista das Notas, como no macOS: 'Fixadas' no topo e
    o resto agrupado por data ('Hoje', 'Ontem', 'Últimos 7 dias',
    'Últimos 30 dias' e depois o mês)."""
    if n.get("fixada"):
        return "Fixadas"
    try:
        d = datetime.datetime.fromisoformat(n.get("data", "")).date()
    except Exception:
        return "Antigas"
    hoje = hoje or datetime.date.today()
    dias = (hoje - d).days
    if dias <= 0:
        return "Hoje"
    if dias == 1:
        return "Ontem"
    if dias <= 7:
        return "Últimos 7 dias"
    if dias <= 30:
        return "Últimos 30 dias"
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
             "julho", "agosto", "setembro", "outubro", "novembro",
             "dezembro"]
    nome = meses[d.month - 1].capitalize()
    return nome if d.year == hoje.year else f"{nome} de {d.year}"

def _contagem_nota(texto):
    """Rodapé do editor das Notas, estilo macOS: palavras e
    caracteres da nota aberta ('12 palavras · 80 caracteres')."""
    palavras = len(texto.split())
    caracteres = len(texto)
    return (f"{palavras} palavra" + ("s" if palavras != 1 else "") +
            f" · {caracteres} caractere" +
            ("s" if caracteres != 1 else ""))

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
        if not isinstance(n.get("fmt"), list):
            n["fmt"] = []
    estado = {"pasta": "Todas", "atual": None, "busca": "", "timer": None}

    AMARELO, LADO, FUNDO = "#e8a100", "#ececf1", "#f2f2f7"
    corpo = tk.Frame(r, bg=FUNDO); corpo.pack(fill="both", expand=True)

    # ---- sidebar de pastas ----
    lado = tk.Frame(corpo, bg=LADO, width=210)
    lado.pack(side="left", fill="y"); lado.pack_propagate(False)
    # Semáforo MacBook no topo da sidebar (fechar/minimizar/zoom),
    # igual ao macOS e às outras janelas do sistema.
    _zoom_notas = {"ligado": False}
    def _alternar_zoom_notas():
        _zoom_notas["ligado"] = not _zoom_notas["ligado"]
        r.geometry("1180x760" if _zoom_notas["ligado"] else "980x640")
    try:
        from macbook import semaforo as _semaforo
        _semaforo(lado, LADO, ao_fechar=r.destroy,
                  ao_minimizar=r.iconify,
                  ao_maximizar=_alternar_zoom_notas).pack(
                      anchor="w", padx=10, pady=(12, 4))
    except Exception:
        pass
    tk.Label(lado, text="Notas", font=("Noto Sans", 20, "bold"), bg=LADO,
             fg="#1d1d1f").pack(anchor="w", padx=18, pady=(6, 2))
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

    for pasta, icone in [("Todas", "T"), ("Notas", "N"),
                         ("Ideias", "I"), ("Trabalho", "T")]:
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
    barra.pack(fill="x", padx=8, pady=10)
    estado_salvo = tk.Label(barra, text="", font=("Noto Sans", 11),
                            bg=FUNDO, fg="#8e8e93")
    estado_salvo.pack(side="left", padx=4)
    data_editor = tk.Label(direita, text="", font=("Noto Sans", 11),
                           bg="white", fg="#8e8e93")
    data_editor.pack(pady=(6, 0))
    txt = tk.Text(direita, font=("Noto Sans", 14), relief="flat", bg="white",
                  fg="#1d1d1f", insertbackground="#1d1d1f", wrap="word",
                  padx=28, pady=12, highlightthickness=0, undo=True)
    # Rodapé delicado do editor: contagem ao vivo, como no MacBook.
    # Empacotado ANTES do editor (senão o expand do editor esconde).
    rodape_nota = tk.Label(direita, text="", font=("Noto Sans", 11),
                           bg="white", fg="#aeaeb2", anchor="e")
    rodape_nota.pack(side="bottom", fill="x", padx=20, pady=(0, 10))
    txt.pack(fill="both", expand=True)
    txt.tag_configure("titulo", font=("Noto Sans", 21, "bold"),
                      spacing3=8)
    # Formatação igual às Notas do macOS: negrito, itálico e
    # sublinhado (inclusive combinados), salvos junto da nota.
    FORMATOS = {
        "fmt-b": {"font": ("Noto Sans", 14, "bold")},
        "fmt-i": {"font": ("Noto Sans", 14, "italic")},
        "fmt-u": {"underline": True},
        "fmt-bi": {"font": ("Noto Sans", 14, "bold italic")},
        "fmt-bu": {"font": ("Noto Sans", 14, "bold"), "underline": True},
        "fmt-iu": {"font": ("Noto Sans", 14, "italic"),
                   "underline": True},
        "fmt-biu": {"font": ("Noto Sans", 14, "bold italic"),
                    "underline": True},
    }
    for _tag, _estilo in FORMATOS.items():
        txt.tag_configure(_tag, **_estilo)
    txt.tag_raise("titulo")

    def atualizar_contagem():
        rodape_nota.config(
            text=_contagem_nota(txt.get("1.0", "end").rstrip("\n")))

    def visiveis():
        # Busca sem acento, igual ao MacBook: "reuniao" acha
        # "Reunião" e "cassia" acha "Cássia".
        q = _sem_acento(estado["busca"].strip())
        itens = [n for n in notas
                 if (estado["pasta"] == "Todas" or n["pasta"] == estado["pasta"])
                 and (not q or q in _sem_acento(n["t"] + "\n" + n["x"]))]
        return sorted(itens, key=lambda n: (0 if n["fixada"] else 1,
                                            _ordenar_data(n)))

    def _ordenar_data(n):
        # fixadas primeiro; depois mais recente primeiro (sem data = fim)
        try:
            return -datetime.datetime.fromisoformat(n["data"]).timestamp()
        except Exception:
            return 0

    def _cortar(texto, limite):
        # Reticências quando não cabe na coluna, igual ao macOS
        # (nada de palavra cortada no meio sem aviso).
        return texto if len(texto) <= limite else \
            texto[:limite - 1].rstrip() + "…"

    def preview(n):
        linhas = [l.strip() for l in n["x"].split("\n")[1:] if l.strip()]
        return (linhas[0] if linhas else "Nenhum texto adicional")

    def desenhar_lista():
        for w in lista.winfo_children():
            w.destroy()
        itens = visiveis()
        titulo_lista.config(text="Todas as Notas" if estado["pasta"] == "Todas"
                            else estado["pasta"])
        contagem.config(text=f"{len(itens)} nota" + ("s" if len(itens) != 1 else ""))
        if not itens:
            tk.Label(lista, text="Nenhuma nota aqui.\nToque em Nova pra criar.",
                     font=("Noto Sans", 12), bg="white", fg="#8e8e93",
                     justify="center").pack(pady=36)
        grupo_atual = None
        for n in itens:
            grupo = _grupo_nota(n)
            if grupo != grupo_atual:
                # Cabeçalho de seção delicado, igual ao macOS
                # (Fixadas / Hoje / Ontem / Últimos 7 dias…).
                grupo_atual = grupo
                tk.Label(lista, text=grupo,
                         font=("Noto Sans", 12, "bold"), bg="white",
                         fg="#6e6e73", anchor="w").pack(
                             fill="x", padx=20,
                             pady=(14 if grupo != "Fixadas" or
                                   itens[0] is not n else 4, 2))
            sel = n is estado["atual"]
            fundo = "#fdf3d7" if sel else "white"
            linha = tk.Frame(lista, bg=fundo, cursor="hand2")
            linha.pack(fill="x", padx=8, pady=1)
            tk.Label(linha, text=_cortar(n["t"] or "Sem título", 24),
                     font=("Noto Sans", 13, "bold"), bg=fundo,
                     fg="#1d1d1f", anchor="w").pack(fill="x", padx=12,
                                                    pady=(8, 0))
            tk.Label(linha, text=_cortar(
                         f"{_data_nota(n['data'])}  {preview(n)}"
                         if n["data"] else preview(n), 31),
                     font=("Noto Sans", 11), bg=fundo, fg="#8e8e93",
                     anchor="w").pack(fill="x", padx=12, pady=(0, 8))
            tk.Frame(lista, bg="#ececf1", height=1).pack(fill="x", padx=20)
            for w in (linha,) + tuple(linha.winfo_children()):
                w.bind("<Button-1>", lambda e, nota=n: abrir(nota))

    def aplicar_titulo():
        txt.tag_remove("titulo", "1.0", "end")
        txt.tag_add("titulo", "1.0", "1.end")
        txt.tag_raise("titulo")

    def abrir(n):
        salvar_agora()
        estado["atual"] = n
        txt.delete("1.0", "end"); txt.insert("1.0", n["x"])
        for trecho in n.get("fmt", []):
            try:
                tag, inicio, fim = trecho
                if tag in FORMATOS:
                    txt.tag_add(tag, inicio, fim)
            except Exception:
                pass
        aplicar_titulo()
        data_editor.config(text=_data_editor(n["data"]))
        atualizar_contagem()
        desenhar_lista(); desenhar_pastas()

    def salvar_agora():
        n = estado["atual"]
        if n is None:
            return
        texto = txt.get("1.0", "end").rstrip("\n")
        fmt = []
        for tag in FORMATOS:
            intervalos = txt.tag_ranges(tag)
            for i in range(0, len(intervalos), 2):
                fmt.append([tag, str(intervalos[i]),
                            str(intervalos[i + 1])])
        if texto != n["x"] or fmt != n.get("fmt", []):
            n["x"] = texto; n["fmt"] = fmt
            n["t"] = texto.split("\n")[0][:40] or "Sem título"
            n["data"] = datetime.datetime.now().isoformat(timespec="seconds")
            save_json("notas.json", notas)
            estado_salvo.config(text="Salvo ✓")
            data_editor.config(text=_data_editor(n["data"]))

    def agendar_salvar(_e=None):
        aplicar_titulo()
        atualizar_contagem()
        estado_salvo.config(text="Editando…")
        if estado["timer"]:
            r.after_cancel(estado["timer"])
        estado["timer"] = r.after(500, lambda: (salvar_agora(),
                                                desenhar_lista(),
                                                desenhar_pastas()))

    def formatar(letra):
        """Negrito/itálico/sublinhado no trecho selecionado (ou na
        palavra do cursor), igual às Notas do macOS. Apertar de novo
        tira a formatação; B+I+U combinam."""
        try:
            inicio, fim = txt.index("sel.first"), txt.index("sel.last")
        except Exception:
            inicio = txt.index("insert wordstart")
            fim = txt.index("insert wordend")
        if inicio == fim:
            return "break"
        atuais = set()
        for tag in txt.tag_names(inicio):
            if tag.startswith("fmt-"):
                atuais.update(tag[4:])
        atuais.symmetric_difference_update(letra)
        for tag in FORMATOS:
            txt.tag_remove(tag, inicio, fim)
        if atuais:
            txt.tag_add("fmt-" + "".join(c for c in "biu"
                                         if c in atuais), inicio, fim)
        aplicar_titulo(); txt.tag_raise("titulo")
        agendar_salvar()
        return "break"

    def nova():
        salvar_agora()
        pasta = estado["pasta"] if estado["pasta"] in PASTAS_NOTAS else "Notas"
        n = {"t": "Nova nota", "x": "", "pasta": pasta, "fixada": False,
             "fmt": [],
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
            atualizar_contagem()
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

    for glifo, letra, fonte in [
            ("B", "b", ("Noto Sans", 14, "bold")),
            ("I", "i", ("Noto Sans", 14, "italic")),
            ("U", "u", ("Noto Sans", 14, "underline"))]:
        BotaoIconeVidro(barra, FUNDO, glifo,
                        lambda l=letra: formatar(l),
                        fonte=fonte).pack(side="left", padx=1)
    for glifo, cmd, dica in [("Apagar", apagar, "Apagar"),
                             ("Exportar", exportar, "Exportar .txt"),
                             ("Mover", mover, "Mover de pasta"),
                             ("Fixar", fixar, "Fixar no topo"),
                             ("Nova", nova, "Nova nota")]:
        BotaoIconeVidro(barra, FUNDO, glifo, cmd).pack(side="right", padx=2)
    txt.bind("<KeyRelease>", agendar_salvar)
    txt.bind("<Control-b>", lambda e: formatar("b"))
    txt.bind("<Control-i>", lambda e: formatar("i"))
    txt.bind("<Control-u>", lambda e: formatar("u"))
    r.bind("<Control-n>", lambda e: nova())

    def navegar(delta):
        # Setas sobem/descem a seleção da lista, igual às Notas do
        # macOS. Dentro do editor ou da busca, a seta continua
        # movendo o cursor normalmente.
        if r.focus_get() in (txt, busca):
            return None
        itens = visiveis()
        if not itens:
            return "break"
        try:
            i = itens.index(estado["atual"])
        except ValueError:
            i = -1 if delta > 0 else 0
        abrir(itens[max(0, min(len(itens) - 1, i + delta))])
        return "break"
    r.bind("<Down>", lambda e: navegar(1))
    r.bind("<Up>", lambda e: navegar(-1))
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
    # Nunca bytes na tela: o menor tamanho mostrado e 1 KB.
    return f"{max(1, round(n / 1e3))} KB"

def _data_finder(ts, agora=None):
    """Data de Modificação igual à lista do Finder do macOS:
    "Hoje às 12:30", "Ontem às 18:04" e, mais antigo,
    "9 de dez de 2026 às 18:04" (sem zeros à esquerda)."""
    quando = datetime.datetime.fromtimestamp(ts)
    hoje = (agora or datetime.datetime.now()).date()
    hora = quando.strftime("%H:%M")
    if quando.date() == hoje:
        return f"Hoje às {hora}"
    if quando.date() == hoje - datetime.timedelta(days=1):
        return f"Ontem às {hora}"
    meses = ("jan", "fev", "mar", "abr", "mai", "jun",
             "jul", "ago", "set", "out", "nov", "dez")
    return (f"{quando.day} de {meses[quando.month - 1]} de "
            f"{quando.year} às {hora}")

NOMES_PT = {"Pictures": "Imagens", "Documents": "Documentos",
            "Downloads": "Downloads", "Desktop": "Área de Trabalho",
            "Music": "Música", "Videos": "Vídeos", "Movies": "Filmes",
            "Home": "Início"}

def app_arquivos():
    """Arquivos estilo Finder: sidebar de Favoritos, toolbar de vidro
    (voltar, subir, busca, nova pasta), lista com icone/nome/tamanho/
    data, clique duplo abre (pasta navega, arquivo abre no app dele).
    Outra janela de arquivos continua a um clique."""
    import tkinter as tk
    from liquid import BotaoIconeVidro, LinhaLateral, campo_busca
    r = janela("Arquivos", 980, 640)
    LADO, FUNDO = "#ececf1", "#f2f2f7"
    favoritos = [("I", "Início", HOME),
                 ("A", "Área de Trabalho", os.path.join(HOME, "Desktop")),
                 ("D", "Documentos", os.path.join(HOME, "Documents")),
                 ("D", "Downloads", os.path.join(HOME, "Downloads")),
                 ("I", "Imagens", os.path.join(HOME, "Pictures")),
                 ("M", "Música", os.path.join(HOME, "Music")),
                 ("V", "Vídeos", os.path.join(HOME, "Videos")),
                 ("J", "Jogos", os.path.join(PROJ, "jogos"))]
    estado = {"pasta": HOME, "historico": [], "futuro": [],
              "busca": "", "sel": None,
              "ordem": "nome", "inverter": False}
    corpo = tk.Frame(r, bg=FUNDO); corpo.pack(fill="both", expand=True)
    lado = tk.Frame(corpo, bg=LADO, width=215)
    lado.pack(side="left", fill="y"); lado.pack_propagate(False)
    # Semáforo MacBook no topo da sidebar (fechar/minimizar/zoom),
    # igual ao Finder do macOS e às outras janelas do sistema.
    _zoom_arquivos = {"ligado": False}
    def _alternar_zoom_arquivos():
        _zoom_arquivos["ligado"] = not _zoom_arquivos["ligado"]
        r.geometry("1180x760" if _zoom_arquivos["ligado"] else "980x640")
    try:
        from macbook import semaforo as _semaforo
        _semaforo(lado, LADO, ao_fechar=r.destroy,
                  ao_minimizar=r.iconify,
                  ao_maximizar=_alternar_zoom_arquivos).pack(
                      anchor="w", padx=10, pady=(12, 4))
    except Exception:
        pass
    tk.Label(lado, text="Favoritos", font=("Noto Sans", 12, "bold"),
             bg=LADO, fg="#8e8e93").pack(anchor="w", padx=18, pady=(8, 6))
    linhas_fav = {}
    for icone, nome, caminho in favoritos:
        linha = LinhaLateral(lado, LADO, icone, nome, None,
                             comando=lambda c=caminho: ir(c),
                             cor_icone="#0a84ff")
        linha.pack(fill="x", padx=8, pady=1)
        linhas_fav[caminho] = linha
    botoes_nav = {}
    direita = tk.Frame(corpo, bg="white")
    direita.pack(side="left", fill="both", expand=True)
    barra = tk.Frame(direita, bg=FUNDO); barra.pack(fill="x", padx=8, pady=10)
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
    _largura_tela = {"w": 0, "job": None}
    def _ao_redimensionar(e):
        tela.itemconfigure(jan, width=e.width)
        # Redesenha (com respiro) para o nome truncado acompanhar a
        # largura da janela, como no Finder ao dar zoom.
        if abs(e.width - _largura_tela["w"]) > 24:
            _largura_tela["w"] = e.width
            if _largura_tela["job"]:
                r.after_cancel(_largura_tela["job"])
            _largura_tela["job"] = r.after(180, desenhar)
    tela.bind("<Configure>", _ao_redimensionar)
    for alvo in (tela, lista):
        alvo.bind("<Button-4>", lambda e: tela.yview_scroll(-1, "units"))
        alvo.bind("<Button-5>", lambda e: tela.yview_scroll(1, "units"))
    rodape = tk.Label(direita, text="", font=("Noto Sans", 11), bg=FUNDO,
                      fg="#6e6e73", anchor="center")
    rodape.pack(fill="x", padx=18, pady=6)

    def icone_de(caminho):
        if os.path.isdir(caminho):
            return "Pasta"
        ext = os.path.splitext(caminho)[1].lower()
        return ext[1:].upper()[:4] if ext else "Arquivo"

    def desenhar():
        for w in lista.winfo_children():
            w.destroy()
        pasta = estado["pasta"]
        nome = next((n for _i, n, c in favoritos if c == pasta),
                    os.path.basename(pasta) or pasta)
        titulo.config(text=nome)
        # Barra de caminho estilo Finder: Início › Documentos › …
        if pasta == HOME:
            trilha = "Início"
        elif pasta.startswith(HOME + os.sep):
            partes = pasta[len(HOME) + 1:].split(os.sep)
            trilha = "  ›  ".join(
                ["Início"] + [NOMES_PT.get(p, p) for p in partes])
        else:
            trilha = "  ›  ".join(p for p in pasta.split(os.sep) if p)
        caminho_lbl.config(text=trilha)
        for caminho, linha in linhas_fav.items():
            linha.selecionar(caminho == pasta)
        # Voltar/avançar como no Finder: a seta sem destino fica
        # cinza clarinha, a com destino fica escura e clicável.
        for chave, pilha in (("voltar", estado["historico"]),
                             ("avancar", estado["futuro"])):
            botao_nav = botoes_nav.get(chave)
            if botao_nav is not None:
                botao_nav.fg = "#1d1d1f" if pilha else "#c7c7cc"
                botao_nav._desenhar()
        try:
            nomes = sorted(os.listdir(pasta),
                           key=lambda n: (not os.path.isdir(
                               os.path.join(pasta, n)), n.lower()))
        except Exception:
            nomes = []
        # Busca igual à do Finder: sem precisar de acento e pelo nome
        # em português ("musica" acha Música, "area" acha Área de
        # Trabalho), não só pelo nome real da pasta no disco.
        total = len([n for n in nomes if not n.startswith(".")])
        q = _sem_acento(estado["busca"].strip())
        nomes = [n for n in nomes if not n.startswith(".")
                 and (not q or q in _sem_acento(n)
                      or q in _sem_acento(NOMES_PT.get(n, n)))]
        # Ordenação clicando no cabeçalho da coluna, igual ao Finder
        # do macOS: pastas sempre primeiro, e o resto pela coluna
        # escolhida (nome sem acento, data, tamanho ou tipo).
        def _chave_ordem(n):
            caminho_n = os.path.join(pasta, n)
            if estado["ordem"] == "data":
                try:
                    return os.stat(caminho_n).st_mtime
                except Exception:
                    return 0
            if estado["ordem"] == "tamanho":
                try:
                    return (0 if os.path.isdir(caminho_n)
                            else os.stat(caminho_n).st_size)
                except Exception:
                    return 0
            if estado["ordem"] == "tipo":
                if os.path.isdir(caminho_n):
                    return "pasta"
                return os.path.splitext(n)[1].lower().lstrip(".")
            return _sem_acento(NOMES_PT.get(n, n))
        _pastas = [n for n in nomes
                   if os.path.isdir(os.path.join(pasta, n))]
        _arquivos = [n for n in nomes if n not in _pastas]
        _pastas.sort(key=_chave_ordem, reverse=estado["inverter"])
        _arquivos.sort(key=_chave_ordem, reverse=estado["inverter"])
        nomes = _pastas + _arquivos
        if not nomes:
            if q:
                tk.Label(lista, font=("Noto Sans", 15, "bold"),
                         bg="white", fg="#6e6e73",
                         text=f"Nenhum resultado para "
                              f"“{estado['busca'].strip()}”"
                         ).pack(pady=(64, 4))
                tk.Label(lista, font=("Noto Sans", 12), bg="white",
                         fg="#8e8e93",
                         text="Confira a ortografia ou tente outro nome."
                         ).pack()
            else:
                tk.Label(lista, text="Pasta vazia",
                         font=("Noto Sans", 13),
                         bg="white", fg="#8e8e93").pack(pady=40)
        else:
            # Cabeçalho de colunas igual à lista do Finder do macOS:
            # Nome | Data de Modificação | Tamanho | Tipo.
            cab = tk.Frame(lista, bg="white")
            cab.pack(fill="x", padx=8, pady=(2, 0))
            fonte_cab = ("Noto Sans", 11, "bold")

            def _ordenar(coluna):
                if estado["ordem"] == coluna:
                    estado["inverter"] = not estado["inverter"]
                else:
                    estado["ordem"] = coluna
                    # Data e tamanho abrem do maior pro menor,
                    # nome e tipo de A a Z, como no Finder.
                    estado["inverter"] = coluna in ("data", "tamanho")
                desenhar()

            def _rotulo_cab(rotulo, coluna):
                if estado["ordem"] != coluna:
                    return rotulo
                return rotulo + ("  ▼" if estado["inverter"]
                                 else "  ▲")

            cab_nome = tk.Label(
                cab, text=_rotulo_cab("Nome", "nome"), font=fonte_cab,
                bg="white", cursor="hand2",
                fg="#1d1d1f" if estado["ordem"] == "nome" else "#6e6e73")
            cab_nome.pack(side="left", padx=(44, 8), pady=4)
            cab_nome.bind("<Button-1>", lambda e: _ordenar("nome"))
            for rotulo, largura, coluna in (
                    ("Tipo", 15, "tipo"), ("Tamanho", 11, "tamanho"),
                    ("Data de Modificação", 25, "data")):
                cab_col = tk.Label(
                    cab, text=_rotulo_cab(rotulo, coluna),
                    font=fonte_cab, bg="white", cursor="hand2",
                    fg="#1d1d1f" if estado["ordem"] == coluna
                    else "#6e6e73", width=largura, anchor="w")
                cab_col.pack(side="right", padx=4, pady=4)
                cab_col.bind("<Button-1>",
                             lambda e, c=coluna: _ordenar(c))
            tk.Frame(lista, bg="#e5e5ea", height=1).pack(
                fill="x", padx=8)
        tipos = {".png": "Imagem PNG", ".jpg": "Imagem JPEG",
                 ".jpeg": "Imagem JPEG", ".gif": "Imagem GIF",
                 ".mp3": "Áudio MP3", ".wav": "Áudio WAV",
                 ".mp4": "Filme MP4", ".mkv": "Filme MKV",
                 ".pdf": "Documento PDF", ".txt": "Texto",
                 ".md": "Texto Markdown", ".zip": "Arquivo ZIP",
                 ".stl": "Modelo 3D STL", ".3mf": "Modelo 3D 3MF",
                 ".py": "Script Python", ".exe": "Programa Windows",
                 ".nes": "Jogo NES", ".smc": "Jogo SNES",
                 ".gba": "Jogo GBA", ".iso": "Imagem de disco"}
        for indice, nome_item in enumerate(nomes):
            caminho = os.path.join(pasta, nome_item)
            sel = estado["sel"] == caminho
            # Linhas alternadas bem clarinhas e seleção azul cheia
            # com texto branco, como no Finder do MacBook.
            fundo = "#0a84ff" if sel else (
                "#f5f5f7" if indice % 2 else "white")
            cor_nome = "white" if sel else "#1d1d1f"
            cor_info = "#eaf4ff" if sel else "#8e8e93"
            linha = tk.Frame(lista, bg=fundo, cursor="hand2")
            linha.pack(fill="x", padx=8, pady=0)
            tk.Label(linha, text=icone_de(caminho), font=("Noto Sans", 16),
                     bg=fundo).pack(side="left", padx=(10, 8), pady=5)
            # Nome longo trunca no meio com reticencias, mantendo a
            # extensao, sem encostar na coluna de data (Finder/macOS).
            exibido = NOMES_PT.get(nome_item, nome_item)
            try:
                import tkinter.font as _tkfont
                _f13 = _tkfont.Font(family="Noto Sans", size=13)
                _f11 = _tkfont.Font(family="Noto Sans", size=11)
                _colunas = sum(_f11.measure("0" * larg) + 8
                               for larg in (25, 11, 15))
                _largura = tela.winfo_width()
                if _largura < 200:
                    _largura = 753
                _disp = _largura - 16 - 48 - _colunas - 14
                if _f13.measure(exibido) > _disp > 60:
                    base, ext = os.path.splitext(exibido)
                    while base and _f13.measure(
                            base + "…" + ext) > _disp:
                        base = base[:-1].rstrip()
                    exibido = base + "…" + ext
            except Exception:
                pass
            tk.Label(linha, text=exibido, font=("Noto Sans", 13),
                     bg=fundo, fg=cor_nome).pack(side="left")
            try:
                st = os.stat(caminho)
                tamanho = ("—" if os.path.isdir(caminho)
                           else _tamanho_legivel(st.st_size))
                data = _data_finder(st.st_mtime)
            except Exception:
                tamanho, data = "", ""
            ext = os.path.splitext(caminho)[1].lower()
            tipo = ("Pasta" if os.path.isdir(caminho)
                    else tipos.get(ext, "Documento"))
            for texto, largura in ((tipo, 15), (tamanho, 11),
                                   (data, 25)):
                tk.Label(linha, text=texto, font=("Noto Sans", 11),
                         bg=fundo, fg=cor_info, width=largura,
                         anchor="w").pack(side="right", padx=4)
            for w in (linha,) + tuple(linha.winfo_children()):
                w.bind("<Button-1>", lambda e, c=caminho:
                       (estado.update(sel=c), desenhar()))
                w.bind("<Double-Button-1>", lambda e, c=caminho: abrir(c))
        # Rodapé estilo Finder: itens + espaço livre real do disco;
        # buscando, mostra quantos de quantos ("1 de 6 itens").
        # Com um item selecionado, vira "1 de 6 selecionado" e,
        # se for arquivo, mostra o tamanho dele, igual ao macOS.
        sel = estado.get("sel")
        if sel and os.path.exists(sel) and not q:
            itens_txt = f"1 de {len(nomes)} selecionado"
            if not os.path.isdir(sel):
                try:
                    itens_txt += (", " + _tamanho_legivel(
                        os.stat(sel).st_size))
                except Exception:
                    pass
        elif q:
            itens_txt = f"{len(nomes)} de {total} ite" + (
                "m" if total == 1 else "ns")
        else:
            itens_txt = (f"{len(nomes)} item"
                         + ("s" if len(nomes) != 1 else ""))
        try:
            import shutil
            livre = shutil.disk_usage(pasta).free
            rodape_txt = (itens_txt
                          + f", {_tamanho_legivel(livre)} disponíveis")
        except Exception:
            rodape_txt = itens_txt
        rodape.config(text=rodape_txt)
        estado["visiveis"] = [os.path.join(pasta, n) for n in nomes]

    def ir(pasta):
        if pasta != estado["pasta"]:
            estado["historico"].append(estado["pasta"])
            estado["futuro"] = []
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
            estado["futuro"].append(estado["pasta"])
            estado.update(pasta=estado["historico"].pop(), sel=None,
                          busca="")
            desenhar()

    def avancar():
        if estado["futuro"]:
            estado["historico"].append(estado["pasta"])
            estado.update(pasta=estado["futuro"].pop(), sel=None,
                          busca="")
            desenhar()

    def nova_pasta():
        base = os.path.join(estado["pasta"], "Nova pasta")
        destino, i = base, 2
        while os.path.exists(destino):
            destino = f"{base} {i}"; i += 1
        os.makedirs(destino, exist_ok=True)
        estado["sel"] = destino; desenhar()

    botoes_nav["voltar"] = BotaoIconeVidro(barra, FUNDO, "‹", voltar)
    botoes_nav["voltar"].pack(side="left", padx=3)
    botoes_nav["avancar"] = BotaoIconeVidro(barra, FUNDO, "›", avancar)
    botoes_nav["avancar"].pack(side="left", padx=3)
    # Atalhos do Finder: Cmd+[ volta, Cmd+] avança.
    for seq, fn in (("<Command-bracketleft>", voltar),
                    ("<Command-bracketright>", avancar),
                    ("<Alt-Left>", voltar), ("<Alt-Right>", avancar)):
        r.bind(seq, lambda e, f=fn: f())

    # Teclado igual ao Finder do MacBook: setas sobem/descem a
    # selecao, Enter (ou Cmd+O) abre, Cmd+seta pra cima sobe um
    # nivel e Cmd+N cria pasta nova.
    def _mover_selecao(passo):
        visiveis = estado.get("visiveis") or []
        if not visiveis:
            return
        atual = estado.get("sel")
        if atual in visiveis:
            indice = max(0, min(len(visiveis) - 1,
                                visiveis.index(atual) + passo))
        else:
            indice = 0 if passo > 0 else len(visiveis) - 1
        estado["sel"] = visiveis[indice]
        desenhar()
        if len(visiveis) > 12:
            tela.yview_moveto(max(0.0, (indice - 6) / len(visiveis)))

    def _abrir_selecionado():
        if estado.get("sel"):
            abrir(estado["sel"])

    for seq, fn in (("<Up>", lambda: _mover_selecao(-1)),
                    ("<Down>", lambda: _mover_selecao(1)),
                    ("<Return>", _abrir_selecionado),
                    ("<Command-o>", _abrir_selecionado),
                    ("<Command-Up>",
                     lambda: ir(os.path.dirname(estado["pasta"]) or "/")),
                    ("<Command-n>", nova_pasta)):
        r.bind(seq, lambda e, f=fn: f())
    BotaoIconeVidro(barra, FUNDO, "↑",
                    lambda: ir(os.path.dirname(estado["pasta"]) or "/")
                    ).pack(side="left", padx=3)
    titulo.pack(side="left", padx=12)
    busca_caixa, _busca = campo_busca(
        barra, FUNDO, "Buscar",
        lambda t: (estado.update(busca=t), desenhar()))
    busca_caixa.configure(width=200); busca_caixa.pack(side="right", padx=6)
    BotaoIconeVidro(barra, FUNDO, "＋", nova_pasta).pack(side="right", padx=3)
    botao(barra, "Abrir em outra janela",
          lambda: sh(f'GTK_CSD=0 thunar "{estado["pasta"]}"'),
          "#e8e8ed", "#1d1d1f").pack(side="right", padx=6)
    desenhar(); r.mainloop()

# ---------------- Atalhos ----------------
def app_atalhos():
    """Atalhos igual ao macOS: janela centralizada com semaforo,
    busca em pilula que filtra de verdade e cartoes coloridos
    arredondados (um clique no cartao executa, com retorno visual
    "Executando..." no rodape). Os comandos sao os mesmos de antes."""
    import tkinter as tk
    try:
        from macbook import semaforo
    except Exception:
        semaforo = None
    FUNDO = "#f2f2f7"
    r = janela("Atalhos", 880, 600)
    x = max(0, (r.winfo_screenwidth() - 880) // 2)
    y = max(40, (r.winfo_screenheight() - 600) // 2)
    r.geometry(f"880x600+{x}+{y}")

    topo = tk.Frame(r, bg=FUNDO); topo.pack(fill="x", padx=24, pady=(16, 4))
    if semaforo is not None:
        def _zoom():
            try:
                r.attributes("-zoomed", not r.attributes("-zoomed"))
            except Exception:
                r.geometry(f"880x600+{x}+{y}")
        semaforo(topo, FUNDO, ao_fechar=r.destroy,
                 ao_minimizar=r.iconify,
                 ao_maximizar=_zoom).pack(side="left", padx=(0, 16))
    tk.Label(topo, text="Atalhos", font=("Noto Sans", 26, "bold"),
             bg=FUNDO, fg="#1d1d1f").pack(side="left")
    tk.Label(topo, text="  Todos os atalhos", font=("Noto Sans", 13),
             bg=FUNDO, fg="#6e6e73").pack(side="left", pady=(8, 0))

    busca_linha = tk.Frame(r, bg=FUNDO)
    busca_linha.pack(fill="x", padx=24, pady=(8, 2))
    busca = tk.Entry(busca_linha, font=("Noto Sans", 13), relief="flat",
                     bg="white", fg="#8e8e93", highlightthickness=1,
                     highlightbackground="#e0e0e6",
                     highlightcolor="#0071e3", insertbackground="#1d1d1f")
    busca.pack(side="right", ipady=7, ipadx=12)
    busca.insert(0, "Buscar")
    busca.bind("<FocusIn>", lambda e: (busca.delete(0, "end"),
               busca.config(fg="#1d1d1f")) if busca.get() == "Buscar" else None)
    busca.bind("<FocusOut>", lambda e: (busca.insert(0, "Buscar"),
               busca.config(fg="#8e8e93")) if not busca.get().strip() else None)

    # nome, descricao, comando, cor do cartao (estilo Atalhos do macOS)
    acoes = [
      ("Modo Game", "Emulador em primeiro plano",
       f'python3 "{PROJ}/apps/ajustes.py" --fifa', "#5856d6", ""),
      ("Spotlight / Muse", "Buscar e pedir pro agente",
       py("muse"), "#0071e3", ""),
      ("Captura de tela", "Salva em Imagens",
       "scrot ~/Pictures/captura-$(date +%H%M%S).png || import -window root ~/Pictures/captura.png",
       "#32ade6", ""),
      ("Atualizar sistema", "Pesquisa o GitHub agora",
       f'"{PROJ}/atualizar-sistema.sh"', "#34c759", ""),
      ("Bloquear tela", "Tela de bloqueio aurora",
       f'python3 "{PROJ}/apps/tela-bloqueio.py"', "#1d1d1f", ""),
      ("Limpar cache", "Libera memória",
       "sync; rm -rf ~/.cache/thumbnails/* 2>/dev/null; true",
       "#ff9500", ""),
      ("Abrir o Canva", "Design em janela própria",
       f'"{PROJ}/abrir-canva"', "#af52de", ""),
      ("Segunda tela", "Configurar monitores",
       f'bash "{PROJ}/apps/multi-tela.sh"', "#5ac8fa", ""),
      ("Spotify", "Música em janela própria",
       web("spotify", "https://open.spotify.com/"), "#1db954", ""),
      ("Gmail", "E-mail em janela própria",
       web("gmail", "https://mail.google.com/"), "#ff3b30", ""),
      ("YouTube", "Vídeos em janela própria",
       web("youtube", "https://www.youtube.com/"), "#ff2d55", ""),
      ("Maps", "Mapas em janela própria",
       web("maps", "https://www.google.com/maps"), "#30b0c7", ""),
    ]

    rodape = tk.Label(r, text=f"{len(acoes)} atalhos · clique num cartão para executar",
                      font=("Noto Sans", 11), bg=FUNDO, fg="#8e8e93")
    rodape.pack(side="bottom", pady=(0, 12))
    grade = tk.Frame(r, bg=FUNDO)
    grade.pack(fill="both", expand=True, padx=20, pady=10)

    def executar(nome, cmd):
        rodape.config(text=f"Executando “{nome}”…", fg="#0071e3")
        sh(cmd)
        r.after(2500, lambda: rodape.config(
            text=f"{len(acoes)} atalhos · clique num cartão para executar",
            fg="#8e8e93"))

    def cartao(pai, nome, desc, cmd, cor, icone):
        c = tk.Canvas(pai, height=92, bg=FUNDO, highlightthickness=0,
                      cursor="hand2")
        def desenhar(hover=False):
            c.delete("all")
            w = max(c.winfo_width(), 200); h = 92
            from liquid import _rr
            _rr(c, 2, 2, w - 2, h - 2, 18,
                fill=cor, outline="#ffffff" if hover else cor, width=2)
            c.create_oval(16, 14, 52, 50, fill="white", outline="")
            c.create_text(34, 33, text=icone or nome[0], fill=cor,
                          font=("Noto Sans", 17, "bold"))
            c.create_oval(w - 46, 14, w - 16, 44, fill="white", outline="")
            c.create_text(w - 31, 29, text="▶", font=("Noto Sans", 12, "bold"),
                          fill=cor)
            c.create_text(16, 58, text=nome, anchor="w", fill="white",
                          font=("Noto Sans", 15, "bold"))
            c.create_text(16, 79, text=desc, anchor="w", fill="#ffffff",
                          font=("Noto Sans", 11))
        c.bind("<Configure>", lambda e: desenhar())
        c.bind("<Enter>", lambda e: desenhar(True))
        c.bind("<Leave>", lambda e: desenhar())
        c.bind("<Button-1>", lambda e: executar(nome, cmd))
        return c

    def desenhar_grade(*_):
        for w in grade.winfo_children():
            w.destroy()
        termo = busca.get().strip().lower()
        if termo in ("", "buscar"):
            termo = ""
        visiveis = [a for a in acoes
                    if termo in a[0].lower() or termo in a[1].lower()]
        if not visiveis:
            tk.Label(grade, text="Nenhum atalho com esse nome.",
                     font=("Noto Sans", 14), bg=FUNDO,
                     fg="#8e8e93").pack(pady=60)
            return
        for col in range(3):
            grade.columnconfigure(col, weight=1, uniform="atalhos")
        for i, (nome, desc, cmd, cor, icone) in enumerate(visiveis):
            cartao(grade, nome, desc, cmd, cor, icone).grid(
                row=i // 3, column=i % 3, sticky="ew", padx=6, pady=6)

    busca.bind("<KeyRelease>", desenhar_grade)
    desenhar_grade()
    r.mainloop()

# ---------------- Calendário ----------------
def app_calendario():
    """Calendario igual ao do macOS: mes em vermelho com o ano ao lado,
    hoje com circulo vermelho, dia selecionado com circulo cinza,
    dias dos meses vizinhos em cinza, eventos em pilula azul na celula,
    botoes Hoje/‹/› no topo e novo evento no dia selecionado."""
    import tkinter as tk
    try:
        from macbook import semaforo
    except Exception:
        semaforo = None
    r = janela("Calendário", 880, 600)
    r.configure(bg="white")
    x = max(0, (r.winfo_screenwidth() - 880) // 2)
    y = max(40, (r.winfo_screenheight() - 600) // 2)
    r.geometry(f"880x600+{x}+{y}")
    hoje = datetime.date.today()
    estado = {"ano": hoje.year, "mes": hoje.month, "sel": hoje}
    eventos = load_json("eventos.json", {})
    MESES = ["", "janeiro", "fevereiro", "março", "abril", "maio",
             "junho", "julho", "agosto", "setembro", "outubro",
             "novembro", "dezembro"]

    topo = tk.Frame(r, bg="white"); topo.pack(fill="x", padx=22,
                                               pady=(14, 2))
    if semaforo is not None:
        def _zoom():
            try:
                r.attributes("-zoomed", not r.attributes("-zoomed"))
            except Exception:
                r.geometry(f"880x600+{x}+{y}")
        semaforo(topo, "white", ao_fechar=r.destroy,
                 ao_minimizar=r.iconify,
                 ao_maximizar=_zoom).pack(side="left", padx=(0, 16))
    titulo = tk.Label(topo, bg="white", font=("Noto Sans", 26, "bold"))
    titulo.pack(side="left")
    nav = tk.Frame(topo, bg="white"); nav.pack(side="right")
    grade = tk.Frame(r, bg="#e5e5ea")
    grade.pack(fill="both", expand=True, padx=22, pady=(10, 6))
    rodape = tk.Frame(r, bg="white"); rodape.pack(fill="x", padx=22,
                                                  pady=(4, 16))
    entrada = tk.Entry(rodape, font=("Noto Sans", 12), relief="flat",
                       bg="#f2f2f7", fg="#8e8e93", highlightthickness=1,
                       highlightbackground="#e5e5ea",
                       highlightcolor="#ff3b30", insertbackground="#1d1d1f")
    entrada.pack(side="left", fill="x", expand=True, ipady=8, ipadx=10)

    def placeholder():
        sel = estado["sel"]
        return (f"Novo evento em {sel.day} de {MESES[sel.month]}…")

    def mostrar_placeholder():
        entrada.delete(0, "end"); entrada.insert(0, placeholder())
        entrada.config(fg="#8e8e93")
    entrada.bind("<FocusIn>", lambda e: (
        entrada.delete(0, "end"), entrada.config(fg="#1d1d1f"))
        if entrada.get() == placeholder() else None)
    entrada.bind("<FocusOut>", lambda e: mostrar_placeholder()
                 if not entrada.get().strip() else None)

    def selecionar(dia):
        estado["sel"] = dia
        estado["ano"], estado["mes"] = dia.year, dia.month
        desenhar()
        if entrada.get() in ("",) or entrada.cget("fg") == "#8e8e93":
            mostrar_placeholder()

    def desenhar():
        for w in grade.winfo_children():
            w.destroy()
        a, m = estado["ano"], estado["mes"]
        # mes em vermelho, ano em preto, como no macOS
        for w in titulo.winfo_children():
            w.destroy()
        for txt, cor in ((MESES[m], "#ff3b30"), (f" de {a}", "#1d1d1f")):
            tk.Label(titulo, text=txt, bg="white", fg=cor,
                     font=("Noto Sans", 26, "bold")).pack(side="left")
        for i, d in enumerate(["DOM", "SEG", "TER", "QUA", "QUI",
                               "SEX", "SÁB"]):
            tk.Label(grade, text=d, font=("Noto Sans", 10, "bold"),
                     bg="white", fg="#8e8e93").grid(
                         row=0, column=i, sticky="nsew", padx=1, pady=1,
                         ipady=5)
            grade.columnconfigure(i, weight=1)
        semanas = calmod.Calendar(firstweekday=6).monthdatescalendar(a, m)
        for sem, semana in enumerate(semanas):
            grade.rowconfigure(sem + 1, weight=1)
            for i, dia in enumerate(semana):
                do_mes = dia.month == m
                cel = tk.Frame(grade, bg="white", cursor="hand2")
                cel.grid(row=sem + 1, column=i, sticky="nsew",
                         padx=1, pady=1)
                cel.bind("<Button-1>", lambda e, d=dia: selecionar(d))
                c = tk.Canvas(cel, width=34, height=30, bg="white",
                              highlightthickness=0, cursor="hand2")
                c.pack(anchor="w", padx=4, pady=(3, 0))
                c.bind("<Button-1>", lambda e, d=dia: selecionar(d))
                if dia == hoje:
                    c.create_oval(3, 2, 31, 30, fill="#ff3b30", outline="")
                    cor_num = "white"
                elif dia == estado["sel"]:
                    c.create_oval(3, 2, 31, 30, fill="#e5e5ea", outline="")
                    cor_num = "#1d1d1f"
                else:
                    cor_num = "#1d1d1f" if do_mes else "#c7c7cc"
                c.create_text(17, 16, text=str(dia.day), fill=cor_num,
                              font=("Noto Sans", 13,
                                    "bold" if dia == hoje else "normal"))
                eventos_dia = eventos.get(dia.isoformat(), [])
                for ev in eventos_dia[:2]:
                    rotulo = ev if len(ev) <= 21 else ev[:20] + "…"
                    pil = tk.Label(cel, text="● " + rotulo,
                                   font=("Noto Sans", 9),
                                   bg="#e9f2ff" if do_mes else "#f2f2f7",
                                   fg="#0a5cff" if do_mes else "#aeaeb2",
                                   anchor="w", cursor="hand2")
                    pil.pack(fill="x", padx=5, pady=1, ipady=1)
                    pil.bind("<Button-1>",
                             lambda e, d=dia: selecionar(d))
                if len(eventos_dia) > 2:
                    # igual ao Calendário do MacBook: o que não cabe
                    # na célula não some — vira "+N mais" em cinza
                    extras = len(eventos_dia) - 2
                    mais = tk.Label(
                        cel, text=f"+{extras} mais",
                        font=("Noto Sans", 9, "bold"), bg="white",
                        fg="#6e6e73" if do_mes else "#c7c7cc",
                        anchor="w", cursor="hand2")
                    mais.pack(fill="x", padx=7, pady=1)
                    mais.bind("<Button-1>",
                              lambda e, d=dia: selecionar(d))

    def mudar(delta):
        m = estado["mes"] + delta
        estado["ano"] += (m - 1) // 12
        estado["mes"] = (m - 1) % 12 + 1
        desenhar()

    botao(nav, "Hoje", lambda: selecionar(hoje),
          "#f2f2f7", "#1d1d1f").pack(side="left", padx=(0, 8))
    from liquid import BotaoIconeVidro
    BotaoIconeVidro(nav, "white", "‹", lambda: mudar(-1),
                    cor="#f2f2f7").pack(side="left", padx=(0, 4), pady=3)
    BotaoIconeVidro(nav, "white", "›", lambda: mudar(1),
                    cor="#f2f2f7").pack(side="left", pady=3)

    def add(_e=None):
        t = entrada.get().strip()
        if t and entrada.cget("fg") != "#8e8e93":
            eventos.setdefault(estado["sel"].isoformat(), []).append(t)
            save_json("eventos.json", eventos)
            entrada.delete(0, "end"); desenhar(); mostrar_placeholder()
    entrada.bind("<Return>", add)
    botao(rodape, "Adicionar", add, "#ff3b30").pack(side="left", padx=10)
    mostrar_placeholder()
    desenhar(); r.mainloop()

# ---------------- Câmera ----------------
def app_camera():
    """Câmera estilo Photo Booth/FaceTime do macOS: janela escura com
    semáforo, visor grande arredondado, modos Foto/Vídeo e botão de
    captura. Sem fingir prévia: quando não há /dev/video*, o visor diz
    isso claramente (no UTM SE a câmera do iPad não é repassada)."""
    import glob
    import tkinter as tk
    from PIL import Image, ImageEnhance, ImageFilter, ImageTk
    from liquid import _rr

    FUNDO, BARRA, TEXTO, TEXTO2 = "#101014", "#1c1c22", "#f5f5f7", "#a1a1a6"
    r = janela("Câmera", 980, 640)
    r.configure(bg=FUNDO)
    r.update_idletasks()
    _x = max((r.winfo_screenwidth() - 980) // 2, 0)
    _y = max((r.winfo_screenheight() - 640) // 2, 72)
    r.geometry(f"980x640+{_x}+{_y}")
    dispositivos = sorted(glob.glob("/dev/video*"))
    tem_camera = bool(dispositivos)
    estado = {"modo": "foto", "zoom": False}

    def alternar_zoom():
        estado["zoom"] = not estado["zoom"]
        r.geometry("1180x760" if estado["zoom"] else "980x640")

    topo = tk.Frame(r, bg=BARRA, height=54)
    topo.pack(fill="x"); topo.pack_propagate(False)
    try:
        from macbook import semaforo
        semaforo(topo, BARRA, ao_fechar=r.destroy,
                 ao_minimizar=r.iconify,
                 ao_maximizar=alternar_zoom).pack(
                     side="left", padx=12, pady=13)
    except Exception:
        pass
    tk.Label(topo, text="Câmera", font=("Noto Sans", 15, "bold"),
             bg=BARRA, fg=TEXTO).place(relx=0.5, rely=0.5, anchor="center")
    tk.Label(topo,
             text=("● Câmera pronta" if tem_camera else "○ Sem câmera"),
             font=("Noto Sans", 11, "bold"), bg="#2c2c34",
             fg="#30d158" if tem_camera else TEXTO2,
             padx=12, pady=5).pack(side="right", padx=16, pady=11)

    visor = tk.Canvas(r, bg=FUNDO, highlightthickness=0, bd=0)
    visor.pack(fill="both", expand=True, padx=22, pady=(18, 8))
    refs = []

    def desenhar_visor(_e=None):
        w, h = visor.winfo_width(), visor.winfo_height()
        if w < 200 or h < 160:
            return
        visor.delete("all")
        # Fundo aurora bem escurecido e desfocado só como textura do
        # estado vazio — nunca apresentado como imagem da câmera.
        try:
            im = Image.open(os.path.join(
                PROJ, "assets/papel-de-parede-aurora.jpg")).convert("RGB")
            escala = max(w / im.width, h / im.height)
            im = im.resize((round(im.width * escala),
                            round(im.height * escala)))
            im = im.crop(((im.width - w) // 2, (im.height - h) // 2,
                          (im.width + w) // 2, (im.height + h) // 2))
            im = ImageEnhance.Brightness(
                im.filter(ImageFilter.GaussianBlur(18))).enhance(0.32)
            foto = ImageTk.PhotoImage(im); refs[:] = [foto]
            visor.create_image(0, 0, image=foto, anchor="nw")
        except Exception:
            visor.create_rectangle(0, 0, w, h, fill="#17171d", outline="")
        _rr(visor, 1, 1, w - 1, h - 1, 24, fill="",
            outline="#3a3a44", width=1)
        # Cantos de enquadramento discretos, como nos apps de câmera,
        # sem linhas cruzando o texto do estado vazio.
        for x, sx in ((22, 1), (w - 22, -1)):
            for y, sy in ((22, 1), (h - 22, -1)):
                visor.create_line(x, y, x + 34 * sx, y,
                                  fill="#d1d1d6", width=2)
                visor.create_line(x, y, x, y + 34 * sy,
                                  fill="#d1d1d6", width=2)
        cx, cy = w / 2, h / 2 - 42
        # Ícone de câmera desenhado (sem emoji): corpo, visor e lente.
        _rr(visor, cx - 58, cy - 34, cx + 58, cy + 40, 16,
            fill="#2c2c34", outline="#8e8e93", width=2)
        _rr(visor, cx - 24, cy - 50, cx + 24, cy - 30, 8,
            fill="#2c2c34", outline="#8e8e93", width=2)
        visor.create_oval(cx - 25, cy - 22, cx + 25, cy + 28,
                          fill="#101014", outline="#f5f5f7", width=3)
        visor.create_oval(cx - 10, cy - 7, cx + 10, cy + 13,
                          fill="#0a84ff", outline="")
        visor.create_oval(cx + 38, cy - 24, cx + 47, cy - 15,
                          fill="#30d158" if tem_camera else "#636366",
                          outline="")
        titulo = "Câmera encontrada" if tem_camera else "Nenhuma câmera encontrada"
        detalhe = (
            "Toque no botão de captura para abrir a câmera de verdade."
            if tem_camera else
            "No UTM SE, a câmera do iPad não é repassada para a máquina "
            "virtual.\nNum computador com webcam, ela aparece aqui.")
        visor.create_text(cx, cy + 76, text=titulo, fill=TEXTO,
                          font=("Noto Sans", 21, "bold"))
        visor.create_text(cx, cy + 116, text=detalhe, fill=TEXTO2,
                          font=("Noto Sans", 12), justify="center")

    visor.bind("<Configure>", desenhar_visor)

    controles = tk.Frame(r, bg=FUNDO)
    controles.pack(fill="x", padx=28, pady=(2, 6))
    status = tk.Label(r, text="", font=("Noto Sans", 11), bg=FUNDO,
                      fg=TEXTO2)
    status.pack(pady=(0, 14))

    def abrir_camera():
        if not tem_camera:
            status.config(
                text="Nada foi capturado: não há câmera disponível neste sistema.")
            return
        for cmd in ("cheese", "guvcview",
                    f"ffplay -f v4l2 {dispositivos[0]}"):
            if subprocess.call(f"command -v {cmd.split()[0]}", shell=True,
                               stdout=subprocess.DEVNULL) == 0:
                sh(cmd)
                status.config(text="Abrindo a câmera…")
                return
        sh("xdg-open https://webcamtests.com/")
        status.config(text="Abrindo o teste de câmera no navegador…")

    # Galeria à esquerda, captura no centro e modo à direita.
    galeria = tk.Canvas(controles, width=58, height=58, bg=FUNDO,
                        highlightthickness=0, cursor="hand2")
    galeria.pack(side="left", padx=(70, 0))
    _rr(galeria, 3, 3, 55, 55, 13, fill="#2c2c34", outline="#48484f")
    galeria.create_text(29, 25, text="▧", fill=TEXTO,
                        font=("Noto Sans", 22))
    galeria.create_text(29, 46, text="Galeria", fill=TEXTO2,
                        font=("Noto Sans", 8, "bold"))
    galeria.bind("<Button-1>", lambda _e: sh(py("galeria")))

    captura = tk.Canvas(controles, width=76, height=76, bg=FUNDO,
                        highlightthickness=0, cursor="hand2")
    captura.pack(side="left", expand=True)

    def desenhar_captura():
        captura.delete("all")
        captura.create_oval(4, 4, 72, 72, fill=FUNDO,
                            outline="#f5f5f7", width=4)
        cor = "#ff453a" if estado["modo"] == "video" else "#f5f5f7"
        if not tem_camera:
            cor = "#636366"
        captura.create_oval(14, 14, 62, 62, fill=cor, outline="")
    desenhar_captura()
    captura.bind("<Button-1>", lambda _e: abrir_camera())

    modos = tk.Canvas(controles, width=176, height=46, bg=FUNDO,
                      highlightthickness=0, cursor="hand2")
    modos.pack(side="right", padx=(0, 52))

    def desenhar_modos():
        modos.delete("all")
        _rr(modos, 1, 3, 175, 43, 20, fill="#2c2c34", outline="#48484f")
        x = 5 if estado["modo"] == "foto" else 90
        _rr(modos, x, 7, x + 81, 39, 16, fill="#f5f5f7", outline="")
        for rotulo, cx, valor in (("Foto", 45, "foto"),
                                  ("Vídeo", 130, "video")):
            modos.create_text(
                cx, 23, text=rotulo,
                fill="#101014" if estado["modo"] == valor else TEXTO2,
                font=("Noto Sans", 12, "bold"))

    def trocar_modo(e):
        estado["modo"] = "foto" if e.x < 88 else "video"
        desenhar_modos(); desenhar_captura()
        status.config(text=("Modo Foto selecionado."
                            if estado["modo"] == "foto"
                            else "Modo Vídeo selecionado."))
    desenhar_modos()
    modos.bind("<Button-1>", trocar_modo)
    r.after(80, desenhar_visor)
    r.mainloop()

# ---------------- Galeria ----------------
def app_galeria():
    """Galeria estilo app Fotos do macOS: lateral com semaforo e
    filtros reais (Biblioteca / Papeis de parede / Recentes, com
    contadores), busca em pilula no topo (acha pelo nome da foto,
    sem acento e com hifen virando espaco: "papel de parede" acha
    papel-de-parede-aurora.jpg), grade de miniaturas quadradas
    recortadas no centro (sem distorcer), contador de fotos no topo
    ("1 de 3 fotos" durante a busca) e clique para ampliar.
    Fotos repetidas (mesmo nome em Imagens e nos recursos do sistema)
    aparecem uma vez so."""
    import tkinter as tk
    from PIL import Image, ImageTk
    from liquid import LinhaLateral, campo_busca
    r = janela("Galeria", 980, 640)
    r.update_idletasks()
    _x = max((r.winfo_screenwidth() - 980) // 2, 0)
    _y = max((r.winfo_screenheight() - 640) // 2, 72)
    r.geometry(f"980x640+{_x}+{_y}")
    LADO, FUNDO = "#ececf1", "#ffffff"
    pastas = [(os.path.join(HOME, "Pictures"), "biblioteca"),
              (os.path.join(HOME, "Pictures/papeis-de-parede"), "papeis"),
              (os.path.join(PROJ, "assets"), "papeis")]
    fotos, vistos = [], set()
    for pasta, grupo in pastas:
        if not os.path.isdir(pasta):
            continue
        for n in sorted(os.listdir(pasta)):
            if not n.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                continue
            caminho = os.path.join(pasta, n)
            chave = (n.lower(), os.path.getsize(caminho))
            if chave in vistos:
                continue
            vistos.add(chave)
            fotos.append({"caminho": caminho, "nome": n, "grupo": grupo,
                          "quando": os.path.getmtime(caminho)})
    fotos.sort(key=lambda f: -f["quando"])
    estado = {"filtro": "biblioteca", "busca": ""}

    def do_filtro():
        if estado["filtro"] == "papeis":
            return [f for f in fotos if f["grupo"] == "papeis"
                    or "papel-de-parede" in f["nome"]]
        if estado["filtro"] == "recentes":
            return fotos[:12]
        return fotos

    def visiveis():
        # Busca sem acento pelo nome, igual ao Fotos do MacBook:
        # hifen/underline do arquivo viram espaco, entao
        # "papel de parede" acha papel-de-parede-aurora.jpg.
        q = _sem_acento(estado["busca"].strip())
        itens = do_filtro()
        if not q:
            return itens
        return [f for f in itens
                if q in _sem_acento(f["nome"].replace("-", " ")
                                    .replace("_", " "))]

    corpo = tk.Frame(r, bg=FUNDO); corpo.pack(fill="both", expand=True)
    lado = tk.Frame(corpo, bg=LADO, width=248)
    lado.pack(side="left", fill="y"); lado.pack_propagate(False)
    _zoom = {"ligado": False}
    def _alternar_zoom():
        _zoom["ligado"] = not _zoom["ligado"]
        r.geometry("1180x760" if _zoom["ligado"] else "980x640")
    try:
        from macbook import semaforo as _semaforo
        _semaforo(lado, LADO, ao_fechar=r.destroy,
                  ao_minimizar=r.iconify,
                  ao_maximizar=_alternar_zoom).pack(
                      anchor="w", padx=10, pady=(12, 4))
    except Exception:
        pass
    tk.Label(lado, text="Galeria", font=("Noto Sans", 20, "bold"), bg=LADO,
             fg="#1d1d1f").pack(anchor="w", padx=18, pady=(6, 2))
    tk.Label(lado, text="Neste computador", font=("Noto Sans", 11),
             bg=LADO, fg="#8e8e93").pack(anchor="w", padx=18, pady=(0, 12))
    linhas = {}
    def trocar(filtro):
        estado["filtro"] = filtro
        for chave, linha in linhas.items():
            linha.selecionar(chave == filtro)
        desenhar()
    for chave, icone, nome in [("biblioteca", "B", "Biblioteca"),
                               ("papeis", "P", "Papéis de parede"),
                               ("recentes", "R", "Recentes")]:
        total = len(fotos) if chave == "biblioteca" else (
            len([f for f in fotos if f["grupo"] == "papeis"
                 or "papel-de-parede" in f["nome"]])
            if chave == "papeis" else min(len(fotos), 12))
        linha = LinhaLateral(lado, LADO, icone, nome, total,
                             selecionada=(chave == "biblioteca"),
                             comando=lambda c=chave: trocar(c),
                             cor_icone="#ff375f")
        linha.pack(fill="x", padx=8, pady=1)
        linhas[chave] = linha

    direita = tk.Frame(corpo, bg=FUNDO)
    direita.pack(side="left", fill="both", expand=True)
    cabecalho = tk.Frame(direita, bg=FUNDO)
    cabecalho.pack(fill="x", padx=22, pady=(18, 0))
    titulo = tk.Label(cabecalho, text="Biblioteca",
                      font=("Noto Sans", 22, "bold"), bg=FUNDO,
                      fg="#1d1d1f", anchor="w")
    titulo.pack(side="left")
    # Busca em pilula no canto superior, como no Fotos do macOS.
    def filtrar(texto):
        estado["busca"] = texto
        desenhar()
    busca_caixa, _busca = campo_busca(cabecalho, FUNDO, "Buscar",
                                      filtrar)
    busca_caixa.configure(width=220, height=34)
    busca_caixa.pack(side="right", pady=(4, 0))
    busca_caixa.pack_propagate(False)
    contagem = tk.Label(direita, text="", font=("Noto Sans", 11),
                        bg=FUNDO, fg="#8e8e93", anchor="w")
    contagem.pack(fill="x", padx=22, pady=(0, 10))
    canvas = tk.Canvas(direita, bg=FUNDO, highlightthickness=0)
    canvas.pack(fill="both", expand=True, padx=14, pady=(0, 14))
    grade = tk.Frame(canvas, bg=FUNDO)
    janela_grade = canvas.create_window(0, 0, window=grade, anchor="nw")
    grade.bind("<Configure>", lambda e: (
        canvas.configure(scrollregion=canvas.bbox("all")),
        canvas.itemconfigure(janela_grade, width=canvas.winfo_width())))
    canvas.bind("<Configure>", lambda e:
                canvas.itemconfigure(janela_grade, width=e.width))
    for alvo in (canvas, grade):
        alvo.bind("<MouseWheel>", lambda e: canvas.yview_scroll(
            -1 if e.delta > 0 else 1, "units"))
        alvo.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        alvo.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))
    refs = []
    def ampliar(caminho):
        top = tk.Toplevel(r); top.title(os.path.basename(caminho))
        top.configure(bg="black"); top.resizable(True, True)
        im = Image.open(caminho).convert("RGB"); im.thumbnail((1100, 700))
        ph = ImageTk.PhotoImage(im); refs.append(ph)
        tk.Label(top, image=ph, bg="black").pack()
    def _quadrada(caminho, lado_px=168):
        im = Image.open(caminho).convert("RGB")
        w, h = im.size; corte = min(w, h)
        im = im.crop(((w - corte) // 2, (h - corte) // 2,
                      (w + corte) // 2, (h + corte) // 2))
        return im.resize((lado_px, lado_px))
    def desenhar():
        for filho in grade.winfo_children():
            filho.destroy()
        itens = visiveis()
        nomes = {"biblioteca": "Biblioteca",
                 "papeis": "Papéis de parede", "recentes": "Recentes"}
        titulo.config(text=nomes[estado["filtro"]])
        if estado["busca"].strip():
            total = len(do_filtro())
            contagem.config(text=f"{len(itens)} de {total} "
                            + ("foto" if total == 1 else "fotos"))
        else:
            contagem.config(text=("1 foto" if len(itens) == 1
                                  else f"{len(itens)} fotos"))
        if not itens:
            if estado["busca"].strip():
                texto_vazio = (f'Nenhuma foto para '
                               f'"{estado["busca"].strip()}".')
            else:
                texto_vazio = ("Nenhuma foto ainda. "
                               "Coloque imagens na pasta Imagens.")
            tk.Label(grade, text=texto_vazio,
                     font=("Noto Sans", 13), bg=FUNDO, fg="#6e6e73",
                     justify="center").pack(pady=60)
            return
        colunas = 4
        for i, foto in enumerate(itens[:60]):
            try:
                ph = ImageTk.PhotoImage(_quadrada(foto["caminho"]))
            except Exception:
                continue
            refs.append(ph)
            b = tk.Button(grade, image=ph, relief="flat", bg=FUNDO, bd=0,
                          highlightthickness=0, cursor="hand2",
                          command=lambda c=foto["caminho"]: ampliar(c))
            b.grid(row=i // colunas, column=i % colunas, padx=3, pady=3,
                   sticky="nw")
    desenhar()
    r.mainloop()

# ---------------- Relógio (estilo macOS) ----------------
def app_relogio():
    """Relogio Mundial / Cronometro (com voltas) / Timer (anel de
    progresso, presets, aviso na Ilha Dinamica), abas segmentadas de
    vidro como no macOS."""
    import tkinter as tk, time
    from liquid import BotaoIconeVidro, SegmentadoVidro
    try:
        from macbook import semaforo
    except Exception:
        semaforo = None
    r = janela("Relógio", 860, 620)
    x = max(0, (r.winfo_screenwidth() - 860) // 2)
    y = max(40, (r.winfo_screenheight() - 620) // 2)
    r.geometry(f"860x620+{x}+{y}")
    cab = tk.Frame(r, bg="#f2f2f7"); cab.pack(fill="x", padx=26, pady=(18, 4))
    if semaforo is not None:
        def _zoom():
            try:
                r.attributes("-zoomed", not r.attributes("-zoomed"))
            except Exception:
                r.geometry(f"860x620+{x}+{y}")
        semaforo(cab, "#f2f2f7", ao_fechar=r.destroy,
                 ao_minimizar=r.iconify,
                 ao_maximizar=_zoom).pack(side="left", padx=(0, 16))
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
    grande = tk.Label(pm, font=("Noto Sans", 56, "bold"), bg="white",
                      fg="#1d1d1f"); grande.pack(pady=(16, 0))
    data = tk.Label(pm, font=("Noto Sans", 15), bg="white", fg="#6e6e73")
    data.pack(pady=(0, 10))
    cidades = [("São Paulo", "America/Sao_Paulo"),
               ("Nova York", "America/New_York"),
               ("Londres", "Europe/London"), ("Paris", "Europe/Paris"),
               ("Tóquio", "Asia/Tokyo")]
    linhas_cidade = []
    for nome, _off in cidades:
        linha = tk.Frame(pm, bg="white"); linha.pack(fill="x", padx=70)
        ponto = tk.Label(linha, text="●", font=("Noto Sans", 12),
                         bg="white", fg="#ff9f0a"); ponto.pack(side="left")
        textos = tk.Frame(linha, bg="white")
        textos.pack(side="left", padx=10)
        tk.Label(textos, text=nome, font=("Noto Sans", 15), bg="white",
                 fg="#1d1d1f").pack(anchor="w")
        # como no Relogio Mundial do macOS: "Hoje, +3h" / "Ontem, -2h"
        detalhe = tk.Label(textos, text="", font=("Noto Sans", 11),
                           bg="white", fg="#8e8e93")
        detalhe.pack(anchor="w")
        hora = tk.Label(linha, font=("Noto Sans", 22, "bold"), bg="white",
                        fg="#1d1d1f"); hora.pack(side="right")
        tk.Frame(pm, bg="#ececf1", height=1).pack(fill="x", padx=70, pady=4)
        linhas_cidade.append((ponto, hora, detalhe))

    # ---- Cronômetro ----
    pc = paineis["crono"]
    mostrador = tk.Label(pc, text="00:00,00", font=("Noto Sans", 64, "bold"),
                         bg="white", fg="#1d1d1f")
    mostrador.pack(pady=(36, 10))
    crono = {"inicio": None, "acum": 0.0, "voltas": []}
    bar_c = tk.Frame(pc, bg="white"); bar_c.pack()
    voltas_txt = tk.Frame(pc, bg="white")
    voltas_txt.pack(pady=16)

    def fmt_crono(t):
        return f"{int(t // 60):02d}:{int(t % 60):02d},{int(t * 100) % 100:02d}"

    def tempo_crono():
        return crono["acum"] + (time.time() - crono["inicio"]
                                if crono["inicio"] else 0)

    btn_crono = botao(bar_c, "Iniciar", lambda: alternar_crono())
    btn_crono.pack(side="left", padx=6)

    def alternar_crono():
        # como no macOS: Iniciar -> Pausar -> Continuar
        if crono["inicio"] is None:
            crono["inicio"] = time.time()
            btn_crono.definir_texto("Pausar")
        else:
            crono["acum"] += time.time() - crono["inicio"]
            crono["inicio"] = None
            btn_crono.definir_texto("Continuar")

    def redesenhar_voltas():
        # cada volta mostra o tempo DELA (delta) e o total, como no
        # macOS; com 2+ voltas, a mais rapida fica verde e a mais
        # lenta, vermelha.
        for filho in voltas_txt.winfo_children():
            filho.destroy()
        voltas = crono["voltas"]
        deltas = [v - (voltas[i - 1] if i else 0.0)
                  for i, v in enumerate(voltas)]
        for i in range(max(0, len(voltas) - 6), len(voltas)):
            cor = "#6e6e73"
            if len(deltas) >= 2:
                if deltas[i] == min(deltas):
                    cor = "#248a3d"
                elif deltas[i] == max(deltas):
                    cor = "#d70015"
            linha = tk.Frame(voltas_txt, bg="white")
            linha.pack(fill="x")
            tk.Label(linha, text=f"Volta {i + 1}",
                     font=("Noto Sans", 13), bg="white",
                     fg=cor).pack(side="left", padx=(0, 28))
            tk.Label(linha, text=fmt_crono(deltas[i]),
                     font=("Noto Sans", 13, "bold"), bg="white",
                     fg=cor).pack(side="left", padx=(0, 28))
            tk.Label(linha, text=fmt_crono(voltas[i]),
                     font=("Noto Sans", 13), bg="white",
                     fg="#8e8e93").pack(side="left")

    def volta():
        if crono["inicio"] is not None:
            crono["voltas"].append(tempo_crono())
            redesenhar_voltas()

    def zerar_crono():
        crono.update(inicio=None, acum=0.0, voltas=[])
        btn_crono.definir_texto("Iniciar")
        redesenhar_voltas()

    botao(bar_c, "Volta", volta, "#e8e8ed", "#1d1d1f").pack(side="left", padx=6)
    botao(bar_c, "Zerar", zerar_crono,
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
        from macbook import agora as _agora_demo
        agora = _agora_demo()
        grande.config(text=agora.strftime("%H:%M"))
        dias = ["segunda-feira", "terça-feira", "quarta-feira",
                "quinta-feira", "sexta-feira", "sábado", "domingo"]
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
                 "julho", "agosto", "setembro", "outubro", "novembro",
                 "dezembro"]
        data.config(text=f"{dias[agora.weekday()]}, {agora.day} de "
                         f"{meses[agora.month - 1]} de {agora.year}")
        # fusos reais (com horario de verao de cada cidade), nao
        # deslocamentos fixos: a diferenca muda ao longo do ano.
        try:
            from zoneinfo import ZoneInfo
            base = agora.replace(tzinfo=ZoneInfo("America/Sao_Paulo"))
        except Exception:
            base = None
        for (ponto, hora, detalhe), (_nome, zona) in zip(linhas_cidade,
                                                         cidades):
            if base is not None:
                local = base.astimezone(ZoneInfo(zona))
                dif_h = round((local.utcoffset() - base.utcoffset())
                              .total_seconds() / 3600)
                dif_d = (local.date() - base.date()).days
            else:
                local, dif_h, dif_d = agora, 0, 0
            hora.config(text=local.strftime("%H:%M"))
            ponto.config(fg="#ff9f0a" if 6 <= local.hour < 18 else "#5e5ce6")
            dia = {0: "Hoje", 1: "Amanhã", -1: "Ontem"}.get(dif_d, "Hoje")
            detalhe.config(text=dia if dif_h == 0
                           else f"{dia}, {dif_h:+d}h")
        mostrador.config(text=fmt_crono(tempo_crono()))
        desenhar_anel()
        r.after(100, tick)

    mostrar("mundial"); tick(); r.mainloop()

# ---------------- Clima (Open-Meteo, gratis, sem chave) ----------------
def app_clima():
    """Clima estilo app Tempo do macOS: cidade, temperatura grande e
    fina, condicao, "Max.: x  Min.: y" do dia, cartoes de detalhe
    (sensacao, umidade, vento, chuva), faixa das proximas horas
    (Agora + 5 horas, com icone, temperatura e chance de chuva) e
    previsao de 5 dias em linhas com a faixa de temperatura (barra
    min->max na escala da semana), "Hoje" na primeira linha.
    Dados reais do Open-Meteo."""
    import tkinter as tk
    r = janela("Clima", 760, 720)
    # centralizada na tela, abaixo da barra de menus (como no macOS)
    r.update_idletasks()
    _x = max((r.winfo_screenwidth() - 760) // 2, 0)
    _y = max((r.winfo_screenheight() - 720) // 2, 64)
    r.geometry(f"760x720+{_x}+{_y}")
    topo_titulo = tk.Frame(r, bg="#f2f2f7")
    topo_titulo.pack(fill="x", padx=26, pady=(8, 2))
    try:
        from macbook import semaforo
        semaforo(topo_titulo, "#f2f2f7", ao_fechar=r.destroy,
                 ao_minimizar=r.iconify).pack(side="left", padx=(0, 12))
    except Exception:
        pass
    tk.Label(topo_titulo, text="Clima", font=("Noto Sans", 24, "bold"),
             bg="#f2f2f7", fg="#1d1d1f").pack(side="left")
    topo = topo_titulo
    entrada = tk.Entry(topo, font=("Noto Sans", 13), relief="flat", bg="white",
                       highlightthickness=1, highlightbackground="#d2d2d7")
    entrada.pack(side="left", fill="x", expand=True, padx=(16, 0), ipady=5)
    entrada.insert(0, "São Paulo")
    c = cartao(r)
    c.master.pack_configure(pady=(8, 8))
    cidade = tk.Label(c, font=("Noto Sans", 22, "bold"), bg="white",
                      fg="#1d1d1f"); cidade.pack(pady=(5, 0))
    temp = tk.Label(c, text="…", font=("Noto Sans", 38), bg="white",
                    fg="#1d1d1f"); temp.pack()
    desc = tk.Label(c, font=("Noto Sans", 15, "bold"), bg="white",
                    fg="#3a3a3c"); desc.pack()
    faixa = tk.Label(c, font=("Noto Sans", 14), bg="white",
                     fg="#1d1d1f"); faixa.pack(pady=(2, 0))
    detalhes = tk.Frame(c, bg="white"); detalhes.pack(pady=(5, 1))
    titulo_horas = tk.Label(c, text="PRÓXIMAS HORAS",
                            font=("Noto Sans", 11, "bold"), bg="white",
                            fg="#8e8e93")
    titulo_horas.pack(anchor="w", padx=30, pady=(4, 0))
    horas = tk.Frame(c, bg="white"); horas.pack(pady=(1, 1))
    titulo_dias = tk.Label(c, text="PREVISÃO DE 5 DIAS",
                           font=("Noto Sans", 11, "bold"), bg="white",
                           fg="#8e8e93")
    titulo_dias.pack(anchor="w", padx=30, pady=(4, 0))
    dias = tk.Frame(c, bg="white"); dias.pack(fill="x", padx=30, pady=(0, 6))
    codigos = {0: "Céu limpo", 1: "Quase limpo",
               2: "Parcialmente nublado", 3: "Nublado",
               45: "Neblina", 48: "Neblina", 51: "Garoa",
               53: "Garoa", 55: "Garoa", 61: "Chuva",
               63: "Chuva", 65: "Chuva forte", 80: "Pancadas",
               81: "Pancadas", 82: "Pancadas fortes",
               95: "Tempestade"}

    def _cor_temp(t):
        # azul (frio) -> verde -> amarelo -> laranja (quente), como no macOS
        paradas = [(0, (64, 156, 255)), (15, (48, 209, 178)),
                   (24, (255, 214, 10)), (32, (255, 122, 26))]
        if t <= paradas[0][0]:
            rgb = paradas[0][1]
        elif t >= paradas[-1][0]:
            rgb = paradas[-1][1]
        else:
            for (t0, c0), (t1, c1) in zip(paradas, paradas[1:]):
                if t0 <= t <= t1:
                    k = (t - t0) / (t1 - t0)
                    rgb = tuple(round(a + (b - a) * k)
                                for a, b in zip(c0, c1))
                    break
        return "#%02x%02x%02x" % rgb

    def _detalhe(rotulo, valor):
        f = tk.Frame(detalhes, bg="#f2f2f7")
        f.pack(side="left", padx=5, ipadx=14, ipady=2)
        tk.Label(f, text=rotulo.upper(), font=("Noto Sans", 10, "bold"),
                 bg="#f2f2f7", fg="#8e8e93").pack()
        tk.Label(f, text=valor, font=("Noto Sans", 15, "bold"),
                 bg="#f2f2f7", fg="#1d1d1f").pack()

    def buscar():
        nome = entrada.get().strip() or "São Paulo"
        desc.config(text="Buscando…")
        def trabalho():
            try:
                q = urllib.parse.quote(nome)
                with urllib.request.urlopen(
                    f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=1&language=pt",
                    timeout=12) as resp:
                    geo = json.load(resp)["results"][0]
                url = ("https://api.open-meteo.com/v1/forecast?"
                       f"latitude={geo['latitude']}&longitude={geo['longitude']}"
                       "&current=temperature_2m,apparent_temperature,weather_code,"
                       "relative_humidity_2m,wind_speed_10m"
                       "&hourly=temperature_2m,weather_code,"
                       "precipitation_probability"
                       "&daily=temperature_2m_max,temperature_2m_min,weather_code,"
                       "precipitation_probability_max"
                       "&timezone=auto&forecast_days=5")
                with urllib.request.urlopen(url, timeout=12) as resp:
                    dados = json.load(resp)
                atual = dados["current"]; diario = dados["daily"]
                def mostrar():
                    cidade.config(text=geo["name"])
                    temp.config(text=f"{round(atual['temperature_2m'])}°")
                    desc.config(text=codigos.get(atual["weather_code"], "—"))
                    faixa.config(
                        text=f"Máx.: {round(diario['temperature_2m_max'][0])}°"
                             f"   Mín.: {round(diario['temperature_2m_min'][0])}°")
                    for w in detalhes.winfo_children():
                        w.destroy()
                    _detalhe("Sensação",
                             f"{round(atual['apparent_temperature'])}°")
                    _detalhe("Umidade", f"{atual['relative_humidity_2m']}%")
                    _detalhe("Vento",
                             f"{round(atual['wind_speed_10m'])} km/h")
                    chuva = diario.get("precipitation_probability_max",
                                       [None])[0]
                    _detalhe("Chuva",
                             f"{chuva}%" if chuva is not None else "—")
                    for w in horas.winfo_children():
                        w.destroy()
                    horario = dados.get("hourly") or {}
                    tempos = horario.get("time") or []
                    # comeca na hora atual da cidade (nao na do aparelho)
                    agora = str(atual.get("time") or "")[:13]
                    inicio = next((i for i, t in enumerate(tempos)
                                   if str(t)[:13] >= agora), 0)
                    for pos in range(6):
                        i = inicio + pos
                        if i >= len(tempos):
                            break
                        coluna = tk.Frame(horas, bg="#f2f2f7")
                        coluna.pack(side="left", padx=4, ipadx=13,
                                    ipady=1)
                        rotulo = ("Agora" if pos == 0 else
                                  f"{str(tempos[i])[11:13]}h")
                        tk.Label(coluna, text=rotulo,
                                 font=("Noto Sans", 11, "bold"),
                                 bg="#f2f2f7", fg="#6e6e73").pack()
                        icone = codigos.get(
                            horario["weather_code"][i], "—").split()[-1]
                        tk.Label(coluna, text=icone,
                                 font=("Noto Sans", 14),
                                 bg="#f2f2f7").pack()
                        tk.Label(
                            coluna,
                            text=f"{round(horario['temperature_2m'][i])}°",
                            font=("Noto Sans", 14, "bold"),
                            bg="#f2f2f7", fg="#1d1d1f").pack()
                        chance = (horario.get(
                            "precipitation_probability") or [None] * (i + 1))[i]
                        tk.Label(
                            coluna,
                            text=(f"chuva {chance}%" if chance else " "),
                            font=("Noto Sans", 10, "bold"),
                            bg="#f2f2f7", fg="#0071e3").pack()
                    for w in dias.winfo_children():
                        w.destroy()
                    mins = diario["temperature_2m_min"]
                    maxs = diario["temperature_2m_max"]
                    lo, hi = min(mins), max(maxs)
                    amplitude = max(hi - lo, 1)
                    nomes = ["seg.", "ter.", "qua.", "qui.", "sex.",
                             "sáb.", "dom."]
                    for i in range(5):
                        linha = tk.Frame(dias, bg="white")
                        linha.pack(fill="x", pady=1)
                        d = datetime.date.fromisoformat(diario["time"][i])
                        tk.Label(linha,
                                 text="Hoje" if i == 0 else nomes[d.weekday()],
                                 font=("Noto Sans", 14, "bold"), bg="white",
                                 fg="#1d1d1f", width=6,
                                 anchor="w").pack(side="left")
                        tk.Label(linha,
                                 text=codigos.get(
                                     diario["weather_code"][i], "—").split()[-1],
                                 font=("Noto Sans", 16), bg="white",
                                 width=3).pack(side="left")
                        tk.Label(linha, text=f"{round(mins[i])}°",
                                 font=("Noto Sans", 14, "bold"), bg="white",
                                 fg="#8e8e93", width=4,
                                 anchor="e").pack(side="left")
                        barra = tk.Canvas(linha, width=190, height=8,
                                          bg="white", highlightthickness=0)
                        barra.pack(side="left", padx=8)
                        barra.create_rectangle(0, 1, 190, 7, fill="#e5e5ea",
                                               outline="")
                        x0 = (mins[i] - lo) / amplitude * 190
                        x1 = (maxs[i] - lo) / amplitude * 190
                        # gradiente em fatias, da cor da minima a da maxima
                        fatias = 24
                        for k in range(fatias):
                            xa = x0 + (x1 - x0) * k / fatias
                            xb = x0 + (x1 - x0) * (k + 1) / fatias
                            t = mins[i] + (maxs[i] - mins[i]) * k / fatias
                            barra.create_rectangle(
                                xa, 1, xb + 1, 7, fill=_cor_temp(t),
                                outline="")
                        tk.Label(linha, text=f"{round(maxs[i])}°",
                                 font=("Noto Sans", 14, "bold"), bg="white",
                                 fg="#1d1d1f", width=4,
                                 anchor="w").pack(side="left")
                r.after(0, mostrar)
            except Exception:
                r.after(0, lambda: desc.config(
                    text="Sem internet ou cidade não encontrada. "
                         "Tente de novo."))
        threading.Thread(target=trabalho, daemon=True).start()
    botao(topo, "Buscar", buscar).pack(side="left", padx=(10, 0))
    entrada.bind("<Return>", lambda e: buscar())
    buscar(); r.mainloop()

# ---------------- Traduzir (MyMemory, gratis) ----------------
def app_traduzir():
    """Traduzir estilo app Tradução do macOS: semáforo, janela
    centralizada, pílulas de idioma clicáveis (clicar troca o idioma)
    com botão ⇄ redondo no meio, dois painéis lado a lado (original |
    tradução), contador de caracteres, Limpar/Copiar e tradução
    automática enquanto digita (com espera curta)."""
    import tkinter as tk
    r = janela("Traduzir", 880, 620)
    r.update_idletasks()
    _x = max((r.winfo_screenwidth() - 880) // 2, 0)
    _y = max((r.winfo_screenheight() - 620) // 2, 72)
    r.geometry(f"880x620+{_x}+{_y}")
    topo = tk.Frame(r, bg="#f2f2f7")
    topo.pack(fill="x", padx=26, pady=(12, 4))
    try:
        from macbook import semaforo
        semaforo(topo, "#f2f2f7", ao_fechar=r.destroy,
                 ao_minimizar=r.iconify).pack(side="left", padx=(0, 12))
    except Exception:
        pass
    tk.Label(topo, text="Traduzir", font=("Noto Sans", 26, "bold"),
             bg="#f2f2f7", fg="#1d1d1f").pack(side="left")
    tk.Label(topo, text="grátis, pela internet",
             font=("Noto Sans", 12), bg="#f2f2f7",
             fg="#6e6e73").pack(side="left", padx=(10, 0), pady=(10, 0))
    c = cartao(r)
    idiomas = [("Português", "pt"), ("Inglês", "en"),
               ("Espanhol", "es"), ("Francês", "fr"),
               ("Alemão", "de"), ("Japonês", "ja")]
    estado = {"de": "pt", "para": "en", "timer": None}
    nomes = {cod: nome for nome, cod in idiomas}

    bar = tk.Frame(c, bg="white"); bar.pack(fill="x", padx=20, pady=(16, 10))
    bar.columnconfigure(0, weight=1); bar.columnconfigure(2, weight=1)

    def _pilula(coluna, chave):
        b = tk.Label(bar, text=nomes[estado[chave]],
                     font=("Noto Sans", 14, "bold"), bg="#f2f2f7",
                     fg="#1d1d1f", padx=18, pady=7, cursor="hand2")
        b.grid(row=0, column=coluna, sticky="ew")
        def ciclar(_e=None):
            codigos = [cod for _n, cod in idiomas]
            outro = estado["para" if chave == "de" else "de"]
            i = codigos.index(estado[chave])
            for passo in range(1, len(codigos) + 1):
                novo = codigos[(i + passo) % len(codigos)]
                if novo != outro:
                    estado[chave] = novo
                    break
            atualizar_rotulos(); traduzir()
        b.bind("<Button-1>", ciclar)
        return b

    pil_de = _pilula(0, "de"); pil_para = _pilula(2, "para")

    def atualizar_rotulos():
        pil_de.config(text=nomes[estado["de"]] + "  ▾")
        pil_para.config(text=nomes[estado["para"]] + "  ▾")

    def trocar():
        estado["de"], estado["para"] = estado["para"], estado["de"]
        texto_origem = origem.get("1.0", "end").strip()
        texto_destino = destino.get("1.0", "end").strip()
        if texto_destino and texto_destino != "Traduzindo…":
            origem.delete("1.0", "end"); origem.insert("1.0", texto_destino)
            destino.delete("1.0", "end"); destino.insert("1.0", texto_origem)
        atualizar_rotulos(); contar(); traduzir()

    troca = tk.Label(bar, text="⇄", font=("Noto Sans", 16, "bold"),
                     bg="#0071e3", fg="white", width=3, pady=5,
                     cursor="hand2")
    troca.grid(row=0, column=1, padx=10)
    troca.bind("<Button-1>", lambda _e: trocar())
    atualizar_rotulos()

    paineis = tk.Frame(c, bg="white")
    paineis.columnconfigure(0, weight=1); paineis.columnconfigure(1, weight=1)
    paineis.rowconfigure(0, weight=1)
    origem = tk.Text(paineis, font=("Noto Sans", 17), height=8,
                     relief="flat",
                     bg="#f2f2f7", fg="#1d1d1f", wrap="word",
                     padx=16, pady=14, insertbackground="#0071e3")
    origem.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
    origem.insert("1.0", "Olá, tudo bem?")
    destino = tk.Text(paineis, font=("Noto Sans", 17), height=8,
                      relief="flat",
                      bg="#eef6ff", fg="#1d1d1f", wrap="word",
                      padx=16, pady=14)
    destino.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

    rodape = tk.Frame(c, bg="white")
    rodape.pack(side="bottom", fill="x", padx=20, pady=(10, 16))
    paineis.pack(fill="both", expand=True, padx=20)
    contador = tk.Label(rodape, text="0 caracteres",
                        font=("Noto Sans", 11), bg="white", fg="#8e8e93")
    contador.pack(side="left")

    def contar(_e=None):
        n = len(origem.get("1.0", "end").strip())
        contador.config(text=f"{n} caractere" + ("" if n == 1 else "s"))

    def limpar():
        origem.delete("1.0", "end"); destino.delete("1.0", "end")
        contar(); origem.focus_set()

    def copiar():
        texto = destino.get("1.0", "end").strip()
        if texto:
            r.clipboard_clear(); r.clipboard_append(texto)
            contador.config(text="Tradução copiada ✓")
            r.after(1600, contar)

    botao(rodape, "Traduzir", lambda: traduzir()).pack(side="right")
    botao(rodape, "Copiar", copiar, "#e8e8ed", "#1d1d1f").pack(
        side="right", padx=(0, 8))
    botao(rodape, "Limpar", limpar, "#e8e8ed", "#1d1d1f").pack(
        side="right", padx=(0, 8))

    def traduzir():
        texto = origem.get("1.0", "end").strip()
        if not texto:
            destino.delete("1.0", "end"); return
        destino.delete("1.0", "end"); destino.insert("1.0", "Traduzindo…")
        de, para = estado["de"], estado["para"]
        def trabalho():
            resultado = None
            q = urllib.parse.quote(texto)
            # servico gratuito 1: Google Translate (endpoint publico)
            try:
                url = ("https://translate.googleapis.com/translate_a/single"
                       f"?client=gtx&sl={de}&tl={para}&dt=t&q={q}")
                req = urllib.request.Request(
                    url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    dados = json.load(resp)
                resultado = "".join(p[0] for p in dados[0] if p[0]) or None
            except Exception:
                pass
            # servico gratuito 2: Google clients5 (dict-chrome-ex)
            if not resultado:
                try:
                    url = ("https://clients5.google.com/translate_a/t"
                           f"?client=dict-chrome-ex&sl={de}&tl={para}&q={q}")
                    req = urllib.request.Request(
                        url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        dados = json.load(resp)
                    if dados and isinstance(dados[0], str):
                        resultado = dados[0] or None
                    elif dados and dados[0] and isinstance(dados[0][0], str):
                        resultado = dados[0][0] or None
                except Exception:
                    pass
            # servico gratuito 3: MyMemory
            if not resultado:
                try:
                    url = (f"https://api.mymemory.translated.net/get?q={q}"
                           f"&langpair={de}|{para}")
                    with urllib.request.urlopen(url, timeout=15) as resp:
                        dados = json.load(resp)
                    t = dados["responseData"]["translatedText"]
                    resultado = None if "MYMEMORY WARNING" in t else t
                except Exception:
                    pass
            if not resultado:
                resultado = ("Os serviços gratuitos de tradução não "
                             "responderam agora (limite do dia ou sem "
                             "internet). Tente de novo mais tarde.")
            def mostrar():
                # so mostra se o texto/idiomas nao mudaram no caminho
                if (origem.get("1.0", "end").strip() == texto
                        and estado["de"] == de and estado["para"] == para):
                    destino.delete("1.0", "end")
                    destino.insert("1.0", resultado)
            r.after(0, mostrar)
        threading.Thread(target=trabalho, daemon=True).start()

    def ao_digitar(_e=None):
        contar()
        if estado["timer"]:
            r.after_cancel(estado["timer"])
        estado["timer"] = r.after(700, traduzir)

    origem.bind("<KeyRelease>", ao_digitar)
    contar(); traduzir(); origem.focus_set()
    r.mainloop()

# ---------------- Telefone ----------------
def _formatar_telefone(bruto):
    """Formata no padrão brasileiro enquanto digita:
    (11) 98765-4321 / (11) 3456-7890; com + mantém o código do país."""
    if not bruto:
        return ""
    if bruto.startswith("+") or "*" in bruto or "#" in bruto:
        return bruto
    d = bruto
    if len(d) <= 2:
        return "(" + d
    resto = d[2:]
    corte = 5 if len(d) > 10 else 4
    if len(resto) <= corte:
        return f"({d[:2]}) {resto}"
    return f"({d[:2]}) {resto[:corte]}-{resto[corte:corte + 4]}" + (
        resto[corte + 4:] and " " + resto[corte + 4:] or "")

def app_telefone():
    """Telefone estilo iPhone/macOS: janela centralizada com
    semáforo, teclado circular com letras (2 ABC, 3 DEF…), número
    formatado no padrão brasileiro enquanto digita e botão verde
    de chamada. Sem fingir chip: a chamada vai pela internet
    (WhatsApp/Telegram), como o aviso na tela explica."""
    import tkinter as tk
    FUNDO, BARRA, TEXTO, TEXTO2 = "#f2f2f7", "#f5f5f7", "#1d1d1f", "#6e6e73"
    r = janela("Telefone", 520, 728)
    r.configure(bg=FUNDO)
    r.update_idletasks()
    _x = max((r.winfo_screenwidth() - 520) // 2, 0)
    _y = max((r.winfo_screenheight() - 728) // 2, 64)
    r.geometry(f"520x728+{_x}+{_y}")
    estado = {"bruto": "", "zoom": False}

    def alternar_zoom():
        estado["zoom"] = not estado["zoom"]
        r.geometry("620x780" if estado["zoom"] else "520x728")

    topo = tk.Frame(r, bg=BARRA, height=54)
    topo.pack(fill="x"); topo.pack_propagate(False)
    try:
        from macbook import semaforo
        semaforo(topo, BARRA, ao_fechar=r.destroy,
                 ao_minimizar=r.iconify,
                 ao_maximizar=alternar_zoom).pack(
                     side="left", padx=12, pady=13)
    except Exception:
        pass
    tk.Label(topo, text="Telefone", font=("Noto Sans", 15, "bold"),
             bg=BARRA, fg=TEXTO).place(relx=0.5, rely=0.5, anchor="center")
    tk.Label(topo, text="Teclado", font=("Noto Sans", 11, "bold"),
             bg="#e8e8ed", fg=TEXTO2, padx=12, pady=5).pack(
                 side="right", padx=16, pady=11)

    numero = tk.Label(r, text="Digite um número",
                      font=("Noto Sans", 17), bg=FUNDO, fg="#aeaeb2")
    numero.pack(pady=(12, 0))
    status = tk.Label(r, text="", font=("Noto Sans", 11),
                      bg=FUNDO, fg=TEXTO2)
    status.pack(pady=(0, 2))

    grade = tk.Frame(r, bg=FUNDO); grade.pack()
    teclas = [("1", ""), ("2", "ABC"), ("3", "DEF"),
              ("4", "GHI"), ("5", "JKL"), ("6", "MNO"),
              ("7", "PQRS"), ("8", "TUV"), ("9", "WXYZ"),
              ("*", ""), ("0", "+"), ("#", "")]

    def atualizar():
        bruto = estado["bruto"]
        if bruto:
            numero.config(text=_formatar_telefone(bruto),
                          font=("Noto Sans", 32), fg=TEXTO)
        else:
            numero.config(text="Digite um número",
                          font=("Noto Sans", 17), fg="#aeaeb2")
        cor_apagar = TEXTO if bruto else "#d1d1d6"
        for item in apagar.find_withtag("glifo"):
            apagar.itemconfigure(item, outline=cor_apagar) \
                if apagar.type(item) == "polygon" else \
                apagar.itemconfigure(item, fill=cor_apagar)

    def digitar(tecla):
        if len(estado["bruto"]) < 16:
            estado["bruto"] += tecla
            status.config(text="")
            atualizar()

    def apagar_um(_e=None):
        estado["bruto"] = estado["bruto"][:-1]
        atualizar()

    for i, (tecla, letras) in enumerate(teclas):
        c = tk.Canvas(grade, width=70, height=70, bg=FUNDO,
                      highlightthickness=0, cursor="hand2")
        c.grid(row=i // 3, column=i % 3, padx=13, pady=4)
        c.create_oval(3, 3, 67, 67, fill="#ffffff", outline="#e0e0ea")
        c.create_text(35, 29 if letras else 35, text=tecla,
                      font=("Noto Sans", 25), fill=TEXTO)
        if letras:
            c.create_text(35, 50, text=letras,
                          font=("Noto Sans", 9, "bold"), fill=TEXTO2)
        c.bind("<Button-1>", lambda _e, t=tecla: digitar(t))

    linha = tk.Frame(r, bg=FUNDO); linha.pack(pady=(2, 0))
    tk.Frame(linha, bg=FUNDO, width=96, height=70).grid(row=0, column=0)

    def chamar(_e=None):
        digitos = "".join(ch for ch in estado["bruto"] if ch.isdigit())
        if len(digitos) < 10:
            status.config(text="Digite o DDD e o número para chamar "
                               "pela internet.")
            return
        if not estado["bruto"].startswith("+") and len(digitos) <= 11:
            digitos = "55" + digitos
        status.config(text="Abrindo a conversa no WhatsApp…")
        sh(web("whatsapp", f"https://wa.me/{digitos}"))

    chamar_btn = tk.Canvas(linha, width=70, height=70, bg=FUNDO,
                           highlightthickness=0, cursor="hand2")
    chamar_btn.grid(row=0, column=1, padx=13)
    chamar_btn.create_oval(3, 3, 67, 67, fill="#30d158", outline="")
    chamar_btn.create_text(35, 35, text="Ligar", font=("Noto Sans", 24),
                           fill="white")
    chamar_btn.bind("<Button-1>", chamar)

    apagar = tk.Canvas(linha, width=70, height=70, bg=FUNDO,
                       highlightthickness=0, cursor="hand2")
    apagar.grid(row=0, column=2, padx=13)
    # ⌫ desenhado à mão (a fonte renderiza o glifo como envelope)
    apagar.create_polygon(24, 22, 52, 22, 52, 48, 24, 48, 12, 35,
                          outline="#d1d1d6", fill="", width=2,
                          tags="glifo")
    apagar.create_line(32, 29, 44, 41, fill="#d1d1d6", width=2,
                       tags="glifo")
    apagar.create_line(44, 29, 32, 41, fill="#d1d1d6", width=2,
                       tags="glifo")
    apagar.bind("<Button-1>", apagar_um)

    aviso = tk.Label(
        r, text="Sem chip de celular: no UTM SE do iPad não dá pra "
                "fazer ligação comum.\nO botão verde chama pela "
                "internet (WhatsApp), ou use o Telegram:",
        font=("Noto Sans", 11), bg=FUNDO, fg=TEXTO2,
        wraplength=460, justify="center")
    aviso.pack(pady=(6, 4))
    bar = tk.Frame(r, bg=FUNDO); bar.pack(pady=(0, 12))
    botao(bar, "WhatsApp",
          lambda: sh(web("whatsapp", "https://web.whatsapp.com/")),
          "#25d366").pack(side="left", padx=5)
    botao(bar, "Telegram",
          lambda: sh(web("telegram", "https://web.telegram.org/")),
          "#229ed9").pack(side="left", padx=5)
    r.bind("<Key>", lambda e: digitar(e.char)
           if e.char and e.char in "0123456789*#+"
           and not (e.char == "+" and estado["bruto"]) else None)
    r.bind("<BackSpace>", apagar_um)
    r.bind("<Return>", chamar)
    atualizar()
    r.mainloop()

# ---------------- Unity ----------------
def app_unity():
    """Unity estilo MacBook: icone original, pilula de estado real
    (instalado ou nao, conferido no disco) e linhas de informacao
    como nas telas de Ajustes do macOS."""
    import shutil
    import tkinter as tk
    r = janela("Unity", 760, 600)
    x = max(0, (r.winfo_screenwidth() - 760) // 2)
    y = max(40, (r.winfo_screenheight() - 600) // 2)
    r.geometry(f"760x600+{x}+{y}")
    topo_j = tk.Frame(r, bg="#f2f2f7")
    topo_j.pack(fill="x", padx=24, pady=(16, 2))
    try:
        from macbook import semaforo as _sem
        def _zoom():
            try:
                r.attributes("-zoomed", not r.attributes("-zoomed"))
            except Exception:
                r.geometry(f"760x600+{x}+{y}")
        _sem(topo_j, "#f2f2f7", ao_fechar=r.destroy,
             ao_minimizar=r.iconify, ao_maximizar=_zoom).pack(
                 side="left", padx=(0, 16))
    except Exception:
        pass
    tk.Label(topo_j, text="Unity", font=("Noto Sans", 26, "bold"),
             bg="#f2f2f7", fg="#1d1d1f").pack(side="left")
    tk.Label(topo_j, text="  Criar jogos em 3D", font=("Noto Sans", 13),
             bg="#f2f2f7", fg="#6e6e73").pack(side="left", pady=(8, 0))
    c = cartao(r)
    hub = shutil.which("unityhub") or (
        os.path.join(HOME, ".local/unity/UnityHub.AppImage")
        if os.path.exists(os.path.join(HOME, ".local/unity/UnityHub.AppImage"))
        else None)
    topo = tk.Frame(c, bg="white"); topo.pack(pady=(20, 2))
    _ic = icone_app("unity", 76)
    if _ic:
        _l = tk.Label(topo, image=_ic, bg="white"); _l.image = _ic
        _l.pack(side="left", padx=(0, 18))
    lado = tk.Frame(topo, bg="white"); lado.pack(side="left", anchor="w")
    tk.Label(lado, text="Unity Hub", font=("Noto Sans", 22, "bold"),
             bg="white", fg="#1d1d1f").pack(anchor="w")
    # pilula de estado: verde = instalado de verdade, cinza = ainda nao
    pil = tk.Canvas(lado, width=190, height=26, bg="white",
                    highlightthickness=0)
    pil.pack(anchor="w", pady=(6, 0))
    cor = "#34c759" if hub else "#8e8e93"
    texto = "Instalado neste computador" if hub else "Ainda não instalado"
    from liquid import _rr
    _rr(pil, 2, 3, 188, 23, 10, fill="#f2f2f7", outline="")
    pil.create_oval(12, 9, 20, 17, fill=cor, outline="")
    pil.create_text(27, 13, anchor="w", text=texto,
                    font=("Noto Sans", 10), fill="#1d1d1f")
    tk.Label(c, text="O Unity Hub tem versão oficial pra computador e instala por aqui.\n"
             "Ele é grande, então não vem dentro do sistema: instala quando\n"
             "você quiser, no Wi-Fi. No UTM SE do iPad ele fica bem lento;\n"
             "num PC roda melhor.",
             font=("Noto Sans", 12), bg="white", fg="#3a3a3c",
             justify="center").pack(padx=30, pady=(10, 4))
    # linhas de informacao estilo Ajustes (rotulo a esquerda, valor a direita)
    linhas = [("Tamanho do Hub", "centenas de MB"),
              ("Tamanho do editor", "vários GB"),
              ("Onde roda melhor", "PC; no iPad, lento"),
              ("Conta Unity", "grátis, no primeiro uso")]
    caixa = tk.Frame(c, bg="#f2f2f7"); caixa.pack(fill="x", padx=44, pady=(10, 2))
    for i, (rot, val) in enumerate(linhas):
        lin = tk.Frame(caixa, bg="#f2f2f7"); lin.pack(fill="x", padx=16, pady=7)
        tk.Label(lin, text=rot, font=("Noto Sans", 12), bg="#f2f2f7",
                 fg="#1d1d1f").pack(side="left")
        tk.Label(lin, text=val, font=("Noto Sans", 12), bg="#f2f2f7",
                 fg="#6e6e73").pack(side="right")
        if i < len(linhas) - 1:
            tk.Frame(caixa, bg="#e4e4ee", height=1).pack(fill="x", padx=16)
    bar = tk.Frame(c, bg="white"); bar.pack(pady=16)
    if hub:  # ja instalado: abre direto, sem passar pelo instalador
        botao(bar, "Abrir o Unity Hub", lambda: sh(f'"{hub}"')).pack(side="left", padx=6)
    else:
        botao(bar, "Instalar o Unity Hub", lambda: sh(
            f'xfce4-terminal --hold -e bash "{PROJ}/instalar-unity.sh"')).pack(side="left", padx=6)
    botao(bar, "Aprender Unity (web)", lambda: sh(
        web("unity-learn", "https://learn.unity.com/")), "#e8e8ed", "#1d1d1f").pack(side="left", padx=6)
    r.mainloop()

# ---------------- Biblioteca de Aplicativos ----------------
def _sem_acento(texto):
    """Minusculas sem acento, para a busca achar 'Câmera' digitando
    'camera' e 'Configurações' digitando 'configuracoes', igual à
    busca do MacBook."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                   if not unicodedata.combining(c))

def app_biblioteca():
    """Biblioteca de Aplicativos estilo App Library do iOS: busca no
    topo, grupos por categoria com os icones originais, Sugestoes com
    os recentes. Substitui a antiga aba de apps (Launchpad)."""
    import tkinter as tk
    r = janela("Biblioteca de Aplicativos", 1060, 700)
    r.configure(bg="#0d1626")
    # Semáforo MacBook no canto (fechar/minimizar/zoom), igual às
    # outras janelas do sistema (Notas, Arquivos, Ajustes...).
    _zoom_bib = {"ligado": False}
    def _alternar_zoom_bib():
        _zoom_bib["ligado"] = not _zoom_bib["ligado"]
        r.geometry("1180x760" if _zoom_bib["ligado"] else "1060x700")
    try:
        from macbook import semaforo as _semaforo
        _semaforo(r, "#0d1626", ao_fechar=r.destroy,
                  ao_minimizar=r.iconify,
                  ao_maximizar=_alternar_zoom_bib).place(x=16, y=14)
    except Exception:
        pass
    tk.Label(r, text="Biblioteca de Aplicativos", font=("Noto Sans", 26, "bold"),
             bg="#0d1626", fg="white").pack(pady=(20, 2))
    tk.Label(r, text=f"{len(APPS)} aplicativos · toque para abrir",
             font=("Noto Sans", 12), bg="#0d1626",
             fg="#8fa3c4").pack(pady=(0, 10))
    busca_fundo = tk.Canvas(r, height=46, bg="#0d1626",
                            highlightthickness=0, bd=0)
    busca_fundo.pack(fill="x", padx=120)
    busca = tk.Entry(busca_fundo, font=("Noto Sans", 14), relief="flat",
                     bg="#1c2a44", fg="white", insertbackground="white",
                     bd=0, highlightthickness=0)
    _busca_item = busca_fundo.create_window(26, 23, window=busca,
                                            anchor="w", width=760)
    def _pilula_busca(e):
        from liquid import _rr
        busca_fundo.delete("pilula")
        _rr(busca_fundo, 1, 1, e.width - 1, 45, 22, fill="#1c2a44",
            outline="#3a4f78", tags="pilula")
        # o campo acompanha a largura da janela (zoom/redimensionar)
        busca_fundo.itemconfigure(_busca_item,
                                  width=max(200, e.width - 52))
        busca_fundo.tag_raise(_busca_item)
    busca_fundo.bind("<Configure>", _pilula_busca)
    # Placeholder cinza que some ao clicar e volta se ficar vazio
    # (sem foco automatico, senao ele sumia ao abrir a janela).
    def _placeholder():
        busca.delete(0, "end")
        busca.config(fg="#8fa3c4")
        busca.insert(0, "Buscar na biblioteca")
    _placeholder()
    def _foco_busca(_e):
        if busca.get().startswith("Buscar"):
            busca.delete(0, "end")
            busca.config(fg="white")
    busca.bind("<FocusIn>", _foco_busca)
    busca.bind("<FocusOut>", lambda e: _placeholder()
               if not busca.get().strip() else None)
    tela = tk.Canvas(r, bg="#0d1626", highlightthickness=0)
    barra = tk.Scrollbar(r, orient="vertical", command=tela.yview)
    corpo = tk.Frame(tela, bg="#0d1626")
    corpo.bind("<Configure>",
               lambda e: tela.configure(scrollregion=tela.bbox("all")))
    _corpo_item = tela.create_window((0, 0), window=corpo, anchor="nw",
                                     width=1000)
    tela.bind("<Configure>", lambda e: tela.itemconfigure(
        _corpo_item, width=e.width))
    tela.configure(yscrollcommand=barra.set)
    # rodinha do mouse/trackpad rola a biblioteca, como no MacBook
    def _rolar(e):
        passo = -1 if (getattr(e, "delta", 0) > 0 or
                       getattr(e, "num", 0) == 4) else 1
        tela.yview_scroll(passo * 3, "units")
    r.bind_all("<MouseWheel>", _rolar)
    r.bind_all("<Button-4>", _rolar)
    r.bind_all("<Button-5>", _rolar)
    tela.pack(side="left", fill="both", expand=True, padx=(30, 0), pady=14)
    barra.pack(side="right", fill="y", pady=14)
    refs = []

    def celula(pai, chave, linha, coluna):
        # Cartão de vidro arredondado (Liquid Glass), ícone original
        # no centro e nome embaixo; o cartão inteiro é clicável e
        # acende no hover, como na App Library do MacBook/iPad.
        from liquid import _rr
        nome, _c, cmd, _t = APP_BY_KEY[chave]
        c = tk.Canvas(pai, width=150, height=116, bg="#0d1626",
                      highlightthickness=0, bd=0, cursor="hand2")
        c.grid(row=linha, column=coluna, sticky="nsew", padx=6, pady=6)
        def _cartao(acende=False):
            c.delete("cartao")
            _rr(c, 2, 3, 148, 114, 36,
                fill="#21365c" if acende else "#182842",
                outline="#4a6aa8" if acende else "#2e4468",
                tags="cartao")
            c.tag_lower("cartao")
        _cartao()
        ph = icone_app(chave, 56)
        if ph:
            refs.append(ph)
            c.create_image(75, 46, image=ph)
        else:
            c.create_text(75, 46, text=nome[0], fill="white",
                          font=("Noto Sans", 26, "bold"))
        c.create_text(75, 94, text=nome, fill="white",
                      font=("Noto Sans", 10, "bold"), width=140)
        c.bind("<Button-1>",
               lambda e, ch=chave: (abrir_app(ch), r.destroy()))
        c.bind("<Enter>", lambda e: _cartao(True))
        c.bind("<Leave>", lambda e: _cartao(False))

    resultados = []  # chaves da busca atual (Enter abre a primeira)

    def desenhar(*_):
        for w in corpo.winfo_children():
            w.destroy()
        q = busca.get().strip()
        if q.startswith("buscar"):
            q = ""
        q = _sem_acento(q)
        resultados.clear()
        if q:  # busca: um grupo so com o que casou (sem acento)
            achados = [a[1] for a in APPS
                       if q in _sem_acento(a[0]) or q in a[1]
                       or q in _sem_acento(CATEGORIA_DE.get(a[1], ""))]
            resultados.extend(achados)
            rotulo = (f"Resultados · {len(achados)} "
                      + ("aplicativo" if len(achados) == 1
                         else "aplicativos"))
            grupos = [(rotulo, achados)] if achados else []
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
    # Enter abre o primeiro resultado da busca, igual ao MacBook
    def _abrir_primeiro(_e=None):
        if resultados:
            abrir_app(resultados[0])
            r.destroy()
    busca.bind("<Return>", _abrir_primeiro)
    busca.bind("<KP_Enter>", _abrir_primeiro)
    r.bind("<Escape>", lambda e: r.destroy())
    desenhar()
    r.mainloop()

# nome antigo continua funcionando, mas abre a Biblioteca
app_launchpad = app_biblioteca

# ---------------- Muse: Spotlight + agente ----------------
MUSE_CONF = os.path.join(CONF, "muse.json")
_muse_conf_cache = {"mtime": None, "cfg": None}
def muse_config():
    # v10.7 otimizado: cache por mtime, sem ler o disco a cada resposta
    try:
        mtime = os.path.getmtime(MUSE_CONF)
    except Exception:
        mtime = None
    if _muse_conf_cache["cfg"] is not None and _muse_conf_cache["mtime"] == mtime:
        return _muse_conf_cache["cfg"]
    try:
        with open(MUSE_CONF, encoding="utf-8") as f: cfg = json.load(f)
    except Exception:
        cfg = {"modo":"offline","provedor":"groq","chave":"","modelo_local":"llama3.2:1b"}
    _muse_conf_cache.update(mtime=mtime, cfg=cfg)
    return cfg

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
 "airdrop":"airdrop","localsend":"airdrop","arquivo pelo wifi":"airdrop",
 "skydive":"skydive","modo skydive":"skydive"}

def agente_offline(texto):
    """Agente basico que funciona sem chave e sem download. Retorna resposta."""
    t = texto.strip().lower()
    if "skydive" in t:
        abrir_app("skydive")
        return "Abrindo o Modo Skydive: ele ve a tela e executa pra voce."
    # abrir app
    m = re.match(r"(?:abre|abrir|abra|inicia|iniciar|roda|rodar|liga|ligar)\s+(?:o\s+|a\s+)?(.+)", t)
    alvo = m.group(1).strip() if m else None
    if alvo:
        chave = SINONIMOS.get(alvo) or SINONIMOS.get(alvo.split()[0])
        if chave and chave != "muse":
            nome = abrir_app(chave)
            return f"Abrindo {nome} pra você."
    if t in SINONIMOS and SINONIMOS[t] != "muse":
        return f"Abrindo {abrir_app(SINONIMOS[t])} pra você."
    # calculo
    expr = re.sub(r"^(quanto\s+(é|e)\s+|quanto\s+|calcula\s+|calcular\s+|calcule\s+)","",t)
    expr = expr.replace("x","*").replace("×","*").replace("÷","/").replace(",",".").strip(" ?")
    if re.fullmatch(r"[0-9\.\+\-\*/\(\) ]+", expr) and re.search(r"[\+\-\*/]", expr):
        try:
            valor = eval(expr, {"__builtins__":{}}, {})
            return f"{expr.replace('*','×').replace('/','÷')} = {valor:g}" if isinstance(valor,(int,float)) else str(valor)
        except Exception: pass
    if "hora" in t and ("que" in t or "quantas" in t):
        from macbook import agora as _agora_demo
        return "Agora são " + _agora_demo().strftime("%H:%M") + "."
    if "dia" in t and ("hoje" in t or "que" in t):
        dias=["segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado","domingo"]
        h=datetime.date.today()
        return f"Hoje é {dias[h.weekday()]}, {h.strftime('%d/%m/%Y')}."
    m = re.match(r"(?:lembra|lembrete|me lembra)(?:\s+de)?\s+(.+)", t)
    if m:
        lembretes = load_json("lembretes-muse.json",[])
        lembretes.append({"texto":m.group(1),"quando":datetime.datetime.now().isoformat()})
        save_json("lembretes-muse.json",lembretes)
        return f"Anotado! Vou te lembrar de: {m.group(1)} (fica salvo no app Lembretes)"
    m = re.match(r"(?:pesquisa|pesquisar|procura|procurar|busca|buscar)\s+(.+)", t)
    if m:
        q=urllib.parse.quote(m.group(1))
        sh(web("busca", f"https://www.google.com/search?q={q}"))
        return f"Pesquisando “{m.group(1)}” na web pra você."
    if "clima" in t or "tempo" in t and "vai" in t:
        abrir_app("clima"); return "Abrindo o Clima pra você ver a previsão."
    if any(p in t for p in ["memória","memoria","ram","espaço","espaco","armazenamento"]):
        try:
            mem=open("/proc/meminfo").read()
            total=int(re.search(r"MemTotal:\s+(\d+)",mem).group(1))//1024
            livre=int(re.search(r"MemAvailable:\s+(\d+)",mem).group(1))//1024
            st=os.statvfs(HOME); disco=st.f_bavail*st.f_frsize//(1024**3)
            return f"RAM: {livre} MB livres de {total} MB. Disco livre: {disco} GB."
        except Exception: pass
    if "atualiz" in t:
        sh(f'"{PROJ}/atualizar-sistema.sh"')
        return "Pesquisando atualização no GitHub agora."
    if any(p in t for p in ["oi","olá","ola","e aí","e ai"]) and len(t)<12:
        return "Oi, Gustavo! Sou o Muse, seu agente. Peça pra abrir um app, calcular, pesquisar ou anotar um lembrete."
    if "quem é você" in t or "quem e voce" in t or "seu nome" in t:
        return "Sou o Muse, o agente do Computador Retrô. Funciono offline, na nuvem com sua chave grátis, ou local com modelo baixado."
    if "obrigado" in t or "valeu" in t:
        return "De nada, mano! Precisando, é só chamar."
    return None

def agente_nuvem(texto, cfg, avisar=None):
    """Fila de IAs na nuvem (v10.8, padrao LiteLLM): tenta na ordem;
    se o credito/quota de uma acabou, troca pra proxima e avisa.
    Mesmo motor no Spotlight e no Skydive. None = nenhuma respondeu."""
    import ias_nuvem
    resposta, _prov, avisos = ias_nuvem.responder(texto, cfg, avisar)
    if resposta:
        return "\n".join(avisos + [resposta]) if avisos else resposta
    return None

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
    # nuvem primeiro (fila com troca automatica); local/offline por ultimo
    if cfg.get("modo") in ("nuvem", None) or cfg.get("fila_ias"):
        r = agente_nuvem(texto, cfg)
        if r: return r
        if cfg.get("modo")=="nuvem" and not cfg.get("fila_ias") \
                and not (cfg.get("chave") or "").strip():
            return ("Cole suas chaves grátis da nuvem em Configurar Muse "
                    "pra eu responder. Dá pra por várias: se o crédito de "
                    "uma acabar, troco pra próxima sozinho.")
    if cfg.get("modo")=="local":
        return agente_local(texto,cfg)
    return ("No modo offline eu abro apps, calculo, pesquiso, anoto lembretes e mostro "
            "hora/data/memória. Pra conversar de verdade, configure a nuvem grátis ou o "
            "modelo local em Configurar Muse.")

_indice_arquivos = {"quando": 0.0, "caminhos": []}
def _arquivos_busca(q, limite=5):
    """Arquivos do usuario que casam com a busca (pastas comuns).
    v10.7 otimizado: indice em cache por 20 s — o Spotlight filtra
    em memoria a cada tecla em vez de varrer o disco de novo."""
    import time as _time
    agora = _time.time()
    if agora - _indice_arquivos["quando"] > 20:
        caminhos = []
        for pasta in ("Documents", "Pictures", "Downloads", "Desktop"):
            base = os.path.join(HOME, pasta)
            for raiz, dirs, arquivos in os.walk(base):
                dirs[:] = [d for d in dirs if not d.startswith(".")]
                if raiz.count(os.sep) - base.count(os.sep) > 2:
                    dirs[:] = []
                caminhos.extend((_sem_acento(n), os.path.join(raiz, n))
                            for n in arquivos)
        _indice_arquivos.update(quando=agora, caminhos=caminhos)
    alvo = _sem_acento(q)
    return [c for nome_norm, c in _indice_arquivos["caminhos"]
            if alvo in nome_norm][:limite]

def _calculo_spotlight(texto):
    """Conta digitada no Spotlight, igual ao MacBook: "125 + 375"
    mostra o resultado direto na busca. Só números e + - * / ( ),
    avaliado com segurança (sem eval). Devolve (conta, resultado)
    formatados em pt-BR, ou None se não for uma conta."""
    import ast
    bruto = (texto or "").strip()
    if not re.fullmatch(r"\(?[0-9][0-9\s\.,\+\-\*/\(\)%]*", bruto):
        return None
    if not re.search(r"[\+\-\*/%]", bruto[1:]):
        return None
    # número brasileiro: 1.250,5 vira 1250.5 antes de avaliar
    expr = re.sub(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?",
                  lambda m: m.group(0).replace(".", "")
                                     .replace(",", "."), bruto)
    expr = expr.replace(",", ".").replace("%", "/100")
    try:
        arvore = ast.parse(expr, mode="eval")
    except SyntaxError:
        return None
    def valor(no):
        if isinstance(no, ast.Expression):
            return valor(no.body)
        if isinstance(no, ast.Constant) and \
                isinstance(no.value, (int, float)):
            return float(no.value)
        if isinstance(no, ast.UnaryOp) and \
                isinstance(no.op, (ast.UAdd, ast.USub)):
            v = valor(no.operand)
            return v if isinstance(no.op, ast.UAdd) else -v
        if isinstance(no, ast.BinOp) and isinstance(
                no.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = valor(no.left), valor(no.right)
            if isinstance(no.op, ast.Add): return a + b
            if isinstance(no.op, ast.Sub): return a - b
            if isinstance(no.op, ast.Mult): return a * b
            return a / b
        raise ValueError("fora da conta")
    try:
        resultado = valor(arvore)
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    if not math.isfinite(resultado):
        return None
    def fmt(v):
        if abs(v - round(v)) < 1e-9 and abs(v) < 1e15:
            s = f"{int(round(v)):,}"
        else:
            s = f"{v:,.6f}".rstrip("0").rstrip(".")
        return s.replace(",", "§").replace(".", ",").replace("§", ".")
    conta = re.sub(r"\s*([\+\-\*/])\s*", r" \1 ", bruto)
    conta = conta.replace("*", "×").replace("/", "÷")
    return conta, fmt(resultado)

def app_spotlight():
    """Spotlight igual ao original da Apple (v10.6, pedido do Gustavo:
    "o spotlight n ta parecido com o original").

    Cartao de vidro TRANSPARENTE Liquid Glass flutuando encostado na
    lateral direita (posicao que ele pediu), com margem e cantos bem
    arredondados — nada de painel de altura inteira, sem titulo
    "Spotlight", sem selo e sem rodape de atalhos. Em cima, a barra
    de busca em pilula com lupa a esquerda e placeholder "Buscar",
    igual ao macOS/iPadOS; embaixo, resultados em lista limpa
    agrupados por categoria (Aplicativos/Arquivos/Acoes do Muse),
    icone a esquerda, selecao azul suave arredondada e separadores
    finos. A altura do cartao acompanha os resultados, como no
    original. Setas navegam, Enter abre/pede, Esc fecha."""
    import tkinter as tk
    from liquid import _rr
    r = tk.Tk(); r.withdraw(); r.title("Spotlight")
    try:
        r.attributes("-type", "splash")
    except Exception:
        r.overrideredirect(True)
    r.attributes("-topmost", True)
    try: r.attributes("-alpha", 0.90)
    except Exception: pass
    tela_w, tela_h = r.winfo_screenwidth(), r.winfo_screenheight()
    largura = 500
    destino_x = tela_w - largura - 16
    topo_y = 46
    estado = {"x": tela_w + 10, "h": 220}
    FUNDO, LINHA, TEXTO, SUB, SEL = "#f2f6fb", "#d9e4f0", "#1d1d1f", "#6e7b8c", "#d3e6fd"
    r.configure(bg=FUNDO, highlightthickness=0)
    r.geometry(f"{largura}x{estado['h']}+{estado['x']}+{topo_y}")

    def forma():
        try:
            from macbook import aplicar_cantos_arredondados
            r.update_idletasks()
            aplicar_cantos_arredondados(r, largura, estado["h"], 30)
        except Exception:
            pass

    def redimensionar(altura):
        altura = max(150, min(int(altura), tela_h - topo_y - 90))
        if abs(altura - estado["h"]) > 2:
            estado["h"] = altura
            r.geometry(f"{largura}x{altura}+{int(estado['x'])}+{topo_y}")
            forma()

    def deslizar():
        estado["x"] += (destino_x - estado["x"]) * 0.30
        if abs(destino_x - estado["x"]) < 2:
            estado["x"] = destino_x
        r.geometry(f"{largura}x{estado['h']}+{int(estado['x'])}+{topo_y}")
        if estado["x"] != destino_x:
            r.after(16, deslizar)
        else:
            forma()
    r.after(30, deslizar)

    # barra de busca em pilula, igual ao Spotlight original:
    # lupa a esquerda, texto grande, placeholder "Buscar"
    busca = tk.Canvas(r, width=largura - 32, height=62, bg=FUNDO,
                      highlightthickness=0, bd=0)
    busca.pack(padx=16, pady=(16, 4))
    _rr(busca, 1, 1, largura - 33, 61, 30, fill="#ffffff",
        outline="#cfdff2", width=1)
    busca.create_text(34, 31, text="⌕", font=("Noto Sans", 26), fill=SUB)
    entrada = tk.Entry(busca, font=("Noto Sans", 21), relief="flat",
                       bg="#ffffff", fg=TEXTO, insertbackground=TEXTO,
                       bd=0, highlightthickness=0)
    busca.create_window(58, 31, window=entrada, anchor="w",
                        width=largura - 110, height=44)
    entrada.insert(0, "Buscar")
    entrada.config(fg="#9aa7b8")
    def digitar(e):
        if entrada.get() == "Buscar" and len(e.char) == 1 \
                and e.char.isprintable():
            entrada.delete(0, "end"); entrada.config(fg=TEXTO)
    def desfocar(_e=None):
        if not entrada.get().strip():
            entrada.delete(0, "end"); entrada.insert(0, "Buscar")
            entrada.config(fg="#9aa7b8")
    entrada.bind("<KeyPress>", digitar)
    entrada.bind("<FocusOut>", desfocar)
    entrada.focus_set()

    lista = tk.Frame(r, bg=FUNDO)
    lista.pack(fill="both", expand=True, padx=8, pady=(2, 12))
    refs, itens, sel, linhas_canvas = [], [], [0], []

    def fechar(*_):
        r.destroy()

    def limpar():
        for w in lista.winfo_children(): w.destroy()
        itens.clear(); linhas_canvas.clear()

    def executar(item):
        tipo, alvo = item
        if tipo == "app":
            fechar(); abrir_app(alvo)
        elif tipo == "launcher":
            fechar(); sh(alvo)
        elif tipo == "arquivo":
            fechar(); sh(f'xdg-open "{alvo}"')
        elif tipo == "calculo":
            # Enter na conta copia o resultado, igual ao MacBook
            r.clipboard_clear(); r.clipboard_append(alvo); r.update()
            entrada.delete(0, "end"); entrada.insert(0, alvo)
            entrada.config(fg=TEXTO); desenhar()
        elif tipo == "acao":
            perguntar_muse(entrada.get().strip())

    def mostrar_plano(texto, confirmar=False):
        """Muse agente: plano em etapas com progresso ao vivo."""
        import agente
        limpar(); redimensionar(560)
        tk.Label(lista, text="Muse trabalhando pra você",
                 font=("Noto Sans", 14, "bold"), bg=FUNDO,
                 fg=TEXTO).pack(anchor="w", padx=14, pady=(8, 2))
        tk.Label(lista, text=f"“{texto}”", font=("Noto Sans", 11),
                 bg=FUNDO, fg=SUB, wraplength=440,
                 justify="left").pack(anchor="w", padx=14, pady=(0, 8))
        linhas = {}
        for e in agente.montar_plano(texto):
            rot = tk.Label(lista, text=f"•  {e.titulo}",
                           font=("Noto Sans", 12), bg=FUNDO, fg=TEXTO,
                           wraplength=440, justify="left", anchor="w")
            rot.pack(fill="x", padx=14, pady=3)
            linhas[e.titulo] = rot
        resumo_rot = tk.Label(lista, text="", font=("Noto Sans", 12),
                              bg="#ffffff", fg=TEXTO, wraplength=430,
                              justify="left", anchor="w",
                              highlightbackground=LINHA,
                              highlightthickness=1)
        resumo_rot.pack(fill="x", padx=14, pady=10, ipadx=10, ipady=8)
        def progresso(etapa):
            icone = {"fazendo": "…", "feito": "OK", "esperando": "pausa",
                     "erro": "erro"}.get(etapa.estado, "•")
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
                    botao(lista, "Confirmar e fazer",
                          lambda: mostrar_plano(texto, confirmar=True)
                          ).pack(padx=14, pady=4)
            r.after(0, aplicar)
        threading.Thread(target=trabalho, daemon=True).start()

    def perguntar_muse(texto):
        import agente
        if agente.montar_plano(texto):
            mostrar_plano(texto)
            return
        limpar(); redimensionar(340)
        tk.Label(lista, text="Muse", font=("Noto Sans", 12, "bold"),
                 bg=FUNDO, fg=SUB).pack(anchor="w", padx=14, pady=(8, 2))
        resp = tk.Label(lista, text="Pensando…", font=("Noto Sans", 13),
                        bg=FUNDO, fg=TEXTO, wraplength=440, justify="left")
        resp.pack(anchor="w", padx=14, pady=(0, 10))
        def trabalho():
            resposta = muse_responder(texto)
            r.after(0, lambda: resp.config(text=resposta))
        threading.Thread(target=trabalho, daemon=True).start()

    def desenhar_linha(categoria, rotulo, sub, chave_icone, item):
        indice = len(itens); itens.append(item)
        c = tk.Canvas(lista, width=largura - 32, height=54, bg=FUNDO,
                      highlightthickness=0, bd=0, cursor="hand2")
        c.pack(fill="x", padx=8, pady=1)
        ph = icone_app(chave_icone, 36)
        def pintar():
            c.delete("all")
            if indice == sel[0]:
                _rr(c, 1, 2, largura - 33, 52, 16, fill=SEL, outline="")
            if ph:
                c.create_image(30, 27, image=ph)
            else:
                c.create_text(30, 27, text="●", font=("Noto Sans", 17),
                              fill=SUB)
            c.create_text(58, 18, text=rotulo, anchor="w", fill=TEXTO,
                          font=("Noto Sans", 14))
            c.create_text(58, 38, text=sub, anchor="w", fill=SUB,
                          font=("Noto Sans", 10))
        if ph:
            refs.append(ph)
        c._pintar = pintar
        linhas_canvas.append(c)
        pintar()
        def clicar(_e, i=indice):
            texto = entrada.get().strip()
            if itens[i][0] == "acao" and texto in ("", "Buscar"):
                perguntar_muse("o que você consegue fazer sozinho?")
            else:
                executar(itens[i])
        c.bind("<Button-1>", clicar)
        c.bind("<Enter>", lambda _e, i=indice: selecionar(i))

    def desenhar(*_):
        limpar(); sel[0] = 0
        q = entrada.get().strip().lower()
        if q == "buscar": q = ""
        linhas = []
        if q:
            qs = _sem_acento(q)
            conta = _calculo_spotlight(entrada.get().strip())
            if conta:
                linhas.append(("Cálculo", f"= {conta[1]}",
                               f"{conta[0]} · Enter copia o resultado",
                               "calculadora", ("calculo", conta[1])))
            for nome, chave, _cmd, _t in APPS:
                if qs in _sem_acento(nome) or qs in chave:
                    linhas.append(("Aplicativos", nome,
                                   CATEGORIA_DE.get(chave, "Aplicativo"),
                                   chave, ("app", chave)))
            try:
                import launcher as _launcher
                for _item in _launcher.ler()["itens"]:
                    if qs in _sem_acento(_item["nome"]):
                        linhas.append(("Launcher", _item["nome"],
                                       "Seu ícone personalizado",
                                       "launcher",
                                       ("launcher", _item["comando"])))
            except Exception:
                pass
            for caminho in _arquivos_busca(q):
                linhas.append(("Arquivos", os.path.basename(caminho),
                               os.path.dirname(caminho).replace(HOME, "~"),
                               "arquivos", ("arquivo", caminho)))
            linhas.append(("Ações do Muse",
                           f"Pedir ao Muse: “{entrada.get().strip()}”",
                           "Ele faz sozinho, com plano na tela", "muse",
                           ("acao", None)))
        else:
            for chave in (recentes() or ["spotify", "canva", "notas",
                                         "jogos"])[:5]:
                linhas.append(("Sugestões", APP_BY_KEY[chave][0],
                               CATEGORIA_DE.get(chave, ""), chave,
                               ("app", chave)))
            linhas.append(("Ações do Muse", "Pedir uma tarefa ao Muse",
                           "Ele faz sozinho, com plano na tela", "muse",
                           ("acao", None)))
        linhas = linhas[:10]
        categoria_atual = None
        altura = 96
        for categoria, rotulo, sub, chave_icone, item in linhas:
            if categoria != categoria_atual:
                if categoria_atual is not None:
                    tk.Frame(lista, bg=LINHA, height=1).pack(
                        fill="x", padx=16, pady=(6, 0))
                    altura += 7
                categoria_atual = categoria
                tk.Label(lista, text=categoria,
                         font=("Noto Sans", 11, "bold"), bg=FUNDO,
                         fg=SUB).pack(anchor="w", padx=16, pady=(8, 2))
                altura += 30
            desenhar_linha(categoria, rotulo, sub, chave_icone, item)
            altura += 56
        redimensionar(altura + 14)

    def destacar():
        for c in linhas_canvas:
            c._pintar()

    def selecionar(i):
        if itens:
            sel[0] = max(0, min(i, len(itens) - 1)); destacar()

    def mover(delta):
        selecionar(sel[0] + delta)
        return "break"

    def confirmar(_e=None):
        texto = entrada.get().strip()
        if itens and sel[0] < len(itens) and texto != "Buscar":
            executar(itens[sel[0]])
        elif texto and texto != "Buscar":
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
    # recorta os cantos ANTES de mapear (senao o canto quadrado ja
    # pintado fica na tela), depois mostra deslizando da lateral
    r.geometry(f"{largura}x{estado['h']}+{int(estado['x'])}+{topo_y}")
    forma()
    r.deiconify()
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
    """Configurar Muse (v10.8): fila de IAs NA NUVEM com plano
    gratis. Ordem = prioridade; se o credito de uma acabar, o
    sistema troca pra proxima sozinho (Spotlight e Skydive).
    Chaves ficam so neste computador e nunca sao exportadas."""
    import tkinter as tk
    import ias_nuvem
    r=tk.Toplevel(pai) if pai else janela("Configurar Muse",760,760)
    r.title("Configurar Muse"); r.geometry("760x760+260+20"); r.configure(bg="#f2f2f7")
    cfg=muse_config()
    tk.Label(r,text="IAs na nuvem do Muse",font=("Noto Sans",24,"bold"),
             bg="#f2f2f7",fg="#1d1d1f").pack(pady=(20,2))
    tk.Label(r,wraplength=680,justify="center",
             text="Ponha a chave grátis de quantas IAs na nuvem quiser, "
                  "na ordem que preferir. Se o crédito de uma acabar, "
                  "eu troco pra próxima sozinho e te aviso. Vale pro "
                  "Spotlight e pro Skydive. Sem nenhuma chave, uso o "
                  "modo offline.",
             font=("Noto Sans",12),bg="#f2f2f7",fg="#6e6e73").pack(padx=30)
    # fila atual + provedores que faltam, na ordem padrao
    fila=ias_nuvem.fila_da_config(cfg)
    vistos={i["provedor"] for i in fila}
    for prov in ias_nuvem.ORDEM_PADRAO:
        if prov not in vistos:
            fila.append({"provedor":prov,"chave":"","modelo":"","url":""})
    # area rolavel
    tela=tk.Canvas(r,bg="#f2f2f7",highlightthickness=0)
    barra=tk.Scrollbar(r,orient="vertical",command=tela.yview)
    corpo=tk.Frame(tela,bg="#f2f2f7")
    corpo.bind("<Configure>",lambda e: tela.configure(
        scrollregion=tela.bbox("all")))
    tela.create_window((0,0),window=corpo,anchor="nw",width=640)
    tela.configure(yscrollcommand=barra.set)
    rodape=tk.Frame(r,bg="#f2f2f7"); rodape.pack(side="bottom",fill="x")
    tela.pack(side="left",fill="both",expand=True,padx=(30,0),pady=10)
    barra.pack(side="right",fill="y",pady=10)
    tela.bind_all("<MouseWheel>",lambda e: tela.yview_scroll(
        -1 if e.delta>0 else 1,"units"))
    linhas=[]
    def desenhar():
        for w in corpo.winfo_children(): w.destroy()
        linhas.clear()
        for pos,item in enumerate(fila):
            nome,_url,_modelo,link,nota=ias_nuvem.PROVEDORES[item["provedor"]]
            f=tk.Frame(corpo,bg="white",highlightbackground="#e3e3e8",
                       highlightthickness=1)
            f.pack(fill="x",pady=5)
            topo=tk.Frame(f,bg="white"); topo.pack(fill="x",padx=14,pady=(10,0))
            tk.Label(topo,text=f"{pos+1}. {nome}",
                     font=("Noto Sans",15,"bold"),bg="white",
                     fg="#1d1d1f").pack(side="left")
            tk.Label(topo,text="  nuvem gratuita",font=("Noto Sans",11,"bold"),
                     bg="#e6f7ec",fg="#248a3d").pack(side="left",padx=8)
            botao(topo,"Subir",lambda i=pos: mover(i,-1),
                  "#e8e8ed","#1d1d1f").pack(side="right",padx=3)
            botao(topo,"Descer",lambda i=pos: mover(i,1),
                  "#e8e8ed","#1d1d1f").pack(side="right",padx=3)
            tk.Label(f,text=nota,font=("Noto Sans",11),bg="white",wraplength=600,justify="left",
                     fg="#6e6e73").pack(anchor="w",padx=14)
            ent=tk.Entry(f,font=("Noto Sans",12),relief="flat",bg="#f2f2f7",
                         show="\u2022",highlightthickness=1,
                         highlightbackground="#d2d2d7")
            ent.pack(fill="x",padx=14,pady=6,ipady=8)
            if item["chave"]: ent.insert(0,item["chave"])
            linhas.append(ent)
            botao(f,"Pegar chave grátis",lambda u=link: sh(web("chave",u)),
                  "#e8e8ed","#1d1d1f").pack(anchor="w",padx=14,pady=(0,10))
    def guardar_campos():
        for item,ent in zip(fila,linhas):
            item["chave"]=ent.get().strip()
    def mover(i,delta):
        j=i+delta
        if 0<=j<len(fila):
            guardar_campos(); fila[i],fila[j]=fila[j],fila[i]; desenhar()
    desenhar()
    status=tk.Label(rodape,text="",font=("Noto Sans",12,"bold"),
                    bg="#f2f2f7",fg="#248a3d")
    status.pack()
    def salvar():
        guardar_campos()
        novo=dict(cfg)
        novo["fila_ias"]=[{"provedor":i["provedor"],"chave":i["chave"]}
                          for i in fila]
        com_chave=[i for i in fila if i["chave"]]
        novo["modo"]="nuvem" if com_chave else cfg.get("modo","offline")
        if com_chave:
            novo["provedor"]=com_chave[0]["provedor"]
            novo["chave"]=com_chave[0]["chave"]
        muse_salvar(novo)
        _muse_conf_cache.update(mtime=None,cfg=None)
        status.config(text="Salvo! Fila de IAs na nuvem ativa, com "
                           "troca automática quando o crédito acabar.")
    bar2=tk.Frame(rodape,bg="#f2f2f7"); bar2.pack(pady=12)
    botao(bar2,"Salvar fila de IAs",salvar).pack(side="left",padx=5)
    botao(bar2,"Instalar modelo local (último recurso)",lambda: sh(
        f'xfce4-terminal --hold -e bash "{PROJ}/instalar-muse-local.sh"'),
        "#e8e8ed","#1d1d1f").pack(side="left",padx=5)
    if not pai: r.mainloop()

def app_chatgpt():
    """ChatGPT do sistema, otimizado (v10.7): janela leve que abre
    na hora, com entrada clara pro Modo Skydive. O Skydive oficial
    e do app ChatGPT para macOS (so Mac, planos Pro/Business
    Premium) e nao roda aqui; o nosso e o equivalente proprio.
    Sem login falso: a conta e a do Gustavo, no site oficial."""
    import tkinter as tk
    r = janela("ChatGPT", 760, 620)
    cabecalho(r, "ChatGPT", "Chat otimizado do Computador Retrô")
    corpo = tk.Frame(r, bg="#ffffff", highlightbackground="#e3e3e8",
                     highlightthickness=1)
    corpo.pack(fill="x", padx=30, pady=10)
    icone = icone_app("chatgpt", 72)
    if icone:
        rot = tk.Label(corpo, image=icone, bg="#ffffff")
        rot.image = icone
        rot.pack(pady=(18, 4))
    tk.Label(corpo, text="Modo Skydive", font=("Noto Sans", 20, "bold"),
             bg="#ffffff", fg="#1d1d1f").pack()
    tk.Label(corpo, wraplength=620, justify="center", bg="#ffffff",
             fg="#6e6e73", font=("Noto Sans", 12),
             text="O Skydive oficial é do app ChatGPT para MacBook "
                  "(só Mac, planos Pro) e não roda neste sistema. "
                  "Aqui tem o nosso: ele vê a tela, ouve o pedido e "
                  "executa de verdade — abre apps, clica, digita e "
                  "navega entre janelas, passo a passo, com botão "
                  "Parar.").pack(padx=24, pady=(4, 14))
    botao(corpo, "Ativar Modo Skydive",
          lambda: abrir_app("skydive")).pack(pady=(0, 8))
    botao(corpo, "Abrir ChatGPT na web (sua conta)",
          lambda: sh(web("chatgpt", "https://chatgpt.com/")),
          "#e8e8ed", "#1d1d1f").pack(pady=(0, 18))
    tk.Label(r, text='Atalho: peça "skydive" no Spotlight ou abra '
                     "pela Dock/Biblioteca.",
             font=("Noto Sans", 11), bg="#f2f2f7",
             fg="#6e6e73").pack(pady=6)
    r.mainloop()

def main():
    app=sys.argv[1] if len(sys.argv)>1 else "muse"
    funcoes={"notas":app_notas,"atalhos":app_atalhos,"calendario":app_calendario,
             "camera":app_camera,"galeria":app_galeria,"relogio":app_relogio,
             "clima":app_clima,"arquivos":app_arquivos,"traduzir":app_traduzir,"telefone":app_telefone,
             "unity":app_unity,"launchpad":app_biblioteca,
             "biblioteca":app_biblioteca,"spotlight":app_spotlight,
             "launcher":lambda: sh(f'python3 "{PROJ}/apps/launcher.py"'),
             "muse":lambda: app_muse(sys.argv[2] if len(sys.argv)>2 else "spotlight"),
             "configurar-muse":lambda: app_muse("configurar"),
             "airdrop":lambda: sh(f'python3 "{PROJ}/apps/airdrop.py"'),
             "chatgpt":app_chatgpt,
             "skydive":lambda: sh(f'python3 "{PROJ}/apps/skydive.py"')}
    if app in funcoes: funcoes[app]()
    elif app in APP_BY_KEY: abrir_app(app)
    else: print("App desconhecido:",app); sys.exit(1)

if __name__=="__main__":
    main()
