#!/usr/bin/env python3
"""Exportar/importar TODAS as configuracoes do Computador Retro.

Um unico arquivo .zip que o Gustavo configura do jeito dele, exporta e
manda aqui pra virar o padrao. Dentro vai: manifest.json, config.json
(aparencia, memoria virtual, modos, dock, apps), muse.json SEM a chave
de API, tela-bloqueio.json, foco.json (modos de Foco),
atalhos-usuario.json (atalhos criados por ele), launcher.json, o
papel de parede (imagem de verdade) e a foto do usuario, se houver.
Nenhum segredo entra no arquivo.
Uso: configuracoes.py exportar <arquivo.zip> | importar <arquivo.zip> | listar <arquivo.zip>
"""
import base64, json, os, re, shutil, subprocess, sys, zipfile

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(HOME, ".config/computador-retro")
FORMATO = "computador-retro-configuracoes"
VERSAO_FORMATO = 1
# chaves que NUNCA saem no export (segredos)
SEGREDOS = {"chave", "api_key", "token", "senha", "password", "codigo_hash"}

BLOQUEIO_PADRAO = {
    "papel_parede": "",            # vazio = aurora padrao
    "relogio_estilo": "classico",  # classico | fino | negrito | arredondado
    "relogio_cor": "#ffffff",
    "relogio_tamanho": 96,
    "data_formato": "completa",    # completa | curta | sem_data
    "widget_clima": True,
    "widget_bateria": True,
    "widget_calendario": True,
    "nome": "Gustavo",
    "foto": "",
    "desfoque": 0,                 # 0..30
    "escurecer": 0,                # 0..80 (%)
}

# Pastas do usuario com o nome REAL do sistema (correcao
# 2026-12-26, PC real do Gustavo): no Mint em portugues elas sao
# Documentos/Imagens/Area de Trabalho/Musica/Videos, mas o Retro
# so procurava Documents/Pictures/Desktop/Music/Videos -- o
# Spotlight nao achava arquivo nenhum, o Arquivos abria
# Documentos/Imagens vazios e a Galeria nao via as fotos de
# verdade (so a Pictures antiga que o proprio Retro criou).
# A verdade e o ~/.config/user-dirs.dirs do XDG; sem ele, vale a
# pasta que existir (pt primeiro, depois o ingles antigo).
_PASTAS_USUARIO = {
    "documentos": ("XDG_DOCUMENTS_DIR", "Documentos", "Documents"),
    "imagens": ("XDG_PICTURES_DIR", "Imagens", "Pictures"),
    "area_de_trabalho": ("XDG_DESKTOP_DIR", "Área de Trabalho",
                         "Desktop"),
    "downloads": ("XDG_DOWNLOAD_DIR", "Downloads", "Downloads"),
    "musica": ("XDG_MUSIC_DIR", "Música", "Music"),
    "videos": ("XDG_VIDEOS_DIR", "Vídeos", "Videos"),
}
_cache_user_dirs = {"mtime": None, "dirs": {}}


def _user_dirs_xdg():
    caminho = os.path.join(HOME, ".config/user-dirs.dirs")
    try:
        mtime = os.path.getmtime(caminho)
    except OSError:
        return {}
    if _cache_user_dirs["mtime"] == mtime:
        return _cache_user_dirs["dirs"]
    dirs = {}
    try:
        with open(caminho, encoding="utf-8") as f:
            for linha in f:
                m = re.match(r'\s*(XDG_\w+_DIR)="(.*)"\s*$', linha)
                if m:
                    valor = m.group(2).replace("$HOME", HOME)
                    # pasta desligada no XDG aponta pra propria
                    # casa: nao e pasta de verdade, ignora
                    if os.path.normpath(valor) != os.path.normpath(HOME):
                        dirs[m.group(1)] = valor
    except Exception:
        dirs = {}
    _cache_user_dirs.update(mtime=mtime, dirs=dirs)
    return dirs


def pastas_usuario(chave):
    """Todas as variantes que existem da pasta (real do XDG, pt e
    o ingles antigo), sem repetir. Pra BUSCAR: a Pictures antiga
    com capturas do Retro continua aparecendo junto da Imagens
    de verdade. Sem nenhuma no disco, devolve so a principal."""
    xdg, pt, en = _PASTAS_USUARIO[chave]
    candidatas = []
    for caminho in (_user_dirs_xdg().get(xdg),
                    os.path.join(HOME, pt),
                    os.path.join(HOME, en)):
        if caminho and caminho not in candidatas:
            candidatas.append(caminho)
    existentes = [c for c in candidatas if os.path.isdir(c)]
    return existentes or candidatas[:1]


def pasta_usuario(chave, *resto):
    """A pasta principal do usuario (pra ABRIR/GRAVAR): a do XDG
    se existir, senao a pt/en que existir, senao a do XDG (ou a
    pt, que e o nome no Mint/Ubuntu do Gustavo)."""
    principal = pastas_usuario(chave)[0]
    return os.path.join(principal, *resto) if resto else principal


def ler_json_seguro(caminho, padrao):
    """Le JSON sem derrubar quem le e sem perder ajuste bom.

    Anti-bug 2026-12-26 (PC real, HD com SMART BAD): config
    cortada no meio de uma gravacao voltava TODOS os ajustes
    pro padrao, e JSON valido de tipo errado (lista/texto)
    derrubava cfg.get na Dock/barra. Agora: tipo tem que
    casar com o padrao (dict/list) e, se o arquivo principal
    estiver cortado/errado, a copia boa .bak (guardada a cada
    gravacao) e que vale."""
    for alvo in (caminho, caminho + ".bak"):
        try:
            with open(alvo, encoding="utf-8") as f:
                dados = json.load(f)
        except Exception:
            continue
        if isinstance(padrao, (dict, list)) and \
                not isinstance(dados, type(padrao)):
            continue
        return dados
    return padrao


def salvar_json_atomico(caminho, dados, indent=2):
    """Grava JSON sem nunca deixar arquivo cortado pra tras.

    Antes open("w") truncava na hora e escrevia depois: queda
    de energia/HD falhando no meio apagava os ajustes. Agora
    serializa primeiro (erro nao toca no arquivo), escreve
    num temporario na mesma pasta, guarda a versao boa atual
    em .bak e so entao troca com os.replace (atomico)."""
    texto = json.dumps(dados, ensure_ascii=False, indent=indent)
    pasta = os.path.dirname(caminho)
    if pasta:
        os.makedirs(pasta, exist_ok=True)
    tmp = "%s.tmp%d" % (caminho, os.getpid())
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(texto)
            f.flush()
            os.fsync(f.fileno())
        # copia boa de reserva: so se o atual ainda le direito
        try:
            with open(caminho, encoding="utf-8") as f:
                json.load(f)
            shutil.copyfile(caminho, caminho + ".bak")
        except Exception:
            pass
        os.replace(tmp, caminho)
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass
    try:
        fd = os.open(pasta or ".", os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except Exception:
        pass


def _ler_json(caminho, padrao):
    return ler_json_seguro(caminho, padrao)

def _salvar_json(caminho, dados):
    salvar_json_atomico(caminho, dados, indent=2)

def _sem_segredos(dados):
    if isinstance(dados, dict):
        return {k: _sem_segredos(v) for k, v in dados.items()
                if k.lower() not in SEGREDOS}
    if isinstance(dados, list):
        return [_sem_segredos(v) for v in dados]
    return dados

def ler_bloqueio():
    cfg = dict(BLOQUEIO_PADRAO)
    cfg.update(_ler_json(os.path.join(CONF, "tela-bloqueio.json"), {}))
    return cfg

def salvar_bloqueio(cfg):
    dados = dict(BLOQUEIO_PADRAO); dados.update(cfg)
    _salvar_json(os.path.join(CONF, "tela-bloqueio.json"), dados)
    return dados

def aurora_hq():
    """Aurora do Gustavo na maior resolucao que existe (1890x1080).

    Correcao de nitidez 2026-12-26 (relato 'parecendo 144p' na TV):
    a aurora comum tem 630x360 e varias superficies de tela cheia
    esticavam essa versao pra 1920 (3x de upscale = borrao), mesmo
    existindo a de 1890 nos assets. No GitHub os binarios nao vao,
    so o .b64: decodifica uma vez, igual ao aplicar-visual.
    """
    hq = os.path.join(PROJ, "assets/papel-de-parede-aurora-1890.jpg")
    if not os.path.isfile(hq) and os.path.isfile(hq + ".b64"):
        try:
            with open(hq + ".b64", "rb") as f:
                dados = base64.b64decode(f.read())
            tmp = hq + ".tmp%d" % os.getpid()
            with open(tmp, "wb") as f:
                f.write(dados)
            os.replace(tmp, hq)
        except Exception:
            pass
    if os.path.isfile(hq):
        return hq
    baixa = os.path.join(PROJ, "assets/papel-de-parede-aurora.jpg")
    return baixa if os.path.isfile(baixa) else hq


def _e_aurora_baixa(caminho):
    """True se e copia da aurora em baixa resolucao (<1000px)."""
    if not caminho or "papel-de-parede-aurora" not in \
            os.path.basename(caminho):
        return False
    try:
        from PIL import Image
        with Image.open(caminho) as img:
            return img.width < 1000
    except Exception:
        return False


def aplicar_papel_xfconf(caminho):
    """Aplica o papel no xfdesktop de verdade (monitor real).

    Antes agente/configuracao inicial so escreviam monitor0 e
    monitorVirtual-1 na area 0: no PC real (monitorHDMI-1) trocar
    o papel nao mudava o desktop. Descobre os monitores do xfconf
    e do xrandr (com hifen) e aplica nas 4 areas, estilo zoom (5,
    cobre sem distorcer). Devolve quantos ajustes entraram.
    """
    mons = []
    try:
        r = subprocess.run(["xfconf-query", "-c", "xfce4-desktop",
                            "-p", "/backdrop", "-l"],
                           capture_output=True, text=True, timeout=10)
        for linha in r.stdout.splitlines():
            m = re.match(r"/backdrop/screen0/(monitor[^/]+)/", linha)
            if m and m.group(1) not in mons:
                mons.append(m.group(1))
    except Exception:
        pass
    try:
        r = subprocess.run(["xrandr"], capture_output=True,
                           text=True, timeout=10)
        for linha in r.stdout.splitlines():
            m = re.match(r"^(\S+) connected", linha)
            if m and "monitor" + m.group(1) not in mons:
                mons.append("monitor" + m.group(1))
    except Exception:
        pass
    if not mons:
        mons = ["monitorHDMI-1", "monitorVGA-1", "monitorDP-1",
                "monitoreDP-1", "monitorVirtual-1", "monitor0"]
    ok = 0
    for mon in mons:
        for ws in range(4):
            base = f"/backdrop/screen0/{mon}/workspace{ws}"
            for prop, tipo, valor in (("image-style", "int", 5),
                                      ("last-image", "string",
                                       caminho)):
                try:
                    r = subprocess.run(
                        ["xfconf-query", "-c", "xfce4-desktop", "-p",
                         f"{base}/{prop}", "-n", "-t", tipo, "-s",
                         str(valor)], capture_output=True,
                        timeout=10)
                    ok += r.returncode == 0
                except Exception:
                    pass
    return ok


def papel_parede_atual(config=None, bloqueio=None):
    """Caminho real da imagem de papel de parede em uso."""
    candidatos = []
    if bloqueio and bloqueio.get("papel_parede"):
        candidatos.append(os.path.expanduser(bloqueio["papel_parede"]))
    if config and config.get("papel_parede"):
        candidatos.append(os.path.expanduser(config["papel_parede"]))
    # padrao: aurora HQ primeiro (a copia em Pictures pode ser a
    # de 630x360 que versoes antigas gravavam por cima da boa)
    candidatos += [aurora_hq(),
                   pasta_usuario("imagens",
                                 "papel-de-parede-aurora.jpg"),
                   os.path.join(HOME, "Pictures/papel-de-parede-aurora.jpg"),
                   os.path.join(PROJ, "assets/papel-de-parede-aurora.jpg")]
    for c in candidatos:
        if c and os.path.isfile(c):
            # escolha salva apontando pra copia baixa da aurora
            # (agente antigo) sobe pra mesma imagem em HQ
            if _e_aurora_baixa(c):
                hq = aurora_hq()
                if os.path.isfile(hq):
                    return hq
            return c
    return None

def dock_atual():
    """Apps da dock, lidos dos launchers do Plank (ordem incluida)."""
    pasta = os.path.join(HOME, ".config/plank/dock1/launchers")
    apps = []
    try:
        for nome in sorted(os.listdir(pasta)):
            if nome.endswith(".dockitem"):
                # 03-spotify.dockitem -> spotify
                apps.append(nome.split("-", 1)[-1][:-len(".dockitem")])
    except Exception:
        pass
    return apps

def exportar(destino):
    config = _sem_segredos(_ler_json(os.path.join(CONF, "config.json"), {}))
    muse = _sem_segredos(_ler_json(os.path.join(CONF, "muse.json"),
                                   {"modo": "offline"}))
    bloqueio = ler_bloqueio()
    config["dock_apps"] = dock_atual() or config.get("dock_apps", [])
    papel = papel_parede_atual(config, bloqueio)
    foto = os.path.expanduser(bloqueio.get("foto") or "")
    # Foco, atalhos criados por ele e Launcher viajam junto (v10.9),
    # sem segredos; modo de Foco ativo nao viaja ligado
    foco = _sem_segredos(_ler_json(os.path.join(CONF, "foco.json"), {}))
    if isinstance(foco, dict):
        foco["ativo"] = None; foco["origem"] = None
    atalhos = _sem_segredos(_ler_json(
        os.path.join(CONF, "atalhos-usuario.json"), {"atalhos": []}))
    launcher = _sem_segredos(_ler_json(
        os.path.join(CONF, "launcher.json"), {"itens": []}))
    conteudo = ["manifest.json", "config.json", "muse.json",
                "tela-bloqueio.json", "foco.json",
                "atalhos-usuario.json", "launcher.json"]
    if papel:
        conteudo.append("papel-de-parede" + os.path.splitext(papel)[1].lower())
    if foto and os.path.isfile(foto):
        conteudo.append("foto-usuario" + os.path.splitext(foto)[1].lower())
    manifest = {"formato": FORMATO, "versao_formato": VERSAO_FORMATO,
                "sistema": "Computador Retrô",
                "conteudo": conteudo,
                "nota": "Sem senhas nem chaves de API. Importe em Ajustes > "
                        "Exportar Configurações."}
    os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        z.writestr("config.json", json.dumps(config, ensure_ascii=False, indent=2))
        z.writestr("muse.json", json.dumps(muse, ensure_ascii=False, indent=2))
        z.writestr("tela-bloqueio.json",
                   json.dumps(bloqueio, ensure_ascii=False, indent=2))
        z.writestr("foco.json",
                   json.dumps(foco, ensure_ascii=False, indent=2))
        z.writestr("atalhos-usuario.json",
                   json.dumps(atalhos, ensure_ascii=False, indent=2))
        z.writestr("launcher.json",
                   json.dumps(launcher, ensure_ascii=False, indent=2))
        if papel:
            z.write(papel, "papel-de-parede" +
                    os.path.splitext(papel)[1].lower())
        if foto and os.path.isfile(foto):
            z.write(foto, conteudo[-1])
    return {"arquivo": destino, "conteudo": conteudo,
            "tamanho": os.path.getsize(destino)}

def listar(caminho):
    with zipfile.ZipFile(caminho) as z:
        return z.namelist()

def importar(caminho):
    with zipfile.ZipFile(caminho) as z:
        nomes = z.namelist()
        manifest = json.loads(z.read("manifest.json"))
        if manifest.get("formato") != FORMATO:
            raise ValueError("Este arquivo não é de configurações do Computador Retrô.")
        config = _sem_segredos(json.loads(z.read("config.json")))
        muse_novo = _sem_segredos(json.loads(z.read("muse.json")))
        bloqueio = json.loads(z.read("tela-bloqueio.json"))
        os.makedirs(CONF, exist_ok=True)
        # papel de parede e foto voltam pra Imagens, com caminho novo
        for nome in nomes:
            if nome.startswith("papel-de-parede."):
                destino = pasta_usuario(
                    "imagens", "papel-de-parede-personalizado" +
                                       os.path.splitext(nome)[1])
                os.makedirs(os.path.dirname(destino), exist_ok=True)
                with z.open(nome) as origem, open(destino, "wb") as saida:
                    shutil.copyfileobj(origem, saida)
                config["papel_parede"] = destino
                bloqueio["papel_parede"] = destino
            if nome.startswith("foto-usuario."):
                destino = pasta_usuario(
                    "imagens", "foto-usuario" + os.path.splitext(nome)[1])
                os.makedirs(os.path.dirname(destino), exist_ok=True)
                with z.open(nome) as origem, open(destino, "wb") as saida:
                    shutil.copyfileobj(origem, saida)
                bloqueio["foto"] = destino
    # muse: mantem as chaves locais existentes (nunca viajam no arquivo)
    muse_atual = _ler_json(os.path.join(CONF, "muse.json"), {})
    if muse_atual.get("chave"):
        muse_novo["chave"] = muse_atual["chave"]
    chaves_locais = {i.get("provedor"): i.get("chave")
                     for i in muse_atual.get("fila_ias") or []
                     if i.get("chave")}
    for item in muse_novo.get("fila_ias") or []:
        if chaves_locais.get(item.get("provedor")):
            item["chave"] = chaves_locais[item["provedor"]]
    _salvar_json(os.path.join(CONF, "config.json"), config)
    _salvar_json(os.path.join(CONF, "muse.json"), muse_novo)
    salvar_bloqueio(bloqueio)
    # arquivos novos (v10.9): pacotes antigos sem eles continuam valendo
    with zipfile.ZipFile(caminho) as z:
        for nome in ("foco.json", "atalhos-usuario.json", "launcher.json"):
            if nome in nomes:
                dados = _sem_segredos(json.loads(z.read(nome)))
                if nome == "foco.json" and isinstance(dados, dict):
                    dados["ativo"] = None; dados["origem"] = None
                _salvar_json(os.path.join(CONF, nome), dados)
    return {"importado": nomes, "dock_apps": config.get("dock_apps", [])}

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "exportar":
        print(json.dumps(exportar(sys.argv[2]), ensure_ascii=False))
    elif len(sys.argv) >= 3 and sys.argv[1] == "importar":
        print(json.dumps(importar(sys.argv[2]), ensure_ascii=False))
    elif len(sys.argv) >= 3 and sys.argv[1] == "listar":
        print("\n".join(listar(sys.argv[2])))
    else:
        print(__doc__); sys.exit(1)
