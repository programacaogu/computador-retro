#!/usr/bin/env python3
"""Áreas de trabalho (pedido do Gustavo, 2026-12-25 01:02).

Cada área guarda os seus apps/janelas (posição e tamanho), o seu
papel de parede e a sua configuração (aparência, cor de destaque,
Ilha, Dock, janelas divididas...). Ctrl+T mostra as áreas numa
lateral esquerda branca; clicar numa área troca na hora: as
janelas da área atual somem (continuam abertas, sem fechar nada),
as da outra voltam no lugar salvo, e o papel de parede e a
configuração dela voltam junto. Dá pra criar, renomear e apagar
área na própria lateral (apagar não fecha app: as janelas dela
passam pra área que ficar). Sem teclado também abre: menu
Janela > Áreas de Trabalho na barra, ou Ajustes > Multitarefa.

Janela nova aberta pertence à área atual. Fechar uma janela tira
ela da área (não reabre sozinha depois). Se o sistema reiniciar,
as áreas, nomes, papéis e configurações continuam salvos e os
apps do Computador Retrô de cada área reabrem ao clicar nela, no
lugar salvo; app de fora (Firefox etc.) não reabre sozinho.

Leve pro Core 2 Duo 2 GB e UTM SE: libX11 direto (mesmo vigia das
janelas divididas), uma olhada a cada 0,35 s, nada de processo
filho. Trocar de área pausa a divisão automática por uns
segundos, pra janela restaurada não ser redividida.

Uso:
  areas_trabalho.py             # daemon (autostart)
  areas_trabalho.py --mostrar   # abre a lateral (sobe o daemon se preciso)
  areas_trabalho.py --alternar  # Ctrl+T pelo terminal
  areas_trabalho.py --status    # áreas salvas e onde cada janela está
"""
import json, os, subprocess, sys, time, uuid

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF_DIR = os.path.join(HOME, ".config/computador-retro")
CONFIG = os.path.join(CONF_DIR, "config.json")
BLOQUEIO = os.path.join(CONF_DIR, "tela-bloqueio.json")
ESTADO = os.path.join(CONF_DIR, "areas-trabalho.json")
COMANDO = os.path.join(CONF_DIR, "areas-comando.json")
TRAVA = os.path.join(CONF_DIR, "areas-trabalho.pid")
PAUSA_DIVISAO = os.path.join(CONF_DIR, "areas-trocando")
INTERVALO_MS = 350
TITULO_LATERAL = "Áreas de trabalho"

# Configuração que é de cada área (o resto — senha, memória
# virtual, atualizações — continua sendo do sistema todo).
CHAVES_AREA = (
    "papel_parede", "aparencia", "liquid_glass", "cor_destaque",
    "tamanho_texto", "ilha_dinamica", "ilha_tamanho", "ilha_posicao",
    "dock_visivel", "dock_tela_inicial", "janelas_divididas",
    "multitarefa", "gestos", "formato_hora", "relogio_segundos",
    "relogio_dia_semana", "relogio_data",
)

# Papéis pra área nova nascer com fundo próprio (mesmos degradês
# da Configuração Inicial/Ajustes, gerados em ~/Pictures).
PAPEIS_NOVOS = [
    ("Maré azul", "mare-azul.jpg", (6, 24, 64), (4, 90, 120)),
    ("Violeta", "violeta.jpg", (26, 10, 58), (84, 30, 120)),
    ("Floresta", "floresta.jpg", (6, 34, 30), (10, 78, 58)),
    ("Pôr do sol", "por-do-sol.jpg", (38, 16, 66), (150, 52, 40)),
    ("Grafite", "grafite.jpg", (16, 16, 22), (52, 54, 66)),
    ("Meia-noite", "meia-noite.jpg", (4, 8, 26), (14, 26, 58)),
    ("Amanhecer rosa", "amanhecer-rosa.jpg", (58, 22, 62),
     (168, 84, 92)),
]


def _ler_json(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, type(padrao)) else padrao
    except Exception:
        return padrao


def _salvar_json(caminho, dados, modo=None):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    tmp = caminho + ".tmp%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    if modo is not None:
        os.chmod(tmp, modo)
    os.replace(tmp, caminho)


def papel_padrao():
    # aurora HQ primeiro: a copia em Pictures pode ser a baixa
    # (630x360) gravada por versao antiga (2026-12-26)
    try:
        from configuracoes import aurora_hq
        from configuracoes import pasta_usuario as _pasta_img
        hq = aurora_hq()
    except Exception:
        hq = os.path.join(PROJ, "assets",
                          "papel-de-parede-aurora-1890.jpg")
    for caminho in (hq,
                    _pasta_img("imagens",
                               "papel-de-parede-aurora.jpg"),
                    os.path.join(HOME, "Pictures",
                                 "papel-de-parede-aurora.jpg"),
                    os.path.join(PROJ, "assets",
                                 "papel-de-parede-aurora.jpg")):
        if os.path.isfile(caminho):
            return caminho
    return ""


def papel_atual_config():
    cfg = _ler_json(CONFIG, {})
    bloq = _ler_json(BLOQUEIO, {})
    for caminho in (cfg.get("papel_parede"), bloq.get("papel_parede")):
        if caminho and os.path.isfile(os.path.expanduser(caminho)):
            return os.path.expanduser(caminho)
    return papel_padrao()


def config_da_area_agora():
    cfg = _ler_json(CONFIG, {})
    return {k: cfg[k] for k in CHAVES_AREA if k in cfg}


def gerar_papel(arquivo, topo, base):
    """Degradê 1920x1200 salvo em Imagens (uma vez só)."""
    from configuracoes import pasta_usuario as _pasta_img
    pasta = _pasta_img("imagens", "computador-retro-papeis")
    caminho = os.path.join(pasta, arquivo)
    if os.path.isfile(caminho):
        return caminho
    try:
        from PIL import Image
        os.makedirs(pasta, exist_ok=True)
        img = Image.new("RGB", (192, 120))
        px = img.load()
        for y in range(120):
            t = y / 119
            cor = tuple(round(topo[i] + (base[i] - topo[i]) * t)
                        for i in range(3))
            for x in range(192):
                px[x, y] = cor
        img.resize((1920, 1200), Image.BICUBIC).save(
            caminho, quality=88)
        return caminho
    except Exception:
        return papel_padrao()


def estado_inicial():
    papel = papel_atual_config()
    cfg = config_da_area_agora()
    cfg.setdefault("papel_parede", papel)
    return {"atual": "area-1", "areas": [{
        "id": "area-1", "nome": "Principal", "papel_parede": papel,
        "config": cfg, "janelas": []}]}


def carregar_estado():
    estado = _ler_json(ESTADO, {})
    areas = estado.get("areas") if isinstance(estado, dict) else None
    if not areas:
        return estado_inicial()
    limpas = []
    for area in areas:
        if not isinstance(area, dict) or not area.get("id"):
            continue
        limpas.append({
            "id": str(area["id"]),
            "nome": str(area.get("nome") or "Área")[:40],
            "papel_parede": area.get("papel_parede") or "",
            "config": area.get("config") or {},
            "janelas": [j for j in area.get("janelas") or []
                        if isinstance(j, dict) and j.get("titulo")],
        })
    if not limpas:
        return estado_inicial()
    atual = estado.get("atual")
    if atual not in [a["id"] for a in limpas]:
        atual = limpas[0]["id"]
    return {"atual": atual, "areas": limpas}


def salvar_estado(estado):
    _salvar_json(ESTADO, estado, modo=0o600)


# --- libX11 (mesma conexão do vigia das janelas divididas) ----------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import janelas_divididas as jd


def _x11():
    aberto = jd._abrir_x11()
    if aberto is None:
        return None
    lib, disp, tela_w, tela_h, atomos = aberto
    if not getattr(lib, "_areas_pronto", False):
        import ctypes
        for nome, args in (
                ("XMapWindow", [ctypes.c_void_p, ctypes.c_ulong]),
                ("XUnmapWindow", [ctypes.c_void_p, ctypes.c_ulong]),
                ("XGrabKey", [ctypes.c_void_p, ctypes.c_int,
                              ctypes.c_uint, ctypes.c_ulong,
                              ctypes.c_int, ctypes.c_int,
                              ctypes.c_int]),
                ("XKeysymToKeycode", [ctypes.c_void_p, ctypes.c_ulong]),
                ("XPending", [ctypes.c_void_p]),
                ("XNextEvent", [ctypes.c_void_p, ctypes.c_void_p]),
        ):
            f = getattr(lib, nome)
            f.restype = ctypes.c_int
            f.argtypes = args
        lib._areas_pronto = True
    return lib, disp, tela_w, tela_h, atomos


def _existe(wid):
    """Janela ainda existe no X (mesmo escondida)?"""
    aberto = _x11()
    if aberto is None:
        return False
    lib, disp, _w, _h, _a = aberto
    import ctypes

    class Atributos(ctypes.Structure):
        _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int),
                    ("width", ctypes.c_int), ("height", ctypes.c_int),
                    ("resto", ctypes.c_char * 200)]

    lib.XGetWindowAttributes.restype = ctypes.c_int
    lib.XGetWindowAttributes.argtypes = [ctypes.c_void_p,
                                         ctypes.c_ulong,
                                         ctypes.POINTER(Atributos)]
    atr = Atributos()
    return bool(lib.XGetWindowAttributes(disp, wid, ctypes.byref(atr)))


def _filhos_da_raiz():
    """(id, titulo, x, y, w, h, visivel) de cada janela da raiz."""
    aberto = _x11()
    if aberto is None:
        return []
    lib, disp, _tw, _th, atomos = aberto
    import ctypes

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

    lib.XGetWindowAttributes.restype = ctypes.c_int
    lib.XGetWindowAttributes.argtypes = [ctypes.c_void_p,
                                         ctypes.c_ulong,
                                         ctypes.POINTER(Atributos)]
    raiz = lib.XDefaultRootWindow(disp)
    filhos = ctypes.POINTER(ctypes.c_ulong)()
    n, pai = ctypes.c_uint(), ctypes.c_ulong()
    saida = []
    if not lib.XQueryTree(disp, raiz, ctypes.byref(pai),
                          ctypes.byref(pai), ctypes.byref(filhos),
                          ctypes.byref(n)):
        return saida
    ids = [filhos[i] for i in range(n.value)]
    if filhos:
        lib.XFree(filhos)
    for wid in ids:
        atr = Atributos()
        if not lib.XGetWindowAttributes(disp, wid, ctypes.byref(atr)):
            continue
        titulo = ""
        for nome in ("_NET_WM_NAME", "WM_NAME"):
            bruto = jd._prop(lib, disp, wid, atomos[nome])
            if bruto:
                titulo = bruto.split(b"\x00")[0].decode(
                    "utf-8", "replace")
                if titulo:
                    break
        saida.append((wid, titulo, atr.x, atr.y, atr.width,
                      atr.height, atr.map_state == 2))
    return saida


def _titulo(wid):
    aberto = _x11()
    if not aberto:
        return ""
    lib, disp, _w, _h, atomos = aberto
    for nome in ("_NET_WM_NAME", "WM_NAME"):
        bruto = jd._prop(lib, disp, wid, atomos[nome])
        if bruto:
            titulo = bruto.split(b"\x00")[0].decode("utf-8", "replace")
            if titulo:
                return titulo
    return ""


def _comando_da_janela(wid):
    """Comando pra reabrir o app depois de reiniciar, só pros apps
    do Computador Retrô (python + script daqui). None pro resto."""
    aberto = _x11()
    if aberto is None:
        return None
    lib, disp, _w, _h, _a = aberto
    import ctypes
    atomo = lib.XInternAtom(disp, b"_NET_WM_PID", 0)
    bruto = jd._prop(lib, disp, wid, atomo)
    if not bruto or len(bruto) < 4:
        return None
    pid = int.from_bytes(bruto[:4], "little")
    try:
        with open("/proc/%d/cmdline" % pid, "rb") as f:
            partes = [p.decode("utf-8", "replace")
                      for p in f.read().split(b"\x00") if p]
    except Exception:
        return None
    if len(partes) < 2 or "python" not in os.path.basename(partes[0]):
        return None
    script = partes[1]
    if not (script.startswith(os.path.join(PROJ, "apps") + os.sep)
            and script.endswith(".py")):
        return None
    if os.path.basename(script) in ("areas_trabalho.py",
                                    "janelas_divididas.py",
                                    "dock_vidro.py", "ilha.py",
                                    "barra_menus.py",
                                    "tela_inicial.py"):
        return None
    return [sys.executable, script] + partes[2:]


class Areas:
    """O coração: quem pertence a qual área, trocar, criar, apagar.

    dono: {id da janela X: id da área} — só em memória; o que fica
    salvo é a lista de janelas de cada área (título, lugar, tamanho
    e, pros apps daqui, o comando pra reabrir depois de reiniciar).
    """

    def __init__(self):
        self.estado = carregar_estado()
        self.dono = {}
        self.minimizadas = set()  # voltam minimizadas, não abertas
        self.sombra_de = {}       # janela -> sombra dela
        self.pilulas = {}         # área -> [pílulas de minimizado]
        self.sombras_area = {}    # área -> [sombras das janelas dela]
        self._manter_sombras = False
        self.primeira = True
        self.trocando_ate = 0.0
        self.aplicando_ate = 0.0
        self.sujo = False
        self.ultima_gravacao = 0.0
        self._config_marca = self._marca_config()
        self.pendentes = []       # reabertos esperando o lugar salvo

    # -- consultas ---------------------------------------------------
    def area(self, area_id=None):
        alvo = area_id or self.estado["atual"]
        for area in self.estado["areas"]:
            if area["id"] == alvo:
                return area
        return self.estado["areas"][0]

    def _marca_config(self):
        try:
            st = os.stat(CONFIG)
            return (st.st_mtime_ns, st.st_size)
        except Exception:
            return None

    def _gravar(self, agora=False):
        if not agora and time.monotonic() - self.ultima_gravacao < 1.5:
            self.sujo = True
            return
        salvar_estado(self.estado)
        self.sujo = False
        self.ultima_gravacao = time.monotonic()

    # -- configuração e papel de parede da área ----------------------
    def guardar_config_atual(self):
        """A configuração de agora é da área atual: guarda nela."""
        area = self.area()
        cfg = config_da_area_agora()
        if cfg:
            area["config"] = cfg
        papel = cfg.get("papel_parede") or papel_atual_config()
        if papel:
            area["papel_parede"] = papel
            area["config"]["papel_parede"] = papel

    def aplicar_area(self, area):
        """Põe a configuração e o papel desta área valendo agora."""
        self.aplicando_ate = time.monotonic() + 2.0
        cfg = _ler_json(CONFIG, {})
        for chave, valor in (area.get("config") or {}).items():
            if chave in CHAVES_AREA:
                cfg[chave] = valor
        papel = area.get("papel_parede") or cfg.get("papel_parede") \
            or papel_padrao()
        if papel:
            cfg["papel_parede"] = papel
        _salvar_json(CONFIG, cfg)
        if papel:
            bloq = _ler_json(BLOQUEIO, {})
            bloq["papel_parede"] = papel
            _salvar_json(BLOQUEIO, bloq)
            if _which_xfconf():
                for monitor in ("monitor0", "monitor1",
                                "monitorVirtual-1"):
                    try:
                        subprocess.run(
                            ["xfconf-query", "-c", "xfce4-desktop",
                             "-p", "/backdrop/screen0/%s/workspace0/"
                             "last-image" % monitor, "-n", "-t",
                             "string", "-s", papel],
                            capture_output=True, timeout=3)
                    except Exception:
                        pass
        self._config_marca = self._marca_config()

    # -- janelas ------------------------------------------------------
    def _descritor(self, jan):
        return {"titulo": jan["titulo"], "classe": jan.get("classe", ""),
                "x": jan["x"], "y": jan["y"], "w": jan["w"],
                "h": jan["h"],
                "comando": _comando_da_janela(jan["id"])}

    def _sincronizar_descritores(self, visiveis):
        """Lista salva de cada área = janelas vivas dela agora.
        Área escondida mantém a lista (as janelas estão vivas,
        só não estão na tela); janela que morreu sai da lista."""
        por_area = {}
        for jan in visiveis:
            dono = self.dono.get(jan["id"])
            if dono:
                por_area.setdefault(dono, []).append(jan)
        for area in self.estado["areas"]:
            if area["id"] == self.estado["atual"]:
                novas = []
                antigos = {(j["titulo"], i): j for i, j in
                           enumerate(area["janelas"])}
                for jan in por_area.get(area["id"], []):
                    desc = self._descritor(jan)
                    if not desc["comando"]:
                        # mantém o comando conhecido de antes
                        for (titulo, _i), velho in antigos.items():
                            if titulo == desc["titulo"] \
                                    and velho.get("comando"):
                                desc["comando"] = velho["comando"]
                                break
                    novas.append(desc)
                # minimizada continua na lista da área (com o
                # lugar salvo), só não está na tela agora
                titulos_novos = [d["titulo"] for d in novas]
                for wid in self.minimizadas:
                    if self.dono.get(wid) != area["id"]:
                        continue
                    titulo = _titulo(wid)
                    for velho in area["janelas"]:
                        if velho["titulo"] == titulo \
                                and titulo not in titulos_novos:
                            novas.append(velho)
                            titulos_novos.append(titulo)
                            break
                if novas != area["janelas"]:
                    area["janelas"] = novas
                    self.sujo = True
            else:
                # escondida: só tira quem morreu de verdade
                vivas = [j for j in area["janelas"]
                         if any(self.dono.get(w) == area["id"]
                                and _existe(w) for w in list(self.dono))
                         or j.get("comando")]
                # sem janela viva rastreada, a lista é a receita
                # pra reabrir depois de reiniciar: não mexe
                if any(d == area["id"] for d in self.dono.values()):
                    titulos_vivos = set()
                    for wid, dono in list(self.dono.items()):
                        if dono != area["id"]:
                            continue
                        if _existe(wid):
                            titulos_vivos.add(wid)
                        else:
                            del self.dono[wid]
                            self.sombra_de.pop(wid, None)
                    if len(titulos_vivos) < len(area["janelas"]):
                        # alguma fechou escondida (crash/guardiao):
                        # a lista encolhe na próxima troca, quando
                        # dá pra conferir título a título
                        pass

    def passo(self):
        """Uma olhada: janela nova entra na área atual, fechada sai,
        configuração mexida nos Ajustes fica guardada na área."""
        jans = jd.janelas()
        if jans is None:
            return
        jans = [j for j in jans if j["titulo"] != TITULO_LATERAL]
        agora = time.monotonic()
        ids = [j["id"] for j in jans]
        for jan in jans:
            dono = self.dono.get(jan["id"])
            if dono is None:
                self.dono[jan["id"]] = self.estado["atual"]
                self._restaurar_lugar(jan)
            elif dono != self.estado["atual"] \
                    and agora > self.trocando_ate:
                # apareceu na tela estando em outra área (pílula de
                # minimizado clicada, por exemplo): veio pra cá
                self.dono[jan["id"]] = self.estado["atual"]
        # fechou estando visível na área atual: sai da lista;
        # minimizada (existe, fora da tela) fica, marcada
        for wid, dono in list(self.dono.items()):
            if dono != self.estado["atual"] or agora <= self.trocando_ate:
                continue
            if wid in ids:
                self.minimizadas.discard(wid)
            elif _existe(wid):
                self.minimizadas.add(wid)
            else:
                del self.dono[wid]
                self.sombra_de.pop(wid, None)
                self.minimizadas.discard(wid)
        self._sincronizar_descritores(jans)
        # configuração mudou (Ajustes): é da área atual
        marca = self._marca_config()
        if marca != self._config_marca and agora > self.aplicando_ate:
            self._config_marca = marca
            self.guardar_config_atual()
            self.sujo = True
        if self.sujo:
            self._gravar()
        self.primeira = False

    def _restaurar_lugar(self, jan):
        """App reaberto depois de reiniciar volta pro lugar salvo."""
        for pendente in list(self.pendentes):
            if pendente["titulo"] == jan["titulo"] \
                    and pendente["area"] == self.estado["atual"]:
                self.pendentes.remove(pendente)
                aberto = _x11()
                if aberto:
                    lib, disp, _w, _h, _a = aberto
                    lib.XMoveResizeWindow(
                        disp, jan["id"], pendente["x"], pendente["y"],
                        pendente["w"], pendente["h"])
                    lib.XRaiseWindow(disp, jan["id"])
                    lib.XFlush(disp)
                return

    def _sombras_visiveis(self):
        return [(wid, x, y, w, h)
                for wid, titulo, x, y, w, h, visivel
                in _filhos_da_raiz()
                if visivel and titulo == "Sombra da janela"]

    def _esconder(self, wid, jan=None):
        aberto = _x11()
        if not aberto:
            return
        lib, disp, _w, _h, _a = aberto
        lib.XUnmapWindow(disp, wid)
        lib.XFlush(disp)

    def _mostrar(self, wid, desc=None):
        aberto = _x11()
        if not aberto:
            return
        lib, disp, _w, _h, _a = aberto
        lib.XMapWindow(disp, wid)
        if desc:
            lib.XMoveResizeWindow(disp, wid, desc["x"], desc["y"],
                                  desc["w"], desc["h"])
        lib.XRaiseWindow(disp, wid)
        lib.XFlush(disp)

    def _pilulas_da_tela(self):
        """Pílulas de minimizado (janelinha embaixo, à esquerda)."""
        aberto = _x11()
        if not aberto:
            return []
        _lib, _disp, _tw, tela_h, _a = aberto
        return [wid for wid, titulo, x, y, w, h, visivel
                in _filhos_da_raiz()
                if visivel and x < 70 and 26 <= h <= 52
                and y > tela_h - 170 and w < 420
                and titulo not in ("Dock", "Ilha Dinâmica",
                                   "Barra de menus", TITULO_LATERAL)]

    def trocar(self, area_id):
        """Troca de área de verdade: esconde as janelas da atual,
        mostra as da outra no lugar salvo, papel e config dela."""
        if area_id == self.estado["atual"]:
            return False
        destino = self.area(area_id)
        if destino["id"] != area_id:
            return False
        self.guardar_config_atual()
        jans = {j["id"]: j for j in (jd.janelas() or [])
                if j["titulo"] != TITULO_LATERAL}
        self._sincronizar_descritores(list(jans.values()))
        # pausa a divisão automática: janela restaurada não é
        # janela nova abrindo, é a mesma voltando
        self.trocando_ate = time.monotonic() + 3.0
        _pausar_divisao(4.0)
        origem_id = self.estado["atual"]
        # pílulas de minimizado da origem somem com ela
        aberto = _x11()
        pilulas = self._pilulas_da_tela()
        if pilulas and aberto:
            self.pilulas[origem_id] = pilulas
            lib, disp, _w, _h, _a = aberto
            for pid in pilulas:
                lib.XUnmapWindow(disp, pid)
            lib.XFlush(disp)
        # sombras: as visíveis são das janelas da área que sai
        # (casar sombra com janela pela geometria falha quando a
        # sombra ficou deslocada; em grupo não sobra órfã na tela)
        sombras = [sid for sid, _x, _y, _w, _h
                   in self._sombras_visiveis()]
        if self._manter_sombras:
            # apagar a área atual: os apps ficam, as sombras também
            self.sombras_area.setdefault(area_id, []).extend(
                [sid for sid in sombras
                 if sid not in self.sombras_area.get(area_id, [])])
            self._manter_sombras = False
        elif sombras:
            self.sombras_area[origem_id] = sombras
            if aberto:
                lib, disp, _w, _h, _a = aberto
                for sid in sombras:
                    lib.XUnmapWindow(disp, sid)
                lib.XFlush(disp)
        visiveis_raiz = {wid for wid, _t, _x, _y, _w, _h, vis
                         in _filhos_da_raiz() if vis}
        for wid, dono in list(self.dono.items()):
            if dono != origem_id:
                continue
            if wid in jans:
                self._esconder(wid, jans[wid])
            elif wid in visiveis_raiz and wid not in self.minimizadas:
                self._esconder(wid)  # tela cheia e afins
        self.estado["atual"] = area_id
        # mostra as do destino que continuam vivas
        desc_por_titulo = {}
        for desc in destino["janelas"]:
            desc_por_titulo.setdefault(desc["titulo"], []).append(desc)
        mostradas = set()
        for wid, dono in list(self.dono.items()):
            if dono != area_id:
                continue
            if not _existe(wid):
                del self.dono[wid]
                self.sombra_de.pop(wid, None)
                continue
            if wid in self.minimizadas:
                # estava minimizada: continua minimizada (a
                # pílula dela volta logo abaixo)
                lista = desc_por_titulo.get(_titulo(wid)) or []
                if lista:
                    mostradas.add(id(lista.pop(0)))
                continue
            desc = None
            lista = desc_por_titulo.get(_titulo(wid)) or []
            if lista:
                desc = lista.pop(0)
                mostradas.add(id(desc))
            self._mostrar(wid, desc)
        # sombras do destino voltam com as janelas dele
        if aberto:
            lib, disp, _w, _h, _a = aberto
            for sid in self.sombras_area.get(area_id, []):
                if _existe(sid):
                    lib.XMapWindow(disp, sid)
            lib.XFlush(disp)
        # pílulas do destino voltam
        if aberto:
            lib, disp, _w, _h, _a = aberto
            for pid in self.pilulas.pop(area_id, []):
                if _existe(pid):
                    lib.XMapWindow(disp, pid)
            lib.XFlush(disp)
        # descritor sem janela viva = app que fechou com o sistema
        # (reiniciou): reabre os daqui, no lugar salvo
        vivos = sum(1 for d in self.dono.values() if d == area_id)
        if vivos < len(destino["janelas"]):
            for desc in destino["janelas"]:
                if id(desc) in mostradas:
                    continue
                comando = desc.get("comando")
                if comando:
                    self.pendentes.append(
                        {"titulo": desc["titulo"], "area": area_id,
                         "x": desc["x"], "y": desc["y"],
                         "w": desc["w"], "h": desc["h"]})
                    try:
                        subprocess.Popen(
                            comando, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            start_new_session=True)
                    except Exception:
                        pass
            if self.pendentes:
                _pausar_divisao(6.0)
                self.trocando_ate = time.monotonic() + 5.0
        self.aplicar_area(destino)
        self._gravar(agora=True)
        return True

    def criar(self):
        """Área nova, vazia, com fundo próprio; já troca pra ela."""
        self.guardar_config_atual()
        numeros = [a["nome"] for a in self.estado["areas"]]
        n = len(self.estado["areas"]) + 1
        while "Área %d" % n in numeros:
            n += 1
        usados = {a.get("papel_parede")
                  for a in self.estado["areas"]}
        papel = None
        for _nome, arquivo, topo, base in PAPEIS_NOVOS:
            from configuracoes import pasta_usuario as _pasta_img
            candidato = _pasta_img(
                "imagens", "computador-retro-papeis", arquivo)
            if candidato not in usados:
                papel = gerar_papel(arquivo, topo, base)
                break
        if not papel:
            papel = papel_atual_config()
        cfg = dict(self.area().get("config") or {})
        cfg["papel_parede"] = papel
        nova = {"id": "area-" + uuid.uuid4().hex[:8],
                "nome": "Área %d" % n, "papel_parede": papel,
                "config": cfg, "janelas": []}
        self.estado["areas"].append(nova)
        self._gravar(agora=True)
        self.trocar(nova["id"])
        return nova

    def renomear(self, area_id, nome):
        nome = (nome or "").strip()[:40]
        if not nome:
            return False
        self.area(area_id)["nome"] = nome
        self._gravar(agora=True)
        return True

    def apagar(self, area_id):
        """Apaga a área sem fechar app: as janelas dela passam pra
        área que ficar (e aparecem se ela for a atual)."""
        if len(self.estado["areas"]) <= 1:
            return False
        alvo = self.area(area_id)
        if alvo["id"] != area_id:
            return False
        restantes = [a for a in self.estado["areas"]
                     if a["id"] != area_id]
        herdeira = restantes[0]
        for wid, dono in list(self.dono.items()):
            if dono == area_id:
                self.dono[wid] = herdeira["id"]
        herdeira["janelas"] = (herdeira["janelas"]
                               + alvo["janelas"])
        era_atual = self.estado["atual"] == area_id
        self.estado["areas"] = restantes
        if era_atual:
            self._manter_sombras = True
            # troca pra herdeira mostrando tudo que herdou
            self.estado["atual"] = area_id  # trocar() parte daqui
            self.estado["areas"].append(alvo)
            ok = self.trocar(herdeira["id"])
            self.estado["areas"] = [a for a in self.estado["areas"]
                                    if a["id"] != area_id]
            self._gravar(agora=True)
            return ok
        self._gravar(agora=True)
        return True


def _which_xfconf():
    for pasta in os.environ.get("PATH", "").split(os.pathsep):
        if os.path.isfile(os.path.join(pasta, "xfconf-query")):
            return True
    return False


def _pausar_divisao(segundos):
    try:
        os.makedirs(CONF_DIR, exist_ok=True)
        with open(PAUSA_DIVISAO, "w", encoding="utf-8") as f:
            f.write(str(time.time() + segundos))
    except Exception:
        pass


# --- lateral esquerda (Ctrl+T) ---------------------------------------
# Polimento visual 2026-12-25 (ordem do Gustavo 02:27: so visual).
# Painel de vidro arredondado (raio 26, escala das janelas), cartoes
# com miniatura do papel de parede em proporcao de tela, anel azul na
# area atual, hover/apertado, botoes em pilula desenhados, nome longo
# truncado com reticencias e altura conforme o numero de areas (uma
# area so nao vira uma laje vazia). Liquid Glass so aqui dentro.
# Leve pro Core 2 Duo/UTM SE: imagens desenhadas em 2x com cache,
# redesenho so no hover/clique/rolagem, nenhum processo filho.
# Comportamento igual: clicar troca sem fechar app, criar/renomear/
# apagar os mesmos. Bugs visuais corrigidos no caminho: clique fora
# nao fechava, roda do mouse nao rolava a lista, area nova nascia
# escondida embaixo da lista, texto de confirmar apagar estourava
# dos dois lados e nome longo cortava seco na borda do cartao.
_MINI_CACHE = {}
_E = 2  # supersample do desenho


def _miniatura_pil(caminho, larg=272, alt=152):
    """Foto do papel de parede em proporcao de tela (corta o centro,
    nao estica), com cache por arquivo+data."""
    try:
        marca = os.stat(caminho).st_mtime_ns
    except Exception:
        marca = 0
    chave = (caminho, marca, larg, alt)
    if chave in _MINI_CACHE:
        return _MINI_CACHE[chave]
    from PIL import Image
    try:
        img = Image.open(caminho).convert("RGB")
    except Exception:
        img = Image.new("RGB", (larg, alt), (22, 40, 63))
    escala = max(larg / img.width, alt / img.height)
    img = img.resize((round(img.width * escala) + 1,
                      round(img.height * escala) + 1), Image.LANCZOS)
    x = (img.width - larg) // 2
    y = (img.height - alt) // 2
    img = img.crop((x, y, x + larg, y + alt))
    if len(_MINI_CACHE) > 24:
        _MINI_CACHE.clear()
    _MINI_CACHE[chave] = img
    return img


def _truncar(d, texto, fonte, larg_max):
    """Corta com reticencias medindo na fonte de verdade."""
    if d.textlength(texto, font=fonte) <= larg_max:
        return texto
    while texto and d.textlength(texto + "…", font=fonte) > larg_max:
        texto = texto[:-1]
    return texto.rstrip() + "…"


class Lateral:
    """Painel de vidro flutuando na esquerda, igual MacBook: cada
    area e um cartao com a foto do fundo dela (e as janelinhas dela
    por cima, no lugar salvo), nome e quantos apps estao nela.
    Clicar troca; embaixo, criar/renomear/apagar a area atual."""

    LARGURA = 324
    RAIO = 26
    MARGEM = 18
    CARTAO_W = LARGURA - 2 * MARGEM          # 288
    MINI_W, MINI_H = 272, 152                # proporcao de tela
    CARTAO_H = 222
    GAP = 12
    LISTA_Y = 82
    X, Y = 16, 48

    def __init__(self, raiz, areas):
        import tkinter as tk
        self.tk = tk
        self.raiz = raiz
        self.areas = areas
        self.confirmando_apagar = False
        self.rolagem = 0
        self._cache = {}
        self._fundo_cache = {}
        self._zonas = []
        self._cartoes = []        # (item, y_base, area)
        self._hover = None
        self._apertado = None
        self._arrastando = None
        self._redesenhou_em = 0.0
        self._entrada_area = None
        self._entrada_texto = ""
        self.altura = 0
        self.lista_h = 0
        self.tela_w = raiz.winfo_screenwidth()
        self.tela_h = raiz.winfo_screenheight()
        jan = tk.Toplevel(raiz)
        jan.title(TITULO_LATERAL)
        jan.overrideredirect(True)
        jan.attributes("-topmost", True)
        jan.configure(bg="#f4f4f8")
        self.jan = jan
        # sombra macia atras (com compositor) ou fio de contorno
        # (sem): mesmo cuidado das janelas em macbook.py
        self.sombra = tk.Toplevel(raiz)
        self.sombra.title("Sombra da janela")
        self.sombra.overrideredirect(True)
        try:
            from macbook import _tem_compositor
            self._com_comp = _tem_compositor()
        except Exception:
            self._com_comp = False
        if self._com_comp:
            self.sombra.configure(bg="#0b1526")
            try:
                self.sombra.attributes("-alpha", 0.16)
            except Exception:
                pass
        else:
            self.sombra.configure(bg="#9aa7bd")
        self.canvas = tk.Canvas(jan, width=self.LARGURA, height=400,
                                bg="#f4f4f8", highlightthickness=0,
                                bd=0, cursor="arrow")
        self.canvas.pack(fill="both", expand=True)
        jan.bind("<Escape>", lambda e: self.fechar())
        jan.bind("<FocusOut>", self._perdeu_foco)
        c = self.canvas
        c.bind("<Motion>", self._mover)
        c.bind("<Leave>", lambda e: self._definir_hover(None))
        c.bind("<Button-1>", self._pressionar)
        c.bind("<ButtonRelease-1>", self._soltar)
        c.bind("<Button-4>", lambda e: self._rolar(-56))
        c.bind("<Button-5>", lambda e: self._rolar(56))
        c.bind("<MouseWheel>",
               lambda e: self._rolar(-56 if e.delta > 0 else 56))
        self._botao_antes = False
        jan.withdraw()
        self.sombra.withdraw()
        self.desenhar(rolar_atual=True)
        self.sombra.deiconify()
        jan.deiconify()
        self.sombra.lower(jan)
        jan.lift()
        try:
            jan.focus_force()
        except Exception:
            pass
        self._abrir_vigia_clique()
        self.raiz.after(140, self._vigiar_clique_fora)

    def _abrir_vigia_clique(self):
        """Conexao X propria ouvindo XI_RawButtonPress: o clique
        fora chega como evento mesmo se for rapidinho (sondar o
        botao a cada 90 ms perdia clique curto). Sem libXi, cai
        pra sondagem do botao."""
        self._vigia_disp = None
        try:
            import ctypes
            x11 = ctypes.CDLL("libX11.so.6")
            xi = ctypes.CDLL("libXi.so.6")
            VP, UL, IN = ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int
            x11.XOpenDisplay.restype = VP
            x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
            disp = x11.XOpenDisplay(None)
            if not disp:
                return
            x11.XDefaultRootWindow.restype = UL
            x11.XDefaultRootWindow.argtypes = [VP]
            raiz = x11.XDefaultRootWindow(disp)

            class Mascara(ctypes.Structure):
                _fields_ = [("deviceid", IN), ("mask_len", IN),
                            ("mask", ctypes.POINTER(ctypes.c_ubyte))]

            mascara = (ctypes.c_ubyte * 4)()
            mascara[1] = 1 << (15 - 8)  # XI_RawButtonPress
            m = Mascara(1, 4, mascara)  # XIAllMasterDevices
            xi.XISelectEvents.argtypes = [VP, UL,
                                          ctypes.POINTER(Mascara), IN]
            if xi.XISelectEvents(disp, raiz, ctypes.byref(m), 1) != 0:
                x11.XCloseDisplay.argtypes = [VP]
                x11.XCloseDisplay(disp)
                return
            x11.XFlush.argtypes = [VP]
            x11.XFlush(disp)
            self._vigia_x11 = x11
            self._vigia_disp = disp
            self._vigia_raiz = raiz
        except Exception:
            self._vigia_disp = None

    def _vigiar_clique_fora(self):
        """Clique fora fecha a lateral, igual popover do MacBook.
        So observa: o clique continua chegando no app clicado."""
        if not self.existe():
            return
        try:
            import ctypes
            if self._vigia_disp:
                x11, disp = self._vigia_x11, self._vigia_disp
                VP, UL, IN = (ctypes.c_void_p, ctypes.c_ulong,
                              ctypes.c_int)
                x11.XPending.restype = IN
                x11.XPending.argtypes = [VP]

                class Evento(ctypes.Structure):
                    _fields_ = [("tipo", IN), ("serial", UL),
                                ("send", IN), ("display", VP),
                                ("ext", IN), ("evtype", IN),
                                ("cookie", ctypes.c_uint),
                                ("data", VP),
                                ("resto", ctypes.c_char * 128)]

                x11.XNextEvent.argtypes = [VP, ctypes.POINTER(Evento)]
                x11.XGetEventData.argtypes = [VP,
                                              ctypes.POINTER(Evento)]
                x11.XFreeEventData.argtypes = [VP,
                                               ctypes.POINTER(Evento)]
                while x11.XPending(disp):
                    ev = Evento()
                    x11.XNextEvent(disp, ctypes.byref(ev))
                    if ev.tipo != 35 or ev.evtype != 15:
                        continue
                    botao = 0
                    if x11.XGetEventData(disp, ctypes.byref(ev)):
                        dados = ctypes.cast(
                            ev.data,
                            ctypes.POINTER(ctypes.c_char * 256)).contents
                        import struct
                        botao = struct.unpack_from("i", dados, 56)[0]
                        x11.XFreeEventData(disp, ctypes.byref(ev))
                    if botao != 1:
                        continue
                    # clique que encolheu o painel (apagar area):
                    # o evento chega depois do redesenho e o
                    # ponteiro parece "fora" do painel novo
                    if time.monotonic() - self._redesenhou_em < 0.35:
                        continue
                    px = self.jan.winfo_pointerx()
                    py = self.jan.winfo_pointery()
                    dentro = (self.X <= px <= self.X + self.LARGURA
                              and self.Y <= py <= self.Y + self.altura)
                    if not dentro:
                        self.fechar()
                        return
            else:
                # sem libXi: sonda o botao do mouse
                aberto = _x11()
                if aberto:
                    lib, disp, _w, _h, _a = aberto
                    if not getattr(lib, "_areas_query_pronto", False):
                        lib.XQueryPointer.restype = ctypes.c_int
                        lib.XQueryPointer.argtypes = [
                            ctypes.c_void_p, ctypes.c_ulong,
                            ctypes.POINTER(ctypes.c_ulong),
                            ctypes.POINTER(ctypes.c_ulong),
                            ctypes.POINTER(ctypes.c_int),
                            ctypes.POINTER(ctypes.c_int),
                            ctypes.POINTER(ctypes.c_int),
                            ctypes.POINTER(ctypes.c_int),
                            ctypes.POINTER(ctypes.c_uint)]
                        lib._areas_query_pronto = True
                    raiz_x = lib.XDefaultRootWindow(disp)
                    filho, raiz_ret = ctypes.c_ulong(), ctypes.c_ulong()
                    rx, ry = ctypes.c_int(), ctypes.c_int()
                    wx, wy = ctypes.c_int(), ctypes.c_int()
                    mascara = ctypes.c_uint()
                    lib.XQueryPointer(
                        disp, raiz_x, ctypes.byref(raiz_ret),
                        ctypes.byref(filho), ctypes.byref(rx),
                        ctypes.byref(ry), ctypes.byref(wx),
                        ctypes.byref(wy), ctypes.byref(mascara))
                    apertado = bool(mascara.value & 256)
                    if apertado and not self._botao_antes:
                        dentro = (self.X <= rx.value
                                  <= self.X + self.LARGURA
                                  and self.Y <= ry.value
                                  <= self.Y + self.altura)
                        if not dentro:
                            self.fechar()
                            return
                    self._botao_antes = apertado
        except Exception:
            pass
        self.raiz.after(90, self._vigiar_clique_fora)

    # -- medidas ------------------------------------------------------
    def _medidas(self):
        n = len(self.areas.estado["areas"])
        lista_total = n * self.CARTAO_H + (n - 1) * self.GAP
        rodape = 16 + 44 + 12 + 40 + 10 + 30 + 18
        if n > 1:
            rodape += 10 + 44
        altura_max = min(self.tela_h - 96, 1020)
        lista_h = min(lista_total,
                      max(self.CARTAO_H,
                          altura_max - self.LISTA_Y - rodape))
        altura = self.LISTA_Y + lista_h + rodape
        return lista_total, lista_h, altura

    def _aplicar_geometria(self, altura):
        if altura == self.altura:
            return
        self.altura = altura
        mapeada = self.jan.winfo_ismapped()
        if mapeada:
            # recorta escondida: sem compositor, recortar mapeada
            # deixa canto antigo pintado na tela
            self.jan.withdraw()
            self.sombra.withdraw()
            self.jan.update_idletasks()
        exp = 12 if self._com_comp else 1
        dy = 7 if self._com_comp else 0
        self.jan.geometry("%dx%d+%d+%d" % (self.LARGURA, altura,
                                           self.X, self.Y))
        self.sombra.geometry("%dx%d+%d+%d" % (
            self.LARGURA + exp * 2, altura + exp * 2,
            self.X - exp, self.Y - exp + dy))
        self.canvas.configure(height=altura)
        try:
            from macbook import aplicar_cantos_arredondados
            self.jan.update_idletasks()
            self.sombra.update_idletasks()
            aplicar_cantos_arredondados(self.sombra,
                                        self.LARGURA + exp * 2,
                                        altura + exp * 2,
                                        self.RAIO + exp)
            aplicar_cantos_arredondados(self.jan, self.LARGURA,
                                        altura, self.RAIO)
        except Exception:
            pass
        if mapeada:
            self.sombra.deiconify()
            self.jan.deiconify()
            self.sombra.lower(self.jan)
            self.jan.lift()

    # -- desenho em imagem (cache) ------------------------------------
    def _foto(self, chave, desenhar):
        if chave not in self._cache:
            from PIL import ImageTk
            if len(self._cache) > 80:
                self._cache.clear()
            from PIL import Image
            img = desenhar()
            img = img.resize((img.width // _E, img.height // _E),
                             Image.LANCZOS)
            self._cache[chave] = ImageTk.PhotoImage(img)
        return self._cache[chave]

    def _fundo_pil(self, altura, n_areas, rodape_y):
        chave = (altura, n_areas, rodape_y)
        if chave in self._fundo_cache:
            return self._fundo_cache[chave]
        def desenhar():
            from PIL import Image, ImageDraw
            from liquid import _fonte_pil, _rgb, _texto_pil
            e = _E
            w, h = self.LARGURA * e, altura * e
            # vidro claro: degrade delicado, fio de luz no topo,
            # borda fina (sem reflexo retro, sem distorcao)
            grad = Image.new("RGB", (1, h))
            topo, base = _rgb("#fbfbfc"), _rgb("#eef0f4")
            for y in range(h):
                t = y / max(h - 1, 1)
                grad.putpixel((0, y), tuple(
                    round(topo[i] + (base[i] - topo[i]) * t)
                    for i in range(3)))
            img = grad.resize((w, h))
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([e // 2, e // 2, w - e // 2 - 1,
                                 h - e // 2 - 1], radius=self.RAIO * e,
                                outline=(198, 200, 212, 255), width=e)
            d.line([(self.RAIO * e, 2 * e),
                    (w - self.RAIO * e, 2 * e)],
                   fill=(255, 255, 255, 200), width=e)
            m = self.MARGEM * e
            _texto_pil(d, m, 34 * e, "Áreas de trabalho",
                       _fonte_pil("Bold", 20 * e), _rgb("#1d1d1f"),
                       ancora="l")
            _texto_pil(d, m, 60 * e, "Ctrl+T abre e fecha",
                       _fonte_pil("Regular", 12 * e), _rgb("#6e6e73"),
                       ancora="l")
            # pilula com a contagem, alinhada a direita do titulo
            rotulo = "1 área" if n_areas == 1 else "%d áreas" % n_areas
            fonte = _fonte_pil("SemiBold", 11 * e)
            larg = d.textlength(rotulo, font=fonte) + 22 * e
            x2 = w - m
            d.rounded_rectangle([x2 - larg, 22 * e, x2, 46 * e],
                                radius=12 * e, fill=(255, 255, 255, 235),
                                outline=(216, 218, 228, 255), width=e)
            _texto_pil(d, x2 - larg / 2, 34 * e, rotulo, fonte,
                       _rgb("#48484e"))
            # fio separando a lista do rodape + nota embaixo
            d.line([(m, (rodape_y - 8) * e),
                    (w - m, (rodape_y - 8) * e)],
                   fill=(220, 221, 230, 255), width=e)
            nota = ("Cada área guarda os apps, o fundo e a "
                    "configuração dela. Trocar não fecha nada.")
            fonte_nota = _fonte_pil("Regular", 11 * e)
            linhas, linha = [], ""
            for palavra in nota.split():
                teste = (linha + " " + palavra).strip()
                if d.textlength(teste, font=fonte_nota) \
                        <= self.CARTAO_W * e:
                    linha = teste
                else:
                    linhas.append(linha)
                    linha = palavra
            linhas.append(linha)
            for i, texto_linha in enumerate(linhas[:2]):
                _texto_pil(d, m, (altura - 40 + i * 16) * e,
                           texto_linha, fonte_nota, _rgb("#8e8e93"),
                           ancora="l")
            return img
        img = desenhar()
        if len(self._fundo_cache) > 12:
            self._fundo_cache.clear()
        self._fundo_cache[chave] = img
        return img

    def _fundo(self, altura, n_areas, rodape_y):
        return self._foto(("fundo", altura, n_areas, rodape_y),
                          lambda: self._fundo_pil(altura, n_areas,
                                                  rodape_y))

    def _cartao_img(self, area, eh_atual, estado_visual):
        n = len(area.get("janelas") or [])
        if eh_atual:
            n = max(n, sum(1 for dono in self.areas.dono.values()
                           if dono == area["id"]))
        papel = area.get("papel_parede") or papel_padrao()
        try:
            marca = os.stat(papel).st_mtime_ns
        except Exception:
            marca = 0
        janelas = tuple((j.get("x", 0), j.get("y", 0), j.get("w", 0),
                         j.get("h", 0))
                        for j in (area.get("janelas") or [])[:4])
        chave = ("cartao", area["id"], area["nome"], n, eh_atual,
                 estado_visual, papel, marca, janelas)

        def desenhar():
            from PIL import Image, ImageDraw, ImageFilter
            from liquid import (_fonte_pil, _grad_pil, _rgb,
                                _sombra_pil, _texto_pil)
            e = _E
            w, h = self.CARTAO_W * e, self.CARTAO_H * e
            img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            caixa = [e, e, w - e - 1, h - 5 * e]
            sombra = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(sombra).rounded_rectangle(
                [caixa[0], caixa[1] + 3 * e, caixa[2],
                 caixa[3] + 3 * e], radius=20 * e,
                fill=(25, 25, 45,
                      64 if estado_visual != "normal" else 40))
            img = Image.alpha_composite(
                img, sombra.filter(ImageFilter.GaussianBlur(5 * e)))
            if eh_atual:
                topo, base, borda, fio = ("#ffffff", "#f7faff",
                                          "#0071e3", 3)
            elif estado_visual == "hover":
                topo, base, borda, fio = ("#ffffff", "#f4f8ff",
                                          "#b9d2f7", 2)
            elif estado_visual == "apertado":
                topo, base, borda, fio = ("#eef4ff", "#e6efff",
                                          "#8fb8f2", 2)
            else:
                topo, base, borda, fio = ("#ffffff", "#fbfbfc",
                                          "#e2e2ea", 2)
            _grad_pil(img, caixa, 20 * e, _rgb(topo), _rgb(base))
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle(caixa, radius=20 * e,
                                outline=_rgb(borda) + (255,),
                                width=fio * e)
            # miniatura do fundo, cantos arredondados, fio interno
            mini = _miniatura_pil(papel, self.MINI_W * e,
                                  self.MINI_H * e)
            mx, my = 8 * e, 8 * e
            mascara = Image.new("L", mini.size, 0)
            ImageDraw.Draw(mascara).rounded_rectangle(
                [0, 0, mini.width - 1, mini.height - 1],
                radius=14 * e, fill=255)
            img.paste(mini, (mx, my), mascara)
            camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(camada, "RGBA")
            # janelinhas da area sobre o fundo, no lugar salvo
            for jx, jy, jw, jh in janelas:
                rx = mx + jx * self.MINI_W * e / max(self.tela_w, 1)
                ry = my + jy * self.MINI_H * e / max(self.tela_h, 1)
                rw = max(30 * e, jw * self.MINI_W * e
                         / max(self.tela_w, 1))
                rh = max(22 * e, jh * self.MINI_H * e
                         / max(self.tela_h, 1))
                rx = min(rx, mx + self.MINI_W * e - rw - 6 * e)
                ry = min(ry, my + self.MINI_H * e - rh - 6 * e)
                d.rounded_rectangle(
                    [rx, ry, rx + rw, ry + rh], radius=6 * e,
                    fill=(255, 255, 255, 66),
                    outline=(255, 255, 255, 150), width=e)
                if rw > 52 * e:
                    for i, cor in enumerate(("#ff5f57", "#febc2e",
                                             "#28c840")):
                        cx = rx + (10 + i * 11) * e
                        cy = ry + 10 * e
                        d.ellipse([cx - 3 * e, cy - 3 * e,
                                   cx + 3 * e, cy + 3 * e],
                                  fill=_rgb(cor) + (210,))
            d.rounded_rectangle(
                [mx, my, mx + self.MINI_W * e - 1,
                 my + self.MINI_H * e - 1], radius=14 * e,
                outline=(0, 0, 0, 28), width=e)
            if eh_atual:
                fonte = _fonte_pil("SemiBold", 11 * e)
                larg = d.textlength("Atual", font=fonte) + 34 * e
                x2 = mx + self.MINI_W * e - 10 * e
                y1 = my + 10 * e
                d.rounded_rectangle([x2 - larg, y1, x2, y1 + 24 * e],
                                    radius=12 * e,
                                    fill=(255, 255, 255, 238))
                cx, cy = x2 - larg + 14 * e, y1 + 12 * e
                d.line([(cx - 5 * e, cy), (cx - 1 * e, cy + 4 * e),
                        (cx + 6 * e, cy - 5 * e)],
                       fill=_rgb("#0071e3") + (255,), width=2 * e,
                       joint="curve")
                _texto_pil(d, x2 - larg + 24 * e, cy, "Atual", fonte,
                           _rgb("#1d1d1f"), ancora="l")
            img = Image.alpha_composite(img, camada)
            d = ImageDraw.Draw(img, "RGBA")
            # nome (truncado) + detalhe, grade unica com a miniatura
            fonte_nome = _fonte_pil("SemiBold", 15 * e)
            nome = _truncar(d, area["nome"], fonte_nome,
                            (self.CARTAO_W - 28) * e)
            _texto_pil(d, 14 * e, 182 * e, nome, fonte_nome,
                       _rgb("#1d1d1f"), ancora="l")
            detalhe = ("nenhum app" if n == 0 else
                       "1 app" if n == 1 else "%d apps" % n)
            if eh_atual:
                detalhe = "Área atual · " + detalhe
            _texto_pil(d, 14 * e, 204 * e, detalhe,
                       _fonte_pil("SemiBold" if eh_atual else "Regular",
                                  12 * e),
                       _rgb("#0071e3" if eh_atual else "#6e6e73"),
                       ancora="l")
            return img
        return self._foto(chave, desenhar)

    def _botao_img(self, tipo, larg, alt, estado_visual):
        chave = ("botao", tipo, larg, alt, estado_visual)

        def desenhar():
            from PIL import Image, ImageDraw
            from liquid import (_fonte_pil, _grad_pil, _rgb,
                                _sombra_pil, _texto_pil)
            e = _E
            w, h = larg * e, alt * e
            img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            caixa = [e, e, w - e - 1, h - 4 * e]
            raio = (alt // 2 - 2) * e
            if tipo == "nova":
                img = self._sombra_alfa(img, caixa, raio, 70)
                cores = {"normal": ("#1490ff", "#0071e3"),
                         "hover": ("#2b9bff", "#0a7cff"),
                         "apertado": ("#0071e3", "#0062c4")}
                topo, base = cores[estado_visual]
                _grad_pil(img, caixa, raio, _rgb(topo), _rgb(base))
                d = ImageDraw.Draw(img, "RGBA")
                d.line([(24 * e, 2 * e), (w - 24 * e, 2 * e)],
                       fill=(140, 200, 255, 255), width=e)
                fonte = _fonte_pil("SemiBold", 14 * e)
                larg_texto = d.textlength("Nova área", font=fonte)
                cx = (w - larg_texto) / 2 - 12 * e
                cy = h / 2 - e
                d.line([(cx - 7 * e, cy), (cx + 7 * e, cy)],
                       fill=(255, 255, 255, 255), width=2 * e)
                d.line([(cx, cy - 7 * e), (cx, cy + 7 * e)],
                       fill=(255, 255, 255, 255), width=2 * e)
                _texto_pil(d, cx + 16 * e, cy, "Nova área", fonte,
                           (255, 255, 255), ancora="l")
            elif tipo == "renomear":
                cores = {"normal": ("#ffffff", "#f4f4f8"),
                         "hover": ("#ffffff", "#ececf2"),
                         "apertado": ("#e9e9f0", "#e0e0e8")}
                topo, base = cores[estado_visual]
                _grad_pil(img, caixa, raio, _rgb(topo), _rgb(base))
                d = ImageDraw.Draw(img, "RGBA")
                d.rounded_rectangle(caixa, radius=raio,
                                    outline=(214, 216, 226, 255),
                                    width=e)
                _texto_pil(d, w / 2, h / 2 - e, "Renomear",
                           _fonte_pil("SemiBold", 13 * e),
                           _rgb("#1d1d1f"))
            elif tipo == "apagar":
                cores = {"normal": ("#fff4f3", "#ffecea"),
                         "hover": ("#ffebe9", "#ffdeda"),
                         "apertado": ("#ffdeda", "#ffcdc8")}
                topo, base = cores[estado_visual]
                _grad_pil(img, caixa, raio, _rgb(topo), _rgb(base))
                d = ImageDraw.Draw(img, "RGBA")
                d.rounded_rectangle(caixa, radius=raio,
                                    outline=(255, 209, 205, 255),
                                    width=e)
                fonte = _fonte_pil("SemiBold", 13 * e)
                larg_texto = d.textlength("Apagar esta área",
                                          font=fonte)
                cx = (w - larg_texto) / 2 - 13 * e
                cy = h / 2 - e
                self._lixeira(d, cx, cy, _rgb("#ff3b30"), e)
                _texto_pil(d, cx + 15 * e, cy, "Apagar esta área",
                           fonte, _rgb("#ff3b30"), ancora="l")
            else:  # confirmar apagar: vermelho cheio, duas linhas
                cores = {"normal": ("#ff5147", "#f53125"),
                         "hover": ("#ff6259", "#ff4036"),
                         "apertado": ("#e02a20", "#c92118")}
                topo, base = cores[estado_visual]
                img = self._sombra_alfa(img, caixa, raio, 60)
                _grad_pil(img, caixa, raio, _rgb(topo), _rgb(base))
                d = ImageDraw.Draw(img, "RGBA")
                _texto_pil(d, w / 2, 15 * e, "Apagar mesmo?",
                           _fonte_pil("Bold", 13 * e), (255, 255, 255))
                _texto_pil(d, w / 2, 32 * e,
                           "Os apps passam pra outra área",
                           _fonte_pil("Regular", 11 * e),
                           (255, 235, 233))
            return img
        return self._foto(chave, desenhar)

    @staticmethod
    def _sombra_alfa(img, caixa, raio, alfa):
        from PIL import Image, ImageDraw, ImageFilter
        e = _E
        sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [caixa[0], caixa[1] + 3 * e, caixa[2], caixa[3] + 3 * e],
            radius=raio, fill=(25, 25, 45, alfa))
        return Image.alpha_composite(
            img, sombra.filter(ImageFilter.GaussianBlur(5 * e)))

    @staticmethod
    def _lixeira(d, cx, cy, cor, e):
        """Lixeira desenhada em traco (sem emoji)."""
        cor = cor + (255,)
        d.line([(cx - 8 * e, cy - 7 * e), (cx + 8 * e, cy - 7 * e)],
               fill=cor, width=2 * e)
        d.line([(cx - 3 * e, cy - 10 * e), (cx + 3 * e, cy - 10 * e)],
               fill=cor, width=2 * e)
        d.line([(cx - 6 * e, cy - 4 * e), (cx - 5 * e, cy + 9 * e),
                (cx + 5 * e, cy + 9 * e), (cx + 6 * e, cy - 4 * e)],
               fill=cor, width=2 * e, joint="curve")
        for dx in (-2, 2):
            d.line([(cx + dx * e, cy - 1 * e),
                    (cx + dx * e, cy + 6 * e)], fill=cor, width=e)

    def _campo_img(self, focado):
        def desenhar():
            from PIL import Image, ImageDraw
            from liquid import _grad_pil, _rgb
            e = _E
            w, h = 196 * e, 40 * e
            img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            caixa = [e, e, w - e - 1, h - 3 * e]
            if focado:
                fundo, borda, fio = "#ffffff", (0, 113, 227, 255), 2 * e
            else:
                fundo, borda, fio = "#f2f2f7", (220, 221, 230, 255), e
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle(caixa, radius=19 * e,
                                fill=_rgb(fundo) + (255,))
            d.rounded_rectangle(caixa, radius=19 * e, outline=borda,
                                width=fio)
            return img
        return self._foto(("campo", focado), desenhar)

    # -- montagem -------------------------------------------------------
    def desenhar(self, rolar_atual=False):
        tk = self.tk
        c = self.canvas
        areas = self.areas
        atual = areas.estado["atual"]
        # guarda o texto digitado se redesenhar na mesma area
        if getattr(self, "entrada", None) is not None:
            try:
                if self._entrada_area == atual:
                    self._entrada_texto = self.entrada.get()
            except Exception:
                pass
        lista_total, self.lista_h, altura = self._medidas()
        self._aplicar_geometria(altura)
        rodape_y = self.LISTA_Y + self.lista_h + 16
        if rolar_atual:
            indice = [a["id"] for a in areas.estado["areas"]] \
                .index(atual)
            topo = indice * (self.CARTAO_H + self.GAP)
            if topo < self.rolagem:
                self.rolagem = topo
            elif topo + self.CARTAO_H > self.rolagem + self.lista_h:
                self.rolagem = topo + self.CARTAO_H - self.lista_h
        self.rolagem = max(0, min(self.rolagem,
                                  lista_total - self.lista_h))
        self._redesenhou_em = time.monotonic()
        c.delete("all")
        self._zonas = []
        self._cartoes = []
        self._hover = self._apertado = None
        c.create_image(0, 0, anchor="nw",
                       image=self._fundo(altura,
                                         len(areas.estado["areas"]),
                                         rodape_y))
        # cartoes (recortados pelas tampas do cabecalho/rodape)
        for i, area in enumerate(areas.estado["areas"]):
            y_base = self.LISTA_Y + i * (self.CARTAO_H + self.GAP)
            item = c.create_image(
                self.MARGEM, y_base - self.rolagem, anchor="nw",
                image=self._cartao_img(area, area["id"] == atual,
                                       "normal"))
            self._cartoes.append((item, y_base, area))
        self._tampas(altura, rodape_y)
        self._posicionar_cartoes()
        # rodape: nova / renomear / apagar
        y = rodape_y
        self._botao("nova", self.MARGEM, y, self.CARTAO_W, 44,
                    self._criar)
        y += 44 + 12
        self._campo_item = c.create_image(
            self.MARGEM, y, anchor="nw", image=self._campo_img(False))
        self.entrada = tk.Entry(
            c, font=("Noto Sans", 12), relief="flat", bd=0,
            bg="#f2f2f7", fg="#1d1d1f", insertbackground="#0071e3",
            highlightthickness=0, selectbackground="#b9d7ff")
        if self._entrada_area != atual or not self._entrada_texto:
            self._entrada_texto = areas.area()["nome"]
            self._entrada_area = atual
        self.entrada.insert(0, self._entrada_texto)
        c.create_window(self.MARGEM + 14, y + 19, anchor="w",
                        window=self.entrada, width=168, height=26)
        self.entrada.bind("<Return>", lambda e: self._renomear())
        self.entrada.bind("<Escape>", lambda e: self.fechar())
        self.entrada.bind(
            "<Control-a>",
            lambda e: (self.entrada.select_range(0, "end"), "break")[1])
        def _foco_campo(focado):
            c.itemconfigure(self._campo_item,
                            image=self._campo_img(focado))
            self.entrada.configure(
                bg="#ffffff" if focado else "#f2f2f7")
        self.entrada.bind("<FocusIn>", lambda e: _foco_campo(True))
        self.entrada.bind("<FocusOut>", lambda e: _foco_campo(False))
        self._botao("renomear", self.MARGEM + 204, y, 84, 40,
                    self._renomear)
        y += 40
        if len(areas.estado["areas"]) > 1:
            y += 10
            tipo = "confirmar" if self.confirmando_apagar else "apagar"
            self._botao(tipo, self.MARGEM, y, self.CARTAO_W, 44,
                        self._apagar)
        self._barra_rolagem(lista_total)
        # sombra pode ter sido escondida na troca de area (grupo
        # das sombras das janelas): volta atras do painel
        try:
            if not self.sombra.winfo_ismapped():
                self.sombra.deiconify()
            self.sombra.lower(self.jan)
        except Exception:
            pass
        self.jan.lift()

    def _tampas(self, altura, rodape_y):
        """Faixas do fundo por cima dos cartoes fora da lista, pra
        rolagem nao vazar pro cabecalho nem pro rodape. Sao recortes
        da imagem do fundo como itens do canvas (janela filha ficaria
        por cima dos botoes do rodape)."""
        c = self.canvas
        n = len(self.areas.estado["areas"])
        fundo = self._fundo_pil(altura, n, rodape_y)
        for y1, y2 in ((0, self.LISTA_Y),
                       (self.LISTA_Y + self.lista_h, altura)):
            if y2 <= y1:
                continue
            c.create_image(
                0, y1, anchor="nw",
                image=self._foto(
                    ("tampa", altura, n, rodape_y, y1, y2),
                    lambda y1=y1, y2=y2: fundo.crop(
                        (0, y1 * _E, self.LARGURA * _E, y2 * _E))))

    def _botao(self, tipo, x, y, larg, alt, comando):
        item = self.canvas.create_image(
            x, y, anchor="nw",
            image=self._botao_img(tipo, larg, alt, "normal"))
        self._zonas.append({"x1": x, "y1": y, "x2": x + larg,
                            "y2": y + alt, "item": item, "tipo": tipo,
                            "larg": larg, "alt": alt,
                            "comando": comando, "area": None})

    def _barra_rolagem(self, lista_total):
        if lista_total <= self.lista_h:
            self._thumb = None
            return
        c = self.canvas
        trilho_h = self.lista_h - 8
        thumb_h = max(44, trilho_h * self.lista_h // lista_total)
        self._thumb = {"h": thumb_h, "trilho_h": trilho_h,
                       "total": lista_total}
        def desenhar_thumb():
            from PIL import Image, ImageDraw
            img = Image.new("RGBA", (5 * _E, thumb_h * _E),
                            (0, 0, 0, 0))
            ImageDraw.Draw(img).rounded_rectangle(
                [0, 0, 5 * _E - 1, thumb_h * _E - 1],
                radius=2 * _E, fill=(178, 181, 196, 255))
            return img
        item = c.create_image(
            0, 0, anchor="nw",
            image=self._foto(("thumb", thumb_h), desenhar_thumb))
        self._thumb["item"] = item
        self._posicionar_thumb()

    def _posicionar_thumb(self):
        if not getattr(self, "_thumb", None):
            return
        t = self._thumb
        sobra = t["total"] - self.lista_h
        y = self.LISTA_Y + 4 + (t["trilho_h"] - t["h"]) * \
            (self.rolagem / sobra if sobra else 0)
        x = self.LARGURA - 11
        self.canvas.coords(t["item"], x, y)
        t["x"], t["y"] = x, y

    def _posicionar_cartoes(self):
        atual = self.areas.estado["atual"]
        self._zonas = [z for z in self._zonas if z["area"] is None]
        for item, y_base, area in self._cartoes:
            y = y_base - self.rolagem
            self.canvas.coords(item, self.MARGEM, y)
            y1 = max(y, self.LISTA_Y)
            y2 = min(y + self.CARTAO_H,
                     self.LISTA_Y + self.lista_h)
            if y2 > y1:
                self._zonas.append({
                    "x1": self.MARGEM, "y1": y1,
                    "x2": self.MARGEM + self.CARTAO_W, "y2": y2,
                    "item": item, "tipo": "cartao", "area": area,
                    "atual": area["id"] == atual, "comando": None})
        self._posicionar_thumb()

    def _rolar(self, delta):
        lista_total, _h, _a = self._medidas()
        nova = max(0, min(self.rolagem + delta,
                          lista_total - self.lista_h))
        if nova != self.rolagem:
            self.rolagem = nova
            self._definir_hover(None)
            self._posicionar_cartoes()

    # -- interacao --------------------------------------------------------
    def _zona_em(self, x, y):
        for zona in reversed(self._zonas):
            if zona["x1"] <= x <= zona["x2"] \
                    and zona["y1"] <= y <= zona["y2"]:
                return zona
        return None

    def _visual_zona(self, zona, estado_visual):
        if zona["tipo"] == "cartao":
            img = self._cartao_img(zona["area"], zona["atual"],
                                   estado_visual)
        else:
            img = self._botao_img(zona["tipo"], zona["larg"],
                                  zona["alt"], estado_visual)
        self.canvas.itemconfigure(zona["item"], image=img)

    def _definir_hover(self, zona):
        if self._hover is zona:
            return
        if self._hover is not None and self._hover is not self._apertado:
            self._visual_zona(self._hover, "normal")
        self._hover = zona
        if zona is not None and zona is not self._apertado:
            self._visual_zona(zona, "hover")
        self.canvas.configure(cursor="hand2" if zona else "arrow")

    def _mover(self, evento):
        if self._arrastando is not None:
            t = self._thumb
            dy = evento.y - self._arrastando
            sobra = t["total"] - self.lista_h
            trilho = t["trilho_h"] - t["h"]
            if trilho > 0:
                self.rolagem = max(0, min(
                    round(dy * sobra / trilho), sobra))
                self._posicionar_cartoes()
            return
        self._definir_hover(self._zona_em(evento.x, evento.y))

    def _pressionar(self, evento):
        t = getattr(self, "_thumb", None)
        if t and t["x"] - 4 <= evento.x <= t["x"] + 9 \
                and t["y"] <= evento.y <= t["y"] + t["h"]:
            self._arrastando = evento.y - (
                self.rolagem * (t["trilho_h"] - t["h"])
                / max(t["total"] - self.lista_h, 1))
            return
        zona = self._zona_em(evento.x, evento.y)
        if zona is not None:
            self._apertado = zona
            self._visual_zona(zona, "apertado")
            self.canvas.focus_set()

    def _soltar(self, evento):
        if self._arrastando is not None:
            self._arrastando = None
            return
        zona, apertado = self._zona_em(evento.x, evento.y), \
            self._apertado
        self._apertado = None
        if apertado is None:
            return
        if zona is not apertado:
            self._visual_zona(apertado, "normal")
            return
        if apertado["tipo"] == "cartao":
            self._trocar(apertado["area"]["id"])
        else:
            apertado["comando"]()

    def _perdeu_foco(self, _evento):
        # clique fora fecha (popover); redesenho recria o campo e
        # nao pode fechar junto
        def conferir():
            if time.monotonic() - self._redesenhou_em < 0.45:
                return
            try:
                if not self.jan.winfo_exists():
                    return
                foco = self.jan.focus_get()
                if foco is None or not str(foco).startswith(
                        str(self.jan)):
                    self.fechar()
            except Exception:
                pass
        self.jan.after(70, conferir)

    def fechar(self):
        if getattr(self, "_vigia_disp", None):
            try:
                self._vigia_x11.XCloseDisplay.argtypes = [
                    __import__("ctypes").c_void_p]
                self._vigia_x11.XCloseDisplay(self._vigia_disp)
            except Exception:
                pass
            self._vigia_disp = None
        for janela in (getattr(self, "sombra", None),
                       getattr(self, "jan", None)):
            try:
                janela.destroy()
            except Exception:
                pass

    def existe(self):
        try:
            return bool(self.jan.winfo_exists())
        except Exception:
            return False

    def _trocar(self, area_id):
        self.confirmando_apagar = False
        if area_id != self.areas.estado["atual"]:
            self.areas.trocar(area_id)
        self.desenhar()

    def _criar(self):
        self.confirmando_apagar = False
        self.areas.criar()
        self.desenhar(rolar_atual=True)

    def _renomear(self):
        if self.areas.renomear(self.areas.estado["atual"],
                               self.entrada.get()):
            self._entrada_texto = ""
            self.desenhar()

    def _apagar(self):
        if not self.confirmando_apagar:
            self.confirmando_apagar = True
            self.desenhar()
            return
        self.confirmando_apagar = False
        self.areas.apagar(self.areas.estado["atual"])
        self.desenhar(rolar_atual=True)


# --- daemon ------------------------------------------------------------
_trava_fd = None

def _instancia_unica():
    """Um daemon so. Anti-bug 2026-12-26 (noite, PC real): a
    trava antiga so lia o pidfile e fazia os.kill(pid, 0) --
    depois de reiniciar, o pid velho reusado por outro
    programa barrava o daemon pra sempre e o Ctrl+T mandava
    comando pra ninguem (medido: --mostrar saia 0 sem abrir
    a lateral). Agora e flock segurado a vida toda, igual
    Ilha/barra/guardião: quem perde sai, o kernel solta se
    morrer, pid reusado nao barra ninguem; espera curta
    pro relancamento imediato."""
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


def _daemon_vivo():
    """Daemon de verdade de pe? Trava flock segurada = sim.
    Sem trava (daemon de versao antiga, pre-flock, ainda
    rodando na troca de atualizacao) so conta se o pid do
    arquivo for mesmo um areas_trabalho.py -- pid velho
    reusado por outro programa nao pode fazer o --mostrar
    mandar o comando pra ninguem e sair em silencio."""
    import fcntl
    try:
        fd = open(TRAVA, "a+")
    except Exception:
        fd = None
    if fd is not None:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            fd.seek(0)
            try:
                return int(fd.read().strip())
            except Exception:
                return 1
            finally:
                fd.close()
        fcntl.flock(fd, fcntl.LOCK_UN)
        fd.close()
    try:
        with open(TRAVA, encoding="utf-8") as f:
            pid = int(f.read().strip())
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            if b"areas_trabalho.py" in f.read():
                return pid
    except Exception:
        pass
    return None


def _mandar_comando(acao, valor=""):
    _salvar_json(COMANDO, {"acao": acao, "valor": valor,
                           "quando": time.time()})


def daemon(mostrar_no_inicio=False):
    if not _instancia_unica():
        if mostrar_no_inicio:
            _mandar_comando("mostrar")
        return 0
    import tkinter as tk
    areas = Areas()
    raiz = tk.Tk()
    raiz.withdraw()
    estado_ui = {"lateral": None, "comando_marca": None}

    def alternar():
        lateral = estado_ui["lateral"]
        if lateral is not None and lateral.existe():
            lateral.fechar()
            estado_ui["lateral"] = None
        else:
            estado_ui["lateral"] = Lateral(raiz, areas)

    def mostrar():
        lateral = estado_ui["lateral"]
        if lateral is None or not lateral.existe():
            estado_ui["lateral"] = Lateral(raiz, areas)
        else:
            lateral.desenhar()
            lateral.jan.lift()

    # Ctrl+T global (XGrabKey na raiz): vale de qualquer app.
    # No Terminal ele também vira áreas — foi o atalho que o
    # Gustavo pediu; nova aba lá continua no menu/botão.
    aberto = _x11()
    tecla = None
    if aberto:
        import ctypes
        lib, disp, _w, _h, _a = aberto
        raiz_x = lib.XDefaultRootWindow(disp)
        tecla = lib.XKeysymToKeycode(disp, 0x74)  # t
        if tecla:
            for mascara in (4, 4 | 2, 4 | 16, 4 | 128,
                            4 | 2 | 16, 4 | 2 | 128, 4 | 16 | 128,
                            4 | 2 | 16 | 128):
                lib.XGrabKey(disp, tecla, mascara, raiz_x, 0, 1, 1)
            lib.XFlush(disp)

    def vigiar_tecla():
        if aberto and tecla:
            import ctypes
            lib, disp, _w, _h, _a = aberto

            class EventoTecla(ctypes.Structure):
                _fields_ = [("tipo", ctypes.c_int),
                            ("serial", ctypes.c_ulong),
                            ("send_event", ctypes.c_int),
                            ("display", ctypes.c_void_p),
                            ("window", ctypes.c_ulong),
                            ("root", ctypes.c_ulong),
                            ("subwindow", ctypes.c_ulong),
                            ("time", ctypes.c_ulong),
                            ("x", ctypes.c_int), ("y", ctypes.c_int),
                            ("x_root", ctypes.c_int),
                            ("y_root", ctypes.c_int),
                            ("state", ctypes.c_uint),
                            ("keycode", ctypes.c_uint),
                            ("same_screen", ctypes.c_int),
                            ("resto", ctypes.c_char * 96)]

            while lib.XPending(disp):
                evento = EventoTecla()
                lib.XNextEvent(disp, ctypes.byref(evento))
                if evento.tipo == 2 and evento.keycode == tecla \
                        and evento.state & 4:
                    alternar()
        raiz.after(200, vigiar_tecla)  # Ctrl+T: 200 ms nao se percebe; 90 acordava 11x/s

    _vigia_areas = {"ids": None, "espera": INTERVALO_MS}

    def vigiar():
        try:
            areas.passo()
            # Backoff (2026-12-26 17:50): passo() varre as
            # janelas no X; com o conjunto parado, espaça ate
            # 1,4 s. Janela nova/fechada volta pros 350 ms.
            # O comando de fora continua conferido em toda
            # olhada (stat barato).
            ids = tuple(sorted(areas.dono))
            if ids == _vigia_areas["ids"]:
                _vigia_areas["espera"] = min(
                    1400, _vigia_areas["espera"] * 2)
            else:
                _vigia_areas["ids"] = ids
                _vigia_areas["espera"] = INTERVALO_MS
            # comando de fora (barra de menus, Ajustes, terminal)
            try:
                st = os.stat(COMANDO)
                marca = (st.st_mtime_ns, st.st_size)
            except Exception:
                marca = None
            if marca and marca != estado_ui["comando_marca"]:
                estado_ui["comando_marca"] = marca
                comando = _ler_json(COMANDO, {})
                if time.time() - comando.get("quando", 0) < 10:
                    acao = comando.get("acao")
                    if acao == "mostrar":
                        mostrar()
                    elif acao == "alternar":
                        alternar()
                    elif acao == "criar":
                        areas.criar()
                        mostrar()
                    elif acao == "trocar":
                        areas.trocar(comando.get("valor", ""))
                        mostrar()
        except Exception:
            pass  # nunca derruba a sessão por causa das áreas
        raiz.after(_vigia_areas["espera"], vigiar)

    areas.passo()
    if mostrar_no_inicio:
        mostrar()
    vigiar_tecla()
    raiz.after(INTERVALO_MS, vigiar)
    raiz.mainloop()
    return 0


def status():
    estado = carregar_estado()
    print("Áreas de trabalho (Ctrl+T mostra a lateral):")
    for area in estado["areas"]:
        marca = " (atual)" if area["id"] == estado["atual"] else ""
        print("- %s%s: %d app(s), fundo %s" % (
            area["nome"], marca, len(area["janelas"]),
            os.path.basename(area.get("papel_parede") or "-")))
        for jan in area["janelas"]:
            print("    %s %dx%d+%d+%d" % (
                jan["titulo"][:44], jan["w"], jan["h"],
                jan["x"], jan["y"]))
    return 0


def main():
    args = sys.argv[1:]
    if "--status" in args:
        return status()
    if "--mostrar" in args or "--alternar" in args:
        acao = "mostrar" if "--mostrar" in args else "alternar"
        if _daemon_vivo():
            _mandar_comando(acao)
            return 0
        return daemon(mostrar_no_inicio=True)
    if "--criar" in args:
        if _daemon_vivo():
            _mandar_comando("criar")
            return 0
        areas = Areas()
        areas.passo()
        areas.criar()
        return status()
    return daemon()


if __name__ == "__main__":
    sys.exit(main())
