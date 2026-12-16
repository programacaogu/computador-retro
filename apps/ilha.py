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
  ilha.py timer "05:00" "Timer"
  ilha.py airdrop 45 "foto.jpg"   # progresso 0-100
  ilha.py muse "Pensando..."
  ilha.py esconder
"""
import json, os, sys, time

HOME = os.path.expanduser("~")
CONF = os.path.join(HOME, ".config/computador-retro/config.json")
EVENTO = os.path.join(HOME, ".local/share/computador-retro/ilha-evento.json")

def ler_config():
    try:
        with open(CONF, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def enviar(tipo, titulo, texto="", progresso=None, duracao=6):
    os.makedirs(os.path.dirname(EVENTO), exist_ok=True)
    dados = {"tipo": tipo, "titulo": titulo, "texto": texto,
             "progresso": progresso, "duracao": duracao, "ts": time.time()}
    tmp = EVENTO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False)
    os.replace(tmp, EVENTO)
    return dados

ICONES = {"notificacao": ("●", "#0a84ff"), "musica": ("♪", "#fa2d55"),
          "timer": ("◷", "#ff9f0a"), "airdrop": ("◎", "#0a84ff"),
          "muse": ("✦", "#bf5af2"), "atualizacao": ("↓", "#30d158"),
          "bateria": ("▭", "#30d158")}


def _aplicar_forma(janela, w, h):
    """Recorta a janela em pilula de verdade (XShape), sem cantos
    quadrados pretos. Se nao der, a pilula desenhada continua."""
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
        x11.XSetForeground(disp, gc, 0)
        x11.XFillRectangle(disp, pix, gc, 0, 0, w, h)
        x11.XSetForeground(disp, gc, 1)
        # pilula de verdade: miolo + dois circulos nas pontas
        # (raio = metade da altura, ponta em semicirculo)
        x11.XFillRectangle(disp, pix, gc, h // 2, 0, max(1, w - h), h)
        x11.XFillArc(disp, pix, gc, 0, 0, h, h, 0, 360 * 64)
        x11.XFillArc(disp, pix, gc, w - h, 0, h, h, 0, 360 * 64)
        xext.XShapeCombineMask(disp, win, 0, 0, 0, pix, 0)
        x11.XFreePixmap(disp, pix)
        x11.XFreeGC(disp, gc)
        x11.XFlush(disp)
        x11.XCloseDisplay(disp)
    except Exception:
        pass

def daemon():  # evento velho (>60s) e ignorado ao ligar
    import tkinter as tk
    cfg = ler_config()
    if cfg.get("ilha_dinamica", True) is False:
        return  # desativada nos Ajustes
    # v10.6: menor, apenas preta e bem redondinha (mais alta em
    # relacao a largura, pontas em semicirculo). Sem lente/camera.
    tamanhos = {"pequena": (82, 27, 310, 76), "normal": (94, 30, 340, 82),
                "grande": (110, 34, 390, 92)}
    w0, h0, w1, h1 = tamanhos.get(cfg.get("ilha_tamanho", "normal"),
                                   tamanhos["normal"])
    posicao = cfg.get("ilha_posicao", "topo")
    r = tk.Tk(); r.withdraw(); r.title("Ilha Dinâmica")
    # overrideredirect + topmost: fica ACIMA da barra de menus
    # (tipo "splash" o xfwm punha a ilha atras da barra)
    r.overrideredirect(True)
    r.attributes("-topmost", True)
    tela_w, tela_h = r.winfo_screenwidth(), r.winfo_screenheight()
    inicio = time.time()
    estado = {"w": w0, "h": h0, "alvo_w": w0, "alvo_h": h0,
              "evento": None, "ate": 0, "ultimo_ts": inicio - 5, "expandido": False}
    canvas = tk.Canvas(r, bg="black", highlightthickness=0, bd=0)
    canvas.pack(fill="both", expand=True)

    def pos(w, h):
        x = (tela_w - w) // 2
        # No topo, onde antes ficava a faixa branca (barra de menus
        # antiga): a ilha ocupa esse lugar, centrada.
        y = 5 if posicao == "topo" else tela_h - h - 86
        r.geometry(f"{w}x{h}+{x}+{y}")

    def desenhar():
        from liquid import _rr
        w, h = int(estado["w"]), int(estado["h"])
        canvas.delete("all")
        _rr(canvas, 0, 0, w, h, h // 2, fill="black", outline="black")
        ev = estado["evento"]
        if not estado["expandido"] or not ev:
            # Fechada: apenas a pilula preta. Sem camera, sem relogio.
            return
        icone, cor = ICONES.get(ev.get("tipo", "notificacao"),
                                ICONES["notificacao"])
        canvas.create_oval(16, h // 2 - 22, 60, h // 2 + 22, fill=cor,
                           outline="")
        canvas.create_text(38, h // 2, text=icone, fill="white",
                           font=("Noto Sans", 17, "bold"))
        titulo = str(ev.get("titulo", ""))
        if ev.get("tipo") == "timer":
            titulo = "Timer"  # sem digitos de relogio na ilha (v10.2)
            ev = dict(ev, texto="Contagem em andamento")
        canvas.create_text(74, h // 2 - 13, text=titulo[:38],
                           fill="white", font=("Noto Sans", 14, "bold"),
                           anchor="w")
        canvas.create_text(74, h // 2 + 13, text=str(ev.get("texto", ""))[:46],
                           fill="#aeaeb2", font=("Noto Sans", 11), anchor="w")
        if ev.get("tipo") == "musica":
            import math as _m
            for i in range(5):
                alt = 6 + 10 * abs(_m.sin(time.time() * 3 + i))
                x = w - 66 + i * 8
                canvas.create_line(x, h//2 - alt/2, x, h//2 + alt/2,
                                   fill="#fa2d55", width=3,
                                   capstyle="round")
        prog = ev.get("progresso")
        if prog is not None:
            prog = max(0, min(100, float(prog)))
            _rr(canvas, 74, h - 18, w - 24, h - 11, 3, fill="#3a3a3c",
                outline="")
            if prog > 0:
                _rr(canvas, 74, h - 18, 74 + (w - 98) * prog / 100, h - 11, 3,
                    fill=cor, outline="")
            canvas.create_text(w - 24, h // 2 - 13, text=f"{int(prog)}%",
                               fill="white", font=("Noto Sans", 13, "bold"),
                               anchor="e")

    def animar():
        # desliza suave ate o tamanho alvo (ease-out)
        for chave, alvo in (("w", estado["alvo_w"]), ("h", estado["alvo_h"])):
            estado[chave] += (alvo - estado[chave]) * 0.22
            if abs(alvo - estado[chave]) < 1:
                estado[chave] = alvo
        pos(int(estado["w"]), int(estado["h"]))
        if abs(estado.get("forma_w", 0) - estado["w"]) > 1 or \
                abs(estado.get("forma_h", 0) - estado["h"]) > 1:
            estado["forma_w"], estado["forma_h"] = estado["w"], estado["h"]
            _aplicar_forma(r, int(estado["w"]), int(estado["h"]))
        desenhar()
        r.after(16, animar)

    def vigiar():
        try:
            r.lift()  # acima da barra de menus, mesmo fechada
        except Exception:
            pass
        cfg2 = ler_config()
        if cfg2.get("ilha_dinamica", True) is False:
            r.destroy(); return
        try:
            with open(EVENTO, encoding="utf-8") as f:
                ev = json.load(f)
        except Exception:
            ev = None
        agora = time.time()
        if ev and ev.get("ts", 0) > estado["ultimo_ts"]:
            estado["ultimo_ts"] = ev["ts"]
            if ev.get("tipo") == "esconder":
                estado["expandido"] = False
                estado["alvo_w"], estado["alvo_h"] = w0, h0
            else:
                estado["evento"] = ev
                estado["expandido"] = True
                estado["alvo_w"], estado["alvo_h"] = w1, h1
                estado["ate"] = agora + float(ev.get("duracao", 6))
        if estado["expandido"] and agora > estado["ate"]:
            estado["expandido"] = False
            estado["alvo_w"], estado["alvo_h"] = w0, h0
        r.after(200, vigiar)

    def clicar(_e=None):
        if estado["expandido"]:
            estado["expandido"] = False
            estado["alvo_w"], estado["alvo_h"] = w0, h0
        elif estado["evento"]:
            estado["expandido"] = True
            estado["alvo_w"], estado["alvo_h"] = w1, h1
            estado["ate"] = time.time() + 6
    canvas.bind("<Button-1>", clicar)
    pos(w0, h0)
    r.update_idletasks()
    _aplicar_forma(r, w0, h0)  # antes de mapear: ponta redonda de verdade
    desenhar()
    r.deiconify()
    animar(); vigiar()
    r.mainloop()

def main():
    args = sys.argv[1:]
    if not args:
        daemon(); return
    cmd = args[0]
    if cmd == "notificar":
        enviar("notificacao", args[1] if len(args) > 1 else "Notificação",
               args[2] if len(args) > 2 else "")
    elif cmd == "musica":
        enviar("musica", args[1] if len(args) > 1 else "Tocando agora",
               args[2] if len(args) > 2 else "", duracao=10)
    elif cmd == "timer":
        enviar("timer", args[1] if len(args) > 1 else "00:00",
               args[2] if len(args) > 2 else "Timer", duracao=10)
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
    elif cmd == "esconder":
        enviar("esconder", "", "", duracao=0)
    else:
        print(__doc__); sys.exit(1)

if __name__ == "__main__":
    main()
