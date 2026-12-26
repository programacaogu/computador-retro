#!/usr/bin/env python3
"""Muse agente autonomo do Computador Retro (v10.2).

IA de verdade capaz de fazer coisas sozinha, com plano em etapas
mostrado na tela e niveis de permissao:

  - Sozinho (sem perguntar): criar atalhos no app Atalhos ("cria um
    atalho chamado Estudar que liga o Foco Estudo e abre as Notas"),
    criar/editar arquivos e notas, criar
    projetos de codigo (ex.: PES27) e rodar o teste deles, organizar
    Downloads (mover, nunca apagar), lembretes, eventos de calendario,
    trocar papel de parede e ajustes do sistema, abrir apps,
    pesquisar na web e resumir, calcular.
  - Pergunta antes: apagar qualquer coisa, instalar pacotes do
    sistema (apt), enviar mensagens/arquivos para fora, gastar.
    Nesses casos o plano para e pede confirmacao (botao no Spotlight
    lateral, ou --confirmar na linha de comando).

Modos de pensamento (Configurar Muse): offline (este motor de
acoes, sempre funciona), nuvem gratis com a chave do Gustavo, ou
modelo local (Ollama). As ACOES rodam neste motor em qualquer modo.

Uso:
  agente.py "cria um projeto PES27 e um lembrete pra treinar"
  agente.py --confirmar "instala o pacote htop"
  agente.py --plano "organiza meus downloads"   # so mostra o plano
"""
import datetime, json, os, re, shutil, subprocess, sys, time
import unicodedata, urllib.parse, urllib.request

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HOME, ".local/share/computador-retro")
CONF = os.path.join(HOME, ".config/computador-retro")
os.makedirs(DATA, exist_ok=True); os.makedirs(CONF, exist_ok=True)


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t)
                   if unicodedata.category(c) != "Mn").lower()


def load_json(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def save_json(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)


def ilha(texto):
    try:
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        import ilha as _ilha
        _ilha.enviar("muse", "Muse trabalhando", texto, duracao=8)
    except Exception:
        pass


# ---------------- acoes (cada uma retorna texto curto) ----------------

def acao_projeto(nome):
    """Cria projeto de codigo completo e roda o teste dele."""
    limpo = re.sub(r"[^A-Za-z0-9 _-]", "", nome).strip() or "Projeto"
    pasta = os.path.join(HOME, "Projetos", limpo.replace(" ", "-"))
    os.makedirs(os.path.join(pasta, "assets"), exist_ok=True)
    eh_futebol = any(p in sem_acento(limpo)
                     for p in ("pes", "fifa", "futebol", "game", "jogo"))
    titulo = limpo
    readme = (f"# {titulo}\n\nProjeto criado pelo Muse no Computador "
              f"Retrô em {datetime.date.today().strftime('%d/%m/%Y')}.\n\n"
              "## Como rodar\n\n```bash\npython3 main.py\n```\n\n"
              "## Ideias\n\n- [ ] Menu inicial\n- [ ] Partida rápida\n"
              "- [ ] Times e uniformes\n- [ ] Torneio\n")
    with open(os.path.join(pasta, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)
    if eh_futebol:
        codigo = '''#!/usr/bin/env python3
"""''' + titulo + ''' - jogo de futebol (comeco).

Menu + campo desenhado com tkinter (sem instalar nada).
Rode: python3 main.py   |   Teste: python3 main.py --teste
"""
import sys

TIMES = ["Brasil", "Argentina", "Franca", "Espanha"]

def partida_rapida():
    return f"{TIMES[0]} x {TIMES[1]} - partida rapida pronta pra jogar!"

def main():
    if "--teste" in sys.argv:
        print(partida_rapida())
        print("teste ok")
        return
    import tkinter as tk
    r = tk.Tk(); r.title("''' + titulo + '''"); r.geometry("960x600")
    c = tk.Canvas(r, bg="#1d7a35", highlightthickness=0)
    c.pack(fill="both", expand=True)
    c.create_rectangle(40, 40, 920, 520, outline="white", width=3)
    c.create_line(480, 40, 480, 520, fill="white", width=3)
    c.create_oval(400, 200, 560, 360, outline="white", width=3)
    c.create_text(480, 90, text="''' + titulo.upper() + '''",
                  fill="white", font=("Noto Sans", 34, "bold"))
    tk.Button(r, text="Partida rapida", font=("Noto Sans", 16, "bold"),
              command=lambda: c.create_text(
                  480, 300, text=partida_rapida(), fill="yellow",
                  font=("Noto Sans", 18, "bold"))).pack(pady=8)
    r.mainloop()

if __name__ == "__main__":
    main()
'''
    else:
        codigo = ('#!/usr/bin/env python3\n"""' + titulo + '"""\n'
                  'import sys\n\ndef main():\n'
                  '    print("Ola do ' + titulo + '!")\n\n'
                  'if __name__ == "__main__":\n    main()\n')
    with open(os.path.join(pasta, "main.py"), "w", encoding="utf-8") as f:
        f.write(codigo)
    with open(os.path.join(pasta, ".gitignore"), "w", encoding="utf-8") as f:
        f.write("__pycache__/\n*.pyc\n")
    with open(os.path.join(pasta, "assets", "LEIA-ME.txt"), "w",
              encoding="utf-8") as f:
        f.write("Coloque imagens, sons e uniformes aqui.\n")
    teste = subprocess.run([sys.executable, os.path.join(pasta, "main.py"),
                            "--teste"], capture_output=True, text=True,
                           timeout=30)
    saida = (teste.stdout or "").strip().splitlines()
    detalhe = saida[0] if saida else "sem saida"
    return (f"Projeto {titulo} criado em ~/Projetos/"
            f"{os.path.basename(pasta)} com README, main.py e assets. "
            f"Teste rodou: {detalhe}")


def acao_organizar_downloads():
    base = os.path.join(HOME, "Downloads")
    os.makedirs(base, exist_ok=True)
    tipos = {".jpg": "Imagens", ".jpeg": "Imagens", ".png": "Imagens",
             ".gif": "Imagens", ".webp": "Imagens", ".mp4": "Videos",
             ".mkv": "Videos", ".mp3": "Musicas", ".pdf": "Documentos",
             ".txt": "Documentos", ".md": "Documentos", ".doc": "Documentos",
             ".docx": "Documentos", ".zip": "Compactados",
             ".apk": "Apps", ".exe": "Apps", ".ipa": "Apps",
             ".stl": "3D", ".3mf": "3D", ".gcode": "3D"}
    movidos = 0
    for nome in sorted(os.listdir(base)):
        origem = os.path.join(base, nome)
        if not os.path.isfile(origem):
            continue
        destino_dir = os.path.join(
            base, tipos.get(os.path.splitext(nome)[1].lower(), "Outros"))
        os.makedirs(destino_dir, exist_ok=True)
        destino = os.path.join(destino_dir, nome)
        if os.path.exists(destino):  # nunca sobrescreve
            raiz, ext = os.path.splitext(nome)
            destino = os.path.join(destino_dir, f"{raiz}-copia{ext}")
        shutil.move(origem, destino)
        movidos += 1
    return (f"Downloads organizado: {movidos} arquivo(s) movido(s) para "
            "pastas por tipo (Imagens, Videos, Documentos, Apps, 3D...). "
            "Nada foi apagado.")


def acao_lembrete(texto):
    caminho = os.path.join(CONF, "lembretes.json")
    itens = load_json(caminho, [])
    if not isinstance(itens, list):
        itens = []
    agora = datetime.datetime.now().isoformat(timespec="seconds")
    itens.append({"texto": texto, "feito": False, "lista": "Lembretes",
                  "data": agora, "quando": agora})
    save_json(caminho, itens)
    # compatibilidade com o lembrete antigo do Spotlight
    antigos = load_json(os.path.join(DATA, "lembretes-muse.json"), [])
    antigos.append({"texto": texto,
                    "quando": datetime.datetime.now().isoformat()})
    save_json(os.path.join(DATA, "lembretes-muse.json"), antigos)
    return f"Lembrete criado: {texto}"


def acao_nota(titulo, texto=""):
    caminho = os.path.join(DATA, "notas.json")
    notas = load_json(caminho, [])
    if not isinstance(notas, list):
        notas = []
    notas.insert(0, {"t": titulo, "x": f"{titulo}\n{texto}".strip(),
                     "pasta": "Ideias",
                     "data": datetime.datetime.now().isoformat(),
                     "fixada": False})
    save_json(caminho, notas)
    return f"Nota '{titulo}' criada no app Notas (pasta Ideias)."


def acao_evento(texto, data=None):
    caminho = os.path.join(DATA, "eventos.json")
    eventos = load_json(caminho, {})
    dia = (data or datetime.date.today()).isoformat()
    eventos.setdefault(dia, []).append(texto)
    save_json(caminho, eventos)
    return f"Evento '{texto}' marcado no Calendario para {dia}."


def acao_papel_parede(qual="aurora"):
    # HQ (1890): antes copiava a de 630x360 por cima da copia boa
    # em Pictures e o desktop inteiro ficava borrado; a chave
    # tambem era "papel_de_parede", que nenhum leitor reconhece
    # (todos leem "papel_parede"), e o xfconf so ia pro monitor0/
    # Virtual-1, nunca pro monitorHDMI-1 do PC real (2026-12-26)
    sys.path.insert(0, os.path.join(PROJ, "apps"))
    from configuracoes import (aplicar_papel_xfconf, aurora_hq,
                               pasta_usuario)
    origem = aurora_hq()
    destino = pasta_usuario("imagens", "papel-de-parede-aurora.jpg")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    if os.path.exists(origem) and \
            os.path.abspath(origem) != os.path.abspath(destino):
        shutil.copyfile(origem, destino)
    aplicar_papel_xfconf(destino)
    cfg = load_json(os.path.join(CONF, "config.json"), {})
    cfg.pop("papel_de_parede", None)
    cfg["papel_parede"] = destino
    save_json(os.path.join(CONF, "config.json"), cfg)
    return "Papel de parede trocado para a aurora do Gustavo."


def acao_ajuste(chave, valor, rotulo):
    caminho = os.path.join(CONF, "config.json")
    cfg = load_json(caminho, {})
    cfg[chave] = valor
    save_json(caminho, cfg)
    return f"Ajuste aplicado: {rotulo}."


def acao_pesquisar_resumir(termo):
    """Busca na web (DuckDuckGo HTML) e resume os primeiros resultados."""
    url = ("https://html.duckduckgo.com/html/?q="
           + urllib.parse.quote(termo))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            html = r.read().decode("utf-8", "ignore")
    except Exception as e:
        return f"Nao consegui pesquisar agora ({type(e).__name__})."
    trechos = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', html, re.S)
    limpos = []
    for t in trechos[:3]:
        t = re.sub(r"<[^>]+>", "", t)
        t = re.sub(r"\s+", " ", t).strip()
        if t:
            limpos.append(t)
    if not limpos:
        return f"Pesquisei '{termo}', mas nao veio resumo legivel."
    return f"Resumo de '{termo}': " + " | ".join(limpos)[:600]


def acao_instalar_pacote(pacote):
    pacote = re.sub(r"[^a-z0-9.+-]", "", pacote.lower())
    if not pacote:
        return "Nome de pacote invalido."
    r = subprocess.run(["sudo", "-n", "apt-get", "install", "-y", pacote],
                       capture_output=True, text=True, timeout=600)
    if r.returncode == 0:
        return f"Pacote {pacote} instalado."
    return (f"Nao consegui instalar {pacote} sozinho (precisa de senha de "
            "administrador ou internet). Deixei o comando pronto: "
            f"sudo apt install {pacote}")


def acao_apagar(alvo):
    caminho = os.path.expanduser(alvo)
    if not caminho.startswith(HOME) or caminho == HOME:
        return "Por seguranca so apago dentro da sua pasta pessoal."
    if os.path.isdir(caminho):
        shutil.rmtree(caminho)
    elif os.path.exists(caminho):
        os.remove(caminho)
    else:
        return f"Nao achei {alvo} para apagar."
    return f"Apagado: {alvo}"


# ---------------- plano ----------------

class Etapa:
    def __init__(self, titulo, funcao, precisa_confirmar=False, motivo=""):
        self.titulo = titulo
        self.funcao = funcao
        self.precisa_confirmar = precisa_confirmar
        self.motivo = motivo
        self.estado = "pendente"   # pendente|fazendo|feito|esperando|erro
        self.resultado = ""


def _abrir_muft():
    import subprocess
    subprocess.Popen(
        [sys.executable, os.path.join(PROJ, "apps/muft_playground.py")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True)
    return ("Abri o Muft Playground: lições passo a passo, editor "
            "e prévia ao vivo pra você criar seus apps em Muft.")


def montar_plano(texto):
    """Entende o pedido em portugues e monta etapas executaveis."""
    t = texto.strip()
    s = sem_acento(t)
    etapas = []

    # criar atalho no app Atalhos (v10.10): "cria um atalho chamado
    # Estudar que liga o Foco Estudo e abre as Notas" — cria de
    # verdade no mesmo arquivo do app; as acoes dentro do atalho
    # NAO executam agora, so quando ele tocar no play do cartao.
    try:
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        import atalhos_usuario as _atalhos
        _pedido = _atalhos.interpretar_pedido(t)
    except Exception:
        _pedido = None
    if _pedido:
        return [Etapa(f"Criar o atalho {_pedido['nome']} no app Atalhos",
                      lambda texto=t: _atalhos.criar_pelo_agente(texto)[1])]

    # Muft Playground: "cria um app no Muft...", "abre o Muft"
    if "muft" in s:
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        import muft_playground as _muft
        if any(p in s for p in ("cria", "criar", "crie", "faz",
                                "fazer", "monta", "montar")):
            return [Etapa("Criar o app no Muft Playground",
                          lambda texto=t:
                              _muft.criar_app_pelo_agente(texto))]
        return [Etapa("Abrir o Muft Playground", _abrir_muft)]

    m = re.search(r"(?:cria|criar|crie|monta|montar|comeca|comecar|inicia|"
                  r"iniciar|faz|fazer)\s+(?:um\s+|o\s+|meu\s+)?"
                  r"(?:projeto|jogo|game|app|programa)\s+(?:do\s+|de\s+|"
                  r"chamado\s+|nome\s+)?([A-Za-z0-9 _-]{2,40})", t, re.I)
    if m:
        nome = m.group(1).strip(" .")
        nome = re.split(r"\s+e\s+", nome)[0]
        etapas.append(Etapa(f"Criar o projeto {nome} com codigo inicial",
                            lambda n=nome: acao_projeto(n)))
    if "organiza" in s and ("download" in s or "arquivo" in s or "pasta" in s):
        etapas.append(Etapa("Organizar a pasta Downloads por tipo",
                            acao_organizar_downloads))
    m = re.search(r"(?:lembra|lembrete|me lembra)(?:\s+de)?\s+(.+)", t, re.I)
    if m and "projeto" not in sem_acento(m.group(1))[:12]:
        txt = re.split(r"\s+e\s+(?:cria|faz|organiza)", m.group(1))[0]
        etapas.append(Etapa("Criar lembrete",
                            lambda x=txt.strip(" ."): acao_lembrete(x)))
    m = re.search(r"(?:anota|nota|escreve uma nota)(?:\s+que|\s*:)?\s+(.+)",
                  t, re.I)
    if m:
        txt = m.group(1).strip(" .")
        etapas.append(Etapa("Criar nota",
                            lambda x=txt: acao_nota(x[:48], x)))
    m = re.search(r"(?:marca|agenda|evento)(?:\s+no calendario)?\s+(.+)", t, re.I)
    if m and "lembrete" not in s:
        txt = m.group(1).strip(" .")
        etapas.append(Etapa("Marcar no Calendario",
                            lambda x=txt: acao_evento(x)))
    if "papel de parede" in s or "wallpaper" in s:
        etapas.append(Etapa("Trocar o papel de parede",
                            lambda: acao_papel_parede("aurora")))
    if "ilha" in s and any(p in s for p in ("desliga", "desativa", "tira")):
        etapas.append(Etapa("Desativar a Ilha Dinamica",
                            lambda: acao_ajuste("ilha_dinamica", False,
                                                "Ilha Dinamica desligada")))
    if "ilha" in s and not any(p in s for p in ("desliga", "desativa")) and \
            any(p in s for p in ("liga", "ativa", "poe", "coloca")):
        etapas.append(Etapa("Ativar a Ilha Dinamica",
                            lambda: acao_ajuste("ilha_dinamica", True,
                                                "Ilha Dinamica ligada")))
    m = re.search(r"(?:pesquisa|pesquisar|procura|busca|buscar)\s+(.+?)\s+"
                  r"(?:e\s+)?(?:resume|resumir|resumo)", t, re.I)
    if m:
        termo = m.group(1).strip()
        etapas.append(Etapa(f"Pesquisar e resumir: {termo}",
                            lambda x=termo: acao_pesquisar_resumir(x)))
    m = re.search(r"(?:instala|instalar)\s+(?:o\s+|a\s+)?(?:pacote\s+|app\s+|"
                  r"programa\s+)?([a-z0-9.+-]{2,40})", s)
    if m and "projeto" not in s:
        pacote = m.group(1)
        etapas.append(Etapa(f"Instalar o pacote {pacote}",
                            lambda p=pacote: acao_instalar_pacote(p),
                            precisa_confirmar=True,
                            motivo="instalar pacote do sistema"))
    m = re.search(r"(?:apaga|apagar|deleta|deletar|remove|remover|exclui)\s+"
                  r"(?:o\s+|a\s+)?(?:arquivo\s+|pasta\s+)?(\S+)", t, re.I)
    if m:
        alvo = m.group(1).strip(" .")
        etapas.append(Etapa(f"Apagar {alvo}",
                            lambda a=alvo: acao_apagar(a),
                            precisa_confirmar=True, motivo="apagar arquivo"))
    if any(p in s for p in ("envia", "manda", "compartilha")) and \
            any(p in s for p in ("arquivo", "foto", "documento")):
        etapas.append(Etapa("Enviar arquivo",
                            lambda: "Use o app AirDrop para escolher quem "
                                    "recebe; nao envio sem voce escolher.",
                            precisa_confirmar=True,
                            motivo="enviar para fora do computador"))
    return etapas


def executar(texto, confirmar=False, progresso=None):
    """Executa o plano. progresso(etapa) e chamado a cada mudanca.
    Retorna (etapas, resumo). Para nas etapas que precisam confirmar
    se confirmar=False."""
    etapas = montar_plano(texto)
    if not etapas:
        return etapas, None
    ilha("Plano com %d etapa(s): %s" % (len(etapas), texto[:60]))
    for etapa in etapas:
        if etapa.precisa_confirmar and not confirmar:
            etapa.estado = "esperando"
            if progresso:
                progresso(etapa)
            continue
        etapa.estado = "fazendo"
        if progresso:
            progresso(etapa)
        try:
            etapa.resultado = etapa.funcao()
            etapa.estado = "feito"
        except Exception as e:
            etapa.resultado = f"Deu erro: {type(e).__name__}: {e}"
            etapa.estado = "erro"
        if progresso:
            progresso(etapa)
    feitos = [e.resultado for e in etapas if e.estado == "feito"]
    esperando = [e for e in etapas if e.estado == "esperando"]
    resumo = "\n".join("OK: " + r for r in feitos)
    if esperando:
        resumo += ("\nPreciso da sua confirmacao para: "
                   + ", ".join(e.titulo for e in esperando)
                   + " (apagar, instalar pacote e enviar eu nao faco "
                     "sozinho).")
    ilha("Pronto! " + (feitos[0][:70] if feitos else "Plano executado."))
    return etapas, resumo


def main():
    args = sys.argv[1:]
    confirmar = "--confirmar" in args
    so_plano = "--plano" in args
    texto = " ".join(a for a in args if not a.startswith("--")).strip()
    if not texto:
        print(__doc__); return 1
    if so_plano:
        for e in montar_plano(texto):
            print(("Pausa: " if e.precisa_confirmar else "• ") + e.titulo)
        return 0

    def mostrar(e):
        icone = {"fazendo": "…", "feito": "OK", "esperando": "pausa",
                 "erro": "erro"}.get(e.estado, "•")
        print(f"{icone} {e.titulo}"
              + (f" — {e.resultado}" if e.resultado else ""), flush=True)

    etapas, resumo = executar(texto, confirmar=confirmar, progresso=mostrar)
    if not etapas:
        print("Nao entendi como tarefa. Tente: 'cria um projeto PES27', "
              "'organiza meus downloads', 'me lembra de treinar'.")
        return 1
    print("\n" + (resumo or ""))
    return 0


# ---------------- Modo Skydive (v10.7) ----------------
# Equivalente proprio do Skydive: ve a tela (a pilula mostra a
# miniatura ao vivo) e EXECUTA no desktop de verdade — abre apps,
# clica, digita e navega entre janelas com xdotool, passo a passo
# visivel, com botao Parar. Apagar/instalar/enviar continua pedindo
# confirmacao antes (regra do Gustavo).

APPS_DESKTOP = {
    "calculadora": ("Calculadora",
                    [sys.executable, os.path.join(PROJ, "apps/calculadora.py")]),
    "notas": ("Notas", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "notas"]),
    "arquivos": ("Arquivos", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "arquivos"]),
    "calendario": ("Calendário", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "calendario"]),
    "relogio": ("Relógio", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "relogio"]),
    "clima": ("Clima", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "clima"]),
    "galeria": ("Galeria", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "galeria"]),
    "atalhos": ("Atalhos", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "atalhos"]),
    "traduzir": ("Traduzir", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "traduzir"]),
    "telefone": ("Telefone", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "telefone"]),
    "camera": ("Câmera", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "camera"]),
    "biblioteca": ("Biblioteca de Aplicativos",
                   [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "biblioteca"]),
    "launcher": ("Launcher", [sys.executable, os.path.join(PROJ, "apps/launcher.py")]),
    "muft": ("Muft Playground",
             [sys.executable, os.path.join(PROJ, "apps/muft_playground.py")]),
    "ajustes": ("Ajustes", [sys.executable, os.path.join(PROJ, "apps/ajustes.py")]),
    "configuracoes": ("Ajustes", [sys.executable, os.path.join(PROJ, "apps/ajustes.py")]),
    "lembretes": ("Lembretes", [sys.executable, os.path.join(PROJ, "apps/lembretes.py")]),
    "terminal": ("Terminal", [sys.executable, os.path.join(PROJ, "apps/terminal.py")]),
    "chatgpt": ("ChatGPT", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "chatgpt"]),
    "chat": ("ChatGPT", [sys.executable, os.path.join(PROJ, "apps/apps_v9.py"), "chatgpt"]),
}


def _xdo(*args, timeout=10):
    return subprocess.run(["xdotool", *args], capture_output=True,
                          text=True, timeout=timeout)


def _esperar(segundos, parar=None):
    fim = time.time() + segundos
    while time.time() < fim:
        if parar and parar():
            return False
        time.sleep(0.05)
    return True


def focar_janela(titulo, timeout=6.0, parar=None):
    """Espera a janela aparecer e traz pra frente (navega entre janelas)."""
    fim = time.time() + timeout
    while time.time() < fim:
        if parar and parar():
            return False
        r = _xdo("search", "--name", f"^{re.escape(titulo)}$")
        ids = [i for i in r.stdout.split() if i.strip()]
        if ids:
            _xdo("windowactivate", "--sync", ids[-1])
            _esperar(0.35, parar)
            return True
        time.sleep(0.15)
    return False


def geometria_janela(titulo):
    r = _xdo("search", "--name", f"^{re.escape(titulo)}$",
             "getwindowgeometry", "--shell")
    dados = {}
    for linha in r.stdout.splitlines():
        if "=" in linha:
            k, v = linha.split("=", 1)
            dados[k] = v
    try:
        return (int(dados["X"]), int(dados["Y"]),
                int(dados["WIDTH"]), int(dados["HEIGHT"]))
    except Exception:
        return None


def clicar(x, y, parar=None):
    _xdo("mousemove", "--sync", str(int(x)), str(int(y)))
    _esperar(0.25, parar)
    _xdo("click", "1")
    _esperar(0.3, parar)


def digitar_texto(texto, parar=None):
    _xdo("type", "--delay", "45", texto, timeout=60)
    _esperar(0.3, parar)


def _teclas_conta(expr):
    mapa = {"+": "plus", "-": "minus", "*": "asterisk", "x": "asterisk",
            "×": "asterisk", "/": "slash", "÷": "slash", "%": "percent",
            ".": "period", ",": "comma", "(": "parenleft",
            ")": "parenright", "=": "Return"}
    teclas = []
    for ch in expr.replace(" ", ""):
        if ch.isdigit():
            teclas.append(ch)
        elif ch in mapa:
            teclas.append(mapa[ch])
    return teclas


def _resultado_conta(expr):
    # porcentagem igual a Calculadora: 250 + 10% = 275
    m = re.fullmatch(r"\s*([0-9.,]+)\s*([+\-])\s*([0-9.,]+)%\s*", expr)
    if m:
        base = float(m.group(1).replace(",", "."))
        pct = float(m.group(3).replace(",", "."))
        valor = base * (1 + pct / 100) if m.group(2) == "+" \
            else base * (1 - pct / 100)
        return int(valor) if valor == int(valor) else valor
    limpa = expr.replace("x", "*").replace("×", "*").replace("÷", "/")
    limpa = limpa.replace(",", ".").replace("%", "/100")
    if not re.fullmatch(r"[0-9\.\+\-\*/\(\) ]+", limpa):
        return None
    try:
        valor = eval(limpa, {"__builtins__": {}}, {})
    except Exception:
        return None
    if isinstance(valor, float) and valor == int(valor):
        valor = int(valor)
    return valor


def executar_skydive(texto, progresso=None, parar=None, confirmar=False):
    """Executa o pedido no desktop, passo a passo visivel.
    progresso(titulo, estado, resultado) a cada passo.
    parar() -> True interrompe entre os passos.
    Retorna o resumo final em portugues."""
    parar = parar or (lambda: False)

    def avisar(titulo, estado, resultado=""):
        if progresso:
            progresso(titulo, estado, resultado)

    s = sem_acento(texto)
    passos = []  # (titulo, funcao -> resultado)

    # 1) perigo primeiro: apagar/instalar/enviar pede confirmacao
    plano = montar_plano(texto)
    perigosas = [e for e in plano if e.precisa_confirmar]
    if perigosas and not confirmar:
        for e in perigosas:
            avisar(e.titulo, "esperando",
                   "Preciso da sua confirmacao antes (regra sua).")
        return ("Parei antes de: "
                + ", ".join(e.titulo for e in perigosas)
                + ". Confirme na pilula pra eu fazer.")

    # 2) projeto / organizar / lembrete / nota do motor autonomo
    # (2026-12-26: Muft/papel/ilha/pesquisa ficavam de fora e o
    # pedido caia na "conversa" — "cria um app no Muft" no Skydive
    # nao executava aqui, so via import pesado do apps_v9)
    criando_atalho = any(e.titulo.startswith("Criar o atalho")
                         for e in plano)
    for e in plano:
        if e.titulo.startswith(("Criar o projeto", "Organizar",
                                "Criar lembrete", "Criar nota",
                                "Criar o atalho",
                                "Criar o app no Muft",
                                "Abrir o Muft",
                                "Marcar no Calendario",
                                "Trocar o papel de parede",
                                "Ativar a Ilha", "Desativar a Ilha",
                                "Pesquisar e resumir")):
            passos.append((e.titulo, e.funcao))

    # 3) abrir app + agir nele
    # dentro de "cria um atalho ... que abre as Notas", abrir e acao
    # do atalho, nao ordem pra agora
    m_conta = None if criando_atalho else re.search(
        r"calcula(?:r)?\s+([0-9][0-9\s\.,\+\-\*/x×÷%\(\)]*)",
        texto, re.I)
    m_abre = None if criando_atalho else re.search(
        r"(?:abre|abrir|abra)\s+(?:o\s+|a\s+)?([a-zçãõáéíóú ]+)", s)
    alvo = None
    # o plano ja abre/cria o Muft sozinho: nao abrir duas vezes
    _muft_no_plano = any(e.titulo.startswith(
        ("Criar o app no Muft", "Abrir o Muft")) for e in plano)
    if m_conta:
        alvo = "calculadora"
    elif m_abre and not _muft_no_plano:
        for palavra in m_abre.group(1).split():
            if palavra in APPS_DESKTOP:
                alvo = palavra
                break
    if alvo:
        titulo_janela, comando = APPS_DESKTOP[alvo]

        def abrir(titulo_janela=titulo_janela, comando=comando):
            subprocess.Popen(comando, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,
                             start_new_session=True)
            if focar_janela(titulo_janela, parar=parar):
                return f"{titulo_janela} aberto e na frente."
            return f"{titulo_janela} chamado (janela demorou a aparecer)."

        passos.append((f"Abrir {titulo_janela}", abrir))

    if m_conta:
        expr = m_conta.group(1).strip(" .")

        def calcular(expr=expr):
            focar_janela("Calculadora", parar=parar)
            geo = geometria_janela("Calculadora")
            if geo:
                clicar(geo[0] + geo[2] // 2, geo[1] + 90, parar)
            teclas = _teclas_conta(expr)
            for tecla in teclas:
                if parar():
                    return "Parei no meio da conta."
                _xdo("key", tecla)
                _esperar(0.28, parar)
            _xdo("key", "Return")
            _esperar(0.6, parar)
            valor = _resultado_conta(expr)
            if valor is None:
                return f"Digitei {expr} na Calculadora e apertei igual."
            return f"{expr} = {valor} (digitado na Calculadora de verdade)."

        passos.append((f"Calcular {expr} clicando/digitando", calcular))

    m_escreve = None if criando_atalho else re.search(
        r"(?:escreve|digita|anota)\s+[\"“](.+?)[\"”]", texto, re.I)
    if m_escreve and alvo:
        conteudo = m_escreve.group(1)
        titulo_janela = APPS_DESKTOP[alvo][0]

        def escrever(conteudo=conteudo, titulo_janela=titulo_janela):
            focar_janela(titulo_janela, parar=parar)
            geo = geometria_janela(titulo_janela)
            if geo:
                clicar(geo[0] + int(geo[2] * 0.65),
                       geo[1] + int(geo[3] * 0.4), parar)
            digitar_texto(conteudo, parar)
            return f"Escrevi no {titulo_janela}: {conteudo}"

        passos.append((f"Digitar no {titulo_janela}", escrever))

    if not passos:
        # conversa normal do agente (otimizado, em thread na pilula)
        return None

    resultados = []
    for titulo, funcao in passos:
        if parar():
            avisar(titulo, "parado", "Voce apertou Parar.")
            return "Parei como voce pediu. " + " ".join(resultados)
        avisar(titulo, "fazendo")
        try:
            resultado = funcao()
            estado = "feito"
        except Exception as e:
            resultado = f"Deu erro: {type(e).__name__}: {e}"
            estado = "erro"
        avisar(titulo, estado, resultado)
        resultados.append(resultado)
        _esperar(0.4, parar)
    return " ".join(resultados)


def resposta_local(texto):
    """Fatos locais de verdade, sem IA e sem internet: hora, data,
    memoria/disco. None = nao e fato local (ai e conversa: IA na
    nuvem se configurada, aviso honesto se nao). Nada de frase
    enlatada se passando por pensamento."""
    s = sem_acento(texto.strip())
    if "hora" in s and ("que" in s or "quantas" in s):
        return "Agora são " + datetime.datetime.now().strftime("%H:%M") + "."
    if ("dia" in s and ("hoje" in s or "que" in s)) or "data de hoje" in s:
        dias = ["segunda-feira", "terça-feira", "quarta-feira",
                "quinta-feira", "sexta-feira", "sábado", "domingo"]
        h = datetime.date.today()
        return f"Hoje é {dias[h.weekday()]}, {h.strftime('%d/%m/%Y')}."
    if any(p in s for p in ("memoria", "ram", "espaco",
                            "armazenamento", "disco livre")):
        try:
            mem = open("/proc/meminfo").read()
            total = int(re.search(r"MemTotal:\s+(\d+)", mem).group(1)) // 1024
            livre = int(re.search(r"MemAvailable:\s+(\d+)",
                                  mem).group(1)) // 1024
            st = os.statvfs(HOME)
            disco = st.f_bavail * st.f_frsize // (1024 ** 3)
            return (f"RAM: {livre} MB livres de {total} MB. "
                    f"Disco livre: {disco} GB.")
        except Exception:
            return None
    return None


if __name__ == "__main__":
    sys.exit(main())
