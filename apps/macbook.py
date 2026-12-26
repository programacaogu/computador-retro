#!/usr/bin/env python3
"""Tema MacBook do Computador Retrô (v10.3) — tudo MacBook.

Uma fonte só para o visual de TODAS as superfícies: barra de menus,
Dock Liquid Glass, janelas com semáforo, Finder/Arquivos, Notas,
Calculadora, Lembretes, Calendário, Relógio, Ajustes, Biblioteca,
Spotlight lateral transparente, Ilha preta menor sem relógio
nem câmera, tela de bloqueio separada da tela de senha e
de entrada, notificações, menus de contexto, diálogos, barras de
rolagem, fontes, espaçamentos e animações suaves.

Nada com cara de Linux: sem rótulo de sistema antigo, sem botão
quadrado, sem barra de rolagem grossa, sem diálogo cinza.
"""
import datetime, json, os
import tkinter as tk
from tkinter import ttk

# Paleta macOS (claro) — a mesma em todo o sistema
FUNDO = "#f2f2f7"        # fundo das janelas
CARTAO = "#ffffff"
SIDEBAR = "#f1f1f6"      # barra lateral translúcida (Finder/Notas)
TEXTO = "#1d1d1f"
TEXTO2 = "#6e6e73"
TEXTO3 = "#8e8e93"
AZUL = "#0071e3"
VERDE = "#34c759"
VERMELHO = "#ff3b30"
LARANJA = "#ff9500"
BORDA = "#e0e0e8"
SELECAO = "#dcdce6"
FONTE = "Noto Sans"      # fonte limpa estilo SF, já vem no sistema

def garantir_imagetk():
    """ImageTk sem o pacote python3-pil.imagetk nao derruba o app.

    No Mint/Debian o ImageTk e pacote separado do python3-pil:
    sem ele, `from PIL import ImageTk` levanta ImportError e os
    Ajustes quebravam ao abrir no semaforo (PC real do Gustavo,
    2026-12-26 15:47). O instalador agora pede o pacote, mas a
    blindagem fica: se faltar, registramos um PIL.ImageTk de
    reserva cujo PhotoImage entrega a imagem PIL pro Tk como
    PNG em memoria (Tk 8.6 le PNG com alfa), e todo
    `from PIL import ImageTk` do processo passa a funcionar."""
    try:
        from PIL import ImageTk  # noqa: F401
        return True
    except Exception:
        pass
    try:
        import io, sys, types
        import PIL

        class PhotoImage(tk.PhotoImage):
            def __init__(self, image=None, size=None, **kw):
                master = kw.pop("master", None)
                if image is not None and hasattr(image, "save"):
                    if size:
                        image = image.resize(size)
                    buf = io.BytesIO()
                    image.save(buf, format="PNG")
                    super().__init__(master=master,
                                     data=buf.getvalue(), **kw)
                else:
                    super().__init__(master=master, **kw)

        mod = types.ModuleType("PIL.ImageTk")
        mod.PhotoImage = PhotoImage
        mod._reserva_sem_pacote = True
        sys.modules["PIL.ImageTk"] = mod
        PIL.ImageTk = mod
    except Exception:
        pass
    return False


garantir_imagetk()

def agora():
    """Hora do sistema; em gravação/demo, COMPUTADOR_RETRO_HORA_DEMO=14:00
    fixa o relógio exibido (barra de menus, bloqueio, Relógio)."""
    base = datetime.datetime.now()
    demo = os.environ.get("COMPUTADOR_RETRO_HORA_DEMO", "").strip()
    try:
        h, m = demo.split(":")[:2]
        return base.replace(hour=int(h), minute=int(m), second=0, microsecond=0)
    except Exception:
        return base

_config_sistema_cache = {"marca": None, "cfg": {}}


def ler_config_sistema():
    """config.json dos Ajustes ({} se ainda nao existe).

    Cortada/tipo errado recupera da copia boa .bak: antes a
    barra de menus quebrava com AttributeError a cada tick
    se o JSON fosse uma lista. Cache por data+tamanho
    (2026-12-26 17:50, desempenho em repouso): a barra chama
    isto 1x/s pra sempre; reler+reparsear o mesmo JSON no
    Core 2 Duo/HD morrendo era acordar disco a toa. Mudou o
    arquivo, rele na hora (mesma latencia). Copia rasa na
    saida pra quem mexer no dict nao envenenar o cache."""
    caminho = os.path.expanduser(
        "~/.config/computador-retro/config.json")
    try:
        st = os.stat(caminho)
        marca = (st.st_mtime_ns, st.st_size)
    except Exception:
        marca = None
    if marca is not None and             marca == _config_sistema_cache["marca"]:
        return dict(_config_sistema_cache["cfg"])
    try:
        from configuracoes import ler_json_seguro
        cfg = ler_json_seguro(caminho, {})
    except Exception:
        cfg = {}
    cfg = cfg if isinstance(cfg, dict) else {}
    _config_sistema_cache["marca"] = marca
    _config_sistema_cache["cfg"] = cfg
    return dict(cfg)


def formatar_hora(quando=None, cfg=None, segundos=None):
    """Hora no formato escolhido em Ajustes > Data e Hora:
    24 horas (23:24) ou 12 horas (11:24 PM), com segundos se
    pedido. Uma formatacao so pra barra de menus, tela de
    bloqueio e Ajustes nao discordarem."""
    quando = quando or agora()
    if cfg is None:
        cfg = ler_config_sistema()
    if segundos is None:
        segundos = bool(cfg.get("relogio_segundos"))
    sufixo = ":%S" if segundos else ""
    if str(cfg.get("formato_hora", "24")) == "12":
        return quando.strftime("%I:%M" + sufixo + " %p").lstrip("0")
    return quando.strftime("%H:%M" + sufixo)


def f(tamanho=13, peso="normal"):
    return (FONTE, tamanho, peso)

def tema_tk(root):
    """Aplica fonte, cores e barras de rolagem finas estilo macOS
    a qualquer janela Tk do sistema."""
    root.configure(bg=FUNDO)
    try:
        # Nitidez/tamanho estaveis (2026-12-26 16:04, "144p
        # horroroso" + janela gigante na TV): o Tk deriva a
        # escala do DPI que a TV anuncia no HDMI; TV que anuncia
        # DPI alto infla fonte e janela inteiras. Fixa a escala
        # do visual aprovado (96 dpi = 4/3) em qualquer tela.
        root.tk.call("tk", "scaling", 96.0 / 72.0)
    except Exception:
        pass
    try:
        root.option_add("*Font", f(13))
        root.option_add("*Background", FUNDO)
        root.option_add("*Foreground", TEXTO)
        root.option_add("*selectBackground", AZUL)
        root.option_add("*selectForeground", "white")
        root.option_add("*insertBackground", TEXTO)
        root.option_add("*highlightThickness", 0)
        root.option_add("*Menu.background", "#fbfbfd")
        root.option_add("*Menu.foreground", TEXTO)
        root.option_add("*Menu.activeBackground", AZUL)
        root.option_add("*Menu.activeForeground", "white")
        root.option_add("*Menu.relief", "flat")
        root.option_add("*Menu.borderWidth", 0)
        root.option_add("*Menu.font", f(13))
    except Exception:
        pass
    # menus de vidro em todo o processo (polimento
    # 2026-12-25): tk.Menu cru vira MenuVidro
    tk.Menu = MenuVidro
    estilo = ttk.Style(root)
    try:
        estilo.theme_use("clam")
    except Exception:
        pass
    # Barra de rolagem fina, arredondada, some no fundo (macOS)
    estilo.configure("Mac.Vertical.TScrollbar", background="#c7c7cc",
                     troughcolor=FUNDO, bordercolor=FUNDO,
                     arrowcolor=FUNDO, relief="flat", width=9,
                     gripcount=0)
    estilo.map("Mac.Vertical.TScrollbar",
               background=[("active", "#aeaeb2"), ("!active", "#c7c7cc")])
    estilo.configure("Mac.Horizontal.TScrollbar", background="#c7c7cc",
                     troughcolor=FUNDO, bordercolor=FUNDO,
                     arrowcolor=FUNDO, relief="flat", width=9,
                     gripcount=0)
    estilo.configure("TFrame", background=FUNDO)
    estilo.configure("TLabel", background=FUNDO, foreground=TEXTO,
                     font=f(13))
    estilo.configure("TEntry", fieldbackground="#e9e9f0",
                     foreground=TEXTO, bordercolor=BORDA,
                     lightcolor=BORDA, darkcolor=BORDA, padding=7)
    estilo.configure("Treeview", background=CARTAO, foreground=TEXTO,
                     fieldbackground=CARTAO, rowheight=30, font=f(13),
                     borderwidth=0)
    estilo.map("Treeview", background=[("selected", AZUL)],
               foreground=[("selected", "white")])
    estilo.configure("Treeview.Heading", background=FUNDO,
                     foreground=TEXTO2, font=f(11, "bold"),
                     relief="flat", borderwidth=0)
    return root

# Escala unica de curvatura das janelas (polimento
# 2026-12-25): antes era 30 na janela, 28 no dialogo, 36 na
# Calculadora, 40 no playground, 34 no painel do Foco e 36 no
# padrao do recorte — cada janela com um canto. Agora: janela
# principal 28, janela estreita (<560 de largura) no maximo
# 24, dialogo 22. Bem arredondado, sem canto exagerado em
# janela pequena nem dialogo quase igual a janela.
RAIO_JANELA = 28
RAIO_ESTREITA = 24
RAIO_DIALOGO = 22

_CACHE_SEMAFORO = {}
# estado de foco do aplicativo inteiro: janela inativa cinza
# todos os semaforos do processo, igual ao Mac
_SEMAFORO_APP_ATIVO = [True]
_SEMAFORO_REGISTRO = []


def _rgb_hex(cor):
    cor = cor.lstrip("#")
    return tuple(int(cor[i:i + 2], 16) for i in (0, 2, 4))


def _mistura(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _img_semaforo(tamanho, fundo_rgb, cor, anel, simbolo,
                  cor_simbolo, mostrar):
    """Botao do semaforo desenhado em PIL 8x (cacheado), padrao
    macOS: circulo de 12-14 px, anel interno sutil de meio pixel
    no tom da propria cor, sombra levissima e simbolo como traco
    fino (~1,1 px), escuro translucido e centrado de verdade.

    Antes (reclamacao do Gustavo em 2026-12-26 14:48, "os icones
    q aparecem no cemafaro ta ridiculo"): o traco tinha 2 px num
    botao de 13 (o x virava um borrao que enchia o botao) e o
    anel era uma borda escura grossa de 1 px."""
    chave = (tamanho, fundo_rgb, cor, anel, simbolo,
             cor_simbolo, mostrar)
    img = _CACHE_SEMAFORO.get(chave)
    if img is not None:
        return img
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
    S = 8
    lado = (tamanho + 4) * S
    im = Image.new("RGBA", (lado, lado), fundo_rgb + (255,))
    centro = lado / 2
    raio = tamanho * S / 2
    # sombra levissima embaixo do circulo
    sombra = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sombra)
    sd.ellipse([centro - raio, centro - raio + 0.7 * S,
                centro + raio, centro + raio + 0.7 * S],
               fill=(20, 24, 36, 56))
    sombra = sombra.filter(ImageFilter.GaussianBlur(0.8 * S))
    im.alpha_composite(sombra)
    d = ImageDraw.Draw(im)
    # anel sutil: circulo externo no tom escuro, interno meio
    # pixel menor na cor cheia
    d.ellipse([centro - raio, centro - raio,
               centro + raio, centro + raio], fill=_rgb_hex(anel) + (255,))
    r2 = raio - 0.55 * S
    d.ellipse([centro - r2, centro - r2, centro + r2, centro + r2],
              fill=_rgb_hex(cor) + (255,))
    if mostrar and simbolo:
        # escuro translucido: mistura do tom escuro com a cor
        tinta = _mistura(_rgb_hex(cor_simbolo), _rgb_hex(cor), 0.18) + (255,)
        # mesmo peso e tamanho optico nos tres simbolos
        ext = {"x": 0.205, "-": 0.240, "+": 0.230}[simbolo] * tamanho * S
        larg = max(2, round(tamanho * 0.092 * S))
        tracos = {"x": [(-ext, -ext, ext, ext), (-ext, ext, ext, -ext)],
                  "-": [(-ext, 0, ext, 0)],
                  "+": [(-ext, 0, ext, 0), (0, -ext, 0, ext)]}[simbolo]
        for x1, y1, x2, y2 in tracos:
            d.line([centro + x1, centro + y1, centro + x2, centro + y2],
                   fill=tinta, width=larg)
            for px, py in ((x1, y1), (x2, y2)):
                d.ellipse([centro + px - larg / 2, centro + py - larg / 2,
                           centro + px + larg / 2, centro + py + larg / 2],
                          fill=tinta)
    img = ImageTk.PhotoImage(
        im.convert("RGB").resize((tamanho + 4, tamanho + 4),
                                 Image.LANCZOS))
    _CACHE_SEMAFORO[chave] = img
    return img


def semaforo(pai, fundo, ao_fechar=None, ao_minimizar=None,
             ao_maximizar=None, tamanho=13):
    """Semáforo clássico com símbolos no hover, para janelas
    internas/sem moldura (Spotlight, diálogos, prévia)."""
    c = tk.Canvas(pai, width=tamanho * 3 + 22, height=tamanho + 8,
                  bg=fundo, highlightthickness=0, bd=0, cursor="hand2")
    # Igual ao MacBook: simbolo no tom escuro da propria cor,
    # botao sem acao fica cinza (ex.: dialogo so com fechar),
    # apertar escurece o botao antes de agir. Desenho em PIL
    # (ver _img_semaforo); os tres na mesma linha de base, com
    # espacamento igual, sem gloss nem reflexo retro.
    botoes = [("#ff5f57", "#e0443e", "#dd4a43", "#7a1008", "x",
               ao_fechar),
              ("#febc2e", "#dea123", "#dda41f", "#7a4d00", "-",
               ao_minimizar),
              ("#28c840", "#1aab29", "#1faa34", "#065712", "+",
               ao_maximizar)]
    try:
        fundo_rgb = tuple(v // 257 for v in pai.winfo_rgb(fundo))
    except Exception:
        fundo_rgb = (242, 242, 247)
    estado = {"hover": False, "apertado": None,
              "ativo": _SEMAFORO_APP_ATIVO[0]}
    refs = []
    c._refs_semaforo = refs

    def _desenhar():
        novas = []
        for i, (cor, apertado, anel, cor_simbolo, simbolo,
                cmd) in enumerate(botoes):
            if cmd is None or not estado["ativo"]:
                # sem acao ou janela inativa: cinza igual ao Mac
                cor = apertado = "#d8d8de"
                anel = "#c6c6ce"
                cor_simbolo = "#8e8e93"
            mostrar = cmd is not None and (
                estado["hover"] or estado["apertado"] == i)
            img = _img_semaforo(
                tamanho, fundo_rgb,
                apertado if estado["apertado"] == i else cor,
                anel, simbolo, cor_simbolo, mostrar)
            novas.append(img)
            c.itemconfigure(f"b{i}", image=img)
        refs[:] = novas

    for i, b in enumerate(botoes):
        cx = 8 + i * (tamanho + 7) + tamanho / 2
        cy = 4 + tamanho / 2
        c.create_image(cx, cy, image=None, tags=f"b{i}")
        if b[5]:
            def _apertar(e, i=i):
                estado["apertado"] = i
                _desenhar()
            def _soltar(e, i=i, fn=b[5]):
                estado["apertado"] = None
                _desenhar()
                fn()
            c.tag_bind(f"b{i}", "<ButtonPress-1>", _apertar)
            c.tag_bind(f"b{i}", "<ButtonRelease-1>", _soltar)
    _desenhar()

    def _mostrar(_e=None):
        estado["hover"] = True
        _desenhar()
    def _esconder(_e=None):
        estado["hover"] = False
        estado["apertado"] = None
        _desenhar()
    c.bind("<Enter>", _mostrar)
    c.bind("<Leave>", _esconder)
    # janela inativa: os tres ficam cinza igual ao Mac. O foco
    # e do aplicativo inteiro: quando outro app ganha o foco
    # (focus_displayof vazio), todos os semaforos do processo
    # cinzam, mesmo os de janelas que nunca tiveram o foco.
    _SEMAFORO_REGISTRO.append((c, estado, _desenhar))
    def _app_mudou(ativo):
        _SEMAFORO_APP_ATIVO[0] = ativo
        vivos = []
        for canvas, est, desenhar in _SEMAFORO_REGISTRO:
            try:
                if not canvas.winfo_exists():
                    continue
            except Exception:
                continue
            vivos.append((canvas, est, desenhar))
            if est["ativo"] != ativo:
                est["ativo"] = ativo
                if not ativo:
                    est["hover"] = False
                    est["apertado"] = None
                desenhar()
        _SEMAFORO_REGISTRO[:] = vivos
    try:
        topo = c.winfo_toplevel()
        def _foco_entrou(_e=None):
            _app_mudou(True)
        def _foco_saiu(_e=None):
            try:
                fora = topo.focus_displayof() is None
            except Exception:
                fora = False
            if fora:
                _app_mudou(False)
        topo.bind("<FocusIn>", _foco_entrou, add="+")
        topo.bind("<FocusOut>", _foco_saiu, add="+")
    except Exception:
        pass
    return c

def aplicar_cantos_arredondados(janela, w, h, raio=RAIO_JANELA):
    """Recorta a janela em retangulo bem arredondado (XShape), para o
    Spotlight/notificacao nao terem ponta quadrada. Silencioso se nao der."""
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6"); xext = ctypes.CDLL("libXext.so.6")
        VP, UL, IN = ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int
        x11.XOpenDisplay.restype = VP
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XDefaultScreen.restype = IN; x11.XDefaultScreen.argtypes = [VP]
        x11.XRootWindow.restype = UL; x11.XRootWindow.argtypes = [VP, IN]
        x11.XCreatePixmap.restype = UL
        x11.XCreatePixmap.argtypes = [VP, UL, IN, IN, IN]
        x11.XCreateGC.restype = VP; x11.XCreateGC.argtypes = [VP, UL, UL, VP]
        x11.XSetForeground.argtypes = [VP, VP, UL]
        x11.XFillRectangle.argtypes = [VP, UL, VP, IN, IN, IN, IN]
        x11.XFillArc.argtypes = [VP, UL, VP, IN, IN, IN, IN, IN, IN]
        xext.XShapeCombineMask.argtypes = [VP, UL, IN, IN, IN, UL, IN]
        x11.XFreePixmap.argtypes = [VP, UL]
        x11.XFreeGC.argtypes = [VP, VP]
        x11.XFlush.argtypes = [VP]; x11.XCloseDisplay.argtypes = [VP]
        disp = x11.XOpenDisplay(None)
        if not disp:
            return
        win = janela.winfo_id()
        tela = x11.XDefaultScreen(disp)
        raiz = x11.XRootWindow(disp, tela)
        pix = x11.XCreatePixmap(disp, raiz, w, h, 1)
        gc = x11.XCreateGC(disp, pix, 0, None)
        # raio inteiro: desenho e mascara com o mesmo numero
        r = max(0, min(int(round(raio)), w // 2, h // 2))
        x11.XSetForeground(disp, gc, 0)
        x11.XFillRectangle(disp, pix, gc, 0, 0, w, h)
        x11.XSetForeground(disp, gc, 1)
        x11.XFillRectangle(disp, pix, gc, r, 0, w - 2 * r, h)
        x11.XFillRectangle(disp, pix, gc, 0, r, w, h - 2 * r)
        for cx, cy in ((0, 0), (w - 2 * r, 0), (0, h - 2 * r),
                       (w - 2 * r, h - 2 * r)):
            x11.XFillArc(disp, pix, gc, cx, cy, 2 * r, 2 * r, 0, 360 * 64)
        xext.XShapeCombineMask(disp, win, 0, 0, 0, pix, 0)
        x11.XFreePixmap(disp, pix)
        x11.XFreeGC(disp, gc)
        x11.XFlush(disp)
        x11.XCloseDisplay(disp)
    except Exception:
        pass

# Topo mínimo de qualquer janela: abaixo da barra de menus (36px)
# E da Ilha Dinâmica mesmo expandida (5 + 82 = 87px), com respiro.
# Assim a Ilha flutua no topo sem cortar toolbar nem botão nenhum
# (pedido do Gustavo ao ver a foto das Notas: "Olha os cantos").
TOPO_JANELA = 96

# Reserva embaixo da area util: painel do Mint (sempre visivel,
# ~40 px) + respiro. A Dock nao entra inteira (110+18) porque
# ela se esconde com app aberto (dock_vigia: hide-mode auto);
# reservar a Dock inteira encolhia toda janela a toa. Antes a
# margem de baixo era 20-36 px fixos e o zoom terminava atras
# do painel/Dock na TV do PC real (2026-12-26 16:04, "janelas
# que nao abre no modo inteiro, que fica muito grande").
RESERVA_BAIXO_JANELA = 64
MARGEM_JANELA = 16

_cache_area_util = {"quando": 0.0, "valor": None}


def _workarea_x(tela_w, tela_h):
    """_NET_WORKAREA da raiz (x, y, w, h) ou None.

    E o xfwm4 quem publica, ja descontando o painel do Mint
    (strut). Sem WM (Xvfb/UTM) a propriedade nao existe e quem
    chama cai na reserva fixa. Leitura direta na libX11, sem
    depender de xdotool/wmctrl (embora o instalador garanta os
    dois: setup.sh e pc/instalar-pc.sh)."""
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6")
        VP, UL = ctypes.c_void_p, ctypes.c_ulong
        # argtypes em tudo: sem eles o ctypes passa o ponteiro
        # da conexao como int de 32 bits e trunca o endereco
        # (medido: _NET_WORKAREA vinha None em Xvfb)
        x11.XOpenDisplay.restype = VP
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XDefaultRootWindow.restype = UL
        x11.XDefaultRootWindow.argtypes = [VP]
        x11.XInternAtom.restype = UL
        x11.XInternAtom.argtypes = [VP, ctypes.c_char_p,
                                    ctypes.c_int]
        x11.XGetWindowProperty.argtypes = [
            VP, UL, UL, ctypes.c_long, ctypes.c_long,
            ctypes.c_int, UL, VP, VP, VP, VP, VP]
        x11.XFree.argtypes = [VP]
        x11.XCloseDisplay.argtypes = [VP]
        disp = x11.XOpenDisplay(None)
        if not disp:
            return None
        try:
            raiz = x11.XDefaultRootWindow(disp)
            atomo = x11.XInternAtom(disp, b"_NET_WORKAREA", False)
            tipo = UL(); formato = ctypes.c_int()
            n = UL(); resto = UL(); dados = VP()
            r = x11.XGetWindowProperty(
                disp, UL(raiz), UL(atomo), 0, 16, 0, 0,
                ctypes.byref(tipo), ctypes.byref(formato),
                ctypes.byref(n), ctypes.byref(resto),
                ctypes.byref(dados))
            if r != 0 or not dados.value or n.value < 4 \
                    or formato.value != 32:
                return None
            valores = (UL * 4).from_address(dados.value)
            x, y, w, h = (int(valores[i]) for i in range(4))
            x11.XFree(dados)
            # sanidade: dentro da tela e com tamanho de verdade;
            # workarea velha/menor que a tela nao pode encolher
            # janela a toa, nem maior pode deixar cortar
            if w < 320 or h < 240 or x >= tela_w or y >= tela_h:
                return None
            return (max(0, x), max(0, y),
                    min(w, tela_w - max(0, x)),
                    min(h, tela_h - max(0, y)))
        finally:
            x11.XCloseDisplay(disp)
    except Exception:
        return None


def _area_util(janela=None):
    """Area onde janela de app pode viver: (x, y, w, h).

    Tela REAL de agora (tamanho_tela_atual, nao o
    winfo_screenwidth congelado no login — janela nascia
    dimensionada pra resolucao antiga e estourava na TV),
    intersectada com o _NET_WORKAREA do xfwm (painel do Mint
    fora) e com as reservas do Retrô: topo abaixo da barra
    de menus/Ilha e RESERVA_BAIXO_JANELA embaixo. Cache de
    1 s: o arrastar chama isso a cada movimento do mouse."""
    import time
    agora_s = time.monotonic()
    if _cache_area_util["valor"] is not None \
            and agora_s - _cache_area_util["quando"] < 1.0:
        return _cache_area_util["valor"]
    tela = tamanho_tela_atual()
    if not tela and janela is not None:
        try:
            tela = (janela.winfo_screenwidth(),
                    janela.winfo_screenheight())
        except Exception:
            tela = None
    tela_w, tela_h = tela or (1280, 800)
    x0, y0, x1, y1 = 0, 0, tela_w, tela_h
    wa = _workarea_x(tela_w, tela_h)
    if wa:
        x0 = max(x0, wa[0]); y0 = max(y0, wa[1])
        x1 = min(x1, wa[0] + wa[2]); y1 = min(y1, wa[1] + wa[3])
    y0 = max(y0, TOPO_JANELA)
    y1 = min(y1, tela_h - RESERVA_BAIXO_JANELA)
    if x1 - x0 < 320:      # tela minuscula: usa o que ha
        x0, x1 = 0, tela_w
    if y1 - y0 < 240:
        y0, y1 = min(TOPO_JANELA, tela_h // 4), tela_h
    valor = (x0, y0, x1 - x0, y1 - y0)
    _cache_area_util.update(quando=agora_s, valor=valor)
    return valor


def _encaixar_na_area(janela, w, h, x=None, y=None,
                      margem=MARGEM_JANELA, min_w=0, min_h=0):
    """(w, h, x, y) cabendo INTEIROS na area util.

    Tamanho pedido maior que a area encolhe ate caber (antes
    so a posicao era presa e o tamanho fixo de tela grande,
    ex. Ajustes 1240x864, cortava embaixo/lados na TV); o
    minimo pedido nunca passa da area (antes max(320/300/520/
    420) forcava estouro em tela pequena). Sem x/y, centra
    na area util (nao na tela crua)."""
    ax, ay, aw, ah = _area_util(janela)
    w = int(w); h = int(h)
    w = max(min(int(min_w), max(80, aw - 2 * margem)),
            min(w, max(80, aw - 2 * margem)))
    h = max(min(int(min_h), max(80, ah)), min(h, max(80, ah)))
    if x is None:
        x = ax + (aw - w) // 2
    if y is None:
        y = ay + (ah - h) // 2
    x = max(ax + margem, min(int(x), ax + aw - margem - w)) \
        if aw - 2 * margem >= w else ax + (aw - w) // 2
    y = max(ay, min(int(y), ay + ah - h))
    return w, h, x, y


def _limitar_minsize(janela):
    """minsize do app nao pode passar da area util.

    O Tk impoe o minsize mesmo em janela overrideredirect
    (medido em Xvfb 1366x768: Ajustes com minsize 1080x680
    nascia com 680 de altura e o pe ficava em 776, fora da
    tela, apesar do teto de 644 do flutuar). Apara o minimo
    pra area; o tamanho pedido continua o do app."""
    try:
        ax, ay, aw, ah = _area_util(janela)
        mw, mh = janela.minsize()
        novo = (min(int(mw), max(80, aw - 2 * MARGEM_JANELA)),
                min(int(mh), max(80, ah)))
        if novo != (int(mw), int(mh)):
            janela.minsize(*novo)
    except Exception:
        pass


def _pedir_foco_x(janela):
    """Foco de teclado DE VERDADE pra janela (abrir e clicar).

    Janela overrideredirect nao e gerenciada pelo xfwm4: o
    focus_force do Tk so mexe no foco interno do processo e
    NAO reclama o foco X (medido antes no dialogo), entao a
    digitacao ia pra janela de tras — Gustavo digitando a
    senha dos Ajustes e caindo no terminal (2026-12-26
    16:06). Aqui: XSetInputFocus direto na libX11 (sem
    depender de xdotool/wmctrl) + _NET_ACTIVE_WINDOW pro
    xfwm saber qual e a janela ativa. O foco interno do Tk
    so e forcado se nenhum campo desta janela estiver
    focado: clicar na moldura nao rouba o campo de senha
    que ja estava focado."""
    try:
        janela.lift()
        for _s in getattr(janela, "_sombras", []):
            try:
                _s.lower(janela)
            except Exception:
                pass
    except Exception:
        pass
    try:
        focado = janela.focus_displayof()
        dentro = focado is not None \
            and focado.winfo_toplevel() is janela
    except Exception:
        dentro = False
    if not dentro:
        try:
            janela.focus_force()
        except Exception:
            pass
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6")
        VP, UL = ctypes.c_void_p, ctypes.c_ulong
        x11.XOpenDisplay.restype = VP
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XDefaultRootWindow.restype = UL
        x11.XDefaultRootWindow.argtypes = [VP]
        x11.XInternAtom.restype = UL
        x11.XInternAtom.argtypes = [VP, ctypes.c_char_p,
                                    ctypes.c_int]
        x11.XSetInputFocus.argtypes = [VP, UL, ctypes.c_int, UL]
        x11.XSendEvent.argtypes = [VP, UL, ctypes.c_int,
                                   ctypes.c_long, VP]
        x11.XSync.argtypes = [VP, ctypes.c_int]
        x11.XCloseDisplay.argtypes = [VP]
        disp = x11.XOpenDisplay(None)
        if not disp:
            return
        # erro X assincrono (janela ainda nao mapeada = BadMatch)
        # mata o processo no handler padrao: engole so aqui
        tipo_handler = ctypes.CFUNCTYPE(
            ctypes.c_int, VP, VP)
        handler = tipo_handler(lambda _d, _e: 0)
        x11.XSetErrorHandler.restype = VP
        anterior = x11.XSetErrorHandler(handler)
        try:
            wid = UL(janela.winfo_id())
            raiz = UL(x11.XDefaultRootWindow(disp))
            # RevertToParent=2, CurrentTime=0
            x11.XSetInputFocus(disp, wid, 2, 0)

            class _Msg(ctypes.Structure):
                _fields_ = [("tipo", ctypes.c_int),
                            ("serial", UL),
                            ("send_event", ctypes.c_int),
                            ("display", VP),
                            ("window", UL),
                            ("message_type", UL),
                            ("format", ctypes.c_int),
                            ("data", ctypes.c_long * 5)]
            buf = (ctypes.c_char * 192)()
            msg = _Msg.from_buffer(buf)
            msg.tipo = 33  # ClientMessage
            msg.window = wid
            msg.message_type = x11.XInternAtom(
                disp, b"_NET_ACTIVE_WINDOW", False)
            msg.format = 32
            msg.data[0] = 1  # fonte: aplicativo
            # SubstructureNotify|Redirect: quem ouve e o WM
            x11.XSendEvent(disp, raiz, False,
                           (1 << 19) | (1 << 20), buf)
            x11.XSync(disp, False)
        finally:
            x11.XSetErrorHandler(
                VP(anterior) if anterior else None)
            x11.XCloseDisplay(disp)
    except Exception:
        pass


def _tem_foco_x(janela):
    """True se o foco de teclado X esta nesta janela agora."""
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6")
        VP, UL = ctypes.c_void_p, ctypes.c_ulong
        x11.XOpenDisplay.restype = VP
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XGetInputFocus.argtypes = [VP, VP, VP]
        x11.XCloseDisplay.argtypes = [VP]
        disp = x11.XOpenDisplay(None)
        if not disp:
            return False
        try:
            foco = UL(); volta = ctypes.c_int()
            x11.XGetInputFocus(disp, ctypes.byref(foco),
                               ctypes.byref(volta))
            return foco.value == janela.winfo_id()
        finally:
            x11.XCloseDisplay(disp)
    except Exception:
        return False


def alternar_zoom(janela):
    """Botão verde do semáforo: alterna entre o tamanho atual e
    quase tela cheia FLUTUANDO (margem nas bordas, abaixo da Ilha),
    sem encostar quadrado nos cantos da tela. O zoom e o
    restaurar respeitam a area util (painel do Mint/Dock fora):
    antes o zoom usava a tela crua e o pe terminava atras do
    painel, e restaurar devolvia geometria de outra resolucao
    cortada."""
    _limitar_minsize(janela)
    antes = getattr(janela, "_geo_antes_zoom", None)
    if antes:
        janela._geo_antes_zoom = None
        import re
        m = re.match(r"(\d+)x(\d+)(?:\+(-?\d+)\+(-?\d+))?",
                     antes or "")
        if m:
            w, h, x, y = _encaixar_na_area(
                janela, int(m.group(1)), int(m.group(2)),
                int(m.group(3)) if m.group(3) is not None else None,
                int(m.group(4)) if m.group(4) is not None else None)
            janela.geometry(f"{w}x{h}+{x}+{y}")
        else:
            janela.geometry(antes)
        return
    janela._geo_antes_zoom = janela.geometry()
    ax, ay, aw, ah = _area_util(janela)
    w, h, x, y = _encaixar_na_area(
        janela, aw - 2 * MARGEM_JANELA, ah,
        ax + MARGEM_JANELA, ay)
    janela.geometry(f"{w}x{h}+{x}+{y}")


def marcar_pid_x(janela):
    """Poe _NET_WM_PID na janela (e na moldura pai do Tk).

    Janela Tk nao marca o pid sozinha: o abridor
    (abrir_app._ja_aberto) procura a janela do app aberto com
    xdotool search --pid, nao achava nenhuma e, passados 20 s
    da abertura, cada clique na Dock abria OUTRA copia do app
    (medido 2026-12-26 noite: clique na Calculadora minimizada
    abriu a segunda Calculadora em vez de restaurar a primeira;
    no Core 2 Duo de 4 GB isso multiplica a RAM). Com o pid
    marcado, o clique acha e traz a janela que ja existe."""
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6")
        x11.XOpenDisplay.restype = ctypes.c_void_p
        disp = x11.XOpenDisplay(None)
        if not disp:
            return
        atomo = x11.XInternAtom(ctypes.c_void_p(disp),
                                b"_NET_WM_PID", False)
        valor = (ctypes.c_ulong * 1)(os.getpid())
        wid = janela.winfo_id()
        alvos = [wid]
        raiz = ctypes.c_ulong()
        pai = ctypes.c_ulong()
        filhos = ctypes.POINTER(ctypes.c_ulong)()
        n_filhos = ctypes.c_uint()
        if x11.XQueryTree(ctypes.c_void_p(disp),
                          ctypes.c_ulong(wid),
                          ctypes.byref(raiz), ctypes.byref(pai),
                          ctypes.byref(filhos),
                          ctypes.byref(n_filhos)):
            if filhos:
                x11.XFree(ctypes.cast(filhos, ctypes.c_void_p))
            if pai.value and pai.value != raiz.value:
                alvos.append(pai.value)
        for alvo in alvos:
            x11.XChangeProperty(
                ctypes.c_void_p(disp), ctypes.c_ulong(alvo),
                ctypes.c_ulong(atomo), ctypes.c_ulong(6), 32,
                0, valor, 1)  # XA_CARDINAL
        x11.XFlush(ctypes.c_void_p(disp))
        x11.XCloseDisplay(ctypes.c_void_p(disp))
    except Exception:
        pass


def flutuar_arredondado(janela, raio=RAIO_JANELA, posicao="centro",
                        w=None, h=None):
    """Janela do sistema flutuando igual MacBook: cantos RECORTADOS
    de verdade nos 4 cantos (XShape, a aurora aparece nos cantos),
    sombra suave atrás, margem das bordas e do topo (nunca colada
    na esquerda nem embaixo da Ilha), arrastar pelo topo e
    redimensionar pelas bordas/canto. Sem moldura quadrada do WM:
    o semáforo interno continua sendo fechar/minimizar/zoom.

    Chamar logo depois de criar a janela e definir o tamanho,
    antes de montar o semáforo (pra minimizar já virar a pílula
    de restaurar). Idempotente."""
    if getattr(janela, "_flutuando", False):
        return janela
    janela._flutuando = True
    import re
    m = re.match(r"(\d+)x(\d+)(?:\+(-?\d+)\+(-?\d+))?",
                 janela.geometry() or "")
    if w is None:
        w = int(m.group(1)) if m and int(m.group(1)) > 60 else 880
    if h is None:
        h = int(m.group(2)) if m and int(m.group(2)) > 60 else 600
    # nasce cabendo INTEIRA na area util real (workarea do
    # xfwm/painel do Mint + barra/Ilha no topo + reserva em
    # baixo), centralizada nela: tamanho fixo pensado pra
    # 1920x1200 (Ajustes 1240x864, Arquivos 1280x820) cortava
    # na TV 1080p/menor, e o winfo_screenwidth congelado no
    # login dimensionava pra resolucao que ja nao era a dela
    # (2026-12-26 16:04). O minsize do app e aparado junto,
    # senao o Tk reimpunha o minimo e cortava de novo.
    _limitar_minsize(janela)
    if posicao == "manter" and m and m.group(3) is not None:
        w, h, x, y = _encaixar_na_area(
            janela, w, h, int(m.group(3)), int(m.group(4)),
            min_w=320, min_h=300)
    else:
        w, h, x, y = _encaixar_na_area(
            janela, w, h, min_w=320, min_h=300)
    try:
        janela.overrideredirect(True)
    except Exception:
        pass
    janela.geometry(f"{w}x{h}+{x}+{y}")
    # curvatura na escala unica (ver RAIO_*): quem pedia 36/40
    # numa janela estreita cai pra 24, dialogo fica nos 22 dele
    teto = RAIO_ESTREITA if w < 560 else RAIO_JANELA
    raio = max(0, min(int(round(raio)), teto))

    # Sombra suave em camadas expandidas atras da janela, SO
    # com compositor: sem ele o alpha e ignorado e a sombra
    # antiga (uma laje unica #0b1526 alpha 0.14 deslocada 6px)
    # virava bloco azul-marinho solido embaixo da janela —
    # mesmo bug corrigido nos menus/barra. Sem compositor vai
    # so um fio de contorno de 1px cinza-azulado atras, que
    # define a borda sobre a aurora sem virar laje escura.
    com_comp = _compositor_confiavel()
    camadas = (((14, 0.05, 14), (7, 0.08, 9), (3, 0.11, 5))
               if com_comp else ((1, None, 0),))
    sombras = []
    for exp, alfa, dy in camadas:
        sombra = tk.Toplevel(janela)
        sombra.title("Sombra da janela")  # nao herdar o titulo
        sombra.overrideredirect(True)
        sombra.configure(bg="#0b1526" if com_comp else "#9aa7bd")
        if alfa is not None:
            try:
                sombra.attributes("-alpha", alfa)
            except Exception:
                pass
        sombra.geometry(f"{w + exp * 2}x{h + exp * 2}"
                        f"+{x - exp}+{y - exp + dy}")
        sombras.append((sombra, exp, dy))
    janela._sombra = sombras[-1][0]
    janela._sombras = [s_ for s_, _e, _d in sombras]
    estado = {"forma": (w, h), "arrasto": None, "ajustando": False,
              "chip": None, "remap": None}
    # Recorte ANTES de mapear: aplicado depois de mapeada, sem
    # compositor os cantos antigos ficam pintados na tela (foi o
    # que aconteceu na primeira foto: janela quadrada de novo).
    # withdraw+update cria a janela X da sombra/dialogo sem mapear
    # (sem isso o XShape da BadWindow e mata o app).
    for _win in [s_ for s_, _e, _d in sombras] + [janela]:
        try:
            _win.withdraw(); _win.update_idletasks()
        except Exception:
            pass
    marcar_pid_x(janela)
    for _s, _exp, _dy in sombras:
        aplicar_cantos_arredondados(_s, w + _exp * 2,
                                    h + _exp * 2, raio + _exp)
    aplicar_cantos_arredondados(janela, w, h, raio)
    def _empilhar():
        # sombra SEMPRE atras, janela na frente: no xfwm real a
        # ordem inicial as vezes invertia e a laje azul cobria o
        # conteudo (PC do Gustavo, 2026-12-26). Reafirma algumas
        # vezes nos primeiros instantes.
        try:
            for _s, _e, _d in sombras:
                _s.lower(janela)
            janela.lift()
        except Exception:
            pass
    try:
        for _s, _e, _d in sombras:
            _s.deiconify()
        janela.deiconify()
        _empilhar()
        for _ms in (50, 200, 600):
            janela.after(_ms, _empilhar)
        # janela nova nasce com o teclado nela (igual Mac):
        # sem isso digitar ia pra janela de tras (terminal)
        # mesmo com o app na frente (2026-12-26 16:06, senha
        # dos Ajustes). Duas tentativas curtas: na primeira a
        # janela pode ainda nao estar mapeada no xfwm.
        for _ms in (30, 120):
            janela.after(_ms, lambda: _pedir_foco_x(janela))
    except Exception:
        pass

    def _agendar_remap():
        # Limpa os cantos antigos sem compositor: remapeia uma vez
        # quando o mover/redimensionar parar (debounce).
        if estado.get("remap"):
            janela.after_cancel(estado["remap"])
        def _remap():
            estado["remap"] = None
            try:
                if janela.winfo_ismapped():
                    # withdraw derruba o foco X (medido em Xvfb:
                    # depois do zoom o getwindowfocus vinha
                    # vazio e digitar nao ia pra lugar nenhum/
                    # janela de tras): se o teclado era nosso,
                    # devolve depois de remapear
                    tinha_foco = _tem_foco_x(janela)
                    janela.withdraw()
                    for _s, _e, _d in sombras:
                        _s.withdraw()
                    janela.update_idletasks()
                    # recorta AINDA escondida, igual na abertura:
                    # recortar depois de mapear nao pegava e o
                    # canto virava triangulo cinza (foto do zoom)
                    _recortar()
                    for _s, _e, _d in sombras:
                        _s.deiconify()
                    janela.deiconify()
                    for _s, _e, _d in sombras:
                        _s.lower(janela)
                    janela.lift()
                    if tinha_foco:
                        janela.after(
                            30, lambda: _pedir_foco_x(janela))
            except Exception:
                pass
        estado["remap"] = janela.after(220, _remap)

    def _recortar():
        # recorte da janela + camadas no tamanho atual; chamado
        # apos remapear/restaurar, quando o XShape pode ter
        # ficado pra tras na janela X antiga
        try:
            largura, altura = (janela.winfo_width(),
                               janela.winfo_height())
            if largura < 60 or altura < 60:
                if janela.winfo_ismapped():
                    janela.after(60, _recortar)
                return
            aplicar_cantos_arredondados(janela, largura, altura,
                                        raio)
            for _s, _exp, _dy in sombras:
                aplicar_cantos_arredondados(
                    _s, largura + _exp * 2, altura + _exp * 2,
                    raio + _exp)
        except Exception:
            pass

    def _forma():
        try:
            largura, altura = janela.winfo_width(), janela.winfo_height()
            if largura < 60 or altura < 60:
                return
            if estado["forma"] != (largura, altura):
                estado["forma"] = (largura, altura)
                _recortar()
                # Sem remapear (withdraw/deiconify): no X sem
                # compositor os cantos expostos atras da janela
                # nao repintavam e ficavam com triangulo cinza.
        except Exception:
            pass

    def _sincronizar(_e=None):
        if _e is not None and _e.widget is not janela:
            return
        if estado["ajustando"]:
            return
        try:
            gx, gy = janela.winfo_rootx(), janela.winfo_rooty()
            gw, gh = janela.winfo_width(), janela.winfo_height()
            if gw < 60:
                return
            # Tamanho E posicao dentro da area util, sempre:
            # vale pro zoom proprio de cada app (Arquivos
            # 1440x920, Notas 1400x880, Calculadora 700 de
            # altura — todos cortavam em 1366x768), pra
            # geometria que o app reaplica depois de abrir e
            # pra resolucao que muda com o app aberto. Antes
            # so a posicao era presa, e presa frouxa (podia
            # arrastar a janela quase toda pra fora da tela).
            # Sem minimo aqui: dialogo menor que 300 de altura
            # continua do tamanho do conteudo.
            _limitar_minsize(janela)
            nw, nh, nx, ny = _encaixar_na_area(
                janela, gw, gh, gx, gy, margem=8)
            if (nw, nh, nx, ny) != (gw, gh, gx, gy):
                tentativa = ((gw, gh, gx, gy), (nw, nh, nx, ny))
                if estado.get("encaixe_tentado") != tentativa:
                    estado["encaixe_tentado"] = tentativa
                    estado["ajustando"] = True
                    janela.geometry(f"{nw}x{nh}+{nx}+{ny}")
                    estado["ajustando"] = False
                    gw, gh, gx, gy = nw, nh, nx, ny
            else:
                estado["encaixe_tentado"] = None
            for _s, _exp, _dy in sombras:
                _s.geometry(f"{gw + _exp * 2}x{gh + _exp * 2}"
                            f"+{gx - _exp}+{gy - _exp + _dy}")
                _s.lower(janela)
            if estado.get("pos") not in (None, (gx, gy)):
                _agendar_remap()
            estado["pos"] = (gx, gy)
            janela.after_idle(_forma)
        except Exception:
            estado["ajustando"] = False

    janela.bind("<Configure>", _sincronizar, add="+")
    janela.after_idle(_sincronizar)
    janela.after(60, _sincronizar)

    # Arrastar pelo topo (fora de botão/campo/canvas) e
    # redimensionar pelas bordas direita/baixo e canto.
    def _pressionar(e):
        # Clique em QUALQUER parte traz o teclado pra esta
        # janela (foco X de verdade, ver _pedir_foco_x): antes
        # so havia focus_force interno do Tk, que nao reclama
        # o foco X em janela overrideredirect, e a digitacao
        # seguia indo pra janela de tras (terminal) mesmo
        # depois de clicar nos Ajustes (2026-12-26 16:06).
        # Anti-bug 2026-12-26 (noite) preservado: o handler
        # roda DEPOIS do clique no campo (bindtags: widget,
        # classe, toplevel) e _pedir_foco_x nao forca o foco
        # interno se um campo desta janela ja esta focado —
        # clicar na moldura nao rouba o campo de senha.
        _pedir_foco_x(janela)
        gx, gy = janela.winfo_rootx(), janela.winfo_rooty()
        gw, gh = janela.winfo_width(), janela.winfo_height()
        px, py = e.x_root - gx, e.y_root - gy
        borda_x = px >= gw - 14
        borda_y = py >= gh - 14
        if borda_x or borda_y:
            estado["arrasto"] = ("redimensionar", e.x_root, e.y_root,
                                 gw, gh, borda_x, borda_y)
            return
        classe = e.widget.winfo_class() if hasattr(e.widget, "winfo_class") \
            else ""
        cursor = ""
        try:
            cursor = str(e.widget.cget("cursor"))
        except Exception:
            pass
        if py <= 66 and classe not in ("Entry", "Text", "Canvas",
                                       "Listbox", "Treeview",
                                       "TScrollbar", "Scrollbar") \
                and cursor != "hand2":
            estado["arrasto"] = ("mover", e.x_root - gx, e.y_root - gy)

    def _mover(e):
        arrasto = estado["arrasto"]
        if not arrasto:
            return
        # area de agora, nao a da abertura (resolucao pode ter
        # mudado com o app aberto); arrastar/redimensionar
        # nunca deixa a janela cortada fora da area util —
        # antes dava pra arrastar ate sobrar so 140x90 dela
        # na tela e o resto atras do painel/fora da TV
        ax, ay, aw, ah = _area_util(janela)
        if arrasto[0] == "mover":
            _, dx, dy = arrasto
            gw, gh = janela.winfo_width(), janela.winfo_height()
            nx = max(ax + 8, min(e.x_root - dx, ax + aw - 8 - gw))
            ny = max(ay, min(e.y_root - dy, ay + ah - gh))
            janela.geometry(f"+{nx}+{ny}")
        else:
            _, x0, y0, gw, gh, borda_x, borda_y = arrasto
            nw = gw + (e.x_root - x0) if borda_x else gw
            nh = gh + (e.y_root - y0) if borda_y else gh
            teto_w = ax + aw - 8 - janela.winfo_rootx()
            teto_h = ay + ah - janela.winfo_rooty()
            nw = max(min(420, teto_w), min(nw, teto_w))
            nh = max(min(340, teto_h), min(nh, teto_h))
            janela.geometry(f"{int(nw)}x{int(nh)}")

    janela.bind("<ButtonPress-1>", _pressionar, add="+")
    janela.bind("<B1-Motion>", _mover, add="+")
    janela.bind("<ButtonRelease-1>",
                lambda e: estado.update(arrasto=None), add="+")

    # Minimizar sem WM: some e deixa pílula de restaurar embaixo.
    def _restaurar():
        chip = estado.get("chip")
        if chip is not None:
            try:
                chip.destroy()
            except Exception:
                pass
            estado["chip"] = None
        janela.update_idletasks()
        _recortar()
        for _s, _e, _d in sombras:
            _s.deiconify()
        janela.deiconify()
        for _s, _e, _d in sombras:
            _s.lower(janela)
        janela.lift()
        # restaurada volta com o teclado nela, igual abrir
        janela.after(30, lambda: _pedir_foco_x(janela))
        _sincronizar()

    def _minimizar():
        janela.withdraw()
        for _s, _e, _d in sombras:
            _s.withdraw()
        if estado.get("chip") is not None:
            return
        chip = tk.Toplevel(janela)
        chip.withdraw()
        # titulo "<app> (minimizada)": e assim que o vigia da
        # Dock sabe que o app continua aberto minimizado
        # (pontinho aceso) sem contar como app na frente.
        # Antes era "Janela minimizada" generico: o pontinho
        # apagava como se o app tivesse fechado e a pilula
        # contava como app aberto escondendo a Dock
        # (2026-12-26 noite, PC real).
        chip.title(f"{janela.title() or 'Janela'} (minimizada)")
        chip.overrideredirect(True)
        chip.attributes("-topmost", True)
        chip.configure(bg="#1c2b45")
        titulo = janela.title() or "Janela"
        linha = tk.Frame(chip, bg="#1c2b45", cursor="hand2")
        linha.pack()
        ponto = tk.Canvas(linha, width=12, height=12,
                          bg="#1c2b45", highlightthickness=0,
                          bd=0, cursor="hand2")
        ponto.create_oval(1, 1, 11, 11, fill="#febc2e",
                          outline="#d69a1f")
        ponto.pack(side="left", padx=(16, 0), pady=10)
        rotulo = tk.Label(linha, text=titulo, bg="#1c2b45",
                          fg="white", font=f(13, "bold"),
                          cursor="hand2")
        rotulo.pack(side="left", padx=(8, 16), pady=10)
        chip.update_idletasks()
        cw, ch = chip.winfo_reqwidth(), chip.winfo_reqheight()
        _ax, _ay, _aw, _ah = _area_util(janela)
        chip.geometry(f"{cw}x{ch}+24+{_ay + _ah - ch - 8}")
        chip.update_idletasks()
        aplicar_cantos_arredondados(chip, cw, ch, ch // 2)
        chip.deiconify()
        chip.update_idletasks()
        marcar_pid_x(chip)
        for _w in (chip, linha, ponto, rotulo):
            _w.bind("<Button-1>", lambda e: _restaurar())
        estado["chip"] = chip

        def _vigiar_restaurada_fora():
            # Clique no icone da Dock com o app minimizado: o
            # abridor poe a propriedade _RETRO_RESTAURAR na
            # pilula e quem restaura e o proprio app. Mapear a
            # janela por fora nao serve: janela overrideredirect
            # withdrawn o Tk desmapeia de volta na hora (medido
            # 2026-12-26 noite: windowmap nao restaurava nada e
            # a pilula ficava orfa com o app minimizado).
            if estado.get("chip") is not chip:
                return
            try:
                import ctypes
                x11 = ctypes.CDLL("libX11.so.6")
                x11.XOpenDisplay.restype = ctypes.c_void_p
                disp = x11.XOpenDisplay(None)
                if disp:
                    atomo = x11.XInternAtom(
                        ctypes.c_void_p(disp),
                        b"_RETRO_RESTAURAR", False)
                    # pilula e moldura pai dela (o abridor marca
                    # as duas; conferir as duas e barato)
                    alvos = [chip.winfo_id()]
                    raiz = ctypes.c_ulong()
                    pai = ctypes.c_ulong()
                    filhos = ctypes.POINTER(ctypes.c_ulong)()
                    n_filhos = ctypes.c_uint()
                    if x11.XQueryTree(
                            ctypes.c_void_p(disp),
                            ctypes.c_ulong(alvos[0]),
                            ctypes.byref(raiz), ctypes.byref(pai),
                            ctypes.byref(filhos),
                            ctypes.byref(n_filhos)):
                        if filhos:
                            x11.XFree(ctypes.cast(
                                filhos, ctypes.c_void_p))
                        if pai.value and pai.value != raiz.value:
                            alvos.append(pai.value)
                    pedido = False
                    for alvo in alvos:
                        tipo = ctypes.c_ulong()
                        formato = ctypes.c_int()
                        n = ctypes.c_ulong()
                        resto = ctypes.c_ulong()
                        dados = ctypes.c_void_p()
                        r = x11.XGetWindowProperty(
                            ctypes.c_void_p(disp),
                            ctypes.c_ulong(alvo),
                            ctypes.c_ulong(atomo), 0, 1, 0, 0,
                            ctypes.byref(tipo),
                            ctypes.byref(formato),
                            ctypes.byref(n), ctypes.byref(resto),
                            ctypes.byref(dados))
                        if dados.value:
                            x11.XFree(dados)
                        if r == 0 and n.value:
                            pedido = True
                            break
                    x11.XCloseDisplay(ctypes.c_void_p(disp))
                    if pedido:
                        _restaurar()
                        return
            except Exception:
                pass  # erro de uma olhada nao mata o vigia
            janela.after(500, _vigiar_restaurada_fora)

        janela.after(700, _vigiar_restaurada_fora)

        janela.after(500, _vigiar_restaurada_fora)

    janela.iconify = _minimizar
    janela._restaurar_flutuante = _restaurar
    # Sinal interno do menu Janela > Minimizar da barra:
    # Ctrl+Super+M minimiza virando a pilula de restaurar —
    # o windowminimize do xfwm4 nao alcanca janela
    # overrideredirect como as do sistema. Super+M sozinho
    # nao serve: o campo de texto focado recebe o "m"
    # digitado antes do binding da janela (medido na foto).
    janela.bind("<Control-Mod4-m>",
                lambda e: (_minimizar(), "break")[1], add="+")

    def _ao_destruir(e):
        if e.widget is janela:
            for extra in ([s_ for s_, _e, _d in sombras]
                          + [estado.get("chip")]):
                try:
                    if extra is not None:
                        extra.destroy()
                except Exception:
                    pass
    janela.bind("<Destroy>", _ao_destruir, add="+")
    janela.bind("<Alt-F4>", lambda e: janela.destroy(), add="+")
    return janela


def dialogo(pai, titulo, mensagem, botoes=("OK",), icone=""):
    """Diálogo arredondado estilo macOS (nada de caixa cinza antiga).
    Devolve o texto do botão escolhido.

    Anti-bug 2026-12-26 (noite, PC real): o resultado nascia
    como o botão principal (o último), então fechar no X do
    semáforo — ou a janela morrer — devolvia "Apagar"/
    "Excluir"/"Substituir" como se ele tivesse confirmado.
    Agora o padrão é "Cancelar" (ou o primeiro botão), e Esc
    e o X da janela cancelam, igual ao Mac."""
    from liquid import BotaoPilula, _rr
    padrao = "Cancelar" if "Cancelar" in botoes else botoes[0]
    resultado = {"valor": padrao}
    d = tk.Toplevel(pai); d.title(titulo); d.resizable(False, False)
    d.configure(bg=FUNDO); tema_tk(d)
    d.transient(pai)
    topo = tk.Frame(d, bg=FUNDO); topo.pack(fill="x", padx=18, pady=(14, 0))
    semaforo(topo, FUNDO, ao_fechar=d.destroy).pack(side="left")
    corpo = tk.Frame(d, bg=FUNDO); corpo.pack(padx=30, pady=(8, 6))
    if icone:
        tk.Label(corpo, text=icone, font=f(40), bg=FUNDO,
                 fg=AZUL).pack()
    tk.Label(corpo, text=titulo, font=f(16, "bold"), bg=FUNDO,
             fg=TEXTO, wraplength=380).pack(pady=(6, 4))
    tk.Label(corpo, text=mensagem, font=f(13), bg=FUNDO, fg=TEXTO2,
             wraplength=380, justify="center").pack()
    linha = tk.Frame(d, bg=FUNDO); linha.pack(pady=(16, 22))
    for i, texto in enumerate(botoes):
        principal = i == len(botoes) - 1
        def escolher(t=texto):
            resultado["valor"] = t; d.destroy()
        BotaoPilula(linha, FUNDO, texto, escolher,
                    cor=AZUL if principal else "#e9e9f0",
                    fg="white" if principal else TEXTO).pack(
                        side="left", padx=5)
    d.update_idletasks()
    x = pai.winfo_rootx() + (pai.winfo_width() - d.winfo_width()) // 2
    y = pai.winfo_rooty() + (pai.winfo_height() - d.winfo_height()) // 3
    d.geometry(f"{d.winfo_reqwidth()}x{d.winfo_reqheight()}"
               f"+{max(x, 16)}+{max(y, TOPO_JANELA)}")
    flutuar_arredondado(d, raio=RAIO_DIALOGO, posicao="manter",
                        w=d.winfo_reqwidth(), h=d.winfo_reqheight())
    # flutuar_arredondado impoe altura minima de janela de app
    # (300 px) e o dialogo ficava com metade vazia embaixo dos
    # botoes (foto 2026-12-26): volta pra altura do conteudo,
    # a sombra/recorte acompanham pelo Configure.
    try:
        d.geometry(f"{d.winfo_reqwidth()}x{d.winfo_reqheight()}"
                   f"+{max(x, 16)}+{max(y, TOPO_JANELA)}")
        d.update_idletasks()
    except Exception:
        pass
    # entrada suave: sobe e aparece (animação macOS)
    try:
        if not _tem_compositor():
            raise RuntimeError("sem compositor, sem fade")
        d.attributes("-alpha", 0.0)
        for a in (0.35, 0.65, 0.9, 1.0):
            d.after(int(a * 120), lambda v=a: d.attributes("-alpha", v))
    except Exception:
        pass
    def _cancelar(_e=None):
        resultado["valor"] = padrao
        d.destroy()
    d.bind("<Escape>", _cancelar)
    d.protocol("WM_DELETE_WINDOW", _cancelar)
    # Sem foco X de verdade o Esc vai pro app de tras e o
    # dialogo fica aberto (medido): grab e foco so depois de
    # mapeado (o withdraw/deiconify do flutuar soltava os
    # dois), e de novo um instante depois, ja no wait_window.
    def _focar():
        try:
            d.lift()
            d.grab_set()
            d.focus_force()
        except Exception:
            pass
        # Janela overrideredirect: o focus_force do Tk nao
        # reclama o foco X (medido em Xvfb: foco ficava na
        # raiz e o Esc ia pro app de tras). xdotool pede o
        # foco direto; sem ele, o clique no dialogo foca.
        try:
            import shutil, subprocess
            if shutil.which("xdotool"):
                subprocess.Popen(
                    ["xdotool", "windowfocus", "--sync",
                     str(d.winfo_id())],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL)
        except Exception:
            pass
    try:
        d.update()
    except Exception:
        pass
    _focar()
    d.after(80, _focar)
    pai.wait_window(d)
    return resultado["valor"]



# ----------------------------------------------------------------
# Seletor de arquivo de vidro (2026-12-25, polimento visual
# pedido pelo Gustavo: "botões e menus Liquid Glass"). Antes
# todo "Escolher arquivo" do sistema (Exportar/Importar
# configurações, AirDrop, Ponte iPhone, foto do usuário, papel
# de parede, exportar nota, importar atalho, ícone do
# Launcher) abria o diálogo cru do Tk: caixa bege quadrada sem
# título nem semáforo, caminho inteiro exposto em "Diretório:",
# ícones minúsculos, barra de rolagem horizontal, botões
# quadrados com sublinhado e aviso de substituir com triângulo
# e o caminho completo. Agora é uma janela do sistema igual às
# outras: cantos recortados na escala única, semáforo, barra
# lateral de Favoritos, lista em cartão branco com ícone
# desenhado/tamanho em MB/data, seleção em pílula, campo de
# nome em pílula com anel de foco e botões pílula. Mesma
# função de antes, nada novo: abrir devolve o caminho escolhido
# ("" se cancelar), salvar devolve o destino com a extensão
# padrão e confirma antes de substituir. Leve: lista desenhada
# num Canvas só, ícones em cache, sem varrer a pasta inteira
# além do que aparece.
_CACHE_ICONE_ARQUIVO = {}


def _icone_arquivo(tipo, ext=""):
    """Ícone desenhado 3x: pasta azul ou documento branco com
    faixa da extensão (sem emoji, sem inicial solta)."""
    chave = (tipo, ext)
    if chave in _CACHE_ICONE_ARQUIVO:
        return _CACHE_ICONE_ARQUIVO[chave]
    from PIL import Image, ImageDraw, ImageTk
    E = 3
    if tipo == "pasta":
        w, h = 34, 28
        im = Image.new("RGBA", (w * E, h * E), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle((1 * E, 6 * E, 15 * E, 13 * E),
                            radius=3 * E, fill=(74, 164, 240, 255))
        d.rounded_rectangle((1 * E, 9 * E, 33 * E, 27 * E),
                            radius=4 * E, fill=(96, 184, 250, 255))
        d.rounded_rectangle((1 * E, 9 * E, 33 * E, 15 * E),
                            radius=4 * E, fill=(130, 205, 252, 255))
        d.line([(2 * E, 10 * E), (32 * E, 10 * E)],
               fill=(255, 255, 255, 130), width=E)
    else:
        w, h = 28, 34
        cores = {".zip": (255, 149, 0), ".png": (175, 82, 222),
                 ".jpg": (175, 82, 222), ".jpeg": (175, 82, 222),
                 ".webp": (175, 82, 222), ".txt": (142, 142, 147),
                 ".atalho": (255, 45, 85), ".pdf": (255, 59, 48),
                 ".mp3": (255, 45, 85), ".mp4": (0, 122, 255)}
        cor = cores.get(ext, (0, 113, 227))
        im = Image.new("RGBA", (w * E, h * E), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle((2 * E, 1 * E, 26 * E, 33 * E),
                            radius=4 * E, fill=(255, 255, 255, 255),
                            outline=(205, 205, 214, 255), width=E)
        d.polygon([(18 * E, 1 * E), (26 * E, 9 * E),
                   (18 * E, 9 * E)], fill=(226, 226, 234, 255))
        d.line([(18 * E, 1 * E), (18 * E, 9 * E), (26 * E, 9 * E)],
               fill=(205, 205, 214, 255), width=E)
        rotulo = ext.lstrip(".").upper()[:4]
        if rotulo:
            d.rounded_rectangle((5 * E, 20 * E, 23 * E, 29 * E),
                                radius=3 * E, fill=cor + (255,))
            try:
                fonte = _fonte_menu("Bold", 6 * E)
                larg = fonte.getlength(rotulo)
                d.text(((w * E - larg) / 2, 21.5 * E), rotulo,
                       font=fonte, fill=(255, 255, 255, 255))
            except Exception:
                pass
        else:
            for i, larg_linha in enumerate((15, 15, 10)):
                y = (14 + i * 5) * E
                d.line([(7 * E, y), ((7 + larg_linha) * E, y)],
                       fill=(199, 199, 204, 255), width=E)
    foto = ImageTk.PhotoImage(im.resize((w, h), Image.LANCZOS))
    _CACHE_ICONE_ARQUIVO[chave] = foto
    return foto


def _tamanho_arquivo(nbytes):
    """Tamanho em KB/MB/GB com vírgula, nunca em bytes."""
    if nbytes >= 1e9:
        return f"{nbytes / 1e9:.2f} GB".replace(".", ",")
    if nbytes >= 1e6:
        return f"{nbytes / 1e6:.1f} MB".replace(".", ",")
    return f"{max(1, round(nbytes / 1e3))} KB"


def escolher_arquivo(pai=None, titulo="Escolher arquivo",
                     salvar=False, initialdir=None, initialfile="",
                     defaultextension="", filetypes=None):
    """Seletor de arquivo do sistema (ver bloco acima). Aceita
    os mesmos argumentos que o filedialog do Tk recebia."""
    import fnmatch
    import tkinter.font as tkfont
    from liquid import BotaoPilula, _rr
    if pai is None:
        pai = tk._default_root
    casa = os.path.expanduser("~")
    pasta = os.path.expanduser(initialdir or casa)
    if not os.path.isdir(pasta):
        pasta = casa
    tipos = list(filetypes or [])
    estado = {"pasta": pasta, "itens": [], "sel": -1, "topo": 0,
              "tipo": 0, "resultado": "", "hover": -1}
    LARG, ALT, ALT_LINHA = 880, 580, 44

    d = tk.Toplevel(pai)
    d.title(titulo)
    d.resizable(False, False)
    d.configure(bg=FUNDO, cursor="arrow")
    tema_tk(d)
    d.transient(pai)
    try:
        d.grab_set()
    except Exception:
        pass

    # topo: semáforo à esquerda, título centrado
    topo = tk.Frame(d, bg=FUNDO, height=52, cursor="arrow")
    topo.pack(fill="x")
    topo.pack_propagate(False)
    semaforo(topo, FUNDO, ao_fechar=lambda: fechar("")).pack(
        side="left", padx=(16, 0), pady=12)
    tk.Label(topo, text=titulo, font=f(15, "bold"), bg=FUNDO,
             fg=TEXTO, cursor="arrow").place(relx=0.5, y=26,
                                             anchor="center")

    corpo = tk.Frame(d, bg=FUNDO)
    corpo.pack(fill="both", expand=True)

    # barra lateral de Favoritos
    lateral = tk.Frame(corpo, bg=SIDEBAR, width=196)
    lateral.pack(side="left", fill="y")
    lateral.pack_propagate(False)
    tk.Label(lateral, text="Favoritos", font=f(11, "bold"),
             bg=SIDEBAR, fg=TEXTO3, cursor="arrow").pack(
                 anchor="w", padx=18, pady=(14, 6))
    from configuracoes import pasta_usuario as _pasta
    favoritos = [("Início", casa),
                 ("Documentos", _pasta("documentos")),
                 ("Downloads", _pasta("downloads")),
                 ("Imagens", _pasta("imagens")),
                 ("Música", _pasta("musica")),
                 ("Vídeos", _pasta("videos")),
                 ("Área de Trabalho", _pasta("area_de_trabalho"))]
    favoritos = [(n, p) for n, p in favoritos if os.path.isdir(p)]
    linhas_fav = []
    for nome, caminho in favoritos:
        linha = tk.Canvas(lateral, height=36, bg=SIDEBAR,
                          highlightthickness=0, bd=0,
                          cursor="hand2")
        linha.pack(fill="x", padx=10, pady=1)
        linhas_fav.append((linha, nome, caminho))
        linha.bind("<Button-1>",
                   lambda _e, p=caminho: ir_para(p))

    principal = tk.Frame(corpo, bg=FUNDO)
    principal.pack(side="left", fill="both", expand=True)

    # caminho: voltar + nome da pasta + caminho curto
    barra = tk.Frame(principal, bg=FUNDO, height=46)
    barra.pack(fill="x", padx=16, pady=(8, 4))
    barra.pack_propagate(False)
    voltar = tk.Canvas(barra, width=34, height=34, bg=FUNDO,
                       highlightthickness=0, bd=0, cursor="hand2")
    voltar.pack(side="left", pady=6)
    rotulo_pasta = tk.Label(barra, text="", font=f(15, "bold"),
                            bg=FUNDO, fg=TEXTO, cursor="arrow")
    rotulo_pasta.pack(side="left", padx=(10, 8))
    rotulo_caminho = tk.Label(barra, text="", font=f(12),
                              bg=FUNDO, fg=TEXTO2, cursor="arrow")
    rotulo_caminho.pack(side="left")
    chip_tipo = tk.Canvas(barra, width=10, height=30, bg=FUNDO,
                          highlightthickness=0, bd=0,
                          cursor="hand2")
    if len(tipos) > 1:
        chip_tipo.pack(side="right", pady=8)

    # lista em cartão branco
    lista = tk.Canvas(principal, bg=CARTAO, highlightthickness=0,
                      bd=0, cursor="arrow")
    lista.pack(fill="both", expand=True, padx=16)

    # rodapé: nome (salvar) ou seleção (abrir) + botões pílula
    rodape = tk.Frame(d, bg=FUNDO, height=68)
    rodape.pack(fill="x")
    rodape.pack_propagate(False)
    entrada_nome = None
    if salvar:
        BotaoPilula(rodape, FUNDO, "Nova pasta",
                    lambda: nova_pasta(), cor="#e9e9f0",
                    fg=TEXTO).pack(side="left", padx=(20, 6),
                                   pady=13)
        tk.Label(rodape, text="Nome:", font=f(13), bg=FUNDO,
                 fg=TEXTO, cursor="arrow").pack(
                     side="left", padx=(8, 8), pady=16)
        moldura = tk.Canvas(rodape, width=340, height=38,
                            bg=FUNDO, highlightthickness=0,
                            bd=0, cursor="xterm")
        # largura fixa: expandindo, o campo espremia o
        # Cancelar pra fora da janela (foto 19:10)
        moldura.pack(side="left", pady=15)
        entrada_nome = tk.Entry(
            moldura, font=f(13), relief="flat", bg="#ffffff",
            fg=TEXTO, insertbackground=TEXTO,
            highlightthickness=0, bd=0, cursor="xterm")
        entrada_nome.insert(0, initialfile or "")
        janela_entrada = moldura.create_window(
            16, 19, window=entrada_nome, anchor="w", height=24)
        foco_nome = {"ligado": False}

        def desenhar_moldura(_e=None):
            larg = moldura.winfo_width()
            if larg < 80:
                return
            moldura.delete("pilula")
            moldura.create_image(
                0, 0, anchor="nw", tags="pilula",
                image=_img_campo_nome(larg, foco_nome["ligado"]))
            moldura.coords(janela_entrada, 16, 19)
            moldura.itemconfigure(janela_entrada,
                                  width=larg - 32)
            moldura.tag_lower("pilula")

        moldura.bind("<Configure>", desenhar_moldura)
        entrada_nome.bind(
            "<FocusIn>",
            lambda _e: (foco_nome.update(ligado=True),
                        desenhar_moldura()))
        entrada_nome.bind(
            "<FocusOut>",
            lambda _e: (foco_nome.update(ligado=False),
                        desenhar_moldura()))
        moldura.bind("<Button-1>",
                     lambda _e: entrada_nome.focus_set())
    else:
        rotulo_sel = tk.Label(rodape, text="", font=f(12),
                              bg=FUNDO, fg=TEXTO2, cursor="arrow")
        rotulo_sel.pack(side="left", padx=20, pady=22)
    btn_principal = BotaoPilula(
        rodape, FUNDO, "Salvar" if salvar else "Abrir",
        lambda: confirmar(), cor=AZUL, fg="white")
    btn_principal.pack(side="right", padx=(6, 20), pady=13)
    BotaoPilula(rodape, FUNDO, "Cancelar", lambda: fechar(""),
                cor="#e9e9f0", fg=TEXTO).pack(
                    side="right", padx=6, pady=13)
    if not salvar:
        BotaoPilula(rodape, FUNDO, "Nova pasta", lambda: nova_pasta(),
                    cor="#e9e9f0", fg=TEXTO).pack(
                        side="left", padx=(20, 6), pady=13)
        rotulo_sel.pack_forget()
        rotulo_sel.pack(side="left", padx=10, pady=22)

    def fechar(valor):
        estado["resultado"] = valor
        try:
            d.grab_release()
        except Exception:
            pass
        d.destroy()

    def padroes():
        if not tipos:
            return None
        texto = tipos[estado["tipo"]][1]
        return [p.lower() for p in str(texto).split()]

    def aceita(nome):
        pats = padroes()
        if not pats or "*.*" in pats or "*" in pats:
            return True
        return any(fnmatch.fnmatch(nome.lower(), p)
                   for p in pats)

    def carregar():
        itens = []
        try:
            nomes = os.listdir(estado["pasta"])
        except Exception:
            nomes = []
        for nome in nomes:
            if nome.startswith("."):
                continue
            caminho = os.path.join(estado["pasta"], nome)
            eh_pasta = os.path.isdir(caminho)
            if not eh_pasta and not aceita(nome):
                continue
            try:
                st = os.stat(caminho)
                tam, quando = st.st_size, st.st_mtime
            except Exception:
                tam, quando = 0, 0
            itens.append({"nome": nome, "caminho": caminho,
                          "pasta": eh_pasta, "tam": tam,
                          "quando": quando})
        itens.sort(key=lambda i: (not i["pasta"],
                                  i["nome"].lower()))
        estado["itens"] = itens
        estado["sel"] = -1
        estado["topo"] = 0
        desenhar_tudo()

    def ir_para(caminho):
        if os.path.isdir(caminho):
            estado["pasta"] = caminho
            carregar()
            lista.focus_set()

    def nova_pasta():
        base = os.path.join(estado["pasta"], "Nova pasta")
        destino, n = base, 2
        while os.path.exists(destino):
            destino = f"{base} {n}"
            n += 1
        try:
            os.makedirs(destino)
        except Exception:
            return
        ir_para(destino)

    def desenhar_favoritos():
        for linha, nome, caminho in linhas_fav:
            larg = linha.winfo_width()
            if larg < 60:
                continue
            linha.delete("all")
            if os.path.abspath(caminho) == os.path.abspath(
                    estado["pasta"]):
                _rr(linha, 2, 2, larg - 2, 34, 10,
                    fill="#dcdce6", outline="")
            linha.create_image(
                16, 18, image=_icone_arquivo("pasta"))
            linha.create_text(42, 18, text=nome, anchor="w",
                              font=f(13), fill=TEXTO)

    def desenhar_barra():
        nome = os.path.basename(estado["pasta"].rstrip("/")) \
            or estado["pasta"]
        if os.path.abspath(estado["pasta"]) == os.path.abspath(casa):
            nome = "Início"
        rotulo_pasta.configure(text=nome)
        curto = estado["pasta"]
        if curto.startswith(casa):
            curto = "~" + curto[len(casa):]
        rotulo_caminho.configure(text=curto)
        voltar.delete("all")
        pode = os.path.dirname(estado["pasta"]) != estado["pasta"]
        _rr(voltar, 1, 1, 33, 33, 16,
            fill="#e9e9f0" if pode else "#f0f0f4", outline="")
        cor = TEXTO if pode else TEXTO3
        voltar.create_line(20, 10, 13, 17, 20, 24, fill=cor,
                           width=2, capstyle="round",
                           joinstyle="round")
        if len(tipos) > 1:
            rotulo = tipos[estado["tipo"]][0]
            fonte = tkfont.Font(font=f(12))
            larg = fonte.measure(rotulo) + 44
            chip_tipo.configure(width=larg)
            chip_tipo.delete("all")
            _rr(chip_tipo, 1, 1, larg - 1, 29, 14,
                fill="#e9e9f0", outline="")
            chip_tipo.create_text(14, 15, text=rotulo,
                                  anchor="w", font=f(12),
                                  fill=TEXTO)
            chip_tipo.create_line(larg - 20, 12, larg - 15, 17,
                                  larg - 10, 12, fill=TEXTO2,
                                  width=2, capstyle="round",
                                  joinstyle="round")

    def desenhar_lista():
        larg, alt = lista.winfo_width(), lista.winfo_height()
        if larg < 120 or alt < 80:
            return
        lista.delete("all")
        # cartão branco arredondado sobre o fundo
        _rr(lista, 0, 0, larg - 1, alt - 1, 14, fill=CARTAO,
            outline=BORDA)
        lista.create_text(18, 20, text="Nome", anchor="w",
                          font=f(11, "bold"), fill=TEXTO3)
        lista.create_text(larg - 190, 20, text="Tamanho",
                          anchor="e", font=f(11, "bold"),
                          fill=TEXTO3)
        lista.create_text(larg - 24, 20, text="Data",
                          anchor="e", font=f(11, "bold"),
                          fill=TEXTO3)
        lista.create_line(18, 34, larg - 18, 34, fill="#ececf1")
        visiveis = max(1, (alt - 42) // ALT_LINHA)
        itens = estado["itens"]
        estado["topo"] = max(
            0, min(estado["topo"],
                   max(0, len(itens) - visiveis)))
        if not itens:
            lista.create_image(larg // 2, alt // 2 - 34,
                               image=_icone_arquivo("pasta"))
            lista.create_text(
                larg // 2, alt // 2 + 8,
                text=("Nenhum arquivo deste tipo aqui"
                      if tipos else "Nenhum arquivo aqui"),
                font=f(14, "bold"), fill=TEXTO)
            lista.create_text(
                larg // 2, alt // 2 + 32,
                text="Escolha outra pasta na lateral.",
                font=f(12), fill=TEXTO2)
            return
        fonte_nome = tkfont.Font(font=f(13))
        for pos in range(visiveis):
            i = estado["topo"] + pos
            if i >= len(itens):
                break
            item = itens[i]
            y = 42 + pos * ALT_LINHA
            if i == estado["sel"]:
                _rr(lista, 8, y + 3, larg - 8, y + ALT_LINHA - 3,
                    10, fill=AZUL, outline="")
            elif i == estado["hover"]:
                _rr(lista, 8, y + 3, larg - 8, y + ALT_LINHA - 3,
                    10, fill="#f0f0f6", outline="")
            ext = os.path.splitext(item["nome"])[1].lower()
            lista.create_image(
                34, y + ALT_LINHA // 2,
                image=_icone_arquivo(
                    "pasta" if item["pasta"] else "arquivo", ext))
            nome = item["nome"]
            maximo = larg - 300
            while nome and fonte_nome.measure(nome) > maximo:
                nome = nome[:-2]
            if nome != item["nome"]:
                nome = nome.rstrip() + "…"
            sel = i == estado["sel"]
            lista.create_text(
                62, y + ALT_LINHA // 2, text=nome, anchor="w",
                font=f(13), fill="white" if sel else TEXTO)
            if item["pasta"]:
                lista.create_text(
                    larg - 24, y + ALT_LINHA // 2, text="›",
                    anchor="e", font=f(16),
                    fill="white" if sel else TEXTO3)
            else:
                lista.create_text(
                    larg - 190, y + ALT_LINHA // 2,
                    text=_tamanho_arquivo(item["tam"]),
                    anchor="e", font=f(12),
                    fill="white" if sel else TEXTO2)
                data = datetime.datetime.fromtimestamp(
                    item["quando"]).strftime("%d/%m/%Y") \
                    if item["quando"] else ""
                lista.create_text(
                    larg - 24, y + ALT_LINHA // 2, text=data,
                    anchor="e", font=f(12),
                    fill="white" if sel else TEXTO2)
            if pos and i != estado["sel"] \
                    and i - 1 != estado["sel"]:
                lista.create_line(62, y, larg - 18, y,
                                  fill="#f2f2f6")
        if len(itens) > visiveis:
            trilho = alt - 56
            tam_thumb = max(36, trilho * visiveis // len(itens))
            y_thumb = 42 + (trilho - tam_thumb) * estado["topo"] \
                // max(1, len(itens) - visiveis)
            _rr(lista, larg - 9, y_thumb, larg - 4,
                y_thumb + tam_thumb, 3, fill="#c7c7cc",
                outline="")

    def desenhar_rodape():
        if not salvar:
            sel = estado["sel"]
            if 0 <= sel < len(estado["itens"]):
                rotulo_sel.configure(
                    text=estado["itens"][sel]["nome"])
            elif tipos:
                rotulo_sel.configure(
                    text=tipos[estado["tipo"]][0])
            else:
                rotulo_sel.configure(text="")
            ativo = sel >= 0
            btn_principal.cor = AZUL if ativo else "#c7c7cc"
            btn_principal._desenhar()

    def desenhar_tudo():
        desenhar_favoritos()
        desenhar_barra()
        desenhar_lista()
        desenhar_rodape()

    def linha_do_clique(e):
        if e.y < 42:
            return -1
        i = estado["topo"] + (e.y - 42) // ALT_LINHA
        return i if 0 <= i < len(estado["itens"]) else -1

    def selecionar(i):
        estado["sel"] = i
        if i >= 0 and not estado["itens"][i]["pasta"] \
                and entrada_nome is not None:
            entrada_nome.delete(0, "end")
            entrada_nome.insert(0, estado["itens"][i]["nome"])
        desenhar_lista()
        desenhar_rodape()

    def confirmar():
        sel = estado["sel"]
        if salvar:
            nome = os.path.basename(
                (entrada_nome.get() or "").strip())
            if not nome:
                entrada_nome.focus_set()
                return
            if defaultextension and "." not in nome:
                nome += defaultextension
            destino = os.path.join(estado["pasta"], nome)
            if os.path.isdir(destino):
                ir_para(destino)
                return
            if os.path.exists(destino):
                pasta_nome = os.path.basename(
                    estado["pasta"].rstrip("/")) or estado["pasta"]
                escolha = dialogo(
                    d, "Substituir arquivo?",
                    f"Já existe um arquivo chamado “{nome}” "
                    f"em {pasta_nome}. Substituir apaga o "
                    "arquivo antigo.",
                    botoes=("Cancelar", "Substituir"))
                if escolha != "Substituir":
                    try:
                        d.grab_set()
                    except Exception:
                        pass
                    return
            fechar(destino)
            return
        if not (0 <= sel < len(estado["itens"])):
            return
        item = estado["itens"][sel]
        if item["pasta"]:
            ir_para(item["caminho"])
        else:
            fechar(item["caminho"])

    def clique(e):
        lista.focus_set()
        i = linha_do_clique(e)
        if i >= 0:
            selecionar(i)

    def clique_duplo(e):
        i = linha_do_clique(e)
        if i < 0:
            return
        selecionar(i)
        item = estado["itens"][i]
        if item["pasta"]:
            ir_para(item["caminho"])
        else:
            confirmar()

    def mover(e):
        i = linha_do_clique(e)
        if i != estado["hover"]:
            estado["hover"] = i
            lista.configure(
                cursor="hand2" if i >= 0 else "arrow")
            desenhar_lista()

    def rolar(e, passo):
        estado["topo"] += passo
        desenhar_lista()

    def seta(e, passo):
        if not estado["itens"]:
            return "break"
        i = estado["sel"] + passo
        i = max(0, min(len(estado["itens"]) - 1, i))
        visiveis = max(1, (lista.winfo_height() - 42)
                       // ALT_LINHA)
        if i < estado["topo"]:
            estado["topo"] = i
        elif i >= estado["topo"] + visiveis:
            estado["topo"] = i - visiveis + 1
        selecionar(i)
        return "break"

    lista.bind("<Button-1>", clique)
    lista.bind("<Double-Button-1>", clique_duplo)
    lista.bind("<Motion>", mover)
    lista.bind("<Leave>", lambda _e: (estado.update(hover=-1),
                                      desenhar_lista()))
    lista.bind("<Button-4>", lambda e: rolar(e, -3))
    lista.bind("<Button-5>", lambda e: rolar(e, 3))
    lista.bind("<Configure>", lambda _e: desenhar_lista())
    lateral.bind("<Configure>",
                 lambda _e: desenhar_favoritos())
    voltar.bind("<Button-1>", lambda _e: ir_para(
        os.path.dirname(estado["pasta"])))

    def trocar_tipo(_e=None):
        if len(tipos) < 2:
            return
        itens_menu = []
        for i, (rotulo, _padrao) in enumerate(tipos):
            itens_menu.append((
                ("✓ " if i == estado["tipo"] else "   ") + rotulo,
                (lambda i=i: (estado.update(tipo=i),
                              carregar()))))
        menu_contexto(d, itens_menu)

    chip_tipo.bind("<Button-1>", trocar_tipo)
    d.bind("<Escape>", lambda _e: fechar(""))
    d.bind("<Alt-Up>", lambda _e: ir_para(
        os.path.dirname(estado["pasta"])))
    lista.bind("<Up>", lambda e: seta(e, -1))
    lista.bind("<Down>", lambda e: seta(e, 1))
    lista.bind("<Return>", lambda _e: confirmar())
    if entrada_nome is not None:
        entrada_nome.bind("<Return>", lambda _e: confirmar())
        entrada_nome.bind("<Escape>", lambda _e: fechar(""))

    # centrada na janela que chamou, sem sair da tela
    try:
        x = pai.winfo_rootx() + (pai.winfo_width() - LARG) // 2
        y = pai.winfo_rooty() + (pai.winfo_height() - ALT) // 2
    except Exception:
        x = (d.winfo_screenwidth() - LARG) // 2
        y = (d.winfo_screenheight() - ALT) // 2
    x = max(16, min(x, d.winfo_screenwidth() - LARG - 16))
    y = max(TOPO_JANELA,
            min(y, d.winfo_screenheight() - ALT - 20))
    d.geometry(f"{LARG}x{ALT}+{x}+{y}")
    flutuar_arredondado(d, raio=RAIO_DIALOGO, posicao="manter",
                        w=LARG, h=ALT)
    carregar()
    d.update_idletasks()
    desenhar_tudo()
    try:
        d.lift()
        d.focus_force()
    except Exception:
        pass
    if entrada_nome is not None:
        def focar_nome():
            try:
                entrada_nome.focus_set()
                nome = entrada_nome.get()
                fim = nome.rfind(".")
                entrada_nome.selection_range(
                    0, fim if fim > 0 else len(nome))
                entrada_nome.icursor(fim if fim > 0
                                     else len(nome))
            except Exception:
                pass
        d.after(80, focar_nome)
    else:
        d.after(80, lambda: lista.focus_set())
    pai.wait_window(d)
    return estado["resultado"]


_CACHE_CAMPO_NOME = {}


def _img_campo_nome(larg, focado):
    """Pílula branca do campo de nome, anel azul com foco."""
    chave = (larg, focado)
    if chave in _CACHE_CAMPO_NOME:
        return _CACHE_CAMPO_NOME[chave]
    from PIL import Image, ImageDraw, ImageTk
    E = 3
    alt = 38
    im = Image.new("RGBA", (larg * E, alt * E), (0, 0, 0, 0))
    fundo = tuple(int(FUNDO[i:i + 2], 16) for i in (1, 3, 5))
    im.paste(fundo + (255,), (0, 0, larg * E, alt * E))
    d = ImageDraw.Draw(im, "RGBA")
    if focado:
        d.rounded_rectangle((0, 0, larg * E - 1, alt * E - 1),
                            radius=19 * E,
                            outline=(0, 113, 227, 90), width=5 * E)
    d.rounded_rectangle((2 * E, 2 * E, (larg - 2) * E - 1,
                         (alt - 2) * E - 1),
                        radius=17 * E, fill=(255, 255, 255, 255),
                        outline=(0, 113, 227, 255) if focado
                        else (208, 208, 218, 255), width=E)
    foto = ImageTk.PhotoImage(im.resize((larg, alt),
                                        Image.LANCZOS))
    _CACHE_CAMPO_NOME[chave] = foto
    return foto


def abrir_arquivo(parent=None, **kw):
    """Mesma chamada do filedialog.askopenfilename."""
    kw["titulo"] = kw.pop("title", "Escolher arquivo")
    return escolher_arquivo(parent, salvar=False, **kw)


def salvar_arquivo(parent=None, **kw):
    """Mesma chamada do filedialog.asksaveasfilename."""
    kw["titulo"] = kw.pop("title", "Salvar arquivo")
    return escolher_arquivo(parent, salvar=True, **kw)


# ----------------------------------------------------------------
# Menu Liquid Glass (2026-12-25, polimento visual pedido pelo
# Gustavo: "botões e menus Liquid Glass"). Antes todo menu era o
# tk.Menu cru: caixa branca quadrada, hover azul colado nas
# bordas, separador de ponta a ponta — cara de Linux no meio do
# sistema MacBook. Agora o menu e um cartao de vidro desenhado
# em PIL 3x (igual Ilha/Dock): cantos recortados de verdade
# (XShape), gradiente fosco, fio de luz no topo, sombra suave em
# camadas, item aceso em pilula recuada com a cor de destaque do
# app, atalho a direita em cinza com simbolos (Ctrl vira ^),
# separador recuado, submenu com setinha abrindo pro lado.
# API compativel com o tk.Menu que o sistema usava:
# add_command/add_separator/add_cascade/tk_popup/grab_release/
# winfo_reqheight/update_idletasks. tema_tk instala como tk.Menu
# do processo, entao todo menu de botao direito nasce de vidro
# sem mudar comando nenhum. Leve: so desenha quando abre/hover.
_MENUS_ABERTOS = []
_FONTES_MENU = {}


def _fonte_menu(peso, px):
    chave = (peso, px)
    if chave not in _FONTES_MENU:
        from PIL import ImageFont
        fonte = None
        for fp in ("/usr/share/fonts/truetype/noto/NotoSans-"
                   + peso + ".ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            try:
                fonte = ImageFont.truetype(fp, px)
                break
            except Exception:
                pass
        _FONTES_MENU[chave] = fonte
    return _FONTES_MENU[chave]


def _rgb_menu(cor, padrao=(0, 113, 227)):
    try:
        cor = {"white": "#ffffff", "black": "#000000"}.get(cor, cor)
        return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))
    except Exception:
        return padrao


def _atalho_bonito(texto):
    # Os simbolos do Mac (^, seta, option) nao existem na Noto
    # Sans e viram caixinha na foto; o atalho vai escrito mesmo,
    # em cinza a direita igual ao menu do MacBook.
    return str(texto or "").strip()


_tela_x11 = {}


def tamanho_tela_atual():
    """(largura, altura) REAIS da tela agora, ou None.

    winfo_screenwidth() do Tk guarda a resolucao do login e nunca
    atualiza (medido 2026-12-26: tela virando 1280x720 no meio, o
    Tk seguiu dizendo 1920x1200). No PC real isso e a TV ligando
    depois do boot ou a resolucao corrigida no Mint: Dock, barra,
    Ilha e Tela de Inicio ficavam presos no tamanho antigo (Dock
    no meio da tela ou fora dela, resto preto). XGetGeometry na
    janela raiz pergunta ao servidor X na hora."""
    try:
        import ctypes
        if "disp" not in _tela_x11:
            x11 = ctypes.CDLL("libX11.so.6")
            x11.XOpenDisplay.restype = ctypes.c_void_p
            x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            disp = x11.XOpenDisplay(None)
            if not disp:
                return None
            _tela_x11["x11"] = x11
            _tela_x11["disp"] = disp
            _tela_x11["raiz"] = x11.XDefaultRootWindow(disp)
        x11 = _tela_x11["x11"]
        raiz_ret = ctypes.c_ulong()
        x = ctypes.c_int(); y = ctypes.c_int()
        w = ctypes.c_uint(); h = ctypes.c_uint()
        borda = ctypes.c_uint(); prof = ctypes.c_uint()
        ok = x11.XGetGeometry(
            _tela_x11["disp"], ctypes.c_ulong(_tela_x11["raiz"]),
            ctypes.byref(raiz_ret), ctypes.byref(x), ctypes.byref(y),
            ctypes.byref(w), ctypes.byref(h), ctypes.byref(borda),
            ctypes.byref(prof))
        if not ok or w.value < 320 or h.value < 240:
            return None
        return int(w.value), int(h.value)
    except Exception:
        return None


def vigiar_resolucao(janela, largura0, altura0, pode_reiniciar=None,
                     ao_reiniciar=None):
    """Superficie sempre aberta acompanha a resolucao da TV/tela.

    A geometria (posicao da Dock, largura da barra, centro da
    Ilha, fundo da Tela de Inicio) e calculada uma vez, na
    abertura, com a resolucao daquele momento. Se a resolucao
    mudar depois (TV ligou, Mint corrigiu, cabo trocou), o unico
    jeito limpo e a superficie nascer de novo ja no tamanho novo
    — mesmo padrao da Dock quando o interruptor da Biblioteca
    muda. Confirma o tamanho novo em duas olhadas seguidas pra
    nao reiniciar no meio da troca de modo da TV."""
    import sys
    estado = {"visto": None}

    def olhar():
        try:
            atual = tamanho_tela_atual()
            if atual and atual != (largura0, altura0):
                if estado["visto"] == atual:
                    if pode_reiniciar is None or pode_reiniciar():
                        if ao_reiniciar:
                            ao_reiniciar()
                        os.execv(sys.executable,
                                 [sys.executable,
                                  os.path.abspath(sys.argv[0])]
                                 + sys.argv[1:])
                else:
                    estado["visto"] = atual
            else:
                estado["visto"] = None
        except Exception:
            pass
        try:
            janela.after(1500, olhar)
        except Exception:
            pass

    try:
        janela.after(1500, olhar)
    except Exception:
        pass


def _tem_compositor():
    """True se ha compositor X (sombra/alpha de verdade). Sem
    ele (Xvfb, UTM sem composicao) janela com alpha vira laje
    opaca escura atras do menu — foto de 2026-12-25."""
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6")
        VP, UL = ctypes.c_void_p, ctypes.c_ulong
        x11.XOpenDisplay.restype = VP
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XInternAtom.restype = UL
        x11.XInternAtom.argtypes = [VP, ctypes.c_char_p, ctypes.c_int]
        x11.XGetSelectionOwner.restype = UL
        x11.XGetSelectionOwner.argtypes = [VP, UL]
        disp = x11.XOpenDisplay(None)
        if not disp:
            return False
        tela = x11.XDefaultScreen(disp)
        atomo = x11.XInternAtom(
            disp, f"_NET_WM_CM_S{tela}".encode(), False)
        dono = x11.XGetSelectionOwner(disp, atomo)
        x11.XCloseDisplay(disp)
        return bool(dono)
    except Exception:
        return False


def _compositor_confiavel():
    """Alpha de verdade, nao so compositor declarado.

    Correcao 2026-12-26 (PC real, Intel G33/G31 + xfwm4): o xfwm
    anuncia _NET_WM_CM_S0, mas o alpha das camadas de sombra nao
    compunha e virava laje azul-marinho solida cobrindo a janela
    (Configuracao Inicial/Configurar Muse presos). Com xfwm4 (ou
    sem compositor) a sombra cai pro contorno de 1px, que nunca
    vira laje. COMPUTADOR_RETRO_SOMBRA_ALPHA=1 forca o alpha;
    =0 forca o contorno.
    """
    forca = os.environ.get("COMPUTADOR_RETRO_SOMBRA_ALPHA", "")
    if forca == "1":
        return True
    if forca == "0":
        return False
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6")
        VP, UL = ctypes.c_void_p, ctypes.c_ulong
        x11.XOpenDisplay.restype = VP
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XInternAtom.restype = UL
        x11.XInternAtom.argtypes = [VP, ctypes.c_char_p, ctypes.c_int]
        x11.XGetSelectionOwner.restype = UL
        x11.XGetSelectionOwner.argtypes = [VP, UL]
        x11.XGetClassHint.argtypes = [VP, UL, VP]
        disp = x11.XOpenDisplay(None)
        if not disp:
            return False
        tela = x11.XDefaultScreen(disp)
        atomo = x11.XInternAtom(
            disp, f"_NET_WM_CM_S{tela}".encode(), False)
        dono = x11.XGetSelectionOwner(disp, atomo)
        if not dono:
            x11.XCloseDisplay(disp)
            return False
        # classe do dono do compositor: xfwm4 nao e confiavel
        # pra alpha em hardware antigo (GMA)
        class _Hint(ctypes.Structure):
            _fields_ = [("res_name", VP), ("res_class", VP)]
        dica = _Hint()
        classe = ""
        if x11.XGetClassHint(disp, dono, ctypes.byref(dica)):
            for ptr in (dica.res_class, dica.res_name):
                if ptr:
                    classe += ctypes.cast(
                        ptr, ctypes.c_char_p).value.decode(
                        "utf-8", "replace").lower()
                    x11.XFree(ptr)
        x11.XCloseDisplay(disp)
        return "xfwm" not in classe
    except Exception:
        return False


_CORES_DESTAQUE_MENU = {
    "azul": "#0a84ff", "roxo": "#bf5af2", "rosa": "#ff375f",
    "vermelho": "#ff453a", "laranja": "#ff9f0a",
    "amarelo": "#ffd60a", "verde": "#30d158",
    "grafite": "#8e8e93"}


class MenuVidro:
    """Menu de vidro arredondado estilo macOS, API do tk.Menu."""

    ALT_ITEM = 29
    ALT_SEP = 11
    RESPIRO = 6
    RAIO = 16

    def __init__(self, pai, **estilo):
        self._pai_menu = pai if isinstance(pai, MenuVidro) else None
        if self._pai_menu is not None:
            self._raiz = self._pai_menu._raiz
        else:
            try:
                self._raiz = pai.winfo_toplevel()
            except Exception:
                self._raiz = pai
        bg = estilo.get("bg") or estilo.get("background") or "#fbfbfd"
        r, g, b = _rgb_menu(bg, (251, 251, 253))
        self._escuro = (0.299 * r + 0.587 * g + 0.114 * b) < 110
        # Destaque = cor escolhida em Ajustes > Aparencia, igual
        # ao macOS; o activebackground do app (vermelho no
        # Calendario, laranja no Relogio) fazia item comum
        # parecer destrutivo.
        cfg = ler_config_sistema()
        self._destaque = _rgb_menu(_CORES_DESTAQUE_MENU.get(
            cfg.get("cor_destaque", "azul"), "#0a84ff"))
        self._itens = []
        self._janela = None
        self._canvas = None
        self._sombras = []
        self._filho = None
        self._aceso = -1
        self._timer_sub = None
        self._geo = (0, 0, 0, 0)

    # --- montagem (mesma API do tk.Menu) ---
    def add_command(self, label="", command=None, state="normal",
                    accelerator="", foreground=None, font=None,
                    **_resto):
        negrito = bool(font) and "bold" in str(font)
        rotulo = str(label).strip()
        marcado = rotulo.startswith("\u2713")
        if marcado:
            rotulo = rotulo[1:].strip()
        self._itens.append({
            "tipo": "item", "marcado": marcado,
            "rotulo": rotulo.replace("...", "\u2026"),
            "comando": command, "ligado": state != "disabled",
            "atalho": _atalho_bonito(accelerator),
            "cor": _rgb_menu(foreground, None) if foreground
            else None, "negrito": negrito})

    def add_separator(self, **_resto):
        self._itens.append({"tipo": "sep"})

    def add_cascade(self, label="", menu=None, **_resto):
        if isinstance(menu, MenuVidro):
            menu._pai_menu = self
        self._itens.append({
            "tipo": "item", "marcado": False,
            "rotulo": str(label).strip().replace("...", "\u2026"),
            "comando": None, "ligado": True, "atalho": "",
            "cor": None, "negrito": False, "sub": menu})

    def grab_release(self):
        pass  # padrao antigo try/finally: nao fecha o menu

    def update_idletasks(self):
        pass

    def _medir(self):
        fonte = _fonte_menu("Regular", 13 * 3)
        fonte_b = _fonte_menu("SemiBold", 13 * 3)
        fonte_a = _fonte_menu("Regular", 12 * 3)
        larg = 230
        recuo = 20 if any(it.get("marcado")
                          for it in self._itens) else 0
        for it in self._itens:
            if it["tipo"] != "item":
                continue
            fnt = fonte_b if it["negrito"] else fonte
            w = 14 + recuo + 16
            if fnt is not None:
                w += fnt.getlength(it["rotulo"]) / 3
            if it["atalho"] and fonte_a is not None:
                w += 26 + fonte_a.getlength(it["atalho"]) / 3
            if it.get("sub") is not None:
                w += 22
            larg = max(larg, int(w) + 2)
        larg = min(larg, 470)
        alt = self.RESPIRO * 2 + sum(
            self.ALT_ITEM if it["tipo"] == "item" else self.ALT_SEP
            for it in self._itens)
        return larg, alt

    def winfo_reqwidth(self):
        return self._medir()[0]

    def winfo_reqheight(self):
        return self._medir()[1]

    # --- desenho ---
    def _desenhar(self):
        from PIL import Image, ImageDraw, ImageTk
        w, h = self._geo[2], self._geo[3]
        E = 3
        im = Image.new("RGBA", (w * E, h * E), (0, 0, 0, 0))
        if self._escuro:
            topo, base = (48, 48, 52), (36, 36, 40)
            borda = (255, 255, 255, 42)
            cor_texto = (245, 245, 247)
            cor_atalho = (152, 152, 157)
            cor_apagado = (110, 110, 115)
            cor_sep = (255, 255, 255, 34)
        else:
            topo, base = (253, 253, 254), (243, 243, 248)
            borda = (0, 0, 0, 30)
            cor_texto = (29, 29, 31)
            cor_atalho = (142, 142, 147)
            cor_apagado = (174, 174, 178)
            cor_sep = (0, 0, 0, 26)
        masc = Image.new("L", im.size, 0)
        ImageDraw.Draw(masc).rounded_rectangle(
            [0, 0, w * E - 1, h * E - 1], radius=self.RAIO * E,
            fill=255)
        grad = Image.new("RGB", im.size)
        gd = ImageDraw.Draw(grad)
        for y in range(h * E):
            t = y / max(1, h * E - 1)
            gd.line([(0, y), (w * E, y)], fill=tuple(
                round(topo[i] + (base[i] - topo[i]) * t)
                for i in range(3)))
        im.paste(grad, (0, 0), masc)
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle(
            [0, 0, w * E - 1, h * E - 1], radius=self.RAIO * E,
            outline=borda, width=E)
        # fio de luz no topo, recuado dos cantos
        d.line([((self.RAIO + 6) * E, E),
                ((w - self.RAIO - 6) * E, E)],
               fill=(255, 255, 255, 90 if self._escuro else 160),
               width=E)
        fonte = _fonte_menu("Regular", 13 * E)
        fonte_b = _fonte_menu("SemiBold", 13 * E)
        fonte_a = _fonte_menu("Regular", 12 * E)
        y = self.RESPIRO
        for i, it in enumerate(self._itens):
            if it["tipo"] == "sep":
                ym = (y + self.ALT_SEP / 2) * E
                d.line([(14 * E, ym), ((w - 14) * E, ym)],
                       fill=cor_sep, width=E)
                y += self.ALT_SEP
                continue
            aceso = i == self._aceso and it["ligado"]
            if aceso:
                d.rounded_rectangle(
                    [5 * E, y * E, (w - 5) * E - 1,
                     (y + self.ALT_ITEM) * E - 1],
                    radius=8 * E, fill=self._destaque + (255,))
            r_d, g_d, b_d = self._destaque
            texto_aceso = (29, 29, 31) if (
                0.299 * r_d + 0.587 * g_d + 0.114 * b_d) > 165 \
                else (255, 255, 255)
            cor = texto_aceso if aceso else \
                (it["cor"] or cor_texto) if it["ligado"] \
                else cor_apagado
            fnt = fonte_b if it["negrito"] else fonte
            # Recuo unico quando algum item tem marca: todos os
            # rotulos alinham, e a marca e desenhada (o glifo
            # de fonte virava caixinha).
            recuo = 20 if any(i2.get("marcado")
                              for i2 in self._itens) else 0
            if it.get("marcado"):
                cy_m = y + self.ALT_ITEM / 2
                d.line([(15 * E, cy_m * E),
                        (18.5 * E, (cy_m + 3.5) * E),
                        (25 * E, (cy_m - 4.5) * E)],
                       fill=cor, width=round(1.9 * E),
                       joint="curve")
                for px_m, py_m in ((15, cy_m), (25, cy_m - 4.5)):
                    d.ellipse([(px_m - 0.95) * E,
                               (py_m - 0.95) * E,
                               (px_m + 0.95) * E,
                               (py_m + 0.95) * E], fill=cor)
            if fnt is not None:
                caixa = d.textbbox((0, 0), it["rotulo"], font=fnt)
                d.text(((14 + recuo) * E - caixa[0],
                        (y + self.ALT_ITEM / 2) * E
                        - (caixa[3] - caixa[1]) / 2 - caixa[1]),
                       it["rotulo"], font=fnt, fill=cor)
            if it["atalho"] and fonte_a is not None:
                caixa = d.textbbox((0, 0), it["atalho"],
                                   font=fonte_a)
                cor_a = texto_aceso + (200,) if aceso else cor_atalho
                d.text(((w - 14) * E - (caixa[2] - caixa[0])
                        - caixa[0],
                        (y + self.ALT_ITEM / 2) * E
                        - (caixa[3] - caixa[1]) / 2 - caixa[1]),
                       it["atalho"], font=fonte_a, fill=cor_a)
            if it.get("sub") is not None:
                cx, cy = w - 16, y + self.ALT_ITEM / 2
                d.line([((cx - 3) * E, (cy - 5) * E),
                        ((cx + 2) * E, cy * E),
                        ((cx - 3) * E, (cy + 5) * E)],
                       fill=cor, width=round(1.8 * E),
                       joint="curve")
            y += self.ALT_ITEM
        foto = ImageTk.PhotoImage(
            im.resize((w, h), Image.LANCZOS))
        self._foto = foto
        if self._canvas is not None:
            self._canvas.delete("all")
            self._canvas.create_image(0, 0, anchor="nw", image=foto)

    # --- abrir/fechar ---
    def _fechar_filho(self):
        if self._timer_sub is not None:
            try:
                self._raiz.after_cancel(self._timer_sub)
            except Exception:
                pass
            self._timer_sub = None
        if self._filho is not None:
            self._filho._fechar()
            self._filho = None

    def _fechar(self):
        self._fechar_filho()
        for jan in self._sombras + [self._janela]:
            if jan is not None:
                try:
                    jan.destroy()
                except Exception:
                    pass
        self._sombras = []
        self._janela = None
        self._canvas = None
        self._aceso = -1
        if self in _MENUS_ABERTOS:
            _MENUS_ABERTOS.remove(self)

    def _fechar_tudo(self):
        topo = self
        while topo._pai_menu is not None:
            topo = topo._pai_menu
        topo._fechar()

    def destroy(self):
        self._fechar()

    def tk_popup(self, x, y, **_resto):
        self._abrir(int(x), int(y))

    post = tk_popup

    def unpost(self):
        self._fechar()

    def _abrir(self, x, y):
        if self._janela is not None:
            self._fechar()
        if self._pai_menu is None:
            for outro in list(_MENUS_ABERTOS):
                outro._fechar()
            _MENUS_ABERTOS.append(self)
        w, h = self._medir()
        tela_w = self._raiz.winfo_screenwidth()
        tela_h = self._raiz.winfo_screenheight()
        x = max(6, min(x, tela_w - w - 6))
        y = max(6, min(y, tela_h - h - 6))
        self._geo = (x, y, w, h)
        fundo = "#26262a" if self._escuro else "#f4f4f8"
        # sombra suave em duas camadas atras do cartao, so com
        # compositor: sem ele o alpha e ignorado e a sombra
        # vira uma laje escura quadrada (foto 2026-12-25)
        com_comp = _tem_compositor()
        self._sombras = []
        for exp, alfa, dy in (((7, 0.07, 9), (3, 0.11, 5))
                              if com_comp else ()):
            s = tk.Toplevel(self._raiz)
            s.withdraw()
            s.overrideredirect(True)
            s.attributes("-topmost", True)
            s.configure(bg="#0b1526")
            try:
                s.attributes("-alpha", alfa)
            except Exception:
                pass
            s.geometry(f"{w + exp * 2}x{h + exp * 2}"
                       f"+{x - exp}+{y - exp + dy}")
            s.update_idletasks()
            aplicar_cantos_arredondados(
                s, w + exp * 2, h + exp * 2, self.RAIO + exp)
            s.deiconify()
            self._sombras.append(s)
        jan = tk.Toplevel(self._raiz)
        jan.withdraw()
        jan.overrideredirect(True)
        jan.attributes("-topmost", True)
        jan.configure(bg=fundo, cursor="arrow")
        if com_comp:
            try:
                jan.attributes("-alpha", 0.985)
            except Exception:
                pass
        jan.geometry(f"{w}x{h}+{x}+{y}")
        self._janela = jan
        self._canvas = tk.Canvas(jan, width=w, height=h, bg=fundo,
                                 highlightthickness=0, bd=0,
                                 cursor="arrow")
        self._canvas.pack(fill="both", expand=True)
        jan.update_idletasks()
        aplicar_cantos_arredondados(jan, w, h, self.RAIO)
        self._desenhar()
        jan.deiconify()
        jan.lift()
        try:
            jan.grab_set()
            jan.focus_force()
        except Exception:
            pass
        jan.bind("<Motion>", self._mover)
        jan.bind("<ButtonPress-1>", self._clicar)
        jan.bind("<ButtonPress-3>", self._clicar)
        jan.bind("<Key>", self._tecla)
        jan.bind("<Leave>", self._sair)

    def _item_em(self, ey):
        y = self.RESPIRO
        for i, it in enumerate(self._itens):
            alt = self.ALT_ITEM if it["tipo"] == "item" \
                else self.ALT_SEP
            if y <= ey < y + alt:
                return i if it["tipo"] == "item" else -1
            y += alt
        return -1

    def _y_do_item(self, indice):
        y = self.RESPIRO
        for i, it in enumerate(self._itens):
            if i == indice:
                return y
            y += self.ALT_ITEM if it["tipo"] == "item" \
                else self.ALT_SEP
        return y

    def _acender(self, indice):
        if indice == self._aceso:
            return
        self._aceso = indice
        if self._janela is not None:
            self._desenhar()
        if self._timer_sub is not None:
            try:
                self._raiz.after_cancel(self._timer_sub)
            except Exception:
                pass
            self._timer_sub = None
        it = self._itens[indice] if 0 <= indice < len(self._itens) \
            else None
        if it is not None and it.get("sub") is not None:
            def abrir_sub(it=it, indice=indice):
                self._timer_sub = None
                if self._janela is None or self._aceso != indice:
                    return
                sub = it["sub"]
                x, y, w, _h = self._geo
                sx = x + w - 4
                if sx + sub.winfo_reqwidth() > \
                        self._raiz.winfo_screenwidth() - 6:
                    sx = x - sub.winfo_reqwidth() + 4
                self._filho = sub
                sub._abrir(sx, y + self._y_do_item(indice)
                           - self.RESPIRO)
            self._timer_sub = self._raiz.after(170, abrir_sub)
        elif self._filho is not None:
            self._fechar_filho()

    def _mover(self, e):
        if not (0 <= e.x < self._geo[2]
                and 0 <= e.y < self._geo[3]):
            return
        i = self._item_em(e.y)
        if i >= 0 and self._itens[i]["ligado"]:
            self._acender(i)
        elif i < 0:
            self._acender(-1)

    def _sair(self, _e=None):
        # so apaga o aceso se o mouse nao foi pro submenu
        if self._filho is None:
            self._acender(-1)

    def _ativar(self, indice):
        it = self._itens[indice]
        if not it["ligado"]:
            return
        if it.get("sub") is not None:
            self._acender(indice)
            if self._timer_sub is not None:
                try:
                    self._raiz.after_cancel(self._timer_sub)
                except Exception:
                    pass
                self._timer_sub = None
                x, y, w, _h = self._geo
                sub = it["sub"]
                sx = x + w - 4
                if sx + sub.winfo_reqwidth() > \
                        self._raiz.winfo_screenwidth() - 6:
                    sx = x - sub.winfo_reqwidth() + 4
                self._filho = sub
                sub._abrir(sx, y + self._y_do_item(indice)
                           - self.RESPIRO)
            return
        comando = it["comando"]
        self._fechar_tudo()
        if comando is not None:
            comando()

    def _clicar(self, e):
        if not (0 <= e.x < self._geo[2]
                and 0 <= e.y < self._geo[3]):
            self._fechar_tudo()  # clique fora fecha, igual macOS
            return "break"
        i = self._item_em(e.y)
        if i >= 0:
            self._ativar(i)
        return "break"

    def _tecla(self, e):
        if e.keysym == "Escape":
            self._fechar_tudo()
        elif e.keysym in ("Down", "Up"):
            passo = 1 if e.keysym == "Down" else -1
            i = self._aceso
            for _ in range(len(self._itens)):
                i = (i + passo) % len(self._itens)
                if self._itens[i]["tipo"] == "item" \
                        and self._itens[i]["ligado"]:
                    break
            self._acender(i)
        elif e.keysym in ("Return", "space"):
            if 0 <= self._aceso < len(self._itens):
                self._ativar(self._aceso)
        elif e.keysym == "Right":
            if 0 <= self._aceso < len(self._itens):
                self._ativar(self._aceso)
        elif e.keysym == "Left":
            if self._pai_menu is not None:
                pai = self._pai_menu
                self._fechar()
                pai._filho = None
                try:
                    pai._janela.grab_set()
                    pai._janela.focus_force()
                except Exception:
                    pass
        return "break"


def menu_contexto(pai, itens):
    """Menu de contexto de vidro arredondado. itens=[(rótulo, cmd)|None]"""
    m = MenuVidro(pai, bg="#fbfbfd", fg=TEXTO,
                  activebackground=AZUL, activeforeground="white")
    for item in itens:
        if item is None:
            m.add_separator()
        else:
            m.add_command(label=item[0], command=item[1])
    return m

# ---------------- banner de notificação (polimento 2026-12-25) --
# Antes: círculo azul vazio (o ícone nunca vinha), título por
# cima do "agora" e cortado na borda, mensagem cortada seca em
# 52 letras, raio desenhado 36 com recorte em pílula (42) e
# cantos quadrados brancos, sombra pontilhada do alpha sem
# compositor, dois banners um em cima do outro escondendo o
# primeiro e o banner sumindo embaixo do mouse. Agora: cartão
# de vidro claro raio 22 (o mesmo do diálogo) desenhado em
# imagem 3x com degradê e fio de luz, fundinho branco com o
# desenho certo do app (sem emoji/inicial), título truncado
# medindo na fonte sem atropelar o "agora", mensagem quebrada
# em até 2 linhas com reticências, banners empilhados um
# abaixo do outro (registro entre processos; quando o de cima
# fecha, o de baixo sobe), X no hover igual ao MacBook, hover
# segura o banner e clique fecha deslizando pra fora.

def _app_notificacao(titulo, app, icone):
    conhecidos = ("lembretes", "calendario", "relogio", "atalhos",
                  "terminal", "muse", "atualizacoes", "foco",
                  "notas", "arquivos", "spotify", "sistema")
    for candidato in (app, icone):
        if candidato in conhecidos:
            return candidato
    t = str(titulo or "").lower()
    for chave, nome in (("lembrete", "lembretes"),
                        ("calendário", "calendario"),
                        ("calendario", "calendario"),
                        ("evento", "calendario"),
                        ("atalho", "atalhos"),
                        ("terminal", "terminal"),
                        ("muse", "muse"),
                        ("atualiza", "atualizacoes"),
                        ("foco", "foco"), ("nota", "notas"),
                        ("arquivo", "arquivos"),
                        ("spotify", "spotify"),
                        ("música", "spotify"), ("musica", "spotify"),
                        ("timer", "relogio"), ("relógio", "relogio"),
                        ("relogio", "relogio"), ("hora", "relogio")):
        if chave in t:
            return nome
    return "sistema"


def _icone_notificacao(d, im, app, x, y, tam, E):
    """Desenho do app sobre o fundinho branco (x,y = canto do
    tile, tam = lado, tudo em px lógicos; d desenha em 3x)."""
    import math
    from PIL import Image, ImageDraw
    cx, cy = x + tam / 2, y + tam / 2

    def rr(x1, y1, x2, y2, raio, **kw):
        d.rounded_rectangle([x1 * E, y1 * E, x2 * E, y2 * E],
                            radius=raio * E, **kw)

    def el(x1, y1, x2, y2, **kw):
        d.ellipse([x1 * E, y1 * E, x2 * E, y2 * E], **kw)

    def ln(pontos, **kw):
        d.line([(px * E, py * E) for px, py in pontos], **kw)

    if app == "lembretes":
        for i, cor in enumerate(((10, 132, 255), (255, 159, 10),
                                 (48, 209, 88))):
            ly = y + 13 + i * 9
            el(x + 8, ly - 3.2, x + 14.4, ly + 3.2, fill=cor)
            rr(x + 19, ly - 1.7, x + 36 - i * 3, ly + 1.7, 1.7,
               fill=(199, 199, 204))
    elif app == "calendario":
        hoje = agora()
        semana = ("SEG", "TER", "QUA", "QUI", "SEX", "SÁB",
                  "DOM")[hoje.weekday()]
        f_sem = _fonte_menu("SemiBold", round(8.5 * E))
        f_dia = _fonte_menu("SemiBold", round(19 * E))
        for texto, fonte, cor, ty in (
                (semana, f_sem, (255, 59, 48), y + 6),
                (str(hoje.day), f_dia, (29, 29, 31), y + 16)):
            caixa = d.textbbox((0, 0), texto, font=fonte)
            d.text((cx * E - (caixa[2] - caixa[0]) / 2 - caixa[0],
                    ty * E - caixa[1]), texto, font=fonte, fill=cor)
    elif app == "relogio":
        el(cx - 16, cy - 16, cx + 16, cy + 16, fill=(28, 28, 30))
        el(cx - 13.5, cy - 13.5, cx + 13.5, cy + 13.5,
           fill=(255, 255, 255))
        for k in range(12):
            ang = math.radians(k * 30)
            r1 = 10.6 if k % 3 == 0 else 11.6
            ln([(cx + r1 * math.sin(ang), cy - r1 * math.cos(ang)),
                (cx + 12.4 * math.sin(ang),
                 cy - 12.4 * math.cos(ang))],
               fill=(29, 29, 31), width=round(1.3 * E))
        agora_ = agora()
        for valor, total, comp, larg, cor in (
                (agora_.hour % 12 + agora_.minute / 60, 12, 7, 2.4,
                 (29, 29, 31)),
                (agora_.minute, 60, 10.5, 1.8, (29, 29, 31)),
                (agora_.second, 60, 11.5, 1.0, (255, 159, 10))):
            ang = math.radians(valor / total * 360)
            ln([(cx, cy), (cx + comp * math.sin(ang),
                           cy - comp * math.cos(ang))],
               fill=cor, width=round(larg * E))
        el(cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6,
           fill=(255, 159, 10))
    elif app == "atalhos":
        rr(x + 9, y + 9, x + 29, y + 29, 6,
           outline=(255, 55, 95), width=round(4.2 * E))
        rr(x + 15, y + 15, x + 35, y + 35, 6,
           outline=(10, 132, 255), width=round(4.2 * E))
    elif app == "terminal":
        rr(x + 4, y + 4, x + 40, y + 40, 8, fill=(28, 28, 30))
        ln([(x + 11, y + 15), (x + 18, y + 21), (x + 11, y + 27)],
           fill=(48, 209, 88), width=round(2.6 * E),
           joint="curve")
        ln([(x + 21, y + 28), (x + 31, y + 28)],
           fill=(255, 255, 255), width=round(2.6 * E))
    elif app == "muse":
        def faisca(ccx, ccy, raio, cor):
            pontos = []
            for k in range(8):
                ang = math.radians(k * 45 - 90)
                r_ = raio if k % 2 == 0 else raio * 0.32
                pontos.append(((ccx + r_ * math.cos(ang)) * E,
                               (ccy + r_ * math.sin(ang)) * E))
            d.polygon(pontos, fill=cor)
        faisca(cx - 3, cy + 2, 14, (125, 92, 255))
        faisca(cx + 11, cy - 11, 6, (10, 132, 255))
    elif app == "atualizacoes":
        el(cx - 15, cy - 15, cx + 15, cy + 15, fill=(10, 132, 255))
        ln([(cx, cy - 8), (cx, cy + 5)], fill=(255, 255, 255),
           width=round(3.2 * E))
        ln([(cx - 6, cy - 1), (cx, cy + 6), (cx + 6, cy - 1)],
           fill=(255, 255, 255), width=round(3.2 * E),
           joint="curve")
    elif app == "foco":
        el(cx - 15, cy - 15, cx + 15, cy + 15, fill=(191, 90, 242))
        lua = Image.new("L", (round(30 * E), round(30 * E)), 0)
        ld = ImageDraw.Draw(lua)
        ld.ellipse([4 * E, 4 * E, 26 * E, 26 * E], fill=255)
        ld.ellipse([12 * E, 1 * E, 30 * E, 19 * E], fill=0)
        cheia = Image.new("RGBA", lua.size, (255, 255, 255, 255))
        im.paste(cheia, (round((cx - 15) * E),
                               round((cy - 15) * E)), lua)
    elif app == "notas":
        rr(x + 4, y + 4, x + 40, y + 40, 8, fill=(255, 255, 255),
           outline=(217, 220, 227), width=E)
        d.rounded_rectangle(
            [(x + 4) * E, (y + 4) * E, (x + 40) * E,
             (y + 15) * E], radius=8 * E, fill=(255, 214, 10))
        d.rectangle([(x + 4) * E, (y + 11) * E, (x + 40) * E,
                     (y + 15) * E], fill=(255, 214, 10))
        for i in range(3):
            ly = y + 21 + i * 6
            rr(x + 10, ly, x + 34 - i * 4, ly + 2.6, 1.3,
               fill=(199, 199, 204))
    elif app == "arquivos":
        rr(x + 6, y + 10, x + 20, y + 17, 3, fill=(90, 200, 250))
        rr(x + 6, y + 14, x + 38, y + 35, 4, fill=(10, 132, 255))
        rr(x + 6, y + 14, x + 38, y + 20, 4, fill=(64, 156, 255))
    elif app == "spotify":
        el(cx - 15, cy - 15, cx + 15, cy + 15, fill=(30, 215, 96))
        for raio in (11.5, 8.8, 6.1):
            d.arc([(cx - raio) * E, (cy - raio + 7) * E,
                   (cx + raio) * E, (cy + raio + 7) * E],
                  start=202, end=338, fill=(28, 28, 30),
                  width=round(2.1 * E))
    else:  # sistema: sininho desenhado, sem emoji
        d.pieslice([(cx - 10) * E, (cy - 13) * E, (cx + 10) * E,
                    (cy + 7) * E], start=180, end=360,
                   fill=(255, 159, 10))
        d.polygon([((cx - 10) * E, (cy - 3) * E),
                   ((cx + 10) * E, (cy - 3) * E),
                   ((cx + 12.5) * E, (cy + 7) * E),
                   ((cx - 12.5) * E, (cy + 7) * E)],
                  fill=(255, 159, 10))
        rr(cx - 13, cy + 6, cx + 13, cy + 10, 2,
           fill=(230, 126, 0))
        el(cx - 3.4, cy + 11, cx + 3.4, cy + 17.8,
           fill=(230, 126, 0))
        el(cx - 2.2, cy - 16.5, cx + 2.2, cy - 12.1,
           fill=(230, 126, 0))


def _truncar_fonte(d, texto, fonte, largura_px):
    texto = str(texto or "")
    if d.textbbox((0, 0), texto, font=fonte)[2] <= largura_px:
        return texto
    while texto and d.textbbox(
            (0, 0), texto + "…", font=fonte)[2] > largura_px:
        texto = texto[:-1]
    return texto.rstrip() + "…"


def _quebrar_fonte(d, texto, fonte, largura_px, max_linhas=2):
    palavras = str(texto or "").split()
    linhas, atual = [], ""
    for palavra in palavras:
        tentativa = (atual + " " + palavra).strip()
        if d.textbbox((0, 0), tentativa, font=fonte)[2] \
                <= largura_px:
            atual = tentativa
        else:
            if atual:
                linhas.append(atual)
            atual = palavra
            if len(linhas) == max_linhas:
                break
    else:
        if atual and len(linhas) < max_linhas:
            linhas.append(atual)
        return linhas
    # sobrou texto: ultima linha ganha reticencias
    resto = " ".join([atual] + palavras[
        sum(len(l.split()) for l in linhas) + 1:])
    linhas[-1] = _truncar_fonte(
        d, linhas[-1] + " " + resto, fonte, largura_px)
    return linhas


# registro entre processos pra empilhar os banners
_NOTIF_REGISTRO = os.path.expanduser(
    "~/.local/share/computador-retro/notificacoes-abertas.json")


def _notif_registro(acao, altura=0):
    """registrar/sair/consultar -> y do meu banner (46 + soma
    dos banners vivos acima). Falha vira y=46, banner continua."""
    import fcntl, time as _tempo
    try:
        os.makedirs(os.path.dirname(_NOTIF_REGISTRO), exist_ok=True)
        trava = open(_NOTIF_REGISTRO + ".lock", "a+")
        try:
            fcntl.flock(trava, fcntl.LOCK_EX)
            try:
                with open(_NOTIF_REGISTRO, encoding="utf-8") as arq:
                    lista = json.load(arq)
                if not isinstance(lista, list):
                    lista = []
            except Exception:
                lista = []
            agora_ = _tempo.time()
            vivos = []
            for item in lista:
                pid = item.get("pid")
                if pid == os.getpid():
                    if acao != "sair":
                        vivos.append(item)
                    continue
                if agora_ - item.get("criado", 0) > 180:
                    continue
                try:
                    os.kill(pid, 0)
                except Exception:
                    continue
                vivos.append(item)
            if acao == "registrar" and not any(
                    i.get("pid") == os.getpid() for i in vivos):
                vivos.append({"pid": os.getpid(),
                              "criado": agora_,
                              "altura": int(altura)})
            vivos.sort(key=lambda i: i.get("criado", 0))
            with open(_NOTIF_REGISTRO, "w",
                      encoding="utf-8") as arq:
                json.dump(vivos, arq)
            y = 46
            for item in vivos:
                if item.get("pid") == os.getpid():
                    break
                y += int(item.get("altura", 70)) + 10
            return y
        finally:
            fcntl.flock(trava, fcntl.LOCK_UN)
            trava.close()
    except Exception:
        return 46


def notificacao(titulo, mensagem, icone="", segundos=5,
                _ignorar_foco=False, app=None):
    """Notificação de vidro no canto superior direito, estilo
    macOS: desliza, fica e some sozinha. Janela própria (sem
    moldura). Com um Foco ativo ela fica segurada (v10.9) e só
    aparece no resumo ao desligar o Foco. Polimento visual
    2026-12-25: cartão de vidro raio 22 em imagem 3x, ícone do
    app no fundinho branco, título/mensagem medidos na fonte,
    banners empilhados, X no hover e hover segurando o banner
    (igual ao MacBook). Só visual: clique continua fechando e
    o tempo de tela continua o mesmo."""
    if not _ignorar_foco:
        try:
            import foco as _foco
            if _foco.modo_ativo():
                _foco._segurar(titulo, mensagem)
                return "segurada"
        except Exception:
            pass
    import time as _tempo
    from PIL import Image, ImageDraw, ImageTk
    E = 3
    W = 372
    app = _app_notificacao(titulo, app, icone)
    # mede antes de abrir: altura conforme a mensagem
    medida = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    f_titulo = _fonte_menu("SemiBold", 14 * E)
    f_msg = _fonte_menu("Regular", 13 * E)
    f_agora = _fonte_menu("Regular", 11 * E)
    texto_x = 72
    larg_texto = (W - texto_x - 16) * E
    linhas = _quebrar_fonte(medida, mensagem, f_msg, larg_texto) \
        if str(mensagem or "").strip() else []
    H = 70 if len(linhas) <= 1 else 88
    if not linhas:
        H = 62
    larg_agora = medida.textbbox((0, 0), "agora",
                                 font=f_agora)[2]
    titulo_txt = _truncar_fonte(
        medida, titulo, f_titulo, larg_texto - larg_agora - 10 * E)

    def desenhar(hover=False, apertado=False):
        topo = (238, 241, 246) if apertado else (255, 255, 255)
        base = (226, 231, 240) if apertado else (238, 241, 246)
        im = Image.new("RGB", (W * E, H * E), base)
        d = ImageDraw.Draw(im, "RGBA")
        for yy in range(H * E):
            t = yy / max(1, H * E - 1)
            d.line([(0, yy), (W * E, yy)], fill=tuple(
                round(topo[k] + (base[k] - topo[k]) * t)
                for k in range(3)))
        # fio de luz no topo + hairline em volta (vidro claro)
        d.rounded_rectangle([0, 0, W * E - 1, H * E - 1],
                            radius=RAIO_DIALOGO * E,
                            outline=(205, 210, 220), width=E)
        d.arc([E, E, W * E - E, 2 * RAIO_DIALOGO * E],
              start=180, end=360, fill=(255, 255, 255, 220),
              width=E)
        # fundinho branco do app, com sombrinha delicada
        tile = 44
        tx, ty = 14, (H - tile) / 2
        d.rounded_rectangle(
            [tx * E, (ty + 1.5) * E, (tx + tile) * E,
             (ty + tile + 1.5) * E], radius=11 * E,
            fill=(214, 219, 229))
        d.rounded_rectangle(
            [tx * E, ty * E, (tx + tile) * E, (ty + tile) * E],
            radius=11 * E, fill=(255, 255, 255),
            outline=(217, 220, 227), width=E)
        _icone_notificacao(d, im, app, tx, ty, tile, E)
        # textos alinhados na mesma grade
        if linhas:
            titulo_y, msg_y = 13, 37
        else:
            titulo_y = (H - 20) / 2
            msg_y = H
        caixa = d.textbbox((0, 0), titulo_txt, font=f_titulo)
        d.text((texto_x * E - caixa[0], titulo_y * E - caixa[1]),
               titulo_txt, font=f_titulo, fill=(29, 29, 31))
        caixa = d.textbbox((0, 0), "agora", font=f_agora)
        d.text(((W - 16) * E - (caixa[2] - caixa[0]) - caixa[0],
                (titulo_y + 2) * E - caixa[1]),
               "agora", font=f_agora, fill=(142, 142, 147))
        for i, linha in enumerate(linhas):
            caixa = d.textbbox((0, 0), linha, font=f_msg)
            d.text((texto_x * E - caixa[0],
                    (msg_y + i * 18) * E - caixa[1]),
                   linha, font=f_msg, fill=(88, 88, 94))
        if hover:
            # X do MacBook no canto superior esquerdo
            cx_, cy_, r_ = 14, 14, 10
            d.ellipse([(cx_ - r_) * E, (cy_ - r_) * E,
                       (cx_ + r_) * E, (cy_ + r_) * E],
                      fill=(232, 232, 238),
                      outline=(205, 210, 220), width=E)
            d.line([((cx_ - 3.4) * E, (cy_ - 3.4) * E),
                    ((cx_ + 3.4) * E, (cy_ + 3.4) * E)],
                   fill=(88, 88, 94), width=round(1.8 * E))
            d.line([((cx_ + 3.4) * E, (cy_ - 3.4) * E),
                    ((cx_ - 3.4) * E, (cy_ + 3.4) * E)],
                   fill=(88, 88, 94), width=round(1.8 * E))
        return im.resize((W, H), Image.LANCZOS)

    r = tk.Tk(); r.withdraw(); r.overrideredirect(True)
    r.attributes("-topmost", True)
    # alpha só com compositor: sem ele o Tk pontilha a janela
    # inteira (sombra quadriculada da foto antes, 12:06)
    try:
        if _tem_compositor():
            r.attributes("-alpha", 0.98)
    except Exception:
        pass
    x_final = r.winfo_screenwidth() - W - 16
    estado = {"y": _notif_registro("registrar", H),
              "x": x_final + 36, "hover": False,
              "apertado": False, "saindo": False,
              "restante": float(segundos), "timer": None,
              "desde": None}
    r.geometry(f"{W}x{H}+{estado['x']}+{estado['y']}")
    c = tk.Canvas(r, width=W, height=H, highlightthickness=0,
                  bd=0, bg="#f2f4f8")
    c.pack(fill="both", expand=True)
    fotos = {}
    item = [None]

    def mostrar():
        chave = (estado["hover"], estado["apertado"])
        if chave not in fotos:
            fotos[chave] = ImageTk.PhotoImage(
                desenhar(hover=chave[0], apertado=chave[1]))
        if item[0] is None:
            item[0] = c.create_image(0, 0, anchor="nw",
                                     image=fotos[chave])
        else:
            # troca no lugar: apagar/recriar gera Leave falso
            c.itemconfig(item[0], image=fotos[chave])

    def posicionar():
        r.geometry(f"{W}x{H}+{round(estado['x'])}+"
                   f"{round(estado['y'])}")

    def deslizar_x(destino, duracao_ms, ao_terminar=None):
        origem = estado["x"]
        inicio = _tempo.monotonic()

        def passo():
            t = min(1.0, (_tempo.monotonic() - inicio) * 1000
                    / duracao_ms)
            suave = 1 - (1 - t) ** 3
            estado["x"] = origem + (destino - origem) * suave
            posicionar()
            if t < 1.0:
                r.after(16, passo)
            elif ao_terminar:
                ao_terminar()
        passo()

    def fechar():
        if estado["saindo"]:
            return
        estado["saindo"] = True
        if estado["timer"]:
            r.after_cancel(estado["timer"])
        _notif_registro("sair")
        deslizar_x(x_final + 48, 160, r.destroy)

    def agendar():
        estado["desde"] = _tempo.monotonic()
        estado["timer"] = r.after(
            max(1, int(estado["restante"] * 1000)), fechar)

    def entrar(_e=None):
        if estado["saindo"] or estado["hover"]:
            return
        estado["hover"] = True
        r.configure(cursor="hand2")
        # hover segura o banner (não some embaixo do mouse)
        if estado["timer"]:
            r.after_cancel(estado["timer"])
            estado["timer"] = None
            estado["restante"] = max(
                0.4, estado["restante"]
                - (_tempo.monotonic() - estado["desde"]))
        mostrar()

    def sair(_e=None):
        if estado["saindo"] or not estado["hover"]:
            return
        estado["hover"] = False
        estado["apertado"] = False
        r.configure(cursor="")
        mostrar()
        agendar()

    def apertar(_e=None):
        if estado["saindo"]:
            return
        estado["apertado"] = True
        mostrar()

    def soltar(e=None):
        if estado["saindo"]:
            return
        dentro = e is None or (0 <= e.x <= W and 0 <= e.y <= H)
        estado["apertado"] = False
        if dentro:
            fechar()
        else:
            mostrar()

    def vigiar_pilha():
        # banner de cima fechou: este sobe suave pro lugar dele
        if estado["saindo"]:
            return
        alvo = _notif_registro("consultar")
        if abs(alvo - estado["y"]) > 1:
            estado["y"] += (alvo - estado["y"]) * 0.35
            if abs(alvo - estado["y"]) <= 1:
                estado["y"] = alvo
            posicionar()
        r.after(220, vigiar_pilha)

    c.bind("<Enter>", entrar)
    c.bind("<Leave>", sair)
    c.bind("<ButtonPress-1>", apertar)
    c.bind("<ButtonRelease-1>", soltar)
    r.bind("<Destroy>", lambda e: _notif_registro("sair")
           if e.widget is r else None)
    mostrar()
    r.update_idletasks()
    try:
        from ilha import _aplicar_forma
        _aplicar_forma(r, W, H, raio=RAIO_DIALOGO)
    except Exception:
        pass
    r.deiconify()
    posicionar()
    deslizar_x(x_final, 220)
    agendar()
    r.after(220, vigiar_pilha)
    r.mainloop()

if __name__ == "__main__":
    import sys
    if "--notificacao" in sys.argv:
        notificacao("Computador Retrô", "Tudo MacBook por aqui")
    else:
        print("macbook.py: tema MacBook v10.3 (use --notificacao p/ testar)")
