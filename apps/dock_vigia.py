#!/usr/bin/env python3
"""Vigia da Dock (v10.1): Dock aberta na tela inicial, escondida com app aberto.

Pedido do Gustavo: "deixa a Dock aberta quando estiver na tela inicial".
Nenhum hide-mode do Plank faz exatamente isso:
  none            -> sempre visivel (tambem por cima de app maximizado)
  auto            -> sempre escondida, so aparece com o mouse embaixo
  intelligent / dodge-* -> foge da janela ativa/maximizada, mas continua
                     visivel com janela aberta longe dela
Entao este vigia alterna o hide-mode conforme a tela:
  tela inicial/desktop (nenhuma janela de app aberta) -> 'none'  (aberta)
  qualquer janela de app aberta (maximizada, tela cheia ou normal,
  com o mouse longe da Dock)                          -> 'auto'  (esconde,
                     volta com o mouse bem embaixo, como no macOS)
  voltou pra tela inicial                             -> 'none' de novo

Respeita Ajustes > Tela de Inicio:
  dock_tela_inicial (padrao ligado): desligado = comportamento antigo
                     (sempre 'auto', escondida ate o mouse ir embaixo)
  dock_visivel      (padrao ligado): desligado = Dock sempre escondida

Janelas sao listadas direto na libX11 (ctypes, sem processo
filho): medido 2026-12-24, o jeito antigo chamava xdotool/
xprop ~4x por janela a cada olhada (86,7 ms com 8 janelas
nesta maquina; daemon 0,6 s + Dock 0,7 s = ~22% de um
nucleo para sempre, bem pior no UTM SE/PC fraco). Se a
libX11 nao abrir, volta sozinho pro xdotool/xprop antigo
(COMPUTADOR_RETRO_VIGIA_XDOTOOL=1 forca o antigo). Painel,
Dock e desktop nao contam como "app aberto" (tipo
DOCK/DESKTOP ou classes conhecidas).

Uso:
  dock_vigia.py            # daemon (autostart)
  dock_vigia.py --once     # aplica uma vez e sai
  dock_vigia.py --status   # mostra o que enxerga e o modo decidido
"""
import json, os, subprocess, sys, time

HOME = os.path.expanduser("~")
CONFIG = os.path.join(HOME, ".config/computador-retro/config.json")
TRAVA = os.path.join(HOME, ".config/computador-retro/dock-vigia.pid")
PLANK = ("net.launchpad.plank.dock.settings:"
         "/net/launchpad/plank/docks/dock1/")
INTERVALO = 0.6  # segundos entre olhadas (leve: so xdotool)

# classes que sao a propria tela inicial/moldura, nao um app aberto
CLASSES_IGNORADAS = {
    "plank", "xfce4-panel", "xfdesktop", "xfce4-notifyd", "xfwm4",
    "gala", "mutter", "conky", "tint2", "polybar", "ulauncher",
    "albert", "rofi", "dunst", "notify-osd",
}
# Janelas do primeiro uso NAO escondem a Dock (correcao
# 2026-12-26, PC real: setup + Configurar Muse abertos no login
# escondiam a Dock e o Gustavo achou que ela nao tinha subido).
TITULOS_IGNORADOS = {
    "plank", "dock", "xfce4-panel", "área de trabalho", "desktop",
    "barra de menus", "ilha dinâmica", "spotlight", "tela de início",
    "!menu", "configuração inicial", "configurar muse",
    "ias na nuvem do muse", "sombra da janela",
    # lateral das Areas de Trabalho e tela de instalacao sao
    # camada do sistema, nao app na frente (janelas_divididas
    # ja ignorava a lateral; aqui ela escondia a Dock da
    # tela inicial se ficasse mapeada, 2026-12-26 17:44)
    "áreas de trabalho", "instalando o computador retrô",
}
TIPOS_IGNORADOS = ("_NET_WM_WINDOW_TYPE_DOCK",
                   "_NET_WM_WINDOW_TYPE_DESKTOP",
                   "_NET_WM_WINDOW_TYPE_TOOLBAR",
                   "_NET_WM_WINDOW_TYPE_MENU",
                   "_NET_WM_WINDOW_TYPE_SPLASH",
                   "_NET_WM_WINDOW_TYPE_NOTIFICATION")


_config_cache = {"marca": None, "cfg": {}}


def _ler_config_seguro():
    # cortada/tipo errado: copia boa .bak vale, nunca lista
    try:
        sys.path.insert(0, os.path.dirname(
            os.path.abspath(__file__)))
        from configuracoes import ler_json_seguro
        cfg = ler_json_seguro(CONFIG, {})
    except Exception:
        cfg = {}
    return cfg if isinstance(cfg, dict) else {}


def ler_config():
    """Config com cache por data+tamanho: o daemon olha a cada
    0,6 s e nao precisa reler/reinterpretar o JSON se nada mudou
    (mesmo truque da Ilha). Editar o arquivo invalida sozinho."""
    if os.environ.get("COMPUTADOR_RETRO_VIGIA_SEM_CACHE") == "1":
        return _ler_config_seguro()
    try:
        st = os.stat(CONFIG)
        marca = (st.st_mtime_ns, st.st_size)
    except Exception:
        marca = None
    if marca is not None and marca == _config_cache["marca"]:
        return _config_cache["cfg"]
    cfg = _ler_config_seguro()
    _config_cache["marca"] = marca
    _config_cache["cfg"] = cfg
    return cfg


def _eh_minimizada(titulo, estados):
    """Janela minimizada: app de fora o xfwm4 marca
    _NET_WM_STATE_HIDDEN e desmapeia; app do Retro vira a
    pilula de restaurar, cujo titulo e "<app> (minimizada)".
    Minimizado continua aberto (pontinho da Dock aceso, igual
    ao Mac), mas nao e app na frente: nao esconde a Dock da
    tela inicial (2026-12-26 noite, PC real: minimizar apagava
    o pontinho como se o app tivesse fechado)."""
    return ("_NET_WM_STATE_HIDDEN" in (estados or [])
            or (titulo or "").strip().lower()
            .endswith("(minimizada)"))


def decidir_modo(janelas_app, cfg):
    """Puro/testavel: lista de janelas de app abertas + config -> hide-mode."""
    if not cfg.get("dock_visivel", True):
        return "auto"
    if not cfg.get("dock_tela_inicial", True):
        return "auto"
    na_frente = [j for j in janelas_app or []
                 if not j.get("minimizada")]
    return "none" if not na_frente else "auto"


def _rodar(cmd, timeout=3):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def _tela():
    saida = _rodar(["xdotool", "getdisplaygeometry"])
    try:
        w, h = saida.split()
        return int(w), int(h)
    except Exception:
        return 0, 0


def _info_xprop(wid):
    """(tipo, estados, wm_state) via xprop; vazio se nao existir.
    wm_state e Normal/Iconic/Withdrawn: e o que separa janela
    minimizada (Iconic, continua aberta) de janela escondida
    auxiliar (Withdrawn) na busca sem --onlyvisible."""
    saida = _rodar(["xprop", "-id", str(wid),
                    "_NET_WM_WINDOW_TYPE", "_NET_WM_STATE",
                    "WM_STATE"])
    tipo, estados, wm_state = "", [], ""
    for linha in saida.splitlines():
        if "_NET_WM_WINDOW_TYPE" in linha and "=" in linha:
            tipo = linha.split("=", 1)[1].strip()
        elif "_NET_WM_STATE" in linha and "=" in linha:
            estados = [e.strip() for e in linha.split("=", 1)[1].split(",")]
        elif "window state:" in linha:
            wm_state = linha.split("window state:", 1)[1].strip()
    return tipo, estados, wm_state


def _janelas_xdotool():
    """Janelas de aplicativos (sem painel/Dock/desktop/ilha),
    incluindo minimizada marcada (pontinho da Dock; ver
    _eh_minimizada). Sem xprop nao da pra separar minimizada de
    auxiliar escondida, entao volta a busca so-visivel antiga.

    Devolve lista de dicts {id, classe, titulo, maximizada,
    tela_cheia, minimizada}.
    """
    import shutil
    busca = ["xdotool", "search", "--name", "."]
    if not shutil.which("xprop"):
        busca.insert(2, "--onlyvisible")
    ids = _rodar(busca)
    if not ids:
        return []
    tela_w, tela_h = _tela()
    apps = []
    for wid in ids.splitlines():
        wid = wid.strip()
        if not wid.isdigit():
            continue
        classe = _rodar(["xdotool", "getwindowclassname", wid]).lower()
        titulo = _rodar(["xdotool", "getwindowname", wid])
        # sem xprop a Dock aparece com classe vazia e titulo "plank"
        # moldura do sistema nao e app aberto: barra, ilha,
        # Spotlight e a propria tela inicial nao escondem a Dock.
        # "!menu" e a janela dos menus de botao direito do Tk
        # (menu da Ilha na tela inicial escondia a Dock, foto
        # 2026-12-21 13:26): menu aberto nao e app aberto.
        if classe in CLASSES_IGNORADAS or \
                titulo.strip().lower() in TITULOS_IGNORADOS:
            continue
        tipo, estados, wm_state = _info_xprop(wid)
        if any(t in tipo for t in TIPOS_IGNORADOS):
            continue
        if "_NET_WM_STATE_SKIP_TASKBAR" in estados and \
                "_NET_WM_STATE_ABOVE" in estados:
            continue  # ilha dinamica / overlays flutuantes
        minimizada = _eh_minimizada(titulo, estados)
        if wm_state and wm_state != "Normal" and not minimizada:
            continue  # Withdrawn/Iconic sem marca: auxiliar
        geo = _rodar(["xdotool", "getwindowgeometry", "--shell", wid])
        valores = {}
        for linha in geo.splitlines():
            if "=" in linha:
                k, _, v = linha.partition("=")
                valores[k.strip()] = v.strip()
        try:
            w, h = int(valores.get("WIDTH", 0)), int(valores.get("HEIGHT", 0))
        except ValueError:
            w = h = 0
        if (w < 40 or h < 40) and not minimizada:
            continue  # janelinha invisivel/auxiliar
        maximizada = ("_NET_WM_STATE_MAXIMIZED_VERT" in estados and
                      "_NET_WM_STATE_MAXIMIZED_HORZ" in estados)
        tela_cheia = "_NET_WM_STATE_FULLSCREEN" in estados
        if not estados and tela_w and tela_h:
            # sem xprop: infere pelo tamanho ocupando (quase) a tela toda
            tela_cheia = w >= tela_w * 0.99 and h >= tela_h * 0.99
            maximizada = w >= tela_w * 0.98 and h >= tela_h * 0.88
        apps.append({"id": wid, "classe": classe, "titulo": titulo,
                     "maximizada": maximizada, "tela_cheia": tela_cheia,
                     "minimizada": minimizada})
    return apps


# --- libX11 direto (sem subprocesso) -------------------------------
_x11 = None        # (lib, display, tela_w, tela_h, atomos)
_x11_falhou = False


def _abrir_x11():
    """Abre a libX11 uma vez por processo; None se nao der."""
    global _x11, _x11_falhou
    if _x11 is not None or _x11_falhou:
        return _x11
    try:
        import ctypes
        lib = ctypes.CDLL("libX11.so.6")
        lib.XOpenDisplay.restype = ctypes.c_void_p
        lib.XOpenDisplay.argtypes = [ctypes.c_char_p]
        # Janela que fecha no meio da varredura nao pode derrubar
        # o vigia: o tratador padrao do Xlib encerra o processo.
        tratador = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p,
                                    ctypes.c_void_p)
        lib._tratador_vigia = tratador(lambda d, e: 0)
        lib.XSetErrorHandler(lib._tratador_vigia)
        disp = lib.XOpenDisplay(None)
        if not disp:
            raise OSError("sem display")
        lib.XDefaultRootWindow.restype = ctypes.c_ulong
        lib.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        lib.XDefaultScreen.restype = ctypes.c_int
        lib.XDefaultScreen.argtypes = [ctypes.c_void_p]
        lib.XDisplayWidth.restype = ctypes.c_int
        lib.XDisplayWidth.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.XDisplayHeight.restype = ctypes.c_int
        lib.XDisplayHeight.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.XInternAtom.restype = ctypes.c_ulong
        lib.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p,
                                    ctypes.c_int]
        lib.XFlush.argtypes = [ctypes.c_void_p]
        lib.XFree.argtypes = [ctypes.c_void_p]
        lib.XQueryTree.restype = ctypes.c_int
        lib.XQueryTree.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),
            ctypes.POINTER(ctypes.c_uint)]
        tela = lib.XDefaultScreen(disp)
        atomos = {nome: lib.XInternAtom(disp, nome.encode(), 0)
                  for nome in ("_NET_CLIENT_LIST", "_NET_WM_NAME",
                               "UTF8_STRING", "_NET_WM_WINDOW_TYPE",
                               "_NET_WM_STATE", "WM_NAME")}
        _x11 = (lib, disp, lib.XDisplayWidth(disp, tela),
                lib.XDisplayHeight(disp, tela), atomos)
    except Exception:
        _x11_falhou = True
        _x11 = None
    return _x11


def _prop_x11(lib, disp, janela, atomo):
    """(tipo, formato, bytes) da propriedade, ou None."""
    import ctypes
    tipo = ctypes.c_ulong()
    formato = ctypes.c_int()
    n = ctypes.c_ulong()
    resto = ctypes.c_ulong()
    dados = ctypes.c_void_p()
    r = lib.XGetWindowProperty(
        disp, janela, atomo, 0, 4096, 0, 0,  # AnyPropertyType
        ctypes.byref(tipo), ctypes.byref(formato),
        ctypes.byref(n), ctypes.byref(resto), ctypes.byref(dados))
    if r != 0 or not dados.value:
        return None
    try:
        # Formato 32 volta como array de long (8 bytes no
        # Linux 64-bit), nao 4: com n*4 a leitura cortava
        # _NET_CLIENT_LIST/_NET_WM_STATE pela metade -- no
        # xfwm4 do PC real o vigia enxergava so metade das
        # janelas e nenhum estado (minimizada/maximizada).
        item = (ctypes.sizeof(ctypes.c_ulong)
                if formato.value == 32 else formato.value // 8)
        tamanho = n.value * item
        return tipo.value, formato.value, \
            ctypes.string_at(dados.value, tamanho)
    finally:
        lib.XFree(dados)


def _nomes_atomos(lib, disp, bruto):
    import ctypes
    nomes = []
    for i in range(0, len(bruto) - 7, 8):
        atomo = int.from_bytes(bruto[i:i + 8], "little")
        if not atomo:
            continue
        ptr = lib.XGetAtomName(disp, atomo)
        if ptr:
            nomes.append(ctypes.cast(ptr, ctypes.c_char_p)
                         .value.decode("utf-8", "replace"))
            lib.XFree(ptr)
    return nomes


def _janelas_x11():
    """Mesma lista/filtro do jeito xdotool, sem processo filho.

    None = libX11 indisponivel (quem chama volta pro antigo).
    """
    aberto = _abrir_x11()
    if aberto is None:
        return None
    import ctypes
    lib, disp, tela_w, tela_h, atomos = aberto
    lib.XGetWindowProperty.restype = ctypes.c_int
    lib.XGetWindowProperty.argtypes = [
        ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong,
        ctypes.c_long, ctypes.c_long, ctypes.c_int, ctypes.c_ulong,
        ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong),
        ctypes.POINTER(ctypes.c_void_p)]
    lib.XGetAtomName.restype = ctypes.c_void_p
    lib.XGetAtomName.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    lib.XFree.argtypes = [ctypes.c_void_p]

    class Atributos(ctypes.Structure):
        _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int),
                    ("width", ctypes.c_int), ("height", ctypes.c_int),
                    ("border_width", ctypes.c_int),
                    ("depth", ctypes.c_int),
                    ("visual", ctypes.c_void_p),
                    ("root", ctypes.c_ulong),
                    ("classe", ctypes.c_int),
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
        # c_void_p, nao c_char_p: com c_char_p o ctypes entrega
        # bytes e o XFree recebe ponteiro errado (crash medido).
        _fields_ = [("res_name", ctypes.c_void_p),
                    ("res_class", ctypes.c_void_p)]

    lib.XGetWindowAttributes.restype = ctypes.c_int
    lib.XGetWindowAttributes.argtypes = [ctypes.c_void_p,
                                         ctypes.c_ulong,
                                         ctypes.POINTER(Atributos)]
    lib.XGetClassHint.restype = ctypes.c_int
    lib.XGetClassHint.argtypes = [ctypes.c_void_p, ctypes.c_ulong,
                                  ctypes.POINTER(ClassHint)]

    raiz = lib.XDefaultRootWindow(disp)
    lista = _prop_x11(lib, disp, raiz, atomos["_NET_CLIENT_LIST"])
    if lista is None:
        # Sem gerenciador de janelas (Xvfb pelado): varre a raiz.
        filhos = ctypes.POINTER(ctypes.c_ulong)()
        n = ctypes.c_uint()
        pai = ctypes.c_ulong()
        if not lib.XQueryTree(disp, raiz, ctypes.byref(pai),
                              ctypes.byref(pai),
                              ctypes.byref(filhos),
                              ctypes.byref(n)):
            return None
        ids = [filhos[i] for i in range(n.value)]
        if filhos:
            lib.XFree(filhos)
    else:
        bruto = lista[2]
        ids = [int.from_bytes(bruto[i:i + 8], "little")
               for i in range(0, len(bruto) - 7, 8)]

    apps = []
    for wid in ids:
        atr = Atributos()
        if not lib.XGetWindowAttributes(disp, wid,
                                        ctypes.byref(atr)):
            continue
        # Nao-viewable nao sai ja: minimizada de app de fora e
        # desmapeada pelo xfwm4, mas continua aberta (pontinho
        # da Dock). Quem decide e _eh_minimizada, depois de ler
        # titulo/estados; auxiliar escondida continua fora.
        titulo = ""
        for nome_atomo in ("_NET_WM_NAME", "WM_NAME"):
            prop = _prop_x11(lib, disp, wid, atomos[nome_atomo])
            if prop and prop[2]:
                titulo = prop[2].split(b"\x00")[0].decode(
                    "utf-8", "replace")
                break
        if not titulo:
            continue  # xdotool --name "." exige nome
        dica = ClassHint()
        classe = ""
        if lib.XGetClassHint(disp, wid, ctypes.byref(dica)):
            if dica.res_class:
                classe = ctypes.cast(
                    dica.res_class, ctypes.c_char_p).value.decode(
                    "utf-8", "replace").lower()
            if dica.res_name:
                lib.XFree(dica.res_name)
            if dica.res_class:
                lib.XFree(dica.res_class)
        if classe in CLASSES_IGNORADAS or \
                titulo.strip().lower() in TITULOS_IGNORADOS:
            continue
        tipos = []
        prop = _prop_x11(lib, disp, wid,
                         atomos["_NET_WM_WINDOW_TYPE"])
        if prop:
            tipos = _nomes_atomos(lib, disp, prop[2])
        if any(t in TIPOS_IGNORADOS for t in tipos):
            continue
        estados = []
        prop = _prop_x11(lib, disp, wid, atomos["_NET_WM_STATE"])
        if prop:
            estados = _nomes_atomos(lib, disp, prop[2])
        if "_NET_WM_STATE_SKIP_TASKBAR" in estados and \
                "_NET_WM_STATE_ABOVE" in estados:
            continue  # ilha dinamica / overlays flutuantes
        minimizada = _eh_minimizada(titulo, estados)
        if atr.map_state != 2 and not minimizada:
            continue  # escondida e nao minimizada: auxiliar
        w, h = atr.width, atr.height
        if (w < 40 or h < 40) and not minimizada:
            continue  # janelinha invisivel/auxiliar
        maximizada = ("_NET_WM_STATE_MAXIMIZED_VERT" in estados and
                      "_NET_WM_STATE_MAXIMIZED_HORZ" in estados)
        tela_cheia = "_NET_WM_STATE_FULLSCREEN" in estados
        if not estados and tela_w and tela_h:
            tela_cheia = w >= tela_w * 0.99 and h >= tela_h * 0.99
            maximizada = w >= tela_w * 0.98 and h >= tela_h * 0.88
        apps.append({"id": str(wid), "classe": classe,
                     "titulo": titulo, "maximizada": maximizada,
                     "tela_cheia": tela_cheia,
                     "minimizada": minimizada})
    lib.XFlush(disp)
    return apps


def janelas_de_app():
    """Janelas de aplicativos (sem painel/Dock/desktop/ilha),
    incluindo minimizada com "minimizada": True (aberta pro
    pontinho da Dock, fora da frente pra nao esconder a Dock).

    Devolve lista de dicts {id, classe, titulo, maximizada,
    tela_cheia, minimizada}. libX11 direto; xdotool/xprop so
    se a lib nao abrir.
    """
    if os.environ.get("COMPUTADOR_RETRO_VIGIA_XDOTOOL") != "1":
        try:
            apps = _janelas_x11()
        except Exception:
            apps = None
        if apps is not None:
            return apps
    return _janelas_xdotool()

# Ultimo hide-mode que este processo conferiu/aplicou. O daemon
# olha a cada 0,6 s; antes cada olhada nascia um `gsettings get`
# (processo filho) mesmo sem nada mudar: medido 2026-12-24,
# 4,76 ms/olhada = ~28,6 s de CPU de filhos por hora parado
# nesta maquina, bem pior no Core 2 Duo/UTM SE. Agora o modo
# conhecido vale da memoria e o gsettings so e conferido de
# novo a cada RECONFERIR s (se alguem mudar por fora, corrige)
# ou quando o modo decidido muda.
RECONFERIR = 60.0
_modo_conhecido = {"modo": None, "quando": 0.0}


def aplicar_modo(modo):
    """So chama o gsettings quando o modo muda (nao fica martelando)."""
    agora = time.monotonic()
    if (os.environ.get("COMPUTADOR_RETRO_VIGIA_SEM_CACHE") != "1"
            and _modo_conhecido["modo"] == modo
            and agora - _modo_conhecido["quando"] < RECONFERIR):
        return False
    atual = _rodar(["gsettings", "get", PLANK, "hide-mode"]).strip("'")
    _modo_conhecido["quando"] = agora
    if atual == modo:
        _modo_conhecido["modo"] = modo
        return False
    _rodar(["gsettings", "set", PLANK, "hide-mode", modo])
    if modo == "auto":
        # escondida, mas volta na hora com o mouse bem embaixo
        _rodar(["gsettings", "set", PLANK, "unhide-delay", "0"])
        _rodar(["gsettings", "set", PLANK, "hide-delay", "350"])
    _modo_conhecido["modo"] = modo
    return True


def passo():
    cfg = ler_config()
    apps = janelas_de_app()
    modo = decidir_modo(apps, cfg)
    aplicar_modo(modo)
    return modo, apps, cfg


_trava_fd = None

def _instancia_unica():
    """Um vigia so. Anti-bug 2026-12-26 (noite, PC real): a
    trava antiga so lia o pidfile e fazia os.kill(pid, 0) --
    depois de reiniciar, o pid velho reusado por outro
    programa barrava o vigia pra sempre em silencio, e dois
    lancamentos juntos passavam os dois. Agora e flock
    segurado a vida toda, igual Ilha/barra/guardião: quem
    perde sai, o kernel solta se morrer, pid reusado nao
    barra ninguem; espera curta pro relancamento imediato."""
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
    if "--status" in sys.argv:
        modo, apps, cfg = passo()
        print("config:", {k: cfg.get(k, True) for k in
                          ("dock_visivel", "dock_tela_inicial")})
        print("janelas de app abertas:", len(apps))
        for a in apps:
            print(" -", a["classe"] or "?", "|", a["titulo"][:60],
                  "| maximizada" if a["maximizada"] else "",
                  "| tela cheia" if a["tela_cheia"] else "",
                  "| minimizada" if a.get("minimizada") else "")
        print("hide-mode decidido:", modo,
              "(none = Dock aberta na tela inicial)" if modo == "none"
              else "(auto = escondida, mouse embaixo mostra)")
        return
    if "--once" in sys.argv:
        passo()
        return
    if not _instancia_unica():
        return
    while True:
        try:
            passo()
        except Exception:
            pass  # nunca derruba a sessao por causa da Dock
        time.sleep(INTERVALO)


if __name__ == "__main__":
    main()
