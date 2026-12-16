#!/usr/bin/env python3
"""Muse agente autonomo do Computador Retro (v10.2).

IA de verdade capaz de fazer coisas sozinha, com plano em etapas
mostrado na tela e niveis de permissao:

  - Sozinho (sem perguntar): criar/editar arquivos e notas, criar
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
    itens.append({"texto": texto, "feito": False, "lista": "Lembretes",
                  "quando": datetime.datetime.now().isoformat()})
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
    origem = os.path.join(PROJ, "assets", "papel-de-parede-aurora.jpg")
    destino = os.path.join(HOME, "Pictures", "papel-de-parede-aurora.jpg")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    if os.path.exists(origem):
        shutil.copyfile(origem, destino)
    for prop in ("/backdrop/screen0/monitor0/workspace0/last-image",
                 "/backdrop/screen0/monitorVirtual-1/workspace0/last-image"):
        subprocess.run(["xfconf-query", "-c", "xfce4-desktop", "-p", prop,
                        "-s", destino], capture_output=True)
    cfg = load_json(os.path.join(CONF, "config.json"), {})
    cfg["papel_de_parede"] = destino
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


def montar_plano(texto):
    """Entende o pedido em portugues e monta etapas executaveis."""
    t = texto.strip()
    s = sem_acento(t)
    etapas = []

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
    resumo = "\n".join("✅ " + r for r in feitos)
    if esperando:
        resumo += ("\n⏸ Preciso da sua confirmacao para: "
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
            print(("⏸ " if e.precisa_confirmar else "• ") + e.titulo)
        return 0

    def mostrar(e):
        icone = {"fazendo": "⏳", "feito": "✅", "esperando": "⏸",
                 "erro": "❌"}.get(e.estado, "•")
        print(f"{icone} {e.titulo}"
              + (f" — {e.resultado}" if e.resultado else ""), flush=True)

    etapas, resumo = executar(texto, confirmar=confirmar, progresso=mostrar)
    if not etapas:
        print("Nao entendi como tarefa. Tente: 'cria um projeto PES27', "
              "'organiza meus downloads', 'me lembra de treinar'.")
        return 1
    print("\n" + (resumo or ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
