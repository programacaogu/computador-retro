#!/usr/bin/env python3
"""Foco do Computador Retrô (v10.9) — igual ao Foco da Apple.

Modos Não Perturbe, Trabalho, Pessoal, Sono e Estudo/Jogo (dá pra
criar/editar modo com nome, ícone desenhado sem emoji e cor), ligar
e desligar rápido pelo painel (barra de menus / Central de
Controle) ou em Ajustes > Foco, horário automático por modo e
efeito de verdade: com Foco ativo as notificações ficam SEGURADAS
(não aparecem na tela) e, ao desligar, chega o resumo do que ficou
segurado. A Ilha Dinâmica mostra o modo ativo e a barra de menus
mostra "Foco: <modo>".

Config em ~/.config/computador-retro/foco.json (exportável, sem
segredos). Notificações seguradas em
~/.local/share/computador-retro/foco-notificacoes.json.

Uso:
  foco.py painel                 # painel rápido (Central de Controle)
  foco.py listar | ativo
  foco.py ativar <id> | desativar
  foco.py notificar "Título" "texto"   # respeita o Foco
  foco.py verificar-horario      # liga/desliga pelo horário (barra chama)
  foco.py --teste                # autoteste sem tela
"""
import datetime, json, os, re, shutil, subprocess, sys, time, unicodedata

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(HOME, ".config/computador-retro/foco.json")
SEGURADAS = os.path.join(HOME, ".local/share/computador-retro",
                         "foco-notificacoes.json")
HISTORICO = os.path.join(HOME, ".local/share/computador-retro",
                         "notificacoes-historico.json")
CONFIG_GERAL = os.path.join(HOME, ".config/computador-retro/config.json")
# apps que avisam de verdade neste sistema (Ajustes > Notificacoes)
APPS_NOTIF = [("lembretes", "Lembretes"), ("relogio", "Relógio"),
              ("atalhos", "Atalhos"), ("calendario", "Calendário"),
              ("atualizacoes", "Atualizações"), ("muse", "Muse")]

# ícone = desenho vetorial simples (sem emoji), ver desenhar_icone()
MODOS_PADRAO = [
    {"id": "nao-perturbe", "nome": "Não Perturbe", "icone": "lua",
     "cor": "#bf5af2", "horario": {"ativo": False, "inicio": "22:00",
                                   "fim": "07:00"}},
    {"id": "trabalho", "nome": "Trabalho", "icone": "maleta",
     "cor": "#0a84ff", "horario": {"ativo": False, "inicio": "09:00",
                                   "fim": "18:00"}},
    {"id": "pessoal", "nome": "Pessoal", "icone": "pessoa",
     "cor": "#30d158", "horario": {"ativo": False, "inicio": "18:00",
                                   "fim": "22:00"}},
    {"id": "sono", "nome": "Sono", "icone": "cama",
     "cor": "#5e5ce6", "horario": {"ativo": False, "inicio": "23:00",
                                   "fim": "07:00"}},
    {"id": "estudo", "nome": "Estudo", "icone": "livro",
     "cor": "#ff9f0a", "horario": {"ativo": False, "inicio": "14:00",
                                   "fim": "16:00"}},
    {"id": "jogo", "nome": "Jogo", "icone": "controle",
     "cor": "#ff375f", "horario": {"ativo": False, "inicio": "19:00",
                                   "fim": "21:00"}},
]
ICONES = ["lua", "maleta", "pessoa", "cama", "livro", "controle",
          "estrela", "coracao", "casa", "sol"]
CORES = ["#bf5af2", "#0a84ff", "#30d158", "#5e5ce6", "#ff9f0a",
         "#ff375f", "#64d2ff", "#ffd60a"]


def _ler_json(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def _salvar_json(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    os.replace(tmp, caminho)


def ler():
    dados = _ler_json(CONF, {})
    modos = dados.get("modos")
    if not isinstance(modos, list) or not modos:
        modos = [dict(m, horario=dict(m["horario"])) for m in MODOS_PADRAO]
    return {"modos": modos, "ativo": dados.get("ativo"),
            "origem": dados.get("origem"), "desde": dados.get("desde")}


def salvar(dados):
    _salvar_json(CONF, dados)
    return dados


def modos():
    return ler()["modos"]


def modo_por_id(mid, dados=None):
    for m in (dados or ler())["modos"]:
        if m.get("id") == mid:
            return m
    return None


def modo_ativo(dados=None):
    dados = dados or ler()
    return modo_por_id(dados.get("ativo"), dados) if dados.get("ativo") \
        else None


def _slug(nome):
    s = "".join(c for c in unicodedata.normalize("NFD", nome.lower())
                if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "foco"


def criar_modo(nome, icone="lua", cor="#bf5af2", horario=None):
    dados = ler()
    mid = _slug(nome)
    base, n = mid, 2
    while modo_por_id(mid, dados):
        mid = f"{base}-{n}"; n += 1
    modo = {"id": mid, "nome": nome.strip() or "Foco",
            "icone": icone if icone in ICONES else "lua",
            "cor": cor if cor in CORES else CORES[0],
            "horario": horario or {"ativo": False, "inicio": "09:00",
                                   "fim": "18:00"}}
    dados["modos"].append(modo)
    salvar(dados)
    return modo


def editar_modo(mid, nome=None, icone=None, cor=None, horario=None):
    dados = ler()
    modo = modo_por_id(mid, dados)
    if not modo:
        return None
    if nome:
        modo["nome"] = nome.strip()
    if icone in ICONES:
        modo["icone"] = icone
    if cor in CORES:
        modo["cor"] = cor
    if isinstance(horario, dict):
        modo["horario"] = {"ativo": bool(horario.get("ativo")),
                           "inicio": horario.get("inicio", "09:00"),
                           "fim": horario.get("fim", "18:00")}
    salvar(dados)
    return modo


def apagar_modo(mid):
    dados = ler()
    if dados.get("ativo") == mid:
        desativar(dados)
        dados = ler()
    dados["modos"] = [m for m in dados["modos"] if m.get("id") != mid]
    salvar(dados)


# ---------------- notificações seguradas ----------------
def seguradas():
    lista = _ler_json(SEGURADAS, [])
    return lista if isinstance(lista, list) else []


def _segurar(titulo, texto):
    lista = seguradas()
    lista.append({"titulo": titulo, "texto": texto,
                  "quando": datetime.datetime.now().isoformat(timespec="seconds")})
    _salvar_json(SEGURADAS, lista[-50:])
    return len(lista)


def _ilha(titulo, texto, modo=None):
    try:
        extra = [modo.get("icone", "lua"),
                 modo.get("cor", "#bf5af2")] if modo else []
        subprocess.Popen([sys.executable,
                          os.path.join(PROJ, "apps", "ilha.py"),
                          "foco", titulo, texto] + extra,
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except Exception:
        pass


def _xfce_nao_perturbe(ligado):
    # o daemon de notificações do XFCE também silencia de verdade
    try:
        subprocess.run(["xfconf-query", "-c", "xfce4-notifyd", "-p",
                        "/do-not-disturb", "-n", "-t", "bool", "-s",
                        "true" if ligado else "false"],
                       capture_output=True, timeout=4)
    except Exception:
        pass


def ativar(mid, origem="manual", avisar=True):
    dados = ler()
    modo = modo_por_id(mid, dados)
    if not modo:
        return None
    dados.update(ativo=mid, origem=origem, desde=time.time())
    salvar(dados)
    _xfce_nao_perturbe(True)
    if avisar:
        _ilha(modo["nome"], "Foco ligado · notificações silenciadas", modo)
    return modo


def desativar(dados=None, avisar=True):
    dados = dados or ler()
    modo = modo_ativo(dados)
    dados.update(ativo=None, origem=None, desde=None)
    salvar(dados)
    _xfce_nao_perturbe(False)
    lista = seguradas()
    if lista:
        _salvar_json(SEGURADAS, [])
    if avisar and modo:
        if lista:
            titulos = ", ".join(n["titulo"] for n in lista[-3:])
            _ilha("Resumo do Foco",
                  f"{len(lista)} notificação(ões) segurada(s): {titulos}",
                  modo)
            # resumo também como notificação de vidro, agora liberada
            _mostrar("Resumo do Foco",
                     f"{len(lista)} notificação(ões) enquanto o Foco "
                     f"{modo['nome']} estava ligado.")
        else:
            _ilha(modo["nome"], "Foco desligado", modo)
    return modo, lista


def prefs_notificacoes():
    """Preferencias de Ajustes > Notificacoes (config.json geral)."""
    cfg = _ler_json(CONFIG_GERAL, {})
    if not isinstance(cfg, dict):
        cfg = {}
    apps = cfg.get("notif_apps")
    return {
        "permitir": cfg.get("notificacoes", True) is not False,
        "estilo": cfg.get("notif_estilo")
        if cfg.get("notif_estilo") in ("nenhum", "banners", "alertas")
        else "banners",
        "som": cfg.get("notif_som", True) is not False
        and cfg.get("sons_sistema", True) is not False,
        "ilha": cfg.get("notif_ilha", True) is not False,
        "apps": apps if isinstance(apps, dict) else {},
    }


def historico():
    lista = _ler_json(HISTORICO, [])
    return lista if isinstance(lista, list) else []


def limpar_historico():
    _salvar_json(HISTORICO, [])


def _registrar(titulo, texto, app, estado):
    lista = historico()
    lista.append({"titulo": titulo, "texto": texto, "app": app,
                  "estado": estado,
                  "quando": datetime.datetime.now().isoformat(
                      timespec="seconds")})
    _salvar_json(HISTORICO, lista[-30:])


def _app_do_titulo(titulo):
    t = unicodedata.normalize("NFKD", titulo.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    for chave, app in (("lembrete", "lembretes"), ("timer", "relogio"),
                       ("relogio", "relogio"), ("hora", "relogio"),
                       ("atalho", "atalhos"), ("calendario", "calendario"),
                       ("evento", "calendario"),
                       ("atualiza", "atualizacoes"), ("muse", "muse")):
        if chave in t:
            return app
    return "sistema"


def _tocar_som():
    """Som de aviso do sistema, se houver um instalado."""
    try:
        if shutil.which("canberra-gtk-play"):
            subprocess.Popen(["canberra-gtk-play", "-i",
                              "message-new-instant"],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,
                             start_new_session=True)
            return
        for caminho in (
                "/usr/share/sounds/freedesktop/stereo/"
                "message-new-instant.oga",
                "/usr/share/sounds/freedesktop/stereo/bell.oga",
                "/usr/share/sounds/alsa/Front_Center.wav"):
            if os.path.exists(caminho):
                tocador = "paplay" if caminho.endswith(".oga") else "aplay"
                if shutil.which(tocador):
                    subprocess.Popen([tocador, caminho],
                                     stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL,
                                     start_new_session=True)
                return
    except Exception:
        pass


def _mostrar(titulo, texto, segundos=5, app=None):
    """Notificação de vidro (processo próprio, não trava quem chama).
    Alertas ficam mais tempo e somem no clique, igual ao MacBook."""
    try:
        subprocess.Popen(
            [sys.executable, "-c",
             "import sys; sys.path.insert(0, %r);"
             "from macbook import notificacao;"
             "notificacao(%r, %r, '', segundos=%r, app=%r)" % (
                 os.path.join(PROJ, "apps"), titulo, texto,
                 segundos, app)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True)
    except Exception:
        pass


def notificar(titulo, texto="", app=None):
    """Porta única de notificação, respeitando Ajustes > Notificações
    (geral e por app) e o Foco: desligada ou estilo Nenhum só fica
    nos Recentes; com Foco fica segurada; Banners somem sozinhos e
    Alertas ficam até clicar."""
    app = app or _app_do_titulo(titulo)
    prefs = prefs_notificacoes()
    do_app = prefs["apps"].get(app) or {}
    estilo = do_app.get("estilo")
    if estilo not in ("nenhum", "banners", "alertas"):
        estilo = prefs["estilo"]
    if not prefs["permitir"] or do_app.get("permitir") is False:
        _registrar(titulo, texto, app, "desligada")
        return {"entregue": False, "segurada": False, "app": app,
                "estilo": estilo, "estado": "desligada"}
    modo = modo_ativo()
    if modo:
        total = _segurar(titulo, texto)
        _registrar(titulo, texto, app, "segurada")
        return {"entregue": False, "segurada": True, "foco": modo["nome"],
                "total_seguradas": total, "app": app, "estilo": estilo,
                "estado": "segurada"}
    if estilo == "nenhum":
        _registrar(titulo, texto, app, "recentes")
        return {"entregue": False, "segurada": False, "app": app,
                "estilo": estilo, "estado": "recentes"}
    if prefs["ilha"]:
        try:
            subprocess.Popen([sys.executable,
                              os.path.join(PROJ, "apps", "ilha.py"),
                              "notificar", titulo, texto],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,
                             start_new_session=True)
        except Exception:
            pass
    _mostrar(titulo, texto,
             segundos=30 if estilo == "alertas" else 5, app=app)
    if prefs["som"]:
        _tocar_som()
    _registrar(titulo, texto, app, "entregue")
    return {"entregue": True, "segurada": False, "app": app,
            "estilo": estilo, "estado": "entregue"}


# ---------------- horário automático ----------------
def _minutos(hhmm):
    try:
        h, m = str(hhmm).split(":")
        return int(h) * 60 + int(m)
    except Exception:
        return None


def dentro_do_horario(modo, agora=None):
    horario = modo.get("horario") or {}
    if not horario.get("ativo"):
        return False
    ini, fim = _minutos(horario.get("inicio")), _minutos(horario.get("fim"))
    if ini is None or fim is None or ini == fim:
        return False
    agora = agora or datetime.datetime.now()
    atual = agora.hour * 60 + agora.minute
    if ini < fim:
        return ini <= atual < fim
    return atual >= ini or atual < fim  # atravessa a meia-noite (Sono)


def verificar_horario(agora=None):
    """Chamado pela barra de menus a cada poucos segundos: liga o
    modo cujo horário começou e desliga o que o horário ligou.
    Foco ligado na mão não é desligado pelo horário."""
    dados = ler()
    ativo = modo_ativo(dados)
    if ativo and dados.get("origem") == "horario" \
            and not dentro_do_horario(ativo, agora):
        desativar()
        return ("desligou", ativo["nome"])
    if not ativo:
        for modo in dados["modos"]:
            if dentro_do_horario(modo, agora):
                ativar(modo["id"], origem="horario")
                return ("ligou", modo["nome"])
    return None


# ---------------- ícone desenhado (sem emoji) ----------------
def _corte_icone(c, cx, cy, fundo):
    """Cor do circulo atras do glifo, pra recorte limpo (sem o
    stipple pontilhado antigo, que quadriculava a lua/maleta/
    controle na foto de 2026-12-25). Quem chama pode passar
    `fundo`; sem ele, le a cor do item ja desenhado embaixo
    (Ajustes desenha o circulo colorido antes de chamar)."""
    if fundo:
        return fundo
    try:
        for item in reversed(c.find_overlapping(cx - 2, cy - 2,
                                                cx + 2, cy + 2)):
            cor = c.itemcget(item, "fill")
            if cor:
                return cor
    except Exception:
        pass
    return "#000000"


def desenhar_icone(c, cx, cy, icone, cor="#ffffff", tam=22, fundo=None):
    """Desenha o ícone do modo com formas simples, branco sobre o
    círculo colorido — igual aos símbolos do Foco da Apple.
    Recortes (crescente da lua, tampa da maleta, botoes do
    controle) sao desenho limpo, nunca stipple."""
    import math
    r = tam / 2
    corte = _corte_icone(c, cx, cy, fundo)
    if icone == "lua":
        # crescente de verdade: arco de fora + arco de dentro
        pts = []
        for i in range(25):
            a = math.radians(55 + i * 250 / 24)
            pts += [cx + r * math.cos(a), cy + r * math.sin(a)]
        for i in range(25):
            a = math.radians(305 - i * 250 / 24)
            pts += [cx + r * 0.42 + r * 0.82 * math.cos(a),
                    cy - r * 0.18 + r * 0.82 * math.sin(a)]
        c.create_polygon(pts, fill=cor, outline="", smooth=True)
    elif icone == "maleta":
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        from liquid import _rr
        _rr(c, cx - r * 0.42, cy - r * 0.92, cx + r * 0.42,
            cy - r * 0.3, r * 0.3, fill="", outline=cor,
            width=max(2, tam * 0.11))
        _rr(c, cx - r * 1.05, cy - r * 0.38, cx + r * 1.05,
            cy + r * 0.85, r * 0.22, fill=cor, outline="")
        c.create_line(cx - r * 1.05, cy + r * 0.14, cx + r * 1.05,
                      cy + r * 0.14, fill=corte,
                      width=max(1.5, tam * 0.07))
        _rr(c, cx - r * 0.27, cy - r * 0.02, cx + r * 0.27,
            cy + r * 0.32, r * 0.08, fill=cor, outline=corte,
            width=max(1.5, tam * 0.06))
    elif icone == "pessoa":
        c.create_oval(cx - r * 0.46, cy - r * 0.98, cx + r * 0.46,
                      cy - r * 0.06, fill=cor, outline="")
        pts = []
        for i in range(25):
            a = math.pi * i / 24
            pts += [cx - r * 1.02 * math.cos(a),
                    cy + r * 1.0 - r * 0.78 * math.sin(a)]
        c.create_polygon(pts, fill=cor, outline="", smooth=True)
    elif icone == "cama":
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        from liquid import _rr
        _rr(c, cx - r * 1.1, cy - r * 0.9, cx - r * 0.78,
            cy + r * 0.62, r * 0.14, fill=cor, outline="")
        _rr(c, cx + r * 0.82, cy - r * 0.38, cx + r * 1.1,
            cy + r * 0.62, r * 0.12, fill=cor, outline="")
        _rr(c, cx - r * 0.66, cy - r * 0.58, cx + r * 0.04,
            cy - r * 0.08, r * 0.13, fill=cor, outline="")
        _rr(c, cx - r * 1.1, cy - r * 0.02, cx + r * 1.1,
            cy + r * 0.56, r * 0.16, fill=cor, outline="")
        c.create_line(cx + r * 0.24, cy + r * 0.06, cx + r * 0.24,
                      cy + r * 0.48, fill=corte,
                      width=max(1.5, tam * 0.06), capstyle="round")
        for dx in (-0.92, 0.92):
            c.create_line(cx + dx * r, cy + r * 0.56, cx + dx * r,
                          cy + r * 0.94, fill=cor,
                          width=max(2, tam * 0.11), capstyle="round")
    elif icone == "livro":
        c.create_polygon(cx, cy - r * 0.62, cx - r * 1.02, cy - r * 0.92,
                         cx - r * 1.02, cy + r * 0.82, cx, cy + r * 0.52,
                         fill=cor, outline="")
        c.create_polygon(cx, cy - r * 0.62, cx + r * 1.02, cy - r * 0.92,
                         cx + r * 1.02, cy + r * 0.82, cx, cy + r * 0.52,
                         fill=cor, outline="")
        c.create_line(cx, cy - r * 0.62, cx, cy + r * 0.52,
                      fill=corte, width=max(1.5, tam * 0.07),
                      capstyle="round")
    elif icone == "controle":
        c.create_oval(cx - r * 1.28, cy - r * 0.58, cx - r * 0.05,
                      cy + r * 0.98, fill=cor, outline="")
        c.create_oval(cx + r * 0.05, cy - r * 0.58, cx + r * 1.28,
                      cy + r * 0.98, fill=cor, outline="")
        c.create_rectangle(cx - r * 0.72, cy - r * 0.58,
                           cx + r * 0.72, cy + r * 0.52,
                           fill=cor, outline="")
        # cruz direcional recortada + dois botoes recortados
        c.create_line(cx - r * 0.52, cy - r * 0.02, cx - r * 0.14,
                      cy - r * 0.02, fill=corte,
                      width=max(2, tam * 0.1), capstyle="round")
        c.create_line(cx - r * 0.33, cy - r * 0.21, cx - r * 0.33,
                      cy + r * 0.17, fill=corte,
                      width=max(2, tam * 0.1), capstyle="round")
        for bx, by in ((0.42, -0.2), (0.72, 0.1)):
            c.create_oval(cx + r * bx - r * 0.13, cy + r * by - r * 0.13,
                          cx + r * bx + r * 0.13, cy + r * by + r * 0.13,
                          fill=corte, outline="")
    elif icone == "estrela":
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            raio = r if i % 2 == 0 else r * 0.45
            pts += [cx + raio * math.cos(ang), cy + raio * math.sin(ang)]
        c.create_polygon(pts, fill=cor, outline="")
    elif icone == "coracao":
        c.create_oval(cx - r, cy - r * 0.85, cx, cy + r * 0.15,
                      fill=cor, outline="")
        c.create_oval(cx, cy - r * 0.85, cx + r, cy + r * 0.15,
                      fill=cor, outline="")
        c.create_polygon(cx - r * 0.92, cy - r * 0.1, cx + r * 0.92,
                         cy - r * 0.1, cx, cy + r, fill=cor, outline="")
    elif icone == "casa":
        c.create_polygon(cx - r * 1.08, cy - r * 0.12, cx, cy - r,
                         cx + r * 1.08, cy - r * 0.12, fill=cor,
                         outline="")
        c.create_rectangle(cx - r * 0.74, cy - r * 0.12,
                           cx + r * 0.74, cy + r * 0.92,
                           fill=cor, outline="")
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        from liquid import _rr
        _rr(c, cx - r * 0.2, cy + r * 0.28, cx + r * 0.2,
            cy + r * 0.92, r * 0.16, fill=corte, outline="")
    elif icone == "sol":
        c.create_oval(cx - r * 0.52, cy - r * 0.52, cx + r * 0.52,
                      cy + r * 0.52, fill=cor, outline="")
        for i in range(8):
            ang = i * math.pi / 4
            c.create_line(cx + r * 0.72 * math.cos(ang),
                          cy + r * 0.72 * math.sin(ang),
                          cx + r * 1.05 * math.cos(ang),
                          cy + r * 1.05 * math.sin(ang),
                          fill=cor, width=max(2, tam * 0.11),
                          capstyle="round")
    else:
        c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=cor, outline="")


# ---------------- painel rápido (Central de Controle) ----------------
def _icone_pil(d, cx, cy, icone, cor, corte, tam, E):
    """Mesmo glifo de desenhar_icone(), desenhado em imagem
    (painel em 3x com cache, igual aos polimentos de hoje)."""
    import math
    r = tam / 2 * E
    cx, cy = cx * E, cy * E

    def rr(x1, y1, x2, y2, raio, **kw):
        d.rounded_rectangle([cx + x1 * r, cy + y1 * r, cx + x2 * r,
                             cy + y2 * r], radius=raio * r, **kw)

    def el(x1, y1, x2, y2, **kw):
        d.ellipse([cx + x1 * r, cy + y1 * r, cx + x2 * r,
                   cy + y2 * r], **kw)

    def ln(x1, y1, x2, y2, largura, fill):
        d.line([cx + x1 * r, cy + y1 * r, cx + x2 * r, cy + y2 * r],
               fill=fill, width=max(2, round(largura * r)))

    if icone == "lua":
        pts = []
        for i in range(33):
            a = math.radians(55 + i * 250 / 32)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        for i in range(33):
            a = math.radians(305 - i * 250 / 32)
            pts.append((cx + r * 0.42 + r * 0.82 * math.cos(a),
                        cy - r * 0.18 + r * 0.82 * math.sin(a)))
        d.polygon(pts, fill=cor)
    elif icone == "maleta":
        rr(-0.42, -0.92, 0.42, -0.3, 0.3, outline=cor,
           width=max(2, round(tam * 0.11 * E)))
        rr(-1.05, -0.38, 1.05, 0.85, 0.22, fill=cor)
        ln(-1.05, 0.14, 1.05, 0.14, 0.14, corte)
        rr(-0.27, -0.02, 0.27, 0.32, 0.08, fill=cor, outline=corte,
           width=max(2, round(tam * 0.06 * E)))
    elif icone == "pessoa":
        el(-0.46, -0.98, 0.46, -0.06, fill=cor)
        pts = [(cx - r * 1.02 * math.cos(math.pi * i / 32),
                cy + r * 1.0 - r * 0.78 * math.sin(math.pi * i / 32))
               for i in range(33)]
        d.polygon(pts, fill=cor)
    elif icone == "cama":
        rr(-1.1, -0.9, -0.78, 0.62, 0.14, fill=cor)
        rr(0.82, -0.38, 1.1, 0.62, 0.12, fill=cor)
        rr(-0.66, -0.58, 0.04, -0.08, 0.13, fill=cor)
        rr(-1.1, -0.02, 1.1, 0.56, 0.16, fill=cor)
        ln(0.24, 0.06, 0.24, 0.48, 0.12, corte)
        for dx in (-0.92, 0.92):
            ln(dx, 0.56, dx, 0.94, 0.22, cor)
    elif icone == "livro":
        d.polygon([(cx, cy - r * 0.62), (cx - r * 1.02, cy - r * 0.92),
                   (cx - r * 1.02, cy + r * 0.82), (cx, cy + r * 0.52)],
                  fill=cor)
        d.polygon([(cx, cy - r * 0.62), (cx + r * 1.02, cy - r * 0.92),
                   (cx + r * 1.02, cy + r * 0.82), (cx, cy + r * 0.52)],
                  fill=cor)
        ln(0, -0.62, 0, 0.52, 0.14, corte)
    elif icone == "controle":
        el(-1.28, -0.58, -0.05, 0.98, fill=cor)
        el(0.05, -0.58, 1.28, 0.98, fill=cor)
        d.rectangle([cx - r * 0.72, cy - r * 0.58, cx + r * 0.72,
                     cy + r * 0.52], fill=cor)
        ln(-0.52, -0.02, -0.14, -0.02, 0.2, corte)
        ln(-0.33, -0.21, -0.33, 0.17, 0.2, corte)
        for bx, by in ((0.42, -0.2), (0.72, 0.1)):
            el(bx - 0.13, by - 0.13, bx + 0.13, by + 0.13, fill=corte)
    elif icone == "estrela":
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            raio = r if i % 2 == 0 else r * 0.45
            pts.append((cx + raio * math.cos(ang),
                        cy + raio * math.sin(ang)))
        d.polygon(pts, fill=cor)
    elif icone == "coracao":
        el(-1, -0.85, 0, 0.15, fill=cor)
        el(0, -0.85, 1, 0.15, fill=cor)
        d.polygon([(cx - r * 0.92, cy - r * 0.1),
                   (cx + r * 0.92, cy - r * 0.1), (cx, cy + r)],
                  fill=cor)
    elif icone == "casa":
        d.polygon([(cx - r * 1.08, cy - r * 0.12), (cx, cy - r),
                   (cx + r * 1.08, cy - r * 0.12)], fill=cor)
        d.rectangle([cx - r * 0.74, cy - r * 0.12, cx + r * 0.74,
                     cy + r * 0.92], fill=cor)
        rr(-0.2, 0.28, 0.2, 0.92, 0.16, fill=corte)
    elif icone == "sol":
        el(-0.52, -0.52, 0.52, 0.52, fill=cor)
        for i in range(8):
            ang = i * math.pi / 4
            ln(0.72 * math.cos(ang), 0.72 * math.sin(ang),
               1.05 * math.cos(ang), 1.05 * math.sin(ang), 0.22, cor)
    else:
        el(-1, -1, 1, 1, fill=cor)


def painel():
    """Painel de vidro no canto superior direito, igual ao Foco da
    Central de Controle: tocar num modo liga, tocar de novo desliga.

    Polimento visual 2026-12-25 (ordem dele 02:27, só visual):
    era laje azul-marinho plana com raio desenhado 34 e recorte
    28, icones com stipple pontilhado, sem hover, rodape solto e
    nome longo por cima do horario/interruptor. Agora vidro
    escuro estilo Central de Controle desenhado em imagem 3x com
    cache (redesenha so em hover/clique/mudanca, leve pro Core 2
    Duo/UTM SE), raio do desenho = raio do recorte, icones
    limpos, hover/apertado/maozinha, pilulas no rodape e nome
    truncado com reticencias medindo na fonte."""
    import tkinter as tk
    sys.path.insert(0, os.path.join(PROJ, "apps"))
    try:
        from macbook import tema_tk, _tem_compositor
    except Exception:
        tema_tk = lambda r: r
        _tem_compositor = lambda: False
    r = tk.Tk(); r.title("Foco")
    r.overrideredirect(True); r.attributes("-topmost", True)
    tema_tk(r)
    W, RAIO, MARG = 384, 28, 16
    TOPO, LINHA_H, LINHA_GAP, RODAPE_H = 88, 56, 8, 64
    dados = ler()
    H = (TOPO + len(dados["modos"]) * (LINHA_H + LINHA_GAP)
         - LINHA_GAP + RODAPE_H)
    x = r.winfo_screenwidth() - W - MARG
    r.geometry(f"{W}x{H}+{x}+46")
    # vidro de verdade so com compositor; sem ele (Xvfb/UTM sem
    # composicao) alpha vira laje opaca atras — fica opaco mesmo,
    # com gradiente e fio de luz desenhados
    try:
        r.attributes("-alpha", 0.97 if _tem_compositor() else 1.0)
    except Exception:
        pass
    tela = tk.Canvas(r, width=W, height=H, highlightthickness=0, bd=0,
                     bg="#191b23", cursor="arrow")
    tela.pack(fill="both", expand=True)
    regioes = []          # (x1, y1, x2, y2, id) em px da janela
    estado = {"hover": None, "apertado": None, "recortado": False}
    cache = {}

    # ---- desenho em imagem 3x, com cache ----
    E = 3
    fontes = {}

    def fonte(peso, px):
        chave = (peso, px)
        if chave not in fontes:
            from PIL import ImageFont
            f = None
            for fp in (f"/usr/share/fonts/truetype/noto/NotoSans-{peso}.ttf",
                       "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
                try:
                    f = ImageFont.truetype(fp, px * E)
                    break
                except Exception:
                    pass
            fontes[chave] = f
        return fontes[chave]

    def rgb(cor):
        try:
            return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))
        except Exception:
            return (191, 90, 242)

    def mistura(a, b, t):
        return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

    def luminancia(cor):
        return 0.299 * cor[0] + 0.587 * cor[1] + 0.114 * cor[2]

    def texto(d, x, cy, conteudo, f, cor, ancora="l"):
        caixa = d.textbbox((0, 0), conteudo, font=f)
        larg = (caixa[2] - caixa[0]) / E
        px = x * E
        if ancora == "c":
            px -= (caixa[2] - caixa[0]) / 2
        elif ancora == "r":
            px -= caixa[2] - caixa[0]
        d.text((px - caixa[0],
                cy * E - (caixa[3] - caixa[1]) / 2 - caixa[1]),
               conteudo, font=f, fill=cor)
        return larg

    def largura(d, conteudo, f):
        caixa = d.textbbox((0, 0), conteudo, font=f)
        return (caixa[2] - caixa[0]) / E

    def truncar(d, conteudo, f, maximo):
        if largura(d, conteudo, f) <= maximo:
            return conteudo
        while conteudo and largura(d, conteudo + "…", f) > maximo:
            conteudo = conteudo[:-1].rstrip()
        return conteudo + "…" if conteudo else "…"

    def gradiente(img, caixa, raio, topo, base):
        # so o recorte da caixa (nada de imagem cheia por linha:
        # era ~1s por redesenho e o clique andava atrasado)
        from PIL import Image, ImageDraw
        x1, y1, x2, y2 = [round(v * E) for v in caixa]
        larg, alt = max(1, x2 - x1), max(1, y2 - y1)
        grad = Image.new("RGBA", (larg, alt))
        gd = ImageDraw.Draw(grad)
        for y in range(alt):
            gd.line([(0, y), (larg, y)],
                    fill=mistura(topo, base, y / max(alt - 1, 1))
                    + (255,))
        mascara = Image.new("L", (larg, alt), 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            [0, 0, larg - 1, alt - 1], radius=raio * E, fill=255)
        img.paste(grad, (x1, y1), mascara)

    def pilula(d, caixa, raio, fill, outline=None, largura_linha=1):
        d.rounded_rectangle([v * E for v in caixa], radius=raio * E,
                            fill=fill, outline=outline,
                            width=max(1, round(largura_linha * E)))

    def sino(d, cx, cy, cor, cortado=True):
        # sininho desenhado (sem emoji): cupula, saia e bolinha
        d.pieslice([(cx - 6) * E, (cy - 8) * E, (cx + 6) * E,
                    (cy + 4) * E], 180, 360, fill=cor)
        d.polygon([((cx - 6) * E, (cy - 2) * E),
                   ((cx + 6) * E, (cy - 2) * E),
                   ((cx + 8) * E, (cy + 5) * E),
                   ((cx - 8) * E, (cy + 5) * E)], fill=cor)
        d.ellipse([(cx - 2) * E, (cy + 6) * E, (cx + 2) * E,
                   (cy + 10) * E], fill=cor)
        if cortado:
            d.line([(cx - 9) * E, (cy + 9) * E, (cx + 9) * E,
                    (cy - 9) * E], fill=cor, width=2 * E)

    def reloginho(d, cx, cy, cor):
        d.ellipse([(cx - 6) * E, (cy - 6) * E, (cx + 6) * E,
                   (cy + 6) * E], outline=cor, width=max(2, E))
        d.line([cx * E, cy * E, cx * E, (cy - 4) * E], fill=cor,
               width=max(2, E))
        d.line([cx * E, cy * E, (cx + 3) * E, (cy + 1) * E],
               fill=cor, width=max(2, E))

    def desenhar_img(dados, segur, hover, apertado):
        from PIL import Image, ImageDraw, ImageFilter
        img = Image.new("RGBA", (W * E, H * E), (25, 27, 35, 255))
        d = ImageDraw.Draw(img)
        # corpo de vidro escuro: gradiente + fio de luz no topo
        gradiente(img, (0, 0, W, H), RAIO, (44, 47, 58), (26, 28, 37))
        d = ImageDraw.Draw(img)
        pilula(d, (0.5, 0.5, W - 0.5, H - 0.5), RAIO, None,
               outline=(255, 255, 255, 52), largura_linha=1)
        d.arc([1 * E, 1 * E, (2 * RAIO - 1) * E, (2 * RAIO - 1) * E],
              180, 270, fill=(255, 255, 255, 110), width=E)
        d.line([(RAIO) * E, 1 * E, (W - RAIO) * E, 1 * E],
               fill=(255, 255, 255, 110), width=E)
        d.arc([(W - 2 * RAIO + 1) * E, 1 * E, (W - 1) * E,
               (2 * RAIO - 1) * E], 270, 360,
              fill=(255, 255, 255, 110), width=E)
        ativo = dados.get("ativo")
        modo_ativo_d = modo_por_id(ativo, dados) if ativo else None
        # cabecalho
        texto(d, 24, 32, "Foco", fonte("Bold", 21), (255, 255, 255, 255))
        if modo_ativo_d:
            desde = ""
            try:
                desde = time.strftime(
                    " · desde %H:%M",
                    time.localtime(float(dados.get("desde"))))
            except Exception:
                pass
            sub = f"{modo_ativo_d['nome']} ligado{desde}"
        else:
            sub = "Toque num modo para silenciar as notificações"
        texto(d, 24, 62, truncar(d, sub, fonte("Regular", 13), W - 150),
              fonte("Regular", 13), (235, 235, 245, 178))
        # pilula de estado no canto do cabecalho
        rotulo = "Silenciado" if ativo else "Desligado"
        f_est = fonte("SemiBold", 12)
        larg_est = largura(d, rotulo, f_est) + 44
        ex2, ey = W - 24, 32
        ex1 = ex2 - larg_est
        pilula(d, (ex1, ey - 14, ex2, ey + 14), 14,
               (255, 255, 255, 26) if ativo else (255, 255, 255, 16),
               outline=(255, 255, 255, 36))
        sino(d, ex1 + 17, ey, (255, 255, 255, 235) if ativo
             else (235, 235, 245, 150), cortado=bool(ativo))
        texto(d, ex1 + 30, ey, rotulo, f_est,
              (255, 255, 255, 255) if ativo else (235, 235, 245, 190))
        # linhas dos modos
        y = TOPO
        for modo in dados["modos"]:
            ligado = modo["id"] == ativo
            cor_modo = rgb(modo.get("cor", "#bf5af2"))
            claro = luminancia(cor_modo) > 185
            x1, x2 = MARG, W - MARG
            y2 = y + LINHA_H
            cy = y + LINHA_H / 2
            if ligado:
                topo = mistura(cor_modo, (255, 255, 255), 0.10)
                base = mistura(cor_modo, (0, 0, 0), 0.16)
                if apertado == modo["id"]:
                    topo, base = (mistura(topo, (0, 0, 0), 0.12),
                                  mistura(base, (0, 0, 0), 0.12))
                gradiente(img, (x1, y, x2, y2), 20, topo, base)
                d = ImageDraw.Draw(img)
                pilula(d, (x1 + 0.5, y + 0.5, x2 - 0.5, y2 - 0.5), 20,
                       None, outline=(255, 255, 255, 90))
                cor_texto = (29, 29, 31, 255) if claro \
                    else (255, 255, 255, 255)
                cor_sub = (29, 29, 31, 190) if claro \
                    else (255, 255, 255, 215)
            else:
                alfa = 34 if hover == modo["id"] else 22
                if apertado == modo["id"]:
                    alfa = 14
                pilula(d, (x1, y, x2, y2), 20, (255, 255, 255, alfa),
                       outline=(255, 255, 255, 26))
                cor_texto = (255, 255, 255, 255)
                cor_sub = (235, 235, 245, 178)
            # circulo do icone
            cx = x1 + 34
            if ligado:
                pilula(d, (cx - 20, cy - 20, cx + 20, cy + 20), 20,
                       (255, 255, 255, 242))
                glifo = mistura(cor_modo, (0, 0, 0), 0.28) if claro \
                    else cor_modo
                corte = (255, 255, 255, 255)
            else:
                gradiente(img, (cx - 20, cy - 20, cx + 20, cy + 20),
                          20, mistura(cor_modo, (255, 255, 255), 0.14),
                          mistura(cor_modo, (0, 0, 0), 0.10))
                d = ImageDraw.Draw(img)
                glifo = (29, 29, 31, 255) if claro \
                    else (255, 255, 255, 255)
                corte = cor_modo + (255,)
            _icone_pil(d, cx, cy, modo.get("icone", "lua"),
                       glifo + (255,) if len(glifo) == 3 else glifo,
                       corte, tam=21, E=E)
            # interruptor (51x31, igual ao do MacBook)
            sx2 = x2 - 14
            sx1 = sx2 - 51
            if ligado:
                gradiente(img, (sx1, cy - 15.5, sx2, cy + 15.5), 15.5,
                          (52, 199, 89), (40, 180, 76))
                d = ImageDraw.Draw(img)
                pilula(d, (sx1 + 0.5, cy - 15, sx2 - 0.5, cy + 15),
                       15, None, outline=(255, 255, 255, 70))
            else:
                pilula(d, (sx1, cy - 15.5, sx2, cy + 15.5), 15.5,
                       (120, 120, 128, 92) if not ligado
                       else (52, 199, 89, 255),
                       outline=(255, 255, 255, 30))
            bx = sx2 - 15.5 if ligado else sx1 + 15.5
            # sombra so no recorte do botaozinho, nao na imagem toda
            sombra = Image.new("RGBA", (40 * E, 40 * E), (0, 0, 0, 0))
            ImageDraw.Draw(sombra).ellipse(
                [7 * E, 8 * E, 33 * E, 34 * E], fill=(0, 0, 0, 90))
            sombra = sombra.filter(ImageFilter.GaussianBlur(2 * E))
            img.paste(Image.alpha_composite(
                img.crop((round((bx - 20) * E), round((cy - 20) * E),
                          round((bx + 20) * E),
                          round((cy + 20) * E))), sombra),
                (round((bx - 20) * E), round((cy - 20) * E)))
            d = ImageDraw.Draw(img)
            d.ellipse([(bx - 13) * E, (cy - 13) * E, (bx + 13) * E,
                       (cy + 13) * E], fill=(255, 255, 255, 255),
                      outline=(0, 0, 0, 36), width=E)
            # pilula do horario, se houver
            limite_nome = sx1 - 12
            horario = modo.get("horario") or {}
            if horario.get("ativo"):
                rot = f"{horario.get('inicio', '')}–{horario.get('fim', '')}"
                f_hor = fonte("Medium", 12)
                larg_hor = largura(d, rot, f_hor) + 34
                hx2 = sx1 - 10
                hx1 = hx2 - larg_hor
                pilula(d, (hx1, cy - 12, hx2, cy + 12), 12,
                       (0, 0, 0, 52) if ligado
                       else (255, 255, 255, 20),
                       outline=(255, 255, 255, 34))
                reloginho(d, hx1 + 13, cy, cor_sub)
                texto(d, hx1 + 24, cy, rot, f_hor, cor_sub)
                limite_nome = hx1 - 12
            # nome truncado medindo na fonte: nunca encosta no
            # horario nem no interruptor
            nome_x = cx + 34
            texto(d, nome_x, cy,
                  truncar(d, modo.get("nome", "Foco"),
                          fonte("SemiBold", 16), limite_nome - nome_x),
                  fonte("SemiBold", 16), cor_texto)
            y += LINHA_H + LINHA_GAP
        # rodape: seguradas a esquerda (se houver), Ajustes a direita
        ry = H - RODAPE_H / 2
        f_rod = fonte("SemiBold", 13)
        rot_aj = "Ajustes de Foco"
        larg_aj = largura(d, rot_aj, f_rod) + 46
        ax2 = W - MARG
        ax1 = ax2 - larg_aj
        alfa_aj = 40 if hover == "__ajustes__" else 26
        if apertado == "__ajustes__":
            alfa_aj = 16
        pilula(d, (ax1, ry - 17, ax2, ry + 17), 17,
               (255, 255, 255, alfa_aj),
               outline=(255, 255, 255, 40))
        texto(d, ax1 + 16, ry, rot_aj, f_rod, (255, 255, 255, 255))
        # chevron desenhado
        chx = ax2 - 16
        d.line([(chx - 3) * E, (ry - 5) * E, (chx + 2) * E, ry * E,
                (chx - 3) * E, (ry + 5) * E],
               fill=(235, 235, 245, 200), width=2 * E, joint="curve")
        if segur:
            rot_seg = (f"{segur} segurada" if segur == 1
                       else f"{segur} seguradas")
            max_seg = ax1 - MARG - 12
            rot_seg = truncar(d, rot_seg, f_rod, max_seg - 44)
            larg_seg = largura(d, rot_seg, f_rod) + 44
            alfa_seg = 40 if hover == "__seguradas__" else 26
            if apertado == "__seguradas__":
                alfa_seg = 16
            pilula(d, (MARG, ry - 17, MARG + larg_seg, ry + 17), 17,
                   (255, 255, 255, alfa_seg),
                   outline=(255, 255, 255, 40))
            sino(d, MARG + 18, ry, (255, 255, 255, 235))
            texto(d, MARG + 32, ry, rot_seg, f_rod,
                  (255, 255, 255, 255))
        return img.resize((W, H), Image.LANCZOS)

    def assinatura(dados, segur):
        return (dados.get("ativo"), segur,
                tuple((m.get("id"), m.get("nome"), m.get("icone"),
                       m.get("cor"),
                       (m.get("horario") or {}).get("ativo"),
                       (m.get("horario") or {}).get("inicio"),
                       (m.get("horario") or {}).get("fim"))
                      for m in dados["modos"]),
                time.strftime("%H:%M",
                              time.localtime(dados["desde"]))
                if dados.get("desde") else "")

    def desenhar():
        dados = ler()
        segur = len(seguradas())
        chave = (assinatura(dados, segur), estado["hover"],
                 estado["apertado"])
        if chave not in cache:
            from PIL import ImageTk
            if len(cache) > 60:
                cache.clear()
            cache[chave] = ImageTk.PhotoImage(desenhar_img(
                dados, segur, estado["hover"], estado["apertado"]))
        # um item de imagem so, trocado no lugar: apagar e recriar
        # gerava Leave falso e comia o clique (teste 2026-12-25)
        if estado.get("item") is None:
            estado["item"] = tela.create_image(
                0, 0, anchor="nw", image=cache[chave])
        else:
            tela.itemconfig(estado["item"], image=cache[chave])
        # regioes clicaveis na mesma geometria do desenho
        regioes.clear()
        y = TOPO
        for modo in dados["modos"]:
            regioes.append((MARG, y, W - MARG, y + LINHA_H, modo["id"]))
            y += LINHA_H + LINHA_GAP
        ry = H - RODAPE_H / 2
        if segur:
            regioes.append((MARG, ry - 17, W // 2, ry + 17,
                            "__seguradas__"))
        regioes.append((W // 2, ry - 17, W - MARG, ry + 17,
                        "__ajustes__"))
        # recorte arredondado so com a janela ja na tela: antes de
        # mapear, o XShape derruba o processo (BadWindow). Raio do
        # recorte = raio do desenho (antes 28 x 34 desalinhados).
        if r.winfo_ismapped() and not estado["recortado"]:
            try:
                from macbook import aplicar_cantos_arredondados
                aplicar_cantos_arredondados(r, W, H, raio=RAIO)
                estado["recortado"] = True
            except Exception:
                pass

    def regiao_em(ex, ey):
        for x1, y1, x2, y2, mid in regioes:
            if x1 <= ex <= x2 and y1 <= ey <= y2:
                return mid
        return None

    def movimento(e):
        mid = regiao_em(e.x, e.y)
        if mid != estado["hover"]:
            estado["hover"] = mid
            tela.configure(cursor="hand2" if mid else "arrow")
            desenhar()

    def apertar(e):
        estado["apertado"] = regiao_em(e.x, e.y)
        if estado["apertado"]:
            desenhar()

    def soltar(e):
        mid = estado["apertado"]
        estado["apertado"] = None
        if not mid or regiao_em(e.x, e.y) != mid:
            desenhar()
            return
        if mid in ("__ajustes__", "__seguradas__"):
            subprocess.Popen(
                [sys.executable,
                 os.path.join(PROJ, "apps", "ajustes.py"),
                 "--pagina=foco"], start_new_session=True)
            r.destroy(); return
        if ler().get("ativo") == mid:
            desativar()
        else:
            ativar(mid)
        desenhar()

    def sair(_e):
        # nao limpa o apertado: soltar fora ja cancela no soltar()
        if estado["hover"]:
            estado["hover"] = None
            tela.configure(cursor="arrow")
            desenhar()

    tela.bind("<Motion>", movimento)
    tela.bind("<ButtonPress-1>", apertar)
    tela.bind("<ButtonRelease-1>", soltar)
    tela.bind("<Leave>", sair)
    r.bind_all("<Escape>", lambda e: r.destroy())
    # painel vivo: se o Foco mudar por fora (atalho, horario,
    # Ajustes), os interruptores acompanham sozinhos
    _assinatura = [None]

    def _vigiar():
        try:
            dados = ler()
            atual = assinatura(dados, len(seguradas()))
            if atual != _assinatura[0]:
                _assinatura[0] = atual
                desenhar()
            r.after(1500, _vigiar)
        except Exception:
            pass
    r.after(1500, _vigiar)
    # fecha ao clicar fora, mas so depois de ter tido foco de verdade
    # (senao o painel se fechava sozinho ao abrir)
    _teve_foco = [False]
    r.bind("<FocusIn>", lambda e: _teve_foco.__setitem__(0, True))

    def _saiu(_e):
        if _teve_foco[0]:
            r.after(150, lambda: r.destroy()
                    if r.focus_get() is None else None)
    r.bind("<FocusOut>", _saiu)
    desenhar()
    r.after(80, desenhar)  # agora mapeado: recorta os cantos
    r.focus_force()
    r.mainloop()



def _teste():
    import tempfile
    global CONF, SEGURADAS, HISTORICO, CONFIG_GERAL
    pasta = tempfile.mkdtemp(prefix="foco-teste-")
    CONF = os.path.join(pasta, "foco.json")
    SEGURADAS = os.path.join(pasta, "seguradas.json")
    HISTORICO = os.path.join(pasta, "historico.json")
    CONFIG_GERAL = os.path.join(pasta, "config.json")
    assert [m["nome"] for m in modos()][:3] == \
        ["Não Perturbe", "Trabalho", "Pessoal"]
    ativar("trabalho", avisar=False)
    assert modo_ativo()["nome"] == "Trabalho"
    r = notificar("Lembrete", "Reunião em 10 min")
    assert r["segurada"] and len(seguradas()) == 1, r
    modo, lista = desativar(avisar=False)
    assert modo["nome"] == "Trabalho" and len(lista) == 1
    assert seguradas() == [] and modo_ativo() is None
    novo = criar_modo("Art & Tech", "estrela", "#ffd60a",
                      {"ativo": True, "inicio": "08:00", "fim": "12:00"})
    assert dentro_do_horario(novo, datetime.datetime(2026, 12, 16, 10, 0))
    assert not dentro_do_horario(novo, datetime.datetime(2026, 12, 16, 13, 0))
    sono = editar_modo("sono", horario={"ativo": True, "inicio": "23:00",
                                        "fim": "07:00"})
    assert dentro_do_horario(sono, datetime.datetime(2026, 12, 16, 2, 0))
    ligou = verificar_horario(datetime.datetime(2026, 12, 16, 10, 0))
    assert ligou == ("ligou", "Art & Tech"), ligou
    desligou = verificar_horario(datetime.datetime(2026, 12, 16, 13, 0))
    assert desligou == ("desligou", "Art & Tech"), desligou
    # Ajustes > Notificacoes: estilo Nenhum e app desligado
    _salvar_json(CONFIG_GERAL, {"notif_estilo": "nenhum"})
    r = notificar("Lembrete", "só nos recentes")
    assert r["estado"] == "recentes" and r["app"] == "lembretes", r
    _salvar_json(CONFIG_GERAL, {"notif_apps": {
        "atalhos": {"permitir": False, "estilo": "alertas"}}})
    r = notificar("Atalho", "desligado", app="atalhos")
    assert r["estado"] == "desligada" and len(historico()) == 3, r
    limpar_historico()
    assert historico() == []
    print("foco --teste OK: modos, segurar/resumo, criar modo, horário, "
          "notificações por app")


def main():
    args = sys.argv[1:]
    if not args or args[0] == "painel":
        painel(); return
    cmd = args[0]
    if cmd == "--teste":
        _teste()
    elif cmd == "listar":
        ativo = ler().get("ativo")
        for m in modos():
            print(("* " if m["id"] == ativo else "  ") +
                  f"{m['id']}: {m['nome']}")
    elif cmd == "ativo":
        modo = modo_ativo()
        print(modo["nome"] if modo else "")
    elif cmd == "ativar" and len(args) > 1:
        modo = ativar(args[1])
        print(f"Foco {modo['nome']} ligado" if modo else "modo não existe")
    elif cmd == "desativar":
        modo, lista = desativar()
        print(f"Foco desligado; {len(lista)} notificação(ões) segurada(s)"
              if modo else "Nenhum Foco ativo")
    elif cmd == "notificar":
        print(json.dumps(notificar(args[1] if len(args) > 1 else "Aviso",
                                   args[2] if len(args) > 2 else ""),
                         ensure_ascii=False))
    elif cmd == "verificar-horario":
        print(verificar_horario() or "")
    else:
        print(__doc__); sys.exit(1)


if __name__ == "__main__":
    main()
