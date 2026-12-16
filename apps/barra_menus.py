#!/usr/bin/env python3
"""Barra de menus do Computador Retrô (v10.5).

SEM a faixa branca do topo (pedido do Gustavo, 2026-12-16): vidro
escuro transparente sobre a aurora, texto branco, e a Ilha Dinâmica
preta menor bem no centro, onde ficava a faixa. Nome do sistema e
menus (Arquivo, Editar, Exibir, Janela, Ajuda) à esquerda; Wi-Fi,
bateria, busca (Spotlight) e data/hora à direita. Menus abrem em
cartão arredondado de vidro. Substitui qualquer painel com cara de
sistema antigo. Uso: barra_menus.py [--demo segundos]
"""
import datetime, os, subprocess, sys
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from macbook import agora, f, menu_contexto, tema_tk

# vidro escuro transparente (nada de faixa branca/opaca)
VIDRO = "#16283f"
VIDRO_HOVER = "#243a5c"
TEXTO = "#ffffff"
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def sh(cmd):
    subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)

def main():
    demo = 0
    if "--demo" in sys.argv:
        demo = float(sys.argv[sys.argv.index("--demo") + 1])
    r = tk.Tk(); r.title("Barra de menus")
    r.overrideredirect(True); r.attributes("-topmost", True)
    w = r.winfo_screenwidth(); altura = 36
    r.geometry(f"{w}x{altura}+0+0")
    r.configure(bg=VIDRO); tema_tk(r)
    try:
        r.attributes("-alpha", 0.72)
    except Exception:
        pass
    barra = tk.Frame(r, bg=VIDRO, height=altura)
    barra.pack(fill="both", expand=True)

    def abrir(app):
        return lambda: sh(f'python3 "{PROJ}/apps/apps_v9.py" {app}')
    menus = [
        ("Retrô", [("Sobre este MacBook", lambda: sh(
                    f'python3 "{PROJ}/apps/ajustes.py"')),
               None,
               ("Ajustes do Sistema…", lambda: sh(
                    f'python3 "{PROJ}/apps/ajustes.py"')),
               ("Biblioteca de Aplicativos", abrir("biblioteca")),
               None,
               ("Bloquear Tela", lambda: sh(
                    f'python3 "{PROJ}/apps/tela-bloqueio.py"')),
               ("Reiniciar…", lambda: None), ("Desligar…", lambda: None)]),
        ("Finder", [("Nova Janela do Finder", abrir("arquivos")),
                    ("Biblioteca de Aplicativos", abrir("biblioteca")),
                    None, ("Esvaziar Lixeira…", lambda: None)]),
        ("Arquivo", [("Nova Nota", abrir("notas")),
                     ("Novo Lembrete", lambda: sh(
                         f'python3 "{PROJ}/apps/lembretes.py"')),
                     ("Abrir Arquivos", abrir("arquivos"))]),
        ("Editar", [("Desfazer", lambda: None), ("Refazer", lambda: None),
                    None, ("Copiar", lambda: None), ("Colar", lambda: None)]),
        ("Exibir", [("Spotlight", abrir("spotlight")),
                    ("Biblioteca de Aplicativos", abrir("biblioteca")),
                    ("Ilha Dinâmica", lambda: sh(
                        f'python3 "{PROJ}/apps/ilha.py" --demo 6'))]),
        ("Janela", [("Minimizar", lambda: None), ("Zoom", lambda: None),
                    None, ("Trazer Tudo para a Frente", lambda: None)]),
        ("Ajuda", [("Ajuda do Computador Retrô", lambda: sh(
                        f'xdg-open "{PROJ}/AJUDA-Computador-Retro.md"')),
                   ("Perguntar ao Muse", abrir("spotlight"))]),
    ]
    aberto = {"menu": None}
    for nome, itens in menus:
        rotulo = tk.Label(barra, text=nome, bg=VIDRO, fg=TEXTO,
                          font=f(14, "bold" if nome in ("Retrô", "Finder")
                                 else "normal"),
                          padx=11, pady=4, cursor="hand2")
        rotulo.pack(side="left")
        def clicar(e, itens=itens, rotulo=rotulo):
            m = menu_contexto(r, itens)
            aberto["menu"] = m
            m.tk_popup(rotulo.winfo_rootx(), altura + 2)
        rotulo.bind("<Button-1>", clicar)
        rotulo.bind("<Enter>", lambda e, l=rotulo: l.config(bg=VIDRO_HOVER))
        rotulo.bind("<Leave>", lambda e, l=rotulo: l.config(bg=VIDRO))

    direita = tk.Frame(barra, bg=VIDRO); direita.pack(side="right")
    relogio = tk.Label(direita, text="", bg=VIDRO, fg=TEXTO,
                       font=f(13), padx=10)
    relogio.pack(side="right")
    dias = ["seg.", "ter.", "qua.", "qui.", "sex.", "sáb.", "dom."]
    meses = ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.",
             "ago.", "set.", "out.", "nov.", "dez."]
    def tick():
        agora_dt = agora()
        relogio.config(text=f"{dias[agora_dt.weekday()]} {agora_dt.day} de "
                            f"{meses[agora_dt.month-1]}  {agora_dt:%H:%M}")
        r.after(5000, tick)
    tick()
    for simbolo, cmd in [("Buscar", abrir("spotlight")),
                         ("Wi-Fi", lambda: sh(f'python3 "{PROJ}/apps/ajustes.py"')),
                         ("Ajustes", lambda: sh(f'python3 "{PROJ}/apps/ajustes.py"'))]:
        b = tk.Label(direita, text=simbolo, bg=VIDRO, fg=TEXTO,
                     font=f(13), padx=8, pady=3, cursor="hand2")
        b.pack(side="right")
        b.bind("<Button-1>", lambda e, c=cmd: c())
        b.bind("<Enter>", lambda e, l=b: l.config(bg=VIDRO_HOVER))
        b.bind("<Leave>", lambda e, l=b: l.config(bg=VIDRO))
    if demo:
        r.after(int(demo * 1000), r.destroy)
    r.mainloop()

if __name__ == "__main__":
    main()
