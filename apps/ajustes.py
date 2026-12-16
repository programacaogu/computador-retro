#!/usr/bin/env python3
"""Ajustes v7 do Computador Retro, em portugues.

Barra lateral com as secoes do iPadOS 26 adaptadas honestamente ao
Linux/UTM: o que funciona de verdade aplica na hora (aparencia,
acessibilidade, tela, papel de parede, notificacoes, foco, busca,
multitarefa, memoria virtual, modos, atualizacoes pelo GitHub);
o que nao existe neste sistema (celular, Apple Pencil, Face ID,
Carteira/Apple Pay, iCloud, Siri/Inteligencia) aparece marcado como
indisponivel, sem fingir que funciona.
"""
import hashlib, json, os, platform, shutil, subprocess, sys, time
import tkinter as tk

CONFIG_DIR = os.path.expanduser("~/.config/computador-retro")
CONFIG = os.path.join(CONFIG_DIR, "config.json")
PADRAO = {"memoria_virtual_gb": 4, "modo": "visual", "configurado": False,
          "atualizacoes_automaticas": True, "aparencia": "claro",
          "liquid_glass": "transparente", "tamanho_texto": 12}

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
    return "Sem bateria detectada (UTM usa a bateria do iPad)"

def info_bluetooth():
    saida = rodar(["bluetoothctl", "show"])
    if "Powered: yes" in saida:
        return "Ligado"
    if saida:
        return "Desligado ou sem adaptador"
    return "Sem adaptador detectado no UTM"

# id, titulo, cor, descricao curta
SECOES = [
    ("conta", "Gustavo", "#8e8e93", "Conta e nome do aparelho"),
    ("aviao", "Modo Avião", "#ff9f0a", "Desliga as conexões sem fio"),
    ("wifi", "Wi-Fi", "#0a84ff", "Rede sem fio do UTM"),
    ("bluetooth", "Bluetooth", "#0a84ff", "Acessórios sem fio"),
    ("celular", "Celular", "#30d158", "Dados móveis"),
    ("hotspot", "Acesso Pessoal", "#30d158", "Compartilhar internet"),
    ("bateria", "Bateria", "#30d158", "Nível e economia de energia"),
    ("geral", "Geral", "#8e8e93", "Sobre, armazenamento, idioma e mais"),
    ("acessibilidade", "Acessibilidade", "#0a84ff", "Visão, audição, mobilidade e fala"),
    ("aparencia", "Aparência", "#bf5af2", "Claro, escuro e Liquid Glass"),
    ("pencil", "Apple Pencil", "#ff9f0a", "Caneta do iPad"),
    ("camera", "Câmera", "#8e8e93", "Foto e vídeo"),
    ("controle", "Central de Controle", "#8e8e93", "Atalhos rápidos"),
    ("tela", "Tela e Brilho", "#0a84ff", "Brilho, Night Shift e bloqueio"),
    ("inicio", "Tela de Início", "#bf5af2", "Ícones e dock"),
    ("multitarefa", "Multitarefa e Gestos", "#8e8e93", "Janelas e Stage Manager"),
    ("busca", "Busca", "#8e8e93", "Spotlight"),
    ("siri", "Siri e Inteligência", "#bf5af2", "Assistente"),
    ("papel", "Papel de Parede", "#64d2ff", "Fundo da área de trabalho"),
    ("bloqueio", "Tela de Bloqueio", "#bf5af2", "Personalizar relógio, widgets e foto"),
    ("notificacoes", "Notificações", "#ff453a", "Avisos dos apps"),
    ("sons", "Sons", "#ff453a", "Volume e sons do sistema"),
    ("foco", "Foco", "#bf5af2", "Não perturbe"),
    ("tempo", "Tempo de Uso", "#bf5af2", "Limites e relatórios"),
    ("codigo", "Face ID e Código", "#30d158", "Bloqueio do aparelho"),
    ("privacidade", "Privacidade e Segurança", "#0a84ff", "Permissões"),
    ("game", "Game Center e Modo Game", "#30d158", "Jogos e FIFA"),
    ("icloud", "iCloud", "#64d2ff", "Nuvem da Apple"),
    ("carteira", "Carteira e Apple Pay", "#1d1d1f", "Pagamentos"),
    ("loja", "App Store", "#0a84ff", "Loja de aplicativos"),
    ("senhas", "Senhas", "#8e8e93", "Senhas salvas"),
    ("apps", "Apps", "#8e8e93", "Ajustes por aplicativo"),
    ("memoria", "Memória Virtual", "#bf5af2", "0,5 a 16 GB"),
    ("desempenho", "Desempenho e Modos", "#ff9f0a", "Desempenho, visual ou game"),
    ("exe", "Programas de Windows (.exe)", "#0a84ff", "Wine: instalar e abrir .exe"),
    ("atualizacoes", "Atualizações", "#0a84ff", "GitHub ao ligar"),
    ("exportar", "Exportar Configurações", "#30d158", "Salvar tudo num arquivo só"),
]

INDISPONIVEL = {
    "celular": "Este sistema roda no UTM e usa a internet do iPad. Não há chip nem dados móveis aqui dentro.",
    "hotspot": "Quem compartilha a internet é o iPad. Dentro do UTM a rede já vem compartilhada.",
    "pencil": "O Apple Pencil é do iPad e não aparece dentro do UTM SE. Use o toque como mouse.",
    "camera": "Nenhuma câmera foi detectada dentro do UTM. A câmera continua sendo a do iPad.",
    "siri": "Siri e Inteligência da Apple não existem no Linux. A Busca/Spotlight faz a parte de encontrar apps e arquivos.",
    "icloud": "iCloud não existe no Linux. Seus arquivos ficam no disco da máquina e as atualizações vêm do GitHub.",
    "carteira": "Carteira e Apple Pay são serviços da Apple e não funcionam dentro do UTM/Linux.",
    "loja": "Não há App Store aqui. Apps novos entram pelo setup/atualização do repositório no GitHub.",
}

class Ajustes(tk.Tk):
    def __init__(self, inicial=False, abrir_fifa=False, abrir_atualizacoes=False, pagina=None):
        super().__init__(className="liquid-ajustes")
        self.cfg = ler_config()
        self.inicial = inicial
        escuro = self.cfg.get("aparencia") == "escuro"
        self.BG = "#1c1c1e" if escuro else "#f5f5f7"
        self.CARD = "#2c2c2e" if escuro else "#ffffff"
        self.LADO = "#242426" if escuro else "#ececf0"
        self.TXT = "#f5f5f7" if escuro else "#1d1d1f"
        self.SUB = "#aeaeb2" if escuro else "#6e6e73"
        self.BORDA = "#48484a" if escuro else "#d9d9de"
        self.AZUL = "#0a84ff"
        self.fonte = int(self.cfg.get("tamanho_texto", 12))
        self.title("Configuração Inicial" if inicial else "Ajustes")
        self.configure(bg=self.BG)
        self.geometry("1180x720+50+20")
        self.minsize(1020, 640)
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
        tk.Label(lado, text="Ajustes", bg=self.LADO, fg=self.TXT,
                 font=("Noto Sans", 24, "bold")).pack(anchor="w", padx=22, pady=(22, 8))
        self.busca = tk.Entry(lado, font=("Noto Sans", 12), relief="flat",
                              bg=self.CARD, fg=self.TXT, insertbackground=self.TXT)
        self.busca.pack(fill="x", padx=18, pady=(0, 10), ipady=6)
        self.busca.insert(0, "Buscar")
        self.busca.bind("<FocusIn>", lambda e: self.busca.delete(0, "end")
                        if self.busca.get() == "Buscar" else None)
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
        for sid, titulo, cor, _desc in SECOES:
            linha = tk.Frame(self.lista, bg=self.LADO, cursor="hand2")
            linha.pack(fill="x", padx=10, pady=1)
            c = tk.Canvas(linha, width=26, height=26, bg=self.LADO, highlightthickness=0)
            c.create_oval(2, 2, 24, 24, fill=cor, outline="")
            c.create_text(13, 13, text=titulo[0], fill="white",
                          font=("Noto Sans", 11, "bold"))
            c.pack(side="left", padx=(4, 8), pady=4)
            rot = tk.Label(linha, text=titulo, bg=self.LADO, fg=self.TXT,
                           font=("Noto Sans", 12), cursor="hand2", anchor="w")
            rot.pack(side="left", fill="x", expand=True)
            for w in (linha, rot, c):
                w.bind("<Button-1>", lambda e, s=sid: self.mostrar(s))
            self.linhas[sid] = linha

    def _filtrar(self):
        termo = self.busca.get().strip().lower()
        for sid, titulo, _c, _d in SECOES:
            if termo in ("", "buscar") or termo in titulo.lower():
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
        cartao = tk.Frame(pai, bg=self.CARD, highlightbackground=self.BORDA,
                          highlightthickness=1)
        cartao.pack(fill="x", padx=32, pady=5)
        if titulo:
            tk.Label(cartao, text=titulo, bg=self.CARD, fg=self.TXT,
                     font=("Noto Sans", 15, "bold")).pack(anchor="w", padx=20, pady=(12, 4))
        return cartao

    def _texto(self, pai, texto, negrito=False, tamanho=None):
        tk.Label(pai, text=texto, bg=self.CARD, fg=self.TXT if negrito else self.SUB,
                 font=("Noto Sans", tamanho or self.fonte, "bold" if negrito else "normal"),
                 wraplength=590, justify="left").pack(anchor="w", padx=20, pady=3)

    def _info(self, pai, nome, valor):
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=20, pady=4)
        tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(side="left")
        tk.Label(linha, text=str(valor), bg=self.CARD, fg=self.SUB,
                 font=("Noto Sans", self.fonte)).pack(side="right")

    def _toggle(self, pai, chave, nome, desc="", padrao=False, ao_mudar=None):
        var = tk.BooleanVar(value=bool(self.cfg.get(chave, padrao)))
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=20, pady=4)
        caixa = tk.Frame(linha, bg=self.CARD); caixa.pack(side="left", fill="x", expand=True)
        tk.Label(caixa, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte), anchor="w").pack(anchor="w")
        if desc:
            tk.Label(caixa, text=desc, bg=self.CARD, fg=self.SUB,
                     font=("Noto Sans", 10), wraplength=470, justify="left",
                     anchor="w").pack(anchor="w")
        def mudou():
            self.cfg[chave] = bool(var.get()); salvar_config(self.cfg)
            if ao_mudar:
                ao_mudar(bool(var.get()))
        tk.Checkbutton(linha, variable=var, command=mudou, bg=self.CARD,
                       activebackground=self.CARD, selectcolor=self.AZUL,
                       relief="flat").pack(side="right")
        return var

    def _radio(self, pai, chave, opcoes, ao_mudar=None):
        var = tk.StringVar(value=str(self.cfg.get(chave, opcoes[0][0])))
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=20, pady=6)
        for valor, nome in opcoes:
            def mudou(v=valor):
                self.cfg[chave] = v; salvar_config(self.cfg)
                if ao_mudar:
                    ao_mudar(v)
            tk.Radiobutton(linha, text=nome, variable=var, value=valor, command=mudou,
                           bg=self.CARD, fg=self.TXT, font=("Noto Sans", self.fonte),
                           selectcolor=self.BORDA, activebackground=self.CARD).pack(
                               side="left", padx=5)
        return var

    def _botao(self, pai, nome, comando):
        tk.Button(pai, text=nome, command=comando, bg=self.AZUL, fg="white",
                  font=("Noto Sans", 13, "bold"), relief="flat", padx=20, pady=8,
                  cursor="hand2", activebackground="#0077ed",
                  activeforeground="white").pack(anchor="w", padx=20, pady=8)

    def _indisponivel(self, corpo, sid):
        cartao = self._cartao(corpo, "Indisponível neste sistema")
        self._texto(cartao, INDISPONIVEL[sid])
        tk.Frame(cartao, bg=self.CARD, height=8).pack()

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
        for p in self.paginas.values():
            p.pack_forget()
        if sid not in self.paginas:
            self.paginas[sid] = self._construir(sid)
        self.paginas[sid].pack(fill="both", expand=True)

    def _construir(self, sid):
        titulo = dict((s[0], s[1]) for s in SECOES)[sid]
        desc = dict((s[0], s[3]) for s in SECOES)[sid]
        p, corpo = self._pagina(titulo, desc)
        if sid in INDISPONIVEL:
            self._indisponivel(corpo, sid); return p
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
        self._texto(c, "Sem conta da Apple aqui dentro: atualizações vêm do "
                       "repositório programacaogu/computador-retro no GitHub.")
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_aviao(self, corpo):
        c = self._cartao(corpo)
        self._toggle(c, "modo_aviao", "Modo Avião",
                     "Registra a preferência; a rede do UTM é controlada pelo iPad.")
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_wifi(self, corpo):
        c = self._cartao(corpo, "Rede")
        self._info(c, "Estado", info_rede())
        self._toggle(c, "wifi", "Wi-Fi", "Rede compartilhada do UTM SE.", True)
        self._texto(c, "O Wi-Fi de verdade é o do iPad; o UTM entrega a internet "
                       "pra máquina pela rede compartilhada.")
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_bluetooth(self, corpo):
        c = self._cartao(corpo)
        self._info(c, "Estado", info_bluetooth())
        self._toggle(c, "bluetooth", "Bluetooth", "Preferência salva no sistema.")
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_bateria(self, corpo):
        c = self._cartao(corpo)
        self._info(c, "Bateria", info_bateria())
        self._toggle(c, "economia_energia", "Modo de Economia de Energia",
                     "Reduz efeitos e brilho para gastar menos.")
        self._toggle(c, "porcentagem_bateria", "Porcentagem da Bateria",
                     "Mostra a porcentagem na barra superior.", True)
        tk.Frame(c, bg=self.CARD, height=8).pack()

    def _sec_geral(self, corpo):
        uso = shutil.disk_usage("/")
        mem = memoria()
        c = self._cartao(corpo, "Sobre")
        self._info(c, "Nome", "Computador Retrô")
        self._info(c, "Versão", versao_atual())
        self._info(c, "Arquitetura", platform.machine())
        self._info(c, "Sistema", f"{platform.system()} {platform.release()}")
        self._info(c, "RAM", gb(mem.get("MemTotal", 0)))
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Armazenamento")
        self._info(c2, "Usado", f"{gb(uso.used)} de {gb(uso.total)}")
        self._info(c2, "Livre", gb(uso.free))
        barra = tk.Canvas(c2, height=10, bg=self.BORDA, highlightthickness=0)
        barra.pack(fill="x", padx=20, pady=8)
        self.after(120, lambda: barra.create_rectangle(
            0, 0, barra.winfo_width() * uso.used / max(uso.total, 1), 10,
            fill=self.AZUL, outline=""))
        c3 = self._cartao(corpo, "Idioma, data e teclado")
        self._info(c3, "Idioma e região", os.environ.get("LANG", "pt_BR.UTF-8"))
        self._info(c3, "Data e hora", time.strftime("%d/%m/%Y %H:%M"))
        self._radio(c3, "teclado", [("br", "Português (BR)"), ("us", "Inglês (EUA)"),
                                    ("es", "Espanhol")],
                    lambda v: rodar(["setxkbmap", v]))
        c4 = self._cartao(corpo, "Mais")
        for nome, nota in [("Atualização de Software", "Veja a seção Atualizações"),
                           ("AirDrop", "Indisponível no Linux/UTM"),
                           ("Picture in Picture", "Depende do navegador"),
                           ("VPN", "Configure no iPad"),
                           ("Gerenciamento do Aparelho", "Sem perfil instalado"),
                           ("Transferir ou Redefinir", "Apague a VM no UTM SE")]:
            self._info(c4, nome, nota)
        tk.Frame(c4, bg=self.CARD, height=6).pack()

    def _sec_acessibilidade(self, corpo):
        c = self._cartao(corpo, "Visão")
        self._toggle(c, "voiceover", "VoiceOver",
                     "Leitor de tela: preferência salva; instale o Orca para usar.")
        self._toggle(c, "zoom", "Zoom", "Ícones maiores na área de trabalho.",
                     ao_mudar=self._aplicar_acessibilidade)
        self._toggle(c, "reduzir_transparencia", "Reduzir Transparência",
                     "Desliga o compositor e os efeitos de vidro.",
                     ao_mudar=self._aplicar_acessibilidade)
        self._toggle(c, "aumentar_contraste", "Aumentar Contraste",
                     "Preferência de contraste alto.")
        self._toggle(c, "reduzir_movimento", "Reduzir Movimento",
                     "Menos animação nas janelas.")
        self._toggle(c, "texto_negrito", "Texto em Negrito",
                     "Fonte maior e mais forte.", ao_mudar=self._aplicar_acessibilidade)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Mobilidade, audição e fala")
        self._toggle(c2, "assistivetouch", "AssistiveTouch", "Botão flutuante de ajuda.")
        self._toggle(c2, "legendas", "Legendas", "Legendas quando o app oferece.")
        self._toggle(c2, "mono", "Áudio Mono", "Junta os canais de som.")
        self._toggle(c2, "ditado", "Ditado", "Indisponível sem microfone no UTM.")
        tk.Frame(c2, bg=self.CARD, height=6).pack()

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
        c = self._cartao(corpo, "Central de Controle")
        for chave, nome in [("cc_wifi", "Wi-Fi"), ("cc_bluetooth", "Bluetooth"),
                            ("cc_foco", "Foco"), ("cc_brilho", "Brilho"),
                            ("cc_som", "Som"), ("cc_spotlight", "Spotlight")]:
            self._toggle(c, chave, nome, padrao=True)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_tela(self, corpo):
        c = self._cartao(corpo, "Brilho")
        var = tk.IntVar(value=int(self.cfg.get("brilho", 90)))
        def mudou(_e=None):
            self.cfg["brilho"] = var.get(); salvar_config(self.cfg)
            saida = rodar(["xrandr", "--query"])
            for linha in saida.splitlines():
                if " connected" in linha:
                    rodar(["xrandr", "--output", linha.split()[0],
                           "--brightness", str(max(var.get(), 20) / 100)])
                    break
        tk.Scale(c, from_=20, to=100, orient="horizontal", variable=var,
                 command=mudou, bg=self.CARD, fg=self.TXT, highlightthickness=0,
                 length=520).pack(padx=20, pady=6)
        self._toggle(c, "night_shift", "Night Shift", "Tela mais quente à noite.")
        self._toggle(c, "true_tone", "True Tone", "Indisponível no UTM.")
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
        self._toggle(c, "dock_visivel", "Mostrar Dock", "Dock Liquid Glass embaixo.", True)
        self._toggle(c, "biblioteca_apps", "Biblioteca de Apps",
                     "Apps organizados por categoria, estilo App Library.", True)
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
        self._toggle(c, "spotlight", "Spotlight", "Ctrl+Espaço abre a busca.", True)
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
        var = tk.IntVar(value=int(self.cfg.get("volume", 70)))
        def mudou(_e=None):
            self.cfg["volume"] = var.get(); salvar_config(self.cfg)
            rodar(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{var.get()}%"])
            rodar(["amixer", "sset", "Master", f"{var.get()}%"])
        tk.Scale(c, from_=0, to=100, orient="horizontal", variable=var,
                 command=mudou, bg=self.CARD, fg=self.TXT, highlightthickness=0,
                 length=520).pack(padx=20, pady=6)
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

    def _sec_tempo(self, corpo):
        c = self._cartao(corpo, "Tempo de Uso")
        self._toggle(c, "tempo_uso", "Tempo de Uso", "Relatório de uso do sistema.")
        self._toggle(c, "limite_apps", "Limites de Apps")
        self._toggle(c, "repouso", "Repouso")
        self._texto(c, "Relatório detalhado por app ainda não é coletado nesta versão.")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_codigo(self, corpo):
        c = self._cartao(corpo, "Face ID, Touch ID e Código")
        self._texto(c, "Face ID e Touch ID são do iPad e não existem dentro do UTM. "
                       "Aqui dá para guardar um código do sistema (hash, nunca o código puro).")
        entrada = tk.Entry(c, show="•", font=("Noto Sans", 14), relief="flat",
                           bg=self.BG, fg=self.TXT)
        entrada.pack(fill="x", padx=20, pady=8, ipady=7)
        estado = tk.Label(c, text="Código já definido." if self.cfg.get("codigo_hash")
                          else "Nenhum código definido.", bg=self.CARD, fg=self.SUB,
                          font=("Noto Sans", 11))
        estado.pack(anchor="w", padx=20)
        def definir():
            codigo = entrada.get().strip()
            if len(codigo) < 4:
                estado.config(text="Use pelo menos 4 números."); return
            self.cfg["codigo_hash"] = hashlib.sha256(codigo.encode()).hexdigest()
            salvar_config(self.cfg); entrada.delete(0, "end")
            estado.config(text="Código salvo.")
        self._botao(c, "Definir código", definir)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_privacidade(self, corpo):
        c = self._cartao(corpo, "Privacidade e Segurança")
        for chave, nome in [("perm_localizacao", "Localização"),
                            ("perm_camera", "Câmera"), ("perm_microfone", "Microfone"),
                            ("perm_fotos", "Fotos"), ("perm_contatos", "Contatos"),
                            ("perm_analise", "Análise e Melhorias")]:
            self._toggle(c, chave, nome, "Permissão registrada no sistema.")
        self._texto(c, "Nada é enviado para fora: o sistema só pesquisa o "
                       "repositório no GitHub para atualizar.")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_game(self, corpo):
        c = self._cartao(corpo, "Game Center e Modo Game")
        self._toggle(c, "game_center", "Game Center",
                     "Perfil de jogador local; sem conta da Apple.")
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

    def _sec_senhas(self, corpo):
        c = self._cartao(corpo, "Senhas")
        self._texto(c, "Senhas do iCloud não vêm para cá. Use o gerenciador do "
                       "navegador ou guarde códigos só neste aparelho.")
        self._toggle(c, "senhas_autopreencher", "Preenchimento Automático")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_apps(self, corpo):
        c = self._cartao(corpo, "Apps")
        nomes = []
        try:
            for nome in sorted(os.listdir("/usr/share/applications")):
                if nome.endswith(".desktop"):
                    nomes.append(nome[:-8])
        except Exception:
            pass
        if not nomes:
            nomes = ["calculadora", "ajustes", "lembretes", "retroarch", "falkon"]
        for nome in nomes[:14]:
            self._toggle(c, f"app_{nome}_notificacoes", nome,
                         "Notificações deste app.", True)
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
        var = tk.DoubleVar(value=float(self.cfg.get("memoria_virtual_gb", 4)))
        linha = tk.Frame(c, bg=self.CARD); linha.pack(fill="x", padx=20, pady=8)
        for valor in (0.5, 1, 2, 4, 8, 16):
            def mudou(v=valor):
                self.cfg["memoria_virtual_gb"] = v; salvar_config(self.cfg)
                with open(os.path.join(CONFIG_DIR, "memoria-virtual.conf"),
                          "w", encoding="utf-8") as f:
                    f.write(f"ZRAM_GB={v}\nSWAP_GB={v}\n")
            tk.Radiobutton(linha, text=f"{str(valor).replace('.', ',')} GB",
                           variable=var, value=valor, command=mudou, bg=self.CARD,
                           fg=self.TXT, font=("Noto Sans", self.fonte),
                           selectcolor=self.BORDA, activebackground=self.CARD).pack(
                               side="left", padx=4)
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
                       "para o Linux, e precisa do wine64 (programa) junto "
                       "do wine32 (o instalador, quase sempre 32-bit). "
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
        self.estado_exe.pack(anchor="w", padx=20, pady=6)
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
        self.estado_export.pack(anchor="w", padx=20, pady=6)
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
                     "Manda esse arquivo aqui no chat pra virar o padrão. ✅")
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
                     "do jeito do arquivo. ✅")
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
        linha = tk.Frame(c2, bg=self.CARD); linha.pack(fill="x", padx=20, pady=6)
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
        var = tk.StringVar(value=str(self.bloq.get(chave, opcoes[0][0])))
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=20, pady=5)
        for valor, nome in opcoes:
            tk.Radiobutton(linha, text=nome, variable=var, value=valor,
                           command=lambda v=valor: self._bloq_mudou(chave, v),
                           bg=self.CARD, fg=self.TXT,
                           font=("Noto Sans", self.fonte),
                           selectcolor=self.BORDA,
                           activebackground=self.CARD).pack(side="left", padx=4)

    def _toggle_bloq(self, pai, chave, nome):
        var = tk.BooleanVar(value=bool(self.bloq.get(chave, True)))
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=20, pady=4)
        tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(side="left")
        tk.Checkbutton(linha, variable=var, bg=self.CARD, relief="flat",
                       activebackground=self.CARD, selectcolor=self.AZUL,
                       command=lambda: self._bloq_mudou(chave, bool(var.get()))
                       ).pack(side="right")

    def _escala_bloq(self, pai, chave, nome, minimo, maximo):
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=20, pady=4)
        tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(anchor="w")
        var = tk.IntVar(value=int(self.bloq.get(chave, minimo)))
        tk.Scale(linha, from_=minimo, to=maximo, orient="horizontal",
                 variable=var, bg=self.CARD, fg=self.TXT, highlightthickness=0,
                 length=380,
                 command=lambda _v: self._bloq_mudou(chave, var.get())).pack(fill="x")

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
        self.previa_bloq.create_text(w/2, 105, text=time.strftime("%H:%M"),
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
        self.estado_update.pack(anchor="w", padx=20, pady=6)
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
