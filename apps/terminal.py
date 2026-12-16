#!/usr/bin/env python3
"""Terminal do Computador Retrô — igual ao Terminal do macOS.

Janela centralizada de vidro escuro com semáforo, título
"usuário — -bash — 80×24", linha "Last login:" com a hora real e
prompt no formato do MacBook ("MacBook:~ gustavo$ "). Os comandos
rodam de verdade no shell do sistema, na pasta atual: cd, clear,
exit, histórico com ↑/↓ e Ctrl+L funcionam como no Mac.

Uso: terminal.py [comando...]  (com comando, ele roda ao abrir e a
janela fica aberta, igual ao "executar no Terminal" do macOS).
"""
import datetime, getpass, os, subprocess, sys, threading

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "apps"))

BARRA = "#2c2c34"     # barra de título escura, como o Terminal do macOS
CORPO = "#1c1c22"     # mesmo fundo do tema antigo do terminal
TEXTO = "#f5f5f7"
SUAVE = "#aeaeb2"
CURSOR = "#64d2ff"
FONTE = ("Noto Sans Mono", 12)


def main():
    import tkinter as tk
    usuario = getpass.getuser()
    # Nome do computador como no macOS (Ajustes > Geral > Nome):
    # o que estiver salvo, senão "MacBook" — nada de nome de servidor
    # aparecendo no prompt.
    maquina = "MacBook"
    try:
        salvo = open(os.path.expanduser(
            "~/.config/computador-retro/nome-computador.txt"),
            encoding="utf-8").read().strip()
        if salvo:
            maquina = salvo
    except Exception:
        pass
    shell = os.path.basename(os.environ.get("SHELL", "/bin/bash")) or "bash"
    estado = {"pasta": os.path.expanduser("~"), "historico": [],
              "indice": None, "rodando": None, "inicio_linha": None}

    r = tk.Tk(className="liquid-terminal")
    r.title("Terminal"); r.configure(bg=CORPO)
    largura, altura = 840, 560
    x = max(0, (r.winfo_screenwidth() - largura) // 2)
    y = max(40, (r.winfo_screenheight() - altura) // 2)
    r.geometry(f"{largura}x{altura}+{x}+{y}")
    r.minsize(560, 380)

    # Barra de título escura com semáforo e título centralizado,
    # igual ao Terminal do macOS.
    topo = tk.Frame(r, bg=BARRA)
    topo.pack(fill="x")
    try:
        from macbook import semaforo
        def _zoom():
            try:
                r.attributes("-zoomed", not r.attributes("-zoomed"))
            except Exception:
                r.geometry(f"{largura}x{altura}+{x}+{y}")
        semaforo(topo, BARRA, ao_fechar=r.destroy,
                 ao_minimizar=r.iconify, ao_maximizar=_zoom).pack(
                     side="left", padx=(14, 6), pady=10)
    except Exception:
        pass
    tk.Label(topo, text=f"{usuario} — -{shell} — 80×24",
             font=("Noto Sans", 13, "bold"), bg=BARRA,
             fg=TEXTO).pack(side="left", expand=True, pady=10)
    tk.Frame(r, bg="#3a3a44", height=1).pack(fill="x")

    corpo = tk.Frame(r, bg=CORPO)
    corpo.pack(fill="both", expand=True)
    texto = tk.Text(corpo, bg=CORPO, fg=TEXTO, font=FONTE, bd=0,
                    highlightthickness=0, wrap="word", padx=16, pady=12,
                    insertbackground=CURSOR, insertwidth=8,
                    selectbackground="#0a84ff", selectforeground="white")
    texto.pack(side="left", fill="both", expand=True)
    # Sem barra de rolagem grossa à vista, como no macOS: rola com a
    # rodinha do mouse / gesto de dois dedos.
    texto.bind("<MouseWheel>",
               lambda e: texto.yview_scroll(-1 if e.delta > 0 else 1,
                                            "units"))
    texto.bind("<Button-4>", lambda e: texto.yview_scroll(-1, "units"))
    texto.bind("<Button-5>", lambda e: texto.yview_scroll(1, "units"))
    texto.tag_configure("suave", foreground=SUAVE)
    texto.tag_configure("prompt", foreground="#30d158")

    def pasta_curta():
        casa = os.path.expanduser("~")
        pasta = estado["pasta"]
        if pasta == casa:
            return "~"
        if pasta.startswith(casa + os.sep):
            return "~" + pasta[len(casa):]
        return pasta

    def prompt():
        return f"{maquina}:{pasta_curta()} {usuario}$ "

    def escrever(trecho, tag=None):
        texto.insert("end", trecho, tag or ())
        texto.see("end")

    def nova_linha():
        escrever(prompt(), "prompt")
        estado["inicio_linha"] = texto.index("insert-0c")
        texto.mark_set("insert", "end")

    def limpar():
        texto.delete("1.0", "end")
        nova_linha()

    def executar(comando):
        comando = comando.strip()
        if not comando:
            nova_linha(); return
        estado["historico"].append(comando)
        estado["indice"] = None
        if comando in ("exit", "logout"):
            r.destroy(); return
        if comando == "clear":
            limpar(); return
        if comando == "cd" or comando.startswith("cd "):
            destino = comando[2:].strip() or "~"
            destino = os.path.expanduser(os.path.expandvars(destino))
            if not os.path.isabs(destino):
                destino = os.path.join(estado["pasta"], destino)
            destino = os.path.normpath(destino)
            if os.path.isdir(destino):
                estado["pasta"] = destino
            else:
                escrever(f"-{shell}: cd: {comando[2:].strip()}: "
                         "pasta não encontrada\n")
            nova_linha(); return

        def trabalho():
            try:
                proc = subprocess.Popen(
                    comando, shell=True, cwd=estado["pasta"],
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, bufsize=1,
                    env={**os.environ, "TERM": "xterm-256color"})
                estado["rodando"] = proc
                for linha in proc.stdout:
                    r.after(0, escrever, linha)
                proc.wait()
            except Exception as erro:
                r.after(0, escrever, f"{erro}\n")
            finally:
                estado["rodando"] = None
                r.after(0, nova_linha)
        threading.Thread(target=trabalho, daemon=True).start()

    def ao_enter(_e=None):
        inicio = estado["inicio_linha"] or "1.0"
        comando = texto.get(inicio, "end-1c")
        escrever("\n")
        if estado["rodando"] is None:
            executar(comando)
        return "break"

    def trocar_linha(novo):
        inicio = estado["inicio_linha"]
        if inicio:
            texto.delete(inicio, "end-1c")
            texto.insert(inicio, novo)
            texto.mark_set("insert", "end")
            texto.see("end")

    def historico(delta):
        hist = estado["historico"]
        if not hist or estado["rodando"] is not None:
            return "break"
        if estado["indice"] is None:
            estado["indice"] = len(hist) - 1 if delta < 0 else len(hist)
        else:
            estado["indice"] = max(0, min(len(hist),
                                           estado["indice"] + delta))
        trocar_linha(hist[estado["indice"]]
                     if estado["indice"] < len(hist) else "")
        return "break"

    def proteger(e):
        # Nada de apagar o prompt nem editar o que já rodou.
        inicio = estado["inicio_linha"]
        if inicio and texto.compare("insert", "<", inicio):
            texto.mark_set("insert", "end")
            if e.keysym not in ("Left", "Right", "Up", "Down",
                                "Home", "End"):
                return "break"
        if e.keysym == "BackSpace" and inicio and \
                texto.compare("insert", "<=", inicio):
            return "break"
        if e.keysym == "Home" and inicio:
            texto.mark_set("insert", inicio)
            return "break"
        return None

    texto.bind("<Return>", ao_enter)
    texto.bind("<Up>", lambda e: historico(-1))
    texto.bind("<Down>", lambda e: historico(1))
    texto.bind("<Control-l>", lambda e: (limpar(), "break")[1])
    texto.bind("<Key>", proteger)
    texto.bind("<Button-1>", lambda e: texto.focus_set())

    # "Last login:" com a hora real de agora, como o macOS mostra.
    agora = datetime.datetime.now()
    escrever(f"Last login: {agora.strftime('%a %b %d %H:%M:%S')} "
             "on ttys000\n", "suave")
    nova_linha()
    texto.focus_set()

    comando_inicial = " ".join(sys.argv[1:]).strip()
    if comando_inicial:
        def rodar_inicial():
            escrever(comando_inicial + "\n")
            executar(comando_inicial)
        r.after(350, rodar_inicial)

    r.mainloop()


if __name__ == "__main__":
    main()
