#!/usr/bin/env python3
"""Ajustes v10 do Computador Retro, em portugues.

Visual delicado e arredondado, Liquid Glass de verdade (sliders,
switches e segmentados de vidro), menos cara de Linux. A barra
lateral so mostra o que funciona neste sistema: nada de Apple
Pencil, Celular, Acesso Pessoal, iCloud, Carteira/Apple Pay,
App Store, Siri ou saude da bateria (o UTM nao entrega a bateria
do iPad, entao nao ha de onde tirar esse numero).
"""
import hashlib, json, os, platform, shutil, subprocess, sys, time
import unicodedata
import tkinter as tk
try:
    from macbook import agora as _agora_demo, tema_tk, semaforo
except Exception:
    tema_tk=lambda r: r
    semaforo=None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liquid import BotaoPilula, CartaoVidro, SegmentadoVidro, SliderVidro, SwitchVidro

CONFIG_DIR = os.path.expanduser("~/.config/computador-retro")
CONFIG = os.path.join(CONFIG_DIR, "config.json")
PADRAO = {"memoria_virtual_gb": 4, "modo": "visual", "configurado": False,
          "atualizacoes_automaticas": True, "aparencia": "claro",
          "liquid_glass": "transparente", "tamanho_texto": 12,
          "ilha_dinamica": True, "ilha_tamanho": "normal",
          "ilha_posicao": "topo", "dock_visivel": True,
          "dock_tela_inicial": True}

def ler_config():
    dados = dict(PADRAO)
    try:
        with open(CONFIG, encoding="utf-8") as f:
            dados.update(json.load(f))
    except Exception:
        pass
    return dados

def salvar_config(dados):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

def sem_acento(texto):
    """Minusculas sem acento, para a busca achar 'Aparência'
    quando o Gustavo digita 'aparencia' (igual ao Spotlight)."""
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                   if not unicodedata.combining(c))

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

def rodar(cmd, timeout=6):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (r.stdout or "").strip()
    except Exception:
        return ""

def xfconf(canal, prop, valor):
    tipo = "bool" if valor in ("true", "false") else "int" if str(valor).isdigit() else "string"
    rodar(["xfconf-query", "-c", canal, "-p", prop, "-n", "-t", tipo, "-s", str(valor)], 4)

def versao_atual():
    for caminho in [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "version.json"),
                    os.path.expanduser("~/computador-retro/version.json")]:
        try:
            with open(caminho, encoding="utf-8") as f:
                return json.load(f)["versao"]
        except Exception:
            continue
    return "7.0.0"

def info_rede():
    rota = rodar(["ip", "route", "show", "default"])
    if rota:
        partes = rota.split()
        iface = partes[partes.index("dev") + 1] if "dev" in partes else "rede"
        return f"Conectado ({iface})"
    return "Sem conexão detectada"

def info_bateria():
    base = "/sys/class/power_supply"
    try:
        for nome in sorted(os.listdir(base)):
            if nome.startswith("BAT"):
                cap = open(os.path.join(base, nome, "capacity")).read().strip()
                estado = open(os.path.join(base, nome, "status")).read().strip()
                return f"{cap}% • {estado}"
    except Exception:
        pass
    return "Sem bateria neste aparelho"

def info_bluetooth():
    saida = rodar(["bluetoothctl", "show"])
    if "Powered: yes" in saida:
        return "Ligado"
    if saida:
        return "Desligado ou sem adaptador"
    return "Sem adaptador detectado no UTM"

# id, titulo, cor, descricao curta — SO o que funciona de verdade.
# Fora da lista (removidos na v9.3, nao existem neste sistema):
# Modo Aviao, Celular, Acesso Pessoal, Apple Pencil, Camera (ajustes),
# Siri e Inteligencia, iCloud, Carteira e Apple Pay, App Store,
# Tempo de Uso, Senhas do iCloud e saude da bateria.
def _tem_bateria():
    try:
        return any(n.startswith("BAT")
                   for n in os.listdir("/sys/class/power_supply"))
    except Exception:
        return False

SECOES = [
    ("conta", "Gustavo", "#8e8e93", "Conta e nome do aparelho"),
    ("wifi", "Wi-Fi", "#0a84ff", "Rede compartilhada do UTM"),
    ("bluetooth", "Bluetooth", "#0a84ff", "Acessórios sem fio"),
]
if _tem_bateria():
    SECOES.append(("bateria", "Bateria", "#30d158", "Nível e economia de energia"))
SECOES += [
    ("geral", "Geral", "#8e8e93", "Sobre, armazenamento, idioma e mais"),
    ("acessibilidade", "Acessibilidade", "#0a84ff", "Visão e movimento"),
    ("aparencia", "Aparência", "#bf5af2", "Claro, escuro e Liquid Glass"),
    ("controle", "Central de Controle", "#8e8e93", "Atalhos rápidos que funcionam"),
    ("tela", "Tela e Brilho", "#0a84ff", "Brilho e bloqueio automático"),
    ("inicio", "Tela de Início", "#bf5af2", "Ícones e dock"),
    ("ilha", "Ilha Dinâmica", "#1d1d1f", "Pílula preta menor no topo da tela"),
    ("airdrop", "AirDrop", "#0a84ff", "Enviar e receber pelo Wi-Fi (LocalSend)"),
    ("multitarefa", "Multitarefa e Gestos", "#8e8e93", "Janelas e Stage Manager"),
    ("busca", "Busca", "#8e8e93", "Spotlight com o Muse"),
    ("papel", "Papel de Parede", "#64d2ff", "Fundo da área de trabalho"),
    ("bloqueio", "Tela de Bloqueio", "#bf5af2", "Personalizar relógio, widgets e foto"),
    ("notificacoes", "Notificações", "#ff453a", "Avisos dos apps"),
    ("sons", "Sons", "#ff453a", "Volume e sons do sistema"),
    ("foco", "Foco", "#bf5af2", "Não perturbe"),
    ("codigo", "Código de Bloqueio", "#30d158", "Código deste sistema"),
    ("privacidade", "Privacidade e Segurança", "#0a84ff", "O que sai deste computador"),
    ("game", "Modo Game", "#30d158", "Jogos e FIFA"),
    ("apps", "Apps", "#8e8e93", "Aplicativos instalados"),
    ("memoria", "Memória Virtual", "#bf5af2", "0,5 a 16 GB"),
    ("desempenho", "Desempenho e Modos", "#ff9f0a", "Desempenho, visual ou game"),
    ("exe", "Programas de Windows (.exe)", "#0a84ff", "Wine: instalar e abrir .exe"),
    ("apk", "Apps Android (.apk)", "#34c759", "Waydroid: Android de verdade"),
    ("ipa", "Apps de iPhone (.ipa)", "#8e8e93", "Informações e como instalar no iPad"),
    ("atualizacoes", "Atualizações", "#0a84ff", "GitHub ao ligar"),
    ("exportar", "Exportar Configurações", "#30d158", "Salvar tudo num arquivo só"),
]

class Ajustes(tk.Tk):
    def __init__(self, inicial=False, abrir_fifa=False, abrir_atualizacoes=False, pagina=None):
        super().__init__(className="liquid-ajustes")
        try: tema_tk(self)
        except Exception: pass
        self.cfg = ler_config()
        self.inicial = inicial
        escuro = self.cfg.get("aparencia") == "escuro"
        self.BG = "#16161a" if escuro else "#f2f2f7"
        self.CARD = "#2c2c2e" if escuro else "#ffffff"
        self.LADO = "#1f1f24" if escuro else "#e9e9f2"
        self.TXT = "#f5f5f7" if escuro else "#1d1d1f"
        self.SUB = "#aeaeb2" if escuro else "#6e6e73"
        self.BORDA = "#3a3a42" if escuro else "#e4e4ee"
        self.AZUL = "#0a84ff"
        self.fonte = int(self.cfg.get("tamanho_texto", 12))
        self.title("Configuração Inicial" if inicial else "Ajustes")
        self.configure(bg=self.BG)
        self.geometry("1180x720+50+20")
        self.minsize(1020, 640)
        self.resizable(True, True)  # semaforo: verde de maximizar ativo
        self._montar_lateral()
        self.container = tk.Frame(self, bg=self.BG)
        self.container.pack(side="left", fill="both", expand=True)
        self.paginas = {}
        inicial_pagina = pagina or ("game" if abrir_fifa else
                                    "atualizacoes" if abrir_atualizacoes else "geral")
        self.mostrar(inicial_pagina)

    # ---------- lateral ----------
    def _montar_lateral(self):
        lado = tk.Frame(self, bg=self.LADO, width=272)
        lado.pack(side="left", fill="y"); lado.pack_propagate(False)
        # semaforo MacBook no topo da lateral (fechar/minimizar/zoom)
        if semaforo is not None:
            def _zoom():
                try:
                    self.attributes("-zoomed",
                                    not self.attributes("-zoomed"))
                except Exception:
                    self.geometry("1180x720+50+20")
            semaforo(lado, self.LADO, ao_fechar=self.destroy,
                     ao_minimizar=self.iconify,
                     ao_maximizar=_zoom).pack(anchor="w", padx=14,
                                              pady=(14, 2))
        tk.Label(lado, text="Ajustes", bg=self.LADO, fg=self.TXT,
                 font=("Noto Sans", 24, "bold")).pack(anchor="w", padx=22, pady=(6, 8))
        busca_fundo = tk.Canvas(lado, height=38, bg=self.LADO,
                                highlightthickness=0, bd=0)
        busca_fundo.pack(fill="x", padx=16, pady=(0, 12))
        self.busca = tk.Entry(busca_fundo, font=("Noto Sans", 12),
                              relief="flat", bg=self.CARD, fg=self.SUB,
                              insertbackground=self.TXT, bd=0,
                              highlightthickness=0)
        self.busca.insert(0, "Buscar")
        self.busca.bind("<FocusIn>", lambda e: self.busca.delete(0, "end")
                        if self.busca.get() == "Buscar" else None)
        def _desenhar_busca(e):
            # pilula + lupa + campo, redesenhados juntos (delete apaga tudo)
            busca_fundo.delete("all")
            __import__("liquid")._rr(busca_fundo, 1, 1, e.width - 1, 37, 18,
                                     fill=self.CARD, outline=self.BORDA)
            busca_fundo.create_text(20, 19, text="⌕", fill=self.SUB,
                                    font=("Noto Sans", 15, "bold"))
            busca_fundo.create_window(36, 19, window=self.busca,
                                      anchor="w", width=max(e.width - 48, 60),
                                      height=30)
        busca_fundo.bind("<Configure>", _desenhar_busca)
        self.busca.bind("<KeyRelease>", lambda e: self._filtrar())
        tela = tk.Canvas(lado, bg=self.LADO, highlightthickness=0, width=272)
        barra = tk.Scrollbar(lado, orient="vertical", command=tela.yview)
        self.lista = tk.Frame(tela, bg=self.LADO)
        self.lista.bind("<Configure>", lambda e: tela.configure(scrollregion=tela.bbox("all")))
        tela.create_window((0, 0), window=self.lista, anchor="nw", width=258)
        tela.configure(yscrollcommand=barra.set)
        tela.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        tela.bind_all("<MouseWheel>", lambda e: tela.yview_scroll(int(-e.delta / 120), "units"))
        self.linhas = {}
        self._linha_atual = None
        for sid, titulo, cor, _desc in SECOES:
            linha = tk.Canvas(self.lista, height=40, bg=self.LADO,
                              highlightthickness=0, bd=0, cursor="hand2")
            linha.pack(fill="x", padx=10, pady=1)
            linha._sid, linha._titulo, linha._cor = sid, titulo, cor
            linha.bind("<Button-1>", lambda e, s=sid: self.mostrar(s))
            linha.bind("<Configure>", lambda e, l=linha: self._desenhar_linha(l))
            self.linhas[sid] = linha

    def _desenhar_linha(self, linha):
        from liquid import _rr
        w = linha.winfo_width()
        if w < 60:
            return
        linha.delete("all")
        ativa = linha._sid == self._linha_atual
        if ativa:
            _rr(linha, 2, 3, w - 2, 37, 17, fill="#0a84ff", outline="")
            _rr(linha, 6, 4, w - 6, 16, 8, fill="#3d9bff", outline="")
        linha.create_oval(10, 7, 36, 33, fill=linha._cor,
                          outline="#ffffff" if ativa else "")
        linha.create_text(23, 20, text=linha._titulo[0], fill="white",
                          font=("Noto Sans", 12, "bold"))
        linha.create_text(46, 20, text=linha._titulo, anchor="w",
                          fill="white" if ativa else self.TXT,
                          font=("Noto Sans", 12, "bold" if ativa else "normal"))
        # setinha de navegacao a direita, igual aos Ajustes do MacBook
        linha.create_text(w - 16, 20, text="›", anchor="e",
                          fill="#ffffff" if ativa else self.SUB,
                          font=("Noto Sans", 16, "bold"))

    def _filtrar(self):
        termo = sem_acento(self.busca.get().strip())
        for sid, titulo, _c, desc in SECOES:
            if (termo in ("", "buscar") or termo in sem_acento(titulo)
                    or termo in sem_acento(desc)):
                self.linhas[sid].pack(fill="x", padx=10, pady=1)
            else:
                self.linhas[sid].pack_forget()

    # ---------- pecas ----------
    def _pagina(self, titulo, subtitulo=""):
        p = tk.Frame(self.container, bg=self.BG)
        tk.Label(p, text=titulo, bg=self.BG, fg=self.TXT,
                 font=("Noto Sans", 24, "bold")).pack(anchor="w", padx=32, pady=(22, 2))
        if subtitulo:
            tk.Label(p, text=subtitulo, bg=self.BG, fg=self.SUB,
                     font=("Noto Sans", self.fonte), wraplength=600,
                     justify="left").pack(anchor="w", padx=32, pady=(0, 10))
        corpo = tk.Frame(p, bg=self.BG)
        corpo.pack(fill="both", expand=True)
        return p, corpo

    def _cartao(self, pai, titulo=""):
        # fundo da pagina: o painel da tela de bloqueio usa BG tambem
        cartao = CartaoVidro(pai, self.BG, fundo=self.CARD, borda=self.BORDA,
                             sombra="#d5d5e2" if self.CARD == "#ffffff"
                             else "#101014")
        cartao.pack(fill="x", padx=32, pady=6)
        corpo = cartao.corpo
        if titulo:
            tk.Label(corpo, text=titulo, bg=self.CARD, fg=self.TXT,
                     font=("Noto Sans", 15, "bold")).pack(
                         anchor="w", padx=8, pady=(8, 4))
        return corpo

    def _texto(self, pai, texto, negrito=False, tamanho=None):
        tk.Label(pai, text=texto, bg=self.CARD, fg=self.TXT if negrito else self.SUB,
                 font=("Noto Sans", tamanho or self.fonte, "bold" if negrito else "normal"),
                 wraplength=590, justify="left").pack(anchor="w", padx=8, pady=3)

    def _info(self, pai, nome, valor):
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=8, pady=5)
        tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(side="left")
        tk.Label(linha, text=str(valor), bg=self.CARD, fg=self.SUB,
                 font=("Noto Sans", self.fonte)).pack(side="right")

    def _toggle(self, pai, chave, nome, desc="", padrao=False, ao_mudar=None):
        var = tk.BooleanVar(value=bool(self.cfg.get(chave, padrao)))
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=8, pady=5)
        caixa = tk.Frame(linha, bg=self.CARD); caixa.pack(side="left", fill="x", expand=True)
        tk.Label(caixa, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte), anchor="w").pack(anchor="w")
        if desc:
            tk.Label(caixa, text=desc, bg=self.CARD, fg=self.SUB,
                     font=("Noto Sans", 10), wraplength=470, justify="left",
                     anchor="w").pack(anchor="w")
        def mudou(ligado):
            var.set(ligado)
            self.cfg[chave] = bool(ligado); salvar_config(self.cfg)
            if ao_mudar:
                ao_mudar(bool(ligado))
        SwitchVidro(linha, self.CARD, ligado=bool(var.get()),
                    ao_mudar=mudou).pack(side="right", padx=(10, 2))
        return var

    def _radio(self, pai, chave, opcoes, ao_mudar=None):
        var = tk.StringVar(value=str(self.cfg.get(chave, opcoes[0][0])))
        def mudou(v):
            var.set(v)
            self.cfg[chave] = v; salvar_config(self.cfg)
            if ao_mudar:
                ao_mudar(v)
        seg = SegmentadoVidro(pai, self.CARD, opcoes,
                              escolhido=var.get(), ao_mudar=mudou)
        seg.pack(fill="x", padx=8, pady=7)
        return var

    def _botao(self, pai, nome, comando):
        BotaoPilula(pai, self.CARD, nome, comando,
                    cor=self.AZUL).pack(anchor="w", padx=8, pady=8)

    def _slider(self, pai, minimo, maximo, valor, ao_mudar):
        slider = SliderVidro(pai, self.CARD, minimo, maximo, valor,
                             ao_mudar=lambda v: ao_mudar(int(round(v))))
        slider.pack(fill="x", padx=4, pady=4)
        return slider

    # ---------- aplicar de verdade ----------
    def _aplicar_acessibilidade(self, _v=None):
        xfconf("xfwm4", "/general/use_compositing",
               "false" if self.cfg.get("reduzir_transparencia") else "true")
        xfconf("xsettings", "/Gtk/FontName",
               f"Noto Sans {14 if self.cfg.get('texto_negrito') else self.fonte}")
        xfconf("xfce4-desktop", "/desktop-icons/icon-size",
               "64" if self.cfg.get("zoom") else "48")

    def _aplicar_aparencia(self, _v=None):
        tema = "Materia-dark" if self.cfg.get("aparencia") == "escuro" else "Materia-light"
        xfconf("xsettings", "/Net/ThemeName", tema)
        tintado = self.cfg.get("liquid_glass") == "tingido"
        xfconf("xfwm4", "/general/frame_opacity", "100" if tintado else "92")

    def _aplicar_modo(self, modo):
        self.cfg["modo"] = modo; salvar_config(self.cfg)
        xfconf("xfwm4", "/general/use_compositing",
               "true" if modo == "visual" else "false")
        retro = os.path.expanduser("~/.config/retroarch"); os.makedirs(retro, exist_ok=True)
        with open(os.path.join(retro, "modo.cfg"), "w", encoding="utf-8") as f:
            f.write('video_shader_enable = "false"\nvideo_threaded = "true"\n'
                    'audio_latency = "64"\n')

    # ---------- paginas ----------
    def mostrar(self, sid):
        self._linha_atual = sid
        for linha in self.linhas.values():
            self._desenhar_linha(linha)
        for p in self.paginas.values():
            p.pack_forget()
        if sid not in self.paginas:
            self.paginas[sid] = self._construir(sid)
        self.paginas[sid].pack(fill="both", expand=True)

    def _construir(self, sid):
        titulo = dict((s[0], s[1]) for s in SECOES)[sid]
        desc = dict((s[0], s[3]) for s in SECOES)[sid]
        p, corpo = self._pagina(titulo, desc)
        metodo = getattr(self, f"_sec_{sid}", None)
        if metodo:
            metodo(corpo)
        else:
            cartao = self._cartao(corpo)
            self._texto(cartao, desc)
            tk.Frame(cartao, bg=self.CARD, height=8).pack()
        return p

    def _sec_conta(self, corpo):
        c = self._cartao(corpo, "Gustavo")
        self._info(c, "Nome do aparelho", "Computador Retrô")
        self._info(c, "Usuário", os.environ.get("USER", "gustavo"))
        self._info(c, "Versão do sistema", versao_atual())
        self._texto(c, "Atualizações vêm do repositório "
                       "programacaogu/computador-retro no GitHub.")
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_wifi(self, corpo):
        c = self._cartao(corpo, "Rede")
        self._info(c, "Estado", info_rede())
        self._texto(c, "O Wi-Fi de verdade é o do iPad; o UTM entrega a "
                       "internet pra máquina pela rede compartilhada. "
                       "Pra trocar de rede, é nos Ajustes do iPad.")
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_bluetooth(self, corpo):
        c = self._cartao(corpo)
        self._info(c, "Estado", info_bluetooth())
        self._texto(c, "Acessórios Bluetooth se conectam pelo iPad; dentro "
                       "do UTM eles aparecem como teclado/mouse comuns.")
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_bateria(self, corpo):
        c = self._cartao(corpo)
        self._info(c, "Nível", info_bateria())
        self._toggle(c, "economia_energia", "Modo de Economia de Energia",
                     "Reduz efeitos para gastar menos.")
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_geral(self, corpo):
        uso = shutil.disk_usage("/")
        mem = memoria()
        c = self._cartao(corpo, "Sobre")
        self._info(c, "Nome", "Computador Retrô")
        self._info(c, "Versão", versao_atual())
        self._info(c, "Arquitetura", platform.machine())
        self._info(c, "Sistema", "Computador Retrô")
        self._info(c, "RAM", gb(mem.get("MemTotal", 0)))
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Armazenamento")
        self._info(c2, "Usado", f"{gb(uso.used)} de {gb(uso.total)}")
        self._info(c2, "Livre", gb(uso.free))
        barra = tk.Canvas(c2, height=16, bg=self.CARD, highlightthickness=0)
        barra.pack(fill="x", padx=8, pady=8)
        def _desenhar_barra():
            from liquid import _rr
            w = barra.winfo_width()
            _rr(barra, 1, 3, w - 1, 13, 5, fill="#e4e4ec", outline="")
            _rr(barra, 1, 3, max(12, w * uso.used / max(uso.total, 1)), 13, 5,
                fill=self.AZUL, outline="")
        barra.bind("<Configure>", lambda e: _desenhar_barra())
        c3 = self._cartao(corpo, "Idioma, data e teclado")
        self._info(c3, "Idioma e região", "Português (Brasil)")
        self._info(c3, "Data e hora", _agora_demo().strftime("%d/%m/%Y %H:%M"))
        self._radio(c3, "teclado", [("br", "Português (BR)"), ("us", "Inglês (EUA)"),
                                    ("es", "Espanhol")],
                    lambda v: rodar(["setxkbmap", v]))
        c4 = self._cartao(corpo, "Atualizações")
        self._info(c4, "Atualização de Software", "Seção Atualizações")
        self._info(c4, "Repositório", "programacaogu/computador-retro")
        tk.Frame(c4, bg=self.CARD, height=6).pack()

    def _sec_acessibilidade(self, corpo):
        c = self._cartao(corpo, "Visão")
        self._toggle(c, "zoom", "Zoom", "Ícones maiores na área de trabalho.",
                     ao_mudar=self._aplicar_acessibilidade)
        self._toggle(c, "reduzir_transparencia", "Reduzir Transparência",
                     "Desliga o compositor e os efeitos de vidro.",
                     ao_mudar=self._aplicar_acessibilidade)
        self._toggle(c, "texto_negrito", "Texto em Negrito",
                     "Fonte maior e mais forte.",
                     ao_mudar=self._aplicar_acessibilidade)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_aparencia(self, corpo):
        c = self._cartao(corpo, "Aparência")
        self._radio(c, "aparencia", [("claro", "Claro"), ("escuro", "Escuro")],
                    self._aplicar_aparencia)
        self._texto(c, "Reabra os Ajustes para a janela inteira trocar de tema.")
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Liquid Glass")
        self._radio(c2, "liquid_glass",
                    [("transparente", "Transparente"), ("tingido", "Tingido")],
                    self._aplicar_aparencia)
        self._texto(c2, "Transparente: vidro leve e claro. Tingido: vidro mais "
                        "fechado e fácil de ler, igual ao iPadOS 26.1.")
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(corpo, "Tamanho do texto")
        self._radio(c3, "tamanho_texto", [("11", "Pequeno"), ("12", "Normal"),
                                          ("14", "Grande")],
                    lambda v: self.cfg.update(tamanho_texto=int(v)))
        tk.Frame(c3, bg=self.CARD, height=6).pack()

    def _sec_controle(self, corpo):
        c = self._cartao(corpo, "Atalhos rápidos")
        self._botao(c, "Abrir Spotlight", self._abrir_spotlight)
        self._toggle(c, "foco", "Não Perturbe", "Silencia as notificações.",
                     ao_mudar=lambda v: xfconf("xfce4-notifyd",
                                               "/do-not-disturb",
                                               "true" if v else "false"))
        self._texto(c, "Brilho fica em Tela e Brilho; volume fica em Sons.")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_tela(self, corpo):
        c = self._cartao(corpo, "Brilho")
        def mudou(v):
            self.cfg["brilho"] = v; salvar_config(self.cfg)
            saida = rodar(["xrandr", "--query"])
            for linha in saida.splitlines():
                if " connected" in linha:
                    rodar(["xrandr", "--output", linha.split()[0],
                           "--brightness", str(max(v, 20) / 100)])
                    break
        self._slider(c, 20, 100, int(self.cfg.get("brilho", 90)), mudou)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Liquid Glass e bloqueio")
        self._radio(c2, "liquid_glass",
                    [("transparente", "Transparente"), ("tingido", "Tingido")],
                    self._aplicar_aparencia)
        self._radio(c2, "bloqueio_auto", [("nunca", "Bloqueio: Nunca"),
                                          ("2", "2 minutos"), ("5", "5 minutos"),
                                          ("15", "15 minutos")])
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_inicio(self, corpo):
        c = self._cartao(corpo, "Tela de Início e Biblioteca de Apps")
        self._toggle(c, "icones_grandes", "Ícones grandes", "Dock e área de trabalho.",
                     True, lambda v: xfconf("xfce4-desktop",
                                           "/desktop-icons/icon-size",
                                           "64" if v else "48"))
        self._toggle(c, "dock_visivel", "Mostrar Dock", "Dock Liquid Glass embaixo.",
                     True, self._aplicar_dock)
        self._toggle(c, "dock_tela_inicial", "Manter a Dock visível na tela inicial",
                     "Dock aberta no desktop; esconde quando um app abre "
                     "(maximizado, tela cheia ou janela aberta) e volta "
                     "ao fechar. Desligado: só aparece com o mouse bem "
                     "embaixo, como antes.", True, self._aplicar_dock)
        self._toggle(c, "biblioteca_apps", "Biblioteca de Apps",
                     "Apps organizados por categoria, estilo App Library.", True)
        tk.Frame(c, bg=self.CARD, height=6).pack()


    def _aplicar_dock(self, _ligado=None):
        # o vigia le o config.json a cada 0,6s; aqui so garantimos que
        # ele esta rodando (se tiver morrido, sobe de novo) e forcamos
        # uma passada imediata pra Dock reagir na hora ao toggle.
        vigia = os.path.join(self._proj(), "apps", "dock_vigia.py")
        try:
            subprocess.Popen(["python3", vigia, "--once"],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
            vivo = subprocess.run(["pgrep", "-f", "apps/dock_vigia.py$"],
                                  capture_output=True).returncode == 0
            if not vivo:
                subprocess.Popen(["python3", vigia],
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL,
                                 start_new_session=True)
        except Exception:
            pass

    def _sec_ilha(self, corpo):
        c = self._cartao(corpo, "Ilha Dinâmica")
        self._toggle(c, "ilha_dinamica", "Ilha Dinâmica",
                     "Pílula preta menor no topo, onde ficava a faixa "
                     "branca: só preta, sem câmera e sem relógio. "
                     "Expande para notificações, música, timer, "
                     "Muse e progresso do AirDrop. Desligue aqui.", True,
                     ao_mudar=self._aplicar_ilha)
        self._radio(c, "ilha_tamanho",
                    [("pequena", "Pequena"), ("normal", "Normal"),
                     ("grande", "Grande")], lambda _v: self._aplicar_ilha(True))
        self._radio(c, "ilha_posicao",
                    [("topo", "No topo"), ("baixo", "Embaixo")],
                    lambda _v: self._aplicar_ilha(True))
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Testar")
        self._botao(c2, "Testar notificação", lambda: self._ilha_evento(
            "notificar", "Lembrete", "Hora de testar a Ilha Dinâmica"))
        self._botao(c2, "Testar música", lambda: self._ilha_evento(
            "musica", "Tocando agora", "Sua música favorita"))
        self._botao(c2, "Testar AirDrop", lambda: self._ilha_evento(
            "airdrop", "65", "foto.jpg"))
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _aplicar_ilha(self, ligado):
        # reinicia a ilha com a nova configuracao (ou desliga de vez)
        subprocess.run(["pkill", "-f", "apps/ilha.py"], capture_output=True)
        if ligado and self.cfg.get("ilha_dinamica", True):
            subprocess.Popen(["python3", os.path.join(
                self._proj(), "apps", "ilha.py")],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True)

    def _ilha_evento(self, *args):
        if self.cfg.get("ilha_dinamica", True):
            subprocess.Popen(["python3", os.path.join(
                self._proj(), "apps", "ilha.py")] + list(args))

    def _sec_airdrop(self, corpo):
        c = self._cartao(corpo, "AirDrop pelo Wi-Fi")
        self._info(c, "Como funciona", "LocalSend (gratuito, código aberto)")
        self._info(c, "Nome deste aparelho", "Computador Retrô")
        self._info(c, "Recebidos em", "Downloads/AirDrop")
        self._texto(c, "O AirDrop nativo da Apple usa um protocolo fechado "
                       "que não conversa com outros sistemas "
                       "— nenhum sistema fora da Apple consegue usar ele. "
                       "O jeito de verdade é o LocalSend: instale o app "
                       "gratuito no iPhone/iPad, abra os dois no mesmo "
                       "Wi-Fi e eles se enxergam para enviar e receber "
                       "arquivos, com o progresso na Ilha Dinâmica.",
                    tamanho=11)
        self._botao(c, "Abrir o AirDrop", lambda: subprocess.Popen(
            ["python3", os.path.join(self._proj(), "apps", "airdrop.py")]))
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_multitarefa(self, corpo):
        c = self._cartao(corpo, "Multitarefa e Gestos")
        self._radio(c, "multitarefa",
                    [("janelas", "Apps em Janelas"), ("tela_cheia", "Tela Cheia"),
                     ("stage", "Stage Manager")],
                    lambda v: xfconf("xfwm4", "/general/workspace_count",
                                     "4" if v == "stage" else "2"))
        self._toggle(c, "gestos", "Gestos", "Gestos de janela quando o app aceita.", True)
        self._texto(c, "Stage Manager aqui usa áreas de trabalho extras para "
                        "agrupar janelas, no espírito do iPadOS.")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_busca(self, corpo):
        c = self._cartao(corpo, "Busca / Spotlight")
        self._toggle(c, "spotlight", "Spotlight", "Ctrl+Espaço abre o painel escorado na lateral, com o Muse agente.", True)
        self._toggle(c, "busca_apps", "Mostrar Apps na Busca", padrao=True)
        self._toggle(c, "busca_arquivos", "Mostrar Arquivos na Busca", padrao=True)
        self._botao(c, "Abrir Spotlight agora", self._abrir_spotlight)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_papel(self, corpo):
        c = self._cartao(corpo, "Papel de Parede")
        pastas = [os.path.expanduser("~/Pictures"), "/usr/share/backgrounds"]
        imagens = []
        for pasta in pastas:
            try:
                for nome in sorted(os.listdir(pasta)):
                    if nome.lower().endswith((".png", ".jpg", ".jpeg")):
                        imagens.append(os.path.join(pasta, nome))
            except Exception:
                pass
        if not imagens:
            self._texto(c, "Nenhum papel de parede encontrado ainda. Rode o "
                           "gerador Liquid Glass do projeto ou coloque imagens "
                           "em ~/Pictures.")
        for caminho in imagens[:8]:
            def aplicar(p=caminho):
                self.cfg["papel_parede"] = p; salvar_config(self.cfg)
                for monitor in ("monitor0", "monitor1", "monitorVirtual-1"):
                    xfconf("xfce4-desktop",
                           f"/backdrop/screen0/{monitor}/workspace0/last-image", p)
            self._botao(c, os.path.basename(caminho), aplicar)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_notificacoes(self, corpo):
        c = self._cartao(corpo, "Notificações")
        self._toggle(c, "notificacoes", "Permitir Notificações", padrao=True,
                     ao_mudar=lambda v: xfconf("xfce4-notifyd", "/do-not-disturb",
                                               "false" if v else "true"))
        self._toggle(c, "notif_som", "Som das Notificações", padrao=True)
        self._toggle(c, "notif_tela_bloqueio", "Mostrar na Tela de Bloqueio", padrao=True)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_sons(self, corpo):
        c = self._cartao(corpo, "Volume")
        def mudou(v):
            self.cfg["volume"] = v; salvar_config(self.cfg)
            rodar(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{v}%"])
            rodar(["amixer", "sset", "Master", f"{v}%"])
        self._slider(c, 0, 100, int(self.cfg.get("volume", 70)), mudou)
        self._toggle(c, "sons_sistema", "Sons do Sistema", padrao=True)
        self._toggle(c, "som_teclado", "Som do Teclado")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_foco(self, corpo):
        c = self._cartao(corpo, "Foco")
        self._toggle(c, "foco", "Não Perturbe", "Silencia notificações.",
                     ao_mudar=lambda v: xfconf("xfce4-notifyd", "/do-not-disturb",
                                               "true" if v else "false"))
        self._radio(c, "foco_modo", [("pessoal", "Pessoal"), ("trabalho", "Trabalho"),
                                     ("sono", "Sono"), ("jogo", "Jogo")])
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_codigo(self, corpo):
        c = self._cartao(corpo, "Código de Bloqueio")
        self._texto(c, "Código deste sistema, guardado com hash — nunca o "
                       "código puro. (Face ID é do iPad e não entra no UTM, "
                       "por isso não tem botão dele aqui.)")
        entrada = tk.Entry(c, show="•", font=("Noto Sans", 14), relief="flat",
                           bg=self.BG, fg=self.TXT)
        from liquid import somente_numeros
        somente_numeros(entrada)  # senha so pode numeros (v10.6)
        entrada.pack(fill="x", padx=8, pady=8, ipady=7)
        tk.Label(c, text="Só números (0 a 9), pelo menos 4.",
                 bg=self.CARD, fg=self.SUB,
                 font=("Noto Sans", 11)).pack(anchor="w", padx=20)
        estado = tk.Label(c, text="Código já definido." if self.cfg.get("codigo_hash")
                          else "Nenhum código definido.", bg=self.CARD, fg=self.SUB,
                          font=("Noto Sans", 11))
        estado.pack(anchor="w", padx=20)
        def definir():
            codigo = entrada.get().strip()
            if not codigo.isdigit() or len(codigo) < 4:
                estado.config(text="Use pelo menos 4 números, só números.")
                return
            self.cfg["codigo_hash"] = hashlib.sha256(codigo.encode()).hexdigest()
            salvar_config(self.cfg); entrada.delete(0, "end")
            estado.config(text="Código salvo.")
        self._botao(c, "Definir código", definir)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_privacidade(self, corpo):
        c = self._cartao(corpo, "Privacidade e Segurança")
        self._texto(c, "Nada é enviado para fora: o sistema só pesquisa o "
                       "repositório no GitHub para atualizar. Câmera, "
                       "microfone e localização são do iPad e não entram "
                       "no UTM — por isso não há permissões falsas aqui.")
        self._info(c, "Atualizações", "GitHub (programacaogu/computador-retro)")
        self._info(c, "Suas configurações", "Ficam neste computador")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_game(self, corpo):
        c = self._cartao(corpo, "Modo Game")
        self._radio(c, "modo", [("desempenho", "Desempenho"), ("visual", "Visual"),
                                ("game", "Modo Game")], self._aplicar_modo)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "FIFA com 2 GB de RAM e 4 GB de VRAM")
        self._texto(c2, "Resposta: FIFA 14 é o mais recente que abre oficialmente "
                        "com 2 GB de RAM. FIFA 15/16 pedem 4 GB; com memória "
                        "virtual talvez abram no baixo. FIFA 17 a 20 e EA FC "
                        "24/25 pedem 8 GB de RAM. Nenhum jogo vem incluído.",
                    tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_apps(self, corpo):
        c = self._cartao(corpo, "Aplicativos instalados")
        nomes = []
        try:
            for nome in sorted(os.listdir("/usr/share/applications")):
                if nome.endswith(".desktop"):
                    nomes.append(nome[:-8])
        except Exception:
            pass
        if not nomes:
            nomes = ["calculadora", "ajustes", "lembretes", "retroarch"]
        for nome in nomes[:10]:
            self._info(c, nome, "instalado")
        self._texto(c, "Pra ver todos com ícone, abra a Biblioteca de "
                       "Aplicativos na dock.")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_memoria(self, corpo):
        mem = memoria()
        c = self._cartao(corpo, "Memória Virtual")
        self._info(c, "RAM", gb(mem.get("MemTotal", 0)))
        self._info(c, "Memória virtual atual", gb(mem.get("SwapTotal", 0)))
        self._texto(c, "Pode ir até 16 GB: 2 GB de RAM + 16 GB virtual = 18 GB "
                       "de capacidade, mas virtual é bem mais lenta que RAM de "
                       "verdade e ocupa disco. O ponto ideal é 4 a 8 GB. "
                       "Vale no próximo login.", tamanho=11)
        def mudou(v):
            v = float(v)
            self.cfg["memoria_virtual_gb"] = v; salvar_config(self.cfg)
            with open(os.path.join(CONFIG_DIR, "memoria-virtual.conf"),
                      "w", encoding="utf-8") as f:
                f.write(f"ZRAM_GB={v}\nSWAP_GB={v}\n")
        SegmentadoVidro(
            c, self.CARD,
            [(str(v), f"{str(v).replace('.', ',')} GB")
             for v in (0.5, 1, 2, 4, 8, 16)],
            escolhido=str(float(self.cfg.get("memoria_virtual_gb", 4))),
            ao_mudar=mudou).pack(fill="x", padx=8, pady=7)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_desempenho(self, corpo):
        c = self._cartao(corpo, "Modo de Uso")
        self._radio(c, "modo", [("desempenho", "Mais desempenho"),
                                ("visual", "Mais visual"), ("game", "Modo Game")],
                    self._aplicar_modo)
        self._texto(c, "Desempenho: menos efeito, mais RAM livre. Visual: Liquid "
                        "Glass completo. Game: emulador em primeiro lugar, "
                        "scaling só se sobrar bastante RAM.")
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Leveza v7")
        self._toggle(c2, "servicos_leves", "Serviços leves",
                     "Bluetooth, impressão e afins desligados.", True)
        self._toggle(c2, "cache_apps", "Aquecer cache dos apps",
                     "Apps principais abrem mais rápido.", True)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_apk(self, corpo):
        c = self._cartao(corpo, "Apps Android (.apk)")
        tem = shutil.which("waydroid")
        self._info(c, "Suporte a .apk",
                   "Waydroid instalado" if tem else "Ainda não instalado")
        try:
            import android as _android
            self._info(c, "Google Play Services",
                       _android.estado_play_services())
        except Exception:
            self._info(c, "Google Play Services", "instalador pronto")
        self._texto(c, "O Android roda pelo Waydroid, um Android de "
                       "verdade em container. Depois de instalar, clicar "
                       "num .apk instala e abre o app. No UTM SE do iPad "
                       "o kernel pode não ter o módulo que o Android "
                       "precisa; num computador comum costuma funcionar.",
                    tamanho=11)
        self._botao(c, "Abrir Apps Android (.apk)",
                    lambda: subprocess.Popen(
                        ["python3", os.path.join(self._proj(), "apps",
                                                 "android.py"), "apk"]))
        def _play():
            script = os.path.join(self._proj(), "instalar-android.sh")
            if shutil.which("xfce4-terminal"):
                subprocess.Popen(["xfce4-terminal", "--hold", "-e",
                                  f"bash {script} --play-services"])
            else:
                subprocess.Popen(["bash", script, "--play-services"])
        self._botao(c, "Instalar Google Play Services", _play)
        self._texto(c, "O Play Services (e a Play Store) vêm na imagem "
                       "GAPPS oficial do Waydroid. Depois de instalar, "
                       "o Google pede para registrar o aparelho em "
                       "google.com/android/uncertified — o instalador "
                       "mostra o código. No UTM SE do iPad pode não "
                       "rodar se o kernel não tiver o módulo binder.",
                    tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_ipa(self, corpo):
        c = self._cartao(corpo, "Apps de iPhone (.ipa)")
        self._info(c, "Suporte a .ipa", "Só informações do arquivo")
        self._texto(c, "App de iPhone/iPad não roda neste sistema: o iOS "
                       "é fechado e não existe emulador dele pra este sistema "
                       "nem pro UTM. Aqui você vê nome, versão e ícone "
                       "do .ipa e aprende a instalar no aparelho de "
                       "verdade com AltStore ou SideStore, grátis.",
                    tamanho=11)
        self._botao(c, "Abrir Apps de iPhone (.ipa)",
                    lambda: subprocess.Popen(
                        ["python3", os.path.join(self._proj(), "apps",
                                                 "android.py"), "ipa"]))
        tk.Frame(c, bg=self.CARD, height=6).pack()


    def _sec_exe(self, corpo):
        c = self._cartao(corpo, "Programas de Windows (.exe)")
        wine = shutil.which("wine") or shutil.which("wine64") or (
            "/usr/lib/wine/wine64" if os.path.exists("/usr/lib/wine/wine64")
            else None)
        versao = ""
        for candidato in ("/usr/lib/wine/wine64", "wine64", "wine"):
            versao = rodar([candidato, "--version"], 10)
            if versao:
                break
        self._info(c, "Suporte a .exe",
                   f"Instalado ({versao})" if wine else "Ainda não instalado")
        self._info(c, "Arquitetura", platform.machine())
        self._texto(c, "O detalhe que faz funcionar: o Wine traduz o Windows "
                       "para este sistema, e precisa das duas partes juntas: "
                       "o programa e o instalador (quase sempre 32-bit). "
                       "Num PC/Codespaces x86_64 muitos .exe rodam de "
                       "verdade — provado instalando o 7-Zip oficial. "
                       "No UTM SE do iPad (ARM64) o .exe de PC ainda "
                       "precisa de tradução de processador (box64/Hangover): "
                       "programa simples tem chance, mais lento; jogo "
                       "pesado tipo FIFA não vem incluído e continua "
                       "improvável no iPad.", tamanho=11)
        self.estado_exe = tk.Label(c, text="", bg=self.CARD, fg=self.SUB,
                                   font=("Noto Sans", 11), wraplength=590,
                                   justify="left")
        self.estado_exe.pack(anchor="w", padx=8, pady=6)
        self._botao(c, "Instalar suporte a .exe", self._instalar_exe)
        self._botao(c, "Abrir o Canva (app)", self._abrir_canva)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _instalar_exe(self):
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "instalar-exe.sh")
        if not os.path.isfile(script):
            script = os.path.expanduser("~/computador-retro/instalar-exe.sh")
        self.estado_exe.config(
            text="Instalando o Wine... isso leva alguns minutos e precisa "
                 "de internet. Não feche esta janela.")
        self.update_idletasks()
        try:
            if shutil.which("xfce4-terminal"):
                subprocess.Popen(["xfce4-terminal", "--hold", "-e",
                                  f"bash {script}"])
                self.estado_exe.config(
                    text="A instalação abriu numa janela. Quando terminar, "
                         "clique num .exe ou rode ./abrir-exe programa.exe")
            else:
                r = subprocess.run(["bash", script], capture_output=True,
                                   text=True, timeout=1800)
                linhas = (r.stdout or r.stderr).strip().splitlines()
                self.estado_exe.config(
                    text=linhas[-1] if linhas else "Instalação concluída.")
        except Exception as erro:
            self.estado_exe.config(text=f"Não consegui instalar agora: {erro}")

    def _abrir_canva(self):
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "abrir-canva")
        if not os.path.isfile(script):
            script = os.path.expanduser("~/computador-retro/abrir-canva")
        if os.path.isfile(script):
            subprocess.Popen(["bash", script])
            self.estado_exe.config(
                text="Abrindo o Canva como app, em janela própria. "
                     "Entre com sua conta para ver seus designs.")
            return
        for navegador in ("falkon", "chromium", "chromium-browser",
                          "google-chrome", "firefox"):
            if shutil.which(navegador):
                subprocess.Popen([navegador, "https://www.canva.com/pt_br/"])
                self.estado_exe.config(
                    text="Abrindo o Canva no navegador. Entre com sua conta "
                         "para ver seus designs.")
                return
        self.estado_exe.config(text="Nenhum navegador encontrado.")


    def _proj(self):
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def _abrir_spotlight(self):
        subprocess.Popen(["python3", os.path.join(
            self._proj(), "apps", "apps_v9.py"), "spotlight"])

    # ---------- Exportar / Importar configuracoes ----------
    def _sec_exportar(self, corpo):
        c = self._cartao(corpo, "Exportar todas as configurações")
        self._texto(c, "Configure o sistema do seu jeito e exporte tudo "
                       "num arquivo só: papel de parede (a imagem vai "
                       "dentro), dock, ícones, tela de bloqueio, "
                       "aparência, memória virtual, modos e o Muse. "
                       "Senhas e chaves de API NUNCA entram no arquivo. "
                       "Depois é só mandar esse arquivo aqui no chat "
                       "pra ele virar o padrão do sistema.", tamanho=11)
        self.estado_export = tk.Label(c, text="", bg=self.CARD, fg=self.SUB,
                                      font=("Noto Sans", 11), wraplength=590,
                                      justify="left")
        self.estado_export.pack(anchor="w", padx=8, pady=6)
        self._botao(c, "Exportar configurações…", self._exportar)
        self._botao(c, "Importar configurações…", self._importar)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "O que vai dentro do arquivo")
        for item in ["manifest.json — o que é o arquivo",
                     "config.json — aparência, memória virtual, modos, dock e apps",
                     "muse.json — modo do agente (sem a chave)",
                     "tela-bloqueio.json — relógio, widgets, nome e foto",
                     "papel-de-parede.jpg — a imagem do fundo",
                     "foto-usuario — sua foto, se tiver"]:
            self._info(c2, item.split(" — ")[0], item.split(" — ")[1])
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _modulo_config(self):
        import importlib.util
        caminho = os.path.join(self._proj(), "apps", "configuracoes.py")
        spec = importlib.util.spec_from_file_location("configuracoes", caminho)
        modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo)
        return modulo

    def _exportar(self):
        from tkinter import filedialog
        destino = filedialog.asksaveasfilename(
            title="Exportar configurações", defaultextension=".zip",
            initialfile="computador-retro-configuracoes.zip",
            initialdir=os.path.expanduser("~/Downloads"),
            filetypes=[("Configurações do Computador Retrô", "*.zip")])
        if not destino:
            return
        try:
            r = self._modulo_config().exportar(destino)
            self.estado_export.config(
                text=f"Exportado! {os.path.basename(destino)} "
                     f"({r['tamanho']} bytes) com: {', '.join(r['conteudo'])}. "
                     "Manda esse arquivo aqui no chat pra virar o padrão.")
        except Exception as erro:
            self.estado_export.config(text=f"Não consegui exportar: {erro}")

    def _importar(self):
        from tkinter import filedialog
        origem = filedialog.askopenfilename(
            title="Importar configurações",
            initialdir=os.path.expanduser("~/Downloads"),
            filetypes=[("Configurações do Computador Retrô", "*.zip")])
        if not origem:
            return
        try:
            self._modulo_config().importar(origem)
            self.cfg = ler_config()
            self.estado_export.config(
                text="Configurações importadas e aplicadas! Papel de "
                     "parede, dock, tela de bloqueio e o resto já estão "
                     "do jeito do arquivo.")
        except Exception as erro:
            self.estado_export.config(text=f"Não consegui importar: {erro}")

    # ---------- Personalizar tela de bloqueio ----------
    def _sec_bloqueio(self, corpo):
        modulo = self._modulo_config()
        self.bloq = modulo.ler_bloqueio()
        # previa estilo Mac/iPhone
        previa = tk.Canvas(corpo, width=300, height=430, bg="#06121f",
                           highlightthickness=1, highlightbackground=self.BORDA)
        previa.pack(side="left", padx=(32, 10), pady=8, anchor="n")
        self.previa_bloq = previa
        painel = tk.Frame(corpo, bg=self.BG)
        painel.pack(side="left", fill="both", expand=True)
        c = self._cartao(painel, "Relógio")
        self._radio_bloq(c, "relogio_estilo",
                         [("classico", "Clássico"), ("fino", "Fino"),
                          ("negrito", "Negrito"), ("arredondado", "Arredondado")])
        self._radio_bloq(c, "relogio_cor",
                         [("#ffffff", "Branco"), ("#ffe9a8", "Dourado"),
                          ("#a8e6ff", "Azul gelo"), ("#ffb3d9", "Rosa")])
        self._escala_bloq(c, "relogio_tamanho", "Tamanho do relógio", 56, 130)
        self._radio_bloq(c, "data_formato",
                         [("completa", "Data completa"), ("curta", "Data curta"),
                          ("sem_data", "Sem data")])
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(painel, "Widgets e usuário")
        for chave, nome in [("widget_clima", "Clima"),
                            ("widget_bateria", "Bateria"),
                            ("widget_calendario", "Calendário")]:
            self._toggle_bloq(c2, chave, nome)
        linha = tk.Frame(c2, bg=self.CARD); linha.pack(fill="x", padx=8, pady=6)
        tk.Label(linha, text="Seu nome", bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(side="left")
        nome = tk.Entry(linha, font=("Noto Sans", self.fonte), relief="flat",
                        bg=self.BG, fg=self.TXT, width=18)
        nome.pack(side="right", ipady=5); nome.insert(0, self.bloq.get("nome", "Gustavo"))
        nome.bind("<KeyRelease>", lambda e: self._bloq_mudou("nome", nome.get()))
        self._botao(c2, "Escolher minha foto…", self._foto_bloqueio)
        self._botao(c2, "Escolher papel de parede…", self._papel_bloqueio)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(painel, "Fundo")
        self._escala_bloq(c3, "desfoque", "Desfoque do fundo", 0, 30)
        self._escala_bloq(c3, "escurecer", "Escurecer o fundo (%)", 0, 80)
        self._botao(c3, "Aplicar e ver a tela de bloqueio", self._aplicar_bloqueio)
        tk.Frame(c3, bg=self.CARD, height=6).pack()
        self._desenhar_previa()

    def _bloq_mudou(self, chave, valor):
        self.bloq[chave] = valor
        self._modulo_config().salvar_bloqueio(self.bloq)
        self._desenhar_previa()

    def _radio_bloq(self, pai, chave, opcoes):
        SegmentadoVidro(pai, self.CARD, opcoes,
                        escolhido=str(self.bloq.get(chave, opcoes[0][0])),
                        ao_mudar=lambda v: self._bloq_mudou(chave, v),
                        fonte=("Noto Sans", 11)).pack(fill="x", padx=8, pady=5)

    def _toggle_bloq(self, pai, chave, nome):
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=8, pady=5)
        tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(side="left")
        SwitchVidro(linha, self.CARD,
                    ligado=bool(self.bloq.get(chave, True)),
                    ao_mudar=lambda v: self._bloq_mudou(chave, v)
                    ).pack(side="right")

    def _escala_bloq(self, pai, chave, nome, minimo, maximo):
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=8, pady=4)
        tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(anchor="w")
        SliderVidro(linha, self.CARD, minimo, maximo,
                    int(self.bloq.get(chave, minimo)),
                    ao_mudar=lambda v: self._bloq_mudou(
                        chave, int(round(v)))).pack(fill="x")

    def _foto_bloqueio(self):
        from tkinter import filedialog
        caminho = filedialog.askopenfilename(
            title="Sua foto", initialdir=os.path.expanduser("~/Pictures"),
            filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp")])
        if caminho:
            self._bloq_mudou("foto", caminho)

    def _papel_bloqueio(self):
        from tkinter import filedialog
        caminho = filedialog.askopenfilename(
            title="Papel de parede", initialdir=os.path.expanduser("~/Pictures"),
            filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp")])
        if caminho:
            self.cfg["papel_parede"] = caminho; salvar_config(self.cfg)
            self._bloq_mudou("papel_parede", caminho)

    def _aplicar_bloqueio(self):
        self._modulo_config().salvar_bloqueio(self.bloq)
        subprocess.Popen(["python3", os.path.join(
            self._proj(), "apps", "tela-bloqueio.py"), "--demo", "6"])

    def _desenhar_previa(self):
        try:
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
        except Exception:
            return
        modulo = self._modulo_config()
        w, h = 300, 430
        papel = modulo.papel_parede_atual(self.cfg, self.bloq)
        if papel:
            img = Image.open(papel).convert("RGB")
            escala = max(w / img.width, h / img.height)
            img = img.resize((int(img.width * escala), int(img.height * escala)))
            x = (img.width - w) // 2; y = (img.height - h) // 2
            img = img.crop((x, y, x + w, y + h))
        else:
            img = Image.new("RGB", (w, h), (6, 18, 31))
        if self.bloq.get("desfoque"):
            img = img.filter(ImageFilter.GaussianBlur(
                int(self.bloq["desfoque"]) / 3))
        if self.bloq.get("escurecer"):
            preto = Image.new("RGB", (w, h), (0, 0, 0))
            img = Image.blend(img, preto, int(self.bloq["escurecer"]) / 100)
        nome = self.bloq.get("nome") or "Gustavo"
        cor = self.bloq.get("relogio_cor", "#ffffff")
        tamanho = max(28, int(self.bloq.get("relogio_tamanho", 96)) // 2)
        fonte_relogio = ("Noto Sans", tamanho,
                         "bold" if self.bloq.get("relogio_estilo") != "fino"
                         else "normal")
        self._previa_img = ImageTk.PhotoImage(img)
        self.previa_bloq.delete("all")
        self.previa_bloq.create_image(0, 0, anchor="nw", image=self._previa_img)
        dias = ["segunda-feira", "terça-feira", "quarta-feira",
                "quinta-feira", "sexta-feira", "sábado", "domingo"]
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
                 "julho", "agosto", "setembro", "outubro", "novembro",
                 "dezembro"]
        agora = time.localtime()
        if self.bloq.get("data_formato") == "completa":
            data = (f"{dias[agora.tm_wday]}, {agora.tm_mday} de "
                    f"{meses[agora.tm_mon-1]}")
        elif self.bloq.get("data_formato") == "curta":
            data = time.strftime("%d/%m/%Y")
        else:
            data = ""
        if data:
            self.previa_bloq.create_text(w/2, 52, text=data, fill=cor,
                                         font=("Noto Sans", 11, "bold"))
        self.previa_bloq.create_text(w/2, 105, text=_agora_demo().strftime("%H:%M"),
                                     fill=cor, font=fonte_relogio)
        widgets = []
        if self.bloq.get("widget_clima"): widgets.append("Clima")
        if self.bloq.get("widget_bateria"): widgets.append("Bateria")
        if self.bloq.get("widget_calendario"): widgets.append("Calendário")
        if widgets:
            self.previa_bloq.create_rectangle(
                30, 150, w-30, 150+26*len(widgets)+14,
                fill="#142030", outline="#3a4a63")
            for i, texto in enumerate(widgets):
                self.previa_bloq.create_text(48, 168+i*26, text=texto,
                                             fill="white", anchor="w",
                                             font=("Noto Sans", 11))
        self.previa_bloq.create_oval(w/2-26, h-118, w/2+26, h-66,
                                     fill="#2f7df6", outline="white", width=2)
        self.previa_bloq.create_text(w/2, h-92, text=nome[0].upper(),
                                     fill="white",
                                     font=("Noto Sans", 20, "bold"))
        self.previa_bloq.create_text(w/2, h-48, text=nome, fill="white",
                                     font=("Noto Sans", 12, "bold"))
        self.previa_bloq.create_text(w/2, h-24,
                                     text="Clique ou pressione Enter",
                                     fill="#dbeafe", font=("Noto Sans", 9))

    def _sec_atualizacoes(self, corpo):
        c = self._cartao(corpo, "Atualização de Software")
        self._info(c, "Versão atual", versao_atual())
        self._info(c, "Repositório", "github.com/programacaogu/computador-retro")
        self._toggle(c, "atualizacoes_automaticas",
                     "Atualizações automáticas ao ligar",
                     "Pesquisa o GitHub e instala a versão mais recente.", True)
        self.estado_update = tk.Label(c, text=self._status_update(), bg=self.CARD,
                                      fg=self.SUB, font=("Noto Sans", 11),
                                      wraplength=590, justify="left")
        self.estado_update.pack(anchor="w", padx=8, pady=6)
        self._botao(c, "Verificar agora", self._verificar)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _status_update(self):
        try:
            with open(os.path.join(CONFIG_DIR, "atualizacao-status.json"),
                      encoding="utf-8") as f:
                s = json.load(f)
            return (f"Última verificação: {s.get('ultima_verificacao', '—')} • "
                    f"{s.get('resultado', '—')}")
        except Exception:
            return "Ainda não houve verificação nesta instalação."

    def _verificar(self):
        self.estado_update.config(text="Pesquisando o repositório no GitHub...")
        self.update_idletasks()
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "atualizar-sistema.sh")
        if not os.path.isfile(script):
            script = os.path.expanduser("~/computador-retro/atualizar-sistema.sh")
        try:
            r = subprocess.run(["bash", script, "--check"], capture_output=True,
                               text=True, timeout=90)
            linhas = (r.stdout or r.stderr).strip().splitlines()
            self.estado_update.config(text=linhas[-1] if linhas else self._status_update())
        except Exception as erro:
            self.estado_update.config(text=f"Não consegui verificar agora: {erro}")

if __name__ == "__main__":
    pagina = None
    for arg in sys.argv:
        if arg.startswith("--pagina="):
            pagina = arg.split("=", 1)[1]
    Ajustes(inicial="--inicial" in sys.argv, abrir_fifa="--fifa" in sys.argv,
            abrir_atualizacoes="--atualizacoes" in sys.argv,
            pagina=pagina).mainloop()
