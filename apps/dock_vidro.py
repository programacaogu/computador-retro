#!/usr/bin/env python3
"""Dock em vidro liquido de verdade, flutuando.

Pedido do Gustavo em 2026-12-17 20:32: "Ponha o efeito na doc e
deixa ela arredondada" — o MESMO vidro liquido do Spotlight
(distorcao forte na borda, reflexo medio, sem costura dura
claro-escuro) tambem na Dock, com respiro das bordas da tela,
estilo macOS/iOS. Em 2026-12-18 03:54 ele pediu "Deixa a Dock
um pouco mais quadrada": o raio dos cantos caiu da pilula
total (metade da altura) pra um arredondado moderado, sem
mexer no vidro, nos icones nem no tamanho. Logo depois, as
03:58, "Deixa 25% maior": a Dock inteira escalou 1.25x
(altura 88->110, icone 54->68, respiros e raio 28->35
proporcionais), mantendo o formato um pouco mais quadrado.
O Plank nao
consegue esse efeito (o tema dele e so um veu translucido, sem
refracao do fundo), entao a Dock agora e esta janela propria:

- captura o fundo real atras dela antes de abrir, desfoca, tinge
  e desloca os pixels perto do aro (refracao forte, normal
  suavizada e fade cosseno: sem linha de costura), reflexo
  medio (faixa diagonal larga e suave + filete claro no aro,
  mais forte em cima) — igual ao Spotlight depois do pedido
  das 20:31 ("Vc tirou muito o reflexo": meio-termo visivel);
- cantos arredondados moderados (RAIO_CANTOS, um pouco mais
  quadrada a pedido dele em 2026-12-18 03:54), flutuando com
  margem embaixo e nas laterais;
- icones originais nitidos desenhados por cima do vidro (nao
  entortam), ampliacao ao passar o mouse, rotulo com o nome,
  clique abre o app (pulinho igual ao Mac), separador antes da
  Lixeira, sem emojis;
- os itens vem da mesma configuracao de antes
  (~/.config/plank/dock1: settings + launchers), entao "por na
  Dock" pela tela inicial continua funcionando; sem essa
  configuracao, usa a lista padrao;
- aberta na tela inicial, esconde quando um app abre e volta
  com o mouse bem embaixo (respeita Ajustes > Tela de Inicio:
  dock_visivel / dock_tela_inicial), recapturando o fundo a cada
  vez que reaparece pra refracao ser do fundo atual.

Uso: dock_vidro.py   (autostart; instancia unica)
"""
import json
import math
import os
import re
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "apps"))
CONFIG = os.path.join(HOME, ".config/computador-retro/config.json")
TRAVA = os.path.join(HOME, ".config/computador-retro/dock-vidro.pid")

# 2026-12-18 03:58 o Gustavo pediu "Deixa 25% maior": tudo
# abaixo e a medida anterior x1.25 (arredondado pro inteiro;
# largura total com 17 itens: 1134 -> 1418, +25%).
ICONE = 68            # tamanho normal do icone (era 54)
ESPACO = 12           # respiro entre icones (era 10)
PAD_X = 25            # respiro nas pontas da pilula (era 20)
ALTURA = 110          # altura da Dock (era 88)
RAIO_CANTOS = 35      # raio dos cantos (era 28, que ja era o
                      # "um pouco mais quadrada" das 03:54 em vez
                      # da pilula total de 44; escalado junto pra
                      # manter o mesmo formato)
MARGEM_BAIXO = 18     # flutuando, sem encostar na borda (era 14)
SEP_EXTRA = 20        # respiro do separador antes da Lixeira

PADRAO = ["arquivos", "biblioteca", "launcher", "notas", "firefox",
          "spotify", "youtube", "gmail", "maps", "chatgpt", "canva",
          "calculadora", "ajustes", "skydive", "muse", "galeria",
          "lixeira"]
NOMES = {"biblioteca": "Biblioteca", "lixeira": "Lixeira"}


def _comando_padrao(chave):
    if chave == "biblioteca":
        return f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" biblioteca'
    if chave == "lixeira":
        return f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" arquivos lixeira'
    try:
        from apps_v9 import APP_BY_KEY
        app = APP_BY_KEY.get(chave)
        if app:
            return app[2]
    except Exception:
        pass
    return None


def _nome_padrao(chave):
    if chave in NOMES:
        return NOMES[chave]
    try:
        from apps_v9 import APP_BY_KEY
        app = APP_BY_KEY.get(chave)
        if app:
            return app[0]
    except Exception:
        pass
    return chave.capitalize()


def _icone_padrao(chave):
    for base in (os.path.join(HOME, ".local/share/icons/liquidglass"
                                     "/apps/128"),
                 os.path.join(PROJ, "assets/icones-originais")):
        caminho = os.path.join(base, chave + ".png")
        if os.path.exists(caminho):
            return caminho
    return None


def _base_dock():
    return os.path.join(HOME, ".config/plank/dock1")


def assinatura_itens():
    """Assinatura barata da configuracao da Dock (settings +
    launchers): a Dock aberta percebe item fixado/removido e
    nasce de novo com a lista nova, sem esperar login."""
    partes = []
    base = _base_dock()
    # carimbo dos icones regenerados entra na assinatura: a Dock
    # aberta percebe icone novo (atualizacao/conferencia) e nasce
    # de novo com ele, sem esperar login nem reiniciar o PC
    for rotulo, caminho in [
            ("settings", os.path.join(base, "settings")),
            ("icones", os.path.join(
                HOME, ".local/share/icons/liquidglass/geracao.json"))]:
        try:
            st = os.stat(caminho)
            partes.append((rotulo, st.st_size, st.st_mtime_ns))
        except Exception:
            partes.append((rotulo, -1, -1))
    try:
        for nome in sorted(os.listdir(os.path.join(base, "launchers"))):
            if not nome.endswith(".dockitem"):
                continue
            try:
                st = os.stat(os.path.join(base, "launchers", nome))
                partes.append((nome, st.st_size, st.st_mtime_ns))
            except Exception:
                partes.append((nome, -1, -1))
    except Exception:
        pass
    return tuple(partes)


def registrar_na_dock(nome_arquivo):
    """Poe o .dockitem na lista DockItems do settings (antes da
    Lixeira, igual ao Mac). Anti-bug 2026-12-26 noite: "Fixar na
    Dock" so criava o arquivo em launchers/ e nunca entrava no
    DockItems, e a Dock so lia o settings — o app fixado nao
    aparecia nem no proximo login. Idempotente."""
    base = _base_dock()
    caminho = os.path.join(base, "settings")
    try:
        os.makedirs(os.path.join(base, "launchers"), exist_ok=True)
        try:
            with open(caminho, encoding="utf-8") as f:
                texto = f.read()
        except Exception:
            texto = "[PlankDockPreferences]\n"
        m = re.search(r"DockItems=\[(.*?)\]", texto, re.S)
        nomes = re.findall(r"'([^']+\.dockitem)'",
                           m.group(1)) if m else []
        if nome_arquivo in nomes:
            return True
        pos = next((i for i, n in enumerate(nomes)
                    if "lixeira" in n.lower()), len(nomes))
        nomes.insert(pos, nome_arquivo)
        linha = "DockItems=[" + ", ".join(
            f"'{n}'" for n in nomes) + "]"
        if m:
            texto = texto[:m.start()] + linha + texto[m.end():]
        else:
            texto = texto.rstrip("\n") + "\n" + linha + "\n"
        tmp = caminho + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(texto)
        os.replace(tmp, caminho)
        return True
    except Exception:
        return False


def _limpar_exec(execu):
    """Tira os codigos de campo do Exec (.desktop) sem tocar no
    que esta entre aspas. Anti-bug 2026-12-26 noite: o Bambu
    Studio que o instalar-bambu.sh poe na Dock tem
    Exec="<abridor>" %F ("%F" = arquivos a abrir, no padrao
    .desktop) e a Dock rodava o texto cru no shell -- o clique
    mandava "%F" como se fosse um arquivo pro Bambu, e o
    argumento fantasma ainda derrotava o "acordar o Bambu
    comprimido" do abridor ($# != 0), lancando segunda copia
    pesada no Core 2 Duo. O Spotlight ja tirava esses codigos
    dos apps do sistema; a Dock nao. Codigo solto (%f/%F/%u/%U/
    %d/%D/%n/%N/%i/%c/%k/%v/%m) sai, %% vira %; dentro de aspas
    (sh -c '...') fica intacto, que ali e texto do comando."""
    saida = []
    aspas = None
    i = 0
    while i < len(execu):
        c = execu[i]
        if aspas:
            saida.append(c)
            if c == aspas:
                aspas = None
            i += 1
            continue
        if c in ("'", '"'):
            aspas = c
            saida.append(c)
            i += 1
            continue
        if c == "%" and i + 1 < len(execu):
            prox = execu[i + 1]
            if prox == "%":
                saida.append("%")
                i += 2
                continue
            if prox in "fFuUdDnNickvm":
                # solto ("app %F") ou embutido ("--file=%f"):
                # fora de aspas e codigo de campo, nunca texto
                i += 2
                # nao deixar espaco dobrado onde o codigo saiu
                if saida and saida[-1] in " \t" \
                        and i < len(execu) and execu[i] in " \t":
                    i += 1
                continue
        saida.append(c)
        i += 1
    return "".join(saida).strip()


def _ler_desktop(caminho):
    """Le um .desktop do jeito certo pra Dock: so a secao
    [Desktop Entry] (antes a leitura ingenua deixava um
    [Desktop Action] -- ex.: "nova janela privativa" do
    Firefox -- sobrescrever Exec/Name, e o clique abria a
    acao em vez do app), nome em pt_BR quando houver, Exec
    sem codigo de campo (ver _limpar_exec) e Terminal=true
    abrindo no terminal (senao o clique nao mostrava nada).
    Devolve dict com Name/Exec/Icon prontos, ou {}."""
    dados = {}
    secao = None
    try:
        with open(caminho, encoding="utf-8", errors="ignore") as f:
            for linha in f:
                linha = linha.strip()
                if linha.startswith("["):
                    secao = linha
                    continue
                if secao != "[Desktop Entry]" or "=" not in linha:
                    continue
                chave, _, valor = linha.partition("=")
                dados.setdefault(chave.strip(), valor.strip())
    except Exception:
        return {}
    nome = (dados.get("Name[pt_BR]") or dados.get("Name[pt]")
            or dados.get("Name", "")).strip()
    execu = _limpar_exec(dados.get("Exec", ""))
    if execu and dados.get("Terminal", "").lower() == "true":
        import shlex
        import shutil
        if shutil.which("x-terminal-emulator"):
            execu = "x-terminal-emulator -e " + execu
        elif shutil.which("xfce4-terminal"):
            execu = ("xfce4-terminal --command="
                     + shlex.quote(execu))
    return {"Name": nome, "Exec": execu,
            "Icon": dados.get("Icon", "")}


def remover_da_dock(nome, comando, itens_atuais=None):
    """Tira o item da Dock de verdade (settings + .dockitem).

    Anti-bug 2026-12-26 noite: a Dock nao tinha menu de botao
    direito — fixar funcionava, desfixar era impossivel, a Dock
    so crescia. Remove TODOS os .dockitem do mesmo app (nome ou
    comando iguais, incluindo duplicados antigos). Sem
    configuracao do plank (lista padrao de reserva), grava a
    lista atual sem o item, senao ele voltava no proximo login.
    A Lixeira nao sai (igual ao Mac)."""
    if (nome or "").strip().lower().startswith("lixeira"):
        return False
    base = _base_dock()
    pasta = os.path.join(base, "launchers")
    caminho = os.path.join(base, "settings")
    try:
        os.makedirs(pasta, exist_ok=True)
        try:
            with open(caminho, encoding="utf-8") as f:
                texto = f.read()
        except Exception:
            texto = ""
        m = re.search(r"DockItems=\[(.*?)\]", texto, re.S)
        nomes = re.findall(r"'([^']+\.dockitem)'",
                           m.group(1)) if m else []
        alvo_nome = (nome or "").strip().lower()
        remover = []
        for arquivo in sorted(os.listdir(pasta)):
            if not arquivo.endswith(".dockitem"):
                continue
            try:
                with open(os.path.join(pasta, arquivo),
                          encoding="utf-8") as f:
                    lanc = f.read()
            except Exception:
                continue
            m2 = re.search(r"Launcher=file://(.+)", lanc)
            if not m2:
                continue
            desktop = m2.group(1).strip()
            if not os.path.exists(desktop):
                alt = os.path.join(
                    HOME, ".local/share/applications",
                    os.path.basename(desktop))
                desktop = alt if os.path.exists(alt) else desktop
            # mesma leitura da Dock (_ler_desktop): secao certa,
            # nome pt_BR e Exec sem %F -- senao remover pelo
            # botao direito nao casava com o item mostrado
            dados = _ler_desktop(desktop)
            if not dados:
                continue
            if dados.get("Name", "").strip().lower() == alvo_nome \
                    or (comando and dados.get("Exec") == comando):
                remover.append(arquivo)
        if not remover and not nomes and itens_atuais:
            # lista padrao de reserva: materializa os que ficam
            pasta_apps = os.path.join(
                HOME, ".local/share/applications")
            os.makedirs(pasta_apps, exist_ok=True)
            restantes = [i for i in itens_atuais
                         if i[0].strip().lower() != alvo_nome
                         and i[2] != comando]
            for i, (nome_i, icone_i, cmd_i) in enumerate(restantes):
                chave = os.path.basename(icone_i or "").rsplit(
                    ".", 1)[0] or re.sub(
                        r"[^a-z0-9]+", "-", nome_i.lower()).strip("-")
                desktop = os.path.join(
                    pasta_apps, f"inicio-{chave}.desktop")
                with open(desktop, "w", encoding="utf-8") as f:
                    f.write("[Desktop Entry]\nType=Application\n"
                            f"Name={nome_i}\nExec={cmd_i}\n"
                            f"Icon={icone_i}\n"
                            "Categories=Utility;\nTerminal=false\n")
                arquivo = f"{i:02d}-{chave}.dockitem"
                with open(os.path.join(pasta, arquivo), "w",
                          encoding="utf-8") as f:
                    f.write("[PlankDockItemPreferences]\n"
                            f"Launcher=file://{desktop}\n")
                nomes.append(arquivo)
            remover = []
        elif not remover:
            return False
        nomes = [n for n in nomes if n not in remover]
        for arquivo in remover:
            try:
                os.remove(os.path.join(pasta, arquivo))
            except Exception:
                pass
        linha = "DockItems=[" + ", ".join(
            f"'{n}'" for n in nomes) + "]"
        if m:
            texto = texto[:m.start()] + linha + texto[m.end():]
        else:
            texto = (texto.rstrip("\n") + "\n" + linha + "\n"
                     if texto else
                     "[PlankDockPreferences]\n" + linha + "\n")
        tmp = caminho + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(texto)
        os.replace(tmp, caminho)
        return True
    except Exception:
        return False


def ler_itens():
    """Itens da Dock: (nome, caminho_do_icone, comando).

    Le a configuracao que ja existia (plank/dock1) pra nao perder
    o que o Gustavo pos na Dock; se nao houver, lista padrao."""
    base = _base_dock()
    itens = []
    tinha_config = False
    try:
        with open(os.path.join(base, "settings"), encoding="utf-8") as f:
            texto = f.read()
        m = re.search(r"DockItems=\[(.*?)\]", texto, re.S)
        nomes = re.findall(r"'([^']+\.dockitem)'", m.group(1)) if m else []
        # Fixado antes da correcao do DockItems (arquivo em
        # launchers/ fora do settings) entra tambem, antes da
        # Lixeira: era o "fixei e nunca apareceu". Duplicado do
        # que ja esta na lista cai na deduplicacao abaixo.
        try:
            orfaos = [n for n in sorted(os.listdir(
                os.path.join(base, "launchers")))
                if n.endswith(".dockitem") and n not in nomes]
        except Exception:
            orfaos = []
        def _numero(n):
            cabeca = n.split("-", 1)[0]
            return int(cabeca) if cabeca.isdigit() else 999
        for orfao in orfaos:
            # na posicao do numero dele (15-galeria antes dos
            # fixados novos 17/18), nunca depois da Lixeira
            pos = next((i for i, n in enumerate(nomes)
                        if "lixeira" in n.lower()
                        or _numero(n) > _numero(orfao)), len(nomes))
            nomes.insert(pos, orfao)
        for nome in nomes:
            try:
                with open(os.path.join(base, "launchers", nome),
                          encoding="utf-8") as f:
                    lanc = f.read()
            except Exception:
                continue
            m2 = re.search(r"Launcher=file://(.+)", lanc)
            if not m2:
                continue
            desktop = m2.group(1).strip()
            # o .desktop pode apontar pra HOME de outra instalacao;
            # se nao existir aqui, tenta o mesmo nome na HOME atual
            if not os.path.exists(desktop):
                alt = os.path.join(
                    HOME, ".local/share/applications",
                    os.path.basename(desktop))
                desktop = alt if os.path.exists(alt) else desktop
            dados = _ler_desktop(desktop)
            if not dados:
                continue
            icone = dados.get("Icon", "")
            if icone:
                # icone regenerado na HOME atual vence o caminho
                # gravado no .desktop (instalacao antiga ficava
                # com icone velho, sem o fundinho branco)
                chave = os.path.basename(icone).rsplit(".", 1)[0]
                atual = os.path.join(
                    HOME, ".local/share/icons/liquidglass/apps/128",
                    chave + ".png")
                if os.path.exists(atual):
                    icone = atual
            if icone and not os.path.exists(icone):
                chave = os.path.basename(icone).rsplit(".", 1)[0]
                icone = _icone_padrao(chave) or icone
            if dados.get("Exec"):
                itens.append((dados.get("Name", "?"), icone,
                              dados["Exec"]))
        tinha_config = bool(nomes)
    except Exception:
        itens = []
    # Sem icone repetido: fixar de novo o que ja esta na Dock (ou
    # o .dockitem duplicado que o Launcher criava a cada clique)
    # nao poe dois icones iguais lado a lado. Vale o primeiro.
    vistos_nome, vistos_cmd, unicos = set(), set(), []
    for nome_i, icone_i, cmd_i in itens:
        chave_nome = nome_i.strip().lower()
        if chave_nome in vistos_nome or cmd_i in vistos_cmd:
            continue
        vistos_nome.add(chave_nome)
        vistos_cmd.add(cmd_i)
        unicos.append((nome_i, icone_i, cmd_i))
    itens = unicos
    # Ajustes > Tela de Inicio > Biblioteca de Apps desligado:
    # o icone sai da Dock (vale tambem pra lista do plank, onde
    # ele se reconhece pelo nome/comando/icone). Religar poe de
    # volta: o vigia percebe a mudanca e reinicia a Dock.
    try:
        from biblioteca_ajustes import ligada as _biblioteca_ligada
        biblioteca = _biblioteca_ligada()
    except Exception:
        biblioteca = True
    if not biblioteca:
        itens = [i for i in itens
                 if i[0].strip().lower() != "biblioteca"
                 and "apps_v9.py\" biblioteca" not in i[2]
                 and "apps_v9.py biblioteca" not in i[2]
                 and os.path.basename(i[1] or "") != "biblioteca.png"]
    # Configuracao existente manda, mesmo com poucos itens: quem
    # removeu quase tudo pelo botao direito nao quer a lista
    # padrao de volta (antes <4 ressuscitava os removidos). A
    # reserva so entra sem configuracao nenhuma, ou se todos os
    # .desktop da configuracao quebraram.
    if itens and (tinha_config or len(itens) >= 4):
        return itens
    return [(_nome_padrao(c), _icone_padrao(c) or "",
             _comando_padrao(c) or "true") for c in PADRAO
            if biblioteca or c != "biblioteca"]


_config_cache_dock = {"marca": None, "cfg": {}}


def ler_config():
    # cortada/tipo errado: copia boa .bak vale (nunca lista,
    # que derrubava cfg.get e congelava a Dock no padrao).
    # Cache por data+tamanho (2026-12-26 17:50, desempenho
    # em repouso): o vigia de 700 ms relia e reparseava o
    # config.json pra sempre; mudou, rele na hora.
    try:
        st = os.stat(CONFIG)
        marca = (st.st_mtime_ns, st.st_size)
    except Exception:
        marca = None
    if marca is not None and marca == _config_cache_dock["marca"]:
        return dict(_config_cache_dock["cfg"])
    try:
        from configuracoes import ler_json_seguro
        cfg = ler_json_seguro(CONFIG, {})
    except Exception:
        cfg = {}
    cfg = cfg if isinstance(cfg, dict) else {}
    _config_cache_dock["marca"] = marca
    _config_cache_dock["cfg"] = cfg
    return dict(cfg)


# ---------- vidro liquido (mesma receita do Spotlight) ----------

def _sdf_arredondado(forma, x1, y1, x2, y2, raio):
    import numpy as np
    alt, larg = forma
    yy, xx = np.mgrid[0:alt, 0:larg].astype("float32")
    cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    hx, hy = (x2 - x1) / 2.0 - raio, (y2 - y1) / 2.0 - raio
    qx = np.abs(xx - cx) - hx
    qy = np.abs(yy - cy) - hy
    fora = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2)
    dentro = np.minimum(np.maximum(qx, qy), 0)
    dist = -(fora + dentro - raio)  # positiva dentro
    gy, gx = np.gradient(dist)
    norma = np.sqrt(gx * gx + gy * gy) + 1e-6
    return dist, -gx / norma, -gy / norma  # normal pra fora


def _suavizar_campo(a, raio, passes=2):
    """Box blur separavel: normal girando devagar nos cantos e
    cancelando no eixo central (sem costura claro-escuro)."""
    import numpy as np
    for _ in range(passes):
        for eixo in (1, 0):
            pad = [(0, 0), (0, 0)]
            pad[eixo] = (raio, raio)
            q = np.pad(a, pad, mode="reflect")
            c = np.cumsum(q, axis=eixo, dtype="float32")
            c = np.pad(c, [(1, 0) if i == eixo else (0, 0)
                           for i in range(2)], mode="constant")
            n = 2 * raio + 1
            hi = [slice(None)] * 2
            lo = [slice(None)] * 2
            hi[eixo] = slice(n, None)
            lo[eixo] = slice(None, -n)
            a = (c[tuple(hi)] - c[tuple(lo)]) / n
    return a


def _gerar_vidro_pil(fundo, largura, altura, raio=RAIO_CANTOS):
    """Vidro sem numpy (2026-12-26 anti-bug da noite): o
    instalador do PC nao garantia python3-numpy, e sem ele a
    Dock caia numa laje retangular solida #9db4c8 (foto antes)
    e o Spotlight nem abria. Reserva so com PIL: fundo real
    desfocado + tinta + aro claro, sem refracao — continua
    vidro arredondado e legivel em qualquer Mint limpo."""
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    M = (fundo.width - largura) // 2
    centro = fundo.crop((M, M, M + largura, M + altura))
    borrado = centro.filter(ImageFilter.GaussianBlur(14))
    borrado = ImageEnhance.Color(borrado).enhance(1.35)
    borrado = ImageEnhance.Brightness(borrado).enhance(1.07)
    tingido = Image.blend(borrado, Image.new(
        "RGB", borrado.size, (196, 214, 234)), 0.36)
    mascara = Image.new("L", (largura, altura), 0)
    ImageDraw.Draw(mascara).rounded_rectangle(
        [0, 0, largura - 1, altura - 1], radius=raio, fill=255)
    saida = centro.copy()
    saida.paste(tingido, (0, 0), mascara)
    d = ImageDraw.Draw(saida, "RGBA")
    d.rounded_rectangle([1, 1, largura - 2, altura - 2],
                        radius=raio, outline=(255, 255, 255, 150),
                        width=2)
    d.rounded_rectangle([2, 3, largura - 3, altura - 2],
                        radius=raio, outline=(40, 55, 75, 70),
                        width=1)
    return saida


def gerar_vidro(fundo, largura, altura, raio=RAIO_CANTOS):
    try:
        return _gerar_vidro_numpy(fundo, largura, altura, raio)
    except Exception:
        return _gerar_vidro_pil(fundo, largura, altura, raio)


_GEOMETRIA_VIDRO = {}


def _geometria_vidro(largura, altura, raio, M):
    """Campos do vidro que so dependem do TAMANHO da Dock
    (refracao, alfa, reflexos), guardados entre um
    aparecimento e outro (2026-12-26 anti-bug da noite).
    Antes eram recalculados em 1758x450 a cada vez que a
    Dock subia no hover: 402 ms medidos nesta maquina, e no
    Core 2 Duo a Dock demorava pra aparecer. O fundo continua
    capturado de novo a cada vez; so a geometria, que nao
    muda, e reusada — o vidro sai pixel a pixel igual.
    Campos ja recortados na pilula (altura x largura)."""
    chave = (largura, altura, raio, M)
    if chave in _GEOMETRIA_VIDRO:
        return _GEOMETRIA_VIDRO[chave]
    import numpy as np
    alt, larg = altura + 2 * M, largura + 2 * M
    yy, xx = np.mgrid[0:alt, 0:larg].astype("float32")
    dist, nx, ny = _sdf_arredondado(
        (alt, larg), M, M, M + largura - 1, M + altura - 1,
        raio)
    nx_s = _suavizar_campo(nx, 14)
    ny_s = _suavizar_campo(ny, 14)
    # distorcao forte na borda, igual ao Spotlight (16x): o fundo
    # entorta bem no aro e o deslocamento some pra dentro
    desloc = 120.0 * np.exp(-np.maximum(dist, 0) / 19.0)
    sx = np.clip(xx + nx_s * desloc, 0, larg - 1).astype(int)
    sy = np.clip(yy + ny_s * desloc, 0, alt - 1).astype(int)
    t = np.clip(np.maximum(dist, 0) / 52.0, 0, 1)
    alfa = (0.5 + 0.5 * np.cos(np.pi * t))[..., None]
    # reflexo MEDIO (20:31: tirar o reflexo foi demais): faixa
    # diagonal larga e suave, gradiente continuo sem linha dura
    faixa = np.exp(-(((xx - M - 0.30 * largura) +
                      (yy - M) * 0.85) / 260.0) ** 2)
    # filete claro do aro, mais forte em cima (reflexo medio;
    # 2026-12-25 polimento: a faixa de cima estourava branca e
    # reta na foto, baixou um pouco sem tirar o vidro)
    aro = np.exp(-np.maximum(dist, 0) / 5.0)
    cima = np.clip(-ny_s, 0, 1)
    # fio de contorno de 1 px na borda exata: claro em cima,
    # escuro embaixo/lados — define a pilula sobre fundo claro
    # sem sombra-laje (sem compositor alpha vira bloco, licao
    # dos menus/janelas)
    fio = np.exp(-np.maximum(dist, 0) / 1.1)
    # sombra interna bem leve embaixo: espessura do vidro sem
    # pesar (2026-12-17 22:53 "Deixa menos sombra", mesma
    # delicadeza das capsulas do Notas)
    baixo = np.clip(ny_s, 0, 1)
    # fio de luz no topo do vidro (2026-12-26, pedido do Gustavo
    # "vai trabalhando o visual da Dock"): linha clara fina logo
    # abaixo do aro superior, caindo em gradiente — espessura de
    # vidro igual a Ilha, sem gloss velho nem faixa dura
    fio_topo = np.exp(-((np.maximum(dist, 0) - 3.0) / 2.2) ** 2)
    # parcelas somadas na mesma ordem de antes, pra o vidro
    # sair identico ao de antes da guarda
    parcelas = [
        (faixa * 30.0)[..., None],
        (aro * (26 + 44 * cima))[..., None],
        (fio * (30 * cima - 22 * (1 - cima)))[..., None],
        -(np.exp(-np.maximum(dist, 0) / 9.0) *
          baixo * 10.0)[..., None],
        (fio_topo * cima * 34.0)[..., None],
    ]
    recorte = (slice(M, M + altura), slice(M, M + largura))
    geo = (sx[recorte].copy(), sy[recorte].copy(),
           alfa[recorte].copy(),
           (dist >= 0)[recorte].copy(),
           [p[recorte].copy() for p in parcelas])
    if len(_GEOMETRIA_VIDRO) >= 4:
        _GEOMETRIA_VIDRO.clear()
    _GEOMETRIA_VIDRO[chave] = geo
    return geo


def _gerar_vidro_numpy(fundo, largura, altura, raio=RAIO_CANTOS):
    """Imagem da pilula sobre o fundo real capturado (com margem
    ao redor pra refracao buscar pixel de fora da Dock).

    fundo: imagem (largura+2*M) x (altura+2*M), Dock no centro.
    Distorcao forte no aro caindo em fade cosseno, reflexo medio
    (faixa diagonal larga/suave + filete do aro), sem costura."""
    import numpy as np
    from PIL import Image, ImageEnhance, ImageFilter
    M = (fundo.width - largura) // 2
    borrado = fundo.filter(ImageFilter.GaussianBlur(14))
    borrado = ImageEnhance.Color(borrado).enhance(1.35)
    borrado = ImageEnhance.Brightness(borrado).enhance(1.07)
    base = np.asarray(borrado).astype("float32")[
        M:M + altura, M:M + largura]
    fonte_img = fundo.filter(ImageFilter.GaussianBlur(10))
    fonte_img = ImageEnhance.Color(fonte_img).enhance(1.45)
    fonte_img = ImageEnhance.Brightness(fonte_img).enhance(1.09)
    fonte = np.asarray(fonte_img).astype("float32")
    sx, sy, alfa, dentro, parcelas = _geometria_vidro(
        largura, altura, raio, M)
    refratado = fonte[sy, sx]
    tinta = np.array((196, 214, 234), dtype="float32")
    forca = 0.36
    ting_refr = refratado * (1 - forca) + tinta * forca
    ting_base = base * (1 - forca) + tinta * forca
    tingido = ting_base * (1 - alfa) + ting_refr * alfa
    for parcela in parcelas:
        tingido += parcela
    saida = np.asarray(fundo).astype("float32")[
        M:M + altura, M:M + largura].copy()
    saida[dentro] = tingido[dentro]
    return Image.fromarray(
        np.clip(saida, 0, 255).astype("uint8"))


def _cadeia_x(janela):
    """(disp, x11, xext, [janela interna ... externa]) ou None.

    O winfo_id() do Tk e a janela INTERNA; quem aparece na
    tela e a externa (wrapper). A Ilha aprendeu isso no PC
    real (2026-12-26 16:04: recortar so a interna deixava a
    externa retangular pintada de preto), mas a Dock seguia
    recortando so a interna -- medido no Xvfb: externa
    shaped=0, interna shaped=1. A mascara vai na cadeia toda."""
    import ctypes
    x11 = ctypes.CDLL("libX11.so.6")
    xext = ctypes.CDLL("libXext.so.6")
    VP, UL, IN = ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int
    x11.XOpenDisplay.restype = VP
    x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
    x11.XDefaultScreen.restype = IN
    x11.XDefaultScreen.argtypes = [VP]
    x11.XRootWindow.restype = UL
    x11.XRootWindow.argtypes = [VP, IN]
    x11.XQueryTree.argtypes = [VP, UL, ctypes.POINTER(UL),
                               ctypes.POINTER(UL),
                               ctypes.POINTER(ctypes.POINTER(UL)),
                               ctypes.POINTER(ctypes.c_uint)]
    x11.XFree.argtypes = [VP]
    x11.XFlush.argtypes = [VP]
    x11.XCloseDisplay.argtypes = [VP]
    disp = x11.XOpenDisplay(None)
    if not disp:
        return None
    raiz = x11.XRootWindow(disp, x11.XDefaultScreen(disp))
    cadeia = [janela.winfo_id()]
    atual = cadeia[0]
    for _ in range(4):
        r_, pai = UL(), UL()
        filhos = ctypes.POINTER(UL)()
        n = ctypes.c_uint()
        if not x11.XQueryTree(disp, atual, ctypes.byref(r_),
                              ctypes.byref(pai),
                              ctypes.byref(filhos),
                              ctypes.byref(n)):
            break
        if filhos:
            x11.XFree(filhos)
        if not pai.value or pai.value == raiz:
            break
        cadeia.append(pai.value)
        atual = pai.value
    return disp, x11, xext, cadeia


def forma_aplicada(janela):
    """True se a janela EXTERNA esta recortada (XShape),
    False se voltou a retangulo, None se nao deu pra ver.
    O vigia usa pra autocura: recorte que caiu se reaplica."""
    try:
        import ctypes
        aberto = _cadeia_x(janela)
        if not aberto:
            return None
        disp, x11, xext, cadeia = aberto
        try:
            IN = ctypes.c_int
            xext.XShapeQueryExtents.argtypes = \
                [ctypes.c_void_p, ctypes.c_ulong] + \
                [ctypes.POINTER(IN)] * 10
            vals = [IN() for _ in range(10)]
            xext.XShapeQueryExtents(
                disp, cadeia[-1],
                *[ctypes.byref(v) for v in vals])
            return bool(vals[0].value) and vals[3].value > 0 \
                and vals[4].value > 0
        finally:
            x11.XCloseDisplay(disp)
    except Exception:
        return None


def forma_arredondada(janela, largura, altura, raio, desloc_y=0,
                      coluna=None):
    """Recorta a janela (XShape) num retangulo bem arredondado.
    desloc_y: a pilula comeca desloc_y px abaixo do topo da
    janela (faixa do pulo do icone, 2026-12-26 noite); coluna
    (x1, x2) abre so aquela coluna da faixa, pro icone que
    esta pulando subir inteiro pra fora da pilula igual ao
    Mac, sem a faixa toda bloquear clique no app atras.
    Mascara na cadeia interna+externa (ver _cadeia_x).
    Devolve True se aplicou."""
    try:
        import ctypes
        aberto = _cadeia_x(janela)
        if not aberto:
            return False
        disp, x11, xext, cadeia = aberto
        VP, UL, IN = ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int
        x11.XCreatePixmap.restype = UL
        x11.XCreatePixmap.argtypes = [VP, UL, IN, IN, IN]
        x11.XCreateGC.restype = VP
        x11.XCreateGC.argtypes = [VP, UL, UL, VP]
        x11.XSetForeground.argtypes = [VP, VP, UL]
        x11.XFillRectangle.argtypes = [VP, UL, VP, IN, IN, IN, IN]
        x11.XFillArc.argtypes = [VP, UL, VP, IN, IN, IN, IN, IN, IN]
        xext.XShapeCombineMask.argtypes = [VP, UL, IN, IN, IN, UL, IN]
        x11.XFreePixmap.argtypes = [VP, UL]
        x11.XFreeGC.argtypes = [VP, VP]
        janela.update_idletasks()
        raiz = x11.XRootWindow(disp, x11.XDefaultScreen(disp))
        pix = x11.XCreatePixmap(disp, raiz, largura,
                                altura + desloc_y, 1)
        gc = x11.XCreateGC(disp, pix, 0, None)
        x11.XSetForeground(disp, gc, 0)
        x11.XFillRectangle(disp, pix, gc, 0, 0, largura,
                           altura + desloc_y)
        x11.XSetForeground(disp, gc, 1)
        raio = max(0, min(raio, largura // 2, altura // 2))
        x11.XFillRectangle(disp, pix, gc, raio, desloc_y,
                           largura - 2 * raio, altura)
        x11.XFillRectangle(disp, pix, gc, 0, desloc_y + raio,
                           largura, altura - 2 * raio)
        for cx, cy in ((0, desloc_y), (largura - 2 * raio, desloc_y),
                       (0, desloc_y + altura - 2 * raio),
                       (largura - 2 * raio,
                        desloc_y + altura - 2 * raio)):
            x11.XFillArc(disp, pix, gc, cx, cy, 2 * raio, 2 * raio,
                         0, 360 * 64)
        if coluna is not None and desloc_y > 0:
            cx1 = max(0, int(coluna[0]))
            cx2 = min(largura, int(coluna[1]))
            if cx2 > cx1:
                x11.XFillRectangle(disp, pix, gc, cx1, 4,
                                   cx2 - cx1, desloc_y + raio - 4)
        for win in cadeia:
            xext.XShapeCombineMask(disp, win, 0, 0, 0, pix, 0)
        x11.XFreePixmap(disp, pix)
        x11.XFreeGC(disp, gc)
        x11.XFlush(disp)
        x11.XCloseDisplay(disp)
        return True
    except Exception:
        return False


LOG_DOCK = os.path.join(
    HOME, ".local/share/computador-retro/dock.log")
BATIMENTO = os.path.join(
    HOME, ".local/share/computador-retro/dock-batimento")


def _log_dock(texto):
    """Registro da Dock com o MOTIVO de cada mostrar/esconder
    (2026-12-26 17:44, video do PC real: Dock invisivel na
    tela inicial e com mouse embaixo, e o log antigo so dizia
    "escondeu" -- impossivel separar config desligada, app
    contado errado, captura travada e processo morto).
    Agora cada transicao registra config lida, janela que
    causou, geometria e resolucao. Rotacao guarda a geracao
    anterior (dock.log.1) em vez de apagar a prova."""
    try:
        os.makedirs(os.path.dirname(LOG_DOCK), exist_ok=True)
        try:
            if os.path.getsize(LOG_DOCK) > 262144:
                os.replace(LOG_DOCK, LOG_DOCK + ".1")
        except Exception:
            pass
        with open(LOG_DOCK, "a", encoding="utf-8") as f:
            f.write(time.strftime("%d/%m %H:%M:%S ")
                    + f"[pid {os.getpid()}] " + texto + "\n")
    except Exception:
        pass


def _idade_batimento():
    """Segundos desde o ultimo sinal de vida da Dock dona da
    trava, ou None se ela nunca gravou (versao antiga)."""
    try:
        return max(0.0, time.time() - os.path.getmtime(BATIMENTO))
    except Exception:
        return None


def gravar_batimento(estado_txt=""):
    """Sinal de vida pro relancamento saber se a Dock dona da
    trava esta viva de verdade ou travada (mainloop preso em
    captura de tela no GMA, processo em D no HD morrendo):
    trava ocupada + batimento velho = toma o lugar dela."""
    try:
        os.makedirs(os.path.dirname(BATIMENTO), exist_ok=True)
        with open(BATIMENTO, "w", encoding="utf-8") as f:
            f.write(f"{time.time():.3f} pid={os.getpid()} "
                    f"{estado_txt}\n")
    except Exception:
        pass


def _cfg_bool(cfg, chave, padrao=True):
    """Interruptor do config.json sem armadilha de tipo:
    false/0/"false"/"nao"/"off" desligam; o resto liga."""
    if chave not in cfg:
        return padrao
    valor = cfg.get(chave)
    if isinstance(valor, str):
        return valor.strip().lower() not in (
            "false", "nao", "não", "off", "0", "")
    return bool(valor)


# --- Dock desligada herdada: religa uma vez, com aviso --------
# Video do PC real 2026-12-26 19:09: painel do Mint sumiu (era
# pra sumir) e a Dock do Retro continuou invisivel na Tela de
# Inicio sem janela nenhuma. Causa plausivel numero um, ainda
# nao descartada por nenhuma rodada: dock_visivel=false (ou
# dock_tela_inicial=false) herdado no config.json -- gravado
# por versao antiga/area de trabalho/exportacao, nunca
# escolhido pelo Gustavo nos Ajustes. Com dock_visivel=false
# nem o mouse embaixo mostra; com dock_tela_inicial=false ela
# so aparece no hover, que na TV com overscan pode nao
# alcancar. Silencio herdado nao e escolha: a primeira vez
# que esta versao roda (atualizador conferir ou a propria
# Dock ao nascer, quem vier primeiro), false sem marca de
# origem religa, COM aviso na tela, e a origem fica marcada
# em dois lugares:
#   1. config.json: dock_visivel_origem /
#      dock_tela_inicial_origem = "herdado-religado" (os
#      Ajustes gravam "ajustes" quando ele mexe no
#      interruptor, ver ajustes.py _toggle);
#   2. arquivo-marca dock-escolha-origem.json ao lado do
#      config: a migracao roda UMA vez por maquina. Com a
#      marca presente, false no config e escolha consciente
#      posterior e e respeitado pra sempre -- a Dock nunca
#      religa sozinha de novo nem briga com ele.
# A marca e arquivo separado de proposito: os Ajustes salvam
# o config.json inteiro a partir da copia lida ao abrir, e
# uma copia velha nao pode apagar a marca e fazer a migracao
# rodar de novo contra um desligar consciente.
MARCA_ORIGEM_DOCK = os.path.join(
    HOME, ".config/computador-retro/dock-escolha-origem.json")
AREAS_TRABALHO = os.path.join(
    HOME, ".config/computador-retro/areas-trabalho.json")
CHAVES_DOCK = ("dock_visivel", "dock_tela_inicial")
AVISO_DOCK_RELIGADA = (
    "A Dock estava desligada numa configuração antiga e foi "
    "religada. Pra desligar de verdade: Ajustes > Tela de "
    "Início > Mostrar Dock.")
_migracao_dock = {"feita": False, "religou": False,
                  "persistiu": True}


def _salvar_json_duas_vezes(caminho, dados):
    """Atomico + .bak tambem com o conteudo NOVO: salvar uma
    vez so copia o arquivo velho (com o false herdado) pro
    .bak, e se o principal um dia cortar no HD falhando, o
    ler_json_seguro ressuscitaria o false da copia."""
    from configuracoes import salvar_json_atomico
    salvar_json_atomico(caminho, dados, indent=2)
    salvar_json_atomico(caminho, dados, indent=2)


def _limpar_areas_dock(chaves_religar):
    """False herdado tambem mora no retrato de config de cada
    area de trabalho (areas_trabalho.CHAVES_AREA): trocar de
    area reaplica o retrato no config.json e desligaria a
    Dock de novo, ja com a marca da migracao presente (ai ela
    respeitaria e sumia). Limpa os retratos na migracao.
    Devolve quantos retratos foram corrigidos."""
    if not chaves_religar:
        return 0
    try:
        from configuracoes import ler_json_seguro
        estado_areas = ler_json_seguro(AREAS_TRABALHO, {})
    except Exception:
        return 0
    if not isinstance(estado_areas, dict):
        return 0
    corrigidos = 0
    for area in estado_areas.get("areas") or []:
        cfg_area = area.get("config") if isinstance(
            area, dict) else None
        if not isinstance(cfg_area, dict):
            continue
        mudou = False
        for chave in chaves_religar:
            if chave in cfg_area and not _cfg_bool(
                    cfg_area, chave, True):
                cfg_area[chave] = True
                mudou = True
        if mudou:
            corrigidos += 1
    if corrigidos:
        try:
            _salvar_json_duas_vezes(AREAS_TRABALHO, estado_areas)
        except Exception as e:
            _log_dock(f"migracao: nao consegui limpar o false "
                      f"herdado das areas de trabalho: {e!r}")
            return 0
    return corrigidos


def migrar_config_dock_herdada():
    """Roda uma vez por maquina (ver bloco acima). Devolve
    dict {religou, chaves, aviso_pendente, motivo}. Quem
    chama: a Dock ao nascer e o atualizador no conferir --
    quem vier primeiro migra; o outro ve a marca e nao faz
    nada. O aviso na tela e da Dock (pilula sobre ela, ver
    mostrar_aviso_dock): aviso_pendente fica na marca ate a
    Dock mostrar, mesmo se quem migrou foi o atualizador
    sem tela. Nao levanta excecao: config que nao grava
    (HD falhando) nao pode impedir a Dock de nascer -- ela
    religa em memoria nesta sessao e tenta gravar de novo
    no proximo nascimento (sem marca, sem aviso repetido
    dentro do mesmo processo)."""
    if _migracao_dock["feita"]:
        return {"religou": _migracao_dock["religou"],
                "chaves": [], "aviso_pendente": False,
                "motivo": "ja migrado neste processo"}
    _migracao_dock["feita"] = True
    try:
        from configuracoes import ler_json_seguro
        marca = ler_json_seguro(MARCA_ORIGEM_DOCK, {})
    except Exception:
        marca = {}
    if isinstance(marca, dict) and marca.get("origem"):
        _log_dock(f"migracao da Dock ja feita "
                  f"({marca.get('origem')!r} em "
                  f"{marca.get('em', '?')}); config atual e "
                  f"escolha e sera respeitado")
        return {"religou": False, "chaves": [],
                "aviso_pendente": bool(
                    marca.get("aviso_pendente")),
                "motivo": "marca presente"}
    cfg = ler_config()
    # false com origem "ajustes" ja e escolha consciente
    # (ele mexeu no interruptor antes da migracao rodar):
    # respeita essa chave, migra so a outra se precisar.
    religar = [chave for chave in CHAVES_DOCK
               if chave in cfg
               and not _cfg_bool(cfg, chave, True)
               and cfg.get(chave + "_origem") != "ajustes"]
    # retrato de area com false herdado conta mesmo se o
    # config principal ja esta ligado: trocar de area
    # desligaria a Dock depois da migracao.
    areas_corrigidas = _limpar_areas_dock(
        [c for c in CHAVES_DOCK
         if cfg.get(c + "_origem") != "ajustes"])
    religou = bool(religar or areas_corrigidas)
    antes = {c: cfg.get(c, "(ausente)") for c in CHAVES_DOCK}
    if religar:
        for chave in religar:
            cfg[chave] = True
            cfg[chave + "_origem"] = "herdado-religado"
        cfg["dock_escolha_em"] = time.strftime(
            "%Y-%m-%d %H:%M:%S")
        try:
            _salvar_json_duas_vezes(CONFIG, cfg)
            # cache do ler_config: a Dock le o valor novo ja,
            # sem esperar o carimbo do arquivo mudar
            _config_cache_dock["marca"] = None
        except Exception as e:
            _migracao_dock.update(religou=True, persistiu=False)
            _log_dock(f"migracao: dock desligada herdada "
                      f"({antes}) religada EM MEMORIA, mas "
                      f"nao consegui gravar o config: {e!r}; "
                      f"tento de novo no proximo nascimento")
            return {"religou": True, "chaves": religar,
                    "aviso_pendente": True,
                    "motivo": "religou sem persistir"}
    origem = "herdado-religado" if religou else "padrao"
    try:
        _salvar_json_duas_vezes(MARCA_ORIGEM_DOCK, {
            "origem": origem,
            "em": time.strftime("%Y-%m-%d %H:%M:%S"),
            "religou": religou,
            "chaves_religadas": religar,
            "areas_corrigidas": areas_corrigidas,
            "valores_antes": {c: str(v)
                              for c, v in antes.items()},
            "aviso_pendente": religou})
    except Exception as e:
        _log_dock(f"migracao: nao consegui gravar a marca "
                  f"de origem: {e!r}")
        if religou:
            _migracao_dock.update(religou=True,
                                  persistiu=False)
            return {"religou": True, "chaves": religar,
                    "aviso_pendente": True,
                    "motivo": "religou sem marca"}
    _migracao_dock["religou"] = religou
    if religou:
        _log_dock(f"migracao: Dock estava desligada numa "
                  f"configuracao antiga (antes: {antes}, "
                  f"areas corrigidas: {areas_corrigidas}) e "
                  f"foi RELIGADA; aviso vai aparecer sobre "
                  f"a Dock. Desligar depois nos Ajustes e "
                  f"escolha e sera respeitado")
    else:
        _log_dock(f"migracao: config da Dock ja estava "
                  f"ligado (antes: {antes}); origem marcada "
                  f"como padrao, desligar depois nos "
                  f"Ajustes sera respeitado")
    return {"religou": religou, "chaves": religar,
            "aviso_pendente": religou,
            "motivo": origem}


def consumir_aviso_dock():
    """True se ha aviso de religamento esperando a Dock
    mostrar (quem migrou pode ter sido o atualizador, sem
    tela). Consome: limpa a bandeira na marca pra nao
    repetir a cada login."""
    try:
        from configuracoes import ler_json_seguro
        marca = ler_json_seguro(MARCA_ORIGEM_DOCK, {})
    except Exception:
        marca = {}
    if not (isinstance(marca, dict)
            and marca.get("aviso_pendente")):
        # religou em memoria sem persistir: avisa nesta
        # sessao mesmo sem marca gravada
        return bool(_migracao_dock["religou"]
                    and not _migracao_dock["persistiu"])
    marca["aviso_pendente"] = False
    try:
        _salvar_json_duas_vezes(MARCA_ORIGEM_DOCK, marca)
    except Exception:
        pass
    return True


def _cfg_dock_efetivo(cfg):
    """(dock_visivel, dock_tela_inicial) valendo agora. Se a
    migracao religou mas nao conseguiu gravar (HD falhando),
    o config no disco continua false e quem manda nesta
    sessao e o religamento em memoria -- senao a Dock
    nasceria invisivel de novo justamente no PC com o disco
    morrendo. Persistiu, o config gravado ja diz true e
    esta funcao so le ele."""
    visivel = _cfg_bool(cfg, "dock_visivel", True)
    inicial = _cfg_bool(cfg, "dock_tela_inicial", True)
    if _migracao_dock["religou"] \
            and not _migracao_dock["persistiu"]:
        return True, True
    return visivel, inicial


def _renascer(motivo):
    """execv com freio anti-loop: se a Dock renascer mais de
    6 vezes em 2 min (assinatura mudando sem parar, por
    exemplo), ela FICA visivel com o que tem em vez de
    piscar/sumir renascendo pra sempre. Contagem vai no
    ambiente, que o execv preserva e o relancamento nao."""
    agora = time.time()
    try:
        vezes, desde = os.environ.get(
            "COMPUTADOR_RETRO_DOCK_RENASCIMENTOS", "0 0").split()
        vezes, desde = int(vezes), float(desde)
    except Exception:
        vezes, desde = 0, agora
    if agora - desde > 120:
        vezes, desde = 0, agora
    if vezes >= 6:
        _log_dock(f"renascimento barrado ({motivo}): {vezes} "
                  f"em {agora - desde:.0f}s, ficando visivel "
                  f"com o estado atual")
        return False
    os.environ["COMPUTADOR_RETRO_DOCK_RENASCIMENTOS"] = \
        f"{vezes + 1} {desde:.0f}"
    # gancho de teste de travamento e de uma vez so
    os.environ.pop("COMPUTADOR_RETRO_DOCK_TRAVA_VIGIA_S", None)
    _log_dock(f"renascendo: {motivo} "
              f"({vezes + 1}o em {agora - desde:.0f}s)")
    gravar_batimento("renascendo: " + motivo)
    os.execv(sys.executable,
             [sys.executable, os.path.abspath(__file__)])
    return True


_trava_fd = None

def instancia_unica():
    """Uma Dock so, venha o lancamento de onde vier.

    Anti-bug 2026-12-26 (noite, PC real): a trava antiga era
    ler o pidfile e depois escrever -- dois lancamentos juntos
    (autostart + abrir-computador-retro.sh/Ajustes, HD lento)
    passavam os dois e nasciam duas Docks empilhadas (medido:
    2 de 4 simultaneas). Agora e flock segurado a vida toda,
    igual Ilha/barra/guardião: quem perde sai em silencio, o
    kernel solta se a Dock morrer (kill -9/queda de energia),
    pid velho reusado nao barra ninguem e o pidfile vira so
    informacao. Espera curta porque quem relanca mata a
    antiga e sobe a nova no mesmo instante. No execv
    (Biblioteca/resolucao) o descritor fecha sozinho
    (nao-herdavel) e a nova encarnacao pega a trava de novo --
    por isso o arquivo da trava NAO pode ser apagado antes do
    execv: apagado, outro processo travaria um arquivo novo
    enquanto a Dock velha ainda segura o antigo."""
    global _trava_fd
    if _trava_fd is not None:
        return True
    import fcntl
    try:
        os.makedirs(os.path.dirname(TRAVA), exist_ok=True)
        fd = open(TRAVA, "a+")
    except Exception:
        return True    # sem trava, melhor abrir do que sumir

    def tentar():
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return False
        fd.seek(0)
        fd.truncate()
        fd.write(str(os.getpid()))
        fd.flush()
        return True

    for _ in range(15):
        if tentar():
            _trava_fd = fd
            return True
        time.sleep(0.1)
    # Trava ocupada: quem perde NAO sai mais em silencio
    # (2026-12-26 17:44: processo vivo mas invisivel/travado
    # segurava a trava e todo relancamento -- atualizador,
    # Ajustes, abrir-computador-retro -- morria calado, sem
    # Dock e sem log). Batimento fresco = Dock viva de
    # verdade, sai registrando. Batimento velho/ausente com
    # pidfile velho = Dock travada: mata e toma o lugar.
    dono = None
    try:
        fd.seek(0)
        dono = int(fd.read().strip())
    except Exception:
        pass
    idade = _idade_batimento()
    try:
        idade_trava = time.time() - os.path.getmtime(TRAVA)
    except Exception:
        idade_trava = None
    _log_dock(f"trava ocupada pelo pid {dono}; batimento "
              f"{'nunca gravado' if idade is None else f'{idade:.0f}s atras'}"
              f", pidfile "
              f"{'?' if idade_trava is None else f'{idade_trava:.0f}s'}")
    travada = (idade is not None and idade > 15) or (
        idade is None and idade_trava is not None
        and idade_trava > 15)
    if dono and dono != os.getpid() and travada:
        # so mata se o pid ainda for uma Dock de verdade
        try:
            with open(f"/proc/{dono}/cmdline", "rb") as f:
                cmd = f.read().decode("utf-8", "replace")
        except Exception:
            cmd = ""
        if "dock_vidro.py" in cmd:
            import signal
            for sinal, espera in ((signal.SIGTERM, 3.0),
                                  (signal.SIGKILL, 3.0)):
                _log_dock(f"Dock antiga travada (pid {dono}, "
                          f"sem batimento): mandando "
                          f"{sinal.name} e tomando o lugar")
                try:
                    os.kill(dono, sinal)
                except OSError:
                    break
                limite = time.time() + espera
                while time.time() < limite:
                    if tentar():
                        _trava_fd = fd
                        _log_dock("trava tomada da Dock "
                                  "travada; subindo")
                        return True
                    time.sleep(0.1)
    _log_dock("ja ha uma Dock viva; este lancamento sai")
    fd.close()
    return False


def reserva_baixo(tela_w, tela_h):
    """Quantos px da borda inferior ja estao ocupados (painel
    do Mint, 2026-12-26 16:06 "cade a Dock?").

    A Dock nascia com margem de 18 px da borda, ou seja ATRAS
    do painel do Mint (~40 px, visivel embaixo em todas as
    fotos do PC real), e a zona de hover eram os ultimos
    4 px da tela -- embaixo do painel e, com overscan da TV,
    fora da area que ele ve. Resultado: processo rodando
    ("ja esta aberto") e Dock nunca vista. Agora a Dock
    flutua ACIMA do painel e o hover comeca na borda de cima
    dele. Duas fontes, vale a maior: _NET_WORKAREA (o que o
    xfwm4 reservou pros struts) e uma janela tipo DOCK larga
    encostada embaixo (o proprio xfce4-panel, mesmo se o
    workarea estiver velho). Teto de 90 px: reserva maior e
    outra coisa (app em tela cheia), nao painel."""
    forcada = os.environ.get("COMPUTADOR_RETRO_RESERVA_BAIXO")
    if forcada is not None:
        try:
            return max(0, min(90, int(forcada)))
        except Exception:
            pass
    reserva = 0
    try:
        import ctypes
        x11 = ctypes.CDLL("libX11.so.6")
        VP, UL = ctypes.c_void_p, ctypes.c_ulong
        x11.XOpenDisplay.restype = VP
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XDefaultRootWindow.restype = UL
        x11.XDefaultRootWindow.argtypes = [VP]
        x11.XInternAtom.restype = UL
        x11.XInternAtom.argtypes = [VP, ctypes.c_char_p,
                                    ctypes.c_int]
        x11.XGetAtomName.restype = VP
        x11.XGetAtomName.argtypes = [VP, UL]
        x11.XFree.argtypes = [VP]
        x11.XCloseDisplay.argtypes = [VP]
        x11.XGetWindowProperty.argtypes = [
            VP, UL, UL, ctypes.c_long, ctypes.c_long,
            ctypes.c_int, UL, ctypes.POINTER(UL),
            ctypes.POINTER(ctypes.c_int), ctypes.POINTER(UL),
            ctypes.POINTER(UL), ctypes.POINTER(VP)]
        x11.XQueryTree.argtypes = [
            VP, UL, ctypes.POINTER(UL), ctypes.POINTER(UL),
            ctypes.POINTER(ctypes.POINTER(UL)),
            ctypes.POINTER(ctypes.c_uint)]
        x11.XGetGeometry.argtypes = [
            VP, UL, ctypes.POINTER(UL),
            ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_uint),
            ctypes.POINTER(ctypes.c_uint),
            ctypes.POINTER(ctypes.c_uint),
            ctypes.POINTER(ctypes.c_uint)]
        disp = x11.XOpenDisplay(None)
        if not disp:
            return 0
        # janela que fecha no meio da varredura nao derruba
        tratador = ctypes.CFUNCTYPE(ctypes.c_int, VP, VP)
        x11._tratador_dock = tratador(lambda d, e: 0)
        x11.XSetErrorHandler(x11._tratador_dock)
        raiz = x11.XDefaultRootWindow(disp)

        def prop(janela, nome):
            atomo = x11.XInternAtom(disp, nome.encode(), 0)
            tipo = UL(); formato = ctypes.c_int()
            n = UL(); resto = UL(); dados = VP()
            r = x11.XGetWindowProperty(
                disp, janela, atomo, 0, 64, 0, 0,
                ctypes.byref(tipo), ctypes.byref(formato),
                ctypes.byref(n), ctypes.byref(resto),
                ctypes.byref(dados))
            if r != 0 or not dados.value:
                return None
            try:
                item = (ctypes.sizeof(UL) if formato.value == 32
                        else max(1, formato.value // 8))
                return formato.value, ctypes.string_at(
                    dados.value, n.value * item)
            finally:
                x11.XFree(dados)

        def longs(bruto):
            return [int.from_bytes(bruto[i:i + 8], "little",
                                   signed=True)
                    for i in range(0, len(bruto) - 7, 8)]

        # 1) workarea: x, y, largura, altura utilizaveis
        p = prop(raiz, "_NET_WORKAREA")
        if p and p[0] == 32:
            v = longs(p[1])
            if len(v) >= 4 and v[3] > 0:
                reserva = max(reserva, tela_h - (v[1] + v[3]))
        # 2) janela DOCK larga encostada na borda inferior
        filhos = ctypes.POINTER(UL)()
        n_filhos = ctypes.c_uint()
        pai = UL()
        if x11.XQueryTree(disp, raiz, ctypes.byref(pai),
                          ctypes.byref(pai),
                          ctypes.byref(filhos),
                          ctypes.byref(n_filhos)):
            for i in range(n_filhos.value):
                jan = filhos[i]
                p = prop(jan, "_NET_WM_WINDOW_TYPE")
                if not p or p[0] != 32:
                    continue
                tipos = []
                for atomo in longs(p[1]):
                    if atomo:
                        ptr = x11.XGetAtomName(disp, atomo)
                        if ptr:
                            tipos.append(ctypes.cast(
                                ptr, ctypes.c_char_p).value
                                .decode("utf-8", "replace"))
                            x11.XFree(ptr)
                if "_NET_WM_WINDOW_TYPE_DOCK" not in tipos:
                    continue
                # titulo "Dock" e a nossa (versoes antigas)
                p = prop(jan, "_NET_WM_NAME")
                if p and p[1].split(b"\x00")[0] == b"Dock":
                    continue
                geo = [ctypes.c_int(), ctypes.c_int(),
                       ctypes.c_uint(), ctypes.c_uint(),
                       ctypes.c_uint(), ctypes.c_uint()]
                raiz_ret = UL()
                if not x11.XGetGeometry(
                        disp, jan, ctypes.byref(raiz_ret),
                        *[ctypes.byref(g) for g in geo]):
                    continue
                gx, gy = geo[0].value, geo[1].value
                gw, gh = geo[2].value, geo[3].value
                if gw >= tela_w // 2 and 16 <= gh <= 90 \
                        and gy + gh >= tela_h - 2:
                    reserva = max(reserva, tela_h - gy)
            if filhos:
                x11.XFree(filhos)
        x11.XCloseDisplay(disp)
    except Exception:
        pass
    return max(0, min(90, reserva))


def main():
    if not instancia_unica():
        return
    # Dock desligada herdada religa ANTES de ler o config do
    # nascimento (2026-12-26 19:09, ver migrar_config_dock_
    # herdada): o atualizador ja pode ter migrado no conferir;
    # aqui e a garantia pra quem atualizou sem conferir.
    migracao = migrar_config_dock_herdada()
    import tkinter as tk
    from PIL import Image, ImageTk

    itens = ler_itens()
    n = len(itens)
    # separador antes da Lixeira (ultimo item, igual ao Mac)
    tem_sep = bool(itens) and itens[-1][0].lower().startswith("lixeira")

    r = tk.Tk()
    r.withdraw()
    r.title("Dock")
    # overrideredirect + topmost, igual a Ilha (2026-12-26
    # 16:06, PC real): a Ilha, assim, APARECE nas fotos dele;
    # a Dock era a unica superficie com tipo "dock" e nunca
    # apareceu -- janela tipo dock entra na camada do painel
    # do xfwm4, atras do painel do Mint que ocupa a borda, e
    # lift/topmost nao tira ela de la. Sem tipo dock ela e
    # uma janela comum por cima de tudo, como a Ilha.
    r.overrideredirect(True)
    r.attributes("-topmost", True)
    tela_w, tela_h = r.winfo_screenwidth(), r.winfo_screenheight()
    # Tela menor (1280x720/1366x768 do PC real, ou muitos itens
    # na Dock): escala a Dock INTEIRA na mesma proporcao.
    # Antes so a largura encolhia e os centros eram apertados,
    # mas icone/altura/raio continuavam os de tela grande:
    # icones espremidos um no outro, sombra cortada nas pontas
    # e ampliacao do hover cobrindo os vizinhos (foto
    # 2026-12-26 02:46, 17 itens em 1280x720). Em tela grande
    # a escala e 1 e nada muda do tamanho que ele aprovou.
    largura_original = (PAD_X * 2 + n * ICONE + (n - 1) * ESPACO +
                        (SEP_EXTRA if tem_sep else 0))
    escala = min(1.0, (tela_w - 24) / max(1, largura_original))
    icone_t = max(28, round(ICONE * escala))
    espaco = max(4, round(ESPACO * escala))
    pad_x = max(10, round(PAD_X * escala))
    altura = max(52, round(ALTURA * escala))
    raio_cantos = max(14, round(RAIO_CANTOS * escala))
    margem_baixo = max(8, round(MARGEM_BAIXO * escala))
    sep_extra = max(8, round(SEP_EXTRA * escala))
    largura = (pad_x * 2 + n * icone_t + (n - 1) * espaco +
               (sep_extra if tem_sep else 0))
    # Muitos itens fixados: os minimos acima (icone 28 etc.)
    # podiam deixar a Dock mais larga que a tela, com x0
    # negativo e as pontas fora da area visivel. Encolhe o
    # icone abaixo do minimo ate caber inteira (2026-12-26
    # 17:44, revisao da Dock invisivel: geometria nunca pode
    # nascer fora da tela).
    while largura > tela_w - 16 and icone_t > 18:
        icone_t -= 2
        largura = (pad_x * 2 + n * icone_t + (n - 1) * espaco +
                   (sep_extra if tem_sep else 0))
    x0 = max(0, (tela_w - largura) // 2)
    # flutua ACIMA do painel do Mint (reserva_baixo), nao atras
    # dele; pos muda se o painel aparecer depois do login
    # (autostart da Dock antes do painel mapear) -- o vigia
    # confere e move a Dock pra cima do painel na hora.
    pos = {"reserva": reserva_baixo(tela_w, tela_h)}
    pos["y0"] = max(0, min(tela_h - altura,
                           tela_h - pos["reserva"] - altura
                           - margem_baixo))
    y0 = pos["y0"]
    _cfg_nascimento = ler_config()
    _log_dock(
        f"nasceu tela={tela_w}x{tela_h} "
        f"reserva_baixo={pos['reserva']} "
        f"dock={largura}x{altura}+{x0}+{y0} itens={n} "
        f"[{', '.join(i[0] for i in itens)}] "
        f"config: dock_visivel="
        f"{_cfg_nascimento.get('dock_visivel', '(padrao True)')!r} "
        f"dock_tela_inicial="
        f"{_cfg_nascimento.get('dock_tela_inicial', '(padrao True)')!r} "
        f"biblioteca_apps="
        f"{_cfg_nascimento.get('biblioteca_apps', '(padrao True)')!r}")
    gravar_batimento("nasceu")
    # faixa acima da pilula pro pulo do icone (2026-12-26
    # noite): a janela era so a pilula, entao icone ampliado
    # no hover + pulo cortava reto no topo da Dock (foto:
    # fundinho grudado na borda, 311 px brancos na faixa de
    # cima). A janela ganha a faixa, mas o recorte XShape so
    # abre a coluna do icone que pula; o resto da faixa nao
    # existe pra clique/hover. A faixa e pintada com a foto
    # do fundo capturado, entao nao vira laje sem compositor.
    folga_pulo = max(18, round(30 * escala))
    r.geometry(f"{largura}x{altura + folga_pulo}+{x0}"
               f"+{y0 - folga_pulo}")
    r.configure(bg="#9db4c8", highlightthickness=0)

    tela = tk.Canvas(r, width=largura, height=altura + folga_pulo,
                     bg="#9db4c8", highlightthickness=0, bd=0)
    tela.pack(fill="both", expand=True)

    # centros dos icones (com o respiro do separador)
    centros = []
    cx = pad_x + icone_t / 2
    for i in range(n):
        if tem_sep and i == n - 1:
            cx += sep_extra
        centros.append(cx)
        cx += icone_t + espaco

    def _com_fundinho(img):
        """Fundinho branco igual ao do iPad (2026-12-24) pra icone
        que ainda nao tem (personalizado do Launcher, .desktop
        antigo): squircle branco atras, glifo em 80%. Quem ja foi
        gerado com fundinho (diagonais brancas opacas) passa reto,
        sem encolher duas vezes."""
        from PIL import ImageDraw
        w, h = img.size
        pontos = [(int(w * .10), int(h * .10)),
                   (int(w * .90), int(h * .10)),
                   (int(w * .10), int(h * .90)),
                   (int(w * .90), int(h * .90))]
        if all(img.getpixel(pt)[3] > 240 and
               min(img.getpixel(pt)[:3]) > 245 for pt in pontos):
            return img
        caixa = img.getchannel("A").getbbox()
        # icone original completo (App Store/Bambu, 2026-12-26):
        # ja e squircle pronto ocupando o tile, passa reto sem
        # ganhar a borda branca do fundinho
        if caixa and caixa[2] - caixa[0] >= w * 0.92 and \
                caixa[3] - caixa[1] >= h * 0.92:
            return img
        glifo = img.crop(caixa) if caixa else img
        lado = max(w, h)
        dentro = int(lado * 0.80)
        escala = min(dentro / glifo.width, dentro / glifo.height)
        glifo = glifo.resize(
            (max(1, round(glifo.width * escala)),
             max(1, round(glifo.height * escala))), Image.LANCZOS)
        tile = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        margem = int(lado * 0.02)
        ImageDraw.Draw(tile).rounded_rectangle(
            [margem, margem, lado - margem - 1, lado - margem - 1],
            radius=int(lado * 0.235), fill=(255, 255, 255, 255),
            outline=(205, 212, 224, 255),
            width=max(1, lado // 170))
        tile.alpha_composite(glifo, ((lado - glifo.width) // 2,
                                     (lado - glifo.height) // 2))
        return tile

    icones_img = []
    for _nome, caminho, _cmd in itens:
        try:
            icones_img.append(_com_fundinho(
                Image.open(caminho).convert("RGBA")))
        except Exception:
            icones_img.append(None)
    _cache = {}

    def _icone_reserva(i, tamanho):
        """Icone faltando: fundinho branco com desenho generico
        (cesto pra Lixeira, janelinha pros outros) — nunca a
        inicial do nome, que ele proibiu nos menus (2026-12-25
        polimento; antes caia num circulo com a primeira letra)."""
        from PIL import ImageDraw, ImageFilter
        s = tamanho * 3
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        m = int(s * 0.02)
        d.rounded_rectangle([m, m, s - m - 1, s - m - 1],
                            radius=int(s * 0.235),
                            fill=(255, 255, 255, 255),
                            outline=(205, 212, 224, 255),
                            width=max(1, s // 170))
        cinza = (142, 142, 147, 255)
        w = max(2, int(s * 0.045))
        if itens[i][0].strip().lower().startswith("lixeira"):
            d.line([(s * .34, s * .38), (s * .38, s * .74),
                    (s * .62, s * .74), (s * .66, s * .38)],
                   fill=cinza, width=w, joint="curve")
            d.line([(s * .28, s * .34), (s * .72, s * .34)],
                   fill=cinza, width=w)
            d.line([(s * .44, s * .34), (s * .44, s * .28),
                    (s * .56, s * .28), (s * .56, s * .34)],
                   fill=cinza, width=w, joint="curve")
            for x in (.44, .56):
                d.line([(s * x, s * .46), (s * x, s * .66)],
                       fill=cinza, width=w)
        else:
            d.rounded_rectangle([s * .30, s * .32, s * .70, s * .68],
                                radius=int(s * 0.07),
                                outline=cinza, width=w)
            d.line([(s * .30, s * .44), (s * .70, s * .44)],
                   fill=cinza, width=w)
            d.ellipse([s * .355, s * .365, s * .395, s * .405],
                      fill=cinza)
        return img.resize((tamanho, tamanho), Image.LANCZOS)

    def icone_ph(i, tamanho):
        # tamanho par: menos tamanhos no cache ao passar o mouse
        tamanho = max(2, tamanho // 2 * 2)
        chave = (i, tamanho)
        if chave not in _cache:
            from PIL import ImageDraw, ImageFilter
            img = icones_img[i]
            if img is None:
                img = _icone_reserva(i, tamanho)
            else:
                # proporcao original: icone nao-quadrado nao
                # estica pra quadrado (antes resize forcava)
                escala = min(tamanho / img.width,
                             tamanho / img.height)
                img = img.resize(
                    (max(1, round(img.width * escala)),
                     max(1, round(img.height * escala))),
                    Image.LANCZOS)
            # sombra suave embaixo do icone, dentro da propria
            # imagem (canvas nao tem alpha): levanta o icone do
            # vidro igual ao Mac, sem laje
            folga = 6
            tela_img = Image.new(
                "RGBA", (img.width + folga * 2,
                         img.height + folga * 2), (0, 0, 0, 0))
            sombra = Image.new("RGBA", tela_img.size, (0, 0, 0, 0))
            ImageDraw.Draw(sombra).rounded_rectangle(
                [folga + 2, folga + 4, folga + img.width - 2,
                 folga + img.height + 2],
                radius=int(tamanho * 0.235), fill=(10, 20, 35, 110))
            tela_img.alpha_composite(
                sombra.filter(ImageFilter.GaussianBlur(3)))
            tela_img.alpha_composite(img, (folga, folga))
            _cache[chave] = ImageTk.PhotoImage(tela_img)
        return _cache[chave]

    estado = {"visivel": False, "mouse_x": None, "pulando": None,
              "vidro": None, "assinatura": None, "abertos": set(),
              "assinatura_dock": assinatura_itens(),
              "assinatura_pendente": None,
              # autocura/diagnostico (2026-12-26 17:44)
              "mostrando": 0,        # geracao do mostrar (nunca repete)
              "mostrar_pendente": False,
              "mostrar_pendente_desde": 0.0,
              "captura_quebrada_ate": 0.0,
              "batimento": time.monotonic(),
              "nascimento": time.monotonic(),
              "cfg_dock": None, "tem_app": None,
              "apps_txt": None, "curas": [],
              # deve_visivel/motivo: o que a regra decidiu na
              # ultima olhada (2026-12-26 19:09). A autocura
              # confere contra ISTO, nao contra "visivel":
              # antes, Dock que devia estar na tela mas nunca
              # mapeou (mostrar pendente travado, erro no
              # meio) nao era curada porque a cura so olhava
              # quem ja estava marcada visivel.
              "deve_visivel": False, "motivo_deve": "",
              "aviso_pendente": bool(
                  migracao.get("aviso_pendente")),
              "mouse_perto_log": 0.0, "batimento_arquivo": 0.0}
    try:
        from biblioteca_ajustes import ligada as _bib_ligada
        estado["biblioteca"] = _bib_ligada()
    except Exception:
        estado["biblioteca"] = True
    # config ja no nascimento: o vigia do mouse nao pode
    # ressuscitar Dock desligada antes da primeira olhada
    estado["cfg_dock"] = _cfg_dock_efetivo(_cfg_nascimento)

    def capturar_fundo():
        """(fundo, metodo). Roda numa thread com teto de tempo
        (ver mostrar): ImageGrab sem timeout era suspeito
        numero um da Dock invisivel de 2026-12-26 17:44 --
        captura presa no driver GMA segurava o mostrar()
        antes do deiconify pra sempre, processo vivo, hover
        morto, log sem "mostrou"."""
        # gancho de teste/diagnostico: simula captura travada
        lenta = os.environ.get(
            "COMPUTADOR_RETRO_DOCK_CAPTURA_LENTA_S")
        if lenta:
            try:
                time.sleep(float(lenta))
            except Exception:
                pass
        M = 170
        caixa = (max(0, x0 - M), max(0, pos["y0"] - M),
                 min(tela_w, x0 + largura + M),
                 min(tela_h, pos["y0"] + altura + M))
        fundo = None
        metodo = "aurora-reserva"
        try:
            from PIL import ImageGrab
            fundo = ImageGrab.grab(bbox=caixa).convert("RGB")
            metodo = "ImageGrab"
        except Exception:
            # scrot nao vem no Mint limpo; o xfce4-screenshooter
            # vem. Sem nenhum dos dois (e sem XCB no Pillow), o
            # fundo-reserva aurora HQ entra abaixo. O scrot
            # captura SO a faixa da Dock (-a): antes era a tela
            # inteira em PNG no HD lento a cada subida da Dock,
            # pra recortar a faixa depois (2026-12-26 noite).
            regiao = "%d,%d,%d,%d" % (
                caixa[0], caixa[1],
                caixa[2] - caixa[0], caixa[3] - caixa[1])
            for cmd, recortar in (
                    (["scrot", "-z", "-a", regiao, "-o"], False),
                    (["xfce4-screenshooter", "-f", "-s"], True)):
                try:
                    import tempfile
                    with tempfile.NamedTemporaryFile(
                            suffix=".png") as tmp:
                        subprocess.run(cmd + [tmp.name],
                                       check=True, timeout=4)
                        fundo = Image.open(tmp.name).convert("RGB")
                        if recortar:
                            fundo = fundo.crop(caixa)
                    metodo = cmd[0]
                    break
                except Exception:
                    fundo = None
        if fundo is None:
            # reserva sem captura: aurora HQ cobrindo a tela
            # (cover + LANCZOS). Antes: 630x360 esticada sem
            # filtro (NEAREST) = vidro pixelado tipo 144p.
            # Decodifica/redimensiona uma vez so e guarda: a
            # reserva e sempre a mesma aurora, e refazer isso
            # a cada subida custava 187 ms medidos aqui.
            if estado.get("aurora_reserva") is None:
                from configuracoes import aurora_hq
                img = Image.open(aurora_hq()).convert("RGB")
                esc = max(tela_w / img.width,
                          tela_h / img.height)
                img = img.resize((round(img.width * esc),
                                  round(img.height * esc)),
                                 Image.LANCZOS)
                x = (img.width - tela_w) // 2
                y = (img.height - tela_h) // 2
                estado["aurora_reserva"] = img.crop(
                    (x, y, x + tela_w, y + tela_h))
            fundo = estado["aurora_reserva"].crop(caixa)
        # completa as margens que faltarem (borda da tela) espelhando
        esperado = (largura + 2 * M, altura + 2 * M)
        if fundo.size != esperado:
            from PIL import ImageOps
            falta_x = esperado[0] - fundo.width
            falta_y = esperado[1] - fundo.height
            esq = M - (x0 - caixa[0])
            topo = M - (pos["y0"] - caixa[1])
            fundo = ImageOps.expand(
                fundo, border=(esq, topo, falta_x - esq,
                               falta_y - topo))
            # expand preenche com preto; espelha de verdade:
            arr = fundo
            if esq > 0:
                arr.paste(fundo.crop((esq, 0, 2 * esq, fundo.height))
                          .transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
            if falta_x - esq > 0:
                d = falta_x - esq
                arr.paste(fundo.crop((fundo.width - 2 * d, 0,
                                      fundo.width - d, fundo.height))
                          .transpose(Image.FLIP_LEFT_RIGHT),
                          (fundo.width - d, 0))
            if topo > 0:
                arr.paste(fundo.crop((0, topo, fundo.width, 2 * topo))
                          .transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
            if falta_y - topo > 0:
                d = falta_y - topo
                arr.paste(fundo.crop((0, fundo.height - 2 * d,
                                      fundo.width,
                                      fundo.height - d))
                          .transpose(Image.FLIP_TOP_BOTTOM),
                          (0, fundo.height - d))
            fundo = arr
        return fundo, metodo

    def desenhar():
        tela.delete("all")
        # faixa do pulo pintada com o fundo real capturado
        # (recortada fora pelo XShape, menos a coluna do icone
        # pulando): sem isso a faixa viraria retangulo solido
        if estado.get("fundo_topo") is not None:
            tela.create_image(0, 0, image=estado["fundo_topo"],
                              anchor="nw")
        if estado["vidro"] is not None:
            tela.create_image(0, folga_pulo, image=estado["vidro"],
                              anchor="nw")
        if tem_sep and n >= 2:
            # separador na altura dos icones, pontas redondas,
            # claro com fio escuro atras (antes: duas linhas
            # duras de ponta a ponta, mais altas que os icones)
            sx = (centros[-2] + centros[-1]) / 2
            tela.create_line(sx, folga_pulo + round(27 * escala), sx,
                             folga_pulo + altura - round(27 * escala),
                             fill="#54687c", width=2,
                             capstyle="round")
            tela.create_line(sx - 1, folga_pulo + round(26 * escala),
                             sx - 1,
                             folga_pulo + altura - round(28 * escala),
                             fill="#e8f1f9", width=2,
                             capstyle="round")
        mx = estado["mouse_x"]
        for i in range(n):
            tamanho = icone_t
            if mx is not None:
                d = (mx - centros[i]) / (98.0 * escala)
                # teto 90: com 0.42 o icone ia a 97 ancorado na
                # base e o topo cortava reto na borda da Dock
                # (foto 2026-12-25); 0.32 amplia igual sem cortar
                tamanho = int(icone_t * (1 + 0.32 * math.exp(-d * d)))
            pulo = 0
            if estado["pulando"] is not None and \
                    estado["pulando"][0] == i:
                fase = (time.time() - estado["pulando"][1]) / 0.55
                if fase >= 1:
                    estado["pulando"] = None
                else:
                    pulo = int(25 * escala *
                               abs(math.sin(fase * math.pi * 2)) *
                               (1 - fase))
            ph = icone_ph(i, tamanho)
            # centro vertical fixo no meio da Dock (respiro 21 em
            # cima e embaixo no tamanho normal; antes 23/19) e a
            # ampliacao cresce pros dois lados sem sair da pilula
            tela.create_image(centros[i],
                              folga_pulo + altura / 2 - pulo,
                              image=ph, anchor="center")
            if i in estado["abertos"]:
                # pontinho de app aberto embaixo do icone, igual
                # ao Mac (2026-12-26): antes a Calculadora aberta
                # na foto nao tinha sinal nenhum na Dock. Branco
                # com fio escuro atras pra ler sobre vidro claro
                # e escuro; nao amplia nem pula junto do icone
                dy = folga_pulo + altura - max(6, round(9 * escala))
                tela.create_oval(centros[i] - 4, dy - 4,
                                 centros[i] + 4, dy + 4,
                                 fill="#3a4a5c", outline="")
                tela.create_oval(centros[i] - 3, dy - 4,
                                 centros[i] + 3, dy + 2,
                                 fill="#ffffff", outline="")

    # rotulo com o nome, pilulazinha de vidro acima do icone
    rotulo = tk.Toplevel(r)
    rotulo.withdraw()
    rotulo.overrideredirect(True)
    rotulo.attributes("-topmost", True)
    rotulo.configure(bg="#2c3644", highlightthickness=0)
    rot_canvas = tk.Canvas(rotulo, bg="#2c3644", highlightthickness=0,
                           bd=0)
    rot_canvas.pack(fill="both", expand=True)

    _rotulo_cache = {}

    def _fundo_rotulo(w, h):
        """Pilula de vidro fosco escuro do rotulo, PIL 3x com
        cache (antes: retangulo solido quadrado com um risquinho
        claro solto no topo, foto 2026-12-25). Liquid Glass so
        neste controle, sem voltar pro sistema todo."""
        if (w, h) not in _rotulo_cache:
            from PIL import ImageDraw
            s = 3
            img = Image.new("RGB", (w * s, h * s), (44, 54, 68))
            d = ImageDraw.Draw(img)
            for y in range(h * s):
                t = y / max(1, h * s - 1)
                d.line([(0, y), (w * s, y)], fill=(
                    int(66 - 22 * t), int(78 - 24 * t),
                    int(94 - 26 * t)))
            d.rounded_rectangle(
                [s, s, w * s - s - 1, h * s - s - 1],
                radius=12 * s, outline=(150, 165, 182), width=s)
            _rotulo_cache[(w, h)] = ImageTk.PhotoImage(
                img.resize((w, h), Image.LANCZOS))
        return _rotulo_cache[(w, h)]

    def mostrar_rotulo(i):
        if estado.get("rotulo_i") == i:
            return  # ja esta esse: nao redesenha a cada pixel
        estado["rotulo_i"] = i
        nome = itens[i][0]
        from tkinter import font as tkfont
        f = tkfont.Font(root=r, family="Noto Sans", size=15)
        w = f.measure(nome) + 28  # respiro igual dos dois lados
        h = 36
        rx = int(x0 + centros[i] - w / 2)
        rx = max(8, min(rx, tela_w - w - 8))
        ry = pos["y0"] - h - 12
        rotulo.geometry(f"{w}x{h}+{rx}+{ry}")
        rot_canvas.configure(width=w, height=h)
        rot_canvas.delete("all")
        rot_canvas.create_image(0, 0, image=_fundo_rotulo(w, h),
                                anchor="nw")
        rot_canvas.create_text(w / 2, h / 2, text=nome,
                               font=("Noto Sans", 15), fill="#ffffff")
        # recorte ainda escondida (depois de mapear nao pegava e
        # o canto ficava quadrado por fora da pilula, mesma licao
        # das janelas) e de novo apos mostrar, por seguranca
        forma_arredondada(rotulo, w, h, 12)
        rotulo.deiconify()
        rotulo.lift()
        forma_arredondada(rotulo, w, h, 12)

    def esconder_rotulo():
        estado["rotulo_i"] = None
        rotulo.withdraw()

    # Aviso do religamento herdado (2026-12-26 19:09): pilula
    # de vidro fosco sobre a Dock por 9 s, clique dispensa.
    # Religando em silencio seria trocar um misterio por
    # outro; o aviso diz o que aconteceu e onde desligar de
    # verdade (ai e escolha e a migracao nunca mais mexe).
    aviso = tk.Toplevel(r)
    aviso.withdraw()
    aviso.overrideredirect(True)
    aviso.attributes("-topmost", True)
    aviso.configure(bg="#2c3644", highlightthickness=0)
    aviso_canvas = tk.Canvas(aviso, bg="#2c3644",
                             highlightthickness=0, bd=0)
    aviso_canvas.pack(fill="both", expand=True)

    def mostrar_aviso_dock():
        if not estado.get("aviso_pendente"):
            return
        estado["aviso_pendente"] = False
        consumir_aviso_dock()
        try:
            from PIL import ImageDraw, ImageFont
            w = min(660, tela_w - 32)
            fonte = None
            for caminho_fonte in (
                    "/usr/share/fonts/truetype/noto/"
                    "NotoSans-Regular.ttf",
                    "/usr/share/fonts/truetype/dejavu/"
                    "DejaVuSans.ttf"):
                try:
                    fonte = ImageFont.truetype(caminho_fonte, 15)
                    break
                except Exception:
                    pass
            if fonte is None:
                fonte = ImageFont.load_default()
            # quebra o texto na largura da pilula (2-3 linhas)
            linhas, linha = [], ""
            for palavra in AVISO_DOCK_RELIGADA.split():
                teste = (linha + " " + palavra).strip()
                if linha and fonte.getlength(teste) > w - 44:
                    linhas.append(linha)
                    linha = palavra
                else:
                    linha = teste
            if linha:
                linhas.append(linha)
            h = 24 + 21 * len(linhas)
            s = 3
            img = Image.new("RGB", (w * s, h * s), (44, 54, 68))
            d = ImageDraw.Draw(img)
            for y in range(h * s):
                t = y / max(1, h * s - 1)
                d.line([(0, y), (w * s, y)], fill=(
                    int(66 - 22 * t), int(78 - 24 * t),
                    int(94 - 26 * t)))
            d.rounded_rectangle(
                [s, s, w * s - s - 1, h * s - s - 1],
                radius=16 * s, outline=(150, 165, 182), width=s)
            fonte_grande = fonte
            try:
                fonte_grande = ImageFont.truetype(
                    fonte.path, 15 * s)
            except Exception:
                pass
            for i, texto_linha in enumerate(linhas):
                d.text(((w * s - fonte_grande.getlength(
                            texto_linha)) / 2,
                        (13 + 21 * i) * s),
                       texto_linha, font=fonte_grande,
                       fill=(255, 255, 255))
            estado["aviso_img"] = ImageTk.PhotoImage(
                img.resize((w, h), Image.LANCZOS))
            ax = max(8, (tela_w - w) // 2)
            ay = max(8, pos["y0"] - h - 14)
            aviso.geometry(f"{w}x{h}+{ax}+{ay}")
            aviso_canvas.configure(width=w, height=h)
            aviso_canvas.delete("all")
            aviso_canvas.create_image(
                0, 0, image=estado["aviso_img"], anchor="nw")
            forma_arredondada(aviso, w, h, 16)
            aviso.deiconify()
            aviso.lift()
            forma_arredondada(aviso, w, h, 16)
            _log_dock("aviso mostrado sobre a Dock: "
                      + AVISO_DOCK_RELIGADA)
            aviso.after(9000, aviso.withdraw)
        except Exception as e:
            _log_dock(f"aviso do religamento nao desenhou: "
                      f"{e!r} (texto: {AVISO_DOCK_RELIGADA})")

    aviso_canvas.bind("<Button-1>",
                      lambda _e: aviso.withdraw())

    def _pular(i):
        # abre a coluna da faixa acima do icone antes de pular;
        # animar_pulo fecha a coluna no fim do pulo. O rotulo
        # fica: o topo do icone no pulo mais alto para ~7 px
        # abaixo dele (medido), e esconder o rotulo deixava a
        # fatia de baixo dele sem repintar onde a janela da
        # Dock sobrepoe (XShape sem compositor, foto 14:31)
        estado["pulando"] = (i, time.time())
        estado["coluna_pulo"] = i
        meia = round(56 * escala)
        forma_arredondada(r, largura, altura, raio_cantos,
                          folga_pulo,
                          (centros[i] - meia, centros[i] + meia))
        desenhar()
        if not estado.get("pulo_id"):
            estado["pulo_id"] = r.after(40, animar_pulo)

    def _mapear(motivo, detalhe=""):
        """Mapeia a Dock de verdade e registra geometria real
        lida de volta do X (nao a pretendida): log que diz
        "mostrou" com a janela fora da tela/desmapeada nao
        serve de diagnostico."""
        estado["coluna_pulo"] = None
        estado["visivel"] = True
        try:
            # geometria reaplicada a cada aparicao: geometry()
            # com a janela mapeada nao moveu a Dock quando o
            # painel apareceu depois (medido no Xvfb: log dizia
            # y0 novo, janela seguia na posicao antiga atras do
            # painel). Antes de mapear, pega sempre.
            r.geometry(f"{largura}x{altura + folga_pulo}+{x0}"
                       f"+{pos['y0'] - folga_pulo}")
            r.update_idletasks()
            r.deiconify()
            # por cima de janela maximizada (16:55): topmost
            # reafirmado a cada aparicao, nao so no nascimento
            r.attributes("-topmost", True)
            r.lift()
            r.update_idletasks()
        except Exception as e:
            _log_dock(f"mapear falhou ({motivo}): {e!r}")
        try:
            desenhar()
        except Exception as e:
            _log_dock(f"desenhar falhou: {e!r}")
        forma = forma_arredondada(r, largura, altura,
                                  raio_cantos, folga_pulo)
        try:
            real = (f"{r.winfo_width()}x{r.winfo_height()}"
                    f"+{r.winfo_x()}+{r.winfo_y()} "
                    f"viewable={bool(r.winfo_viewable())}")
        except Exception:
            real = "?"
        _log_dock(f"mostrou ({motivo}) tela={tela_w}x{tela_h} "
                  f"dock={largura}x{altura}+{x0}+{pos['y0']} "
                  f"reserva={pos['reserva']} real={real} "
                  f"forma={'ok' if forma else 'FALHOU'} "
                  f"{detalhe}".rstrip())
        gravar_batimento("visivel: " + motivo)
        if estado.get("aviso_pendente"):
            r.after(400, mostrar_aviso_dock)

    def mostrar(motivo="vigia"):
        """Captura+vidro numa thread com TETO de 3 s
        (2026-12-26 17:44, Dock invisivel no PC real): antes
        capturar_fundo() rodava no mainloop ANTES do
        deiconify e sem timeout -- ImageGrab preso no GMA
        (ou screenshooter lento no HD morrendo) segurava a
        Dock withdrawn pra sempre, processo vivo, hover
        morto. Agora: capturou a tempo, vidro novo; estourou
        o teto, a Dock mapeia mesmo assim com o vidro
        anterior (ou fundo solido + icones, visivel) e a
        captura fica marcada quebrada por 5 min pra nao
        repetir o travamento a cada hover."""
        if estado["visivel"] or estado["mostrar_pendente"]:
            return
        estado["mostrando"] += 1
        geracao = estado["mostrando"]
        if time.monotonic() < estado["captura_quebrada_ate"]:
            _mapear(motivo, "sem capturar (captura quebrada "
                            "ha pouco, vidro anterior/solido)")
            return
        estado["mostrar_pendente"] = True
        estado["mostrar_pendente_desde"] = time.monotonic()
        resultado = {}

        def trabalhar():
            t0 = time.monotonic()
            try:
                fundo, metodo = capturar_fundo()
                vidro = gerar_vidro(fundo, largura, altura,
                                    raio_cantos)
                topo = fundo.crop((170, 170 - folga_pulo,
                                   170 + largura, 170))
                resultado.update(vidro=vidro, topo=topo,
                                 metodo=metodo,
                                 dur=time.monotonic() - t0)
            except Exception as e:
                resultado.update(erro=repr(e),
                                 dur=time.monotonic() - t0)

        import threading
        fio = threading.Thread(target=trabalhar, daemon=True,
                               name="dock-captura")
        fio.start()
        limite = time.monotonic() + 3.0

        def conferir():
            # Erro aqui dentro NUNCA pode deixar mostrar_
            # pendente ligado pra sempre (2026-12-26 19:09):
            # pendente travado fazia todo mostrar() seguinte
            # voltar em silencio, Dock invisivel com processo
            # vivo e hover morto, e a autocura antiga nem
            # olhava (so curava quem ja estava "visivel").
            # Qualquer erro: limpa o pendente e mapeia com o
            # vidro anterior/solido.
            try:
                if estado["mostrando"] != geracao:
                    return  # escondeu/renasceu: descarta
                if fio.is_alive():
                    if time.monotonic() < limite:
                        r.after(60, conferir)
                        return
                    # teto estourado: mapeia SEM o vidro novo
                    estado["mostrar_pendente"] = False
                    estado["captura_quebrada_ate"] = \
                        time.monotonic() + 300
                    _log_dock("captura do fundo nao respondeu "
                              "em 3s (ImageGrab/screenshooter "
                              "travado?); mapeando com vidro "
                              "anterior/solido e sem capturar "
                              "por 5 min")
                    _mapear(motivo,
                            "captura estourou o teto de 3s")
                    return
                estado["mostrar_pendente"] = False
                if "vidro" in resultado:
                    estado["vidro"] = ImageTk.PhotoImage(
                        resultado["vidro"])
                    estado["fundo_topo"] = ImageTk.PhotoImage(
                        resultado["topo"])
                    detalhe = (f"vidro novo via "
                               f"{resultado['metodo']} em "
                               f"{resultado['dur']:.2f}s")
                else:
                    detalhe = (f"vidro falhou "
                               f"({resultado.get('erro')}), "
                               f"anterior/solido")
                _mapear(motivo, detalhe)
            except Exception as e:
                estado["mostrar_pendente"] = False
                _log_dock(f"conferir captura falhou: {e!r}; "
                          f"mapeando com vidro anterior/solido")
                try:
                    _mapear(motivo, "erro ao conferir captura")
                except Exception:
                    pass

        r.after(30, conferir)

    def esconder(motivo="vigia"):
        # cancela mostrar pendente: captura que chegar depois
        # nao ressuscita a Dock que devia estar escondida
        estado["mostrando"] += 1
        estado["mostrar_pendente"] = False
        if not estado["visivel"]:
            # registra o motivo uma vez por motivo: Dock que
            # nunca apareceu (config desligada, app na frente
            # desde o login) tambem deixa prova no log
            if estado.get("motivo_escondida") != motivo:
                estado["motivo_escondida"] = motivo
                _log_dock(f"segue escondida ({motivo})")
            return
        estado["motivo_escondida"] = None
        estado["visivel"] = False
        try:
            esconder_rotulo()
        except Exception:
            pass
        estado["mouse_x"] = None
        estado["coluna_pulo"] = None
        try:
            r.withdraw()
        except Exception:
            pass
        _log_dock(f"escondeu ({motivo})")
        gravar_batimento("escondida: " + motivo)

    def ao_mover(e):
        # quantiza em 4 px: redesenhar a Dock inteira a cada
        # pixel do mouse pesava no Core 2 Duo/UTM SE sem mudar
        # nada visivel (tamanhos ja sao pares)
        qx = round(e.x / 4) * 4
        if qx != estado["mouse_x"]:
            estado["mouse_x"] = qx
            desenhar()
        perto = min(range(n), key=lambda i: abs(centros[i] - e.x))
        if abs(centros[perto] - e.x) <= icone_t * 0.72:
            mostrar_rotulo(perto)
        else:
            esconder_rotulo()

    def ao_sair(_e):
        estado["mouse_x"] = None
        esconder_rotulo()
        desenhar()

    def ao_clicar(e):
        if e.y < folga_pulo:
            return  # faixa do pulo nao e botao
        perto = min(range(n), key=lambda i: abs(centros[i] - e.x))
        if abs(centros[perto] - e.x) > icone_t * 0.78:
            return
        _pular(perto)
        subprocess.Popen(itens[perto][2], shell=True,
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,
                         start_new_session=True)

    def ao_clicar_direito(e):
        # Menu do icone igual ao Mac (2026-12-26 noite): antes o
        # botao direito nao fazia nada — fixar funcionava, mas
        # desfixar era impossivel e a Dock so crescia. Abrir +
        # Remover da Dock (Lixeira nao sai); remover grava na
        # hora e o vigia de assinatura renasce a Dock sem o item.
        if e.y < folga_pulo:
            return  # faixa do pulo nao e botao
        perto = min(range(n), key=lambda i: abs(centros[i] - e.x))
        if abs(centros[perto] - e.x) > icone_t * 0.78:
            return
        esconder_rotulo()
        nome_i, _icone_i, cmd_i = itens[perto]
        eh_lixeira = nome_i.strip().lower().startswith("lixeira")

        def _abrir(i=perto):
            _pular(i)
            subprocess.Popen(itens[i][2], shell=True,
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,
                             start_new_session=True)

        def _remover(nome_i=nome_i, cmd_i=cmd_i):
            remover_da_dock(nome_i, cmd_i, itens_atuais=itens)

        try:
            from macbook import MenuVidro
            menu = MenuVidro(r, bg="#fbfbfd")
            menu.add_command(label="Abrir", command=_abrir)
            menu.add_separator()
            menu.add_command(
                label="Remover da Dock", command=_remover,
                state="disabled" if eh_lixeira else "normal")
            larg_m, alt_m = menu._medir()
            mx = int(x0 + centros[perto] - larg_m / 2)
            my = int(pos["y0"] - alt_m - 12)
            menu.tk_popup(mx, my)
            estado["menu_dock"] = menu
        except Exception:
            pass
        return "break"

    tela.bind("<Motion>", ao_mover)
    tela.bind("<Leave>", ao_sair)
    tela.bind("<Button-1>", ao_clicar)
    tela.bind("<Button-3>", ao_clicar_direito)

    def animar_pulo():
        # So agenda enquanto o icone pula (2026-12-24, medido):
        # antes acordava 25x/s pra sempre conferindo um None,
        # ~0,8% de um nucleo parado nesta maquina rapida. O
        # clique liga de novo; quando o pulo acaba, para.
        estado["pulo_id"] = None
        if estado["pulando"] is not None:
            desenhar()
            if estado["pulando"] is not None:
                estado["pulo_id"] = r.after(40, animar_pulo)
        if estado["pulando"] is None and \
                estado.get("coluna_pulo") is not None:
            # pulo acabou: fecha a coluna da faixa, volta a ser
            # so a pilula (clique atravessa a faixa de novo)
            estado["coluna_pulo"] = None
            forma_arredondada(r, largura, altura, raio_cantos,
                              folga_pulo)
            desenhar()

    def _indices_abertos(apps):
        """Quais itens da Dock tem janela aberta (pontinho).
        Casamento conservador, pra nao acender pontinho errado:
        nome do item igual/comecando o titulo da janela, ou a
        chave do icone igual a classe da janela (Firefox etc.)."""
        import unicodedata

        def norm(s):
            s = unicodedata.normalize("NFKD", (s or "").lower())
            return "".join(c for c in s
                           if not unicodedata.combining(c)).strip()

        # o mesmo app com dois nomes: na Dock "Configuracoes"
        # (Name do .desktop), na janela "Ajustes" -- sem o
        # apelido o pontinho dos Ajustes nunca acendia
        # (2026-12-26 noite, foto: Calculadora com pontinho,
        # Ajustes aberto sem). A classe dos apps do Retro vem
        # "liquid-<chave>" (liquid-ajustes, liquid-calculadora),
        # entao o prefixo sai antes de comparar com a chave do
        # icone; app de fora (firefox) continua casando direto.
        apelidos = {"ajustes": "configuracoes",
                    "configuracoes": "ajustes"}
        abertos = set()
        for janela in apps or []:
            titulo = norm(janela.get("titulo"))
            classe = norm(janela.get("classe"))
            if classe.startswith("liquid-"):
                classe = classe[len("liquid-"):]
            for i, (nome, icone, _cmd) in enumerate(itens):
                chave = norm(os.path.basename(icone or "")
                             .rsplit(".", 1)[0])
                nomes = {norm(nome), apelidos.get(norm(nome), "")}
                if (titulo and any(
                        titulo == nm or
                        titulo.startswith(nm + " ")
                        for nm in nomes if nm)) \
                        or (chave and classe == chave):
                    abertos.add(i)
        return abertos

    def _menu_aberto():
        # Menu do botao direito aberto segura a Dock (2026-12-26
        # noite): o menu nasce ACIMA da Dock, entao subir o mouse
        # pra ele disparava o <Leave>, mouse_x limpava e os
        # vigias escondiam a Dock embaixo do menu -- menu
        # flutuando orfao sobre o app (foto: 0 px da Dock com o
        # menu aberto). Igual ao Mac: menu aberto, Dock fica;
        # fechou o menu, volta a regra normal na hora.
        menu = estado.get("menu_dock")
        return menu is not None and \
            getattr(menu, "_janela", None) is not None

    def _mouse_embaixo(my):
        """Mouse na borda de baixo MESMO com painel do Mint
        (2026-12-26 16:06): a zona comeca 6 px acima do topo
        do painel (ou nos ultimos 4 px sem painel), nao nos
        ultimos 4 px da tela, que ficam embaixo do painel e
        fora da area visivel com overscan da TV."""
        # faixa minima de 32 px (2026-12-26 19:09: 24 px
        # desde 17:44 e mesmo assim, no video, mouse embaixo
        # com app na frente nao levantou a Dock; antes eram
        # 14 px). Com overscan da TV a borda VISIVEL fica
        # dezenas de px acima da borda real, e quem encosta
        # o mouse no que ve pode parar fora da faixa. Na
        # Tela de Inicio a Dock nem depende mais do hover
        # (fica visivel, ver vigiar); a faixa so decide com
        # app na frente, e 32 px continua sendo encostar
        # embaixo, nao passar perto. O log registra o y
        # alcancado quando o mouse chega perto sem subir.
        return my >= tela_h - _zona_hover()

    def _zona_hover():
        return max(32, pos["reserva"] + 10)

    def _sobre_dock(mx, my):
        """Mouse sobre a Dock ou no caminho dela pro painel:
        a faixa entre a pilula e o painel nao pode derrubar a
        Dock no meio do caminho (Leave limpava mouse_x e ela
        piscava ao descer pro painel)."""
        return estado["mouse_x"] is not None \
            or _menu_aberto() \
            or (x0 - 12 <= mx <= x0 + largura + 12
                and my >= pos["y0"] - folga_pulo - 8)

    def _conferir_painel():
        """Painel do Mint mapeou depois da Dock (autostart) ou
        mudou de altura: sobe a Dock pra cima dele na hora,
        recapturando o fundo, em vez de ficar atras dele ate
        o proximo login."""
        reserva = reserva_baixo(tela_w, tela_h)
        if abs(reserva - pos["reserva"]) < 4:
            return
        pos["reserva"] = reserva
        pos["y0"] = max(0, min(tela_h - altura,
                           tela_h - reserva - altura
                           - margem_baixo))
        r.geometry(f"{largura}x{altura + folga_pulo}+{x0}"
                   f"+{pos['y0'] - folga_pulo}")
        _log_dock(f"painel mudou: reserva={reserva} "
                  f"y0={pos['y0']}")
        if estado["visivel"]:
            estado["visivel"] = False
            try:
                r.withdraw()
            except Exception:
                pass
            mostrar("painel mudou de altura")

    def _versao_sistema():
        try:
            with open(os.path.join(PROJ, "version.json"),
                      encoding="utf-8") as f:
                return json.load(f).get("versao")
        except Exception:
            return None

    estado["versao_nascimento"] = _versao_sistema()

    def vigiar():
        """Aberta na tela inicial; com app aberto esconde e volta
        com o mouse bem embaixo. Respeita os Ajustes. Cada
        decisao vai pro dock.log COM o motivo (config, janela
        que causou, mouse), e a autocura confere a janela de
        verdade no X: devia estar visivel e nao esta, remapeia/
        reposiciona/recorta; repetiu, renasce (2026-12-26
        17:44, Dock invisivel no PC real)."""
        try:
            estado["batimento"] = time.monotonic()
            # gancho de teste: simula mainloop travado uma vez
            trava = os.environ.get(
                "COMPUTADOR_RETRO_DOCK_TRAVA_VIGIA_S")
            if trava:
                os.environ.pop(
                    "COMPUTADOR_RETRO_DOCK_TRAVA_VIGIA_S", None)
                _log_dock(f"teste: travando o vigia por "
                          f"{trava}s (watchdog deve renascer)")
                time.sleep(float(trava))
            if time.monotonic() - estado["batimento_arquivo"] > 4:  # escrita em disco: 4 s basta (trava so cai com >15 s)
                estado["batimento_arquivo"] = time.monotonic()
                gravar_batimento(
                    "visivel" if estado["visivel"] else "escondida")
            # Atualizou com a Dock aberta (2026-12-26 16:55, PC
            # real): o processo velho seguia rodando o codigo
            # velho pra sempre e a correcao nunca entrava sem
            # reiniciar o PC. Versao mudou no disco, renasce.
            estado["ciclos"] = estado.get("ciclos", 0) + 1
            versao_agora = (_versao_sistema()
                            if estado["ciclos"] % 10 == 0 else None)
            if versao_agora and estado.get("versao_nascimento") \
                    and versao_agora != estado["versao_nascimento"]:
                _renascer(f"versao mudou "
                          f"{estado['versao_nascimento']} -> "
                          f"{versao_agora}")
            cfg = ler_config()
            dock_visivel, dock_inicial = _cfg_dock_efetivo(cfg)
            # config mudou: registra o que foi lido, pra
            # "Dock sumiu" nunca mais ser misterio -- se
            # dock_visivel estiver false no config.json
            # herdado, e ISSO que esconde, hover incluido.
            if estado["cfg_dock"] != (dock_visivel, dock_inicial):
                if estado["cfg_dock"] is not None:
                    _log_dock(
                        f"config mudou: dock_visivel="
                        f"{cfg.get('dock_visivel', '(padrao True)')!r} "
                        f"dock_tela_inicial="
                        f"{cfg.get('dock_tela_inicial', '(padrao True)')!r}")
                estado["cfg_dock"] = (dock_visivel, dock_inicial)
            # interruptor da Biblioteca mudou: reinicia a Dock pra
            # o icone sair/voltar na hora (a lista de itens e
            # montada uma vez, na abertura). A trava de instancia
            # unica ja e nossa, entao o processo novo assume.
            if _cfg_bool(cfg, "biblioteca_apps", True) != \
                    estado.get("biblioteca", True):
                _renascer("interruptor da Biblioteca mudou")
            # Item fixado/removido com a Dock aberta aparece na
            # hora (antes: nem no proximo login, ver
            # registrar_na_dock). Espera a assinatura estabilizar
            # um ciclo pra nao reiniciar no meio da escrita de
            # quem esta fixando/aplicando o visual.
            # assinatura (listdir+stat de cada item) a cada
            # ~2,8 s: fixar/remover aparece igual, sem varrer
            # a pasta a cada 700 ms pra sempre
            assinatura = (assinatura_itens()
                          if estado["ciclos"] % 4 == 0
                          else estado.get("assinatura_dock"))
            if assinatura != estado.get("assinatura_dock"):
                if assinatura == estado.get("assinatura_pendente"):
                    _renascer("itens da Dock mudaram "
                              "(fixado/removido)")
                estado["assinatura_pendente"] = assinatura
            else:
                estado["assinatura_pendente"] = None
            def _decidir(deve, motivo):
                # A regra da Dock (2026-12-26 19:09): VISIVEL
                # sempre na Tela de Inicio, sem depender de
                # hover; escondida so com app na frente (ou
                # desligada conscientemente nos Ajustes);
                # mouse embaixo levanta por cima do app. A
                # decisao fica registrada pra autocura
                # conferir a janela de verdade contra ela.
                estado["deve_visivel"] = deve
                estado["motivo_deve"] = motivo
                if deve:
                    mostrar(motivo)
                else:
                    esconder(motivo)

            if not dock_visivel:
                _decidir(False,
                         "dock_visivel=false nos Ajustes "
                         "(Mostrar Dock desligado; nem o mouse "
                         "embaixo mostra)")
            else:
                if estado["ciclos"] % 6 == 0:
                    _conferir_painel()
                try:
                    mx, my = r.winfo_pointerxy()
                except Exception:
                    mx, my = -1, -1
                mouse_embaixo = _mouse_embaixo(my)
                sobre_dock = _sobre_dock(mx, my)
                try:
                    from dock_vigia import janelas_de_app
                    apps = janelas_de_app()
                except Exception as e:
                    apps = []
                    _log_dock(f"janelas_de_app falhou: {e!r} "
                              f"(tratando como tela inicial)")
                # Janela da CAMADA nao e app aberto
                # (2026-12-26 19:09, investigacao da Dock
                # invisivel): janela-raiz auxiliar do Tk
                # ("tk"), Tela de Inicio, barra de menus,
                # Ilha, Spotlight, lateral das Areas, sombra,
                # menu de botao direito ("!menu..."), tela de
                # bloqueio e setup contando como "app na
                # frente" escondiam a Dock da Tela de Inicio
                # pra sempre. O dock_vigia ja filtra a
                # maioria por titulo/tipo/classe; aqui e a
                # segunda camada, sem acento e por prefixo,
                # pra titulo que muda de grafia entre versoes
                # nao voltar a contar. O que foi ignorado vai
                # pro log quando muda: prova, nao chute.
                def _sem_acento(s):
                    import unicodedata
                    return "".join(
                        c for c in unicodedata.normalize(
                            "NFKD", (s or "").strip().lower())
                        if not unicodedata.combining(c))

                camada_titulos = {
                    "", "tk", "dock", "plank", "xfce4-panel",
                    "tela de inicio", "barra de menus",
                    "ilha dinamica", "spotlight",
                    "areas de trabalho", "sombra da janela",
                    "configuracao inicial", "configurar muse",
                    "ias na nuvem do muse",
                    "instalando o computador retro",
                    # "Computador Retro" (tela de bloqueio)
                    # NAO entra: bloqueado, a Dock tem que
                    # sumir, nao ficar clicavel por cima
                    "area de trabalho",
                    "desktop", "biblioteca de aplicativos",
                }
                camada_classes = {
                    "plank", "xfce4-panel", "xfdesktop",
                    "xfce4-notifyd", "xfwm4", "gala", "mutter",
                    "conky", "tint2", "polybar", "ulauncher",
                    "albert", "rofi", "dunst", "notify-osd",
                }

                def _eh_camada(a):
                    titulo = _sem_acento(a.get("titulo"))
                    classe = (a.get("classe") or "").strip() \
                        .lower()
                    return titulo in camada_titulos \
                        or titulo.startswith("!menu") \
                        or classe in camada_classes

                ignoradas = [a for a in apps if _eh_camada(a)]
                apps = [a for a in apps if not _eh_camada(a)]
                ignoradas_txt = "; ".join(
                    f"{a.get('titulo')!r}"
                    f"[{a.get('classe') or '?'}]"
                    for a in ignoradas)
                if ignoradas_txt != estado.get(
                        "ignoradas_txt"):
                    estado["ignoradas_txt"] = ignoradas_txt
                    if ignoradas_txt:
                        _log_dock("janelas da camada "
                                  "ignoradas (nao escondem a "
                                  f"Dock): {ignoradas_txt}")
                # quem esta na frente, no log, quando muda:
                # e a prova de "a Tela de Inicio/a cortina
                # conta como app?" sem adivinhar
                apps_txt = "; ".join(
                    f"{a.get('titulo')!r}"
                    f"[{a.get('classe') or '?'}"
                    f"{', minimizada' if a.get('minimizada') else ''}"
                    f"{', maximizada' if a.get('maximizada') else ''}]"
                    for a in apps) or "(nenhuma: tela inicial)"
                if apps_txt != estado["apps_txt"]:
                    estado["apps_txt"] = apps_txt
                    _log_dock(f"janelas de app: {apps_txt}")
                # pontinho de app aberto: redesenha so se mudou
                abertos = _indices_abertos(apps)
                if abertos != estado["abertos"]:
                    estado["abertos"] = abertos
                    if estado["visivel"]:
                        try:
                            desenhar()
                        except Exception as e:
                            # desenhar falhando nao pode
                            # travar a decisao mostrar/esconder
                            # deste ciclo nem dos seguintes
                            _log_dock(f"desenhar pontinhos "
                                      f"falhou: {e!r}")
                # minimizado continua aberto (pontinho aceso,
                # _indices_abertos usa a lista toda), mas nao e
                # app na frente: a Dock fica aberta na tela
                # inicial igual ao Mac
                na_frente = [a for a in apps
                             if not a.get("minimizada")]
                estado["tem_app"] = bool(na_frente)
                if not dock_inicial:
                    if mouse_embaixo or sobre_dock:
                        _decidir(True, "mouse embaixo "
                                 "(dock_tela_inicial=false)")
                    else:
                        _decidir(False,
                                 "dock_tela_inicial=false e "
                                 "mouse longe de baixo "
                                 f"(mouse y={my} de {tela_h})")
                elif not na_frente:
                    # Tela de Inicio: visivel SEMPRE, sem
                    # depender de hover (2026-12-26 19:09)
                    _decidir(True, "tela inicial, nenhum app "
                             "na frente")
                elif mouse_embaixo or sobre_dock:
                    _decidir(True,
                             f"mouse embaixo/sobre a Dock "
                             f"(y={my} de {tela_h}) com app "
                             f"aberto: "
                             f"{na_frente[0].get('titulo')!r}")
                else:
                    _decidir(
                        False,
                        f"app na frente: "
                        f"{na_frente[0].get('titulo')!r} "
                        f"[{na_frente[0].get('classe') or '?'}], "
                        f"mouse longe de baixo (y={my} de "
                        f"{tela_h}, zona a partir de "
                        f"{tela_h - _zona_hover()})")
                # mouse quase embaixo mas fora da zona, com a
                # Dock escondida: registra o y maximo alcancado
                # (overscan da TV: se o cursor para em y=700
                # numa tela de 768, e a zona que esta errada)
                if not estado["visivel"] and not mouse_embaixo \
                        and my >= tela_h - 80 \
                        and time.monotonic() \
                        - estado["mouse_perto_log"] > 5:
                    estado["mouse_perto_log"] = time.monotonic()
                    _log_dock(f"mouse perto de baixo sem subir a "
                              f"Dock: y={my} de {tela_h} "
                              f"(faltam {tela_h - my}px, zona "
                              f"comeca a {_zona_hover()}px "
                              f"da borda)")
            _autocurar()
        except Exception as e:
            _log_dock(f"vigia falhou: {e!r}")
        r.after(700, vigiar)

    def _autocurar():
        """Processo vivo mas janela invisivel estando onde
        devia aparecer = cura de verdade, nao espera o
        proximo login (2026-12-26 17:44 e 19:09). Confere
        contra a DECISAO da regra (deve_visivel + motivo),
        nao contra o estado interno: antes a cura so olhava
        quem ja estava marcada "visivel", entao Dock que
        devia estar na Tela de Inicio mas nunca mapeou
        (mostrar pendente travado, erro no meio do mostrar,
        janela desmapeada por fora) ficava invisivel pra
        sempre com o processo vivo. Problemas curados, cada
        um com o motivo no log: pendente velho, nao mapeada,
        geometria fora do esperado/fora da tela, recorte
        caido. Cura leve primeiro (remapear/reposicionar/
        recortar); 3 curas em 30 s sem firmar = execv."""
        if not estado.get("deve_visivel"):
            return
        motivo = estado.get("motivo_deve") or "deve estar visivel"

        def _forma_caiu():
            # forma_aplicada abre conexao X nova: 1x a cada
            # ~5 s (igual a Ilha), nao a cada 700 ms
            if time.monotonic() - estado.get("forma_cheque", 0) <= 5:
                return False
            estado["forma_cheque"] = time.monotonic()
            return forma_aplicada(r) is False

        problema = None
        try:
            if estado["mostrar_pendente"] and \
                    time.monotonic() \
                    - estado["mostrar_pendente_desde"] > 4:
                # mostrar() tem teto de 3 s; pendente alem
                # disso e travamento, nao captura lenta
                problema = (
                    f"mostrar pendente travado ha "
                    f"{time.monotonic() - estado['mostrar_pendente_desde']:.0f}s "
                    f"({motivo})")
                estado["mostrar_pendente"] = False
                estado["mostrando"] += 1
                estado["captura_quebrada_ate"] = \
                    time.monotonic() + 300
            elif estado["mostrar_pendente"]:
                return    # captura dentro do teto: espera
            elif not estado["visivel"]:
                problema = (f"devia estar visivel ({motivo}) "
                            f"mas nao mapeou")
            elif not r.winfo_viewable():
                problema = "marcada visivel mas desmapeada no X"
            elif (abs(r.winfo_x() - x0) > 4
                  or abs(r.winfo_y() - (pos["y0"] - folga_pulo)) > 4
                  or r.winfo_width() < largura - 4
                  or r.winfo_height() < altura - 4):
                problema = (f"geometria real "
                            f"{r.winfo_width()}x{r.winfo_height()}"
                            f"+{r.winfo_x()}+{r.winfo_y()} fora do "
                            f"esperado {largura}x"
                            f"{altura + folga_pulo}+{x0}"
                            f"+{pos['y0'] - folga_pulo}")
            elif _forma_caiu():
                problema = "recorte XShape caiu da janela externa"
        except Exception:
            return
        if problema is None:
            if estado["curas"]:
                estado["curas"] = []
            # Empilhamento: na Tela de Inicio sem app, lift a
            # cada ~2,8 s basta (lift a cada 700 ms era
            # restack+expose pra sempre). Com app na frente
            # e a Dock levantada pelo mouse, lift a cada
            # ciclo: app maximizado que se relanca por cima
            # nao pode enterrar a Dock levantada (mouse
            # embaixo levanta POR CIMA, 2026-12-26 19:09).
            if estado.get("tem_app") \
                    or estado.get("ciclos", 0) % 4 == 0:
                r.lift()
            return
        agora = time.monotonic()
        estado["curas"] = [t for t in estado["curas"]
                           if agora - t < 30]
        estado["curas"].append(agora)
        _log_dock(f"autocura {len(estado['curas'])}/3: "
                  f"{problema}; remapeando/reposicionando/"
                  f"recortando")
        if len(estado["curas"]) >= 3:
            estado["curas"] = []
            _renascer(f"autocura nao firmou: {problema}")
            return
        # remapeia pelo mesmo caminho do mostrar normal
        # (geometria reaplicada, topmost, lift, desenho,
        # recorte e log com a geometria real lida do X)
        estado["visivel"] = False
        _mapear(f"autocura: {problema}")

    def vigiar_mouse():
        """Mouse bem embaixo sobe a Dock na hora (2026-12-26
        noite): antes so o vigia de 700 ms olhava o mouse, e
        somado a regerar o vidro a Dock levava 1,6 s medidos
        pra subir nesta maquina — no Core 2 Duo, mais. Este
        vigia leve (so a posicao do mouse, 120 ms) usa o
        estado que o vigia completo ja apurou (config e se
        tem app aberto); janelas/pontinhos continuam nos
        700 ms, sem pesar."""
        try:
            visivel_cfg, tela_inicial = estado.get(
                "cfg_dock") or (True, True)
            estado["batimento"] = time.monotonic()
            if visivel_cfg:
                mx, my = r.winfo_pointerxy()
                embaixo = _mouse_embaixo(my)
                deve = (embaixo
                        or _sobre_dock(mx, my)
                        or _menu_aberto()
                        or (tela_inicial
                            and estado.get("tem_app") is False))
                # tem_app=None: o vigia completo ainda nao
                # apurou se ha app na frente; nao esconder a
                # Dock do nascimento por falta de informacao
                # (2026-12-26 19:09)
                apurado = estado.get("tem_app") is not None \
                    or not tela_inicial
                if deve:
                    estado["deve_visivel"] = True
                    estado["motivo_deve"] = (
                        f"mouse embaixo (y={my} de {tela_h})"
                        if embaixo else
                        "tela inicial (vigia do mouse)")
                    if not estado["visivel"]:
                        mostrar(estado["motivo_deve"])
                elif apurado:
                    estado["deve_visivel"] = False
                    estado["motivo_deve"] = (
                        f"mouse saiu de baixo (y={my} de "
                        f"{tela_h}) com app na frente")
                    if estado["visivel"]:
                        esconder(estado["motivo_deve"])
        except Exception:
            pass
        # 120 ms so quando o mouse decide (escondida, ou
        # visivel com app na frente/dock_tela_inicial=false);
        # aberta na tela inicial sem app, nada muda com o
        # mouse: 600 ms (2026-12-26 17:50)
        cfg_mouse = estado.get("cfg_dock") or (True, True)
        decide = (not estado["visivel"] or estado.get("tem_app")
                  or not cfg_mouse[1])
        r.after(120 if decide else 600, vigiar_mouse)

    # Watchdog do mainloop (2026-12-26 17:44): se o Tk
    # travar de verdade (captura presa ja nao trava, mas X/
    # driver/HD podem), o batimento para e esta thread
    # renasce o processo -- Dock invisivel com processo
    # vivo nao fica assim ate o proximo login. Carencia de
    # 20 s no nascimento (login no HD lento) e teto de 12 s
    # sem batimento (mostrar legitimo leva ~3 s no maximo).
    def _watchdog():
        try:
            teto = float(os.environ.get(
                "COMPUTADOR_RETRO_DOCK_WATCHDOG_S", "12"))
        except Exception:
            teto = 12.0
        while True:
            time.sleep(2)
            agora = time.monotonic()
            try:
                carencia = float(os.environ.get(
                    "COMPUTADOR_RETRO_DOCK_WATCHDOG_CARENCIA_S",
                    "20"))
            except Exception:
                carencia = 20.0
            if agora - estado["nascimento"] < carencia:
                continue
            parado = agora - estado["batimento"]
            if parado > teto:
                _log_dock(f"watchdog: mainloop sem batimento "
                          f"ha {parado:.0f}s (travado?); "
                          f"renascendo")
                _renascer("watchdog: mainloop travado")
                return
    import threading as _threading
    _threading.Thread(target=_watchdog, daemon=True,
                      name="dock-watchdog").start()
    def _mostrar_nascimento():
        if estado["cfg_dock"] and not estado["cfg_dock"][0]:
            _log_dock("nao mostrou no nascimento: "
                      "dock_visivel=false nos Ajustes "
                      "(Mostrar Dock desligado)")
            estado["motivo_escondida"] = "dock_visivel=false"
            estado["deve_visivel"] = False
            estado["motivo_deve"] = "dock_visivel=false"
            return
        # nasce visivel (Tela de Inicio); se houver app na
        # frente, o vigia esconde no primeiro ciclo -- e a
        # autocura ja sabe, desde ja, que ela deve aparecer
        estado["deve_visivel"] = True
        estado["motivo_deve"] = "nascimento"
        mostrar("nascimento")
    r.after(250, _mostrar_nascimento)
    r.after(900, vigiar)
    r.after(1000, vigiar_mouse)
    # TV ligou / resolucao corrigida depois do login: nasce de
    # novo no tamanho novo (a trava flock fecha no execv e a
    # nova encarnacao pega de novo; nao apagar o arquivo)
    try:
        from macbook import vigiar_resolucao
        vigiar_resolucao(r, tela_w, tela_h)
    except Exception:
        pass
    r.mainloop()


if __name__ == "__main__":
    main()
