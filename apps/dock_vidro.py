#!/usr/bin/env python3
"""Dock em vidro liquido de verdade, flutuando.

Pedido do Gustavo em 2026-12-17 20:32: "Ponha o efeito na doc e
deixa ela arredondada" — o MESMO vidro liquido do Spotlight
(distorcao forte na borda, reflexo medio, sem costura dura
claro-escuro) tambem na Dock, com respiro das bordas da tela,
estilo macOS/iOS. Em 2026-12-18 03:54 ele pediu "Deixa a Dock
um pouco mais quadrada": o raio dos cantos caiu da pilula
total (metade da altura) pra um arredondado moderado, sem
mexer no vidro, nos icones nem no tamanho. Logo depois, as
03:58, "Deixa 25% maior": a Dock inteira escalou 1.25x
(altura 88->110, icone 54->68, respiros e raio 28->35
proporcionais), mantendo o formato um pouco mais quadrado.
O Plank nao
consegue esse efeito (o tema dele e so um veu translucido, sem
refracao do fundo), entao a Dock agora e esta janela propria:

- captura o fundo real atras dela antes de abrir, desfoca, tinge
  e desloca os pixels perto do aro (refracao forte, normal
  suavizada e fade cosseno: sem linha de costura), reflexo
  medio (faixa diagonal larga e suave + filete claro no aro,
  mais forte em cima) — igual ao Spotlight depois do pedido
  das 20:31 ("Vc tirou muito o reflexo": meio-termo visivel);
- cantos arredondados moderados (RAIO_CANTOS, um pouco mais
  quadrada a pedido dele em 2026-12-18 03:54), flutuando com
  margem embaixo e nas laterais;
- icones originais nitidos desenhados por cima do vidro (nao
  entortam), ampliacao ao passar o mouse, rotulo com o nome,
  clique abre o app (pulinho igual ao Mac), separador antes da
  Lixeira, sem emojis;
- os itens vem da mesma configuracao de antes
  (~/.config/plank/dock1: settings + launchers), entao "por na
  Dock" pela tela inicial continua funcionando; sem essa
  configuracao, usa a lista padrao;
- aberta na tela inicial, esconde quando um app abre e volta
  com o mouse bem embaixo (respeita Ajustes > Tela de Inicio:
  dock_visivel / dock_tela_inicial), recapturando o fundo a cada
  vez que reaparece pra refracao ser do fundo atual.

Uso: dock_vidro.py   (autostart; instancia unica)
"""
import json
import math
import os
import re
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "apps"))
CONFIG = os.path.join(HOME, ".config/computador-retro/config.json")
TRAVA = os.path.join(HOME, ".config/computador-retro/dock-vidro.pid")

# 2026-12-18 03:58 o Gustavo pediu "Deixa 25% maior": tudo
# abaixo e a medida anterior x1.25 (arredondado pro inteiro;
# largura total com 17 itens: 1134 -> 1418, +25%).
ICONE = 68            # tamanho normal do icone (era 54)
ESPACO = 12           # respiro entre icones (era 10)
PAD_X = 25            # respiro nas pontas da pilula (era 20)
ALTURA = 110          # altura da Dock (era 88)
RAIO_CANTOS = 35      # raio dos cantos (era 28, que ja era o
                      # "um pouco mais quadrada" das 03:54 em vez
                      # da pilula total de 44; escalado junto pra
                      # manter o mesmo formato)
MARGEM_BAIXO = 18     # flutuando, sem encostar na borda (era 14)
SEP_EXTRA = 20        # respiro do separador antes da Lixeira

PADRAO = ["arquivos", "biblioteca", "launcher", "notas", "firefox",
          "spotify", "youtube", "gmail", "maps", "chatgpt", "canva",
          "calculadora", "ajustes", "skydive", "muse", "galeria",
          "lixeira"]
NOMES = {"biblioteca": "Biblioteca", "lixeira": "Lixeira"}


def _comando_padrao(chave):
    if chave == "biblioteca":
        return f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" biblioteca'
    if chave == "lixeira":
        return f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" arquivos lixeira'
    try:
        from apps_v9 import APP_BY_KEY
        app = APP_BY_KEY.get(chave)
        if app:
            return app[2]
    except Exception:
        pass
    return None


def _nome_padrao(chave):
    if chave in NOMES:
        return NOMES[chave]
    try:
        from apps_v9 import APP_BY_KEY
        app = APP_BY_KEY.get(chave)
        if app:
            return app[0]
    except Exception:
        pass
    return chave.capitalize()


def _icone_padrao(chave):
    for base in (os.path.join(HOME, ".local/share/icons/liquidglass"
                                     "/apps/128"),
                 os.path.join(PROJ, "assets/icones-originais")):
        caminho = os.path.join(base, chave + ".png")
        if os.path.exists(caminho):
            return caminho
    return None


def ler_itens():
    """Itens da Dock: (nome, caminho_do_icone, comando).

    Le a configuracao que ja existia (plank/dock1) pra nao perder
    o que o Gustavo pos na Dock; se nao houver, lista padrao."""
    base = os.path.join(HOME, ".config/plank/dock1")
    itens = []
    try:
        with open(os.path.join(base, "settings"), encoding="utf-8") as f:
            texto = f.read()
        m = re.search(r"DockItems=\[(.*?)\]", texto, re.S)
        nomes = re.findall(r"'([^']+\.dockitem)'", m.group(1)) if m else []
        for nome in nomes:
            try:
                with open(os.path.join(base, "launchers", nome),
                          encoding="utf-8") as f:
                    lanc = f.read()
            except Exception:
                continue
            m2 = re.search(r"Launcher=file://(.+)", lanc)
            if not m2:
                continue
            desktop = m2.group(1).strip()
            # o .desktop pode apontar pra HOME de outra instalacao;
            # se nao existir aqui, tenta o mesmo nome na HOME atual
            if not os.path.exists(desktop):
                alt = os.path.join(
                    HOME, ".local/share/applications",
                    os.path.basename(desktop))
                desktop = alt if os.path.exists(alt) else desktop
            dados = {}
            try:
                with open(desktop, encoding="utf-8") as f:
                    for linha in f:
                        if "=" in linha:
                            k, _, v = linha.partition("=")
                            dados[k.strip()] = v.strip()
            except Exception:
                continue
            icone = dados.get("Icon", "")
            if icone:
                # icone regenerado na HOME atual vence o caminho
                # gravado no .desktop (instalacao antiga ficava
                # com icone velho, sem o fundinho branco)
                chave = os.path.basename(icone).rsplit(".", 1)[0]
                atual = os.path.join(
                    HOME, ".local/share/icons/liquidglass/apps/128",
                    chave + ".png")
                if os.path.exists(atual):
                    icone = atual
            if icone and not os.path.exists(icone):
                chave = os.path.basename(icone).rsplit(".", 1)[0]
                icone = _icone_padrao(chave) or icone
            if dados.get("Exec"):
                itens.append((dados.get("Name", "?"), icone,
                              dados["Exec"]))
    except Exception:
        itens = []
    # Ajustes > Tela de Inicio > Biblioteca de Apps desligado:
    # o icone sai da Dock (vale tambem pra lista do plank, onde
    # ele se reconhece pelo nome/comando/icone). Religar poe de
    # volta: o vigia percebe a mudanca e reinicia a Dock.
    try:
        from biblioteca_ajustes import ligada as _biblioteca_ligada
        biblioteca = _biblioteca_ligada()
    except Exception:
        biblioteca = True
    if not biblioteca:
        itens = [i for i in itens
                 if i[0].strip().lower() != "biblioteca"
                 and "apps_v9.py\" biblioteca" not in i[2]
                 and "apps_v9.py biblioteca" not in i[2]
                 and os.path.basename(i[1] or "") != "biblioteca.png"]
    if len(itens) >= 4:
        return itens
    return [(_nome_padrao(c), _icone_padrao(c) or "",
             _comando_padrao(c) or "true") for c in PADRAO
            if biblioteca or c != "biblioteca"]


def ler_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


# ---------- vidro liquido (mesma receita do Spotlight) ----------

def _sdf_arredondado(forma, x1, y1, x2, y2, raio):
    import numpy as np
    alt, larg = forma
    yy, xx = np.mgrid[0:alt, 0:larg].astype("float32")
    cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    hx, hy = (x2 - x1) / 2.0 - raio, (y2 - y1) / 2.0 - raio
    qx = np.abs(xx - cx) - hx
    qy = np.abs(yy - cy) - hy
    fora = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2)
    dentro = np.minimum(np.maximum(qx, qy), 0)
    dist = -(fora + dentro - raio)  # positiva dentro
    gy, gx = np.gradient(dist)
    norma = np.sqrt(gx * gx + gy * gy) + 1e-6
    return dist, -gx / norma, -gy / norma  # normal pra fora


def _suavizar_campo(a, raio, passes=2):
    """Box blur separavel: normal girando devagar nos cantos e
    cancelando no eixo central (sem costura claro-escuro)."""
    import numpy as np
    for _ in range(passes):
        for eixo in (1, 0):
            pad = [(0, 0), (0, 0)]
            pad[eixo] = (raio, raio)
            q = np.pad(a, pad, mode="reflect")
            c = np.cumsum(q, axis=eixo, dtype="float32")
            c = np.pad(c, [(1, 0) if i == eixo else (0, 0)
                           for i in range(2)], mode="constant")
            n = 2 * raio + 1
            hi = [slice(None)] * 2
            lo = [slice(None)] * 2
            hi[eixo] = slice(n, None)
            lo[eixo] = slice(None, -n)
            a = (c[tuple(hi)] - c[tuple(lo)]) / n
    return a


def gerar_vidro(fundo, largura, altura):
    """Imagem da pilula sobre o fundo real capturado (com margem
    ao redor pra refracao buscar pixel de fora da Dock).

    fundo: imagem (largura+2*M) x (altura+2*M), Dock no centro.
    Distorcao forte no aro caindo em fade cosseno, reflexo medio
    (faixa diagonal larga/suave + filete do aro), sem costura."""
    import numpy as np
    from PIL import Image, ImageEnhance, ImageFilter
    M = (fundo.width - largura) // 2
    borrado = fundo.filter(ImageFilter.GaussianBlur(14))
    borrado = ImageEnhance.Color(borrado).enhance(1.35)
    borrado = ImageEnhance.Brightness(borrado).enhance(1.07)
    base = np.asarray(borrado).astype("float32")
    fonte_img = fundo.filter(ImageFilter.GaussianBlur(10))
    fonte_img = ImageEnhance.Color(fonte_img).enhance(1.45)
    fonte_img = ImageEnhance.Brightness(fonte_img).enhance(1.09)
    fonte = np.asarray(fonte_img).astype("float32")
    alt, larg = fonte.shape[:2]
    yy, xx = np.mgrid[0:alt, 0:larg].astype("float32")
    dist, nx, ny = _sdf_arredondado(
        (alt, larg), M, M, M + largura - 1, M + altura - 1,
        RAIO_CANTOS)
    dentro = dist >= 0
    nx_s = _suavizar_campo(nx, 14)
    ny_s = _suavizar_campo(ny, 14)
    # distorcao forte na borda, igual ao Spotlight (16x): o fundo
    # entorta bem no aro e o deslocamento some pra dentro
    desloc = 120.0 * np.exp(-np.maximum(dist, 0) / 19.0)
    sx = np.clip(xx + nx_s * desloc, 0, larg - 1).astype(int)
    sy = np.clip(yy + ny_s * desloc, 0, alt - 1).astype(int)
    refratado = fonte[sy, sx]
    tinta = np.array((196, 214, 234), dtype="float32")
    forca = 0.36
    ting_refr = refratado * (1 - forca) + tinta * forca
    ting_base = base * (1 - forca) + tinta * forca
    t = np.clip(np.maximum(dist, 0) / 52.0, 0, 1)
    alfa = (0.5 + 0.5 * np.cos(np.pi * t))[..., None]
    tingido = ting_base * (1 - alfa) + ting_refr * alfa
    # reflexo MEDIO (20:31: tirar o reflexo foi demais): faixa
    # diagonal larga e suave, gradiente continuo sem linha dura
    faixa = np.exp(-(((xx - M - 0.30 * largura) +
                      (yy - M) * 0.85) / 260.0) ** 2)
    tingido += (faixa * 30.0)[..., None]
    # filete claro do aro, mais forte em cima (reflexo medio;
    # 2026-12-25 polimento: a faixa de cima estourava branca e
    # reta na foto, baixou um pouco sem tirar o vidro)
    aro = np.exp(-np.maximum(dist, 0) / 5.0)
    cima = np.clip(-ny_s, 0, 1)
    tingido += (aro * (26 + 44 * cima))[..., None]
    # fio de contorno de 1 px na borda exata: claro em cima,
    # escuro embaixo/lados — define a pilula sobre fundo claro
    # sem sombra-laje (sem compositor alpha vira bloco, licao
    # dos menus/janelas)
    fio = np.exp(-np.maximum(dist, 0) / 1.1)
    tingido += (fio * (30 * cima - 22 * (1 - cima)))[..., None]
    # sombra interna bem leve embaixo: espessura do vidro sem
    # pesar (2026-12-17 22:53 "Deixa menos sombra", mesma
    # delicadeza das capsulas do Notas)
    baixo = np.clip(ny_s, 0, 1)
    tingido -= (np.exp(-np.maximum(dist, 0) / 9.0) *
                baixo * 10.0)[..., None]
    # fio de luz no topo do vidro (2026-12-26, pedido do Gustavo
    # "vai trabalhando o visual da Dock"): linha clara fina logo
    # abaixo do aro superior, caindo em gradiente — espessura de
    # vidro igual a Ilha, sem gloss velho nem faixa dura
    fio_topo = np.exp(-((np.maximum(dist, 0) - 3.0) / 2.2) ** 2)
    tingido += (fio_topo * cima * 34.0)[..., None]
    saida = np.asarray(fundo).astype("float32").copy()
    saida[dentro] = tingido[dentro]
    imagem = Image.fromarray(np.clip(saida, 0, 255).astype("uint8"))
    return imagem.crop((M, M, M + largura, M + altura))


def forma_arredondada(janela, largura, altura, raio):
    """Recorta a janela (XShape) num retangulo bem arredondado."""
    try:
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
        xext.XShapeCombineMask.argtypes = [VP, UL, IN, IN, IN, UL, IN]
        x11.XFreePixmap.argtypes = [VP, UL]
        x11.XFreeGC.argtypes = [VP, VP]
        x11.XFlush.argtypes = [VP]
        x11.XCloseDisplay.argtypes = [VP]
        disp = x11.XOpenDisplay(None)
        if not disp:
            return
        janela.update_idletasks()
        win = janela.winfo_id()
        raiz = x11.XRootWindow(disp, x11.XDefaultScreen(disp))
        pix = x11.XCreatePixmap(disp, raiz, largura, altura, 1)
        gc = x11.XCreateGC(disp, pix, 0, None)
        x11.XSetForeground(disp, gc, 0)
        x11.XFillRectangle(disp, pix, gc, 0, 0, largura, altura)
        x11.XSetForeground(disp, gc, 1)
        raio = max(0, min(raio, largura // 2, altura // 2))
        x11.XFillRectangle(disp, pix, gc, raio, 0,
                           largura - 2 * raio, altura)
        x11.XFillRectangle(disp, pix, gc, 0, raio,
                           largura, altura - 2 * raio)
        for cx, cy in ((0, 0), (largura - 2 * raio, 0),
                       (0, altura - 2 * raio),
                       (largura - 2 * raio, altura - 2 * raio)):
            x11.XFillArc(disp, pix, gc, cx, cy, 2 * raio, 2 * raio,
                         0, 360 * 64)
        xext.XShapeCombineMask(disp, win, 0, 0, 0, pix, 0)
        x11.XFreePixmap(disp, pix)
        x11.XFreeGC(disp, gc)
        x11.XFlush(disp)
        x11.XCloseDisplay(disp)
    except Exception:
        pass


def instancia_unica():
    try:
        with open(TRAVA, encoding="utf-8") as f:
            pid = int(f.read().strip())
        os.kill(pid, 0)
        # pid velho reusado por outro programa nao pode barrar a
        # Dock pra sempre (visto 2026-12-25: trava copiada com pid
        # vivo de outra coisa e a Dock nem abria): so barra se o
        # processo for outra Dock de verdade
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                if b"dock_vidro.py" in f.read():
                    return False
        except Exception:
            return False
    except Exception:
        pass
    try:
        os.makedirs(os.path.dirname(TRAVA), exist_ok=True)
        with open(TRAVA, "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
    except Exception:
        pass
    return True


def main():
    if not instancia_unica():
        return
    import tkinter as tk
    from PIL import Image, ImageTk

    itens = ler_itens()
    n = len(itens)
    # separador antes da Lixeira (ultimo item, igual ao Mac)
    tem_sep = bool(itens) and itens[-1][0].lower().startswith("lixeira")
    largura = (PAD_X * 2 + n * ICONE + (n - 1) * ESPACO +
               (SEP_EXTRA if tem_sep else 0))

    r = tk.Tk()
    r.withdraw()
    r.title("Dock")
    try:
        r.attributes("-type", "dock")
    except Exception:
        r.overrideredirect(True)
    r.attributes("-topmost", True)
    tela_w, tela_h = r.winfo_screenwidth(), r.winfo_screenheight()
    if largura > tela_w - 24:  # tela estreita: icones menores
        fator = (tela_w - 24) / largura
        largura = int(largura * fator)
    x0 = (tela_w - largura) // 2
    y0 = tela_h - ALTURA - MARGEM_BAIXO
    r.geometry(f"{largura}x{ALTURA}+{x0}+{y0}")
    r.configure(bg="#9db4c8", highlightthickness=0)

    tela = tk.Canvas(r, width=largura, height=ALTURA, bg="#9db4c8",
                     highlightthickness=0, bd=0)
    tela.pack(fill="both", expand=True)

    # centros dos icones (com o respiro do separador)
    centros = []
    cx = PAD_X + ICONE / 2
    for i in range(n):
        if tem_sep and i == n - 1:
            cx += SEP_EXTRA
        centros.append(cx)
        cx += ICONE + ESPACO
    if centros and largura != PAD_X * 2 + n * ICONE + \
            (n - 1) * ESPACO + (SEP_EXTRA if tem_sep else 0):
        escala = largura / (PAD_X * 2 + n * ICONE + (n - 1) * ESPACO +
                            (SEP_EXTRA if tem_sep else 0))
        centros = [c * escala for c in centros]

    def _com_fundinho(img):
        """Fundinho branco igual ao do iPad (2026-12-24) pra icone
        que ainda nao tem (personalizado do Launcher, .desktop
        antigo): squircle branco atras, glifo em 80%. Quem ja foi
        gerado com fundinho (diagonais brancas opacas) passa reto,
        sem encolher duas vezes."""
        from PIL import ImageDraw
        w, h = img.size
        pontos = [(int(w * .10), int(h * .10)),
                   (int(w * .90), int(h * .10)),
                   (int(w * .10), int(h * .90)),
                   (int(w * .90), int(h * .90))]
        if all(img.getpixel(pt)[3] > 240 and
               min(img.getpixel(pt)[:3]) > 245 for pt in pontos):
            return img
        caixa = img.getchannel("A").getbbox()
        glifo = img.crop(caixa) if caixa else img
        lado = max(w, h)
        dentro = int(lado * 0.80)
        escala = min(dentro / glifo.width, dentro / glifo.height)
        glifo = glifo.resize(
            (max(1, round(glifo.width * escala)),
             max(1, round(glifo.height * escala))), Image.LANCZOS)
        tile = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        margem = int(lado * 0.02)
        ImageDraw.Draw(tile).rounded_rectangle(
            [margem, margem, lado - margem - 1, lado - margem - 1],
            radius=int(lado * 0.235), fill=(255, 255, 255, 255),
            outline=(205, 212, 224, 255),
            width=max(1, lado // 170))
        tile.alpha_composite(glifo, ((lado - glifo.width) // 2,
                                     (lado - glifo.height) // 2))
        return tile

    icones_img = []
    for _nome, caminho, _cmd in itens:
        try:
            icones_img.append(_com_fundinho(
                Image.open(caminho).convert("RGBA")))
        except Exception:
            icones_img.append(None)
    _cache = {}

    def _icone_reserva(i, tamanho):
        """Icone faltando: fundinho branco com desenho generico
        (cesto pra Lixeira, janelinha pros outros) — nunca a
        inicial do nome, que ele proibiu nos menus (2026-12-25
        polimento; antes caia num circulo com a primeira letra)."""
        from PIL import ImageDraw, ImageFilter
        s = tamanho * 3
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        m = int(s * 0.02)
        d.rounded_rectangle([m, m, s - m - 1, s - m - 1],
                            radius=int(s * 0.235),
                            fill=(255, 255, 255, 255),
                            outline=(205, 212, 224, 255),
                            width=max(1, s // 170))
        cinza = (142, 142, 147, 255)
        w = max(2, int(s * 0.045))
        if itens[i][0].strip().lower().startswith("lixeira"):
            d.line([(s * .34, s * .38), (s * .38, s * .74),
                    (s * .62, s * .74), (s * .66, s * .38)],
                   fill=cinza, width=w, joint="curve")
            d.line([(s * .28, s * .34), (s * .72, s * .34)],
                   fill=cinza, width=w)
            d.line([(s * .44, s * .34), (s * .44, s * .28),
                    (s * .56, s * .28), (s * .56, s * .34)],
                   fill=cinza, width=w, joint="curve")
            for x in (.44, .56):
                d.line([(s * x, s * .46), (s * x, s * .66)],
                       fill=cinza, width=w)
        else:
            d.rounded_rectangle([s * .30, s * .32, s * .70, s * .68],
                                radius=int(s * 0.07),
                                outline=cinza, width=w)
            d.line([(s * .30, s * .44), (s * .70, s * .44)],
                   fill=cinza, width=w)
            d.ellipse([s * .355, s * .365, s * .395, s * .405],
                      fill=cinza)
        return img.resize((tamanho, tamanho), Image.LANCZOS)

    def icone_ph(i, tamanho):
        # tamanho par: menos tamanhos no cache ao passar o mouse
        tamanho = max(2, tamanho // 2 * 2)
        chave = (i, tamanho)
        if chave not in _cache:
            from PIL import ImageDraw, ImageFilter
            img = icones_img[i]
            if img is None:
                img = _icone_reserva(i, tamanho)
            else:
                # proporcao original: icone nao-quadrado nao
                # estica pra quadrado (antes resize forcava)
                escala = min(tamanho / img.width,
                             tamanho / img.height)
                img = img.resize(
                    (max(1, round(img.width * escala)),
                     max(1, round(img.height * escala))),
                    Image.LANCZOS)
            # sombra suave embaixo do icone, dentro da propria
            # imagem (canvas nao tem alpha): levanta o icone do
            # vidro igual ao Mac, sem laje
            folga = 6
            tela_img = Image.new(
                "RGBA", (img.width + folga * 2,
                         img.height + folga * 2), (0, 0, 0, 0))
            sombra = Image.new("RGBA", tela_img.size, (0, 0, 0, 0))
            ImageDraw.Draw(sombra).rounded_rectangle(
                [folga + 2, folga + 4, folga + img.width - 2,
                 folga + img.height + 2],
                radius=int(tamanho * 0.235), fill=(10, 20, 35, 110))
            tela_img.alpha_composite(
                sombra.filter(ImageFilter.GaussianBlur(3)))
            tela_img.alpha_composite(img, (folga, folga))
            _cache[chave] = ImageTk.PhotoImage(tela_img)
        return _cache[chave]

    estado = {"visivel": False, "mouse_x": None, "pulando": None,
              "vidro": None, "assinatura": None, "abertos": set()}
    try:
        from biblioteca_ajustes import ligada as _bib_ligada
        estado["biblioteca"] = _bib_ligada()
    except Exception:
        estado["biblioteca"] = True

    def capturar_fundo():
        M = 170
        caixa = (max(0, x0 - M), max(0, y0 - M),
                 min(tela_w, x0 + largura + M),
                 min(tela_h, y0 + ALTURA + M))
        fundo = None
        try:
            from PIL import ImageGrab
            fundo = ImageGrab.grab(bbox=caixa).convert("RGB")
        except Exception:
            try:
                import tempfile
                with tempfile.NamedTemporaryFile(suffix=".png") as tmp:
                    subprocess.run(["scrot", "-z", "-o", tmp.name],
                                   check=True, timeout=5)
                    fundo = Image.open(tmp.name).convert(
                        "RGB").crop(caixa)
            except Exception:
                fundo = None
        if fundo is None:
            papel = os.path.join(PROJ, "assets",
                                 "papel-de-parede-aurora.jpg")
            fundo = Image.open(papel).convert("RGB").resize(
                (tela_w, tela_h)).crop(caixa)
        # completa as margens que faltarem (borda da tela) espelhando
        esperado = (largura + 2 * M, ALTURA + 2 * M)
        if fundo.size != esperado:
            from PIL import ImageOps
            falta_x = esperado[0] - fundo.width
            falta_y = esperado[1] - fundo.height
            esq = M - (x0 - caixa[0])
            topo = M - (y0 - caixa[1])
            fundo = ImageOps.expand(
                fundo, border=(esq, topo, falta_x - esq,
                               falta_y - topo))
            # expand preenche com preto; espelha de verdade:
            arr = fundo
            if esq > 0:
                arr.paste(fundo.crop((esq, 0, 2 * esq, fundo.height))
                          .transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
            if falta_x - esq > 0:
                d = falta_x - esq
                arr.paste(fundo.crop((fundo.width - 2 * d, 0,
                                      fundo.width - d, fundo.height))
                          .transpose(Image.FLIP_LEFT_RIGHT),
                          (fundo.width - d, 0))
            if topo > 0:
                arr.paste(fundo.crop((0, topo, fundo.width, 2 * topo))
                          .transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
            if falta_y - topo > 0:
                d = falta_y - topo
                arr.paste(fundo.crop((0, fundo.height - 2 * d,
                                      fundo.width,
                                      fundo.height - d))
                          .transpose(Image.FLIP_TOP_BOTTOM),
                          (0, fundo.height - d))
            fundo = arr
        return fundo

    def desenhar():
        tela.delete("all")
        if estado["vidro"] is not None:
            tela.create_image(0, 0, image=estado["vidro"], anchor="nw")
        if tem_sep and n >= 2:
            # separador na altura dos icones, pontas redondas,
            # claro com fio escuro atras (antes: duas linhas
            # duras de ponta a ponta, mais altas que os icones)
            sx = (centros[-2] + centros[-1]) / 2
            tela.create_line(sx, 27, sx, ALTURA - 27,
                             fill="#54687c", width=2,
                             capstyle="round")
            tela.create_line(sx - 1, 26, sx - 1, ALTURA - 28,
                             fill="#e8f1f9", width=2,
                             capstyle="round")
        mx = estado["mouse_x"]
        for i in range(n):
            tamanho = ICONE
            if mx is not None:
                d = (mx - centros[i]) / 98.0
                # teto 90: com 0.42 o icone ia a 97 ancorado na
                # base e o topo cortava reto na borda da Dock
                # (foto 2026-12-25); 0.32 amplia igual sem cortar
                tamanho = int(ICONE * (1 + 0.32 * math.exp(-d * d)))
            pulo = 0
            if estado["pulando"] is not None and \
                    estado["pulando"][0] == i:
                fase = (time.time() - estado["pulando"][1]) / 0.55
                if fase >= 1:
                    estado["pulando"] = None
                else:
                    pulo = int(25 * abs(math.sin(fase * math.pi * 2)) *
                               (1 - fase))
            ph = icone_ph(i, tamanho)
            # centro vertical fixo no meio da Dock (respiro 21 em
            # cima e embaixo no tamanho normal; antes 23/19) e a
            # ampliacao cresce pros dois lados sem sair da pilula
            tela.create_image(centros[i], ALTURA / 2 - pulo,
                              image=ph, anchor="center")
            if i in estado["abertos"]:
                # pontinho de app aberto embaixo do icone, igual
                # ao Mac (2026-12-26): antes a Calculadora aberta
                # na foto nao tinha sinal nenhum na Dock. Branco
                # com fio escuro atras pra ler sobre vidro claro
                # e escuro; nao amplia nem pula junto do icone
                dy = ALTURA - 9
                tela.create_oval(centros[i] - 4, dy - 4,
                                 centros[i] + 4, dy + 4,
                                 fill="#3a4a5c", outline="")
                tela.create_oval(centros[i] - 3, dy - 4,
                                 centros[i] + 3, dy + 2,
                                 fill="#ffffff", outline="")

    # rotulo com o nome, pilulazinha de vidro acima do icone
    rotulo = tk.Toplevel(r)
    rotulo.withdraw()
    rotulo.overrideredirect(True)
    rotulo.attributes("-topmost", True)
    rotulo.configure(bg="#2c3644", highlightthickness=0)
    rot_canvas = tk.Canvas(rotulo, bg="#2c3644", highlightthickness=0,
                           bd=0)
    rot_canvas.pack(fill="both", expand=True)

    _rotulo_cache = {}

    def _fundo_rotulo(w, h):
        """Pilula de vidro fosco escuro do rotulo, PIL 3x com
        cache (antes: retangulo solido quadrado com um risquinho
        claro solto no topo, foto 2026-12-25). Liquid Glass so
        neste controle, sem voltar pro sistema todo."""
        if (w, h) not in _rotulo_cache:
            from PIL import ImageDraw
            s = 3
            img = Image.new("RGB", (w * s, h * s), (44, 54, 68))
            d = ImageDraw.Draw(img)
            for y in range(h * s):
                t = y / max(1, h * s - 1)
                d.line([(0, y), (w * s, y)], fill=(
                    int(66 - 22 * t), int(78 - 24 * t),
                    int(94 - 26 * t)))
            d.rounded_rectangle(
                [s, s, w * s - s - 1, h * s - s - 1],
                radius=12 * s, outline=(150, 165, 182), width=s)
            _rotulo_cache[(w, h)] = ImageTk.PhotoImage(
                img.resize((w, h), Image.LANCZOS))
        return _rotulo_cache[(w, h)]

    def mostrar_rotulo(i):
        if estado.get("rotulo_i") == i:
            return  # ja esta esse: nao redesenha a cada pixel
        estado["rotulo_i"] = i
        nome = itens[i][0]
        from tkinter import font as tkfont
        f = tkfont.Font(root=r, family="Noto Sans", size=15)
        w = f.measure(nome) + 28  # respiro igual dos dois lados
        h = 36
        rx = int(x0 + centros[i] - w / 2)
        rx = max(8, min(rx, tela_w - w - 8))
        ry = y0 - h - 12
        rotulo.geometry(f"{w}x{h}+{rx}+{ry}")
        rot_canvas.configure(width=w, height=h)
        rot_canvas.delete("all")
        rot_canvas.create_image(0, 0, image=_fundo_rotulo(w, h),
                                anchor="nw")
        rot_canvas.create_text(w / 2, h / 2, text=nome,
                               font=("Noto Sans", 15), fill="#ffffff")
        # recorte ainda escondida (depois de mapear nao pegava e
        # o canto ficava quadrado por fora da pilula, mesma licao
        # das janelas) e de novo apos mostrar, por seguranca
        forma_arredondada(rotulo, w, h, 12)
        rotulo.deiconify()
        rotulo.lift()
        forma_arredondada(rotulo, w, h, 12)

    def esconder_rotulo():
        estado["rotulo_i"] = None
        rotulo.withdraw()

    def mostrar():
        if estado["visivel"]:
            return
        # captura o fundo SEM a Dock (ela esta escondida) e gera o
        # vidro com a refracao desse fundo, igual ao Spotlight
        try:
            fundo = capturar_fundo()
            estado["vidro"] = ImageTk.PhotoImage(
                gerar_vidro(fundo, largura, ALTURA))
        except Exception:
            estado["vidro"] = None
        desenhar()
        r.deiconify()
        r.lift()
        forma_arredondada(r, largura, ALTURA, RAIO_CANTOS)
        estado["visivel"] = True

    def esconder():
        if not estado["visivel"]:
            return
        esconder_rotulo()
        estado["mouse_x"] = None
        r.withdraw()
        estado["visivel"] = False

    def ao_mover(e):
        # quantiza em 4 px: redesenhar a Dock inteira a cada
        # pixel do mouse pesava no Core 2 Duo/UTM SE sem mudar
        # nada visivel (tamanhos ja sao pares)
        qx = round(e.x / 4) * 4
        if qx != estado["mouse_x"]:
            estado["mouse_x"] = qx
            desenhar()
        perto = min(range(n), key=lambda i: abs(centros[i] - e.x))
        if abs(centros[perto] - e.x) <= ICONE * 0.72:
            mostrar_rotulo(perto)
        else:
            esconder_rotulo()

    def ao_sair(_e):
        estado["mouse_x"] = None
        esconder_rotulo()
        desenhar()

    def ao_clicar(e):
        perto = min(range(n), key=lambda i: abs(centros[i] - e.x))
        if abs(centros[perto] - e.x) > ICONE * 0.78:
            return
        estado["pulando"] = (perto, time.time())
        desenhar()
        if not estado.get("pulo_id"):
            estado["pulo_id"] = r.after(40, animar_pulo)
        subprocess.Popen(itens[perto][2], shell=True,
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,
                         start_new_session=True)

    tela.bind("<Motion>", ao_mover)
    tela.bind("<Leave>", ao_sair)
    tela.bind("<Button-1>", ao_clicar)

    def animar_pulo():
        # So agenda enquanto o icone pula (2026-12-24, medido):
        # antes acordava 25x/s pra sempre conferindo um None,
        # ~0,8% de um nucleo parado nesta maquina rapida. O
        # clique liga de novo; quando o pulo acaba, para.
        estado["pulo_id"] = None
        if estado["pulando"] is not None:
            desenhar()
            if estado["pulando"] is not None:
                estado["pulo_id"] = r.after(40, animar_pulo)

    def _indices_abertos(apps):
        """Quais itens da Dock tem janela aberta (pontinho).
        Casamento conservador, pra nao acender pontinho errado:
        nome do item igual/comecando o titulo da janela, ou a
        chave do icone igual a classe da janela (Firefox etc.)."""
        import unicodedata

        def norm(s):
            s = unicodedata.normalize("NFKD", (s or "").lower())
            return "".join(c for c in s
                           if not unicodedata.combining(c)).strip()

        abertos = set()
        for janela in apps or []:
            titulo = norm(janela.get("titulo"))
            classe = norm(janela.get("classe"))
            for i, (nome, icone, _cmd) in enumerate(itens):
                chave = norm(os.path.basename(icone or "")
                             .rsplit(".", 1)[0])
                if (titulo and (titulo == norm(nome) or
                                titulo.startswith(norm(nome) + " "))) \
                        or (chave and classe == chave):
                    abertos.add(i)
        return abertos

    def vigiar():
        """Aberta na tela inicial; com app aberto esconde e volta
        com o mouse bem embaixo. Respeita os Ajustes."""
        try:
            cfg = ler_config()
            # interruptor da Biblioteca mudou: reinicia a Dock pra
            # o icone sair/voltar na hora (a lista de itens e
            # montada uma vez, na abertura). A trava de instancia
            # unica ja e nossa, entao o processo novo assume.
            if (cfg.get("biblioteca_apps", True) is not False) != \
                    estado.get("biblioteca", True):
                try:
                    os.remove(TRAVA)
                except Exception:
                    pass
                os.execv(sys.executable,
                         [sys.executable, os.path.abspath(__file__)])
            if not cfg.get("dock_visivel", True):
                esconder()
            else:
                try:
                    _mx, my = r.winfo_pointerxy()
                except Exception:
                    my = -1
                mouse_embaixo = my >= tela_h - 4
                sobre_dock = estado["mouse_x"] is not None
                try:
                    from dock_vigia import janelas_de_app
                    apps = janelas_de_app()
                except Exception:
                    apps = []
                # pontinho de app aberto: redesenha so se mudou
                abertos = _indices_abertos(apps)
                if abertos != estado["abertos"]:
                    estado["abertos"] = abertos
                    if estado["visivel"]:
                        desenhar()
                if not cfg.get("dock_tela_inicial", True):
                    if mouse_embaixo or sobre_dock:
                        mostrar()
                    else:
                        esconder()
                else:
                    if not apps or mouse_embaixo or sobre_dock:
                        mostrar()
                    else:
                        esconder()
        except Exception:
            pass
        r.after(700, vigiar)

    r.after(250, mostrar)
    r.after(900, vigiar)
    r.mainloop()


if __name__ == "__main__":
    main()
