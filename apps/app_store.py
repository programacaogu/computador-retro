#!/usr/bin/env python3
"""App Store do Computador Retrô (2026-12-26, pedido do Gustavo:
"Faz a App Store com a loja do Linux").

Cara de App Store da Apple (janela do macbook.py, semáforo, fundo
claro, cartões arredondados, busca no topo, categorias na lateral),
mas a loja por baixo é a do Linux DE VERDADE, detectada na máquina:

- APT (apt-cache/apt-get + dpkg): fonte padrão no Mint — rápida e
  leve pro Core 2 Duo. Busca no catálogo real, categorias pelas
  seções reais dos pacotes (games, graphics, sound...), instalados
  pelo dpkg, atualizações pelo apt.
- Flatpak (se existir): busca/instala/remove de verdade no remoto
  configurado (Flathub no Mint), instalação do usuário, sem senha.
  Sem remoto, diz isso e oferece adicionar o Flathub.
- PackageKit (pkcon, se existir): busca, grupos reais do
  PackageKit como categorias, instala/remove pelo daemon.
- mintinstall (Gerenciador de Aplicativos do Mint): detectado e
  oferecido como botão pra abrir a loja do Mint; ele é só gráfico,
  não dá pra dirigir busca/instalação por ele daqui.

Nada de catálogo fingido: backend que falta aparece como faltando,
com oferta de instalar (pelo APT) quando dá. Instalar/remover pede
a senha numa janela nativa do Retrô e usa sudo -S com a senha só na
memória (nunca gravada, campo apagado ao confirmar); sem sudo, usa
o pkexec (diálogo do sistema). O progresso vem da saída real do
comando (APT::Status-Fd no apt, % no flatpak/pkcon) e erro sai em
português com as últimas linhas reais do comando embaixo.

Uso: app_store.py [termo de busca inicial]"""
import hashlib, json, os, queue, re, shutil, signal, subprocess
import sys, threading, time, unicodedata
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from macbook import tema_tk, semaforo, flutuar_arredondado, \
        alternar_zoom
except Exception:  # sem o tema, a loja ainda abre (visual cru)
    tema_tk = lambda r: r
    semaforo = None
    flutuar_arredondado = None
    alternar_zoom = None
try:
    from liquid import campo_busca, texto_busca, BotaoPilula, \
        LinhaLateral, _rr
except Exception:
    campo_busca = texto_busca = BotaoPilula = LinhaLateral = _rr = None

CONTEUDO = "#ffffff"
LADO = "#f1f1f6"
CARTAO = "#f5f5f7"
TEXTO = "#1d1d1f"
SUB = "#6e6e73"
SUB2 = "#8e8e93"
AZUL = "#0071e3"
VERDE = "#248a3d"
VERMELHO = "#d70015"
PILULA = "#eef0f6"
BORDA = "#e3e3e8"
FONTE = "Noto Sans"

FONTES_INFO = [("apt", "Sistema (APT)"), ("flatpak", "Flatpak"),
               ("pkcon", "PackageKit")]

# Categorias do APT = seções reais dos pacotes Debian/Mint,
# agrupadas com nome em português. A lista de cada categoria sai
# do catálogo de verdade (apt-cache dumpavail), não de uma lista
# escrita à mão.
SECOES_APT = [
    ("Jogos", ["games"]),
    ("Gráficos", ["graphics"]),
    ("Som e vídeo", ["sound", "video"]),
    ("Internet", ["web", "net", "mail", "comm"]),
    ("Escritório e texto", ["text", "editors", "tex"]),
    ("Educação e ciência", ["education", "science", "math"]),
    ("Programação", ["devel", "python", "javascript", "java",
                     "ruby", "rust", "php", "perl", "interpreters"]),
    ("Utilitários", ["utils", "admin", "misc", "x11", "xfce",
                     "gnome", "kde"]),
    ("Fontes", ["fonts"]),
    ("Sistema", ["kernel", "metapackages", "tasks", "virtual"]),
]
# Grupos reais do PackageKit (pkcon search group <grupo>).
GRUPOS_PKCON = [
    ("Acessórios", "accessories"), ("Educação", "education"),
    ("Jogos", "games"), ("Gráficos", "graphics"),
    ("Internet", "internet"), ("Multimídia", "multimedia"),
    ("Escritório", "office"), ("Programação", "programming"),
    ("Sistema", "system"), ("Segurança", "security"),
    ("Fontes", "fonts"), ("Acessibilidade", "accessibility"),
]

CACHE_DIR = os.path.expanduser("~/.cache/computador-retro")


def detectar():
    """O que existe de verdade nesta máquina (PATH, sem fingir)."""
    d = {}
    for chave, cmd in [("mintinstall", "mintinstall"),
                       ("pkcon", "pkcon"), ("apt_cache", "apt-cache"),
                       ("apt_get", "apt-get"), ("flatpak", "flatpak"),
                       ("dpkg_query", "dpkg-query"), ("sudo", "sudo"),
                       ("pkexec", "pkexec"), ("apt_cmd", "apt")]:
        d[chave] = shutil.which(cmd)
    d["apt"] = bool(d["apt_cache"] and d["apt_get"])
    return d


def fontes_disponiveis(det):
    return [f for f, _n in FONTES_INFO
            if (det["apt"] if f == "apt" else det[f])]


def _rodar(cmd, timeout=90):
    """Roda e devolve (codigo, stdout, stderr); nunca levanta."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           errors="replace", timeout=timeout)
        return r.returncode, r.stdout or "", r.stderr or ""
    except subprocess.TimeoutExpired as e:
        return -2, (e.stdout or b"").decode("utf-8", "replace") \
            if isinstance(e.stdout, bytes) else (e.stdout or ""), \
            "tempo esgotado"
    except Exception as e:
        return -1, "", str(e)


def _sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "")
                   if not unicodedata.combining(c)).lower()


def formatar_tamanho(kb):
    """Tamanho em MB/GB (nunca bytes, pedido do Gustavo)."""
    try:
        kb = float(kb)
    except Exception:
        return ""
    if kb <= 0:
        return ""
    mb = kb / 1024.0
    if mb >= 1024:
        return f"{mb / 1024:.1f} GB".replace(".", ",")
    if mb >= 10:
        return f"{mb:.0f} MB"
    return f"{mb:.1f} MB".replace(".", ",")


def _item(fonte, id_, nome, resumo, instalado=False, versao="",
          secao="", remoto="", instalacao=""):
    return {"fonte": fonte, "id": id_, "nome": nome or id_,
            "resumo": (resumo or "").strip(), "instalado": instalado,
            "versao": versao or "", "secao": secao or "",
            "remoto": remoto or "", "instalacao": instalacao or ""}


# ------------------------------------------------------------------
# Busca / listagens reais por backend
# ------------------------------------------------------------------
def _instalados_apt(det, nomes):
    if not nomes or not det["dpkg_query"]:
        return set()
    _c, saida, _e = _rodar(
        [det["dpkg_query"], "-W", "-f=${Package}\t${Status}\n"]
        + list(nomes), timeout=30)
    feitos = set()
    for linha in saida.splitlines():
        partes = linha.split("\t")
        if len(partes) == 2 and \
                partes[1].strip() == "install ok installed":
            feitos.add(partes[0])
    return feitos


def buscar_apt(det, termo):
    padrao = ".*".join(re.escape(p) for p in termo.split())
    _c, saida, erro = _rodar([det["apt_cache"], "search", padrao],
                             timeout=60)
    achados = []
    for linha in saida.splitlines():
        if " - " not in linha:
            continue
        nome, resumo = linha.split(" - ", 1)
        achados.append((nome.strip(), resumo.strip()))
    t = _sem_acento(termo)

    def nota(par):
        nome = _sem_acento(par[0])
        if nome == t:
            return 0
        if nome.startswith(t):
            return 1
        if t in nome:
            return 2
        return 3
    achados.sort(key=lambda p: (nota(p), p[0]))
    achados = achados[:48]
    instalados = _instalados_apt(det, [n for n, _r in achados])
    return [_item("apt", n, n, r, n in instalados)
            for n, r in achados], (erro.strip() or None)


def _flatpak_instalados(det):
    """{id: (nome, versao, instalacao)} dos apps flatpak reais."""
    _c, saida, _e = _rodar(
        [det["flatpak"], "list", "--app",
         "--columns=application,name,version,installation"],
        timeout=60)
    feitos = {}
    for linha in saida.splitlines():
        p = linha.split("\t")
        if p and p[0].strip():
            feitos[p[0].strip()] = (
                p[1].strip() if len(p) > 1 else p[0].strip(),
                p[2].strip() if len(p) > 2 else "",
                p[3].strip() if len(p) > 3 else "")
    return feitos


def _flatpak_remotos(det):
    _c, saida, _e = _rodar([det["flatpak"], "remotes",
                            "--columns=name"], timeout=30)
    return [l.strip() for l in saida.splitlines() if l.strip()]


def buscar_flatpak(det, termo):
    remotos = _flatpak_remotos(det)
    if not remotos:
        return [], "sem_remoto"
    _c, saida, erro = _rodar(
        [det["flatpak"], "search",
         "--columns=application,name,description,version",
         termo], timeout=120)
    remoto_padrao = "flathub" if "flathub" in remotos \
        else remotos[0]
    instalados = _flatpak_instalados(det)
    itens, vistos = [], set()
    for linha in saida.splitlines():
        p = linha.split("\t")
        if len(p) < 2 or not p[0].strip() or p[0].strip() in vistos:
            continue
        if p[0].strip().lower().startswith("no matches"):
            continue
        vistos.add(p[0].strip())
        id_ = p[0].strip()
        inst = instalados.get(id_)
        itens.append(_item(
            "flatpak", id_, p[1].strip(),
            p[2].strip() if len(p) > 2 else "",
            bool(inst), p[3].strip() if len(p) > 3 else "",
            remoto=remoto_padrao,
            instalacao=inst[2] if inst else ""))
    return itens[:48], (erro.strip() or None)


def _parse_pkcon(saida):
    itens = []
    for linha in saida.splitlines():
        m = re.match(r"^(Installed|Available)\s+(\S+)\s+(.*)$",
                     linha.strip())
        if not m:
            continue
        campos = m.group(2).split(";")
        nome = campos[0]
        versao = campos[1] if len(campos) > 1 else ""
        itens.append(_item("pkcon", nome, nome, m.group(3).strip(),
                           m.group(1) == "Installed", versao))
    return itens


def buscar_pkcon(det, termo):
    _c, saida, erro = _rodar([det["pkcon"], "search", "name", termo],
                             timeout=120)
    itens = _parse_pkcon(saida)
    if len(itens) < 5:  # nome achou pouco: procura na descrição
        _c2, saida2, _e2 = _rodar(
            [det["pkcon"], "search", "details", termo], timeout=120)
        vistos = {i["id"] for i in itens}
        itens += [i for i in _parse_pkcon(saida2)
                  if i["id"] not in vistos]
    return itens[:48], (erro.strip() or None)


def buscar(fonte, termo, det):
    if fonte == "apt":
        return buscar_apt(det, termo)
    if fonte == "flatpak":
        return buscar_flatpak(det, termo)
    return buscar_pkcon(det, termo)


def listar_instalados(fonte, det):
    if fonte == "flatpak":
        return [_item("flatpak", id_, nome, "", True, versao,
                      instalacao=inst)
                for id_, (nome, versao, inst)
                in sorted(_flatpak_instalados(det).items(),
                          key=lambda kv: kv[1][0].lower())], None
    if not det["dpkg_query"]:
        return [], "dpkg-query não encontrado nesta máquina."
    _c, saida, erro = _rodar(
        [det["dpkg_query"], "-W",
         "-f=${Package}\t${binary:Summary}\t${Version}\t${Status}\n"],
        timeout=60)
    itens = []
    for linha in saida.splitlines():
        p = linha.split("\t")
        if len(p) == 4 and p[3].strip() == "install ok installed":
            itens.append(_item(fonte, p[0], p[0], p[1], True, p[2]))
    # aplicativos primeiro; biblioteca continua na lista (é real),
    # só não ocupa a primeira tela
    itens.sort(key=lambda i: (i["id"].startswith("lib"), i["id"]))
    return itens, (erro.strip() or None)


def listar_atualizacoes(fonte, det):
    if fonte == "apt":
        itens = []
        if det.get("apt_cmd"):
            _c, saida, erro = _rodar([det["apt_cmd"], "list",
                                      "--upgradable"], timeout=90)
            for linha in saida.splitlines():
                m = re.match(r"^([^/\s]+)/\S+\s+(\S+)\s+\S+\s+"
                             r"\[upgradable from: ([^\]]+)\]", linha)
                if m:
                    itens.append(_item(
                        "apt", m.group(1), m.group(1),
                        f"Nova versão {m.group(2)} "
                        f"(atual: {m.group(3)})", True, m.group(2)))
            return itens, (erro.strip() or None)
        # sem o comando apt: simulação do apt-get (não instala nada)
        _c, saida, erro = _rodar([det["apt_get"], "-s", "upgrade"],
                                 timeout=90)
        for linha in saida.splitlines():
            m = re.match(r"^Inst\s+(\S+)\s+\[([^\]]+)\]\s+"
                         r"\((\S+)", linha)
            if m:
                itens.append(_item(
                    "apt", m.group(1), m.group(1),
                    f"Nova versão {m.group(3)} "
                    f"(atual: {m.group(2)})", True, m.group(3)))
        return itens, (erro.strip() or None)
    if fonte == "flatpak":
        _c, saida, erro = _rodar(
            [det["flatpak"], "remote-ls", "--updates", "--app",
             "--columns=application,name,version"], timeout=120)
        itens = []
        for linha in saida.splitlines():
            p = linha.split("\t")
            if p and p[0].strip():
                itens.append(_item(
                    "flatpak", p[0].strip(),
                    p[1].strip() if len(p) > 1 else p[0].strip(),
                    "Atualização disponível", True,
                    p[2].strip() if len(p) > 2 else ""))
        return itens, (erro.strip() or None)
    _c, saida, erro = _rodar([det["pkcon"], "get-updates"],
                             timeout=120)
    itens = _parse_pkcon(saida)
    for i in itens:
        i["instalado"] = True
        if not i["resumo"]:
            i["resumo"] = "Atualização disponível"
    return itens, (erro.strip() or None)


# ------------------------------------------------------------------
# Categorias do APT: seções reais lidas do catálogo (com cache,
# porque reler o dumpavail inteiro no Core 2 Duo/HD lento demora;
# o cache cai sozinho quando as listas do apt mudam)
# ------------------------------------------------------------------
def _carimbo_listas():
    pasta = "/var/lib/apt/lists"
    try:
        arquivos = [os.path.join(pasta, n) for n in os.listdir(pasta)
                    if "_Packages" in n]
    except Exception:
        return None
    if not arquivos:
        return None
    try:
        return [max(os.path.getmtime(a) for a in arquivos),
                sum(os.path.getsize(a) for a in arquivos)]
    except Exception:
        return None


def catalogo_secoes(det):
    """{secao: [(nome, resumo), ...]} do catálogo real do apt."""
    carimbo = _carimbo_listas()
    cache = os.path.join(CACHE_DIR, "appstore-secoes-v1.json")
    if carimbo:
        try:
            with open(cache, encoding="utf-8") as f:
                dados = json.load(f)
            if dados.get("carimbo") == carimbo and \
                    isinstance(dados.get("secoes"), dict):
                return dados["secoes"]
        except Exception:
            pass
    secoes = {}
    try:
        proc = subprocess.Popen([det["apt_cache"], "dumpavail"],
                                stdout=subprocess.PIPE, text=True,
                                errors="replace")
    except Exception:
        return {}
    nome = secao = resumo = resumo_en = None

    def fechar():
        if nome and secao:
            secoes.setdefault(secao, []).append(
                [nome, resumo or resumo_en or ""])
    for linha in proc.stdout:
        if linha.startswith("Package: "):
            fechar()
            nome, secao = linha[9:].strip(), None
            resumo = resumo_en = None
        elif linha.startswith("Section: "):
            secao = linha[9:].strip().split("/")[-1]
        elif resumo is None and linha.startswith("Description: "):
            resumo = linha.split(": ", 1)[1].strip()
        elif resumo_en is None and \
                linha.startswith("Description-en: "):
            resumo_en = linha.split(": ", 1)[1].strip()
    fechar()
    proc.wait()
    for lista in secoes.values():
        lista.sort(key=lambda p: p[0])
    if carimbo:
        try:
            os.makedirs(CACHE_DIR, exist_ok=True)
            tmp = cache + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"carimbo": carimbo, "secoes": secoes}, f,
                          ensure_ascii=False)
            os.replace(tmp, cache)
        except Exception:
            pass
    return secoes


def itens_categoria_apt(det, secoes_nomes):
    catalogo = catalogo_secoes(det)
    pares, vistos = [], set()
    for secao in secoes_nomes:
        for nome, resumo in catalogo.get(secao, []):
            if nome in vistos:
                continue
            vistos.add(nome)
            # categoria é vitrine de aplicativo: biblioteca e
            # pacote de desenvolvimento continuam acháveis na
            # busca, só não lotam a vitrine
            if nome.startswith("lib") or nome.endswith(
                    ("-dev", "-dbg", "-dbgsym", "-doc", "-data",
                     "-common")):
                continue
            pares.append((nome, resumo))
    pares.sort(key=lambda p: p[0])
    return pares  # instalado é conferido só no pedaço exibido


def itens_categoria_pkcon(det, grupo):
    _c, saida, erro = _rodar([det["pkcon"], "search", "group", grupo],
                             timeout=120)
    return _parse_pkcon(saida), (erro.strip() or None)


def recentes_dpkg(det, limite=6):
    """Instalados recentemente de verdade (/var/log/dpkg.log)."""
    nomes = []
    try:
        with open("/var/log/dpkg.log", encoding="utf-8",
                  errors="replace") as f:
            linhas = f.readlines()[-4000:]
    except Exception:
        return []
    for linha in reversed(linhas):
        p = linha.split()
        if len(p) >= 4 and p[2] in ("install", "upgrade"):
            nome = p[3].split(":")[0]
            if nome not in nomes and not nome.startswith("lib"):
                nomes.append(nome)
                if len(nomes) >= limite:
                    break
    if not nomes:
        return []
    resumos = {}
    if det["dpkg_query"]:
        _c, saida, _e = _rodar(
            [det["dpkg_query"], "-W",
             "-f=${Package}\t${binary:Summary}\n"] + nomes, timeout=30)
        for linha in saida.splitlines():
            p = linha.split("\t")
            if len(p) == 2:
                resumos[p[0]] = p[1]
    return [_item("apt", n, n, resumos.get(n, ""), True)
            for n in nomes]


# ------------------------------------------------------------------
# Detalhes reais do item (apt-cache show / flatpak remote-info /
# pkcon get-details)
# ------------------------------------------------------------------
def detalhes(item, det):
    d = dict(item)
    d.update(descricao="", tamanho="", site="")
    if item["fonte"] == "apt":
        _c, saida, _e = _rodar([det["apt_cache"], "show", item["id"]],
                               timeout=30)
        campos, atual = {}, None
        for linha in saida.splitlines():
            if not linha.strip():
                if campos:
                    break
                continue
            if linha[0] in " \t" and atual:
                campos[atual] += "\n" + linha.strip()
            elif ": " in linha:
                atual, valor = linha.split(": ", 1)
                campos.setdefault(atual, valor.strip())
        d["versao"] = campos.get("Version", d["versao"])
        d["secao"] = campos.get("Section", "").split("/")[-1]
        d["site"] = campos.get("Homepage", "")
        d["tamanho"] = formatar_tamanho(campos.get("Installed-Size"))
        desc = campos.get("Description") or \
            campos.get("Description-en", "")
        if desc:
            linhas = desc.splitlines()
            d["resumo"] = d["resumo"] or linhas[0]
            corpo = ["" if l == "." else l for l in linhas[1:]]
            d["descricao"] = "\n".join(corpo).strip()
        d["instalado"] = item["id"] in _instalados_apt(
            det, [item["id"]])
    elif item["fonte"] == "flatpak":
        remoto = item["remoto"] or "flathub"
        _c, saida, _e = _rodar(
            [det["flatpak"], "remote-info", remoto, item["id"]],
            timeout=60)
        for linha in saida.splitlines():
            if ":" not in linha:
                continue
            chave, valor = linha.split(":", 1)
            chave, valor = chave.strip().lower(), valor.strip()
            if chave == "version" and valor:
                d["versao"] = valor
            elif chave in ("installed size", "download size") \
                    and valor and not d["tamanho"]:
                d["tamanho"] = valor.replace("MB", "MB") \
                    .replace(".", ",")
        inst = _flatpak_instalados(det).get(item["id"])
        d["instalado"] = bool(inst)
        if inst:
            d["instalacao"] = inst[2]
    else:
        _c, saida, _e = _rodar([det["pkcon"], "get-details",
                                item["id"]], timeout=60)
        for linha in saida.splitlines():
            if ":" not in linha:
                continue
            chave, valor = linha.split(":", 1)
            chave, valor = chave.strip().lower(), valor.strip()
            if chave == "version":
                d["versao"] = valor
            elif chave == "summary" and valor:
                d["resumo"] = valor
            elif chave == "description":
                d["descricao"] = valor
            elif chave == "size":
                try:
                    d["tamanho"] = formatar_tamanho(
                        float(valor.split()[0]) / 1024)
                except Exception:
                    pass
            elif chave == "url":
                d["site"] = valor
    return d


# ------------------------------------------------------------------
# Operações: comando real + se precisa de senha
# ------------------------------------------------------------------
def comando_operacao(acao, item, det):
    """(comando, precisa_senha) pra instalar/remover/atualizar.

    acao: instalar | remover | atualizar_tudo | atualizar_catalogo
          | adicionar_flathub
    item pode ser None nas ações gerais."""
    fonte = item["fonte"] if item else "apt"
    if acao == "adicionar_flathub":
        return ([det["flatpak"], "remote-add", "--user",
                 "--if-not-exists", "flathub",
                 "https://dl.flathub.org/repo/flathub.flatpakrepo"],
                False)
    if acao == "atualizar_catalogo":
        return [det["apt_get"], "update"], True
    if fonte == "flatpak":
        if acao == "atualizar_item":
            return [det["flatpak"], "update", "--user", "-y",
                    item["id"]], False
        if acao == "instalar":
            return ([det["flatpak"], "install", "--user", "-y",
                     item["remoto"] or "flathub", item["id"]], False)
        if acao == "remover":
            sistema = item.get("instalacao") == "system"
            return ([det["flatpak"], "uninstall",
                     "--system" if sistema else "--user", "-y",
                     item["id"]], sistema)
        return [det["flatpak"], "update", "--user", "-y"], False
    if fonte == "pkcon":
        if acao == "atualizar_item":
            return [det["pkcon"], "update", "-y", item["id"]], True
        if acao == "instalar":
            return [det["pkcon"], "install", "-y", item["id"]], True
        if acao == "remover":
            return [det["pkcon"], "remove", "-y", item["id"]], True
        return [det["pkcon"], "update", "-y"], True
    # apt
    if acao == "atualizar_item":
        return [det["apt_get"], "install", "-y",
                "--only-upgrade", item["id"]], True
    if acao == "instalar":
        return [det["apt_get"], "install", "-y", item["id"]], True
    if acao == "remover":
        return [det["apt_get"], "remove", "-y", item["id"]], True
    return [det["apt_get"], "upgrade", "-y"], True


def traduzir_erro(codigo, linhas):
    """Erro do comando em português, sem esconder a saída real."""
    texto = "\n".join(linhas)
    baixo = texto.lower()
    if "incorrect password" in baixo or "sorry, try again" in baixo \
            or "senha incorreta" in baixo \
            or "authentication failure" in baixo:
        return "Senha incorreta. Tente de novo."
    if "could not get lock" in baixo or "unable to lock" in baixo \
            or "não foi possível obter trava" in baixo:
        return ("Outra instalação já está rodando (talvez o "
                "Gerenciador de Atualizações do Mint). Espere ela "
                "terminar e tente de novo.")
    if "unable to locate package" in baixo \
            or "não foi possível encontrar o pacote" in baixo:
        return ("Esse pacote não está no catálogo atual. Use "
                "\"Atualizar catálogo\" e tente de novo.")
    if "temporary failure resolving" in baixo \
            or "could not resolve" in baixo \
            or "name or service not known" in baixo \
            or "network is unreachable" in baixo:
        return "Sem internet (ou o servidor não respondeu). " \
               "Confira a conexão e tente de novo."
    if "no space left" in baixo:
        return "O disco encheu durante a instalação."
    if "dpkg was interrupted" in baixo:
        return ("Uma instalação anterior foi interrompida. "
                "Rode no Terminal: sudo dpkg --configure -a")
    if "no remote refs found" in baixo \
            or "nothing matches" in baixo:
        return "Esse aplicativo não foi encontrado no remoto."
    if "already installed" in baixo or "já está instalado" in baixo:
        return "Já estava instalado."
    if codigo == -2:
        return "Demorou demais e eu parei a operação."
    return f"O comando terminou com erro (código {codigo}). " \
           "As últimas linhas dele estão aqui embaixo."


# ------------------------------------------------------------------
# Interface
# ------------------------------------------------------------------
_CORES_TILE = [(0, 122, 255), (88, 86, 214), (175, 82, 222),
               (255, 45, 85), (255, 149, 0), (52, 199, 89),
               (0, 199, 190), (255, 59, 48), (90, 200, 250),
               (255, 204, 0)]


def _cortar(texto, limite):
    texto = " ".join((texto or "").split())
    return texto if len(texto) <= limite else texto[:limite - 1] + "…"


class AppStore:
    def __init__(self, janela):
        self.janela = janela
        self.det = detectar()
        self.fontes = fontes_disponiveis(self.det)
        # APT primeiro: catálogo local, rápido e leve pro Core 2
        # Duo; Flatpak/PackageKit ficam nas pílulas quando existem
        self.fonte = self.fontes[0] if self.fontes else None
        self.vista = "descobrir"
        self.titulo_vista = "Descobrir"
        self.itens = []
        self.pares_categoria = None  # (nome, resumo) sem instalado
        self.mostrar_ate = 60
        self.item_detalhe = None
        self.termo = ""
        self.geracao = 0
        self.fila = queue.Queue()
        self.processo = None
        self.operacao = None  # dict da operação em andamento
        self.ultimo_resultado = None
        self.atualizacoes = {}  # fonte -> itens
        self._tiles = {}
        self._busca_agendada = None
        self._senha_entry = None
        self._montar()
        self.janela.after(80, self._ouvir_fila)
        if self.fonte:
            self._carregar_atualizacoes(self.fonte)
        self.mostrar_descobrir()

    # -- montagem --------------------------------------------------
    def _montar(self):
        j = self.janela
        corpo = tk.Frame(j, bg=CONTEUDO, cursor="arrow")
        corpo.pack(fill="both", expand=True)
        self.lateral = tk.Frame(corpo, bg=LADO, width=238,
                                cursor="arrow")
        self.lateral.pack(side="left", fill="y")
        self.lateral.pack_propagate(False)
        if semaforo is not None:
            semaforo(self.lateral, LADO, ao_fechar=j.destroy,
                     ao_minimizar=j.iconify,
                     ao_maximizar=(lambda: alternar_zoom(j))
                     if alternar_zoom else None).pack(
                         anchor="w", padx=16, pady=(16, 4))
        tk.Label(self.lateral, text="App Store", bg=LADO, fg=TEXTO,
                 font=(FONTE, 24, "bold"), anchor="w").pack(
                     fill="x", padx=18, pady=(4, 2))
        self.rotulo_fonte_lateral = tk.Label(
            self.lateral, text="", bg=LADO, fg=SUB,
            font=(FONTE, 11), anchor="w", wraplength=200,
            justify="left")
        self.rotulo_fonte_lateral.pack(fill="x", padx=18,
                                       pady=(0, 10))
        self.area_lateral = tk.Frame(self.lateral, bg=LADO)
        self.area_lateral.pack(fill="both", expand=True)
        self.rodape_lateral = tk.Frame(self.lateral, bg=LADO)
        self.rodape_lateral.pack(fill="x", side="bottom",
                                 padx=14, pady=12)

        direita = tk.Frame(corpo, bg=CONTEUDO)
        direita.pack(side="left", fill="both", expand=True)
        topo = tk.Frame(direita, bg=CONTEUDO)
        topo.pack(fill="x", padx=28, pady=(22, 0))
        self.rotulo_titulo = tk.Label(
            topo, text="Descobrir", bg=CONTEUDO, fg=TEXTO,
            font=(FONTE, 26, "bold"), anchor="w")
        self.rotulo_titulo.pack(side="left")
        if campo_busca is not None:
            caixa, self.busca = campo_busca(
                topo, CONTEUDO, "Buscar aplicativos",
                ao_mudar=self._busca_mudou, altura=38)
            caixa.configure(width=330, height=38)
            caixa.pack(side="right")
            caixa.pack_propagate(False)
            self.busca.bind("<Return>", lambda e: self.buscar())
            self.busca.bind("<Escape>", lambda e: self._limpar_busca())
        else:
            self.busca = tk.Entry(topo, font=(FONTE, 13), width=30)
            self.busca.pack(side="right")
            self.busca.bind("<Return>", lambda e: self.buscar())
        self.linha_fontes = tk.Frame(direita, bg=CONTEUDO)
        self.linha_fontes.pack(fill="x", padx=28, pady=(12, 4))
        self.rotulo_status = tk.Label(
            direita, text="", bg=CONTEUDO, fg=SUB,
            font=(FONTE, 12), anchor="w", wraplength=860,
            justify="left")
        self.rotulo_status.pack(fill="x", padx=28, pady=(2, 6))

        self.rolagem = tk.Canvas(direita, bg=CONTEUDO,
                                 highlightthickness=0, bd=0,
                                 cursor="arrow")
        self.rolagem.pack(fill="both", expand=True, padx=(28, 14))
        self.conteudo = tk.Frame(self.rolagem, bg=CONTEUDO)
        self._jan_conteudo = self.rolagem.create_window(
            0, 0, window=self.conteudo, anchor="nw")
        self.conteudo.bind("<Configure>", self._ajustar_rolagem)
        self.rolagem.bind("<Configure>", self._ajustar_largura)
        for alvo in (self.rolagem, self.conteudo):
            alvo.bind("<MouseWheel>", self._rodinha)
            alvo.bind("<Button-4>", self._rodinha)
            alvo.bind("<Button-5>", self._rodinha)
        j.bind("<Control-f>", lambda e: self.busca.focus_set())
        self._montar_fontes()
        self._montar_lateral()

    def _ajustar_rolagem(self, _e=None):
        self.rolagem.configure(
            scrollregion=self.rolagem.bbox("all"))

    def _ajustar_largura(self, e):
        self.rolagem.itemconfigure(self._jan_conteudo,
                                   width=max(200, e.width - 14))

    def _rodinha(self, e):
        if getattr(e, "num", None) == 4:
            self.rolagem.yview_scroll(-3, "units")
        elif getattr(e, "num", None) == 5:
            self.rolagem.yview_scroll(3, "units")
        elif getattr(e, "delta", 0):
            self.rolagem.yview_scroll(
                -3 if e.delta > 0 else 3, "units")

    def _ligar_rodinha(self, widget):
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            widget.bind(seq, self._rodinha, add="+")
        for filho in widget.winfo_children():
            self._ligar_rodinha(filho)

    # -- pílulas de fonte e lateral --------------------------------
    def _montar_fontes(self):
        for w in self.linha_fontes.winfo_children():
            w.destroy()
        if not self.fontes:
            tk.Label(self.linha_fontes,
                     text="Nenhuma loja do Linux encontrada nesta "
                          "máquina (sem APT, Flatpak nem PackageKit).",
                     bg=CONTEUDO, fg=VERMELHO,
                     font=(FONTE, 12, "bold")).pack(anchor="w")
            return
        for fonte, nome in FONTES_INFO:
            if fonte not in self.fontes:
                continue
            sel = fonte == self.fonte
            pilula = tk.Canvas(self.linha_fontes, height=30,
                               bg=CONTEUDO, highlightthickness=0,
                               bd=0, cursor="hand2")
            largura = 26 + len(nome) * 8
            pilula.configure(width=largura)
            if _rr:
                _rr(pilula, 1, 1, largura - 1, 29, 14,
                    fill=AZUL if sel else PILULA, outline="")
            pilula.create_text(largura / 2, 15, text=nome,
                               fill="white" if sel else AZUL,
                               font=(FONTE, 12, "bold"))
            pilula.bind("<Button-1>",
                        lambda e, f=fonte: self.selecionar_fonte(f))
            pilula.pack(side="left", padx=(0, 8))
        nomes = {"apt": "Catálogo do sistema (APT/dpkg)",
                 "flatpak": "Aplicativos Flatpak do remoto "
                            "configurado",
                 "pkcon": "PackageKit (pkcon)"}
        self.rotulo_fonte_lateral.configure(
            text=nomes.get(self.fonte, ""))

    def selecionar_fonte(self, fonte):
        if fonte == self.fonte or fonte not in self.fontes:
            return
        self.fonte = fonte
        self._montar_fontes()
        self._montar_lateral()
        if fonte not in self.atualizacoes:
            self._carregar_atualizacoes(fonte)
        self.mostrar_descobrir()

    def _linha_lateral(self, nome, vista, comando, contador=None,
                       altura=34):
        sel = self.vista == vista
        if LinhaLateral is not None:
            linha = LinhaLateral(self.area_lateral, LADO, "", nome,
                                 contador=contador, selecionada=sel,
                                 comando=comando, altura=altura)
        else:
            linha = tk.Label(self.area_lateral, text=nome, bg=LADO,
                             fg=TEXTO, font=(FONTE, 13), anchor="w",
                             cursor="hand2")
            linha.bind("<Button-1>", lambda e: comando())
        linha.pack(fill="x", padx=8, pady=1)
        return linha

    def _montar_lateral(self):
        for w in self.area_lateral.winfo_children():
            w.destroy()
        for w in self.rodape_lateral.winfo_children():
            w.destroy()
        if not self.fonte:
            return
        self._linha_lateral("Descobrir", "descobrir",
                            self.mostrar_descobrir)
        self._linha_lateral("Instalados", "instalados",
                            self.mostrar_instalados)
        n_atual = len(self.atualizacoes.get(self.fonte, []))
        self._linha_lateral(
            "Atualizações", "atualizacoes", self.mostrar_atualizacoes,
            contador=str(n_atual) if n_atual else None)
        tk.Label(self.area_lateral, text="CATEGORIAS", bg=LADO,
                 fg=SUB2, font=(FONTE, 10, "bold"), anchor="w").pack(
                     fill="x", padx=18, pady=(16, 4))
        if self.fonte == "apt":
            for nome, secoes in SECOES_APT:
                self._linha_lateral(
                    nome, f"cat:{nome}",
                    lambda n=nome, s=secoes:
                    self.mostrar_categoria(n, s), altura=31)
        elif self.fonte == "pkcon":
            for nome, grupo in GRUPOS_PKCON:
                self._linha_lateral(
                    nome, f"cat:{nome}",
                    lambda n=nome, g=grupo:
                    self.mostrar_categoria(n, g), altura=31)
        else:
            tk.Label(self.area_lateral,
                     text="O Flatpak não separa por categoria "
                          "nesta loja: use a busca no topo.",
                     bg=LADO, fg=SUB, font=(FONTE, 11),
                     wraplength=196, justify="left",
                     anchor="w").pack(fill="x", padx=18)
        # rodapé: ações reais da loja
        if self.det["apt"]:
            self._botao_lateral("Atualizar catálogo",
                                lambda: self._operacao_geral(
                                    "atualizar_catalogo"))
        if self.det["mintinstall"]:
            self._botao_lateral("Abrir loja do Mint",
                                self._abrir_mintinstall)

    def _botao_lateral(self, texto, comando):
        b = tk.Label(self.rodape_lateral, text=texto, bg=LADO,
                     fg=AZUL, font=(FONTE, 12, "bold"), anchor="w",
                     cursor="hand2")
        b.pack(fill="x", pady=3)
        b.bind("<Button-1>", lambda e: comando())

    def _abrir_mintinstall(self):
        try:
            subprocess.Popen([self.det["mintinstall"]],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,
                             start_new_session=True)
            self._status("Abrindo o Gerenciador de Aplicativos "
                         "do Mint…")
        except Exception as e:
            self._status(f"Não consegui abrir a loja do Mint: {e}",
                         VERMELHO)

    def _status(self, texto, cor=SUB):
        self.rotulo_status.configure(text=texto, fg=cor)

    def _titulo(self, texto):
        self.titulo_vista = texto
        self.rotulo_titulo.configure(text=texto)


    # -- peças visuais ---------------------------------------------
    def _tile(self, nome, tamanho=56):
        """Quadradinho com a inicial (sem fingir logo de ninguém)."""
        letra = next((c for c in (nome or "?") if c.isalnum()), "?")
        letra = letra.upper()
        indice = int(hashlib.md5((nome or "?").encode()).hexdigest(),
                     16) % len(_CORES_TILE)
        chave = (letra, indice, tamanho)
        if chave in self._tiles:
            return self._tiles[chave]
        foto = None
        try:
            from PIL import Image, ImageDraw, ImageFont, ImageTk
            e = 4
            lado = tamanho * e
            base = _CORES_TILE[indice]
            topo = tuple(min(255, int(c * 1.18 + 18)) for c in base)
            img = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
            mascara = Image.new("L", (lado, lado), 0)
            ImageDraw.Draw(mascara).rounded_rectangle(
                [0, 0, lado - 1, lado - 1], radius=int(lado * 0.24),
                fill=255)
            grad = Image.new("RGBA", (lado, lado))
            gd = ImageDraw.Draw(grad)
            for y in range(lado):
                t = y / max(1, lado - 1)
                gd.line([(0, y), (lado, y)], fill=tuple(
                    round(topo[i] + (base[i] - topo[i]) * t)
                    for i in range(3)) + (255,))
            img.paste(grad, (0, 0), mascara)
            d = ImageDraw.Draw(img)
            fonte = None
            for caminho in ("/usr/share/fonts/truetype/noto/"
                            "NotoSans-Bold.ttf",
                            "/usr/share/fonts/truetype/dejavu/"
                            "DejaVuSans-Bold.ttf"):
                if os.path.exists(caminho):
                    fonte = ImageFont.truetype(
                        caminho, int(lado * 0.52))
                    break
            d.text((lado / 2, lado / 2 + lado * 0.02), letra,
                   font=fonte, fill=(255, 255, 255, 255), anchor="mm")
            foto = ImageTk.PhotoImage(
                img.resize((tamanho, tamanho), Image.LANCZOS))
        except Exception:
            foto = None
        self._tiles[chave] = foto
        return foto

    def _limpar_conteudo(self):
        for w in self.conteudo.winfo_children():
            w.destroy()
        self.rolagem.yview_moveto(0)

    def _cartao(self, pai, item, rotulo_botao=None, comando_botao=None):
        """Cartão arredondado estilo App Store (clicar abre detalhe)."""
        cartao = tk.Canvas(pai, height=98, bg=CONTEUDO,
                           highlightthickness=0, bd=0, cursor="hand2")
        ocupado = self.operacao is not None and \
            self.operacao.get("item_id") == item["id"]
        if rotulo_botao is None:
            rotulo_botao = "Instalado" if item["instalado"] \
                else "Instalar"
        if comando_botao is None:
            comando_botao = (lambda it=item: self.abrir_detalhe(it)) \
                if item["instalado"] else \
                (lambda it=item: self.instalar_item(it))

        def desenhar(_e=None):
            w = cartao.winfo_width()
            if w < 120:
                return
            cartao.delete("all")
            if _rr:
                _rr(cartao, 1, 1, w - 1, 97, 18, fill=CARTAO,
                    outline="")
            else:
                cartao.create_rectangle(1, 1, w - 1, 97, fill=CARTAO,
                                        outline="")
            foto = self._tile(item["nome"], 58)
            if foto is not None:
                cartao.create_image(16, 20, image=foto, anchor="nw")
                cartao._foto_tile = foto
            x = 88
            cartao.create_text(
                x, 26, text=_cortar(item["nome"], max(10, (w - 222) // 8)),
                anchor="w", fill=TEXTO, font=(FONTE, 14, "bold"))
            resumo = item["resumo"] or item["id"]
            cartao.create_text(
                x, 50, text=_cortar(resumo, max(12, (w - 222) // 7)),
                anchor="w", fill=SUB, font=(FONTE, 12))
            meta = {"apt": "Sistema (APT)", "flatpak": "Flatpak",
                    "pkcon": "PackageKit"}[item["fonte"]]
            if item["secao"]:
                meta += f" · {item['secao']}"
            if item["versao"]:
                meta += f" · {item['versao']}"
            cartao.create_text(x, 74, text=_cortar(meta, 44),
                               anchor="w", fill=SUB2,
                               font=(FONTE, 11))
            # pílula de ação, igual ao OBTER/ABRIR da App Store
            rotulo = "…" if ocupado else rotulo_botao
            larg = max(84, 30 + len(rotulo) * 8)
            x1, y1 = w - larg - 16, 32
            cor_texto = SUB if item["instalado"] and \
                rotulo_botao == "Instalado" else AZUL
            if _rr:
                _rr(cartao, x1, y1, x1 + larg, y1 + 34, 17,
                    fill="#e4e7f2", outline="", tags="botao")
            cartao.create_text(x1 + larg / 2, y1 + 17, text=rotulo,
                               fill=cor_texto,
                               font=(FONTE, 12, "bold"), tags="botao")
        cartao.bind("<Configure>", desenhar)
        cartao.bind("<Button-1>",
                    lambda e: self.abrir_detalhe(item))
        cartao.tag_bind("botao", "<Button-1>",
                        lambda e: (comando_botao(), "break")[1])
        return cartao

    def _grade(self, itens, rotulo_botao=None, comando_botao=None):
        grade = tk.Frame(self.conteudo, bg=CONTEUDO)
        grade.pack(fill="x", pady=(2, 18))
        grade.columnconfigure(0, weight=1, uniform="c")
        grade.columnconfigure(1, weight=1, uniform="c")
        for i, item in enumerate(itens):
            comando = (lambda it=item: comando_botao(it)) \
                if comando_botao else None
            cartao = self._cartao(grade, item, rotulo_botao, comando)
            cartao.grid(row=i // 2, column=i % 2, sticky="ew",
                        padx=(0, 10) if i % 2 == 0 else (10, 0),
                        pady=6)
        self._ligar_rodinha(grade)
        return grade

    def _mensagem_vazia(self, titulo, texto, botao=None, comando=None):
        caixa = tk.Frame(self.conteudo, bg=CONTEUDO)
        caixa.pack(fill="x", pady=36)
        tk.Label(caixa, text=titulo, bg=CONTEUDO, fg=TEXTO,
                 font=(FONTE, 18, "bold")).pack()
        tk.Label(caixa, text=texto, bg=CONTEUDO, fg=SUB,
                 font=(FONTE, 13), wraplength=640,
                 justify="center").pack(pady=(6, 14))
        if botao and BotaoPilula is not None:
            BotaoPilula(caixa, CONTEUDO, botao, comando).pack()
        self._ligar_rodinha(caixa)

    def _carregando(self, texto):
        self._limpar_conteudo()
        tk.Label(self.conteudo, text=texto, bg=CONTEUDO, fg=SUB,
                 font=(FONTE, 14)).pack(pady=40)

    # -- Descobrir ---------------------------------------------------
    def mostrar_descobrir(self):
        self.vista = "descobrir"
        self.pares_categoria = None
        self._titulo("Descobrir")
        self._montar_lateral()
        self._limpar_conteudo()
        if not self.fonte:
            self._status("")
            self._mensagem_vazia(
                "Nenhuma loja encontrada",
                "Não achei APT, Flatpak nem PackageKit nesta "
                "máquina, então não há catálogo real pra mostrar. "
                "Num Linux Mint/Ubuntu o APT já vem instalado.")
            return
        self._status("Aplicativos reais desta máquina — busca, "
                     "categorias e instalação usam a loja do Linux "
                     "por baixo, sem catálogo inventado.")
        self._hero()
        self._cartao_backends()
        if self.fonte in ("apt", "pkcon"):
            self._secao_titulo("Categorias")
            self._grade_categorias()
        if self.det["apt"]:
            recentes = recentes_dpkg(self.det)
            if recentes:
                self._secao_titulo("Instalados recentemente")
                self._grade(recentes)
        self._ligar_rodinha(self.conteudo)

    def _secao_titulo(self, texto):
        tk.Label(self.conteudo, text=texto, bg=CONTEUDO, fg=TEXTO,
                 font=(FONTE, 19, "bold"), anchor="w").pack(
                     fill="x", pady=(18, 8))

    def _hero(self):
        hero = tk.Canvas(self.conteudo, height=150, bg=CONTEUDO,
                         highlightthickness=0, bd=0)

        def desenhar(_e=None):
            w = hero.winfo_width()
            if w < 200:
                return
            hero.delete("all")
            try:
                from PIL import Image, ImageDraw, ImageTk
                e = 2
                img = Image.new("RGBA", (w * e, 150 * e),
                                (0, 0, 0, 0))
                mascara = Image.new("L", img.size, 0)
                ImageDraw.Draw(mascara).rounded_rectangle(
                    [0, 0, w * e - 1, 150 * e - 1],
                    radius=22 * e, fill=255)
                grad = Image.new("RGBA", img.size)
                gd = ImageDraw.Draw(grad)
                topo, base = (28, 154, 255), (0, 82, 217)
                for y in range(150 * e):
                    t = y / (150 * e - 1)
                    gd.line([(0, y), (w * e, y)], fill=tuple(
                        round(topo[i] + (base[i] - topo[i]) * t)
                        for i in range(3)) + (255,))
                img.paste(grad, (0, 0), mascara)
                foto = ImageTk.PhotoImage(
                    img.resize((w, 150), Image.LANCZOS))
                hero._foto = foto
                hero.create_image(0, 0, image=foto, anchor="nw")
            except Exception:
                if _rr:
                    _rr(hero, 1, 1, w - 1, 149, 22, fill="#0a84ff",
                        outline="")
            hero.create_text(28, 42, text="App Store", anchor="w",
                             fill="white", font=(FONTE, 30, "bold"))
            hero.create_text(
                28, 82, anchor="w", fill="#dbeafe",
                font=(FONTE, 14),
                text="A loja do Linux deste computador, "
                     "com cara de MacBook.")
            fonte_nome = dict(FONTES_INFO).get(self.fonte, "")
            hero.create_text(
                28, 112, anchor="w", fill="#bfdbfe",
                font=(FONTE, 12),
                text=f"Fonte atual: {fonte_nome} · "
                     "instala e remove de verdade")
        hero.bind("<Configure>", desenhar)
        hero.pack(fill="x", pady=(2, 14))

    def _cartao_backends(self):
        """O que foi detectado de verdade + oferta do que falta."""
        linhas = []
        linhas.append(("Sistema (APT/dpkg)",
                       bool(self.det["apt"]),
                       "catálogo, categorias por seção, instalar/"
                       "remover com senha"))
        linhas.append(("Flatpak", bool(self.det["flatpak"]),
                       "apps do Flathub/remoto, sem senha"))
        linhas.append(("PackageKit (pkcon)", bool(self.det["pkcon"]),
                       "busca e grupos do PackageKit"))
        linhas.append(("Loja do Mint (mintinstall)",
                       bool(self.det["mintinstall"]),
                       "abre o Gerenciador de Aplicativos do Mint"))
        caixa = tk.Canvas(self.conteudo, bg=CONTEUDO,
                          highlightthickness=0, bd=0)
        altura = 44 + len(linhas) * 34
        caixa.configure(height=altura)

        def desenhar(_e=None):
            w = caixa.winfo_width()
            if w < 200:
                return
            caixa.delete("all")
            if _rr:
                _rr(caixa, 1, 1, w - 1, altura - 1, 18, fill=CARTAO,
                    outline="")
            caixa.create_text(20, 24, text="Loja do Linux detectada",
                              anchor="w", fill=TEXTO,
                              font=(FONTE, 15, "bold"))
            for i, (nome, tem, desc) in enumerate(linhas):
                y = 58 + i * 34
                caixa.create_oval(20, y - 5, 30, y + 5,
                                  fill="#34c759" if tem else "#d1d1d6",
                                  outline="")
                caixa.create_text(42, y, text=nome, anchor="w",
                                  fill=TEXTO, font=(FONTE, 13,
                                                    "bold"))
                caixa.create_text(
                    300, y, anchor="w", fill=SUB, font=(FONTE, 12),
                    text=desc if tem else "não instalado nesta "
                                          "máquina")
        caixa.bind("<Configure>", desenhar)
        caixa.pack(fill="x", pady=(0, 6))
        # oferta honesta do que falta (instala pelo APT de verdade)
        ofertas = []
        if self.det["apt"] and not self.det["flatpak"]:
            ofertas.append(("Instalar o Flatpak", "flatpak"))
        if self.det["apt"] and not self.det["pkcon"]:
            ofertas.append(("Instalar o PackageKit", "packagekit"))
        if ofertas and BotaoPilula is not None:
            linha = tk.Frame(self.conteudo, bg=CONTEUDO)
            linha.pack(fill="x", pady=(4, 2))
            for rotulo, pacote in ofertas:
                BotaoPilula(
                    linha, CONTEUDO, rotulo,
                    lambda p=pacote: self.instalar_item(
                        _item("apt", p, p,
                              "backend da loja do Linux")),
                    cor="#eef0f6", fg=AZUL).pack(side="left",
                                                 padx=(0, 10))

    def _grade_categorias(self):
        grade = tk.Frame(self.conteudo, bg=CONTEUDO)
        grade.pack(fill="x")
        for c in range(3):
            grade.columnconfigure(c, weight=1, uniform="cat")
        if self.fonte == "apt":
            cats = [(n, s) for n, s in SECOES_APT]
        else:
            cats = [(n, g) for n, g in GRUPOS_PKCON]
        for i, (nome, alvo) in enumerate(cats):
            tile = tk.Canvas(grade, height=64, bg=CONTEUDO,
                             highlightthickness=0, bd=0,
                             cursor="hand2")

            def desenhar(_e=None, tile=tile, nome=nome):
                w = tile.winfo_width()
                if w < 80:
                    return
                tile.delete("all")
                if _rr:
                    _rr(tile, 1, 1, w - 1, 63, 16, fill=CARTAO,
                        outline="")
                foto = self._tile(nome, 40)
                if foto is not None:
                    tile.create_image(12, 12, image=foto, anchor="nw")
                    tile._foto_tile = foto
                tile.create_text(64, 32, text=nome, anchor="w",
                                 fill=TEXTO,
                                 font=(FONTE, 13, "bold"))
            tile.bind("<Configure>", desenhar)
            tile.bind("<Button-1>",
                      lambda e, n=nome, a=alvo:
                      self.mostrar_categoria(n, a))
            tile.grid(row=i // 3, column=i % 3, sticky="ew",
                      padx=(0, 10) if i % 3 < 2 else (0, 0),
                      pady=5)


    # -- busca e listagens -------------------------------------------
    def _busca_mudou(self, texto):
        if self._busca_agendada:
            self.janela.after_cancel(self._busca_agendada)
            self._busca_agendada = None
        if len(texto.strip()) >= 3:
            self._busca_agendada = self.janela.after(
                700, self.buscar)

    def _limpar_busca(self):
        try:
            self.busca.delete(0, "end")
        except Exception:
            pass
        self.mostrar_descobrir()

    def buscar(self, termo=None):
        if termo is None:
            termo = texto_busca(self.busca) if texto_busca \
                else self.busca.get()
        termo = (termo or "").strip()
        if not self.fonte:
            self._status("Sem loja do Linux nesta máquina: "
                         "não há onde buscar.", VERMELHO)
            return
        if len(termo) < 2:
            self._status("Digite pelo menos 2 letras pra buscar.")
            return
        self.termo = termo
        self.vista = "busca"
        self.pares_categoria = None
        self._titulo("Buscar")
        self._montar_lateral()
        fonte_nome = dict(FONTES_INFO)[self.fonte]
        self._status(f"Buscando “{termo}” em {fonte_nome}…")
        self._carregando("Buscando…")
        self._em_thread(
            lambda: buscar(self.fonte, termo, self.det),
            lambda itens, erro: self._mostrar_itens(
                itens, erro,
                vazio_titulo=f"Nada encontrado para “{termo}”",
                vazio_texto="Confira o nome ou tente uma palavra "
                            "mais curta. Se o catálogo estiver "
                            "velho, use \"Atualizar catálogo\"."))

    def mostrar_categoria(self, nome, alvo):
        self.vista = f"cat:{nome}"
        self._titulo(nome)
        self._montar_lateral()
        self._status(f"Lendo a categoria {nome} do catálogo real…")
        self._carregando("Lendo o catálogo…")
        if self.fonte == "apt":
            def trabalho():
                pares = itens_categoria_apt(self.det, alvo)
                return pares, None
            self._em_thread(trabalho,
                            lambda pares, erro:
                            self._mostrar_categoria_apt(nome, pares))
        else:
            self._em_thread(
                lambda: itens_categoria_pkcon(self.det, alvo),
                lambda itens, erro: self._mostrar_itens(
                    itens, erro,
                    vazio_titulo="Categoria vazia",
                    vazio_texto="O PackageKit não devolveu "
                                "aplicativos neste grupo."))

    def _mostrar_categoria_apt(self, nome, pares):
        self.pares_categoria = pares
        self.mostrar_ate = 60
        if not pares:
            self._status("")
            self._limpar_conteudo()
            self._mensagem_vazia(
                "Categoria vazia",
                "O catálogo do APT não tem aplicativos nesta "
                "seção — talvez as listas estejam vazias. "
                "Atualize o catálogo e tente de novo.",
                "Atualizar catálogo",
                lambda: self._operacao_geral("atualizar_catalogo"))
            return
        self._render_categoria_apt(nome)

    def _render_categoria_apt(self, nome):
        pares = self.pares_categoria or []
        exibidos = pares[:self.mostrar_ate]
        instalados = _instalados_apt(self.det,
                                     [n for n, _r in exibidos])
        itens = [_item("apt", n, n, r, n in instalados)
                 for n, r in exibidos]
        self.itens = itens
        self._status(
            f"{len(pares)} aplicativos na seção real do catálogo "
            f"(bibliotecas ficam na busca). Mostrando "
            f"{len(exibidos)}.")
        self._limpar_conteudo()
        self._grade(itens)
        if len(pares) > self.mostrar_ate and BotaoPilula is not None:
            BotaoPilula(self.conteudo, CONTEUDO, "Mostrar mais",
                        lambda: self._mais_categoria(nome)).pack(
                            pady=(2, 20))

    def _mais_categoria(self, nome):
        self.mostrar_ate += 60
        self._render_categoria_apt(nome)

    def mostrar_instalados(self):
        self.vista = "instalados"
        self.pares_categoria = None
        self._titulo("Instalados")
        self._montar_lateral()
        self._status("Lendo o que está instalado de verdade…")
        self._carregando("Lendo instalados…")
        self._em_thread(
            lambda: listar_instalados(self.fonte, self.det),
            lambda itens, erro: self._mostrar_itens(
                itens, erro, limite=60,
                vazio_titulo="Nada instalado por aqui",
                vazio_texto="Nenhum aplicativo instalado foi "
                            "encontrado nesta fonte."))

    def mostrar_atualizacoes(self):
        self.vista = "atualizacoes"
        self.pares_categoria = None
        self._titulo("Atualizações")
        self._montar_lateral()
        self._status("Conferindo atualizações reais…")
        self._carregando("Conferindo…")
        self._em_thread(
            lambda: listar_atualizacoes(self.fonte, self.det),
            self._mostrar_atualizacoes)

    def _mostrar_atualizacoes(self, itens, erro):
        self.atualizacoes[self.fonte] = itens
        self._montar_lateral()
        if not itens:
            self._status("")
            self._limpar_conteudo()
            self._mensagem_vazia(
                "Tudo atualizado",
                "Nenhuma atualização disponível nesta fonte agora."
                + (f" ({erro})" if erro else ""))
            return
        self._status(f"{len(itens)} atualização(ões) disponível(is) "
                     "de verdade.")
        self._limpar_conteudo()
        if BotaoPilula is not None:
            BotaoPilula(self.conteudo, CONTEUDO, "Atualizar tudo",
                        lambda: self._operacao_geral(
                            "atualizar_tudo")).pack(
                                anchor="w", pady=(2, 10))
        self.itens = itens
        self._grade(itens[:60], rotulo_botao="Atualizar",
                    comando_botao=lambda it:
                    self._iniciar_operacao("atualizar_item", it))

    def _carregar_atualizacoes(self, fonte):
        def trabalho():
            itens, _erro = listar_atualizacoes(fonte, self.det)
            self.fila.put(("atualizacoes", fonte, itens))
        threading.Thread(target=trabalho, daemon=True).start()

    def _mostrar_itens(self, itens, erro, vazio_titulo="Nada aqui",
                       vazio_texto="", limite=None):
        self.itens = itens
        self._limpar_conteudo()
        if erro == "sem_remoto":
            self._status("O Flatpak está instalado, mas sem "
                         "nenhum remoto configurado.", VERMELHO)
            self._mensagem_vazia(
                "Flatpak sem loja configurada",
                "Não há remoto (loja) no Flatpak desta máquina, "
                "então não existe catálogo pra buscar. Posso "
                "adicionar o Flathub, a loja oficial do Flatpak, "
                "só pro seu usuário e sem senha.",
                "Adicionar o Flathub",
                lambda: self._operacao_geral("adicionar_flathub"))
            return
        if not itens:
            self._status("")
            botao = comando = None
            if self.det["apt"] and self.fonte == "apt":
                botao = "Atualizar catálogo"
                comando = lambda: self._operacao_geral(
                    "atualizar_catalogo")
            self._mensagem_vazia(vazio_titulo, vazio_texto,
                                 botao, comando)
            if erro:
                self._status(f"O backend respondeu: {erro}",
                             VERMELHO)
            return
        exibidos = itens[:limite] if limite else itens
        extra = f" Mostrando {len(exibidos)} de {len(itens)}; " \
                "use a busca pra achar um específico." \
            if limite and len(itens) > limite else ""
        self._status(f"{len(itens)} resultado(s) do catálogo real."
                     + extra)
        self._grade(exibidos)

    # -- threads e fila ----------------------------------------------
    def _em_thread(self, trabalho, ao_terminar):
        self.geracao += 1
        geracao = self.geracao

        def rodar():
            try:
                itens, erro = trabalho()
            except Exception as e:
                itens, erro = [], str(e)
            self.fila.put(("lista", geracao, itens, erro,
                           ao_terminar))
        threading.Thread(target=rodar, daemon=True).start()

    def _ouvir_fila(self):
        try:
            while True:
                msg = self.fila.get_nowait()
                tipo = msg[0]
                if tipo == "lista":
                    _t, geracao, itens, erro, ao_terminar = msg
                    if geracao == self.geracao:
                        ao_terminar(itens, erro)
                elif tipo == "atualizacoes":
                    _t, fonte, itens = msg
                    self.atualizacoes[fonte] = itens
                    if fonte == self.fonte:
                        self._montar_lateral()
                elif tipo == "detalhe":
                    _t, geracao, detalhe = msg
                    if geracao == self.geracao and \
                            self.vista == "detalhe":
                        self.item_detalhe = detalhe
                        self._render_detalhe()
                elif tipo == "op_linha":
                    self._op_linha(msg[1])
                elif tipo == "op_prog":
                    self._op_progresso(msg[1], msg[2])
                elif tipo == "op_fim":
                    self._op_fim(msg[1], msg[2])
        except queue.Empty:
            pass
        except Exception:
            pass
        try:
            self.janela.after(80, self._ouvir_fila)
        except Exception:
            pass


    # -- detalhe -----------------------------------------------------
    def abrir_detalhe(self, item):
        if self.vista != "detalhe":
            self._vista_anterior = self.vista
            self._titulo_anterior = self.titulo_vista
        self.vista = "detalhe"
        self.item_detalhe = dict(item)
        self._titulo(item["nome"])
        self._montar_lateral()
        self._status("")
        self._render_detalhe()
        self.geracao += 1
        geracao = self.geracao

        def rodar():
            try:
                d = detalhes(item, self.det)
            except Exception:
                d = dict(item)
            self.fila.put(("detalhe", geracao, d))
        threading.Thread(target=rodar, daemon=True).start()

    def _render_detalhe(self):
        item = self.item_detalhe
        if not item:
            return
        self._limpar_conteudo()
        voltar = tk.Label(self.conteudo, text="‹  Voltar",
                          bg=CONTEUDO, fg=AZUL,
                          font=(FONTE, 14, "bold"), cursor="hand2",
                          anchor="w")
        voltar.pack(fill="x", pady=(2, 10))
        voltar.bind("<Button-1>", lambda e: self._voltar())
        topo = tk.Frame(self.conteudo, bg=CONTEUDO)
        topo.pack(fill="x")
        foto = self._tile(item["nome"], 104)
        if foto is not None:
            rotulo = tk.Label(topo, image=foto, bg=CONTEUDO)
            rotulo.image = foto
            rotulo.pack(side="left", padx=(0, 22))
        textos = tk.Frame(topo, bg=CONTEUDO)
        textos.pack(side="left", fill="x", expand=True)
        tk.Label(textos, text=item["nome"], bg=CONTEUDO, fg=TEXTO,
                 font=(FONTE, 26, "bold"), anchor="w",
                 wraplength=640, justify="left").pack(fill="x")
        if item["resumo"]:
            tk.Label(textos, text=item["resumo"], bg=CONTEUDO,
                     fg=SUB, font=(FONTE, 14), anchor="w",
                     wraplength=640, justify="left").pack(
                         fill="x", pady=(2, 0))
        meta = []
        meta.append({"apt": "Sistema (APT)", "flatpak": "Flatpak",
                     "pkcon": "PackageKit"}[item["fonte"]])
        if item.get("versao"):
            meta.append(f"Versão {item['versao']}")
        if item.get("tamanho"):
            meta.append(item["tamanho"])
        if item.get("secao"):
            meta.append(f"Seção {item['secao']}")
        if item.get("remoto"):
            meta.append(f"Remoto {item['remoto']}")
        meta.append(item["id"])
        tk.Label(textos, text=" · ".join(meta), bg=CONTEUDO,
                 fg=SUB2, font=(FONTE, 12), anchor="w",
                 wraplength=640, justify="left").pack(
                     fill="x", pady=(6, 12))
        botoes = tk.Frame(textos, bg=CONTEUDO)
        botoes.pack(anchor="w")
        ocupado = self.operacao is not None
        if BotaoPilula is not None:
            if item["instalado"]:
                tk.Label(botoes, text="Instalado", bg=CONTEUDO,
                         fg=VERDE, font=(FONTE, 14, "bold")).pack(
                             side="left", padx=(0, 14))
                BotaoPilula(botoes, CONTEUDO, "Remover",
                            lambda: self.remover_item(item),
                            cor="#fdecec", fg=VERMELHO).pack(
                                side="left")
            else:
                BotaoPilula(botoes, CONTEUDO,
                            "Instalando…" if ocupado else "Instalar",
                            lambda: self.instalar_item(item)).pack(
                                side="left")
        if item.get("site"):
            site = tk.Label(self.conteudo, text=item["site"],
                            bg=CONTEUDO, fg=AZUL, font=(FONTE, 12),
                            anchor="w", cursor="hand2")
            site.pack(fill="x", pady=(14, 0))
            site.bind("<Button-1>",
                      lambda e, u=item["site"]: subprocess.Popen(
                          ["xdg-open", u],
                          stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL))
        if item.get("descricao"):
            self._secao_titulo("Sobre")
            tk.Label(self.conteudo, text=item["descricao"],
                     bg=CONTEUDO, fg=TEXTO, font=(FONTE, 13),
                     anchor="w", justify="left",
                     wraplength=860).pack(fill="x")
        # área de progresso/log da operação (real, da saída)
        self.area_op = tk.Frame(self.conteudo, bg=CONTEUDO)
        self.area_op.pack(fill="x", pady=(18, 24))
        if self.operacao is not None or self.ultimo_resultado:
            self._render_op()
        self._ligar_rodinha(self.conteudo)

    def _voltar(self):
        anterior = getattr(self, "_vista_anterior", "descobrir")
        if anterior.startswith("cat:") and \
                self.pares_categoria is not None:
            self.vista = anterior
            self._titulo(getattr(self, "_titulo_anterior",
                                 "Categoria"))
            self._montar_lateral()
            self._render_categoria_apt(self.titulo_vista)
        elif anterior == "busca" and self.termo:
            self.buscar(self.termo)
        elif anterior == "instalados":
            self.mostrar_instalados()
        elif anterior == "atualizacoes":
            self.mostrar_atualizacoes()
        else:
            self.mostrar_descobrir()

    # -- operações ---------------------------------------------------
    def instalar_item(self, item):
        self._iniciar_operacao("instalar", item)

    def remover_item(self, item):
        self._confirmar(
            f"Remover {item['nome']}?",
            "O aplicativo sai deste computador. Seus arquivos "
            "pessoais não são apagados.",
            "Remover",
            lambda: self._iniciar_operacao("remover", item))

    def _operacao_geral(self, acao):
        item = _item(self.fonte or "apt", "", "")
        if acao == "atualizar_catalogo":
            item = _item("apt", "", "")
        elif acao == "adicionar_flathub":
            item = _item("flatpak", "", "")
        self._iniciar_operacao(acao, item)

    def _iniciar_operacao(self, acao, item):
        if self.operacao is not None:
            self._status("Já tem uma operação rodando. Espere ela "
                         "terminar.", VERMELHO)
            return
        comando, precisa_senha = comando_operacao(acao, item,
                                                  self.det)
        titulos = {
            "instalar": f"Instalar {item['nome']}",
            "remover": f"Remover {item['nome']}",
            "atualizar_tudo": "Atualizar tudo",
            "atualizar_item": f"Atualizar {item['nome']}",
            "atualizar_catalogo": "Atualizar catálogo",
            "adicionar_flathub": "Adicionar o Flathub",
        }
        op = {"acao": acao, "item": item, "item_id": item["id"],
              "titulo": titulos.get(acao, acao), "comando": comando,
              "linhas": [], "progresso": None, "rotulo_prog": ""}
        if not precisa_senha or os.geteuid() == 0:
            self._executar(op, modo="nenhuma", senha=None)
            return
        if self.det["sudo"]:
            # senha em cache do sudo? nem pergunta
            codigo, _o, _e = _rodar([self.det["sudo"], "-n", "true"],
                                    timeout=5)
            if codigo == 0:
                self._executar(op, modo="sudo_cache", senha=None)
                return
            self._pedir_senha(op)
            return
        if self.det["pkexec"]:
            self._executar(op, modo="pkexec", senha=None)
            return
        self._status("Não achei sudo nem pkexec nesta máquina: "
                     "não tenho como pedir a senha pra instalar.",
                     VERMELHO)

    def _confirmar(self, titulo, texto, rotulo, comando):
        self._dialogo(titulo, texto, rotulo, comando, senha=False)

    def _pedir_senha(self, op):
        def confirmar(senha):
            self._executar(op, modo="sudo_senha", senha=senha)
        self._dialogo(
            "Senha necessária",
            f"Digite sua senha para {op['titulo'].lower()}. "
            "A senha fica só na memória, não é gravada em "
            "lugar nenhum.",
            op["titulo"].split()[0], confirmar, senha=True)

    def _dialogo(self, titulo, texto, rotulo, comando, senha=False):
        d = tk.Toplevel(self.janela)
        d.title(titulo)
        d.configure(bg="#f5f5f7", cursor="arrow")
        d.transient(self.janela)
        largura, altura = 440, 300 if senha else 260
        x = self.janela.winfo_rootx() + \
            max(0, (self.janela.winfo_width() - largura) // 2)
        y = self.janela.winfo_rooty() + 90
        d.geometry(f"{largura}x{altura}+{x}+{y}")
        d.minsize(largura, altura)
        if flutuar_arredondado is not None:
            try:
                flutuar_arredondado(d, w=largura, h=altura,
                                    posicao="manter")
            except Exception:
                pass
        topo = tk.Frame(d, bg="#f5f5f7")
        topo.pack(fill="x", padx=18, pady=(14, 0))
        if semaforo is not None:
            semaforo(topo, "#f5f5f7", ao_fechar=d.destroy).pack(
                side="left")
        tk.Label(d, text=titulo, bg="#f5f5f7", fg=TEXTO,
                 font=(FONTE, 18, "bold")).pack(pady=(8, 4))
        tk.Label(d, text=texto, bg="#f5f5f7", fg=SUB,
                 font=(FONTE, 13), wraplength=380,
                 justify="center").pack(padx=24)
        entrada = None
        if senha:
            entrada = tk.Entry(d, show="•", font=(FONTE, 15),
                               relief="flat", bg="white", fg=TEXTO,
                               insertbackground=TEXTO,
                               highlightthickness=1,
                               highlightbackground=BORDA,
                               highlightcolor=AZUL, justify="center")
            entrada.pack(padx=70, pady=(16, 4), fill="x", ipady=7)
            entrada.focus_set()
            self._senha_entry = entrada
        botoes = tk.Frame(d, bg="#f5f5f7")
        botoes.pack(pady=(16, 18))
        self._dialogo_atual = d

        def fechar():
            self._senha_entry = None
            d.destroy()

        def confirmar():
            if senha:
                valor = entrada.get()
                entrada.delete(0, "end")  # apaga antes de usar
                fechar()
                comando(valor)
            else:
                fechar()
                comando()
        if BotaoPilula is not None:
            BotaoPilula(botoes, "#f5f5f7", "Cancelar", fechar,
                        cor="#e8e8ee", fg=TEXTO).pack(
                            side="left", padx=(0, 12))
            botao_ok = BotaoPilula(botoes, "#f5f5f7", rotulo,
                                   confirmar)
            botao_ok.pack(side="left")
            self._dialogo_botao_ok = botao_ok
        d.bind("<Return>", lambda e: confirmar())
        d.bind("<Escape>", lambda e: fechar())
        try:
            d.grab_set()
        except Exception:
            pass
        return d

    # -- executor com progresso real ---------------------------------
    def _executar(self, op, modo, senha):
        self.operacao = op
        self.ultimo_resultado = None
        self._status(f"{op['titulo']}…")
        if self.vista == "detalhe":
            self._render_detalhe()
        elif self.vista == "busca":
            self.buscar(self.termo)
        comando = list(op["comando"])
        ambiente = dict(os.environ)
        ambiente["DEBIAN_FRONTEND"] = "noninteractive"
        prefixo = []
        if modo == "sudo_senha":
            prefixo = [self.det["sudo"], "-S", "-p", ""]
        elif modo == "sudo_cache":
            prefixo = [self.det["sudo"], "-n"]
        elif modo == "pkexec":
            prefixo = [self.det["pkexec"]]
        # progresso de verdade do apt: fd de status com % de
        # download (dlstatus) e de instalação (pmstatus)
        status_r = status_w = None
        if comando and os.path.basename(comando[0]) == "apt-get":
            status_r, status_w = os.pipe()
            comando = comando[:1] + [
                f"-oAPT::Status-Fd={status_w}",
                "-oDpkg::Use-Pty=0"] + comando[1:]

        def rodar(senha):
            codigo = -1
            try:
                proc = subprocess.Popen(
                    prefixo + comando, stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True,
                    errors="replace", bufsize=1, env=ambiente,
                    pass_fds=(status_w,) if status_w else (),
                    start_new_session=True)
                self.processo = proc
                if status_w is not None:
                    os.close(status_w)
                try:
                    if modo == "sudo_senha":
                        proc.stdin.write((senha or "") + "\n")
                    proc.stdin.close()
                except Exception:
                    pass
                if status_r is not None:
                    threading.Thread(target=self._ler_status_apt,
                                     args=(status_r,),
                                     daemon=True).start()
                for linha in proc.stdout:
                    linha = linha.rstrip("\n")
                    if linha.strip():
                        self.fila.put(("op_linha", linha))
                        pct = self._pct_da_linha(linha)
                        if pct is not None:
                            self.fila.put(("op_prog", pct, ""))
                codigo = proc.wait()
            except Exception as e:
                self.fila.put(("op_linha", f"Não consegui começar: "
                                           f"{e}"))
            finally:
                if status_r is not None:
                    try:
                        os.close(status_r)
                    except Exception:
                        pass
            self.fila.put(("op_fim", codigo, op))
        # senha vai como argumento da thread (closure leria a
        # variavel depois de zerada e o sudo receberia vazio);
        # ela so vive ate entrar no cano do sudo, nunca e gravada
        threading.Thread(target=rodar, args=(senha,),
                         daemon=True).start()
        senha = None

    def _ler_status_apt(self, fd):
        viu_download = False
        try:
            with os.fdopen(fd, "r", errors="replace") as f:
                for linha in f:
                    partes = linha.strip().split(":")
                    if len(partes) < 3:
                        continue
                    try:
                        pct = float(partes[2])
                    except Exception:
                        continue
                    if partes[0] == "dlstatus":
                        viu_download = True
                        self.fila.put(("op_prog", pct * 0.5,
                                       "Baixando…"))
                    elif partes[0] == "pmstatus":
                        total = 50 + pct * 0.5 if viu_download \
                            else pct
                        self.fila.put(("op_prog", total,
                                       "Instalando…"))
        except Exception:
            pass

    @staticmethod
    def _pct_da_linha(linha):
        # flatpak: "Installing… 45%"; pkcon: "[===] 45%"
        m = re.search(r"(\d{1,3})\s*%", linha)
        if m and ("%" in linha) and any(
                p in linha.lower() for p in
                ("install", "download", "updat", "remov",
                 "baixando", "instalando", "atualizando", "[=")):
            return min(100.0, float(m.group(1)))
        return None

    def _render_op(self):
        if not hasattr(self, "area_op") or \
                not self.area_op.winfo_exists():
            return
        for w in self.area_op.winfo_children():
            w.destroy()
        op = self.operacao or self.ultimo_resultado
        if not op:
            return
        caixa = tk.Canvas(self.area_op, bg=CONTEUDO,
                          highlightthickness=0, bd=0)
        linhas = op["linhas"][-7:]
        altura = 96 + max(1, len(linhas)) * 19
        caixa.configure(height=altura)

        def desenhar(_e=None):
            w = caixa.winfo_width()
            if w < 200:
                return
            caixa.delete("all")
            if _rr:
                _rr(caixa, 1, 1, w - 1, altura - 1, 18, fill=CARTAO,
                    outline="")
            titulo = op["titulo"]
            if op.get("resultado"):
                titulo += " — " + op["resultado"]
            caixa.create_text(20, 24, text=titulo, anchor="w",
                              fill=TEXTO, font=(FONTE, 14, "bold"))
            pct = op.get("progresso")
            y = 48
            if _rr:
                _rr(caixa, 20, y, w - 20, y + 10, 5, fill="#e0e0e8",
                    outline="")
                if pct is not None:
                    larg = max(10, (w - 40) * min(100, pct) / 100)
                    _rr(caixa, 20, y, 20 + larg, y + 10, 5,
                        fill=AZUL, outline="")
            rotulo = op.get("rotulo_prog") or (
                f"{pct:.0f}%" if pct is not None else "Trabalhando…")
            caixa.create_text(20, y + 26, text=rotulo, anchor="w",
                              fill=SUB, font=(FONTE, 12))
            for i, linha in enumerate(linhas):
                caixa.create_text(
                    20, y + 50 + i * 19, anchor="w", fill=SUB,
                    font=("DejaVu Sans Mono", 10),
                    text=_cortar(linha, max(30, (w - 40) // 7)))
        caixa.bind("<Configure>", desenhar)
        caixa.pack(fill="x")
        if self.operacao is not None and BotaoPilula is not None:
            BotaoPilula(self.area_op, CONTEUDO, "Cancelar",
                        self._cancelar_op, cor="#fdecec",
                        fg=VERMELHO).pack(anchor="w", pady=(10, 0))

    def _op_linha(self, linha):
        if self.operacao is None:
            return
        self.operacao["linhas"].append(linha)
        if self.vista == "detalhe":
            self._render_op()

    def _op_progresso(self, pct, rotulo):
        if self.operacao is None:
            return
        atual = self.operacao.get("progresso") or 0
        self.operacao["progresso"] = max(atual, pct)
        if rotulo:
            self.operacao["rotulo_prog"] = rotulo
        if self.vista == "detalhe":
            self._render_op()

    def _cancelar_op(self):
        if self.processo is not None:
            try:
                os.killpg(os.getpgid(self.processo.pid),
                          signal.SIGTERM)
            except Exception:
                pass
            self._status("Cancelando… (se já estiver instalando, "
                         "pode demorar um pouco)")

    def _op_fim(self, codigo, op):
        self.processo = None
        self.operacao = None
        op["progresso"] = 100.0 if codigo == 0 else \
            op.get("progresso")
        if codigo == 0:
            op["resultado"] = "pronto"
            op["rotulo_prog"] = "Concluído"
            self._status(f"{op['titulo']}: pronto.", VERDE)
        else:
            op["resultado"] = "não deu certo"
            op["rotulo_prog"] = traduzir_erro(codigo, op["linhas"])
            self._status(f"{op['titulo']}: "
                         f"{traduzir_erro(codigo, op['linhas'])}",
                         VERMELHO)
        self.ultimo_resultado = op
        # estado real de novo: nada de marcar instalado na fé
        if op["acao"] in ("instalar", "remover", "atualizar_tudo",
                          "atualizar_item", "atualizar_catalogo",
                          "adicionar_flathub"):
            if self.fonte in self.atualizacoes:
                del self.atualizacoes[self.fonte]
            self._carregar_atualizacoes(self.fonte)
        if self.vista == "detalhe" and self.item_detalhe:
            item = self.item_detalhe
            self.geracao += 1
            geracao = self.geracao

            def rodar():
                try:
                    d = detalhes(item, self.det)
                except Exception:
                    d = dict(item)
                self.fila.put(("detalhe", geracao, d))
            threading.Thread(target=rodar, daemon=True).start()
            self._render_detalhe()
        elif self.vista == "busca" and self.termo:
            self.buscar(self.termo)
        elif self.vista == "atualizacoes":
            self.mostrar_atualizacoes()
        elif self.vista == "instalados":
            self.mostrar_instalados()
        elif self.vista == "descobrir":
            self.mostrar_descobrir()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    janela = tema_tk(tk.Tk(className="liquid-appstore"))
    janela.title("App Store")
    x = max(0, (janela.winfo_screenwidth() - 1180) // 2)
    y = max(40, (janela.winfo_screenheight() - 760) // 2)
    janela.geometry(f"1180x760+{x}+{y}")
    janela.minsize(900, 600)
    if flutuar_arredondado is not None:
        try:
            flutuar_arredondado(janela, w=1180, h=760)
        except Exception:
            pass
    janela.resizable(True, True)
    janela.configure(bg=CONTEUDO, cursor="arrow")
    app = AppStore(janela)
    termo = " ".join(a for a in argv if not a.startswith("-"))
    if termo:
        try:
            app.busca.delete(0, "end")
            app.busca.insert(0, termo)
        except Exception:
            pass
        janela.after(300, lambda: app.buscar(termo))
    janela.mainloop()
    return app


if __name__ == "__main__":
    main()
