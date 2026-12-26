#!/usr/bin/env python3
"""Janela nativa do suporte a .exe (2026-12-26, relato 18:22).

Antes, clicar num .exe sem o Wine instalado nao fazia nada
visivel: o abrir-exe escrevia o aviso num terminal que o duplo
clique nao tem (Terminal=false) e saia -- silencio, e o Gustavo
concluiu que "algo impede instalar aplicativo que rode EXE".

Agora o abrir-exe chama esta janela: ela explica em portugues,
oferece instalar o suporte a .exe em 1 clique (senha do Mint
digitada aqui, progresso visivel linha a linha) e, quando a
instalacao termina, abre o .exe que ele clicou. Sem terminal,
sem depender de polkit/agente de senha da sessao, sem silenciar
erro: senha errada, sem internet e instalador que falha viram
mensagem na janela com botao de tentar de novo.

Uso:
  exe_nativo.py programa.exe [argumentos...]   (clicou num .exe)
  exe_nativo.py --instalar                     (Ajustes > .exe)

A senha so existe na memoria desta janela e vai pelo cano de
entrada do sudo; nao e guardada em arquivo nem em log.
"""
import os
import queue
import shutil
import subprocess
import sys
import threading
import tkinter as tk

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALADOR = os.environ.get(
    "COMPUTADOR_RETRO_INSTALADOR_EXE",
    os.path.join(PROJ, "instalar-exe.sh"))
ABRIR_EXE = os.environ.get(
    "COMPUTADOR_RETRO_ABRIR_EXE", os.path.join(PROJ, "abrir-exe"))
SUDO = os.environ.get("COMPUTADOR_RETRO_SUDO", "sudo")

AZUL = "#0a84ff"
TEXTO = "#1d1d1f"
CINZA = "#6e6e73"
VERMELHO = "#d70015"
VERDE = "#248a3d"


def tem_wine():
    return bool(shutil.which("wine") or shutil.which("wine64")
                or os.path.exists("/usr/lib/wine/wine64"))


class JanelaExe:
    def __init__(self, arquivo=None, argumentos=()):
        self.arquivo = arquivo
        self.argumentos = list(argumentos)
        self.processo = None
        self.fila = queue.Queue()
        self.linhas_vistas = 0

        r = self.r = tk.Tk()
        r.title("Programa do Windows (.exe)")
        r.configure(bg="white")
        r.resizable(False, False)
        largura, altura = 580, 680
        x = max(0, (r.winfo_screenwidth() - largura) // 2)
        y = max(0, (r.winfo_screenheight() - altura) // 2)
        r.geometry(f"{largura}x{altura}+{x}+{y}")
        r.protocol("WM_DELETE_WINDOW", self._fechar)

        corpo = tk.Frame(r, bg="white", padx=36, pady=30)
        corpo.pack(fill="both", expand=True)

        # Janelinha azul de programa do Windows, desenhada (sem
        # depender de icone do sistema nem de compositor).
        icone = tk.Canvas(corpo, width=72, height=60, bg="white",
                          highlightthickness=0, bd=0)
        icone.pack()
        icone.create_rectangle(6, 4, 66, 56, fill=AZUL,
                               outline="#0066cc")
        icone.create_rectangle(6, 4, 66, 18, fill="#64d2ff",
                               outline="")
        for cx, cor in ((14, "#ff5f57"), (24, "#febc2e"),
                        (34, "#28c840")):
            icone.create_oval(cx, 8, cx + 6, 14, fill=cor,
                              outline="")
        for cx in (16, 40):
            for cy in (26, 40):
                icone.create_rectangle(cx, cy, cx + 16, cy + 10,
                                       fill="white", outline="")

        nome = (os.path.basename(arquivo) if arquivo
                else "Suporte a programas do Windows")
        tk.Label(corpo, text=nome, bg="white", fg=TEXTO,
                 font=("DejaVu Sans", 17, "bold"),
                 wraplength=480, justify="center").pack(pady=(14, 6))
        if arquivo:
            explicacao = (
                "Este é um programa do Windows (.exe). Pra ele "
                "abrir aqui, falta instalar o suporte a .exe "
                "(Wine) — é uma vez só. Depois disso, clicar num "
                ".exe abre o programa direto.")
        else:
            explicacao = (
                "Instala o suporte a programas do Windows (.exe) "
                "— é uma vez só. Depois disso, clicar num .exe "
                "abre o programa direto.")
        tk.Label(corpo, text=explicacao, bg="white", fg=CINZA,
                 font=("DejaVu Sans", 12), wraplength=470,
                 justify="center").pack()

        tk.Label(corpo, text="Senha do Mint (a mesma de entrar "
                             "no computador):",
                 bg="white", fg=TEXTO, wraplength=470,
                 justify="center",
                 font=("DejaVu Sans", 12)).pack(pady=(20, 4))
        self.senha = tk.Entry(corpo, show="•", width=34,
                              font=("DejaVu Sans", 14),
                              justify="center", relief="solid",
                              bd=1)
        self.senha.pack(ipady=5)
        self.senha.focus_set()
        self.senha.bind("<Return>", lambda _e: self.instalar())
        tk.Label(corpo, text="A senha não fica guardada. A "
                             "instalação precisa de internet e "
                             "leva alguns minutos.",
                 bg="white", fg=CINZA, wraplength=470,
                 justify="center",
                 font=("DejaVu Sans", 10)).pack(pady=(4, 0))

        self.status = tk.Label(corpo, text="", bg="white",
                               fg=CINZA, font=("DejaVu Sans", 12),
                               wraplength=480, justify="center")
        self.status.pack(pady=(16, 6))

        # Barra de progresso desenhada: anda enquanto instala
        # (o apt nao da porcentagem confiavel pelo cano; o que
        # mostra o avanco de verdade sao as linhas abaixo).
        self.barra = tk.Canvas(corpo, width=440, height=8,
                               bg="#e9e9ee", highlightthickness=0,
                               bd=0)
        self.barra.pack()
        self._barra_pos = 0
        self._barra_ativa = False

        self.log = tk.Text(corpo, height=5, width=58,
                           font=("DejaVu Sans Mono", 9),
                           fg=CINZA, bg="#f5f5f7", relief="flat",
                           state="disabled", wrap="word")
        self.log.pack(pady=(10, 0))

        botoes = tk.Frame(corpo, bg="white")
        botoes.pack(pady=(18, 0))
        self.botao_cancelar = tk.Button(
            botoes, text="Agora não", font=("DejaVu Sans", 13),
            bg="#e9e9ee", fg=TEXTO, relief="flat", padx=22,
            pady=8, cursor="hand2", command=self._fechar)
        self.botao_cancelar.pack(side="left", padx=(0, 12))
        self.botao_instalar = tk.Button(
            botoes, text="Instalar suporte a .exe",
            font=("DejaVu Sans", 13, "bold"), bg=AZUL,
            fg="white", activebackground="#0066cc",
            activeforeground="white", relief="flat", padx=22,
            pady=8, cursor="hand2", command=self.instalar)
        self.botao_instalar.pack(side="left")

    # -- instalacao -------------------------------------------------
    def instalar(self):
        if self.processo is not None:
            return
        if not os.path.isfile(INSTALADOR):
            self._erro("Não achei o instalador do suporte a .exe "
                       f"({INSTALADOR}).")
            return
        senha = self.senha.get()
        self.senha.delete(0, "end")
        self.botao_instalar.configure(state="disabled",
                                      text="Instalando…",
                                      cursor="arrow")
        self.botao_cancelar.configure(text="Cancelar",
                                      command=self._cancelar)
        self.senha.configure(state="disabled")
        self._status("Instalando o suporte a .exe…", CINZA)
        self._barra_ativa = True
        self._animar_barra()
        self.linhas_vistas = 0
        self._senha_errada = False
        threading.Thread(target=self._rodar_instalador,
                         args=(senha,), daemon=True).start()
        self.r.after(120, self._acompanhar)

    def _rodar_instalador(self, senha):
        ambiente = dict(os.environ)
        ambiente.setdefault(
            "WINEPREFIX",
            os.path.join(os.path.expanduser("~"),
                         ".wine-computador-retro"))
        # sudo -S le a senha do cano; o script roda como root e
        # devolve o prefixo pro usuario (ver instalar-exe.sh).
        # Sem sudo (root direto/Codespaces), roda o script puro.
        if shutil.which(SUDO) and os.geteuid() != 0:
            comando = [SUDO, "-S", "-p", "", "env",
                       f"HOME={os.path.expanduser('~')}",
                       f"WINEPREFIX={ambiente['WINEPREFIX']}",
                       "bash", INSTALADOR]
        else:
            comando = ["bash", INSTALADOR]
        try:
            self.processo = subprocess.Popen(
                comando, stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, env=ambiente,
                start_new_session=True)
        except Exception as erro:
            self.fila.put(("fim", -1, f"Não consegui começar: "
                                      f"{erro}"))
            return
        try:
            if comando[0] == SUDO:
                self.processo.stdin.write(senha + "\n")
            self.processo.stdin.close()
        except Exception:
            pass
        senha = ""
        for linha in self.processo.stdout:
            self.fila.put(("linha", linha.rstrip()))
        codigo = self.processo.wait()
        self.fila.put(("fim", codigo, ""))

    def _acompanhar(self):
        terminou = None
        try:
            while True:
                item = self.fila.get_nowait()
                if item[0] == "linha":
                    self.linhas_vistas += 1
                    self._mostrar_linha(item[1])
                else:
                    terminou = item
        except queue.Empty:
            pass
        if terminou is None:
            self.r.after(120, self._acompanhar)
            return
        self._barra_ativa = False
        self.barra.delete("all")
        codigo, detalhe = terminou[1], terminou[2]
        self.processo = None
        if codigo == 0 and tem_wine():
            self.barra.create_rectangle(0, 0, 440, 8, fill=VERDE,
                                        outline="")
            if self.arquivo:
                self._status("Pronto! Abrindo "
                             f"{os.path.basename(self.arquivo)}…",
                             VERDE)
                ambiente = dict(os.environ)
                ambiente["COMPUTADOR_RETRO_EXE_SEM_JANELA"] = "1"
                subprocess.Popen(
                    ["bash", ABRIR_EXE, self.arquivo]
                    + self.argumentos, env=ambiente,
                    start_new_session=True)
                self.r.after(1400, self.r.destroy)
            else:
                self._status("Pronto! Agora é só clicar num .exe "
                             "pra abrir o programa.", VERDE)
                self.botao_instalar.configure(
                    state="normal", text="Fechar", cursor="hand2",
                    command=self.r.destroy)
                self.botao_cancelar.pack_forget()
            return
        # Falhou: nunca silencio -- diz o provavel motivo.
        if codigo == 0 and not tem_wine():
            mensagem = ("A instalação terminou, mas o suporte a "
                        ".exe não apareceu. Confira a internet e "
                        "tente de novo.")
        elif getattr(self, "_senha_errada", False) \
                or self.linhas_vistas <= 1:
            mensagem = ("Não instalou. A senha pode estar errada "
                        "— confira a senha do Mint e tente de "
                        "novo.")
        else:
            mensagem = ("Não instalou desta vez. Confira a "
                        "internet e tente de novo; o detalhe "
                        "está nas linhas acima.")
        if detalhe:
            mensagem = detalhe
        self._erro(mensagem)

    def _erro(self, mensagem):
        self._barra_ativa = False
        self.barra.delete("all")
        self._status(mensagem, VERMELHO)
        self.botao_instalar.configure(
            state="normal", text="Tentar de novo",
            cursor="hand2", command=self.instalar)
        self.botao_cancelar.configure(text="Agora não",
                                      command=self._fechar)
        self.senha.configure(state="normal")
        self.senha.focus_set()

    def _cancelar(self):
        if self.processo is not None:
            try:
                os.killpg(os.getpgid(self.processo.pid), 15)
            except Exception:
                pass
            self._status("Cancelando a instalação…", CINZA)

    def _fechar(self):
        if self.processo is not None:
            self._status("Instalando… pra parar, toque em "
                         "Cancelar.", CINZA)
            return
        self.r.destroy()

    # -- desenho ----------------------------------------------------
    def _status(self, texto, cor):
        self.status.configure(text=texto, fg=cor)

    def _mostrar_linha(self, linha):
        if not linha.strip():
            return
        self.log.configure(state="normal")
        self.log.insert("end", linha + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")
        if linha.startswith("Etapa"):
            self._status(linha, CINZA)
        baixa = linha.lower()
        if "try again" in baixa or "incorrect password" in baixa \
                or "no password" in baixa \
                or "senha incorreta" in baixa:
            self._senha_errada = True

    def _animar_barra(self):
        if not self._barra_ativa:
            return
        self._barra_pos = (self._barra_pos + 14) % 560
        self.barra.delete("all")
        x = self._barra_pos - 120
        self.barra.create_rectangle(x, 0, x + 120, 8, fill=AZUL,
                                    outline="")
        self.r.after(60, self._animar_barra)


def main(argv):
    argumentos = list(argv)
    arquivo = None
    if argumentos and argumentos[0] == "--instalar":
        argumentos = argumentos[1:]
    elif argumentos:
        arquivo, argumentos = argumentos[0], argumentos[1:]
    # Corrida: o Wine apareceu entre o clique e a janela abrir.
    if arquivo and tem_wine() and os.path.isfile(arquivo):
        os.execv("/bin/bash",
                 ["bash", ABRIR_EXE, arquivo] + argumentos)
    janela = JanelaExe(arquivo, argumentos)
    janela.r.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
