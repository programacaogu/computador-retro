#!/usr/bin/env python3
"""Ilha Dinamica do Computador Retro (v10.6).

Pílula preta MENOR e bem redondinha (pontas em semicirculo, raio =
metade da altura) no topo-centro, bem onde ficava a faixa branca da
barra de menus (pedidos do Gustavo, 2026-12-16): só preta, SEM icone
nem circulo de camera e sem relogio. Expande suave
para notificacao, musica, timer, atualizacao, Muse pensando e
progresso de AirDrop. Pode ser desativada em Ajustes > Ilha
Dinamica (config ilha_dinamica). Tamanho e posicao tambem la.

Uso:
  ilha.py                      # daemon (fica na tela)
  ilha.py notificar "Titulo" "texto"
  ilha.py musica "Nome da musica" "Artista"
                                  # fica na pilula fechada
                                  # (capinha + equalizador)
  ilha.py musica parar            # tira a musica da Ilha
  ilha.py timer "05:00" "Timer"   # expandido, depois compacto
                                  # com a contagem ate zerar
  ilha.py cronometro              # Live Activity contando pra cima
  ilha.py cronometro parar        # tira so o cronometro da Ilha
  ilha.py airdrop 45 "foto.jpg"   # progresso 0-100
  ilha.py muse "Pensando..."
  ilha.py bateria 82          # carregando, percentual 0-100
  ilha.py volume 70           # HUD de volume (0 = mudo)
  ilha.py brilho 90           # HUD de brilho
  ilha.py esconder

Botao direito na pilula abre o menu da Ilha (2026-12-21):
expandir/recolher, mostrar cada atividade viva (musica,
timer/cronometro, Foco), tirar a musica, ocultar o timer
so da Ilha (ele continua no Relogio), Tamanho e Posicao
com o atual marcado (grava na config e aplica na hora,
sem reiniciar) e Desativar Ilha Dinamica em vermelho
(religa em Ajustes > Ilha Dinamica). Antes o botao
direito tirava a musica em silencio, sem aviso nenhum.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from macbook import MenuVidro, vigiar_resolucao

HOME = os.path.expanduser("~")
CONF = os.path.join(HOME, ".config/computador-retro/config.json")
EVENTO = os.path.join(HOME, ".local/share/computador-retro/ilha-evento.json")

_cache_json = {}

def _ler_json_cache(caminho):
    """JSON guardado por data+tamanho (2026-12-24, medido): o
    vigia da Ilha olha config/evento/Foco 5x/s pra sempre;
    reler e reparsear os mesmos arquivos custava a maior parte
    dos ~0,5% de nucleo parado. Conferir a data e ~15x mais
    barato; mudou o arquivo, rele na hora (mesma latencia)."""
    try:
        st = os.stat(caminho)
        chave = (st.st_mtime_ns, st.st_size)
    except Exception:
        _cache_json.pop(caminho, None)
        return None
    guardado = _cache_json.get(caminho)
    if guardado and guardado[0] == chave:
        return guardado[1]
    try:
        with open(caminho, encoding="utf-8") as f:
            valor = json.load(f)
    except Exception:
        valor = None
    _cache_json[caminho] = (chave, valor)
    return valor

def ler_config():
    cfg = _ler_json_cache(CONF)
    return dict(cfg) if isinstance(cfg, dict) else {}

# Tamanhos da Ilha (fechada w/h, expandida w/h): os mesmos
# dos Ajustes > Ilha Dinamica (pequena/normal/grande).
TAMANHOS = {"pequena": (82, 27, 452, 82),
            "normal": (94, 30, 520, 88),
            "grande": (110, 34, 560, 96)}
ROTULOS_TAMANHO = (("pequena", "Pequena"), ("normal", "Normal"),
                   ("grande", "Grande"))
ROTULOS_POSICAO = (("topo", "No topo"), ("baixo", "Embaixo"))

def _gravar_config(chave, valor, caminho=None):
    """Grava uma chave na config sem apagar as outras
    (mesmo arquivo que os Ajustes leem), de forma atomica."""
    caminho = caminho or CONF
    try:
        from configuracoes import (ler_json_seguro,
                                   salvar_json_atomico)
        cfg = ler_json_seguro(caminho, {})
        if not isinstance(cfg, dict):
            cfg = {}
        cfg[chave] = valor
        salvar_json_atomico(caminho, cfg, indent=1)
    except Exception:
        cfg = {chave: valor}
    return cfg

def _itens_menu(expandido, musica, compacto, foco, tem_evento):
    """Itens do menu de botao direito da Ilha, na ordem:
    (chave, rotulo, ligado, vermelho); chave None = separador.
    So entra o que existe de verdade agora: sem musica nao
    ha Tirar Musica, sem timer nao ha Ocultar Timer."""
    nome_conta = "Cronômetro" if compacto and \
        compacto.get("tipo") == "cronometro" else "Timer"
    pode_expandir = bool(tem_evento or musica or foco or
                         _atividade_viva(compacto))
    itens = [("recolher" if expandido else "expandir",
              "Recolher Ilha" if expandido else "Expandir Ilha",
              expandido or pode_expandir, False)]
    mostrar = []
    if musica:
        mostrar.append(("mostrar-musica", "Mostrar Música",
                        True, False))
    if _atividade_viva(compacto):
        mostrar.append(("mostrar-timer", "Mostrar " + nome_conta,
                        True, False))
    if foco:
        mostrar.append(("mostrar-foco", "Mostrar Foco",
                        True, False))
    if mostrar:
        itens.append((None, "", True, False))
        itens += mostrar
    tirar = []
    if musica:
        tirar.append(("tirar-musica", "Tirar Música da Ilha",
                      True, False))
    if _atividade_viva(compacto):
        tirar.append(("ocultar-timer",
                      "Ocultar " + nome_conta + " da Ilha",
                      True, False))
    if tirar:
        itens.append((None, "", True, False))
        itens += tirar
    itens += [(None, "", True, False),
              ("tamanho", "Tamanho", True, False),
              ("posicao", "Posição", True, False),
              (None, "", True, False),
              ("desativar", "Desativar Ilha Dinâmica",
               True, True)]
    return itens

def enviar(tipo, titulo, texto="", progresso=None, duracao=6,
           icone=None, cor=None, **extra):
    os.makedirs(os.path.dirname(EVENTO), exist_ok=True)
    dados = {"tipo": tipo, "titulo": titulo, "texto": texto,
             "progresso": progresso, "duracao": duracao, "ts": time.time(),
             "icone": icone, "cor": cor}
    dados.update(extra)
    tmp = EVENTO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False)
    os.replace(tmp, EVENTO)
    return dados

# Cor da capa por tipo de evento. O icone em si e DESENHADO no
# Canvas (_desenhar_icone) — nada de glifo/emoji de fonte.
CORES_CAPA = {"notificacao": "#0a84ff", "musica": "#fa2d55",
              "foco": "#bf5af2", "timer": "#ff9f0a",
              "airdrop": "#0a84ff", "muse": "#bf5af2",
              "atualizacao": "#30d158", "bateria": "#30d158",
              "cronometro": "#ff9f0a",
              "volume": "#48484a", "brilho": "#ff9f0a"}


def _cortar(texto, medir, largura_max):
    """Encurta com reticencias medindo a fonte de verdade, igual a
    Ilha do iPhone: nunca corta seco no meio da palavra nem deixa
    o texto passar por baixo das barrinhas de musica / do %."""
    texto = str(texto)
    if largura_max <= 0 or medir(texto) <= largura_max:
        return texto
    # Busca binaria pelo maior pedaco que cabe: poucas medicoes
    # por quadro (medir letra a letra a cada redesenho travava
    # a animacao da Ilha no meio da expansao).
    lo, hi = 0, len(texto)
    while lo < hi:
        meio = (lo + hi + 1) // 2
        if medir(texto[:meio].rstrip() + "…") <= largura_max:
            lo = meio
        else:
            hi = meio - 1
    pedaco = texto[:lo].rstrip()
    # Fragmento de 1-2 letras antes das reticencias ("Te...",
    # "l...") fica feio: volta ate a palavra inteira anterior.
    if pedaco and lo < len(texto) and not texto[lo].isspace():
        # Separador pode ser espaco ou hifen (nome de arquivo):
        # "art-tech-fi..." volta pra "art-tech...".
        corte = max(pedaco.rfind(" "), pedaco.rfind("-"))
        if corte > 0 and len(pedaco) - corte - 1 <= 2:
            pedaco = pedaco[:corte]
    return pedaco.rstrip(" ,;:—-&.") + "…"


def _segundos_de_texto(texto):
    """\"05:00\"/\"1:05:00\"/\"300\" -> segundos; None se nao for tempo."""
    partes = str(texto).strip().split(":")
    try:
        if len(partes) == 1:
            return float(partes[0])
        if len(partes) in (2, 3) and all(p.isdigit() for p in partes):
            seg = 0
            for p in partes:
                seg = seg * 60 + int(p)
            return float(seg)
    except Exception:
        pass
    return None


def _fmt_restante(segundos):
    """Igual ao timer da Apple: 4:57, e 1:04:32 passando de 1h."""
    seg = max(0, int(round(segundos)))
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def _timer_estado(ev):
    """(restante, fracao, rodando) ou None pro aviso de fim
    (\"Timer terminou\", sem tempo: mantem titulo/texto)."""
    if ev.get("fim"):
        restante = max(0.0, float(ev["fim"]) - time.time())
        total = float(ev.get("total") or restante or 1)
        return restante, min(1.0, restante / total), True
    if ev.get("restante") is not None:
        restante = max(0.0, float(ev["restante"]))
        total = float(ev.get("total") or restante or 1)
        return restante, min(1.0, restante / total), False
    seg = _segundos_de_texto(ev.get("titulo", ""))
    if seg is not None:
        return seg, 1.0, False
    return None


def _timer_vivo(ev):
    """Timer que merece atividade compacta: rodando com fim no
    futuro ou pausado com restante. "Timer terminou"/alarme nao
    (sem fim/restante) e timer zerado tambem nao."""
    if not ev or ev.get("tipo") != "timer":
        return False
    if ev.get("fim"):
        return float(ev["fim"]) > time.time()
    if ev.get("pausado") and ev.get("restante") is not None:
        return float(ev["restante"]) > 0
    return False


def _crono_estado(ev):
    """(decorrido, None, rodando): conta pra cima sozinha pelo
    inicio_epoch (acum = o que ja tinha antes de continuar);
    pausado congela no acum. Igual a Live Activity do
    Cronometro do iPhone."""
    acum = float(ev.get("acum") or 0)
    if ev.get("inicio_epoch"):
        return acum + max(0.0, time.time()
                          - float(ev["inicio_epoch"])), None, True
    return acum, None, False


def _contagem_estado(ev):
    """Timer (pra baixo) ou cronometro (pra cima), mesmo formato
    (segundos, fracao, rodando) pra pilula e pra expandida."""
    if ev and ev.get("tipo") == "cronometro":
        return _crono_estado(ev)
    return _timer_estado(ev)


def _atividade_viva(ev):
    """Timer vivo ou cronometro rodando/pausado com tempo ou
    voltas: merece a atividade compacta na pilula fechada."""
    if _timer_vivo(ev):
        return True
    if not ev or ev.get("tipo") != "cronometro":
        return False
    return bool(ev.get("inicio_epoch")
                or float(ev.get("acum") or 0) > 0
                or ev.get("voltas"))


def _largura_compacta(ev):
    """Largura da pilula compacta sob medida da contagem
    (icone a esquerda, respiro no meio, tempo a direita)."""
    estado = _contagem_estado(ev)
    texto = _fmt_restante(estado[0]) if estado else "0:00"
    medir = _medir(_fonte("semibold", 17, 4), 4)
    return max(146, min(212, round(60 + medir(texto) + 14)))


def _lados(timer_ev, musica_ev, foco_modo):
    """(esquerda, direita, meio) da pilula fechada, igual as
    Live Activities do iPhone: uma atividade de cada lado do
    miolo preto. Musica + timer + Foco: capinha a esquerda,
    contagem a direita e o Foco miudo no meio. So musica: o
    equalizador ocupa a direita; so timer: icone + contagem."""
    tem_timer = bool(timer_ev and _atividade_viva(timer_ev))
    if musica_ev and tem_timer:
        return ("musica", "timer",
                "foco" if foco_modo else None)
    if musica_ev and foco_modo:
        return ("musica", "foco", None)
    if musica_ev:
        return ("musica", "equalizador", None)
    if tem_timer and foco_modo:
        return ("foco", "timer", None)
    if tem_timer:
        return ("timer", "contagem", None)
    if foco_modo:
        return ("foco", None, None)
    return (None, None, None)


def _largura_fechada(timer_ev, musica_ev, foco_modo, w0):
    """Largura da pilula fechada sob medida das atividades:
    miolo preto respirando no meio, lados sem apertar."""
    esq, dir_, meio = _lados(timer_ev, musica_ev, foco_modo)
    if not esq or (esq == "foco" and not dir_):
        return w0
    if esq == "timer":
        return _largura_compacta(timer_ev)
    if dir_ == "timer":
        estado = _contagem_estado(timer_ev)
        texto = _fmt_restante(estado[0]) if estado else "0:00"
        medir = _medir(_fonte("semibold", 17, 4), 4)
        base = 50 + medir(texto) + 32 + (32 if meio else 0)
        return max(202 if meio else 170, min(250, round(base)))
    return 154  # musica + equalizador ou musica + Foco


_X_FORMA = {}

def _conexao_forma():
    """Conexao X propria e reaproveitada so pro recorte
    (XShape). Antes cada aplicacao abria e fechava uma
    conexao nova; alem de custar no PC fraco, o erro era
    engolido em silencio e ninguem sabia se tinha recortado."""
    if "disp" in _X_FORMA:
        return _X_FORMA
    import ctypes
    x11 = ctypes.CDLL("libX11.so.6")
    xext = ctypes.CDLL("libXext.so.6")
    VP, UL, IN = ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int
    x11.XOpenDisplay.restype = VP
    x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
    x11.XDefaultScreen.restype = IN
    x11.XDefaultScreen.argtypes = [VP]
    x11.XRootWindow.restype = UL
    x11.XRootWindow.argtypes = [VP, IN]
    x11.XCreatePixmap.restype = UL
    x11.XCreatePixmap.argtypes = [VP, UL, IN, IN, IN]
    x11.XCreateGC.restype = VP
    x11.XCreateGC.argtypes = [VP, UL, UL, VP]
    x11.XSetForeground.argtypes = [VP, VP, UL]
    x11.XFillRectangle.argtypes = [VP, UL, VP, IN, IN, IN, IN]
    x11.XFillArc.argtypes = [VP, UL, VP, IN, IN, IN, IN, IN, IN]
    x11.XQueryTree.restype = IN
    x11.XQueryTree.argtypes = [VP, UL, ctypes.POINTER(UL),
                               ctypes.POINTER(UL),
                               ctypes.POINTER(ctypes.POINTER(UL)),
                               ctypes.POINTER(ctypes.c_uint)]
    x11.XFree.argtypes = [VP]
    x11.XFreePixmap.argtypes = [VP, UL]
    x11.XFreeGC.argtypes = [VP, VP]
    x11.XFlush.argtypes = [VP]
    x11.XSync.argtypes = [VP, IN]
    xext.XShapeCombineMask.argtypes = [VP, UL, IN, IN, IN, UL, IN]
    xext.XShapeQueryExtents.restype = IN
    xext.XShapeQueryExtents.argtypes = [VP, UL] + \
        [ctypes.POINTER(IN)] * 10
    disp = x11.XOpenDisplay(None)
    if not disp:
        raise OSError("sem display pro XShape")
    _X_FORMA.update(disp=disp, x11=x11, xext=xext,
                     raiz=x11.XRootWindow(
                         disp, x11.XDefaultScreen(disp)))
    return _X_FORMA


def _cadeia_janelas(conexao, win):
    """A janela do Tk e todas as maes ate a filha da raiz.

    O winfo_id() do Tk e a janela INTERNA; quem aparece na
    tela e a externa (wrapper, com o titulo). Recortar so a
    interna deixava a externa retangular: no Xvfb parado o
    fundo vazava pelos cantos e a foto saia redondinha, mas
    no PC real (Mint/xfwm4 sem compositor) a externa e
    pintada de preto e a Ilha virava um retangulo preto
    largo e chapado (Gustavo, 2026-12-26 16:04; medido na
    arvore X: externa 94x30 boundingShaped=0, interna=1).
    A mascara vai em todas da cadeia, sem depender de alfa
    nem de compositor."""
    import ctypes
    x11, disp, raiz = conexao["x11"], conexao["disp"], \
        conexao["raiz"]
    cadeia = [win]
    atual = win
    for _ in range(4):
        r_, pai = ctypes.c_ulong(), ctypes.c_ulong()
        filhos = ctypes.POINTER(ctypes.c_ulong)()
        n = ctypes.c_uint()
        if not x11.XQueryTree(disp, atual, ctypes.byref(r_),
                              ctypes.byref(pai),
                              ctypes.byref(filhos),
                              ctypes.byref(n)):
            break
        if filhos:
            x11.XFree(filhos)
        if not pai.value or pai.value == raiz:
            break
        cadeia.append(pai.value)
        atual = pai.value
    return cadeia


def _forma_aplicada(janela):
    """True se a janela externa esta recortada de verdade
    (XShapeQueryExtents), False se voltou a retangulo,
    None se nem deu pra perguntar. O vigia confere de vez
    em quando: se o gerenciador de janelas remapear a Ilha
    e o recorte cair, ele reaplica em vez de ficar o
    retangulo preto pra sempre."""
    try:
        import ctypes
        conexao = _conexao_forma()
        externa = _cadeia_janelas(conexao,
                                  janela.winfo_id())[-1]
        vals = [ctypes.c_int() for _ in range(10)]
        conexao["xext"].XShapeQueryExtents(
            conexao["disp"], externa,
            *[ctypes.byref(v) for v in vals])
        return bool(vals[0].value)
    except Exception:
        return None


def _aplicar_forma(janela, w, h, raio=None):
    """Recorta a janela de verdade (XShape), sem cantos
    quadrados pretos e sem depender de alfa/compositor.
    Fechada e pilula (raio = metade da altura); expandida
    o raio e menor que a metade (squircle igual a Ilha do
    iPhone, nao uma capsula comprida). A janela ja nasce
    exatamente do tamanho da pilula (94x30 no normal); a
    mascara so tira os cantos. Devolve True so com o
    recorte confirmado na janela externa."""
    try:
        w, h = max(1, int(w)), max(1, int(h))
        conexao = _conexao_forma()
        x11, xext = conexao["x11"], conexao["xext"]
        disp, raiz = conexao["disp"], conexao["raiz"]
        cadeia = _cadeia_janelas(conexao, janela.winfo_id())
        pix = x11.XCreatePixmap(disp, raiz, w, h, 1)
        gc = x11.XCreateGC(disp, pix, 0, None)
        try:
            x11.XSetForeground(disp, gc, 0)
            x11.XFillRectangle(disp, pix, gc, 0, 0, w, h)
            x11.XSetForeground(disp, gc, 1)
            # retangulo bem arredondado: miolo em cruz +
            # circulo em cada canto. Com raio = metade da
            # altura vira a pilula fechada; expandida o
            # raio menor da o squircle da Apple.
            r = h // 2 if raio is None else int(raio)
            r = max(0, min(r, h // 2, w // 2))
            if r == 0:
                x11.XFillRectangle(disp, pix, gc, 0, 0, w, h)
            else:
                x11.XFillRectangle(disp, pix, gc, r, 0,
                                   max(1, w - 2 * r), h)
                x11.XFillRectangle(disp, pix, gc, 0, r, w,
                                   max(1, h - 2 * r))
                for cx, cy in ((0, 0), (w - 2 * r, 0),
                               (0, h - 2 * r),
                               (w - 2 * r, h - 2 * r)):
                    x11.XFillArc(disp, pix, gc, cx, cy,
                                 2 * r, 2 * r, 0, 360 * 64)
            # Interna E externa (wrapper): so a interna
            # era o retangulo preto do PC real.
            for win in cadeia:
                xext.XShapeCombineMask(disp, win, 0, 0, 0,
                                       pix, 0)
            x11.XSync(disp, 0)
        finally:
            x11.XFreePixmap(disp, pix)
            x11.XFreeGC(disp, gc)
            x11.XFlush(disp)
        if _forma_aplicada(janela):
            return True
        if not _X_FORMA.get("avisou"):
            _X_FORMA["avisou"] = True
            print("ilha: XShape nao pegou na janela externa",
                  file=sys.stderr)
        return False
    except Exception as erro:
        if not _X_FORMA.get("avisou"):
            _X_FORMA["avisou"] = True
            print(f"ilha: recorte XShape falhou: {erro}",
                  file=sys.stderr)
        return False


def _desenhar_icone_foco(canvas, cx, cy, icone, cor, corte, tam=34):
    """Icone do modo de Foco desenhado (sem emoji), igual aos
    simbolos da Apple: maleta do Trabalho, pessoa do Pessoal,
    cama do Sono etc. Foto 02:45 (2026-12-18): antes qualquer
    modo mostrava a lua roxa do Nao Perturbe na Ilha."""
    import math as _m
    from liquid import _rr
    r = tam / 2
    if icone == "maleta":  # briefcase.fill
        # Foto 08:30 (2026-12-18): a alca era um arquinho
        # miudo flutuando sobre um corpo achatado e o fecho
        # sumia -- lia como cadeado, nao maleta. Igual ao
        # briefcase.fill da Apple: alca larga de cantos
        # redondos saindo de tras do corpo, corpo mais alto,
        # linha da tampa no terco de cima e fecho maior
        # centrado nela.
        _rr(canvas, cx - r * 0.44, cy - r * 0.8,
            cx + r * 0.44, cy - r * 0.18, r * 0.34,
            fill="", outline=cor,
            width=max(2, tam * 0.105))
        _rr(canvas, cx - r * 1.06, cy - r * 0.3,
            cx + r * 1.06, cy + r * 0.82, r * 0.24,
            fill=cor, outline="")
        canvas.create_line(cx - r * 1.06, cy + r * 0.16,
                           cx + r * 1.06, cy + r * 0.16,
                           fill=corte,
                           width=max(1.5, tam * 0.07))
        _rr(canvas, cx - r * 0.28, cy + r * 0.0,
            cx + r * 0.28, cy + r * 0.34, r * 0.09,
            fill=cor, outline=corte,
            width=max(1.5, tam * 0.065))
    elif icone == "pessoa":  # person.fill
        # Foto 10:46 (2026-12-18): a pessoa era miuda na capa
        # verde, cabeca pequena separada e ombros estreitos e
        # achatados, com vazio em volta -- lia como icone
        # generico de contato. Igual ao person.fill da Apple:
        # cabeca redonda grande, respiro curto e ombros largos
        # em cupula ocupando a capa, base reta embaixo.
        canvas.create_oval(cx - r * 0.54, cy - r * 1.02,
                           cx + r * 0.54, cy + r * 0.06,
                           fill=cor, outline="")
        ombros = []
        for i in range(25):
            a = _m.pi * i / 24
            ombros += [cx - r * 1.28 * _m.cos(a),
                       cy + r * 1.04 - r * 0.86 * _m.sin(a)]
        canvas.create_polygon(*ombros, fill=cor, outline="",
                              smooth=True)
    elif icone == "cama":  # bed.double.fill
        # Foto 09:16 (2026-12-18): a cama era miuda na capa,
        # com a cabeceira um palitinho, o travesseiro uma
        # bolinha fundida no colchao e vazio roxo em cima e
        # embaixo. Igual ao bed.double.fill da Apple: cama
        # larga ocupando a capa, cabeceira grossa de topo
        # redondo, travesseiro comprido, pe da cama mais
        # baixo a direita, dobra do cobertor recortada e
        # pezinhos curtos e firmes.
        _rr(canvas, cx - r * 1.12, cy - r * 0.95, cx - r * 0.78,
            cy + r * 0.7, r * 0.15, fill=cor, outline="")
        _rr(canvas, cx + r * 0.84, cy - r * 0.42, cx + r * 1.12,
            cy + r * 0.7, r * 0.13, fill=cor, outline="")
        _rr(canvas, cx - r * 0.7, cy - r * 0.64, cx + r * 0.02,
            cy - r * 0.08, r * 0.14, fill=cor, outline="")
        _rr(canvas, cx - r * 1.12, cy - r * 0.06, cx + r * 1.12,
            cy + r * 0.58, r * 0.18, fill=cor, outline="")
        canvas.create_line(cx + r * 0.2, cy + r * 0.04,
                           cx + r * 0.2, cy + r * 0.5,
                           fill=corte,
                           width=max(1.5, tam * 0.065),
                           capstyle="round")
        for dx in (-0.94, 0.94):
            canvas.create_line(cx + dx * r, cy + r * 0.58,
                               cx + dx * r, cy + r * 0.95, fill=cor,
                               width=max(2, tam * 0.115),
                               capstyle="round")
    elif icone == "livro":  # book.fill aberto
        # Foto 11:15 (2026-12-18): as paginas com smooth=True
        # encolhiam pra duas bolinhas brancas no meio da capa
        # laranja -- nem lia como livro, era o unico icone de
        # Foco ainda sem polimento. Igual ao book.fill da
        # Apple: livro aberto largo ocupando a capa, paginas
        # com curva no topo e embaixo subindo pra lombada no
        # centro, laterais retas e lombada recortada firme.
        for sinal in (-1, 1):
            pagina = []
            # topo: da lombada (centro, mais baixa) pra ponta
            for i in range(9):
                t = i / 8
                pagina += [cx + sinal * r * 1.08 * t,
                           cy - r * (0.62 + 0.33 * t * t)]
            # lateral reta ate embaixo
            pagina += [cx + sinal * r * 1.08, cy + r * 0.88]
            # pe: da ponta de volta pra lombada
            for i in range(8, -1, -1):
                t = i / 8
                pagina += [cx + sinal * r * 1.08 * t,
                           cy + r * (0.62 + 0.26 * t * t)]
            canvas.create_polygon(*pagina, fill=cor, outline="")
        canvas.create_line(cx, cy - r * 0.62, cx, cy + r * 0.62,
                           fill=corte,
                           width=max(2, tam * 0.075),
                           capstyle="round")
    elif icone == "controle":  # gamecontroller.fill
        # Foto 10:01 (2026-12-18): o controle era uma pilulazinha
        # achatada no meio da capa rosa, com a cruz miuda, so
        # dois botoes em pontinho invisivel e vazio em cima e
        # embaixo -- lia como um remedio, nao controle. Igual
        # ao gamecontroller.fill da Apple: corpo largo ocupando
        # a capa, pegadas descendo nas pontas, barriga recortada
        # embaixo no meio, cruz grande a esquerda, quatro
        # botoes em losango a direita e dois botoezinhos no
        # centro de cima.
        corpo = [(-0.85, -0.72), (-0.3, -0.84), (0.3, -0.84),
                 (0.85, -0.72), (1.22, -0.45), (1.4, 0.05),
                 (1.34, 0.62), (1.06, 0.98), (0.72, 0.9),
                 (0.45, 0.48), (0.0, 0.42), (-0.45, 0.48),
                 (-0.72, 0.9), (-1.06, 0.98), (-1.34, 0.62),
                 (-1.4, 0.05), (-1.22, -0.45)]
        pts = []
        for dx, dy in corpo:
            pts += [cx + dx * r, cy + dy * r]
        canvas.create_polygon(*pts, fill=cor, outline="",
                              smooth=True)
        # Cruz direcional a esquerda.
        canvas.create_line(cx - r * 1.02, cy - r * 0.08,
                           cx - r * 0.36, cy - r * 0.08,
                           fill=corte,
                           width=max(2, tam * 0.115),
                           capstyle="round")
        canvas.create_line(cx - r * 0.69, cy - r * 0.41,
                           cx - r * 0.69, cy + r * 0.25,
                           fill=corte,
                           width=max(2, tam * 0.115),
                           capstyle="round")
        # Quatro botoes em losango a direita.
        for dx, dy in ((0.69, -0.38), (0.99, -0.08),
                       (0.69, 0.22), (0.39, -0.08)):
            canvas.create_oval(cx + dx * r - r * 0.115,
                               cy + dy * r - r * 0.115,
                               cx + dx * r + r * 0.115,
                               cy + dy * r + r * 0.115,
                               fill=corte, outline="")
        # Dois botoezinhos do centro.
        for dx in (-0.15, 0.15):
            canvas.create_oval(cx + dx * r - r * 0.07,
                               cy - r * 0.42,
                               cx + dx * r + r * 0.07,
                               cy - r * 0.28,
                               fill=corte, outline="")
    elif icone == "estrela":
        pts = []
        for i in range(10):
            a = -_m.pi / 2 + i * _m.pi / 5
            raio = r if i % 2 == 0 else r * 0.46
            pts += [cx + raio * _m.cos(a), cy + raio * _m.sin(a)]
        canvas.create_polygon(*pts, fill=cor, outline="", smooth=True)
    elif icone == "coracao":
        canvas.create_oval(cx - r * 0.92, cy - r * 0.78, cx,
                           cy + r * 0.1, fill=cor, outline="")
        canvas.create_oval(cx, cy - r * 0.78, cx + r * 0.92,
                           cy + r * 0.1, fill=cor, outline="")
        canvas.create_polygon(cx - r * 0.88, cy - r * 0.05,
                              cx + r * 0.88, cy - r * 0.05,
                              cx, cy + r, fill=cor, outline="",
                              smooth=True)
    elif icone == "casa":  # house.fill
        # Foto 12:00 (2026-12-18): a casa era uma bolha branca
        # derretida na capa azul -- o smooth=True arredondava o
        # pico e os beirais, as paredes eram estreitas e nao
        # tinha porta, nem lia como casa. Igual ao house.fill
        # da Apple: silhueta firme sem suavizado, telhado largo
        # com beiral avancando sobre as paredes retas ocupando
        # a capa e porta em arco recortada no centro.
        canvas.create_polygon(
            cx, cy - r * 1.12,
            cx + r * 1.26, cy - r * 0.02,
            cx + r * 0.94, cy - r * 0.02,
            cx + r * 0.94, cy + r * 0.96,
            cx - r * 0.94, cy + r * 0.96,
            cx - r * 0.94, cy - r * 0.02,
            cx - r * 1.26, cy - r * 0.02,
            fill=cor, outline="", smooth=False)
        porta = []
        for i in range(13):  # arco da porta, da esquerda pra direita
            a = _m.pi - i * _m.pi / 12
            porta += [cx + r * 0.32 * _m.cos(a),
                      cy + r * 0.34 - r * 0.32 * _m.sin(a)]
        porta += [cx + r * 0.32, cy + r * 0.96,
                  cx - r * 0.32, cy + r * 0.96]
        canvas.create_polygon(*porta, fill=corte, outline="")
    elif icone == "sol":  # sun.max.fill
        canvas.create_oval(cx - r * 0.45, cy - r * 0.45,
                           cx + r * 0.45, cy + r * 0.45,
                           fill=cor, outline="")
        for i in range(8):
            a = i * _m.pi / 4
            canvas.create_line(cx + r * 0.68 * _m.cos(a),
                               cy + r * 0.68 * _m.sin(a),
                               cx + r * 0.95 * _m.cos(a),
                               cy + r * 0.95 * _m.sin(a), fill=cor,
                               width=max(2, tam * 0.1),
                               capstyle="round")
    else:  # lua crescente (moon.fill), poligono unico sem costura
        pontos = []
        for i in range(25):
            a = _m.radians(58 + i * (244 / 24))
            pontos += [cx + r * 0.31 + r * _m.cos(a),
                       cy + r * _m.sin(a)]
        for i in range(25):
            a = _m.radians(-102 - i * (156 / 24))
            pontos += [cx + r * 0.78 + r * 0.84 * _m.cos(a),
                       cy - r * 0.06 + r * 0.84 * _m.sin(a)]
        canvas.create_polygon(*pontos, fill=cor, outline="",
                              smooth=True)


def _desenhar_icone(canvas, cx, cy, tipo, cor_capa, icone=None):
    """Icone DESENHADO no Canvas, igual aos simbolos da Apple —
    antes era um glifo de fonte miudo e fino no meio da
    capa, o que deixava a Ilha com cara de Linux. Branco sobre a
    capa colorida, traco grosso e pontas redondas."""
    from liquid import _rr
    if tipo == "musica":  # nota unica estilo SF Symbol (music.note)
        # Foto 23:15 (2026-12-17): as duas notas ligadas por uma
        # barra reta liam como desenho generico, com as cabecas
        # em ovais chapadas. Agora e a nota unica da Apple:
        # haste fina, bandeira curva descendo da ponta e cabeca
        # oval inclinada, tudo branco e de pontas redondas.
        import math as _m
        # Foto 04:45 (2026-12-18): a cabeca oval grande lia
        # como uma colher borrada e a bandeira sumia. Cabeca
        # menor e mais inclinada, haste colada nela e bandeira
        # curva maior descendo da ponta, igual ao music.note.
        canvas.create_polygon(
            cx + 6, cy - 18, cx + 14, cy - 16, cx + 17, cy - 9,
            cx + 16, cy - 5, cx + 13, cy - 9, cx + 9, cy - 11,
            cx + 6, cy - 11,
            fill="white", outline="", smooth=True)
        canvas.create_line(cx + 7, cy - 17, cx + 7, cy + 11,
                           fill="white", width=3.6, capstyle="round")
        pontos = []
        for i in range(25):  # cabeca inclinada -18 graus
            a = 2 * _m.pi * i / 24
            ex, ey = 9.5 * _m.cos(a), 6.2 * _m.sin(a)
            pontos += [cx - 2 + ex * 0.95 - ey * 0.31,
                       cy + 12 + ex * 0.31 + ey * 0.95]
        canvas.create_polygon(*pontos, fill="white", outline="",
                              smooth=True)
    elif tipo == "timer":  # cronometro estilo Apple
        # Coroa em cima (botaozinho do cronometro) + aro com
        # marcadores nas 4 posicoes e ponteiros delicados com
        # centro redondo: antes era um circulo pelado com dois
        # tracos grossos, cara de relogio generico de Linux.
        # Foto 07:00 (2026-12-18): a coroa encostava no aro e
        # lia como pirulito, com marcadores/ponteiros grossos
        # virando borrao. Igual ao timer da Apple: botaozinho
        # separado por um respiro, aro fino, um marcador so no
        # topo e ponteiro unico delicado com centro pequeno.
        _rr(canvas, cx - 5, cy - 19, cx + 5, cy - 15, 2,
            fill="white", outline="")
        canvas.create_line(cx, cy - 15, cx, cy - 12.5,
                           fill="white", width=3,
                           capstyle="round")
        canvas.create_oval(cx - 14.5, cy - 11.5, cx + 14.5,
                           cy + 17.5, outline="white", width=3.2)
        canvas.create_line(cx, cy - 8, cx, cy - 5.5,
                           fill="white", width=2.6,
                           capstyle="round")
        canvas.create_line(cx, cy + 3, cx + 5.5, cy - 3.5,
                           fill="white", width=3,
                           capstyle="round")
        canvas.create_oval(cx - 1.8, cy + 1.2, cx + 1.8,
                           cy + 4.8, fill="white", outline="")
    elif tipo == "airdrop":  # leque concentrico + ponto
        # Foto 03:30 (2026-12-18): os arcos curtos e achatados
        # (32..148 graus) liam como Wi-Fi. O simbolo do AirDrop
        # e um leque aberto: arcos de -5 a 185 graus descendo
        # dos lados, traco firme e ponto maior colado no arco
        # menor, centrado no foco do leque.
        for r in (19, 13.5, 8):
            canvas.create_arc(cx - r, cy - r, cx + r, cy + r,
                              start=-5, extent=190, style="arc",
                              outline="white", width=3.8)
        canvas.create_oval(cx - 4, cy + 8, cx + 4, cy + 16,
                           fill="white", outline="")
    elif tipo == "atualizacao":  # seta descendo pra bandeja
        # Foto 02:00 (2026-12-18): era uma seta pelada e grossa,
        # cara de icone generico. Agora e o arrow.down.to.line
        # da Apple: seta de traco fino descendo ate a linha da
        # bandeja, com respiro entre a ponta e a linha.
        canvas.create_line(cx, cy - 16, cx, cy + 6, fill="white",
                           width=4, capstyle="round")
        canvas.create_line(cx - 8, cy - 2, cx, cy + 7, cx + 8,
                           cy - 2, fill="white", width=4,
                           capstyle="round", joinstyle="round")
        canvas.create_line(cx - 13, cy + 15, cx + 13, cy + 15,
                           fill="white", width=4, capstyle="round")
    elif tipo == "muse":  # estrela de 4 pontas estilo Apple
        # Foto 23:45 (2026-12-17): antes era um losango grosso e
        # pequeno no meio da capa. Agora a estrela e maior, com
        # os lados bem concavos e a ponta vertical mais alta
        # que a horizontal, igual ao simbolo de IA da Apple.
        # Poligono de 8 pontos ampliado (ponta vertical 18,
        # horizontal 15, concavo em 4.5): a curva parametrica
        # testada lia como cruz, nao como estrela.
        # Foto 06:15 (2026-12-18): o poligono de 8 pontos com
        # smooth arredondava o concavo e a estrela lia como um
        # losango mole na capa. Agora e a curva parametrica do
        # sparkle da Apple: pontas finas, lados bem concavos
        # e ponta vertical mais alta que a horizontal.
        # (A curva parametrica testada lia como sinal de mais;
        # o poligono de 8 pontos SEM smooth mantem o concavo
        # fundo e as pontas finas, conferido em teste isolado.)
        canvas.create_polygon(
            cx, cy - 19, cx + 6, cy - 6, cx + 16, cy,
            cx + 6, cy + 6, cx, cy + 19, cx - 6, cy + 6,
            cx - 16, cy, cx - 6, cy - 6,
            fill="white", outline="", smooth=False)
    elif tipo == "foco" and icone and icone != "lua":
        _desenhar_icone_foco(canvas, cx, cy, icone, "white",
                             cor_capa, tam=34)
    elif tipo == "foco":  # lua crescente desenhada de verdade
        # Antes era um circulo branco menos outro circulo de cor
        # chapada por cima: sobre a capa em degrade o recorte
        # aparecia como uma mancha/costura. Agora a crescente e
        # um poligono so (arco de fora + arco de dentro), sem
        # nada pintado por cima do degrade.
        import math as _m
        # Foto 01:15 (2026-12-18): a crescente era miuda e
        # encostada na esquerda da capa, com vazio roxo a
        # direita. Agora maior, mais grossa e centrada
        # opticamente, igual ao moon.fill da Apple.
        pontos = []
        for i in range(25):  # arco externo, ponta de baixo a de cima
            a = _m.radians(58 + i * (244 / 24))
            pontos += [cx + 5 + 16 * _m.cos(a),
                       cy + 16 * _m.sin(a)]
        for i in range(25):  # arco interno, de volta pra baixo
            a = _m.radians(-102 - i * (156 / 24))
            pontos += [cx + 12.5 + 13.5 * _m.cos(a),
                       cy - 1 + 13.5 * _m.sin(a)]
        canvas.create_polygon(*pontos, fill="white", outline="",
                              smooth=True)
    elif tipo == "bateria":  # raio bolt.fill estilo Apple
        # Foto 04:00 (2026-12-18): era uma pilha generica de
        # contorno fino, cara de icone de Linux, e o estado nem
        # tinha comando pra disparar. Carregando na Ilha do
        # iPhone e o raio preenchido (bolt.fill) sobre o verde:
        # poligono unico, ponta de cima inclinada e base fina.
        canvas.create_polygon(
            cx + 6, cy - 18, cx - 9, cy + 3, cx - 1, cy + 3,
            cx - 6, cy + 18, cx + 10, cy - 4, cx + 2, cy - 4,
            fill="white", outline="", smooth=False)
    else:  # notificacao: sino estilo SF Symbol (bell.fill)
        # Foto 22:30 (2026-12-17): antes era um poligono mole
        # com bolinha solta em cima e outra embaixo, cara de
        # sino de desenho. Agora: cabinho curto, cupula alta
        # com os lados retos, saia aberta embaixo e badalo em
        # semicirculo colado na saia, igual ao sino da Apple.
        # Foto 05:30 (2026-12-18): o sino era estreito e
        # pontudo em cima, com o badalo miudo lendo como um
        # trapezio solto. Agora e o bell.fill da Apple:
        # cabinho redondo, cupula larga de lados retos, saia
        # bem aberta embaixo e badalo em semicirculo maior,
        # com um respiro fino entre ele e a saia.
        canvas.create_oval(cx - 3, cy - 18, cx + 3, cy - 12,
                           fill="white", outline="")
        canvas.create_polygon(
            cx - 15, cy + 9, cx - 12, cy + 2, cx - 12, cy - 4,
            cx - 10, cy - 10, cx - 5, cy - 13, cx + 5, cy - 13,
            cx + 10, cy - 10, cx + 12, cy - 4, cx + 12, cy + 2,
            cx + 15, cy + 9, cx + 8, cy + 10.5, cx, cy + 11,
            cx - 8, cy + 10.5,
            fill="white", outline="", smooth=True)
        canvas.create_arc(cx - 5.5, cy + 8, cx + 5.5, cy + 19,
                          start=180, extent=180, style="pieslice",
                          fill="white", outline="")



# --- Primeiro plano suave (foto 08:00, 2026-12-19) -------------
# Antes tudo era canvas 1x: texto com franja colorida e
# serrilha, capa com contorno duro, nota borrada e equalizador
# aspero. Agora a Ilha inteira (fundo, capa em degrade, icone
# desenhado, texto, equalizador/pontinhos/anel/barra) e
# desenhada em imagem 4x e reduzida com LANCZOS, com cache por
# estado; o recorte da janela (XShape) e os tamanhos nao mudam:
# fechada segue pilula preta sem camera/relógio, expandida o
# mesmo squircle. Sem emoji/glifo de fonte.
_FONTE_CACHE = {}
_IMG_CACHE = {}
_FUNDO_CACHE = {}
_CAPA_CACHE = {}

def _rgb(cor):
    cor = cor.lstrip("#")
    return tuple(int(cor[i:i+2], 16) for i in (0, 2, 4))

def _mix(c1, c2, t):
    a, b = _rgb(c1) if isinstance(c1, str) else c1, \
        _rgb(c2) if isinstance(c2, str) else c2
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))

def _fonte(peso, tam, E):
    chave = (peso, tam, E)
    if chave not in _FONTE_CACHE:
        from PIL import ImageFont
        arq = {"semibold": "NotoSans-SemiBold.ttf",
               "bold": "NotoSans-Bold.ttf",
               "medium": "NotoSans-Medium.ttf"}.get(
                   peso, "NotoSans-Regular.ttf")
        try:
            _FONTE_CACHE[chave] = ImageFont.truetype(
                "/usr/share/fonts/truetype/noto/" + arq,
                round(tam * E))
        except Exception:
            _FONTE_CACHE[chave] = ImageFont.load_default()
    return _FONTE_CACHE[chave]

def _texto(d, x, y, texto, fonte, cor, E, ancora="lm"):
    caixa = d.textbbox((0, 0), texto, font=fonte)
    larg, alt = caixa[2] - caixa[0], caixa[3] - caixa[1]
    dx = x * E - caixa[0] - (larg if ancora[0] == "r" else 0)
    dy = y * E - caixa[1] if ancora[1] == "t" else \
        y * E - alt / 2 - caixa[1]
    d.text((dx, dy), texto, font=fonte, fill=cor)
    return larg / E

def _medir(fonte, E):
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    return lambda t: (d.textbbox((0, 0), t, font=fonte)[2]
                      - d.textbbox((0, 0), t, font=fonte)[0]) / E

def _icone_pil(d, cx, cy, tipo, cor_capa, icone, E, tam=34,
               escala=1.0):
    """Mesma geometria dos icones desenhados de antes, agora
    antisserrilhada na imagem 4x (branco sobre a capa)."""
    import math as _m
    W = (255, 255, 255)
    corte = _mix(cor_capa, "#ffffff", 0.10) \
        if isinstance(cor_capa, str) else cor_capa
    # escala: a geometria foi desenhada pra capa de 54; no
    # HUD de volume/brilho a capa e 42 e o icone encolhe
    # junto (antes o alto-falante encostava nas bordas).
    def X(x):
        return (cx + (x - cx) * escala) * E
    def Y(y):
        return (cy + (y - cy) * escala) * E
    def L(pts, cor=W, larg=3.5):
        d.line([(X(x), Y(y)) for x, y in pts], fill=cor,
               width=max(1, round(larg * escala * E)),
               joint="curve")
    def RR(x1, y1, x2, y2, r, cor=W, contorno=None, larg=1):
        d.rounded_rectangle([X(x1), Y(y1), X(x2), Y(y2)],
                            radius=r * escala * E, fill=cor,
                            outline=contorno,
                            width=max(1, round(larg * escala * E)))
    def OV(x1, y1, x2, y2, cor=W, contorno=None, larg=1):
        d.ellipse([X(x1), Y(y1), X(x2), Y(y2)], fill=cor,
                  outline=contorno,
                  width=max(1, round(larg * escala * E)))
    def PG(pts, cor=W):
        d.polygon([(X(x), Y(y)) for x, y in pts], fill=cor)
    if tipo == "musica":
        PG([(cx+6, cy-18), (cx+14, cy-16), (cx+17, cy-9),
            (cx+16, cy-5), (cx+13, cy-9), (cx+9, cy-11),
            (cx+6, cy-11)])
        L([(cx+7, cy-17), (cx+7, cy+11)], larg=3.6)
        pts = []
        for i in range(25):
            a = 2*_m.pi*i/24
            ex, ey = 9.5*_m.cos(a), 6.2*_m.sin(a)
            pts.append((cx-2+ex*0.95-ey*0.31,
                        cy+12+ex*0.31+ey*0.95))
        PG(pts)
    elif tipo in ("timer", "cronometro"):
        RR(cx-5, cy-19, cx+5, cy-15, 2)
        L([(cx, cy-15), (cx, cy-12.5)], larg=3)
        OV(cx-14.5, cy-11.5, cx+14.5, cy+17.5, cor=None,
           contorno=W, larg=3.2)
        L([(cx, cy-8), (cx, cy-5.5)], larg=2.6)
        L([(cx, cy+3), (cx+5.5, cy-3.5)], larg=3)
        OV(cx-1.8, cy+1.2, cx+1.8, cy+4.8)
    elif tipo == "airdrop":
        for r in (19, 13.5, 8):
            d.arc([X(cx-r), Y(cy-r), X(cx+r), Y(cy+r)],
                  start=175, end=365, fill=W,
                  width=round(3.8 * escala * E))
        OV(cx-4, cy+8, cx+4, cy+16)
    elif tipo == "atualizacao":
        L([(cx, cy-16), (cx, cy+6)], larg=4)
        L([(cx-8, cy-2), (cx, cy+7), (cx+8, cy-2)], larg=4)
        L([(cx-13, cy+15), (cx+13, cy+15)], larg=4)
    elif tipo == "muse":
        PG([(cx, cy-19), (cx+6, cy-6), (cx+16, cy),
            (cx+6, cy+6), (cx, cy+19), (cx-6, cy+6),
            (cx-16, cy), (cx-6, cy-6)])
    elif tipo == "bateria":
        PG([(cx+6, cy-18), (cx-9, cy+3), (cx-1, cy+3),
            (cx-6, cy+18), (cx+10, cy-4), (cx+2, cy-4)])
    elif tipo == "foco" and icone and icone != "lua":
        _icone_foco_pil(d, cx, cy, icone, W, corte, E,
                        tam * escala)
    elif tipo == "foco":
        pts = []
        for i in range(25):
            a = _m.radians(58 + i*(244/24))
            pts.append((cx+5+16*_m.cos(a), cy+16*_m.sin(a)))
        for i in range(25):
            a = _m.radians(-102 - i*(156/24))
            pts.append((cx+12.5+13.5*_m.cos(a),
                        cy-1+13.5*_m.sin(a)))
        PG(pts)
    elif tipo == "volume":  # speaker.wave.2.fill da Apple
        # Foto 18:22 (2026-12-19): mexer no volume nao mostrava
        # nada na Ilha. HUD igual ao iPhone: alto-falante
        # desenhado (corpo + cone) e ondas; no zero, o X do mudo.
        RR(cx-17, cy-6, cx-9, cy+6, 2)
        PG([(cx-10, cy-6), (cx+1, cy-15), (cx+1, cy+15),
            (cx-10, cy+6)])
        if icone == "mudo":
            L([(cx+7, cy-6), (cx+17, cy+6)], larg=3.4)
            L([(cx+17, cy-6), (cx+7, cy+6)], larg=3.4)
        else:
            for r in (8.5, 14.5):
                d.arc([X(cx+2-r), Y(cy-r), X(cx+2+r), Y(cy+r)],
                      start=-52, end=52, fill=W,
                      width=round(3.4 * escala * E))
    elif tipo == "brilho":  # sun.max.fill, mesmo sol do Foco
        _icone_foco_pil(d, cx, cy, "sol", W, corte, E,
                        tam=38 * escala)
    else:  # notificacao: sino
        OV(cx-3, cy-18, cx+3, cy-12)
        PG([(cx-15, cy+9), (cx-12, cy+2), (cx-12, cy-4),
            (cx-10, cy-10), (cx-5, cy-13), (cx+5, cy-13),
            (cx+10, cy-10), (cx+12, cy-4), (cx+12, cy+2),
            (cx+15, cy+9), (cx+8, cy+10.5), (cx, cy+11),
            (cx-8, cy+10.5)])
        d.pieslice([X(cx-5.5), Y(cy+7), X(cx+5.5), Y(cy+17)],
                   start=0, end=180, fill=W)

def _icone_foco_pil(d, cx, cy, icone, cor, corte, E, tam=34):
    import math as _m
    r = tam/2
    def L(pts, c, larg):
        d.line([(x*E, y*E) for x, y in pts], fill=c,
               width=max(1, round(larg*E)), joint="curve")
    def RR(x1, y1, x2, y2, raio, c, contorno=None, larg=1):
        d.rounded_rectangle([x1*E, y1*E, x2*E, y2*E],
                            radius=max(0.5, raio)*E, fill=c,
                            outline=contorno,
                            width=max(1, round(larg*E)))
    def OV(x1, y1, x2, y2, c):
        d.ellipse([x1*E, y1*E, x2*E, y2*E], fill=c)
    def PG(pts, c):
        d.polygon([(x*E, y*E) for x, y in pts], fill=c)
    if icone == "maleta":
        RR(cx-r*0.44, cy-r*0.8, cx+r*0.44, cy-r*0.18, r*0.34,
           None, contorno=cor, larg=max(1.2, tam*0.09))
        RR(cx-r*1.06, cy-r*0.3, cx+r*1.06, cy+r*0.82, r*0.24, cor)
        L([(cx-r*1.06, cy+r*0.16), (cx+r*1.06, cy+r*0.16)],
          corte, max(1, tam*0.07))
        RR(cx-r*0.28, cy, cx+r*0.28, cy+r*0.34, r*0.09, cor,
           contorno=corte, larg=max(1, tam*0.065))
    elif icone == "pessoa":
        OV(cx-r*0.54, cy-r*1.02, cx+r*0.54, cy+r*0.06, cor)
        pts = []
        for i in range(25):
            a = _m.pi*i/24
            pts.append((cx-r*1.28*_m.cos(a),
                        cy+r*1.04-r*0.86*_m.sin(a)))
        PG(pts, cor)
    elif icone == "cama":
        RR(cx-r*1.12, cy-r*0.95, cx-r*0.78, cy+r*0.7, r*0.15, cor)
        RR(cx+r*0.84, cy-r*0.42, cx+r*1.12, cy+r*0.7, r*0.13, cor)
        RR(cx-r*0.7, cy-r*0.64, cx+r*0.02, cy-r*0.08, r*0.14, cor)
        RR(cx-r*1.12, cy-r*0.06, cx+r*1.12, cy+r*0.58, r*0.18, cor)
        L([(cx+r*0.2, cy+r*0.04), (cx+r*0.2, cy+r*0.5)],
          corte, max(1, tam*0.065))
        for dx in (-0.94, 0.94):
            L([(cx+dx*r, cy+r*0.58), (cx+dx*r, cy+r*0.95)],
              cor, max(1.2, tam*0.115))
    elif icone == "livro":
        for sinal in (-1, 1):
            pts = []
            for i in range(9):
                t = i/8
                pts.append((cx+sinal*r*1.08*t,
                            cy-r*(0.62+0.33*t*t)))
            pts.append((cx+sinal*r*1.08, cy+r*0.88))
            for i in range(8, -1, -1):
                t = i/8
                pts.append((cx+sinal*r*1.08*t,
                            cy+r*(0.62+0.26*t*t)))
            PG(pts, cor)
        L([(cx, cy-r*0.62), (cx, cy+r*0.62)], corte,
          max(1.2, tam*0.075))
    elif icone == "controle":
        corpo = [(-0.85,-0.72),(-0.3,-0.84),(0.3,-0.84),
                 (0.85,-0.72),(1.22,-0.45),(1.4,0.05),
                 (1.34,0.62),(1.06,0.98),(0.72,0.9),
                 (0.45,0.48),(0.0,0.42),(-0.45,0.48),
                 (-0.72,0.9),(-1.06,0.98),(-1.34,0.62),
                 (-1.4,0.05),(-1.22,-0.45)]
        PG([(cx+dx*r, cy+dy*r) for dx, dy in corpo], cor)
        L([(cx-r*1.02, cy-r*0.08), (cx-r*0.36, cy-r*0.08)],
          corte, max(1.2, tam*0.115))
        L([(cx-r*0.69, cy-r*0.41), (cx-r*0.69, cy+r*0.25)],
          corte, max(1.2, tam*0.115))
        for dx, dy in ((0.69,-0.38),(0.99,-0.08),
                       (0.69,0.22),(0.39,-0.08)):
            OV(cx+dx*r-r*0.115, cy+dy*r-r*0.115,
               cx+dx*r+r*0.115, cy+dy*r+r*0.115, corte)
        for dx in (-0.15, 0.15):
            OV(cx+dx*r-r*0.07, cy-r*0.42,
               cx+dx*r+r*0.07, cy-r*0.28, corte)
    elif icone == "estrela":
        pts = []
        for i in range(10):
            a = -_m.pi/2 + i*_m.pi/5
            raio = r if i % 2 == 0 else r*0.46
            pts.append((cx+raio*_m.cos(a), cy+raio*_m.sin(a)))
        PG(pts, cor)
    elif icone == "coracao":
        OV(cx-r*0.92, cy-r*0.78, cx, cy+r*0.1, cor)
        OV(cx, cy-r*0.78, cx+r*0.92, cy+r*0.1, cor)
        PG([(cx-r*0.88, cy-r*0.05), (cx+r*0.88, cy-r*0.05),
            (cx, cy+r)], cor)
    elif icone == "casa":
        PG([(cx, cy-r*1.12), (cx+r*1.26, cy-r*0.02),
            (cx+r*0.94, cy-r*0.02), (cx+r*0.94, cy+r*0.96),
            (cx-r*0.94, cy+r*0.96), (cx-r*0.94, cy-r*0.02),
            (cx-r*1.26, cy-r*0.02)], cor)
        pts = []
        for i in range(13):
            a = _m.pi - i*_m.pi/12
            pts.append((cx+r*0.32*_m.cos(a),
                        cy+r*0.34-r*0.32*_m.sin(a)))
        pts += [(cx+r*0.32, cy+r*0.96), (cx-r*0.32, cy+r*0.96)]
        PG(pts, corte)
    elif icone == "sol":
        OV(cx-r*0.45, cy-r*0.45, cx+r*0.45, cy+r*0.45, cor)
        for i in range(8):
            a = i*_m.pi/4
            L([(cx+r*0.68*_m.cos(a), cy+r*0.68*_m.sin(a)),
               (cx+r*0.95*_m.cos(a), cy+r*0.95*_m.sin(a))],
              cor, max(1.2, tam*0.1))
    else:  # lua
        pts = []
        for i in range(25):
            a = _m.radians(58 + i*(244/24))
            pts.append((cx+r*0.31+r*_m.cos(a), cy+r*_m.sin(a)))
        for i in range(25):
            a = _m.radians(-102 - i*(156/24))
            pts.append((cx+r*0.78+r*0.84*_m.cos(a),
                        cy-r*0.06+r*0.84*_m.sin(a)))
        PG(pts, cor)

def _fundo_ilha(w, h, raio, expandido, E):
    """Fundo preto com fio de luz no topo (polimento
    2026-12-25): a expandida sumia na barra escura, sem
    borda nenhuma; agora um contorno branco bem fraco,
    forte no topo e sumindo pra baixo, separa a Ilha do
    fundo sem virar moldura nem laje quadrada (tudo dentro
    do recorte XShape, sem depender de compositor). A
    fechada segue preta lisa, so um fio quase invisivel
    no topo. Cacheado por tamanho: redesenhar a musica
    8x/s nao refaz o fundo."""
    from PIL import Image, ImageChops, ImageDraw
    chave = (w, h, raio, expandido)
    if chave in _FUNDO_CACHE:
        return _FUNDO_CACHE[chave].copy()
    im = Image.new("RGB", (w * E, h * E), (0, 0, 0))
    d = ImageDraw.Draw(im)
    # Preenche 2 px alem da mascara: a curva do PIL e o
    # arco da mascara diferem subpixel e a borda virava
    # pontilhado no canto; quem define a curva e a
    # mascara, com o fundo solido atras dela.
    d.rounded_rectangle([-2 * E, -2 * E, w * E - 1 + 2 * E,
                         h * E - 1 + 2 * E],
                        radius=(raio + 2) * E,
                        fill=(9, 9, 11) if expandido else (0, 0, 0))
    for alfa, topo in ((34 if expandido else 16, True),
                       (12, False)):
        if not expandido and not topo:
            continue
        camada = Image.new("RGBA", (w * E, h * E), (0, 0, 0, 0))
        cd = ImageDraw.Draw(camada)
        cd.rounded_rectangle(
            [round(1.5 * E), round(1.5 * E),
             w * E - 1 - round(1.5 * E),
             h * E - 1 - round(1.5 * E)],
            radius=max(1, (raio - 1.5) * E),
            outline=(255, 255, 255, alfa), width=E)
        masc = Image.new("L", (w * E, h * E), 0)
        md = ImageDraw.Draw(masc)
        corte = int(h * E * (0.45 if topo else 0.7))
        for yy in range(h * E):
            if topo:
                v = max(0, 255 - 255 * yy // max(1, corte))
            else:
                v = max(0, 255 * (yy - corte)
                        // max(1, h * E - corte))
            if v:
                md.line([(0, yy), (w * E, yy)], fill=v)
        camada.putalpha(ImageChops.multiply(
            camada.getchannel("A"), masc))
        im.paste(camada, (0, 0), camada)
    if len(_FUNDO_CACHE) > 16:
        _FUNDO_CACHE.clear()
    _FUNDO_CACHE[chave] = im
    return im.copy()


def _capa_ilha(cor, lado, E):
    """Capa em degrade suave com raio proporcional ao lado
    (54 -> 14, 42 -> 11, 24 -> 6), cacheada: antes o
    degrade de 216 linhas era refeito a cada quadro da
    musica. Degrade mais manso e contorno menos claro:
    menos cara de plastico com gloss."""
    from PIL import Image, ImageDraw
    chave = (cor, lado)
    if chave in _CAPA_CACHE:
        return _CAPA_CACHE[chave]
    raio = round(lado * 0.26)
    capa = Image.new("RGB", (lado * E, lado * E))
    cd = ImageDraw.Draw(capa)
    topo = _mix(cor, "#ffffff", 0.26)
    base = _mix(cor, "#000000", 0.10)
    for yy in range(lado * E):
        cd.line([(0, yy), (lado * E, yy)],
                fill=_mix(topo, base, yy / max(1, lado * E - 1)))
    masc = Image.new("L", (lado * E, lado * E), 0)
    ImageDraw.Draw(masc).rounded_rectangle(
        [0, 0, lado * E - 1, lado * E - 1], radius=raio * E,
        fill=255)
    if len(_CAPA_CACHE) > 16:
        _CAPA_CACHE.clear()
    _CAPA_CACHE[chave] = (capa, masc, raio)
    return capa, masc, raio


def _anel_ilha(d, cx, cy, fracao, cor, E):
    """Anel do timer/cronometro com pontas redondas rente
    ao traco (antes o ponto da ponta, centrado na borda
    externa, fazia um calombo no topo do anel)."""
    import math as _m
    r_fora, larg = 15.5, 5
    r_meio = r_fora - larg / 2
    caixa = [(cx - r_fora) * E, (cy - r_fora) * E,
             (cx + r_fora) * E, (cy + r_fora) * E]
    d.ellipse(caixa, outline=_mix(cor, (0, 0, 0), 0.72),
              width=round(larg * E))
    if fracao > 0:
        d.arc(caixa, start=270, end=270 + 360 * fracao,
              fill=cor, width=round(larg * E))
        for ang in (90, 90 - 360 * fracao):
            a = _m.radians(ang)
            px = cx + r_meio * _m.cos(a)
            py = cy - r_meio * _m.sin(a)
            d.ellipse([(px - larg / 2) * E, (py - larg / 2) * E,
                       (px + larg / 2) * E, (py + larg / 2) * E],
                      fill=cor)


def _img_ilha(w, h, raio, expandido, ev, foco_modo,
              compacto=None, musica=None):
    import math as _m
    from PIL import Image, ImageDraw, ImageTk
    animando = (expandido and ev and
                ev.get("tipo") in ("musica", "muse")) or \
        (not expandido and musica)
    contando = (expandido and ev and
                (ev.get("fim") or ev.get("inicio_epoch"))) or \
        (not expandido and compacto and
         (compacto.get("fim") or compacto.get("inicio_epoch")))
    chave = (w, h, round(raio), expandido,
             str(ev) if ev else "", str(foco_modo),
             str(compacto) if compacto else "",
             str(musica) if musica else "",
             int(time.time()*8) if animando else
             int(time.time()) if contando else 0)
    if chave in _IMG_CACHE:
        return _IMG_CACHE[chave]
    E = 4
    # Raio inteiro, o mesmo que _aplicar_forma recorta:
    # raio fracionario no desenho e inteiro na mascara
    # deixava franja preta pontilhada no canto (foto
    # 03:05). Fundo cacheado com fio de luz no topo.
    raio = int(raio)
    im = _fundo_ilha(w, h, raio, expandido, E)
    d = ImageDraw.Draw(im, "RGBA")
    if not expandido or not ev:
        # Pilula fechada com as atividades dividindo os lados
        # (foto 04:39, 2026-12-21): antes a musica sumia depois
        # de expandir, o timer tomava a pilula toda e o Foco
        # desaparecia atras dele. Igual ao iPhone: capinha da
        # musica / icone do Foco a esquerda, contagem do timer
        # ou equalizador a direita, miolo preto no meio.
        esq, dir_, meio = _lados(compacto, musica, foco_modo)

        def capa_mini(cx):
            cy = h / 2
            lado = 24
            x0, y0 = cx - lado / 2, cy - lado / 2
            capa, masc, raio_capa = _capa_ilha("#fa2d55",
                                               lado, E)
            im.paste(capa, (round(x0 * E), round(y0 * E)), masc)
            dd = ImageDraw.Draw(im, "RGBA")
            dd.rounded_rectangle(
                [x0 * E, y0 * E, (x0 + lado) * E - 1,
                 (y0 + lado) * E - 1], radius=raio_capa * E,
                outline=_mix("#fa2d55", "#ffffff", 0.30)
                + (200,), width=E)
            # Nota branca miuda (mesma geometria da capa grande,
            # escala 0.58): bandeira, haste e cabeca inclinada.
            k = 0.58
            dd.polygon([((cx + dx * k) * E, (cy + dy * k) * E)
                        for dx, dy in ((6, -18), (14, -16),
                                       (17, -9), (16, -5),
                                       (13, -9), (9, -11),
                                       (6, -11))],
                       fill=(255, 255, 255))
            dd.line([((cx + 7 * k) * E, (cy - 17 * k) * E),
                     ((cx + 7 * k) * E, (cy + 11 * k) * E)],
                    fill=(255, 255, 255), width=round(2.2 * E))
            pts = []
            for i in range(25):
                a = 2 * _m.pi * i / 24
                ex, ey = 9.5 * k * _m.cos(a), 6.2 * k * _m.sin(a)
                pts.append(((cx - 2 * k + ex * 0.95
                             - ey * 0.31) * E,
                            (cy + 12 * k + ex * 0.31
                             + ey * 0.95) * E))
            dd.polygon(pts, fill=(255, 255, 255))
            return dd

        def equalizador(x_fim):
            dd = ImageDraw.Draw(im, "RGBA")
            t = time.time()
            for i in range(4):
                onda = abs(_m.sin(t * 3.4 + i * 2.3)) * 0.62 + \
                    abs(_m.sin(t * 5.7 + i * 3.1 + 1.3)) * 0.38
                alt = 7 + 12 * onda
                x = x_fim - 2 - (3 - i) * 9.5
                dd.rounded_rectangle(
                    [(x - 2) * E, (h / 2 - alt / 2) * E,
                     (x + 2) * E, (h / 2 + alt / 2) * E],
                    radius=2 * E,
                    fill=_mix("#fa2d55", "#ffffff", onda * 0.22))

        def icone_foco(cx):
            _icone_foco_pil(
                d, cx, h / 2, foco_modo.get("icone", "lua"),
                _rgb(foco_modo.get("cor", "#bf5af2")),
                (0, 0, 0), E, tam=20)

        def contagem():
            restante, _fracao, rodando = _contagem_estado(compacto)
            laranja = (255, 159, 10)
            cor_tempo = laranja if rodando else (174, 174, 178)
            texto = _fmt_restante(restante)
            _texto(d, w - 14, h / 2, texto,
                   _fonte("semibold", 17, E), cor_tempo, E,
                   ancora="rm")
            if not rodando:
                # Pausado ao lado de outra atividade: as duas
                # barrinhas cinza antes da contagem.
                larg = _medir(_fonte("semibold", 17, E), E)(texto)
                for dx in (-3.2, 3.2):
                    bx = w - 14 - larg - 12 + dx
                    d.rounded_rectangle(
                        [(bx - 1.4) * E, (h / 2 - 4.5) * E,
                         (bx + 1.4) * E, (h / 2 + 4.5) * E],
                        radius=1.4 * E, fill=cor_tempo)

        if esq == "timer":
            # So o timer: cronometro laranja a esquerda e a
            # contagem a direita, como ja era. Pausado: contagem
            # cinza e duas barrinhas no lugar do ponteiro.
            restante, _fracao, rodando = _contagem_estado(compacto)
            laranja = (255, 159, 10)
            cor_tempo = laranja if rodando else (174, 174, 178)
            cx, cy = 24, h / 2
            d.rounded_rectangle(
                [(cx - 4) * E, (cy - 13) * E, (cx + 4) * E,
                 (cy - 10) * E], radius=1.5 * E, fill=laranja)
            d.line([(cx * E, (cy - 10) * E),
                    (cx * E, (cy - 8) * E)],
                   fill=laranja, width=round(2.4 * E))
            d.ellipse([(cx - 9.5) * E, (cy - 8) * E,
                       (cx + 9.5) * E, (cy + 11) * E],
                      outline=laranja, width=round(2.6 * E))
            if rodando:
                d.line([(cx * E, (cy + 1.5) * E),
                        ((cx + 4.5) * E, (cy - 3) * E)],
                       fill=laranja, width=round(2.6 * E),
                       joint="curve")
                d.ellipse([(cx - 1.6) * E, (cy - 0.1) * E,
                           (cx + 1.6) * E, (cy + 3.1) * E],
                          fill=laranja)
            else:
                for dx in (-3.2, 3.2):
                    d.rounded_rectangle(
                        [(cx + dx - 1.4) * E, (cy - 3) * E,
                         (cx + dx + 1.4) * E, (cy + 6) * E],
                        radius=1.4 * E, fill=cor_tempo)
            _texto(d, w - 14, h / 2, _fmt_restante(restante),
                   _fonte("semibold", 17, E), cor_tempo, E,
                   ancora="rm")
        elif esq == "musica":
            d = capa_mini(23)
            if dir_ == "timer":
                contagem()
            elif dir_ == "foco":
                icone_foco(w - 21)
            else:
                equalizador(w - 11)
            if meio == "foco":
                icone_foco(w / 2)
        elif esq == "foco":
            icone_foco(21 if dir_ else 20)
            if dir_ == "timer":
                contagem()
    else:
        cor = ev.get("cor") if isinstance(ev.get("cor"), str) \
            and len(ev["cor"]) == 7 and ev["cor"].startswith("#") \
            else CORES_CAPA.get(ev.get("tipo", "notificacao"),
                                CORES_CAPA["notificacao"])
        # Margem unica de 20 dos dois lados (antes a capa
        # ficava a 18 e cada valor a direita a 22, 28 ou
        # 32, conforme o estado: desalinhado de estado pra
        # estado). Capa cacheada, raio proporcional, icone
        # escalado junto com a capa.
        lado = min(54, h-30)
        x0, y0 = 20, (h-lado)//2
        capa, masc, raio_capa = _capa_ilha(cor, lado, E)
        im.paste(capa, (x0*E, y0*E), masc)
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle(
            [x0*E, y0*E, (x0+lado)*E-1, (y0+lado)*E-1],
            radius=raio_capa*E,
            outline=_mix(cor, "#ffffff", 0.30)+(200,),
            width=E)
        d.line([((x0+raio_capa)*E, (y0+1)*E),
                ((x0+lado-raio_capa)*E, (y0+1)*E)],
               fill=(255, 255, 255, 42), width=E)
        _icone_pil(d, x0+lado/2, h/2,
                   ev.get("tipo", "notificacao"), cor,
                   icone=ev.get("icone"), E=E,
                   escala=lado/54)
        titulo = str(ev.get("titulo", ""))
        if ev.get("progresso") is not None and \
                float(ev["progresso"]) >= 100 and \
                ev.get("tipo") == "airdrop":
            titulo = "AirDrop concluído"
        timer_estado = _timer_estado(ev) \
            if ev.get("tipo") == "timer" else None
        crono_estado = _crono_estado(ev) \
            if ev.get("tipo") == "cronometro" else None
        if ev.get("tipo") == "timer" and timer_estado:
            # Live Activity de verdade: titulo curto e o
            # horario em que termina (real, do fim do evento);
            # pausado diz Pausado. O restante vai grande a
            # direita, nao escondido num texto generico.
            titulo = "Timer"
            if ev.get("fim"):
                ev = dict(ev, texto="Termina às " + time.strftime(
                    "%H:%M", time.localtime(float(ev["fim"]))))
            elif ev.get("pausado"):
                ev = dict(ev, texto="Pausado")
        if ev.get("tipo") == "cronometro" and crono_estado:
            # Titulo curto e a volta atual embaixo (quem manda e
            # o Relogio); o decorrido vai grande a direita.
            titulo = "Cronômetro"
            if not ev.get("texto"):
                ev = dict(ev, texto="Contando" if crono_estado[2]
                          else "Pausado")
        texto = str(ev.get("texto", ""))
        if ev.get("tipo") in ("bateria", "volume", "brilho"):
            texto = ""  # percentual vai a direita, com a barra
        x_texto = x0 + lado + 14
        reserva = 68 if ev.get("tipo") == "musica" else \
            76 if ev.get("progresso") is not None else \
            74 if ev.get("tipo") == "muse" else \
            164 if ev.get("tipo") == "timer" and timer_estado \
            else 68 if ev.get("tipo") == "timer" else \
            164 if ev.get("tipo") == "cronometro" else \
            102 if ev.get("tipo") == "bateria" else \
            244 if ev.get("tipo") in ("volume", "brilho") else \
            64 if ev.get("tipo") == "notificacao" else \
            48 if ev.get("tipo") == "atualizacao" else 20
        largura_texto = max(40, w-x_texto-reserva)
        largura_sub = max(40, w-x_texto-20) \
            if ev.get("progresso") is not None or \
            ev.get("tipo") == "notificacao" else largura_texto
        if ev.get("progresso") is not None and texto:
            y_titulo, y_texto = h/2-20, h/2+5
        elif texto:
            y_titulo, y_texto = h/2-13, h/2+14
        else:
            y_titulo = y_texto = h/2
        f_t = _fonte("semibold", 20, E)
        f_s = _fonte("regular", 16, E)
        _texto(d, x_texto, y_titulo,
               _cortar(titulo, _medir(f_t, E), largura_texto),
               f_t, (255, 255, 255), E)
        if texto:
            _texto(d, x_texto, y_texto,
                   _cortar(texto, _medir(f_s, E), largura_sub),
                   f_s, (168, 168, 173), E)
        if ev.get("tipo") == "notificacao":
            # "agora" alinhado pelo topo com o titulo, igual
            # a notificacao do iPhone (antes centrado nele).
            _texto(d, w-20, y_titulo-10, "agora",
                   _fonte("regular", 14, E), (142, 142, 147),
                   E, ancora="rt")
        if ev.get("tipo") == "bateria":
            pct = str(ev.get("texto", "")).strip()
            if pct.isdigit():
                _texto(d, w-20, h/2, pct+"%",
                       _fonte("semibold", 26, E), (48, 209, 88),
                       E, ancora="rm")
        if ev.get("tipo") in ("volume", "brilho"):
            # Barra do HUD igual a do iPhone: capsula lisa
            # (antes fina e com risquinhos de segmento, cara
            # de bateria velha), percentual a direita na
            # margem de 20 e a barra terminando antes dele.
            pct_txt = str(ev.get("texto", "")).strip()
            pct = max(0, min(100, int(pct_txt))) \
                if pct_txt.isdigit() else 0
            f_pct = _fonte("semibold", 21, E)
            larg_pct = _medir(f_pct, E)(f"{pct}%")
            x_fim = w - 20 - larg_pct - 14
            x_ini = x_fim - 168
            d.rounded_rectangle(
                [x_ini*E, (h/2-6)*E, x_fim*E, (h/2+6)*E],
                radius=6*E, fill=(58, 58, 60))
            if pct > 0:
                d.rounded_rectangle(
                    [x_ini*E, (h/2-6)*E,
                     max(x_ini+12, x_ini+168*pct/100)*E,
                     (h/2+6)*E], radius=6*E,
                    fill=(255, 255, 255))
            _texto(d, w-20, h/2, f"{pct}%", f_pct,
                   (255, 255, 255), E, ancora="rm")
        if ev.get("tipo") == "atualizacao":
            # Chevron dentro de um disco de vidro delicado
            # (Liquid Glass so neste controle da Ilha, sem
            # voltar o efeito pro sistema todo).
            cx_disco = w - 35
            d.ellipse([(cx_disco-15)*E, (h/2-15)*E,
                       (cx_disco+15)*E, (h/2+15)*E],
                      fill=(255, 255, 255, 18),
                      outline=(255, 255, 255, 38), width=E)
            d.arc([(cx_disco-15)*E, (h/2-15)*E,
                   (cx_disco+15)*E, (h/2+15)*E],
                  start=180, end=360,
                  fill=(255, 255, 255, 70), width=E)
            d.line([((cx_disco-4)*E, (h/2-8)*E),
                    ((cx_disco+4)*E, (h/2)*E),
                    ((cx_disco-4)*E, (h/2+8)*E)],
                   fill=(174, 174, 178),
                   width=round(3.2*E), joint="curve")
        if ev.get("tipo") == "musica":
            t = time.time()
            for i in range(4):
                onda = abs(_m.sin(t*3.4+i*2.3))*0.62 + \
                    abs(_m.sin(t*5.7+i*3.1+1.3))*0.38
                alt = 11+19*onda
                x = w-22-(3-i)*10
                d.rounded_rectangle(
                    [(x-2)*E, (h/2-alt/2)*E,
                     (x+2)*E, (h/2+alt/2)*E],
                    radius=2*E,
                    fill=_mix("#fa2d55", "#ffffff", onda*0.22))
        if ev.get("tipo") == "muse":
            for i in range(3):
                brilho = 0.5+0.5*_m.sin(time.time()*4-i*1.1)
                x = w-24-(2-i)*16
                rp = 3.2+1.6*brilho
                d.ellipse([(x-rp)*E, (h/2-rp)*E,
                           (x+rp)*E, (h/2+rp)*E],
                          fill=_mix("#7a5a94", "#ffffff",
                                    0.2+0.8*brilho))
        if ev.get("tipo") == "timer":
            # Anel proporcional ao que falta (antes fixo em
            # 252 graus, enfeite) + restante grande em laranja
            # a direita, igual a Live Activity da Apple. No
            # aviso de fim, anel cheio e sem contagem.
            restante, fracao = (timer_estado[0], timer_estado[1]) \
                if timer_estado else (0.0, 1.0)
            contagem = _fmt_restante(restante) \
                if timer_estado else ""
            f_conta = _fonte("semibold", 26, E)
            larg_conta = _medir(f_conta, E)(contagem) \
                if contagem else 0
            if contagem:
                _texto(d, w-20, h/2, contagem, f_conta,
                       (255, 159, 10), E, ancora="rm")
            cx = w-20-larg_conta-14-16 if contagem else w-36
            _anel_ilha(d, cx, h/2, fracao, (255, 159, 10), E)
        if ev.get("tipo") == "cronometro" and crono_estado:
            decorrido, _fr, rodando = crono_estado
            cor_conta = (255, 159, 10) if rodando \
                else (174, 174, 178)
            contagem = _fmt_restante(decorrido)
            f_conta = _fonte("semibold", 26, E)
            larg_conta = _medir(f_conta, E)(contagem)
            _texto(d, w-20, h/2, contagem, f_conta, cor_conta,
                   E, ancora="rm")
            # Anel dos segundos correntes (volta a cada minuto),
            # igual ao ponteiro do cronometro da Apple; pausado
            # congela cinza onde parou.
            fracao = (decorrido % 60) / 60.0
            cx = w-20-larg_conta-14-16
            _anel_ilha(d, cx, h/2, fracao, cor_conta, E)
        prog = ev.get("progresso")
        if prog is not None:
            prog = max(0, min(100, float(prog)))
            y_barra = h-17
            x_barra_fim = w-20
            d.rounded_rectangle(
                [x_texto*E, (y_barra-4)*E,
                 x_barra_fim*E, (y_barra+4)*E], radius=4*E,
                fill=(52, 52, 54))
            if prog > 0:
                fim = x_texto + (x_barra_fim-x_texto)*prog/100
                d.rounded_rectangle(
                    [x_texto*E, (y_barra-4)*E,
                     min(x_barra_fim, max(x_texto+8, fim))*E,
                     (y_barra+4)*E],
                    radius=4*E,
                    fill=(48, 209, 88) if prog >= 100
                    else _rgb(cor))
            if prog >= 100:
                cx, cy = w-32, y_titulo
                d.ellipse([(cx-12)*E, (cy-12)*E,
                           (cx+12)*E, (cy+12)*E],
                          fill=(48, 209, 88))
                d.line([((cx-6)*E, cy*E), ((cx-2)*E, (cy+5)*E),
                        ((cx+7)*E, (cy-5)*E)],
                       fill=(255, 255, 255),
                       width=round(3.5*E), joint="curve")
            else:
                _texto(d, w-20, y_titulo, f"{int(prog)}%",
                       _fonte("semibold", 18, E), _rgb(cor),
                       E, ancora="rm")
    foto = ImageTk.PhotoImage(im.resize((w, h), Image.LANCZOS))
    if len(_IMG_CACHE) > 24:
        _IMG_CACHE.clear()
    _IMG_CACHE[chave] = foto
    return foto


_trava_ilha = None

def _instancia_unica():
    """Uma Ilha só, venha o lançamento de onde vier.

    Anti-bug 2026-12-26 (noite, PC real): a Ilha não tinha
    trava própria — quem segurava a segunda cópia era só o
    abrir_app.py, e só quando a primeira também tinha vindo
    por ele. Os Ajustes relançam a Ilha direto
    (python3 ilha.py) e o primeiro boot do UTM também; o
    lançamento seguinte pelo caminho normal (autostart,
    pc/abrir-computador-retro.sh) abria uma SEGUNDA pílula
    por cima — vigia de área de transferência, animações e
    eventos em dobro no Core 2 Duo (medido: 2 processos).
    Trava flock segurada pelo daemon (morreu, soltou; pid
    reusado não barra ninguém), com espera curta porque
    quem relança mata a antiga e sobe a nova no mesmo
    instante (Ajustes): a antiga ainda está soltando.
    Comandos (notificar, musica, --demo...) não passam
    aqui: só o daemon. Na troca de resolução o execv fecha
    o descritor (não-herdável) e a nova encarnação pega a
    trava de novo."""
    global _trava_ilha
    if _trava_ilha is not None:
        return True
    import fcntl
    pasta = os.path.join(HOME, ".config/computador-retro")
    try:
        os.makedirs(pasta, exist_ok=True)
        fd = open(os.path.join(pasta, "ilha.lock"), "w")
    except Exception:
        return True    # sem trava, melhor abrir do que sumir
    for _ in range(15):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fd.write(str(os.getpid()))
            fd.flush()
            _trava_ilha = fd
            return True
        except OSError:
            time.sleep(0.1)
    fd.close()
    return False


def daemon():  # evento velho (>60s) e ignorado ao ligar
    if not _instancia_unica():
        return    # já tem uma Ilha na tela
    import tkinter as tk
    cfg = ler_config()
    if cfg.get("ilha_dinamica", True) is False:
        return  # desativada nos Ajustes
    # v10.6: menor, apenas preta e bem redondinha (mais alta em
    # relacao a largura, pontas em semicirculo). Sem lente/camera.
    # Expandida mais larga e alta que antes (340x82 apertava o
    # titulo e cortava cedo demais): respiro de verdade pros
    # lados, igual a Ilha expandida do iPhone.
    # Expandida mais larga (452 no normal): a 392 o titulo cortava
    # em "Encomendas da Ar..." com a Ilha cheia de vazio embaixo —
    # a Live Activity da Apple e larga e baixa, texto respirando.
    # Foto 19:15 (2026-12-17): expandida mais larga e baixa
    # (520x88 no normal, antes 452x96) — na foto das 18:07 o
    # titulo cortava em "Encomendas da Art..." com vazio embaixo;
    # a Live Activity da Apple e larga, baixa e o texto respira.
    w0, h0, w1, h1 = TAMANHOS.get(cfg.get("ilha_tamanho", "normal"),
                                   TAMANHOS["normal"])
    posicao = cfg.get("ilha_posicao", "topo")
    r = tk.Tk(); r.withdraw(); r.title("Ilha Dinâmica")
    # overrideredirect + topmost: fica ACIMA da barra de menus
    # (tipo "splash" o xfwm punha a ilha atras da barra)
    r.overrideredirect(True)
    r.attributes("-topmost", True)
    tela_w, tela_h = r.winfo_screenwidth(), r.winfo_screenheight()
    inicio = time.time()
    estado = {"w": w0, "h": h0, "alvo_w": w0, "alvo_h": h0,
              "evento": None, "ate": 0, "ultimo_ts": inicio - 5,
              "expandido": False, "compacto": None,
              "musica": None, "largura_musica": w1,
              "largura_timer": w1}

    def recolher():
        # Encolhe pras atividades compactas vivas (musica,
        # timer, Foco dividindo os lados); sem nenhuma, volta
        # pra pilula preta fechada de sempre.
        estado["expandido"] = False
        if not _atividade_viva(estado.get("compacto")):
            estado["compacto"] = None
        esq, dir_, _meio = _lados(estado.get("compacto"),
                                  estado.get("musica"),
                                  estado.get("foco_ativo"))
        estado["alvo_w"] = _largura_fechada(
            estado.get("compacto"), estado.get("musica"),
            estado.get("foco_ativo"), w0)
        estado["alvo_h"] = h0 if not esq or \
            (esq == "foco" and not dir_) else h0 + 4
        despertar()
    # Tamanho pedido = o da pilula fechada (o padrao do
    # Canvas do Tk e 378x284: sem isto, qualquer geometria
    # que escapasse nasceria uma faixa larga).
    canvas = tk.Canvas(r, width=w0, height=h0, bg="black",
                       highlightthickness=0, bd=0)
    canvas.pack(fill="both", expand=True)
    # Fontes (so pra MEDIR o texto) criadas UMA vez e reutilizadas:
    # criar fonte nova a cada redesenho, ou desenhar o texto com o
    # objeto Font, travava a animacao no meio da expansao (a Ilha
    # ficava preta vazia). O desenho usa a tupla de sempre.
    import tkinter.font as tkfont
    f_titulo = tkfont.Font(family="Noto Sans", size=16, weight="bold")
    f_texto = tkfont.Font(family="Noto Sans", size=13)

    def pos(w, h):
        x = (tela_w - w) // 2
        # No topo, onde antes ficava a faixa branca (barra de menus
        # antiga): a ilha ocupa esse lugar, centrada.
        # Embaixo: logo acima da Dock (a 86 a pilula ficava
        # por cima dos icones, foto 2026-12-21 13:30).
        y = 5 if posicao == "topo" else tela_h - h - 126
        r.geometry(f"{w}x{h}+{x}+{y}")

    def raio_atual():
        # Fechada: pilula (raio = metade da altura). Expandida:
        # squircle de raio 36, igual a Ilha do iPhone — antes o
        # raio acompanhava a altura e ela virava uma capsula
        # comprida de pontas em semicirculo. Interpola no caminho
        # pra expansao nao dar salto de formato.
        p = (estado["h"] - h0) / max(1, h1 - h0)
        p = max(0.0, min(1.0, p))
        return min(estado["h"] / 2,
                   (estado["h"] / 2) * (1 - p)
                   + min(32, h1 // 2) * p)

    def forma_alvo():
        # Mascara no maior tamanho (atual ou alvo): trocar a
        # mascara a cada quadro da expansao deixava a uniao
        # pontilhada das mascaras intermediarias no canto
        # superior esquerdo por ~2 s sem compositor (serie de
        # fotos 03:27). Expandindo ela ja nasce no tamanho
        # final; recolhendo acompanha o tamanho atual.
        # Assentada, o remapeamento aplica a forma exata.
        raio = raio_atual()
        if estado["alvo_h"] > int(estado["h"]):
            p_alvo = max(0.0, min(1.0,
                         (estado["alvo_h"] - h0)
                         / max(1, h1 - h0)))
            raio = min(estado["alvo_h"] / 2,
                       (estado["alvo_h"] / 2) * (1 - p_alvo)
                       + min(32, h1 // 2) * p_alvo)
        return (max(int(estado["w"]), estado["alvo_w"]),
                max(int(estado["h"]), estado["alvo_h"]),
                int(raio))

    def desenhar():
        w, h = int(estado["w"]), int(estado["h"])
        canvas.delete("all")
        try:
            foto = _img_ilha(w, h, raio_atual(),
                             estado["expandido"],
                             estado["evento"],
                             estado.get("foco_ativo"),
                             compacto=None if estado["expandido"]
                             else estado.get("compacto"),
                             musica=None if estado["expandido"]
                             else estado.get("musica"))
            estado["_foto"] = foto
            canvas.create_image(0, 0, anchor="nw", image=foto)
        except Exception:
            from liquid import _rr
            _rr(canvas, 0, 0, w, h, raio_atual(), fill="black",
                outline="#232325" if estado["expandido"] else "",
                width=1)

    def animar():
        # desliza suave ate o tamanho alvo (ease-out); parado, nao
        # redesenha (redesenhar 60x/s pesava a CPU a toa)
        mudou = False
        for chave, alvo in (("w", estado["alvo_w"]), ("h", estado["alvo_h"])):
            if abs(alvo - estado[chave]) >= 1:
                estado[chave] += (alvo - estado[chave]) * 0.22
                if abs(alvo - estado[chave]) < 1:
                    estado[chave] = alvo
                mudou = True
        # Musica tocando: as barrinhas dancam de verdade (antes o
        # redesenho so vinha com mudanca de tamanho e elas ficavam
        # congeladas). ~8 quadros/s basta e nao pesa a CPU.
        dancando = (estado["expandido"] and
                    (estado["evento"] or {}).get("tipo")
                    in ("musica", "muse")) or \
            (not estado["expandido"] and estado.get("musica"))
        contando = (estado["expandido"] and
                    ((estado["evento"] or {}).get("fim")
                     or (estado["evento"] or {}).get(
                         "inicio_epoch"))) \
            or (not estado["expandido"]
                and ((estado.get("compacto") or {}).get("fim")
                     or (estado.get("compacto") or {}).get(
                         "inicio_epoch")))
        assinatura = (int(estado["w"]), int(estado["h"]),
                      estado["expandido"],
                      str(estado.get("foco_ativo")),
                      (estado["evento"] or {}).get("ts"),
                      (estado.get("compacto") or {}).get("ts"),
                      (estado.get("musica") or {}).get("ts"),
                      int(time.time() * 8) if dancando else
                      int(time.time()) if contando else 0)
        if mudou:
            estado["remapear"] = True
        elif estado.get("remapear"):
            # Sem compositor, o rastro da borda dos quadros
            # intermediarios fica pintado no canto (pontilhado
            # visto na foto das 17:15): remapeia uma vez quando
            # a expansao para, igual ao Spotlight, pra limpar.
            estado["remapear"] = False
            r.withdraw()
            r.update_idletasks()
            pos(int(estado["w"]), int(estado["h"]))
            _aplicar_forma(r, int(estado["w"]), int(estado["h"]),
                           raio_atual())
            estado["forma"] = (int(estado["w"]),
                               int(estado["h"]),
                               int(raio_atual()))
            r.deiconify()
            r.lift()
            estado["assinatura"] = None
        if mudou or assinatura != estado.get("assinatura"):
            estado["assinatura"] = assinatura
            pos(int(estado["w"]), int(estado["h"]))
            forma = forma_alvo()
            if forma != estado.get("forma"):
                estado["forma"] = forma
                _aplicar_forma(r, forma[0], forma[1], forma[2])
            desenhar()
        # Ritmo adaptativo (2026-12-24, medido): parado, acordar
        # 30x/s custava ~1% de um nucleo nesta maquina rapida so
        # pra conferir que nada mudou — no UTM SE emulado e no
        # PC fraco isso multiplica. Expandindo/encolhendo segue
        # 33 ms; barrinha de musica ja era 8 quadros/s (110 ms);
        # contagem so muda 1x/s, acorda na virada do segundo;
        # parado de vez, 250 ms. Evento novo e clique chamam
        # despertar(), entao nada fica esperando o ritmo lento.
        if mudou or estado.get("remapear"):
            espera = 33
        elif dancando:
            espera = 110
        elif contando:
            espera = max(33, int((1 - (time.time() % 1)) * 1000) + 5)
        else:
            espera = 800  # parado: despertar() acorda na hora
        estado["animar_id"] = r.after(espera, animar)

    def despertar():
        # Cancela a espera lenta e anima ja (evento/clique).
        aid = estado.get("animar_id")
        if aid:
            estado["animar_id"] = None
            try:
                r.after_cancel(aid)
            except Exception:
                pass
            animar()

    def vigiar():
        _antes = (estado["alvo_w"], estado["alvo_h"],
                  estado["expandido"], str(estado.get("foco_ativo")),
                  (estado.get("evento") or {}).get("ts"))
        # lift a cada 200 ms era restack+expose 5x/s pra
        # sempre (2026-12-26 17:50); 1x/s mantem a Ilha acima
        # da barra sem martelar o servidor X
        if time.time() - estado.get("lift_quando", 0) > 1:
            estado["lift_quando"] = time.time()
            try:
                r.lift()  # acima da barra de menus, mesmo fechada
            except Exception:
                pass
        # Recorte ainda de pe? Se o xfwm4 remapear a Ilha e
        # a mascara cair da janela externa, ela volta a ser
        # o retangulo preto largo (2026-12-26 16:04) sem
        # ninguem perceber no codigo. Conferir a cada ~5 s
        # custa uma pergunta ao servidor X; caiu, reaplica.
        if time.time() - estado.get("forma_cheque", 0) > 5:
            estado["forma_cheque"] = time.time()
            if _forma_aplicada(r) is False:
                forma = forma_alvo()
                estado["forma"] = forma
                _aplicar_forma(r, forma[0], forma[1], forma[2])
        try:
            import foco as _foco
            _dados_foco = _ler_json_cache(_foco.CONF)
            if not isinstance(_dados_foco, dict):
                _dados_foco = {}
            if not isinstance(_dados_foco.get("modos"), list) \
                    or not _dados_foco.get("modos"):
                _dados_foco = dict(
                    _dados_foco,
                    modos=[dict(m, horario=dict(m["horario"]))
                           for m in _foco.MODOS_PADRAO])
            modo = _foco.modo_ativo(_dados_foco)
            estado["foco_ativo"] = (
                {"nome": modo["nome"],
                 "icone": modo.get("icone", "lua"),
                 "cor": modo.get("cor", "#bf5af2")} if modo else None)
        except Exception:
            estado["foco_ativo"] = None
        cfg2 = ler_config()
        if cfg2.get("ilha_dinamica", True) is False:
            r.destroy(); return
        ev = _ler_json_cache(EVENTO)
        if not isinstance(ev, dict):
            ev = None
        agora = time.time()
        if ev and ev.get("ts", 0) > estado["ultimo_ts"]:
            estado["ultimo_ts"] = ev["ts"]
            if ev.get("tipo") == "esconder":
                estado["compacto"] = None
                estado["musica"] = None
                estado["expandido"] = False
                estado["alvo_w"], estado["alvo_h"] = w0, h0
            elif ev.get("tipo") == "cronometro-parar":
                # Zerar no Relogio tira so o cronometro; musica
                # e Foco continuam na pilula.
                if (estado.get("compacto") or {}).get(
                        "tipo") == "cronometro":
                    estado["compacto"] = None
                if estado["expandido"] and \
                        (estado["evento"] or {}).get(
                            "tipo") == "cronometro":
                    recolher()
            elif ev.get("tipo") == "musica-parar":
                estado["musica"] = None
                if estado["expandido"] and \
                        (estado["evento"] or {}).get(
                            "tipo") == "musica":
                    recolher()
            else:
                if ev.get("tipo") == "musica":
                    # Musica vira atividade viva: expande agora e
                    # depois fica na pilula fechada ate parar.
                    estado["musica"] = ev
                if _atividade_viva(ev):
                    estado["compacto"] = ev
                elif ev.get("tipo") == "timer":
                    # terminou/alarme: nao sobra compacta atras
                    estado["compacto"] = None
                estado["evento"] = ev
                estado["expandido"] = True
                # Largura sob medida do conteudo, igual a Live
                # Activity da Apple: evento curto ("Nao Perturbe")
                # nao abre a Ilha inteira de 520 com um vazio
                # enorme a direita. So progresso usa a largura
                # cheia (a barra precisa dela); musica tambem
                # encolhe pro conteudo (foto 23:17: a 520 sobrava
                # um vao preto enorme entre o titulo e o
                # equalizador), reservando o grupo das barrinhas.
                if ev.get("tipo") in ("volume", "brilho"):
                    largura = min(w1, 452)  # HUD largo e baixo
                elif ev.get("progresso") is not None:
                    largura = w1
                else:
                    titulo_ev = str(ev.get("titulo", ""))
                    texto_ev = str(ev.get("texto", ""))
                    estado_timer = _contagem_estado(ev) \
                        if ev.get("tipo") in ("timer",
                                              "cronometro") \
                        else None
                    if estado_timer:
                        titulo_ev = "Cronômetro" \
                            if ev.get("tipo") == "cronometro" \
                            else "Timer"
                        texto_ev = texto_ev \
                            if ev.get("tipo") == "cronometro" \
                            else "Termina às 00:00" \
                            if ev.get("fim") else "Pausado"
                    if ev.get("tipo") == "bateria":
                        texto_ev = ""  # percentual vai a direita
                    # Mede com a MESMA fonte PIL do desenho
                    # (20 semibold/16): a fonte Tk de antes era
                    # menor e o texto cortava cabendo na Ilha.
                    medir_t = _medir(_fonte("semibold", 20, 4), 4)
                    medir_s = _medir(_fonte("regular", 16, 4), 4)
                    direita_timer = 196 if estado_timer and \
                        len(_fmt_restante(estado_timer[0])) > 5 \
                        else 164
                    direita = 68 if ev.get("tipo") == "musica" else \
                        direita_timer if estado_timer else \
                        68 if ev.get("tipo") == "timer" else \
                        102 if ev.get("tipo") == "bateria" else \
                        74 if ev.get("tipo") == "muse" else \
                        48 if ev.get("tipo") == "atualizacao" \
                        else 20
                    if ev.get("tipo") == "notificacao":
                        # Titulo reserva o "agora" (72); subtitulo
                        # so a margem (28): largura sem vazio.
                        precisa = 94 + max(
                            medir_t(titulo_ev) + 64,
                            medir_s(texto_ev) + 20)
                    else:
                        precisa = 94 + max(
                            medir_t(titulo_ev),
                            medir_s(texto_ev)) + direita
                    # Notificacao curta nao precisa da minima de
                    # 340: sobrava um vazio grande a direita do
                    # subtitulo (foto 22:33). 292 mantem respiro.
                    # Muse pensando tambem encolhe pro
                    # conteudo (foto 23:45): nos 340 sobrava um
                    # vao preto enorme entre o texto e os
                    # pontinhos; 276 mantem respiro dos dois
                    # lados sem vazio.
                    minimo = 320 if ev.get("tipo") == \
                        "atualizacao" else \
                        318 if ev.get("tipo") == "bateria" else \
                        274 if ev.get("tipo") == "notificacao" else \
                        292 if ev.get("tipo") == "foco" else \
                        min(330, w1) if ev.get("tipo") == "musica" \
                        else min(276, w1) if ev.get("tipo") == \
                        "muse" else min(340, w1)
                    largura = max(minimo, min(w1, precisa))
                estado["largura_evento"] = largura
                if _atividade_viva(ev):
                    estado["largura_timer"] = largura
                if ev.get("tipo") == "musica":
                    estado["largura_musica"] = largura
                # HUD de volume/brilho mais baixo que uma Live
                # Activity, igual ao iPhone (aviso rapido).
                estado["alvo_w"] = largura
                estado["alvo_h"] = h1 - 16 if ev.get("tipo") in \
                    ("volume", "brilho") else h1
                estado["ate"] = agora + float(ev.get("duracao", 6))
        if estado["expandido"] and agora > estado["ate"]:
            recolher()
        compacto = estado.get("compacto")
        if compacto and compacto.get("fim") and \
                agora >= float(compacto["fim"]):
            # Zerou: expande o aviso sozinha (o Relogio tambem
            # manda o dele se estiver aberto; e o mesmo aviso).
            estado["compacto"] = None
            estado["evento"] = {
                "tipo": "timer", "titulo": "Timer terminou",
                "texto": "Hora de voltar!", "ts": agora}
            estado["expandido"] = True
            estado["largura_evento"] = min(w1, 340)
            estado["alvo_w"] = estado["largura_evento"]
            estado["alvo_h"] = h1
            estado["ate"] = agora + 8
        elif not estado["expandido"]:
            # Fechada, a pilula acompanha as atividades vivas:
            # 10:00 -> 9:59 encolhe junto, Foco ligando/
            # desligando e musica parando ajustam a largura.
            if compacto and not _atividade_viva(compacto):
                estado["compacto"] = None
            esq, dir_, _meio = _lados(
                estado.get("compacto"), estado.get("musica"),
                estado.get("foco_ativo"))
            estado["alvo_w"] = _largura_fechada(
                estado.get("compacto"), estado.get("musica"),
                estado.get("foco_ativo"), w0)
            estado["alvo_h"] = h0 if not esq or \
                (esq == "foco" and not dir_) else h0 + 4
        if _antes != (estado["alvo_w"], estado["alvo_h"],
                      estado["expandido"],
                      str(estado.get("foco_ativo")),
                      (estado.get("evento") or {}).get("ts")):
            despertar()
        # fechada e sem atividade viva: 500 ms basta pro
        # evento novo aparecer (antes 200 ms pra sempre);
        # expandida/contando segue 200 ms
        ativo = estado["expandido"] or estado.get("compacto") \
            or estado.get("musica")
        r.after(200 if ativo else 500, vigiar)

    def abrir_lado(lado):
        """Expande mostrando a atividade daquele lado (musica,
        timer/cronometro ou Foco); usado pelo clique no lado
        e pelo Mostrar... do menu de botao direito."""
        if lado in ("timer", "contagem"):
            estado["evento"] = estado["compacto"]
            estado["alvo_w"] = estado.get("largura_timer", w1)
        elif lado in ("musica", "equalizador"):
            estado["evento"] = estado["musica"]
            estado["alvo_w"] = estado.get("largura_musica", w1)
        else:  # foco
            modo = estado.get("foco_ativo") or {}
            estado["evento"] = {
                "tipo": "foco",
                "titulo": modo.get("nome", "Foco"),
                "texto": "Notificações silenciadas",
                "icone": modo.get("icone", "lua"),
                "cor": modo.get("cor", "#bf5af2"),
                "ts": time.time()}
            medir_t = _medir(_fonte("semibold", 20, 4), 4)
            medir_s = _medir(_fonte("regular", 16, 4), 4)
            estado["alvo_w"] = max(292, min(w1, round(
                94 + max(medir_t(estado["evento"]["titulo"]),
                         medir_s("Notificações silenciadas"))
                + 20)))
            estado["largura_evento"] = estado["alvo_w"]
        estado["expandido"] = True
        estado["alvo_h"] = h1
        estado["ate"] = time.time() + 8
        despertar()

    def clicar(e=None):
        if estado["expandido"]:
            recolher()
            return
        esq, dir_, meio = _lados(estado.get("compacto"),
                                 estado.get("musica"),
                                 estado.get("foco_ativo"))
        if not esq:
            if estado["evento"]:
                estado["expandido"] = True
                estado["alvo_w"] = estado.get(
                    "largura_evento", w1)
                estado["alvo_h"] = h1
                estado["ate"] = time.time() + 6
                despertar()
            return
        # Clicar num lado abre a atividade daquele lado (no
        # meio, o Foco), igual a tocar no leading/trailing.
        x = e.x if e is not None else 0
        if meio and abs(x - estado["w"] / 2) < 24:
            lado = meio
        elif x <= estado["w"] / 2:
            lado = esq
        else:
            lado = dir_ or esq
        abrir_lado(lado)

    def _tirar_musica():
        estado["musica"] = None
        if (estado["evento"] or {}).get("tipo") == "musica":
            # Sem isto, clicar na pilula vazia reabria a
            # musica que acabou de ser tirada.
            estado["evento"] = None
            if estado["expandido"]:
                recolher()
        elif not estado["expandido"]:
            recolher()

    def _ocultar_timer():
        # So sai da Ilha: o timer/cronometro continua de
        # verdade no Relogio (nada e cancelado aqui).
        estado["compacto"] = None
        if (estado["evento"] or {}).get("tipo") in (
                "timer", "cronometro"):
            estado["evento"] = None
            if estado["expandido"]:
                recolher()
        elif not estado["expandido"]:
            recolher()

    def _aplicar_tamanho(nome):
        nonlocal w0, h0, w1, h1
        if nome not in TAMANHOS:
            return
        _gravar_config("ilha_tamanho", nome)
        w0, h0, w1, h1 = TAMANHOS[nome]
        for chave in ("largura_evento", "largura_musica",
                      "largura_timer"):
            if estado.get(chave):
                estado[chave] = min(estado[chave], w1)
        if estado["expandido"]:
            estado["alvo_w"] = min(estado["alvo_w"], w1)
            estado["alvo_h"] = h1 - 16 if \
                (estado["evento"] or {}).get("tipo") in \
                ("volume", "brilho") else h1
        else:
            recolher()
        despertar()

    def _aplicar_posicao(nome):
        nonlocal posicao
        if nome not in ("topo", "baixo"):
            return
        _gravar_config("ilha_posicao", nome)
        posicao = nome
        pos(int(estado["w"]), int(estado["h"]))

    def _desativar():
        _gravar_config("ilha_dinamica", False)
        r.destroy()

    def clique_direito(e=None):
        # Menu de botao direito da Ilha (antes ele tirava a
        # musica em silencio): mostrar/tirar cada atividade,
        # tamanho e posicao ao vivo, desativar em vermelho.
        cfg_atual = ler_config()
        tamanho_atual = cfg_atual.get("ilha_tamanho", "normal")
        if tamanho_atual not in TAMANHOS:
            tamanho_atual = "normal"
        posicao_atual = cfg_atual.get("ilha_posicao", "topo")
        def _expandir():
            # Timer/cronometro primeiro (e o evento com
            # contagem), depois musica, Foco e o ultimo aviso.
            if _atividade_viva(estado.get("compacto")):
                abrir_lado("timer")
            elif estado.get("musica"):
                abrir_lado("musica")
            elif estado.get("foco_ativo"):
                abrir_lado("foco")
            else:
                clicar()
        acoes = {
            "expandir": _expandir,
            "recolher": recolher,
            "mostrar-musica": lambda: abrir_lado("musica"),
            "mostrar-timer": lambda: abrir_lado("timer"),
            "mostrar-foco": lambda: abrir_lado("foco"),
            "tirar-musica": _tirar_musica,
            "ocultar-timer": _ocultar_timer,
            "desativar": _desativar,
        }
        estilo = dict(tearoff=0, font=("Noto Sans", 13),
                      bg="#fbfbfd", fg="#1d1d1f",
                      activebackground="#0a84ff",
                      activeforeground="white")
        menu = MenuVidro(r, **estilo)
        for chave, rotulo, ligado, vermelho in _itens_menu(
                estado["expandido"], estado.get("musica"),
                estado.get("compacto"),
                estado.get("foco_ativo"),
                bool(estado.get("evento"))):
            if chave is None:
                menu.add_separator()
            elif chave in ("tamanho", "posicao"):
                sub = MenuVidro(menu, **estilo)
                opcoes = ROTULOS_TAMANHO if chave == "tamanho" \
                    else ROTULOS_POSICAO
                atual = tamanho_atual if chave == "tamanho" \
                    else posicao_atual
                aplicar = _aplicar_tamanho if chave == "tamanho" \
                    else _aplicar_posicao
                for valor, nome in opcoes:
                    sub.add_command(
                        label="  " + nome + (" (atual)"
                                             if valor == atual
                                             else ""),
                        state="disabled" if valor == atual
                        else "normal",
                        command=lambda v=valor, f=aplicar: f(v))
                menu.add_cascade(label="  " + rotulo, menu=sub)
            else:
                menu.add_command(
                    label="  " + rotulo,
                    state="normal" if ligado else "disabled",
                    foreground="#d70015" if vermelho else "#1d1d1f",
                    activeforeground="white",
                    command=acoes[chave])
        x = e.x_root if e is not None else tela_w // 2
        y = e.y_root if e is not None else 40
        # Menu logo abaixo da pilula (no topo) ou logo acima
        # dela (embaixo, sem sair da tela): abrir no ponto do
        # clique punha o primeiro item embaixo da barra.
        menu.update_idletasks()
        altura_menu = menu.winfo_reqheight()
        if posicao == "topo":
            y = max(y + 22, 46)
        else:
            y = max(8, y - altura_menu - 22)
        menu.tk_popup(x, y)
        return "break"
    # Historico da area de transferencia (Spotlight): a Ilha fica
    # sempre rodando, entao e ela quem percebe cada copia nova e
    # anota em clipboard-historico.json. O que ja estava copiado
    # ao ligar nao entra (so copias novas). Desliga em Ajustes >
    # Busca > Historico da Area de Transferencia.
    _copiado_visto = {"texto": None}
    try:
        _copiado_visto["texto"] = r.clipboard_get()
    except Exception:
        pass

    def vigiar_copiados():
        # clipboard_get pede o texto ao dono da selecao (o
        # Firefox, por exemplo) a cada olhada: 1,2 s acordava
        # o app da frente pra sempre, e mesmo com o historico
        # DESLIGADO nos Ajustes (2026-12-26 17:50). Desligado,
        # nem pergunta; ligado, 2,5 s anota igual.
        if ler_config().get("historico_copiados", True) is False:
            r.after(5000, vigiar_copiados)
            return
        try:
            texto = r.clipboard_get()
        except Exception:
            texto = None
        if texto and texto != _copiado_visto["texto"]:
            _copiado_visto["texto"] = texto
            try:
                import area_transferencia as _at
                _at.registrar(texto)
            except Exception:
                pass
        r.after(2500, vigiar_copiados)

    canvas.bind("<Button-1>", clicar)
    canvas.bind("<Button-3>", clique_direito)

    def _ao_mapear(evento):
        # Mapeou (nascimento ou remapeamento pos-expansao):
        # reaplica o recorte na janela que esta na tela
        # agora. Se o Tk/xfwm4 trocar a janela externa no
        # remapeamento, a mascara antiga ia junto e sobrava
        # o retangulo preto ate a proxima mudanca de tamanho.
        if evento.widget is r:
            forma = forma_alvo()
            estado["forma"] = forma
            _aplicar_forma(r, forma[0], forma[1], forma[2])
    r.bind("<Map>", _ao_mapear)
    pos(w0, h0)
    r.update_idletasks()
    _aplicar_forma(r, w0, h0)  # antes de mapear: ponta redonda de verdade
    desenhar()
    r.deiconify()
    animar(); vigiar(); vigiar_copiados()
    # resolucao da TV mudou depois do login: Ilha nasce de novo
    # centrada na tela nova (senao fica fora do centro/da barra)
    try:
        vigiar_resolucao(r, tela_w, tela_h)
    except Exception:
        pass
    r.mainloop()

def main():
    args = sys.argv[1:]
    if not args:
        daemon(); return
    cmd = args[0]
    if cmd == "--demo":
        # Menu Exibir > Ilha Dinâmica da barra chama assim
        # desde sempre, mas o comando não existia: morria
        # rc 1 sem mostrar nada (medido 2026-12-26). Agora
        # expande a Ilha que já está na tela por alguns
        # segundos; se nenhuma estiver rodando, sobe o
        # daemon, que pega o evento recém-gravado.
        try:
            duracao = max(1.0, min(30.0, float(args[1])))
        except Exception:
            duracao = 6.0
        enviar("notificacao", "Ilha Dinâmica",
               "Expande para notificações, música e timer",
               duracao=duracao)
        daemon()
    elif cmd == "--teste":
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            caminho = os.path.join(td, "config.json")
            with open(caminho, "w", encoding="utf-8") as f:
                json.dump({"brilho": 80, "ilha_tamanho": "normal"}, f)
            cfg = _gravar_config("ilha_tamanho", "grande", caminho)
            assert cfg == {"brilho": 80, "ilha_tamanho": "grande"}, cfg
            cfg = _gravar_config("ilha_dinamica", False, caminho)
            assert cfg["brilho"] == 80 and cfg["ilha_dinamica"] is False
        vazio = [i[1] for i in _itens_menu(False, None, None,
                                           None, False)]
        assert "Expandir Ilha" in vazio, vazio
        assert not any("Música" in r or "Timer" in r
                       for r in vazio), vazio
        cheio = _itens_menu(
            True, {"tipo": "musica"},
            {"tipo": "cronometro", "inicio_epoch": time.time(),
             "acum": 5}, {"nome": "Não Perturbe"}, True)
        rotulos = [i[1] for i in cheio]
        for esperado in ("Recolher Ilha", "Mostrar Música",
                         "Mostrar Cronômetro", "Mostrar Foco",
                         "Tirar Música da Ilha",
                         "Ocultar Cronômetro da Ilha",
                         "Tamanho", "Posição",
                         "Desativar Ilha Dinâmica"):
            assert esperado in rotulos, rotulos
        assert cheio[-1][3] is True  # desativar em vermelho
        timer = [i[1] for i in _itens_menu(
            False, None,
            {"tipo": "timer", "fim": time.time() + 300,
             "total": 300}, None, True)]
        assert "Mostrar Timer" in timer and \
            "Ocultar Timer da Ilha" in timer, timer
        assert set(TAMANHOS) == {v for v, _n in ROTULOS_TAMANHO}
        print("ilha --teste ok")
    elif cmd == "notificar":
        enviar("notificacao", args[1] if len(args) > 1 else "Notificação",
               args[2] if len(args) > 2 else "")
    elif cmd == "musica" and len(args) > 1 and \
            args[1] in ("parar", "para", "stop"):
        enviar("musica-parar", "", "", duracao=0)
    elif cmd == "musica":
        enviar("musica", args[1] if len(args) > 1 else "Tocando agora",
               args[2] if len(args) > 2 else "", duracao=10)
    elif cmd == "timer":
        seg = _segundos_de_texto(args[1]) if len(args) > 1 else None
        if seg:
            enviar("timer", "Timer",
                   args[2] if len(args) > 2 else "Timer",
                   duracao=10, fim=time.time() + seg, total=seg)
        else:
            enviar("timer", args[1] if len(args) > 1 else "00:00",
                   args[2] if len(args) > 2 else "Timer",
                   duracao=10)
    elif cmd == "cronometro" and len(args) > 1 and \
            args[1] in ("parar", "para", "stop", "zerar"):
        enviar("cronometro-parar", "", "", duracao=0)
    elif cmd == "cronometro":
        acum = float(args[1]) if len(args) > 1 else 0.0
        enviar("cronometro", "Cronômetro", "Contando",
               duracao=8, inicio_epoch=time.time(), acum=acum,
               voltas=0)
    elif cmd == "airdrop":
        prog = float(args[1]) if len(args) > 1 else 0
        nome = args[2] if len(args) > 2 else "arquivo"
        enviar("airdrop", "AirDrop", nome, progresso=prog,
               duracao=4 if prog >= 100 else 30)
    elif cmd == "muse":
        enviar("muse", "Muse", args[1] if len(args) > 1 else "Pensando…",
               duracao=8)
    elif cmd == "atualizacao":
        enviar("atualizacao", "Atualização",
               args[1] if len(args) > 1 else "Nova versão disponível")
    elif cmd == "foco":
        enviar("foco", args[1] if len(args) > 1 else "Foco",
               args[2] if len(args) > 2 else "Notificações silenciadas",
               duracao=7,
               icone=args[3] if len(args) > 3 else None,
               cor=args[4] if len(args) > 4 else None)
    elif cmd == "bateria":
        pct = max(0, min(100, int(float(
            args[1] if len(args) > 1 else 0))))
        enviar("bateria", "Carregando", str(pct), duracao=7)
    elif cmd in ("volume", "brilho"):
        pct = max(0, min(100, int(float(
            args[1] if len(args) > 1 else 0))))
        enviar(cmd, "Volume" if cmd == "volume" else "Brilho",
               str(pct), duracao=2.5,
               icone="mudo" if cmd == "volume" and pct == 0
               else None)
    elif cmd == "esconder":
        enviar("esconder", "", "", duracao=0)
    else:
        print(__doc__); sys.exit(1)

if __name__ == "__main__":
    main()
