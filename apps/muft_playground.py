#!/usr/bin/env python3
"""Muft Playground — aprenda a programar criando seus próprios apps.

Pedido do Gustavo (2026-12-16): "Cria um playground q ensina a
programar uma linguagem própria de programação para criar os
próprios apps, o muft".

Estilo Swift Playgrounds da Apple: lições passo a passo à esquerda,
editor de código com cores no meio, prévia ao vivo do app num
celular redondinho à direita, botão Executar, desafios com
conferência automática e comemoração, projetos salvos e Exportar
app pra Biblioteca/Launcher/Dock como app de verdade.

Uso:
  muft_playground.py                 abre o Playground
  muft_playground.py rodar app.muft  abre um app Muft exportado
  muft_playground.py --teste         confere lições/exemplos
"""
import json, os, re, subprocess, sys, unicodedata

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "apps"))
DATA = os.path.join(HOME, ".local/share/computador-retro")
PROGRESSO = os.path.join(DATA, "muft-progresso.json")

import muft
from muft_conteudo import LICOES, EXEMPLOS, CODIGO_NOVO

FUNDO = "#f2f2f7"
CARTAO = "#ffffff"
TEXTO = "#1d1d1f"
TEXTO2 = "#6e6e73"
AZUL = "#0071e3"
ROXO = "#bf5af2"
VERDE = "#34c759"
BORDA = "#e0e0e8"


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t).lower())
                   if not unicodedata.combining(c))


# ------------------------------------------------------------------
# Projetos salvos dele
# ------------------------------------------------------------------
def listar_projetos():
    os.makedirs(muft.PASTA_PROJETOS, exist_ok=True)
    projetos = []
    for nome in sorted(os.listdir(muft.PASTA_PROJETOS)):
        if nome.endswith(".muft"):
            caminho = os.path.join(muft.PASTA_PROJETOS, nome)
            projetos.append({"nome": nome[:-5], "arquivo": caminho})
    return projetos


def salvar_projeto(nome, codigo):
    os.makedirs(muft.PASTA_PROJETOS, exist_ok=True)
    arquivo = os.path.join(muft.PASTA_PROJETOS,
                           muft.slug(nome) + ".muft")
    with open(arquivo, "w", encoding="utf-8") as f:
        f.write(codigo)
    return arquivo


def ler_progresso():
    try:
        with open(PROGRESSO, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"licoes": []}


def marcar_licao(licao_id):
    dados = ler_progresso()
    if licao_id not in dados.get("licoes", []):
        dados.setdefault("licoes", []).append(licao_id)
        os.makedirs(DATA, exist_ok=True)
        with open(PROGRESSO, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
    return dados


def conferir_licao(licao, codigo):
    """Roda o código da lição e confere a missão. Devolve
    (passou, mensagem amigável)."""
    try:
        app = muft.carregar(codigo)
    except muft.ErroMuft as e:
        return False, f"Quase! {e}"
    conf = licao.get("conferencia", {})
    try:
        if "clicar" in conf:
            rotulo, vezes = conf["clicar"]
            for _ in range(vezes):
                app.clicar(rotulo)
    except muft.ErroMuft as e:
        return False, f"Quase! {e}"
    botoes = [e for e in app.elementos if e["tipo"] == "botao"]
    if conf.get("textos_min") and len(app.textos()) < conf["textos_min"]:
        return False, (f"Quase! A tela tem {len(app.textos())} "
                       f"texto(s) e a missão pede "
                       f"{conf['textos_min']}. Adicione mais um "
                       "texto ou item na lista.")
    if conf.get("texto_contem") and not any(
            conf["texto_contem"] in t for t in app.textos()):
        return False, (f'Quase! Não achei "{conf["texto_contem"]}" '
                       "nos textos da tela.")
    if conf.get("botoes_min") and len(botoes) < conf["botoes_min"]:
        return False, (f"Quase! A tela tem {len(botoes)} botão(ões) "
                       f"e a missão pede {conf['botoes_min']}.")
    if conf.get("telas_min") and \
            len(app.ordem_telas) < conf["telas_min"]:
        return False, (f"Quase! Seu app tem "
                       f"{len(app.ordem_telas)} tela(s) e a missão "
                       f"pede {conf['telas_min']}.")
    if conf.get("mensagens_min") and \
            len(app.mensagens) < conf["mensagens_min"]:
        return False, ("Quase! O botão precisa mostrar uma "
                       "mensagem com mostrar quando clicar.")
    if "variavel" in conf:
        nome, minimo = conf["variavel"]
        valor = app.variaveis.get(nome, 0)
        if not isinstance(valor, (int, float)) or valor < minimo:
            return False, (f"Quase! A variável {nome} chegou a "
                           f"{muft.para_texto(valor)} e a missão "
                           f"pede {minimo}.")
    return True, "Muito bem! Missão cumprida."


def exportar_app(codigo, por_na_dock=False):
    """Exporta o código como app de verdade: registro da
    Biblioteca/Spotlight + ícone no Launcher (+ Dock se pedir)."""
    app = muft.carregar(codigo)
    registro = muft.registrar_app(app.nome, codigo, app.cor)
    try:
        import launcher
        item = launcher.adicionar(app.nome,
                                  muft.comando_abrir(registro),
                                  cor=app.cor)
        if por_na_dock:
            launcher.por_na_dock(item)
    except Exception:
        pass
    return registro


# ------------------------------------------------------------------
# IA (Skydive) dentro do Muft: gerar codigo e pedir ajuda.
# Com chave configurada (Configurar Muse), a pergunta vai pra IA
# na nuvem de verdade; sem chave/sem internet, aviso honesto —
# nunca modelo pronto se passando por IA.
# ------------------------------------------------------------------
SISTEMA_MUFT = (
    "Você é o Muse, agente do Computador Retrô do Gustavo, e "
    "programa em Muft, a linguagem própria dele (português simples). "
    "Sintaxe do Muft: app \"Nome\" / cor \"#0071e3\" / variavel "
    "pontos = 0 / variavel frutas = [\"maçã\", \"banana\"] / "
    "tela \"Início\" { texto \"Olá\" grande; texto \"Pontos: "
    "{pontos}\"; botao \"Clicar\" ao clicar { pontos = pontos + 1; "
    "mostrar \"oi\" }; campo nome \"Seu nome\"; se pontos == 5 "
    "entao { mostrar \"meta\" } senao { mostrar \"segue\" }; "
    "repita 3 vezes { mostrar \"oi\" }; para cada fruta em frutas "
    "{ texto fruta }; ir para \"Outra\" }. Uma instrução por linha, "
    "blocos com { }. Nada de rede/arquivo/terminal: app Muft só "
    "mostra tela, botão, campo, variável, lista e mensagem. "
    "Exemplo válido:\n" + CODIGO_NOVO)


def _extrair_codigo_muft(resposta):
    """Codigo da resposta da IA: bloco ``` se houver, senao o texto
    a partir do app \"...\". Devolve codigo validado ou None."""
    m = re.search(r"```(?:muft)?\s*(.*?)```", resposta, re.S)
    codigo = (m.group(1) if m else resposta).strip()
    i = codigo.find('app "')
    if i > 0:
        codigo = codigo[i:]
    if not codigo.startswith('app "'):
        return None
    try:
        muft.carregar(codigo)
    except Exception:
        return None
    return codigo


def gerar_codigo_com_ia(pedido, codigo_atual=""):
    """Pede codigo Muft pra IA. Devolve (codigo|None, mensagem).
    Sem IA: (None, aviso honesto). Codigo invalido nao entra."""
    import ias_nuvem
    texto = (f"Pedido do Gustavo: {pedido}\n"
             + (f"Código atual no editor:\n{codigo_atual}\n"
                if codigo_atual.strip() else "")
             + "Responda SÓ com o código Muft completo e válido, "
               "sem explicação fora do código.")
    resposta, provedor, avisos, motivo = ias_nuvem.perguntar(
        texto, sistema=SISTEMA_MUFT, timeout=60)
    if motivo == "sem_chave":
        return None, ("Sem IA configurada, não consigo gerar código "
                      "do seu jeito — e não vou fingir. Aperta "
                      "Configurar IA, cola uma chave grátis e salva. "
                      "As lições e exemplos seguem funcionando sem IA.")
    if motivo == "falhou":
        return None, ("Sua IA está configurada, mas não respondeu "
                      "agora (" + " ".join(avisos) + "). Confere a "
                      "internet/chave e tenta de novo; não inventei "
                      "código nenhum.")
    codigo = _extrair_codigo_muft(resposta)
    if codigo is None:
        return None, (f"A IA ({provedor}) respondeu, mas o código "
                      "não passou no Muft, então não mexi no seu "
                      "editor. Tenta pedir de novo, mais simples.")
    return codigo, f"Código gerado pela IA ({provedor}) e conferido no Muft."


def ajuda_com_ia(pergunta, codigo_atual=""):
    """Explicacao/ajuda da IA sobre o codigo. (texto|None, msg)."""
    import ias_nuvem
    texto = (f"Pergunta do Gustavo: {pergunta}\n"
             + (f"Código atual no editor:\n{codigo_atual}\n"
                if codigo_atual.strip() else "")
             + "Responda em português, curto e direto, ensinando.")
    resposta, provedor, avisos, motivo = ias_nuvem.perguntar(
        texto, sistema=SISTEMA_MUFT, timeout=60)
    if motivo == "sem_chave":
        return None, ("Sem IA configurada, não tenho quem responda "
                      "isso de verdade. Aperta Configurar IA, cola "
                      "uma chave grátis e salva. As lições seguem "
                      "funcionando sem IA.")
    if motivo == "falhou":
        return None, ("Sua IA está configurada, mas não respondeu "
                      "agora (" + " ".join(avisos) + ").")
    return resposta, f"Resposta da IA ({provedor})."


def criar_app_pelo_agente(pedido):
    """Agente/Skydive/Spotlight: 'cria um app no Muft...' cria o
    projeto, salva, exporta e abre o Playground nele. Com IA
    configurada, quem gera o codigo e a IA (validado no Muft);
    sem IA, modelo pronto local — dito na resposta, sem fingir."""
    # IA configurada gera o codigo do pedido (validado); sem IA
    # ou se ela falhar, cai no modelo pronto dizendo isso
    codigo_ia, msg_ia = gerar_codigo_com_ia(pedido)
    if codigo_ia:
        nome = muft.carregar(codigo_ia).nome
        salvar_projeto(nome, codigo_ia)
        exportar_app(codigo_ia)
        subprocess.Popen(
            [sys.executable,
             os.path.join(PROJ, "apps/muft_playground.py"),
             "--projeto", nome],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True)
        return (f"{msg_ia} Criei o app {nome} no Muft Playground, "
                "já exportado pra Biblioteca e pro Launcher. Abri "
                "o Playground pra você mexer e apertar Executar.")
    s = sem_acento(pedido)
    escolhido = None
    for chave, exemplo_id in (("quiz", "quiz"), ("pergunta", "quiz"),
                              ("jogo", "jogo-clicar"),
                              ("clicar", "jogo-clicar"),
                              ("nota", "notas"), ("lista", "notas"),
                              ("contador", "contador"),
                              ("ponto", "contador")):
        if chave in s:
            escolhido = next(e for e in EXEMPLOS
                             if e["id"] == exemplo_id)
            break
    m = re.search(r"chamado\s+([A-Za-z0-9 _-]{2,30})", pedido, re.I)
    if escolhido is None:
        codigo, nome = CODIGO_NOVO, "Meu App"
    else:
        codigo, nome = escolhido["codigo"], escolhido["nome"]
    if m:
        nome = m.group(1).strip(" .")
        codigo = re.sub(r'app "[^"]*"', f'app "{nome}"', codigo,
                        count=1)
    salvar_projeto(nome, codigo)
    registro = exportar_app(codigo)
    subprocess.Popen(
        [sys.executable, os.path.join(PROJ, "apps/muft_playground.py"),
         "--projeto", nome],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True)
    return (f"Criei o app {nome} no Muft Playground com um modelo "
            "pronto local (sem IA: " + msg_ia + ") Já exportado "
            "pra Biblioteca e pro Launcher. Abri o Playground pra "
            "você mexer no código e apertar Executar.")


# ------------------------------------------------------------------
# Prévia do app (celular redondinho) — usada no Playground e no
# app exportado
# ------------------------------------------------------------------
def desenhar_previa(pai, app, ao_mudar, mostrar):
    """Desenha os elementos da tela atual do app Muft dentro de pai
    (Frame já com a cor de fundo do app). ao_mudar() redesenha."""
    import tkinter as tk
    from liquid import BotaoPilula, SwitchVidro
    for w in pai.winfo_children():
        w.destroy()
    fundo = app.fundo
    pai.configure(bg=fundo)
    # título da tela, estilo app iOS
    tk.Label(pai, text=app.tela_atual, font=("Noto Sans", 13, "bold"),
             bg=fundo, fg=TEXTO2).pack(pady=(14, 2))
    campos = {}

    def sincronizar_campos():
        for nome, entrada in campos.items():
            app.variaveis[nome] = entrada.get()

    for el in app.elementos:
        tipo = el["tipo"]
        if tipo == "texto":
            tamanhos = {"grande": 25, "medio": 16, "pequeno": 12}
            tk.Label(pai, text=el["valor"],
                     font=("Noto Sans", tamanhos.get(el["tamanho"], 16),
                           "bold" if el["tamanho"] == "grande"
                           else "normal"),
                     bg=fundo, fg=el["cor"] or TEXTO,
                     wraplength=300, justify="center").pack(
                         padx=18, pady=7)
        elif tipo == "botao":
            def clicar(el=el):
                sincronizar_campos()
                try:
                    app._repeticoes = 0
                    el["acao"]()
                    app.renderizar()
                except muft.ErroMuft as e:
                    mostrar(str(e))
                ao_mudar()
            BotaoPilula(pai, fundo, el["rotulo"], clicar,
                        cor=el["cor"] or app.cor).pack(pady=7)
        elif tipo == "campo":
            # caixa arredondada desenhada atras do Entry (o Entry
            # cru era um retangulo de cantos retos na tela do app)
            from liquid import _rr as _rr_campo
            caixa = tk.Canvas(pai, height=46, bg=fundo,
                              highlightthickness=0, bd=0)
            caixa.pack(fill="x", padx=26, pady=7)
            entrada = tk.Entry(caixa, font=("Noto Sans", 14),
                               relief="flat", bg="#f2f2f7", fg=TEXTO,
                               insertbackground=TEXTO,
                               highlightthickness=0,
                               justify="center")
            janela_campo = caixa.create_window(
                14, 23, window=entrada, anchor="w", height=30)

            def _desenhar_campo(_e=None, caixa=caixa,
                                janela_campo=janela_campo):
                w = caixa.winfo_width()
                if w < 60:
                    return
                caixa.delete("fundo-campo")
                _rr_campo(caixa, 1, 1, w - 1, 45, 14,
                          fill="#f2f2f7", outline=BORDA,
                          tags="fundo-campo")
                caixa.tag_lower("fundo-campo")
                caixa.itemconfigure(janela_campo, width=w - 28)
            caixa.bind("<Configure>", _desenhar_campo)
            if el["valor"]:
                entrada.insert(0, el["valor"])
            else:
                entrada.insert(0, el["dica"])
                entrada.config(fg="#8e8e93")
                def focar(_e, entrada=entrada, dica=el["dica"]):
                    if entrada.get() == dica:
                        entrada.delete(0, "end")
                        entrada.config(fg=TEXTO)
                entrada.bind("<FocusIn>", focar)
            campos[el["nome"]] = entrada
        elif tipo == "interruptor":
            linha = tk.Frame(pai, bg=fundo)
            linha.pack(fill="x", padx=26, pady=7)
            tk.Label(linha, text=el["rotulo"], font=("Noto Sans", 14),
                     bg=fundo, fg=TEXTO).pack(side="left")
            def mudou(ligado, nome=el["nome"]):
                app.alternar(nome, ligado)
                ao_mudar()
            SwitchVidro(linha, fundo, ligado=el["ligado"],
                        ao_mudar=mudou, cor=app.cor).pack(side="right")
        elif tipo == "circulo":
            c = tk.Canvas(pai, width=110, height=110, bg=fundo,
                          highlightthickness=0, bd=0)
            c.pack(pady=8)
            c.create_oval(6, 6, 104, 104, fill=el["cor"], outline="")
        elif tipo == "espacador":
            tk.Frame(pai, bg=fundo, height=22).pack()
        elif tipo == "esperar":
            pai.after(int(el["segundos"] * 1000), ao_mudar)
    return campos


def _celular(pai, largura=340, altura=640):
    """Moldura de celular redondinha com a tela dentro.
    Devolve (moldura, tela). A moldura e desenhada (antes era um
    Frame preto de cantos retos: um retangulo, nao um celular)."""
    import tkinter as tk
    from liquid import _rr
    try:
        fundo_pai = pai.cget("bg")
    except Exception:
        fundo_pai = FUNDO
    moldura = tk.Canvas(pai, width=largura, height=altura,
                        bg=fundo_pai, highlightthickness=0, bd=0,
                        cursor="arrow")
    # sombra macia + corpo preto arredondado + tela branca dentro
    _rr(moldura, 3, 6, largura - 3, altura - 3, 46,
        fill="#e2e2ea", outline="")
    _rr(moldura, 2, 2, largura - 2, altura - 6, 46,
        fill="#1d1d1f", outline="#3a3a3c")
    _rr(moldura, 11, 11, largura - 11, altura - 15, 38,
        fill="#ffffff", outline="")
    # ilha do celular
    ilha_x = (largura - 96) // 2
    _rr(moldura, ilha_x, 20, ilha_x + 96, 44, 12,
        fill="#000000", outline="")
    corpo = tk.Frame(moldura, bg="#ffffff", cursor="arrow")
    # recuo maior que a curva da tela: o canto reto do corpo
    # branco nunca aparece fora do arredondado
    corpo.place(x=14, y=50, width=largura - 28, height=altura - 82)
    return moldura, corpo


def rodar_app(caminho):
    """Abre um app Muft exportado como app de verdade."""
    import tkinter as tk
    from macbook import tema_tk
    with open(caminho, encoding="utf-8") as f:
        codigo = f.read()
    estado = {"app": None}
    r = tk.Tk(); tema_tk(r)
    try:
        estado["app"] = muft.carregar(codigo)
        r.title(estado["app"].nome)
    except muft.ErroMuft as e:
        r.title("Muft")
        tk.Label(r, text=str(e), font=("Noto Sans", 14), bg=FUNDO,
                 fg="#ff3b30", wraplength=360).pack(padx=24, pady=24)
        r.mainloop()
        return
    r.geometry("400x720")
    r.resizable(False, False)
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(r, raio=40, w=400, h=720)
    except Exception:
        pass
    aviso = tk.Label(r, text="", font=("Noto Sans", 12, "bold"),
                     bg=FUNDO, fg=TEXTO, wraplength=360)
    moldura, corpo = _celular(r, 360, 640)
    moldura.pack(padx=20, pady=(16, 6))
    aviso.pack(pady=4)

    def mostrar(mensagem):
        aviso.config(text=mensagem)
        r.after(4200, lambda: aviso.config(text=""))

    estado["app"].ao_mostrar = mostrar

    def redesenhar():
        desenhar_previa(corpo, estado["app"], redesenhar, mostrar)
    redesenhar()
    r.mainloop()


# ------------------------------------------------------------------
# Playground
# ------------------------------------------------------------------
PALAVRAS_COR = {
    "app", "tela", "texto", "botao", "campo", "interruptor",
    "variavel", "se", "entao", "senao", "repita", "vezes", "para",
    "cada", "em", "mostrar", "funcao", "retorna", "cor", "fundo",
    "ir", "ao", "clicar", "grande", "pequeno", "medio",
    "verdadeiro", "falso", "espacador", "circulo", "esperar",
    "adicionar", "titulo",
}


def app_playground(projeto_inicial=None):
    import tkinter as tk
    from macbook import tema_tk, dialogo
    from liquid import BotaoPilula, CartaoVidro, _rr

    r = tk.Tk(); r.title("Muft Playground"); tema_tk(r)
    r.geometry("1560x940")
    # abaixo disso lateral+editor+celular nao cabem e os botoes
    # do topo cortavam (foto antes: "Exportar pra Doc" cortado)
    r.minsize(1320, 760)
    r.configure(bg=FUNDO, cursor="arrow")
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(r, w=1560, h=940)
    except Exception:
        pass
    estado = {"licao": None, "nome": "Meu App", "app": None,
              "arquivo": None}

    # ---- topo ----
    topo = tk.Frame(r, bg=FUNDO, cursor="arrow")
    topo.pack(fill="x", padx=22, pady=(16, 0))
    # semaforo igual aos outros apps: antes o Muft nao tinha
    # nenhum (janela sem moldura e sem fechar/minimizar/zoom)
    try:
        from macbook import semaforo as _sem, alternar_zoom
        _sem(topo, FUNDO, ao_fechar=r.destroy,
             ao_minimizar=r.iconify,
             ao_maximizar=lambda: alternar_zoom(r)).pack(
                 side="left", padx=(0, 14))
    except Exception:
        pass
    # icone no fundinho branco igual ao do iPad (2026-12-24):
    # squircle branco com fio de borda e sombra, glifo roxo dentro
    icone = tk.Canvas(topo, width=56, height=56, bg=FUNDO,
                      highlightthickness=0, bd=0, cursor="arrow")
    icone.pack(side="left")
    _rr(icone, 5, 7, 52, 54, 15, fill="#dcdce6", outline="")
    _rr(icone, 4, 3, 51, 50, 15, fill="#ffffff", outline="#e3e3ea")
    _rr(icone, 11, 10, 44, 43, 10, fill=ROXO, outline="")
    icone.create_text(27.5, 27, text="</>", fill="white",
                      font=("Noto Sans", 15, "bold"))
    titulos = tk.Frame(topo, bg=FUNDO); titulos.pack(side="left", padx=12)
    tk.Label(titulos, text="Muft Playground",
             font=("Noto Sans", 24, "bold"), bg=FUNDO,
             fg=TEXTO).pack(anchor="w")
    tk.Label(titulos, text="Aprenda a programar criando seus "
                           "próprios apps, em português",
             font=("Noto Sans", 12), bg=FUNDO, fg=TEXTO2).pack(
                 anchor="w")
    botoes_topo = tk.Frame(topo, bg=FUNDO, cursor="arrow")
    botoes_topo.pack(side="right")
    fio_topo = tk.Frame(r, bg="#dcdce4", height=1)
    fio_topo.pack(fill="x", padx=22, pady=(12, 12))

    # ---- corpo: lateral | editor | prévia ----
    corpo = tk.Frame(r, bg=FUNDO, cursor="arrow")
    corpo.pack(fill="both", expand=True, padx=22, pady=(0, 18))
    # lateral num cartao arredondado (antes: laje cinza quadrada
    # de ponta a ponta da janela)
    lateral_cartao = CartaoVidro(corpo, FUNDO, fundo="#f6f6fa",
                                 raio=20, preencher=True)
    lateral_cartao.configure(width=300)
    lateral_cartao.pack(side="left", fill="y", padx=(0, 14))
    lateral_cartao.pack_propagate(False)
    lateral = lateral_cartao.corpo
    lateral.configure(bg="#f6f6fa", cursor="arrow")
    direita = tk.Frame(corpo, bg=FUNDO, width=380)
    direita.pack(side="right", fill="y")
    direita.pack_propagate(False)
    centro = tk.Frame(corpo, bg=FUNDO)
    centro.pack(side="left", fill="both", expand=True, padx=(0, 14))

    # lateral rolável
    lat_tela = tk.Canvas(lateral, bg="#f6f6fa", highlightthickness=0,
                         bd=0, cursor="arrow")
    # recuo pra o canto reto da area rolavel nao cobrir a
    # curva do cartao da lateral
    lat_tela.pack(fill="both", expand=True, padx=6, pady=6)
    lat = tk.Frame(lat_tela, bg="#f6f6fa", cursor="arrow")
    lat_janela = lat_tela.create_window(0, 0, window=lat, anchor="nw")
    lat.bind("<Configure>", lambda e: lat_tela.configure(
        scrollregion=lat_tela.bbox("all")))
    lat_tela.bind("<Configure>", lambda e: lat_tela.itemconfigure(
        lat_janela, width=e.width))
    def _roda_lateral(e):
        alvo = r.winfo_containing(e.x_root, e.y_root)
        if alvo is not None and str(alvo).startswith(
                str(lateral_cartao)):
            lat_tela.yview_scroll(-1 if e.delta > 0 else 1, "units")
    lat_tela.bind_all("<MouseWheel>", _roda_lateral)

    # cartão da lição
    cartao_vidro = CartaoVidro(centro, FUNDO, fundo=CARTAO, raio=20)
    cartao_vidro.pack(fill="x", pady=(0, 12))
    cartao = cartao_vidro.corpo
    cartao.configure(cursor="arrow")
    licao_titulo = tk.Label(cartao, text="", font=("Noto Sans", 17,
                                                   "bold"),
                            bg=CARTAO, fg=TEXTO, anchor="w")
    licao_titulo.pack(fill="x", padx=16, pady=(12, 2))
    licao_texto = tk.Label(cartao, text="", font=("Noto Sans", 12),
                           bg=CARTAO, fg=TEXTO2, anchor="w",
                           justify="left", wraplength=680)
    licao_texto.pack(fill="x", padx=16)
    missao_vidro = CartaoVidro(cartao, CARTAO, fundo="#eef6ff",
                               borda="#d6e9ff", raio=14,
                               sombra="#e3eefc")
    missao_vidro.pack(fill="x", padx=16, pady=(8, 12))
    licao_missao = tk.Label(missao_vidro.corpo, text="",
                            font=("Noto Sans", 12, "bold"),
                            bg="#eef6ff", fg="#0055b8", anchor="w",
                            justify="left", wraplength=660)
    licao_missao.pack(fill="x", padx=6, pady=4)

    # editor com cores + números de linha
    status = tk.Label(centro, text="", font=("Noto Sans", 12, "bold"),
                      bg=FUNDO, fg=TEXTO2, anchor="w",
                      wraplength=700, justify="left")
    status.pack(side="bottom", fill="x", pady=(8, 0))
    # fundo do editor desenhado: retangulo escuro arredondado
    # com o conteudo recuado da curva (antes laje quadrada)
    editor_vidro = tk.Canvas(centro, bg=FUNDO, highlightthickness=0,
                             bd=0, cursor="arrow")
    editor_vidro.pack(fill="both", expand=True)
    editor_caixa = tk.Frame(editor_vidro, bg="#1d1d1f",
                            cursor="arrow")
    _janela_editor = editor_vidro.create_window(
        18, 18, window=editor_caixa, anchor="nw")

    def _desenhar_editor(_e=None):
        w, h = editor_vidro.winfo_width(), editor_vidro.winfo_height()
        if w < 80 or h < 80:
            return
        editor_vidro.delete("fundo-editor")
        _rr(editor_vidro, 3, 6, w - 2, h - 2, 20, fill="#d9d9e4",
            outline="", tags="fundo-editor")
        _rr(editor_vidro, 1, 1, w - 2, h - 5, 20, fill="#1d1d1f",
            outline="#333338", tags="fundo-editor")
        editor_vidro.tag_lower("fundo-editor")
        editor_vidro.itemconfigure(_janela_editor, width=w - 36,
                                   height=h - 36)
    editor_vidro.bind("<Configure>", _desenhar_editor)
    numeros = tk.Text(editor_caixa, width=4, font=("Menlo", 13),
                      bg="#161618", fg="#6e6e73", relief="flat",
                      highlightthickness=0, state="disabled",
                      padx=6, pady=12, cursor="arrow",
                      selectbackground="#161618")
    numeros.pack(side="left", fill="y")
    numeros.tag_configure("n", justify="right")
    editor = tk.Text(editor_caixa, font=("Menlo", 14), bg="#1d1d1f",
                     fg="#f5f5f7", insertbackground="white",
                     relief="flat", highlightthickness=0,
                     padx=14, pady=12, undo=True, wrap="none",
                     selectbackground="#5e3a75",
                     selectforeground="#ffffff")
    editor.pack(side="left", fill="both", expand=True)
    # numeros acompanham a rolagem do editor (antes ficavam
    # parados e a linha do numero nao era a do codigo)
    def _sincronizar_numeros(inicio, fim):
        numeros.yview_moveto(float(inicio))
    editor.configure(yscrollcommand=_sincronizar_numeros)
    editor.tag_configure("linha_atual", background="#2c2c2e")

    def _marcar_linha_atual(_e=None):
        editor.tag_remove("linha_atual", "1.0", "end")
        linha = editor.index("insert").split(".")[0]
        editor.tag_add("linha_atual", f"{linha}.0", f"{linha}.end")
        editor.tag_raise("erro")
    editor.bind("<ButtonRelease-1>", _marcar_linha_atual)
    editor.bind("<KeyRelease>", _marcar_linha_atual, add="+")
    editor.tag_configure("palavra", foreground="#ff7ab2")
    editor.tag_configure("texto", foreground="#ffd60a")
    editor.tag_configure("numero", foreground="#64d2ff")
    editor.tag_configure("comentario", foreground="#8e8e93")
    editor.tag_configure("erro", background="#5c1a1a")

    # prévia
    tk.Label(direita, text="Prévia ao vivo",
             font=("Noto Sans", 15, "bold"), bg=FUNDO,
             fg=TEXTO).pack(anchor="w", padx=10, pady=(2, 8))
    moldura, tela_previa = _celular(direita, 360, 640)
    moldura.pack()
    aviso_previa = tk.Label(direita, text="",
                            font=("Noto Sans", 12, "bold"), bg=FUNDO,
                            fg=TEXTO, wraplength=350,
                            justify="center")
    aviso_previa.pack(pady=8, padx=10)

    def mostrar_na_previa(mensagem):
        aviso_previa.config(text=mensagem)
        r.after(4200, lambda: aviso_previa.config(text=""))

    def codigo_atual():
        return editor.get("1.0", "end-1c")

    def colorir(*_):
        codigo = codigo_atual()
        for tag in ("palavra", "texto", "numero", "comentario"):
            editor.tag_remove(tag, "1.0", "end")
        for m in re.finditer(r'"[^"\n]*"|//[^\n]*|#[^\n]*|'
                             r"\b\d+(?:[.,]\d+)?\b|"
                             r"[^\W\d_][\w]*", codigo, re.UNICODE):
            trecho = m.group(0)
            if trecho.startswith('"'):
                tag = "texto"
            elif trecho.startswith(("//", "#")):
                tag = "comentario"
            elif trecho[0].isdigit():
                tag = "numero"
            elif sem_acento(trecho) in PALAVRAS_COR:
                tag = "palavra"
            else:
                continue
            editor.tag_add(tag, f"1.0+{m.start()}c",
                           f"1.0+{m.end()}c")
        linhas = codigo.count("\n") + 1
        numeros.config(state="normal")
        numeros.delete("1.0", "end")
        numeros.insert("1.0", "\n".join(str(i)
                                        for i in range(1, linhas + 1)),
                       "n")
        numeros.config(state="disabled")

    _colorir_agendado = [None]

    def ao_digitar(_e=None):
        if _colorir_agendado[0]:
            r.after_cancel(_colorir_agendado[0])
        _colorir_agendado[0] = r.after(250, colorir)

    editor.bind("<KeyRelease>", ao_digitar)

    def executar():
        editor.tag_remove("erro", "1.0", "end")
        try:
            app = muft.carregar(codigo_atual(),
                                ao_mostrar=mostrar_na_previa)
        except muft.ErroMuft as e:
            status.config(text=str(e), fg="#d70015")
            if e.linha:
                editor.tag_add("erro", f"{e.linha}.0",
                               f"{e.linha}.end")
                editor.see(f"{e.linha}.0")
            return None
        estado["app"] = app
        estado["nome"] = app.nome
        status.config(text=f'Rodando "{app.nome}" — tela '
                           f"{app.tela_atual}. Toque nos botões da "
                           "prévia!", fg="#248a3d")
        desenhar_previa(tela_previa, app, redesenhar_previa,
                        mostrar_na_previa)
        return app

    def redesenhar_previa():
        if estado["app"] is not None:
            desenhar_previa(tela_previa, estado["app"],
                            redesenhar_previa, mostrar_na_previa)

    def comemorar():
        janela_festa = tk.Toplevel(r)
        janela_festa.overrideredirect(True)
        janela_festa.attributes("-topmost", True)
        try:
            janela_festa.attributes("-alpha", 0.94)
        except Exception:
            pass
        janela_festa.geometry(
            f"{r.winfo_width()}x{r.winfo_height()}"
            f"+{r.winfo_rootx()}+{r.winfo_rooty()}")
        festa = tk.Canvas(janela_festa, highlightthickness=0, bd=0,
                          bg="#f2f2f7")
        festa.pack(fill="both", expand=True)
        import random
        cores = ["#ff375f", "#ffd60a", "#34c759", "#64d2ff",
                 "#bf5af2", "#ff9500"]
        pecas = []
        w, h = r.winfo_width(), r.winfo_height()
        for _ in range(90):
            x, y = random.randint(0, w), random.randint(-h // 2, 0)
            item = festa.create_rectangle(
                x, y, x + 10, y + 16, fill=random.choice(cores),
                outline="")
            pecas.append([item, random.uniform(3, 7),
                          random.uniform(-1.5, 1.5)])
        festa.create_text(w // 2, 120, text="Muito bem!",
                          font=("Noto Sans", 44, "bold"), fill=ROXO)
        passos = [0]

        def cair():
            passos[0] += 1
            for item, vy, vx in pecas:
                festa.move(item, vx, vy)
            if passos[0] < 90:
                r.after(22, cair)
            else:
                janela_festa.destroy()
        cair()
        festa.bind("<Button-1>",
                   lambda e: janela_festa.destroy())

    def verificar():
        licao = estado["licao"]
        if not licao:
            status.config(text="Escolha uma lição na esquerda pra "
                               "eu conferir a missão.", fg=TEXTO2)
            return
        passou, mensagem = conferir_licao(licao, codigo_atual())
        executar()
        status.config(text=mensagem,
                      fg="#248a3d" if passou else "#d70015")
        if passou:
            marcar_licao(licao["id"])
            desenhar_lateral()
            comemorar()

    def salvar():
        app = executar()
        nome = app.nome if app else estado["nome"]
        arquivo = salvar_projeto(nome, codigo_atual())
        estado["arquivo"] = arquivo
        status.config(text=f'Projeto "{nome}" salvo em Meus '
                           "Projetos.", fg="#248a3d")
        desenhar_lateral()

    def exportar(por_na_dock=False):
        try:
            registro = exportar_app(codigo_atual(),
                                    por_na_dock=por_na_dock)
        except muft.ErroMuft as e:
            status.config(text=str(e), fg="#d70015")
            return
        salvar_projeto(registro["nome"], codigo_atual())
        onde = "Biblioteca, Launcher e Dock" if por_na_dock \
            else "Biblioteca e Launcher"
        status.config(text=f'App "{registro["nome"]}" exportado '
                           f"pra {onde}! Abra ele por lá como app "
                           "de verdade.", fg="#248a3d")
        desenhar_lateral()

    def abrir_codigo(nome, codigo, licao=None, arquivo=None):
        estado["licao"] = licao
        estado["nome"] = nome
        estado["arquivo"] = arquivo
        editor.delete("1.0", "end")
        editor.insert("1.0", codigo)
        colorir()
        if licao:
            licao_titulo.config(
                text=f"{licao['capitulo']} — {licao['titulo']}")
            licao_texto.config(text=licao["texto"])
            licao_missao.config(text="Missão: " + licao["missao"])
        else:
            licao_titulo.config(text=nome)
            licao_texto.config(
                text="Mexa no código e aperte Executar pra ver a "
                     "prévia mudar. Quando gostar, Exportar app "
                     "transforma ele num app de verdade.")
            licao_missao.config(
                text="Dica: texto, botao, variavel, se, repita, "
                     "para cada, campo, mostrar e ir para são os "
                     "comandos do Muft.")
        executar()
        desenhar_lateral()

    def linha_lateral(texto, comando, destaque=False, selo=""):
        c = tk.Canvas(lat, height=38, bg="#f6f6fa",
                      highlightthickness=0, bd=0, cursor="hand2")
        c.pack(fill="x", padx=8, pady=1)

        def pintar(hover=False):
            c.delete("all")
            w = max(c.winfo_width(), 260)
            visivel = lat_tela.winfo_width()
            if visivel > 80:
                # a linha pode nascer mais larga que a area
                # visivel e a pilula cortava reta na direita
                w = min(w, visivel - 16)
            if destaque:
                _rr(c, 2, 2, w - 2, 36, 17, fill="#d8d8e8", outline="")
            elif hover:
                _rr(c, 2, 2, w - 2, 36, 17, fill="#e8e8f0", outline="")
            c.create_text(14, 19, text=texto, anchor="w", fill=TEXTO,
                          font=("Noto Sans", 12,
                                "bold" if destaque else "normal"))
            if selo:
                c.create_text(w - 14, 19, text=selo, anchor="e",
                              fill=VERDE, font=("Noto Sans", 13, "bold"))
        c.bind("<Configure>", lambda e: pintar())
        c.bind("<Enter>", lambda e: pintar(True))
        c.bind("<Leave>", lambda e: pintar())
        c.bind("<Button-1>", lambda e: comando())
        pintar()
        return c

    def titulo_lateral(texto):
        tk.Label(lat, text=texto, font=("Noto Sans", 11, "bold"),
                 bg="#f6f6fa", fg=TEXTO2).pack(anchor="w", padx=22,
                                               pady=(18, 5))

    def desenhar_lateral():
        for w in lat.winfo_children():
            w.destroy()
        feitas = ler_progresso().get("licoes", [])
        titulo_lateral("Aprenda Muft")
        for licao in LICOES:
            linha_lateral(
                licao["capitulo"].split("·")[1].strip(),
                lambda l=licao: abrir_codigo(l["titulo"], l["codigo"],
                                             licao=l),
                destaque=bool(estado["licao"]) and
                estado["licao"]["id"] == licao["id"],
                selo="✓" if licao["id"] in feitas else "")
        titulo_lateral("Exemplos prontos")
        for exemplo in EXEMPLOS:
            linha_lateral(
                exemplo["nome"],
                lambda e=exemplo: abrir_codigo(e["nome"],
                                               e["codigo"]))
        titulo_lateral("Meus Projetos")
        projetos = listar_projetos()
        if not projetos:
            tk.Label(lat, text="Nenhum ainda. Crie um novo!",
                     font=("Noto Sans", 11), bg="#f6f6fa",
                     fg=TEXTO2).pack(anchor="w", padx=22)
        for projeto in projetos:
            def abrir(p=projeto):
                with open(p["arquivo"], encoding="utf-8") as f:
                    abrir_codigo(p["nome"], f.read(),
                                 arquivo=p["arquivo"])
            linha_lateral(projeto["nome"], abrir)
        tk.Frame(lat, bg="#f6f6fa", height=14).pack()
        BotaoPilula(lat, "#f6f6fa", "+ Novo projeto",
                    lambda: abrir_codigo("Meu App", CODIGO_NOVO),
                    cor=ROXO).pack(padx=22, anchor="w")
        tk.Frame(lat, bg="#f6f6fa", height=20).pack()

    def pedir_ajuda_ia():
        """Skydive dentro do Muft: gerar codigo / explicar, via IA
        na nuvem configurada. Sem chave: aviso + Configurar IA."""
        import threading
        import ias_nuvem
        janela_ia = tk.Toplevel(r)
        janela_ia.title("Ajuda da IA (Skydive)")
        janela_ia.configure(bg=FUNDO, cursor="arrow")
        janela_ia.geometry("720x560")
        janela_ia.transient(r)
        est = ias_nuvem.estado()
        tk.Label(janela_ia, text="Ajuda da IA (Skydive)",
                 font=("Noto Sans", 20, "bold"), bg=FUNDO,
                 fg=TEXTO).pack(anchor="w", padx=22, pady=(18, 2))
        tk.Label(janela_ia, wraplength=660, justify="left",
                 font=("Noto Sans", 12), bg=FUNDO,
                 fg=VERDE if est["configurada"] else "#d70015",
                 text=("IA na nuvem: "
                       + " → ".join(est["provedores"])
                       if est["configurada"] else
                       "Sem IA configurada: sem chave eu não gero "
                       "nem explico de verdade. Aperta Configurar "
                       "IA, cola uma chave grátis e salva.")
                 ).pack(anchor="w", padx=22)
        campo = tk.Entry(janela_ia, font=("Noto Sans", 13),
                         relief="flat", bg="white", fg=TEXTO,
                         highlightthickness=1,
                         highlightbackground=BORDA,
                         highlightcolor=AZUL, cursor="xterm")
        campo.pack(fill="x", padx=22, pady=(14, 4), ipady=8)
        campo.insert(0, "cria um app de lista de compras")
        tk.Label(janela_ia, wraplength=660, justify="left",
                 font=("Noto Sans", 11), bg=FUNDO, fg=TEXTO2,
                 text="Ex.: cria um app de quiz · adiciona um "
                      "contador no meu código · explica o que é "
                      "variavel · por que meu código deu erro?"
                 ).pack(anchor="w", padx=22)
        resposta = tk.Text(janela_ia, font=("Noto Sans", 12),
                           bg="white", fg=TEXTO, relief="flat",
                           highlightthickness=1,
                           highlightbackground=BORDA, wrap="word",
                           padx=12, pady=10, cursor="arrow")
        # botoes fixos embaixo ANTES da resposta expansivel, senao
        # o pack espreme a fileira pra fora da janela (foto 1822)
        botoes_ia = tk.Frame(janela_ia, bg=FUNDO, cursor="arrow")
        botoes_ia.pack(side="bottom", pady=(0, 18))
        resposta.pack(fill="both", expand=True, padx=22, pady=12)
        resposta.insert("end", "A resposta da IA aparece aqui.")
        resposta.config(state="disabled")
        ocupado = [False]

        def mostrar(texto):
            resposta.config(state="normal")
            resposta.delete("1.0", "end")
            resposta.insert("end", texto)
            resposta.config(state="disabled")

        def chamar(gerar):
            if ocupado[0]:
                return
            pedido = campo.get().strip()
            if not pedido:
                mostrar("Escreve o pedido primeiro.")
                return
            ocupado[0] = True
            mostrar("Perguntando pra IA…")
            codigo = codigo_atual()
            resultado = []

            def trabalho():
                if gerar:
                    resultado.append(
                        gerar_codigo_com_ia(pedido, codigo))
                else:
                    resultado.append(ajuda_com_ia(pedido, codigo))

            def conferir():
                if not resultado:
                    janela_ia.after(150, conferir)
                    return
                ocupado[0] = False
                conteudo, mensagem = resultado[0]
                if gerar and conteudo:
                    # so entra codigo validado; Ctrl+Z desfaz
                    editor.delete("1.0", "end")
                    editor.insert("1.0", conteudo)
                    colorir()
                    executar()
                    mostrar(mensagem + "\n\nCódigo colocado no "
                            "editor e rodando na prévia. Ctrl+Z "
                            "volta pro código anterior.")
                    status.config(text=mensagem, fg="#248a3d")
                elif conteudo:
                    mostrar(mensagem + "\n\n" + conteudo)
                else:
                    mostrar(mensagem)

            threading.Thread(target=trabalho, daemon=True).start()
            janela_ia.after(150, conferir)

        BotaoPilula(botoes_ia, FUNDO, "Gerar código no editor",
                    lambda: chamar(True), cor=ROXO,
                    fonte=("Noto Sans", 12, "bold")).pack(
                        side="left", padx=3)
        BotaoPilula(botoes_ia, FUNDO, "Só explicar",
                    lambda: chamar(False), cor=AZUL,
                    fonte=("Noto Sans", 12, "bold")).pack(
                        side="left", padx=3)
        BotaoPilula(botoes_ia, FUNDO, "Configurar IA",
                    ias_nuvem.abrir_configurar, cor="#e8e8ed",
                    fg=TEXTO,
                    fonte=("Noto Sans", 12, "bold")).pack(
                        side="left", padx=3)
        campo.bind("<Return>", lambda e: chamar(True))
        janela_ia.bind("<Escape>", lambda e: janela_ia.destroy())
        janela_ia.after(120, lambda: (janela_ia.focus_force(),
                                      campo.focus_force(),
                                      campo.selection_range(0, "end")))

    # rotulos curtos: os longos estouravam a largura e o ultimo
    # cortava na borda da janela ("Exportar pra Doc")
    _fonte_botao = ("Noto Sans", 12, "bold")
    BotaoPilula(botoes_topo, FUNDO, "Executar", executar,
                cor=VERDE, fonte=_fonte_botao).pack(
                    side="left", padx=3)
    BotaoPilula(botoes_topo, FUNDO, "Verificar", verificar,
                cor=ROXO, fonte=_fonte_botao).pack(
                    side="left", padx=3)
    BotaoPilula(botoes_topo, FUNDO, "Ajuda IA", pedir_ajuda_ia,
                cor="#5e5ce6", fonte=_fonte_botao).pack(
                    side="left", padx=3)
    BotaoPilula(botoes_topo, FUNDO, "Salvar", salvar,
                cor="#e8e8ed", fg=TEXTO, fonte=_fonte_botao).pack(
                    side="left", padx=3)
    BotaoPilula(botoes_topo, FUNDO, "Exportar app",
                lambda: exportar(False),
                cor=AZUL, fonte=_fonte_botao).pack(
                    side="left", padx=3)
    # rotulo encurtado: com o Ajuda IA o topo estourava e este
    # cortava na borda (foto skydive-ia-1822)
    BotaoPilula(botoes_topo, FUNDO, "Exportar Dock",
                lambda: exportar(True),
                cor="#e8e8ed", fg=TEXTO, fonte=_fonte_botao).pack(
                    side="left", padx=3)


    def _atalho(funcao):
        def acao(_e=None):
            funcao()
            return "break"
        return acao

    r.bind_all("<Control-Return>", _atalho(executar))
    r.bind_all("<Control-Shift-Return>", _atalho(verificar))
    r.bind_all("<Control-s>", _atalho(salvar))
    r.bind_all("<Control-S>", _atalho(salvar))

    def _tab(_e=None):
        editor.insert("insert", "    ")
        ao_digitar()
        return "break"

    def _shift_tab(_e=None):
        linha = editor.index("insert").split(".")[0]
        inicio = editor.get(f"{linha}.0", f"{linha}.4")
        apagar = len(inicio) - len(inicio.lstrip(" "))
        if apagar:
            editor.delete(f"{linha}.0", f"{linha}.{apagar}")
            ao_digitar()
        return "break"

    editor.bind("<Tab>", _tab)
    editor.bind("<Shift-Tab>", _shift_tab)
    editor.bind("<ISO_Left_Tab>", _shift_tab)

    def _ajustar_textos(_e=None):
        largura = centro.winfo_width()
        if largura < 200:
            return
        licao_texto.configure(wraplength=largura - 64)
        licao_missao.configure(wraplength=largura - 110)
        status.configure(wraplength=largura - 8)
    centro.bind("<Configure>", _ajustar_textos)

    desenhar_lateral()
    if projeto_inicial:
        arquivo = os.path.join(muft.PASTA_PROJETOS,
                               muft.slug(projeto_inicial) + ".muft")
        if os.path.isfile(arquivo):
            with open(arquivo, encoding="utf-8") as f:
                abrir_codigo(projeto_inicial, f.read(),
                             arquivo=arquivo)
        else:
            abrir_codigo(LICOES[0]["titulo"], LICOES[0]["codigo"],
                         licao=LICOES[0])
    else:
        abrir_codigo(LICOES[0]["titulo"], LICOES[0]["codigo"],
                     licao=LICOES[0])
    r.mainloop()


def _teste():
    for exemplo in EXEMPLOS:
        app = muft.carregar(exemplo["codigo"])
        assert app.elementos, exemplo["nome"]
    # lições 1 e 5 começam pedindo uma adição de propósito;
    # as outras já cumprem a missão com o código inicial
    for licao in LICOES:
        passou, mensagem = conferir_licao(licao, licao["codigo"])
        if licao["id"] in ("primeiro-texto", "repeticao-listas"):
            assert not passou, licao["id"]
        else:
            assert passou, (licao["id"], mensagem)
    print(f"muft_playground: {len(LICOES)} lições e "
          f"{len(EXEMPLOS)} exemplos conferidos")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--teste" in args:
        sys.exit(_teste())
    elif args and args[0] == "rodar" and len(args) > 1:
        rodar_app(args[1])
    elif "--projeto" in args:
        app_playground(args[args.index("--projeto") + 1])
    else:
        app_playground()
