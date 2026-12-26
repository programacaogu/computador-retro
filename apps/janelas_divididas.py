#!/usr/bin/env python3
"""Janelas divididas ao abrir (pedido do Gustavo, 2026-12-25 00:59).

"Ponha aquele recurso q as janelas se dividem na tela e se
redimensionam somente ao abrir."

Regra exata, sem excecao:
  - abriu uma janela NOVA de app (2 ou mais abertas) -> naquele
    momento todas se dividem na tela (2 lado a lado, 3 em tres
    colunas, 4 em grade 2x2, e assim por diante), com respiro
    nas bordas, abaixo da barra/Ilha, cantos flutuando.
  - depois disso NADA se mexe sozinho: foco, mouse passando,
    tempo, fechar uma janela ou o ajuste manual do usuario nao
    disparam divisao nenhuma. Fechar nao redivide as que ficaram.
  - uma janela so nao e mexida (nao ha o que dividir).
  - janela restaurada da pilula de minimizar conta como abrir
    de novo (ela reaparece), entao divide naquele momento.
  - tela cheia, dialogo, menu, sombra da janela, Ilha, Dock,
    barra, Spotlight e tela inicial nunca entram na divisao.
  - interruptor "janelas_divididas" em Ajustes > Multitarefa e
    Gestos (padrao ligado, foi ele que pediu): desligado, abrir
    app nao mexe em janela nenhuma; ligar de novo tambem nao
    mexe nas ja abertas -- so vale da proxima abertura em diante.

Leve pro Core 2 Duo 2 GB e pro UTM SE: libX11 direto (ctypes,
sem processo filho), uma olhada a cada 0,35 s listando as
janelas da raiz + _NET_CLIENT_LIST (as dos apps do sistema sao
overrideredirect e nao entram na lista do WM; as de fora, tipo
Firefox, entram). Sem libX11/display, sai sem fingir.

Uso:
  janelas_divididas.py            # daemon (autostart)
  janelas_divididas.py --status   # o que enxerga + divisao calculada
  janelas_divididas.py --dividir  # divide as abertas agora e sai
"""
import json, math, os, sys, time

HOME = os.path.expanduser("~")
CONFIG = os.path.join(HOME, ".config/computador-retro/config.json")
TRAVA = os.path.join(HOME, ".config/computador-retro/janelas-divididas.pid")
INTERVALO = 0.35     # segundos entre olhadas
ESPERA_ABERTURA = 0.45  # janela nova assenta o tamanho antes de dividir
MARGEM = 16          # respiro nas laterais (flutuando, igual MacBook)
TOPO = 96            # abaixo da barra de menus + Ilha (macbook.TOPO_JANELA)
BASE = 28            # respiro embaixo (Dock se esconde com app aberto)
VAO = 12             # espaco entre janelas divididas

CLASSES_IGNORADAS = {
    "plank", "xfce4-panel", "xfdesktop", "xfce4-notifyd", "xfwm4",
    "gala", "mutter", "conky", "tint2", "polybar", "ulauncher",
    "albert", "rofi", "dunst", "notify-osd",
}
TITULOS_IGNORADOS = {
    "plank", "dock", "xfce4-panel", "área de trabalho", "desktop",
    "barra de menus", "ilha dinâmica", "spotlight", "tela de início",
    "áreas de trabalho",
    "!menu", "sombra da janela", "biblioteca de aplicativos",
}
TIPOS_IGNORADOS = (
    "_NET_WM_WINDOW_TYPE_DOCK", "_NET_WM_WINDOW_TYPE_DESKTOP",
    "_NET_WM_WINDOW_TYPE_TOOLBAR", "_NET_WM_WINDOW_TYPE_MENU",
    "_NET_WM_WINDOW_TYPE_SPLASH", "_NET_WM_WINDOW_TYPE_NOTIFICATION",
    "_NET_WM_WINDOW_TYPE_DIALOG", "_NET_WM_WINDOW_TYPE_UTILITY",
    "_NET_WM_WINDOW_TYPE_DROPDOWN_MENU", "_NET_WM_WINDOW_TYPE_POPUP_MENU",
    "_NET_WM_WINDOW_TYPE_TOOLTIP", "_NET_WM_WINDOW_TYPE_COMBO",
    "_NET_WM_WINDOW_TYPE_DND",
)

_config_cache = {"marca": None, "cfg": {}}


def ler_config():
    """Config com cache por data+tamanho (mesmo truque da Dock)."""
    try:
        st = os.stat(CONFIG)
        marca = (st.st_mtime_ns, st.st_size)
    except Exception:
        marca = None
    if marca is not None and marca == _config_cache["marca"]:
        return _config_cache["cfg"]
    try:
        from configuracoes import ler_json_seguro
        cfg = ler_json_seguro(CONFIG, {})
    except Exception:
        cfg = {}
    if not isinstance(cfg, dict):
        cfg = {}
    _config_cache["marca"] = marca
    _config_cache["cfg"] = cfg
    return cfg


def ligado(cfg=None):
    cfg = ler_config() if cfg is None else cfg
    return bool(cfg.get("janelas_divididas", True))


_pausa_cache = {"marca": None, "ate": 0.0}


def _pausado_pelas_areas():
    """Trocar de área de trabalho restaura janelas: isso não é
    abrir app novo, então a divisão espera uns segundos.
    Cache por data+tamanho (2026-12-26 17:50): era abrir+ler
    o arquivo a cada 0,35 s pra sempre."""
    caminho = os.path.join(
        HOME, ".config/computador-retro/areas-trocando")
    try:
        st = os.stat(caminho)
        marca = (st.st_mtime_ns, st.st_size)
    except Exception:
        _pausa_cache["marca"] = None
        return False
    if marca != _pausa_cache["marca"]:
        _pausa_cache["marca"] = marca
        try:
            with open(caminho, encoding="utf-8") as f:
                _pausa_cache["ate"] = float(f.read().strip())
        except Exception:
            _pausa_cache["ate"] = 0.0
    return time.time() < _pausa_cache["ate"]


def area_util(tela_w, tela_h):
    """Retangulo onde as janelas divididas moram (x, y, w, h)."""
    return (MARGEM, TOPO, max(320, tela_w - 2 * MARGEM),
            max(300, tela_h - TOPO - BASE))


def _grade(n, area, minimos):
    """(colunas, linhas) pra n janelas respeitando tamanho minimo.

    Padrao: 2 e 3 em colunas (janela alta, igual Split View do
    Mac), 4 em 2x2, depois grade equilibrada. Se esse arranjo
    espreme alguma janela abaixo do minimo dela (Ajustes pede
    1080x680, Calculadora 600 de altura), testa os outros
    arranjos e fica com o que menos viola os minimos -- 4 apps
    grandes viram 2x2 com linhas desiguais, nao 4 colunas
    espremidas se sobrepondo."""
    if n <= 3:
        padrao = n
    elif n == 4:
        padrao = 2
    else:
        padrao = max(2, min(n, math.ceil(math.sqrt(n))))

    def violacao(cols):
        linhas = math.ceil(n / cols)
        min_col = [0] * cols
        min_lin = [0] * linhas
        for i in range(n):
            linha, col = divmod(i, cols)
            min_col[col] = max(min_col[col], minimos[i][0])
            min_lin[linha] = max(min_lin[linha], minimos[i][1])
        larguras = _repartir(area[2] - VAO * (cols - 1), min_col)
        alturas = _repartir(area[3] - VAO * (linhas - 1), min_lin)
        total = 0
        for i in range(n):
            linha, col = divmod(i, cols)
            total += max(0, minimos[i][0] - larguras[col])
            total += max(0, minimos[i][1] - alturas[linha])
        return total

    # _repartir e definido logo abaixo; em tempo de chamada ja existe
    candidatos = range(1, n + 1) if n > 2 else [2]
    cols = min(candidatos,
               key=lambda c: (violacao(c), abs(c - padrao)))
    return cols, math.ceil(n / cols)


def _repartir(total, minimos):
    """Reparte `total` entre faixas: quem tem minimo maior que a
    fatia igual fica com o minimo, o resto divide igual entre os
    outros. Se nem os minimos cabem, reparte proporcional ao
    minimo (a janela grampeia no minimo dela; sobreposicao ai e
    limite fisico da tela, nao da conta)."""
    n = len(minimos)
    if sum(minimos) >= total:
        soma = sum(minimos) or 1
        partes = [max(200, total * m // soma) for m in minimos]
    else:
        partes = [0] * n
        restantes = list(range(n))
        sobra = total
        while restantes:
            fatia = sobra // len(restantes)
            travados = [i for i in restantes if minimos[i] > fatia]
            if not travados:
                for i in restantes:
                    partes[i] = fatia
                break
            for i in travados:
                partes[i] = minimos[i]
                sobra -= minimos[i]
                restantes.remove(i)
    partes[-1] += total - sum(partes)
    return partes


def dividir(n, area, minimos=None, maximos=None):
    """Puro/testavel: n janelas -> lista de (x, y, w, h) na area.

    Ordem de leitura: esquerda pra direita, cima pra baixo.
    Coluna/linha de janela com minimo grande (Lembretes 640,
    Ajustes 1080) ganha largura/altura do minimo; janela com
    maximo menor que a celula (Calculadora, 820 de altura) fica
    centrada na celula em vez de esticar. n < 2 devolve []."""
    if n < 2:
        return []
    minimos = list(minimos or [(0, 0)] * n)
    maximos = list(maximos or [(0, 0)] * n)
    cols, linhas = _grade(n, area, minimos)
    ax, ay, aw, ah = area
    # minimo de cada coluna/linha = maior minimo das janelas dela
    min_col = [0] * cols
    min_lin = [0] * linhas
    for i in range(n):
        linha, col = divmod(i, cols)
        min_col[col] = max(min_col[col], minimos[i][0])
        min_lin[linha] = max(min_lin[linha], minimos[i][1])
    larguras = _repartir(aw - VAO * (cols - 1), min_col)
    alturas = _repartir(ah - VAO * (linhas - 1), min_lin)
    xs, x = [], ax
    for w in larguras:
        xs.append(x); x += w + VAO
    ys, y = [], ay
    for h in alturas:
        ys.append(y); y += h + VAO
    rects = []
    for i in range(n):
        linha, col = divmod(i, cols)
        # ultima linha incompleta: estica ate a borda direita
        na_linha = min(cols, n - linha * cols)
        if col == na_linha - 1 and na_linha < cols:
            w_cel = ax + aw - xs[col]
        else:
            w_cel = larguras[col]
        h_cel = alturas[linha]
        w, h = w_cel, h_cel
        max_w, max_h = maximos[i]
        if max_w and w > max_w:
            w = max_w
        if max_h and h > max_h:
            h = max_h
        rects.append((xs[col] + (w_cel - w) // 2,
                      ys[linha] + (h_cel - h) // 2, w, h))
    return rects


# --- libX11 direto --------------------------------------------------
_x11 = None
_x11_falhou = False


def _abrir_x11():
    global _x11, _x11_falhou
    if _x11 is not None or _x11_falhou:
        return _x11
    try:
        import ctypes
        lib = ctypes.CDLL("libX11.so.6")
        lib.XOpenDisplay.restype = ctypes.c_void_p
        lib.XOpenDisplay.argtypes = [ctypes.c_char_p]
        # Janela que fecha no meio da varredura nao derruba o vigia.
        tratador = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p,
                                    ctypes.c_void_p)
        lib._tratador_janelas = tratador(lambda d, e: 0)
        lib.XSetErrorHandler(lib._tratador_janelas)
        disp = lib.XOpenDisplay(None)
        if not disp:
            raise OSError("sem display")
        for nome, resto, args in (
                ("XDefaultRootWindow", ctypes.c_ulong, [ctypes.c_void_p]),
                ("XDefaultScreen", ctypes.c_int, [ctypes.c_void_p]),
                ("XDisplayWidth", ctypes.c_int,
                 [ctypes.c_void_p, ctypes.c_int]),
                ("XDisplayHeight", ctypes.c_int,
                 [ctypes.c_void_p, ctypes.c_int]),
                ("XInternAtom", ctypes.c_ulong,
                 [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]),
                ("XGetWindowProperty", ctypes.c_int,
                 [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong,
                  ctypes.c_long, ctypes.c_long, ctypes.c_int,
                  ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong),
                  ctypes.POINTER(ctypes.c_int),
                  ctypes.POINTER(ctypes.c_ulong),
                  ctypes.POINTER(ctypes.c_ulong),
                  ctypes.POINTER(ctypes.c_void_p)]),
                ("XGetAtomName", ctypes.c_void_p,
                 [ctypes.c_void_p, ctypes.c_ulong]),
                ("XQueryTree", ctypes.c_int,
                 [ctypes.c_void_p, ctypes.c_ulong,
                  ctypes.POINTER(ctypes.c_ulong),
                  ctypes.POINTER(ctypes.c_ulong),
                  ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),
                  ctypes.POINTER(ctypes.c_uint)]),
                ("XTranslateCoordinates", ctypes.c_int,
                 [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong,
                  ctypes.c_int, ctypes.c_int,
                  ctypes.POINTER(ctypes.c_int),
                  ctypes.POINTER(ctypes.c_int),
                  ctypes.POINTER(ctypes.c_ulong)]),
                ("XMoveResizeWindow", ctypes.c_int,
                 [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int,
                  ctypes.c_int, ctypes.c_uint, ctypes.c_uint]),
                ("XRaiseWindow", ctypes.c_int,
                 [ctypes.c_void_p, ctypes.c_ulong]),
                ("XGetWMNormalHints", ctypes.c_int,
                 [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p,
                  ctypes.POINTER(ctypes.c_long)]),
        ):
            f = getattr(lib, nome)
            f.restype = resto
            f.argtypes = args
        lib.XFlush.argtypes = [ctypes.c_void_p]
        lib.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.XFree.argtypes = [ctypes.c_void_p]
        tela = lib.XDefaultScreen(disp)
        atomos = {nome: lib.XInternAtom(disp, nome.encode(), 0)
                  for nome in ("_NET_CLIENT_LIST", "_NET_WM_NAME",
                               "_NET_WM_WINDOW_TYPE", "_NET_WM_STATE",
                               "WM_NAME")}
        _x11 = (lib, disp, lib.XDisplayWidth(disp, tela),
                lib.XDisplayHeight(disp, tela), atomos)
    except Exception:
        _x11_falhou = True
        _x11 = None
    return _x11


def _prop(lib, disp, janela, atomo):
    import ctypes
    tipo, formato = ctypes.c_ulong(), ctypes.c_int()
    n, resto, dados = ctypes.c_ulong(), ctypes.c_ulong(), ctypes.c_void_p()
    r = lib.XGetWindowProperty(
        disp, janela, atomo, 0, 4096, 0, 0,
        ctypes.byref(tipo), ctypes.byref(formato), ctypes.byref(n),
        ctypes.byref(resto), ctypes.byref(dados))
    if r != 0 or not dados.value:
        return None
    try:
        return ctypes.string_at(dados.value, n.value * (formato.value // 8))
    finally:
        lib.XFree(dados)


def _nomes(lib, disp, bruto):
    import ctypes
    nomes = []
    for i in range(0, len(bruto or b"") - 7, 8):
        atomo = int.from_bytes(bruto[i:i + 8], "little")
        if not atomo:
            continue
        ptr = lib.XGetAtomName(disp, atomo)
        if ptr:
            nomes.append(ctypes.cast(ptr, ctypes.c_char_p)
                         .value.decode("utf-8", "replace"))
            lib.XFree(ptr)
    return nomes


def _limites(lib, disp, wid):
    """(min_w, min_h, max_w, max_h) declarados (WM_NORMAL_HINTS)."""
    import ctypes
    # XSizeHints: flags(long) + 17 int/long; min_w/min_h nos
    # deslocamentos 5/6 (depois de x,y,width,height... na struct
    # real: flags, x, y, width, height, min_width, min_height).
    class Dicas(ctypes.Structure):
        _fields_ = [("flags", ctypes.c_long)] + \
                   [("v%d" % i, ctypes.c_int) for i in range(17)] + \
                   [("resto", ctypes.c_long * 4)]
    dicas, fornecido = Dicas(), ctypes.c_long()
    try:
        if lib.XGetWMNormalHints(disp, wid, ctypes.byref(dicas),
                                 ctypes.byref(fornecido)):
            min_w = max(0, dicas.v4) if dicas.flags & (1 << 4) else 0
            min_h = max(0, dicas.v5) if dicas.flags & (1 << 4) else 0
            max_w = max(0, dicas.v6) if dicas.flags & (1 << 5) else 0
            max_h = max(0, dicas.v7) if dicas.flags & (1 << 5) else 0
            return min_w, min_h, max_w, max_h
    except Exception:
        pass
    return 0, 0, 0, 0


def janelas():
    """Janelas de app que entram na divisao, na ordem da tela.

    Lista de dicts {id, titulo, classe, x, y, w, h, min_w, min_h}.
    None = sem libX11/display."""
    aberto = _abrir_x11()
    if aberto is None:
        return None
    import ctypes
    lib, disp, tela_w, tela_h, atomos = aberto

    class Atributos(ctypes.Structure):
        _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int),
                    ("width", ctypes.c_int), ("height", ctypes.c_int),
                    ("border_width", ctypes.c_int),
                    ("depth", ctypes.c_int), ("visual", ctypes.c_void_p),
                    ("root", ctypes.c_ulong), ("classe", ctypes.c_int),
                    ("bit_gravity", ctypes.c_int),
                    ("win_gravity", ctypes.c_int),
                    ("backing_store", ctypes.c_int),
                    ("backing_planes", ctypes.c_ulong),
                    ("backing_pixel", ctypes.c_ulong),
                    ("save_under", ctypes.c_int),
                    ("colormap", ctypes.c_ulong),
                    ("map_installed", ctypes.c_int),
                    ("map_state", ctypes.c_int),
                    ("all_event_masks", ctypes.c_long),
                    ("your_event_mask", ctypes.c_long),
                    ("do_not_propagate_mask", ctypes.c_long),
                    ("override_redirect", ctypes.c_int),
                    ("screen", ctypes.c_void_p)]

    class ClassHint(ctypes.Structure):
        _fields_ = [("res_name", ctypes.c_void_p),
                    ("res_class", ctypes.c_void_p)]

    lib.XGetWindowAttributes.restype = ctypes.c_int
    lib.XGetWindowAttributes.argtypes = [ctypes.c_void_p, ctypes.c_ulong,
                                         ctypes.POINTER(Atributos)]
    lib.XGetClassHint.restype = ctypes.c_int
    lib.XGetClassHint.argtypes = [ctypes.c_void_p, ctypes.c_ulong,
                                  ctypes.POINTER(ClassHint)]
    raiz = lib.XDefaultRootWindow(disp)
    ids, vistos = [], set()

    def juntar(wid):
        if wid and wid not in vistos and wid != raiz:
            vistos.add(wid)
            ids.append(wid)

    # Apps de fora (Firefox etc.): lista do gerenciador de janelas.
    bruto = _prop(lib, disp, raiz, atomos["_NET_CLIENT_LIST"])
    for i in range(0, len(bruto or b"") - 7, 8):
        juntar(int.from_bytes(bruto[i:i + 8], "little"))
    # Apps do sistema: overrideredirect, filhos diretos da raiz.
    filhos = ctypes.POINTER(ctypes.c_ulong)()
    n, pai = ctypes.c_uint(), ctypes.c_ulong()
    if lib.XQueryTree(disp, raiz, ctypes.byref(pai), ctypes.byref(pai),
                      ctypes.byref(filhos), ctypes.byref(n)):
        for i in range(n.value):
            juntar(filhos[i])
        if filhos:
            lib.XFree(filhos)

    apps = []
    for wid in ids:
        atr = Atributos()
        if not lib.XGetWindowAttributes(disp, wid, ctypes.byref(atr)):
            continue
        if atr.map_state != 2:  # IsViewable
            continue
        w, h = atr.width, atr.height
        if w < 300 or h < 240:
            continue  # pilula, chip, janelinha auxiliar
        if w >= tela_w * 0.98 and h >= tela_h * 0.95:
            continue  # tela inicial / biblioteca / bloqueio (tela cheia)
        titulo = ""
        for nome in ("_NET_WM_NAME", "WM_NAME"):
            bruto = _prop(lib, disp, wid, atomos[nome])
            if bruto:
                titulo = bruto.split(b"\x00")[0].decode("utf-8", "replace")
                if titulo:
                    break
        if not titulo or titulo.strip().lower() in TITULOS_IGNORADOS:
            continue
        dica, classe = ClassHint(), ""
        if lib.XGetClassHint(disp, wid, ctypes.byref(dica)):
            if dica.res_class:
                classe = ctypes.cast(dica.res_class, ctypes.c_char_p) \
                    .value.decode("utf-8", "replace").lower()
            if dica.res_name:
                lib.XFree(dica.res_name)
            if dica.res_class:
                lib.XFree(dica.res_class)
        if classe in CLASSES_IGNORADAS:
            continue
        tipos = _nomes(lib, disp, _prop(lib, disp, wid,
                                        atomos["_NET_WM_WINDOW_TYPE"]))
        if any(t in TIPOS_IGNORADOS for t in tipos):
            continue
        estados = _nomes(lib, disp, _prop(lib, disp, wid,
                                          atomos["_NET_WM_STATE"]))
        if "_NET_WM_STATE_FULLSCREEN" in estados or \
                "_NET_WM_STATE_HIDDEN" in estados:
            continue
        if "_NET_WM_STATE_SKIP_TASKBAR" in estados and \
                "_NET_WM_STATE_ABOVE" in estados:
            continue  # overlays flutuantes
        # Posicao absoluta (janela de fora mora dentro da moldura).
        rx, ry, filho = ctypes.c_int(), ctypes.c_int(), ctypes.c_ulong()
        if lib.XTranslateCoordinates(disp, wid, raiz, 0, 0,
                                     ctypes.byref(rx), ctypes.byref(ry),
                                     ctypes.byref(filho)):
            x, y = rx.value, ry.value
        else:
            x, y = atr.x, atr.y
        min_w, min_h, max_w, max_h = _limites(lib, disp, wid)
        apps.append({"id": wid, "titulo": titulo, "classe": classe,
                     "x": x, "y": y, "w": w, "h": h,
                     "min_w": min_w, "min_h": min_h,
                     "max_w": max_w, "max_h": max_h})
    lib.XFlush(disp)
    return apps


def aplicar(jans, nova_id=None):
    """Divide as janelas dadas na tela, uma vez. Devolve os retangulos
    aplicados [(titulo, x, y, w, h), ...] ([] se nao havia o que dividir)."""
    aberto = _abrir_x11()
    if aberto is None or len(jans) < 2:
        return []
    lib, disp, tela_w, tela_h, _atomos = aberto
    rects = dividir(len(jans), area_util(tela_w, tela_h),
                    [(j["min_w"], j["min_h"]) for j in jans],
                    [(j.get("max_w", 0), j.get("max_h", 0))
                     for j in jans])
    aplicado = []
    for jan, (x, y, w, h) in zip(jans, rects):
        lib.XMoveResizeWindow(disp, jan["id"], x, y, w, h)
        aplicado.append((jan["titulo"], x, y, w, h))
    if nova_id:
        lib.XRaiseWindow(disp, nova_id)  # a que abriu fica na frente
    lib.XSync(disp, 0)
    return aplicado


class Vigia:
    """Estado do daemon: quem ja estava aberto, em ordem de abertura.

    passo() e testavel sem X: recebe a lista atual e devolve
    (janelas_pra_dividir, id_da_nova) ou (None, None). So devolve
    divisao quando uma janela NOVA aparece com o recurso ligado --
    fechar, focar ou redimensionar na mao nunca devolve nada."""

    def __init__(self):
        self.ordem = []      # ids na ordem em que abriram
        self.primeira = True  # primeira olhada = so registra, nao divide

    def passo(self, jans, recurso_ligado=True):
        ids = [j["id"] for j in jans]
        novas = [i for i in ids if i not in self.ordem]
        # fechou/minimizou: sai da ordem, SEM redividir as outras
        self.ordem = [i for i in self.ordem if i in ids] + novas
        if self.primeira:
            self.primeira = False
            return None, None
        if not novas or not recurso_ligado or len(jans) < 2:
            return None, None
        por_id = {j["id"]: j for j in jans}
        return [por_id[i] for i in self.ordem], novas[-1]


_trava_fd = None

def _instancia_unica():
    """Um vigia so. Anti-bug 2026-12-26 (noite, PC real): a
    trava antiga so lia o pidfile e fazia os.kill(pid, 0) --
    depois de reiniciar, o pid velho reusado por outro
    programa desligava a divisao de janelas pra sempre em
    silencio, e dois lancamentos juntos passavam os dois
    (dividindo em dobro). Agora e flock segurado a vida
    toda, igual Ilha/barra/guardião: quem perde sai, o
    kernel solta se morrer, pid reusado nao barra
    ninguem; espera curta pro relancamento imediato."""
    global _trava_fd
    if _trava_fd is not None:
        return True
    import fcntl
    try:
        os.makedirs(os.path.dirname(TRAVA), exist_ok=True)
        fd = open(TRAVA, "a+")
    except Exception:
        return True    # sem trava, melhor abrir do que sumir
    for _ in range(15):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fd.seek(0)
            fd.truncate()
            fd.write(str(os.getpid()))
            fd.flush()
            _trava_fd = fd
            return True
        except OSError:
            time.sleep(0.1)
    fd.close()
    return False


def main():
    if "--status" in sys.argv or "--dividir" in sys.argv:
        jans = janelas()
        if jans is None:
            print("sem libX11/display: nao da pra enxergar as janelas")
            return 1
        print("janelas divididas ao abrir:",
              "ligado" if ligado() else "desligado",
              "(Ajustes > Multitarefa e Gestos)")
        for j in jans:
            print(" -", j["titulo"][:50], "%dx%d+%d+%d" %
                  (j["w"], j["h"], j["x"], j["y"]),
                  "minimo %dx%d" % (j["min_w"], j["min_h"]))
        if "--dividir" in sys.argv:
            for titulo, x, y, w, h in aplicar(jans):
                print("dividiu:", titulo[:50], "%dx%d+%d+%d" % (w, h, x, y))
        return 0
    if not _instancia_unica():
        return 0
    vigia, pendente = Vigia(), None  # (quando_dividir, nova_id)
    ids_vistos, espera = None, INTERVALO
    while True:
        try:
            jans = janelas()
            # Backoff (2026-12-26 17:50): conjunto de janelas
            # parado espaça a varredura X de 0,35 pra ate
            # 0,7 s; janela nova volta pro ritmo cheio e a
            # divisao continua ~1 s depois de abrir.
            if jans is not None:
                ids = tuple(sorted(j["id"] for j in jans))
                if ids == ids_vistos and not pendente:
                    espera = min(0.7, espera * 1.5)
                else:
                    ids_vistos, espera = ids, INTERVALO
            if jans is not None:
                pra_dividir, nova = vigia.passo(
                    jans, ligado() and not _pausado_pelas_areas())
                if pra_dividir:
                    # espera a janela nova assentar (app define o
                    # tamanho logo depois de mapear) e divide uma vez
                    pendente = (time.monotonic() + ESPERA_ABERTURA, nova)
                if pendente and time.monotonic() >= pendente[0]:
                    por_id = {j["id"]: j for j in jans}
                    ordenadas = [por_id[i] for i in vigia.ordem
                                 if i in por_id]
                    if ligado() and not _pausado_pelas_areas():
                        aplicar(ordenadas, pendente[1])
                    pendente = None
        except Exception:
            pass  # nunca derruba a sessao por causa da divisao
        time.sleep(espera)


if __name__ == "__main__":
    sys.exit(main())
