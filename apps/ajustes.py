#!/usr/bin/env python3
"""Ajustes e Configuracao Inicial estilo macOS, em portugues.

Mostra armazenamento, RAM e memoria virtual; deixa escolher quanto de
memoria virtual (zram/swap) e o modo: Mais desempenho, Mais visual ou
Modo Game. Salva em ~/.config/computador-retro/config.json e aplica o
que da para aplicar na hora (compositor, RetroArch, cache); memoria
virtual nova vale no proximo login/boot, e isso fica escrito na tela.
"""
import json, os, shutil, subprocess, sys, tkinter as tk

CONFIG_DIR = os.path.expanduser("~/.config/computador-retro")
CONFIG = os.path.join(CONFIG_DIR, "config.json")
BG = "#f5f5f7"; CARD = "#ffffff"; TXT = "#1d1d1f"; SUB = "#6e6e73"
AZUL = "#0071e3"; LARANJA = "#ff9f0a"; VERDE = "#30d158"; ROXO = "#bf5af2"

def ler_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"memoria_virtual_gb": 2, "modo": "visual", "configurado": False,
                "atualizacoes_automaticas": True}

def gb(n):
    return f"{n / 1e9:.1f}".replace(".", ",") + " GB"

def memoria():
    info = {}
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            for linha in f:
                chave, _, resto = linha.partition(":")
                info[chave] = int(resto.split()[0]) * 1024
    except Exception:
        pass
    return info

class Ajustes(tk.Tk):
    def __init__(self, inicial=False, abrir_fifa=False, abrir_atualizacoes=False):
        super().__init__(className="liquid-ajustes")
        self.inicial = inicial
        self.abrir_fifa = abrir_fifa
        self.abrir_atualizacoes = abrir_atualizacoes
        self.config_atual = ler_config()
        self.title("Configuração Inicial" if inicial else "Ajustes")
        self.configure(bg=BG)
        self.geometry("900x660+190+34")
        self.minsize(900, 640)
        # barra lateral estilo macOS
        lateral = tk.Frame(self, bg="#ececf0", width=230)
        lateral.pack(side="left", fill="y"); lateral.pack_propagate(False)
        tk.Label(lateral, text="Computador\nRetrô", bg="#ececf0", fg=TXT,
                 font=("Noto Sans", 22, "bold"), justify="left").pack(
                     anchor="w", padx=24, pady=(30, 6))
        tk.Label(lateral, text="Gustavo", bg="#ececf0", fg=SUB,
                 font=("Noto Sans", 13)).pack(anchor="w", padx=24, pady=(0, 26))
        self.pagina_atual = ("fifa" if getattr(self, "abrir_fifa", False)
                             else "atualizacoes" if abrir_atualizacoes
                             else "geral")
        self.itens_lateral = {}
        for nome, cor, pagina in [("Armazenamento", AZUL, "geral"),
                                  ("Memória Virtual", ROXO, "geral"),
                                  ("Desempenho", LARANJA, "geral"),
                                  ("Modo Game", VERDE, "geral"),
                                  ("Atualizações", AZUL, "atualizacoes"),
                                  ("FIFA / Modo Game", VERDE, "fifa")]:
            linha = tk.Frame(lateral, bg="#ececf0", cursor="hand2")
            linha.pack(fill="x", padx=18, pady=5)
            tk.Canvas(linha, width=14, height=14, bg="#ececf0",
                      highlightthickness=0).pack(side="left")
            ponto = linha.winfo_children()[0]
            ponto.create_oval(2, 2, 12, 12, fill=cor, outline="")
            rotulo = tk.Label(linha, text=nome, bg="#ececf0", fg=TXT,
                              font=("Noto Sans", 14), cursor="hand2")
            rotulo.pack(side="left", padx=8)
            for w in (linha, rotulo, ponto):
                w.bind("<Button-1>", lambda e, p=pagina: self.mostrar_pagina(p))
            self.itens_lateral[nome] = rotulo
        tk.Label(lateral, text="Visual Liquid Glass\nEmuladores • Spotlight\nLembretes • Multi-tela",
                 bg="#ececf0", fg=SUB, font=("Noto Sans", 11), justify="left").pack(
                     anchor="w", padx=24, pady=30)

        container = tk.Frame(self, bg=BG)
        container.pack(side="left", fill="both", expand=True)
        self.pagina_geral = tk.Frame(container, bg=BG)
        self.pagina_fifa = tk.Frame(container, bg=BG)
        self.pagina_atualizacoes = tk.Frame(container, bg=BG)
        principal = self.pagina_geral
        titulo = "Bem-vindo ao Computador Retrô" if inicial else "Ajustes do Sistema"
        tk.Label(principal, text=titulo, bg=BG, fg=TXT,
                 font=("Noto Sans", 23, "bold")).pack(anchor="w", padx=34, pady=(20, 2))
        tk.Label(principal, text="Escolha o armazenamento, a memória virtual e o modo de uso.",
                 bg=BG, fg=SUB, font=("Noto Sans", 13)).pack(anchor="w", padx=34, pady=(0, 10))

        # cartao armazenamento + memoria
        cartao = tk.Frame(principal, bg=CARD, highlightbackground="#d9d9de",
                          highlightthickness=1)
        cartao.pack(fill="x", padx=34, pady=6)
        casa = os.path.expanduser("~")
        uso = shutil.disk_usage("/" if casa.startswith("/tmp") else casa)
        mem = memoria()
        ram_total = mem.get("MemTotal", 0); ram_livre = mem.get("MemAvailable", 0)
        swap_total = mem.get("SwapTotal", 0)
        tk.Label(cartao, text="Armazenamento", bg=CARD, fg=TXT,
                 font=("Noto Sans", 16, "bold")).pack(anchor="w", padx=22, pady=(12, 2))
        tk.Label(cartao, text=f"{gb(uso.used)} usados de {gb(uso.total)}  •  {gb(uso.free)} livres",
                 bg=CARD, fg=SUB, font=("Noto Sans", 12)).pack(anchor="w", padx=22)
        barra = tk.Canvas(cartao, height=12, bg="#e8e8ed", highlightthickness=0)
        barra.pack(fill="x", padx=22, pady=(8, 4))
        self.after(100, lambda: self._barra(barra, uso.used / max(uso.total, 1), AZUL))
        tk.Label(cartao, text=(f"RAM: {gb(ram_total - ram_livre)} usados de {gb(ram_total)}"
                               f"   •   Memória virtual atual: {gb(swap_total)}"),
                 bg=CARD, fg=SUB, font=("Noto Sans", 12)).pack(anchor="w", padx=22, pady=(2, 12))

        # memoria virtual
        cartao2 = tk.Frame(principal, bg=CARD, highlightbackground="#d9d9de",
                           highlightthickness=1)
        cartao2.pack(fill="x", padx=34, pady=6)
        tk.Label(cartao2, text="Memória Virtual", bg=CARD, fg=TXT,
                 font=("Noto Sans", 16, "bold")).pack(anchor="w", padx=22, pady=(12, 2))
        tk.Label(cartao2, text="Quanto de memória virtual você quer? Mais ajuda a abrir "
                               "vários apps e jogos sem travar. Pode ir até 16 GB: "
                               "2 GB de RAM + 16 GB virtual = 18 GB de capacidade, "
                               "mas virtual é bem mais lenta que RAM de verdade e "
                               "ocupa espaço em disco. O ponto ideal é 4 a 8 GB.",
                 bg=CARD, fg=SUB, font=("Noto Sans", 12), wraplength=520,
                 justify="left").pack(anchor="w", padx=22)
        self.vm = tk.DoubleVar(value=float(self.config_atual.get("memoria_virtual_gb", 2)))
        opcoes = tk.Frame(cartao2, bg=CARD); opcoes.pack(anchor="w", padx=22, pady=(6, 12))
        for valor in (0.5, 1, 2, 4, 8, 16):
            rotulo = f"{str(valor).replace('.', ',')} GB"
            tk.Radiobutton(opcoes, text=rotulo, variable=self.vm, value=valor,
                           bg=CARD, fg=TXT, font=("Noto Sans", 12),
                           selectcolor="#e8e8ed", activebackground=CARD).pack(side="left", padx=4)

        # modo
        cartao3 = tk.Frame(principal, bg=CARD, highlightbackground="#d9d9de",
                           highlightthickness=1)
        cartao3.pack(fill="x", padx=34, pady=6)
        tk.Label(cartao3, text="Modo de Uso", bg=CARD, fg=TXT,
                 font=("Noto Sans", 16, "bold")).pack(anchor="w", padx=22, pady=(12, 6))
        self.modo = tk.StringVar(value=self.config_atual.get("modo", "visual"))
        modos = [
            ("desempenho", "Mais desempenho", "Menos efeito, mais RAM livre."),
            ("visual", "Mais visual", "Liquid Glass completo e bonito."),
            ("game", "Modo Game", "Emulador em primeiro lugar."),
        ]
        for valor, nome, desc in modos:
            linha = tk.Frame(cartao3, bg=CARD); linha.pack(fill="x", padx=22, pady=3)
            tk.Radiobutton(linha, text=nome, variable=self.modo, value=valor,
                           bg=CARD, fg=TXT, font=("Noto Sans", 14, "bold"),
                           selectcolor="#e8e8ed", activebackground=CARD).pack(side="left")
            tk.Label(linha, text=desc, bg=CARD, fg=SUB,
                     font=("Noto Sans", 12)).pack(side="left", padx=10)
        tk.Frame(cartao3, bg=CARD, height=6).pack()

        self.status = tk.Label(principal, text="", bg=BG, fg=SUB, font=("Noto Sans", 12),
                               wraplength=560, justify="left")
        self.status.pack(anchor="w", padx=34, pady=(10, 4))
        botao = tk.Button(principal, text="Aplicar e Salvar", command=self.aplicar,
                          bg=AZUL, fg="white", font=("Noto Sans", 15, "bold"),
                          relief="flat", padx=26, pady=10, cursor="hand2",
                          activebackground="#0077ed", activeforeground="white")
        botao.pack(anchor="e", padx=34, pady=(2, 20))
        self._montar_pagina_fifa()
        self._montar_pagina_atualizacoes()
        self.mostrar_pagina(self.pagina_atual)

    def mostrar_pagina(self, pagina):
        self.pagina_atual = pagina
        paginas = {"geral": self.pagina_geral, "fifa": self.pagina_fifa,
                   "atualizacoes": self.pagina_atualizacoes}
        for nome, quadro in paginas.items():
            if nome == pagina:
                quadro.pack(fill="both", expand=True)
            else:
                quadro.pack_forget()

    def _versao_atual(self):
        for caminho in [os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "..", "version.json"),
                        os.path.expanduser("~/computador-retro/version.json")]:
            try:
                with open(caminho, encoding="utf-8") as f:
                    return json.load(f)["versao"]
            except Exception:
                continue
        return "?"

    def _montar_pagina_atualizacoes(self):
        p = self.pagina_atualizacoes
        tk.Label(p, text="Atualizações", bg=BG, fg=TXT,
                 font=("Noto Sans", 23, "bold")).pack(anchor="w", padx=34, pady=(20, 2))
        tk.Label(p, text="Toda vez que você ligar o PC, o sistema pesquisa o "
                         "repositório no GitHub e instala a versão mais recente.",
                 bg=BG, fg=SUB, font=("Noto Sans", 13), wraplength=540,
                 justify="left").pack(anchor="w", padx=34, pady=(0, 10))
        cartao = tk.Frame(p, bg=CARD, highlightbackground="#d9d9de",
                          highlightthickness=1)
        cartao.pack(fill="x", padx=34, pady=6)
        tk.Label(cartao, text=f"Versão atual: {self._versao_atual()}",
                 bg=CARD, fg=TXT, font=("Noto Sans", 16, "bold")).pack(
                     anchor="w", padx=22, pady=(12, 2))
        tk.Label(cartao, text="Repositório: github.com/programacaogu/computador-retro",
                 bg=CARD, fg=SUB, font=("Noto Sans", 12)).pack(anchor="w", padx=22)
        self.auto_update = tk.BooleanVar(
            value=bool(self.config_atual.get("atualizacoes_automaticas", True)))
        tk.Checkbutton(cartao, text="Atualizações automáticas ao ligar",
                       variable=self.auto_update, command=self._salvar_auto_update,
                       bg=CARD, fg=TXT, font=("Noto Sans", 14, "bold"),
                       selectcolor="#e8e8ed", activebackground=CARD).pack(
                           anchor="w", padx=22, pady=(10, 2))
        tk.Label(cartao, text="Ligado: ao entrar, ele procura versão nova e "
                              "instala sozinho, sem apagar seus jogos. "
                              "Desligado: só atualiza quando você mandar.",
                 bg=CARD, fg=SUB, font=("Noto Sans", 12), wraplength=520,
                 justify="left").pack(anchor="w", padx=22, pady=(0, 12))
        cartao2 = tk.Frame(p, bg=CARD, highlightbackground="#d9d9de",
                           highlightthickness=1)
        cartao2.pack(fill="x", padx=34, pady=6)
        self.status_update = tk.Label(cartao2, text=self._texto_status_update(),
                                      bg=CARD, fg=SUB, font=("Noto Sans", 12),
                                      wraplength=520, justify="left")
        self.status_update.pack(anchor="w", padx=22, pady=(12, 6))
        tk.Button(cartao2, text="Verificar agora", command=self._verificar_agora,
                  bg=AZUL, fg="white", font=("Noto Sans", 14, "bold"),
                  relief="flat", padx=22, pady=9, cursor="hand2",
                  activebackground="#0077ed", activeforeground="white").pack(
                      anchor="w", padx=22, pady=(2, 12))
        tk.Label(p, text="Se o repositório for privado, ele precisa de um token "
                         "somente leitura em ~/.config/computador-retro/github-token. "
                         "Se for público, funciona sem senha nenhuma.",
                 bg=BG, fg=SUB, font=("Noto Sans", 11), wraplength=540,
                 justify="left").pack(anchor="w", padx=34, pady=(8, 4))
        tk.Button(p, text="Voltar aos Ajustes",
                  command=lambda: self.mostrar_pagina("geral"),
                  bg=AZUL, fg="white", font=("Noto Sans", 14, "bold"),
                  relief="flat", padx=22, pady=9, cursor="hand2",
                  activebackground="#0077ed", activeforeground="white").pack(
                      anchor="e", padx=34, pady=(10, 20))

    def _texto_status_update(self):
        try:
            with open(os.path.join(CONFIG_DIR, "atualizacao-status.json"),
                      encoding="utf-8") as f:
                s = json.load(f)
            return (f"Última verificação: {s.get('ultima_verificacao', '—')}  •  "
                    f"resultado: {s.get('resultado', '—')}")
        except Exception:
            return "Ainda não houve verificação nesta instalação."

    def _salvar_auto_update(self):
        os.makedirs(CONFIG_DIR, exist_ok=True)
        dados = ler_config()
        dados["atualizacoes_automaticas"] = bool(self.auto_update.get())
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        self.config_atual = dados

    def _verificar_agora(self):
        self.status_update.config(text="Pesquisando o repositório no GitHub...")
        self.update_idletasks()
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "atualizar-sistema.sh")
        if not os.path.isfile(script):
            script = os.path.expanduser("~/computador-retro/atualizar-sistema.sh")
        try:
            saida = subprocess.run(["bash", script, "--check"],
                                   capture_output=True, text=True, timeout=90)
            texto = (saida.stdout or saida.stderr).strip().splitlines()
            self.status_update.config(
                text=texto[-1] if texto else self._texto_status_update())
        except Exception as erro:
            self.status_update.config(text=f"Não consegui verificar agora: {erro}")

    def _montar_pagina_fifa(self):
        p = self.pagina_fifa
        tk.Label(p, text="FIFA no Modo Game", bg=BG, fg=TXT,
                 font=("Noto Sans", 23, "bold")).pack(anchor="w", padx=34, pady=(20, 2))
        tk.Label(p, text="Qual FIFA abre com 2 GB de RAM e 4 GB de VRAM?",
                 bg=BG, fg=SUB, font=("Noto Sans", 13)).pack(anchor="w", padx=34, pady=(0, 10))
        destaque = tk.Frame(p, bg="#e9f9ee", highlightbackground="#b7e4c7",
                            highlightthickness=1)
        destaque.pack(fill="x", padx=34, pady=6)
        tk.Label(destaque, text="Resposta: FIFA 14 é o mais recente que abre "
                                "oficialmente com 2 GB de RAM.",
                 bg="#e9f9ee", fg=TXT, font=("Noto Sans", 15, "bold"),
                 wraplength=540, justify="left").pack(anchor="w", padx=22, pady=(12, 2))
        tk.Label(destaque, text="Os 4 GB de VRAM sobram: o gargalo é a RAM, "
                                "não a placa de vídeo. Nenhum jogo vem incluído.",
                 bg="#e9f9ee", fg=SUB, font=("Noto Sans", 12),
                 wraplength=540, justify="left").pack(anchor="w", padx=22, pady=(0, 12))
        cartao = tk.Frame(p, bg=CARD, highlightbackground="#d9d9de",
                          highlightthickness=1)
        cartao.pack(fill="x", padx=34, pady=6)
        tk.Label(cartao, text="Requisitos mínimos oficiais", bg=CARD, fg=TXT,
                 font=("Noto Sans", 16, "bold")).pack(anchor="w", padx=22, pady=(12, 6))
        linhas = [
            ("FIFA 14", "2 GB RAM • 256 MB de vídeo", "abre ✓"),
            ("FIFA 15 / 16", "4 GB RAM • GTX 650 / HD 5770", "só tentativa"),
            ("FIFA 17 a 20", "8 GB RAM", "não com 2 GB"),
            ("EA FC 24 / 25", "8 GB RAM • 4 GB VRAM", "VRAM ok, RAM não"),
        ]
        for jogo, req, veredito in linhas:
            linha = tk.Frame(cartao, bg=CARD); linha.pack(fill="x", padx=22, pady=3)
            tk.Label(linha, text=jogo, bg=CARD, fg=TXT, width=15, anchor="w",
                     font=("Noto Sans", 13, "bold")).pack(side="left")
            tk.Label(linha, text=req, bg=CARD, fg=SUB,
                     font=("Noto Sans", 12)).pack(side="left")
            tk.Label(linha, text=veredito, bg=CARD,
                     fg=VERDE if veredito == "abre ✓" else LARANJA,
                     font=("Noto Sans", 12, "bold")).pack(side="right")
        tk.Frame(cartao, bg=CARD, height=8).pack()
        cartao2 = tk.Frame(p, bg=CARD, highlightbackground="#d9d9de",
                           highlightthickness=1)
        cartao2.pack(fill="x", padx=34, pady=6)
        tk.Label(cartao2, text="E com memória virtual?", bg=CARD, fg=TXT,
                 font=("Noto Sans", 16, "bold")).pack(anchor="w", padx=22, pady=(12, 2))
        tk.Label(cartao2, text="2 GB RAM + 4 GB virtual: FIFA 15/16 talvez "
                               "abra no baixo, com engasgos. 2 GB + 8 GB "
                               "virtual = 10 GB no papel, cabe no requisito "
                               "de 8 GB do FIFA 17-20 e do FC 24/25, mas "
                               "virtual é bem mais lenta que RAM real: abrir "
                               "é possível, jogar liso não é garantido. Alvo "
                               "realista: FIFA 16 baixo; FIFA 17/18 720p "
                               "baixo é tentativa; FC pede CPU forte, "
                               "DirectX 12 e 100 GB.",
                 bg=CARD, fg=SUB, font=("Noto Sans", 11), wraplength=540,
                 justify="left").pack(anchor="w", padx=22, pady=(0, 10))
        voltar = tk.Button(p, text="Voltar aos Ajustes",
                           command=lambda: self.mostrar_pagina("geral"),
                           bg=AZUL, fg="white", font=("Noto Sans", 14, "bold"),
                           relief="flat", padx=22, pady=9, cursor="hand2",
                           activebackground="#0077ed", activeforeground="white")
        voltar.pack(anchor="e", padx=34, pady=(10, 20))

    def _barra(self, canvas, fracao, cor):
        largura = canvas.winfo_width()
        canvas.create_rectangle(0, 0, largura * min(fracao, 1), 12, fill=cor, outline="")

    def aplicar(self):
        os.makedirs(CONFIG_DIR, exist_ok=True)
        dados = ler_config()
        dados.update({"memoria_virtual_gb": self.vm.get(), "modo": self.modo.get(),
                      "configurado": True,
                      "atualizacoes_automaticas": bool(
                          getattr(self, "auto_update", tk.BooleanVar(value=True)).get())})
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        # arquivo de memoria virtual para o proximo login/boot
        with open(os.path.join(CONFIG_DIR, "memoria-virtual.conf"), "w", encoding="utf-8") as f:
            f.write(f"ZRAM_GB={self.vm.get()}\nSWAP_GB={self.vm.get()}\n")
        # aplica agora o que da: compositor e RetroArch, conforme o modo
        modo = self.modo.get()
        efeitos = {"desempenho": ("false", "100"), "visual": ("true", "92"),
                   "game": ("false", "100")}[modo]
        for prop, valor in [("/general/use_compositing", efeitos[0]),
                            ("/general/frame_opacity", efeitos[1])]:
            tipo = "bool" if valor in ("true", "false") else "int"
            subprocess.run(["xfconf-query", "-c", "xfwm4", "-p", prop,
                            "-n", "-t", tipo, "-s", valor],
                           capture_output=True, timeout=5)
        retro = os.path.expanduser("~/.config/retroarch")
        os.makedirs(retro, exist_ok=True)
        with open(os.path.join(retro, "modo.cfg"), "w", encoding="utf-8") as f:
            f.write("# Modo Game: scaling so se sobrar bastante RAM livre\n"
                    if modo == "game" else "# Modo normal\n")
            f.write('video_shader_enable = "false"\nvideo_threaded = "true"\n'
                    'audio_latency = "64"\n')
        nomes = {"desempenho": "Mais desempenho", "visual": "Mais visual",
                 "game": "Modo Game"}
        self.status.config(text=(
            f"Salvo: {str(self.vm.get()).replace('.', ',')} GB de memória virtual e "
            f"modo {nomes[modo]}. O modo já vale agora; a memória virtual nova "
            "entra no próximo login."))

if __name__ == "__main__":
    Ajustes(inicial="--inicial" in sys.argv,
            abrir_fifa="--fifa" in sys.argv,
            abrir_atualizacoes="--atualizacoes" in sys.argv).mainloop()
