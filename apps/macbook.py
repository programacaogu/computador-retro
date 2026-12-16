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
import datetime, os
import tkinter as tk
from tkinter import ttk

# Paleta macOS (claro) — a mesma em todo o sistema
FUNDO = "#f2f2f7"        # fundo das janelas
CARTAO = "#ffffff"
SIDEBAR = "#ececf1"      # barra lateral translúcida (Finder/Notas)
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

def f(tamanho=13, peso="normal"):
    return (FONTE, tamanho, peso)

def tema_tk(root):
    """Aplica fonte, cores e barras de rolagem finas estilo macOS
    a qualquer janela Tk do sistema."""
    root.configure(bg=FUNDO)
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

def semaforo(pai, fundo, ao_fechar=None, ao_minimizar=None,
             ao_maximizar=None, tamanho=13):
    """Semáforo clássico com símbolos no hover, para janelas
    internas/sem moldura (Spotlight, diálogos, prévia)."""
    c = tk.Canvas(pai, width=tamanho * 3 + 22, height=tamanho + 8,
                  bg=fundo, highlightthickness=0, bd=0)
    botoes = [("#ff5f57", "×", ao_fechar), ("#febc2e", "−", ao_minimizar),
              ("#28c840", "+", ao_maximizar)]
    for i, (cor, simbolo, cmd) in enumerate(botoes):
        x = 8 + i * (tamanho + 7); y = 4; r = tamanho // 2
        c.create_oval(x, y, x + tamanho, y + tamanho, fill=cor,
                      outline="#c9c9cf", tags=f"b{i}")
        c.create_text(x + r, y + r - 1, text=simbolo, fill="#5b3a00",
                      font=f(10, "bold"), state="hidden", tags=f"s{i}")
        if cmd:
            c.tag_bind(f"b{i}", "<Button-1>", lambda e, fn=cmd: fn())
    c.bind("<Enter>", lambda e: [c.itemconfigure(f"s{i}", state="normal")
                                 for i in range(3)])
    c.bind("<Leave>", lambda e: [c.itemconfigure(f"s{i}", state="hidden")
                                 for i in range(3)])
    return c


def aplicar_cantos_arredondados(janela, w, h, raio=36):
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
        r = max(0, min(raio, w // 2, h // 2))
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

def dialogo(pai, titulo, mensagem, botoes=("OK",), icone=""):
    """Diálogo arredondado estilo macOS (nada de caixa cinza antiga).
    Devolve o texto do botão escolhido."""
    from liquid import BotaoPilula, _rr
    resultado = {"valor": botoes[-1]}
    d = tk.Toplevel(pai); d.title(titulo); d.resizable(False, False)
    d.configure(bg=FUNDO); tema_tk(d)
    d.transient(pai); d.grab_set()
    topo = tk.Frame(d, bg=FUNDO); topo.pack(fill="x", padx=18, pady=(14, 0))
    semaforo(topo, FUNDO, ao_fechar=d.destroy).pack(side="left")
    corpo = tk.Frame(d, bg=FUNDO); corpo.pack(padx=30, pady=(8, 6))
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
    d.geometry(f"+{max(x, 0)}+{max(y, 30)}")
    # entrada suave: sobe e aparece (animação macOS)
    try:
        d.attributes("-alpha", 0.0)
        for a in (0.35, 0.65, 0.9, 1.0):
            d.after(int(a * 120), lambda v=a: d.attributes("-alpha", v))
    except Exception:
        pass
    pai.wait_window(d)
    return resultado["valor"]

def menu_contexto(pai, itens):
    """Menu de contexto de vidro arredondado. itens=[(rótulo, cmd)|None]"""
    m = tk.Menu(pai, tearoff=0, bg="#fbfbfd", fg=TEXTO,
                activebackground=AZUL, activeforeground="white",
                relief="flat", bd=0, font=f(13))
    for item in itens:
        if item is None:
            m.add_separator()
        else:
            m.add_command(label="  " + item[0] + "  ", command=item[1])
    return m

def notificacao(titulo, mensagem, icone="", segundos=5):
    """Notificação de vidro no canto superior direito, estilo macOS:
    desliza, fica e some sozinha. Janela própria (sem moldura)."""
    from liquid import _rr
    r = tk.Tk(); r.withdraw(); r.overrideredirect(True)
    r.attributes("-topmost", True)
    try:
        r.attributes("-alpha", 0.96)
    except Exception:
        pass
    w, h = 360, 84
    x = r.winfo_screenwidth() - w - 16; y = 44
    r.geometry(f"{w}x{h}+{x + 40}+{y}")
    c = tk.Canvas(r, width=w, height=h, highlightthickness=0, bg="#fbfbfd")
    try:
        from ilha import _aplicar_forma
        r.update_idletasks(); _aplicar_forma(r, w, h)
    except Exception:
        pass
    c.pack(fill="both", expand=True)
    r.deiconify()
    _rr(c, 2, 4, w - 2, h - 2, 36, fill="#b9c4d4", outline="")
    _rr(c, 1, 1, w - 3, h - 5, 36, fill="#fbfbfd", outline="#dcdce6")
    c.create_oval(16, 18, 58, 60, fill=AZUL, outline="")
    c.create_text(37, 39, text=icone, fill="white", font=f(19, "bold"))
    c.create_text(70, 26, text=titulo, anchor="w", fill=TEXTO,
                  font=f(14, "bold"))
    c.create_text(70, 50, text=mensagem[:52], anchor="w", fill=TEXTO2,
                  font=f(12))
    c.create_text(w - 24, 24, text="agora", anchor="e", fill=TEXTO3,
                  font=f(11))
    # desliza pra dentro e depois pra fora
    passos = list(range(40, -1, -8))
    def entrar(i=0):
        if i < len(passos):
            r.geometry(f"{w}x{h}+{x + passos[i]}+{y}")
            r.after(18, entrar, i + 1)
    entrar()
    r.bind("<Button-1>", lambda e: r.destroy())
    r.after(int(segundos * 1000), r.destroy)
    r.mainloop()

if __name__ == "__main__":
    import sys
    if "--notificacao" in sys.argv:
        notificacao("Computador Retrô", "Tudo MacBook por aqui")
    else:
        print("macbook.py: tema MacBook v10.3 (use --notificacao p/ testar)")
