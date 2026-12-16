#!/usr/bin/env python3
"""Ilha Dinamica do Computador Retro (v10).

Pílula preta no topo-centro, estilo Dynamic Island: expande suave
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

ICONES = {"notificacao": ("🔔", "#0a84ff"), "musica": ("♪", "#fa2d55"),
          "timer": ("⏱", "#ff9f0a"), "airdrop": ("📡", "#0a84ff"),
          "muse": ("✦", "#bf5af2"), "atualizacao": ("⬇", "#30d158"),
          "bateria": ("🔋", "#30d158")}


def _aplicar_forma(janela, w, h):
    """Recorta a janela em pilula de verdade (XShape), sem cantos
    quadrados pretos. Se nao der, a pilula desenhada continua."""
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6"); xext = ctypes.CDLL("libXext.so.6")
        x11.XOpenDisplay.restype = ctypes.c_void_p
        disp = x11.XOpenDisplay(None)
        if not disp:
            return
        win = janela.winfo_id()
        tela = x11.XDefaultScreen(ctypes.c_void_p(disp))
        raiz = x11.XRootWindow(ctypes.c_void_p(disp), tela)
        pix = x11.XCreatePixmap(ctypes.c_void_p(disp), raiz, w, h, 1)
        gc = x11.XCreateGC(ctypes.c_void_p(disp), pix, 0, None)
        x11.XSetForeground(ctypes.c_void_p(disp), gc, 0)
        x11.XFillRectangle(ctypes.c_void_p(disp), pix, gc, 0, 0, w, h)
        x11.XSetForeground(ctypes.c_void_p(disp), gc, 1)
        x11.XFillRectangle(ctypes.c_void_p(disp), pix, gc, h // 2, 0,
                           max(1, w - h), h)
        x11.XFillArc(ctypes.c_void_p(disp), pix, gc, 0, 0, h, h, 0, 360 * 64)
        x11.XFillArc(ctypes.c_void_p(disp), pix, gc, w - h, 0, h, h,
                     0, 360 * 64)
        xext.XShapeCombineMask(ctypes.c_void_p(disp), win, 0, 0, 0, pix, 0)
        x11.XFreePixmap(ctypes.c_void_p(disp), pix)
        x11.XFreeGC(ctypes.c_void_p(disp), gc)
        x11.XFlush(ctypes.c_void_p(disp))
        x11.XCloseDisplay(ctypes.c_void_p(disp))
    except Exception:
        pass

def daemon():
    import tkinter as tk
    cfg = ler_config()
    if cfg.get("ilha_dinamica", True) is False:
        return  # desativada nos Ajustes
    tamanhos = {"pequena": (150, 34, 360, 92), "normal": (190, 38, 440, 104),
                "grande": (230, 44, 520, 118)}
    w0, h0, w1, h1 = tamanhos.get(cfg.get("ilha_tamanho", "normal"),
                                   tamanhos["normal"])
    posicao = cfg.get("ilha_posicao", "topo")
    r = tk.Tk(); r.title("Ilha Dinâmica")
    try:
        r.attributes("-type", "splash")
    except Exception:
        r.overrideredirect(True)
    r.attributes("-topmost", True)
    tela_w, tela_h = r.winfo_screenwidth(), r.winfo_screenheight()
    estado = {"w": w0, "h": h0, "alvo_w": w0, "alvo_h": h0,
              "evento": None, "ate": 0, "ultimo_ts": 0, "expandido": False}
    canvas = tk.Canvas(r, bg="black", highlightthickness=0, bd=0)
    canvas.pack(fill="both", expand=True)

    def pos(w, h):
        x = (tela_w - w) // 2
        y = 10 if posicao == "topo" else tela_h - h - 86
        r.geometry(f"{w}x{h}+{x}+{y}")

    def desenhar():
        from liquid import _rr
        w, h = int(estado["w"]), int(estado["h"])
        canvas.delete("all")
        _rr(canvas, 1, 1, w - 1, h - 1, h // 2, fill="black", outline="#2c2c2e")
        ev = estado["evento"]
        if not estado["expandido"] or not ev:
            # v10.2 (pedido do Gustavo): SEM relogio na ilha. So o
            # circulo da camera, como lente: anel externo, vidro
            # interno azulado e brilho. Nada de digitos de hora aqui.
            cx, cy = w - 30, h // 2
            canvas.create_oval(cx - 11, cy - 11, cx + 11, cy + 11,
                               fill="#101014", outline="#3a3a46", width=2)
            canvas.create_oval(cx - 6, cy - 6, cx + 6, cy + 6,
                               fill="#0a1a33", outline="#1c3a66")
            canvas.create_oval(cx - 2, cy - 2, cx + 2, cy + 2,
                               fill="#05070d", outline="")
            canvas.create_oval(cx + 2, cy - 6, cx + 5, cy - 3,
                               fill="#7fb2ff", outline="")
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
        canvas.create_text(74, h // 2 - 13, text=titulo[:38],
                           fill="white", font=("Noto Sans", 14, "bold"),
                           anchor="w")
        canvas.create_text(74, h // 2 + 13, text=str(ev.get("texto", ""))[:46],
                           fill="#aeaeb2", font=("Noto Sans", 11), anchor="w")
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
        if abs(estado.get("forma_w", 0) - estado["w"]) > 3 or \
                abs(estado.get("forma_h", 0) - estado["h"]) > 3:
            estado["forma_w"], estado["forma_h"] = estado["w"], estado["h"]
            _aplicar_forma(r, int(estado["w"]), int(estado["h"]))
        desenhar()
        r.after(16, animar)

    def vigiar():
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
