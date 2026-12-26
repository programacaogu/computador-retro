#!/usr/bin/env python3
"""Tela de Início do Computador Retrô: ícones sobre a aurora.

Pedido do Gustavo (2026-12-16, por voz): usar o sistema desde a
tela de bloqueio, com Dock, Spotlight e ARRASTANDO itens para a
tela de início. Até aqui não havia ícones arrastáveis na tela
inicial; agora há, de verdade:

- ícones originais sobre o papel de parede, nome embaixo;
- clique abre o app; arrastar move o ícone e a posição fica
  salva em ~/.config/computador-retro/tela-inicial.json;
- arrastar um ícone da Biblioteca de Aplicativos até embaixo
  põe ele aqui (a Biblioteca chama adicionar() daqui);
- soltar um ícone sobre a Dock cria o atalho na Dock (Plank),
  aparecendo na Dock na hora;
- botão direito num ícone: Abrir / Remover da Tela de Início.

Uso: tela_inicial.py   (camada da área de trabalho, fica atrás
das janelas, da barra de menus, da Ilha e da Dock)
"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from macbook import MenuVidro, tamanho_tela_atual

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(HOME, ".config/computador-retro/tela-inicial.json")

# Grade normal estilo iPad (2026-12-26 19:09, video do Gustavo:
# so 8 icones ENORMES ocupando a TV). Todos os principais na
# tela de uma vez, icone proporcional a resolucao real:
# 84px em 1920x1080, 60px em 1366x768 -- nunca gigante.
PADRAO = [("notas", "Notas"), ("arquivos", "Arquivos"),
          ("calculadora", "Calculadora"), ("atalhos", "Atalhos"),
          ("ajustes", "Configurações"), ("biblioteca", "Biblioteca"),
          ("relogio", "Relógio"), ("galeria", "Galeria"),
          ("lembretes", "Lembretes"), ("calendario", "Calendário"),
          ("camera", "Câmera"), ("chatgpt", "ChatGPT"),
          ("gmail", "Gmail"), ("maps", "Maps"),
          ("clima", "Clima"), ("telefone", "Telefone"),
          ("traduzir", "Traduzir"), ("youtube", "YouTube"),
          ("spotify", "Spotify"), ("firefox", "Firefox"),
          ("terminal", "Terminal"), ("canva", "Canva"),
          ("muse", "Muse"), ("jogos", "Games"),
          ("appstore", "App Store")]
# o padrao antigo de 8: config salva so com esses (sem o Gustavo
# ter posto/tirado nada) migra pra grade nova na primeira leitura
_VELHO_PADRAO = {c for c, _n in PADRAO[:8]}


def _grade(w, h, n):
    """Medidas da grade pra resolucao REAL (w, h) com n apps:
    6 colunas igual ao iPad (8/10 se ele por muitos apps),
    icone e rotulo proporcionais, fileiras cabendo entre a
    barra de menus e a dica/Dock -- em 1920x1080 e em
    1366x768 (TV baixa) sem cortar embaixo nem na direita."""
    w = max(640, int(w or 1920)); h = max(480, int(h or 1080))
    n = max(1, int(n or 1))
    escala = min(w / 1920, h / 1080)
    icone = max(56, min(88, round(84 * escala)))
    colunas = 6 if n <= 30 else 8 if n <= 40 else 10
    while colunas > 4 and (w - 72) // colunas < icone + 40:
        colunas -= 1
    cel_w = min(icone + 96, (w - 72) // colunas)
    linhas = (n + colunas - 1) // colunas
    topo, base = 104, h - 196   # barra em cima, dica+Dock embaixo
    cel_h = min(icone + 82, max(88, (base - topo) // linhas))
    sobra = (base - topo) - linhas * cel_h
    return {"icone": icone, "colunas": colunas, "linhas": linhas,
            "cel_w": cel_w, "cel_h": cel_h,
            "fonte": max(13, min(16, round(15 * max(escala, 0.85)))),
            "x0": (w - (colunas - 1) * cel_w) // 2,
            "y0": topo + cel_h // 2 + min(48, max(0, sobra) // 3)}


def _posicao_grade(indice, w=1920, h=1080, n=24):
    g = _grade(w, h, n)
    return (g["x0"] + (indice % g["colunas"]) * g["cel_w"],
            g["y0"] + (indice // g["colunas"]) * g["cel_h"])


def _itens_padrao():
    return {"versao_grade": 3,
            "itens": [{"chave": c, "nome": nome, "slot": i,
                       "x": _posicao_grade(i, n=len(PADRAO))[0],
                       "y": _posicao_grade(i, n=len(PADRAO))[1]}
                      for i, (c, nome) in enumerate(PADRAO)]}


def ler():
    try:
        with open(CONF, encoding="utf-8") as f:
            dados = json.load(f)
        if isinstance(dados, dict) and isinstance(dados.get("itens"), list):
            if dados.get("versao_grade", 1) >= 3:
                return dados
            # config antiga sem versao: se e so o padrao velho de
            # 8 icones (nada posto/tirado pelo Gustavo), troca
            # pela grade nova de 24; config mexida por ele (app a
            # mais ou a menos) fica como ele deixou, so ganha a
            # marca pra nao migrar de novo.
            chaves = {i.get("chave") for i in dados["itens"]
                      if isinstance(i, dict)}
            _padrao24 = {c for c, _n in PADRAO} - {"appstore"}
            if (chaves == _VELHO_PADRAO or chaves == _padrao24) and \
                    len(dados["itens"]) == len(chaves):
                dados = _itens_padrao()
            else:
                dados["versao_grade"] = 3
                if "appstore" not in chaves:
                    i = len(dados["itens"])
                    x, y = _posicao_grade(i, n=i + 1)
                    dados["itens"].append(
                        {"chave": "appstore", "nome": "App Store",
                         "slot": i, "x": x, "y": y})
            try:
                salvar(dados)
            except Exception:
                pass
            return dados
    except Exception:
        pass
    return _itens_padrao()


def salvar(dados):
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    dados["versao_grade"] = 3
    tmp = CONF + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    os.replace(tmp, CONF)


def adicionar(chave, nome):
    """Põe um app na Tela de Início (chamado pela Biblioteca ao
    arrastar). Se já estiver lá, devolve o item existente."""
    dados = ler()
    for item in dados["itens"]:
        if item["chave"] == chave:
            return item, False
    # primeiro lugar livre da grade (slot): a posicao de verdade
    # sai da resolucao na hora de desenhar; x/y e so referencia
    ocupados = {i["slot"] for i in dados["itens"]
                if isinstance(i.get("slot"), int)}
    indice = 0
    while indice in ocupados:
        indice += 1
    x, y = _posicao_grade(indice, n=len(dados["itens"]) + 1)
    item = {"chave": chave, "nome": nome, "slot": indice,
            "x": x, "y": y}
    dados["itens"].append(item)
    salvar(dados)
    return item, True


def remover(chave):
    dados = ler()
    dados["itens"] = [i for i in dados["itens"] if i["chave"] != chave]
    salvar(dados)


def _item_launcher(chave):
    """Item do Launcher pela chave launcher:<slug> (Biblioteca)."""
    import re, unicodedata
    slug = chave.split(":", 1)[1]
    try:
        with open(os.path.join(
                HOME, ".config/computador-retro/launcher.json"),
                encoding="utf-8") as f:
            itens = json.load(f).get("itens", [])
    except Exception:
        return None
    for item in itens:
        nome = unicodedata.normalize(
            "NFD", (item.get("nome") or "").lower())
        nome = "".join(c for c in nome
                       if not unicodedata.combining(c))
        if re.sub(r"[^a-z0-9]+", "-", nome).strip("-") == slug:
            return item
    return None


def comando(chave):
    if chave == "biblioteca":
        return f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" biblioteca'
    if chave.startswith("atalho:"):
        return (f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/atalhos_usuario.py" executar '
                f'{chave.split(":", 1)[1]}')
    if chave.startswith("muft:"):
        return f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/muft_playground.py"'
    if chave.startswith("launcher:"):
        item = _item_launcher(chave)
        if item and item.get("comando"):
            return item["comando"]
    sys.path.insert(0, os.path.join(PROJ, "apps"))
    try:
        import apps_v9
        app = apps_v9.APP_BY_KEY.get(chave)
        if app:
            return app[2]
    except Exception:
        pass
    return f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" {chave}'


def abrir(chave):
    subprocess.Popen(comando(chave), shell=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def por_na_dock(item):
    """Soltar sobre a Dock: cria .desktop + item do Plank (igual ao
    Launcher) e registra no DockItems — a Dock aberta percebe e
    o ícone aparece na hora (antes o arquivo ficava órfão fora
    do settings e nunca aparecia, anti-bug 2026-12-26 noite)."""
    chave = item["chave"].replace(":", "-")
    pasta_apps = os.path.join(HOME, ".local/share/applications")
    os.makedirs(pasta_apps, exist_ok=True)
    desktop = os.path.join(pasta_apps, f"inicio-{chave}.desktop")
    icone = ""
    if item["chave"].startswith("launcher:"):
        _li = _item_launcher(item["chave"]) or {}
        if _li.get("icone") and os.path.exists(_li["icone"]):
            icone = _li["icone"]
    for base in (os.path.join(HOME, ".local/share/icons/liquidglass/apps/128"),
                 os.path.join(PROJ, "assets/icones-originais")):
        caminho = os.path.join(base, item["chave"] + ".png")
        if os.path.exists(caminho):
            icone = caminho
            break
    with open(desktop, "w", encoding="utf-8") as f:
        f.write("[Desktop Entry]\nType=Application\n"
                f"Name={item['nome']}\n"
                f"Exec=sh -c '{comando(item['chave'])}'\n"
                f"Icon={icone or 'applications-other'}\n"
                "Categories=Utility;\nTerminal=false\n")
    pasta = os.path.join(HOME, ".config/plank/dock1/launchers")
    os.makedirs(pasta, exist_ok=True)
    existentes = sorted(os.listdir(pasta))
    nome = next((n for n in existentes
                 if n.endswith(f"-inicio-{chave}.dockitem")), None)
    if nome is None:
        numeros = [int(n.split("-", 1)[0]) for n in existentes
                   if n.split("-", 1)[0].isdigit()]
        nome = (f"{(max(numeros) + 1) if numeros else 0:02d}"
                f"-inicio-{chave}.dockitem")
        with open(os.path.join(pasta, nome), "w", encoding="utf-8") as f:
            f.write("[PlankDockItemPreferences]\nLauncher=file://"
                    + desktop + "\n")
    try:
        import dock_vidro
        dock_vidro.registrar_na_dock(nome)
    except Exception:
        pass
    return nome


# ------------------------------------------------------------------ UI
_trava_tela = None


def _instancia_unica():
    """Uma Tela de Início só, venha o lançamento de onde vier.

    Anti-bug 2026-12-26 (noite, PC real): era a única camada
    sem trava própria (barra/Ilha ganharam flock às 05:08, a
    Dock já tinha). Lançada direto (primeiro boot do UTM: o
    .xinitrc roda `python3 apps/tela_inicial.py &`) e depois
    pelo caminho normal (autostart,
    pc/abrir-computador-retro.sh via abrir_app.py), abria uma
    SEGUNDA tela cheia idêntica por cima — invisível na foto,
    mas com a aurora HQ decodificada em dobro (medido: RSS
    55 -> 113 MB), vigia de papel/posições em dobro e o
    arrastar de ícone brigando entre as duas cópias no
    Core 2 Duo. Trava flock segurada pelo processo (morreu,
    soltou; pid reusado não barra ninguém), com espera curta
    pra quem mata e relança no mesmo instante. Na troca de
    resolução o execv fecha o descritor (não-herdável) e a
    nova encarnação pega a trava de novo. Importar o módulo
    (Biblioteca chama adicionar()/remover()) não passa aqui:
    a trava é só do main()."""
    global _trava_tela
    if _trava_tela is not None:
        return True
    import fcntl, time
    pasta = os.path.join(HOME, ".config/computador-retro")
    try:
        os.makedirs(pasta, exist_ok=True)
        fd = open(os.path.join(pasta, "tela-inicial.lock"), "w")
    except Exception:
        return True    # sem trava, melhor abrir do que sumir
    for _ in range(15):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fd.write(str(os.getpid()))
            fd.flush()
            _trava_tela = fd
            return True
        except OSError:
            time.sleep(0.1)
    fd.close()
    return False


def _sinal_entrada(nome, gravar=True):
    """Sinais da entrada pro iniciar_autostart.py: apaga o
    "aurora pronta" velho ao nascer e grava quando a aurora
    já está pintada — barra/Ilha/Dock só sobem depois disso,
    sobre a aurora, nunca sobre o desktop do Mint."""
    pasta = os.path.join(HOME, ".config/computador-retro")
    caminho = os.path.join(pasta, nome)
    try:
        if gravar:
            os.makedirs(pasta, exist_ok=True)
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(f"{time.time():.3f}\n")
        else:
            os.remove(caminho)
    except OSError:
        pass


def main():
    if not _instancia_unica():
        return    # já tem uma Tela de Início na tela
    _sinal_entrada("entrada-iniciada")
    _sinal_entrada("entrada-aurora-pronta", gravar=False)
    import tkinter as tk
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageTk
    sys.path.insert(0, os.path.join(PROJ, "apps"))

    r = tk.Tk(); r.title("Tela de Início")
    w, h = r.winfo_screenwidth(), r.winfo_screenheight()
    try:
        r.attributes("-type", "desktop")
    except Exception:
        r.overrideredirect(True)
    r.geometry(f"{w}x{h}+0+0")
    r.configure(bg="#06121f")
    tela = tk.Canvas(r, width=w, height=h, highlightthickness=0, bd=0,
                     bg="#06121f")
    tela.pack(fill="both", expand=True)
    refs = []
    estado = {"dados": ler(), "mtime": None, "arrasto": None,
              "aviso_ate": 0, "hover": None, "icones_mtime": None}
    # caches: redesenhar (expose/vigia) nao relê nem redimensiona
    # icone, rotulo e papel de parede de novo — leve no Core 2 Duo
    _cache_icone = {}
    _cache_rotulo = {}
    _cache_fundo = {}
    _cache_fonte = {}

    def _fonte(peso, px):
        chave = (peso, px)
        if chave not in _cache_fonte:
            fonte = None
            for fp in ("/usr/share/fonts/truetype/noto/NotoSans-"
                       + peso + ".ttf",
                       "/usr/share/fonts/truetype/dejavu/"
                       "DejaVuSans-Bold.ttf"):
                try:
                    fonte = ImageFont.truetype(fp, px)
                    break
                except Exception:
                    pass
            _cache_fonte[chave] = fonte or ImageFont.load_default()
        return _cache_fonte[chave]

    _papel_cache = {"marcas": None, "valor": None}

    def _papel():
        # o papel escolhido (Ajustes/area de trabalho) vale aqui
        # tambem: antes era sempre a aurora, entao trocar o fundo
        # nao aparecia na tela inicial. Cache por data+tamanho
        # dos dois JSON (2026-12-26 17:50): o vigia chamava
        # isto a cada 700 ms relendo e reparseando os dois
        # arquivos pra sempre, mesmo sem nada mudar.
        marcas = []
        for arquivo in ("config.json", "tela-bloqueio.json"):
            try:
                st = os.stat(os.path.join(
                    HOME, ".config/computador-retro", arquivo))
                marcas.append((st.st_mtime_ns, st.st_size))
            except Exception:
                marcas.append(None)
        if _papel_cache["marcas"] == marcas and \
                _papel_cache["valor"]:
            return _papel_cache["valor"]
        valor = _papel_sem_cache()
        _papel_cache["marcas"] = marcas
        _papel_cache["valor"] = valor
        return valor

    def _papel_sem_cache():
        for arquivo in ("config.json", "tela-bloqueio.json"):
            try:
                with open(os.path.join(
                        HOME, ".config/computador-retro", arquivo),
                        encoding="utf-8") as f:
                    caminho = json.load(f).get("papel_parede") or ""
                caminho = os.path.expanduser(caminho)
                if caminho and os.path.isfile(caminho):
                    if "papel-de-parede-aurora" in \
                            os.path.basename(caminho):
                        from configuracoes import aurora_hq
                        return aurora_hq()
                    return caminho
            except Exception:
                pass
        # padrao em HQ: a aurora comum (630x360) esticada na tela
        # toda era o borrao do relato 'parecendo 144p' (2026-12-26)
        from configuracoes import aurora_hq
        return aurora_hq()

    def _fundo():
        caminho = _papel()
        try:
            chave = (caminho, os.path.getmtime(caminho), w, h)
        except Exception:
            chave = (caminho, None, w, h)
        if chave in _cache_fundo:
            return _cache_fundo[chave]
        try:
            img = Image.open(caminho).convert("RGB")
        except Exception:
            img = Image.new("RGB", (w, h), (16, 28, 46))
        escala = max(w / img.width, h / img.height)
        img = img.resize((int(img.width * escala),
                          int(img.height * escala)), Image.LANCZOS)
        x = (img.width - w) // 2; y = (img.height - h) // 2
        img = img.crop((x, y, x + w, y + h))
        # Em blocos: imagem inteira no canvas nao repinta os
        # cantos expostos atras de janela arredondada (XShape);
        # bloco exposto repinta sozinho.
        blocos = []
        for ty in range(0, h, 200):
            for tx in range(0, w, 240):
                blocos.append((tx, ty, ImageTk.PhotoImage(
                    img.crop((tx, ty, min(tx + 240, w),
                              min(ty + 200, h))))))
        _cache_fundo.clear()
        _cache_fundo[chave] = blocos
        return blocos

    def _com_fundinho(img, tamanho):
        """Fundinho branco igual ao do iPad (2026-12-24) em TODOS
        os icones da Tela de Inicio — antes so o do Launcher
        tinha; os outros iam com o glifo solto no papel de
        parede, cada um de um tamanho/forma (pasta larga e
        baixa, engrenagem, relogio redondo) diferente da Dock.
        Quem ja foi gerado com fundinho (diagonais brancas
        opacas) passa reto, sem encolher duas vezes — mesma
        regra da Dock. Icone completo estilo Apple (squircle
        ocupando o tile, geracao de 2026-12-26) tambem passa
        reto: sem esta regra a Tela de Inicio encolhia o icone
        novo pra 80% sobre um squircle branco e o PC mostrava
        o fundinho velho mesmo com o icone regenerado (video
        2026-12-26 17:44; Dock e Biblioteca ja tinham a regra).
        Desenha em 2x e reduz: canto limpo."""
        E = 2
        lado = tamanho * E
        w0, h0 = img.size
        pontos = [(int(w0 * .10), int(h0 * .10)),
                   (int(w0 * .90), int(h0 * .10)),
                   (int(w0 * .10), int(h0 * .90)),
                   (int(w0 * .90), int(h0 * .90))]
        tile = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        caixa0 = img.getchannel("A").getbbox()
        completo = bool(caixa0) and \
            caixa0[2] - caixa0[0] >= w0 * 0.92 and \
            caixa0[3] - caixa0[1] >= h0 * 0.92
        if completo or all(img.getpixel(pt)[3] > 240 and
               min(img.getpixel(pt)[:3]) > 245 for pt in pontos):
            caixa = img.getchannel("A").getbbox()
            glifo = img.crop(caixa) if caixa else img
            escala = min(lado / glifo.width, lado / glifo.height)
            glifo = glifo.resize(
                (max(1, round(glifo.width * escala)),
                 max(1, round(glifo.height * escala))),
                Image.LANCZOS)
            tile.alpha_composite(
                glifo, ((lado - glifo.width) // 2,
                        (lado - glifo.height) // 2))
            return tile.resize((tamanho, tamanho), Image.LANCZOS)
        caixa = img.getchannel("A").getbbox()
        glifo = img.crop(caixa) if caixa else img
        dentro = int(lado * 0.80)
        escala = min(dentro / glifo.width, dentro / glifo.height)
        glifo = glifo.resize(
            (max(1, round(glifo.width * escala)),
             max(1, round(glifo.height * escala))), Image.LANCZOS)
        margem = int(lado * 0.02)
        ImageDraw.Draw(tile).rounded_rectangle(
            [margem, margem, lado - margem - 1, lado - margem - 1],
            radius=int(lado * 0.235), fill=(255, 255, 255, 255),
            outline=(205, 212, 224, 255),
            width=max(1, lado // 170))
        tile.alpha_composite(glifo, ((lado - glifo.width) // 2,
                                     (lado - glifo.height) // 2))
        return tile.resize((tamanho, tamanho), Image.LANCZOS)

    def _icone_reserva(tamanho):
        """Icone faltando: fundinho branco com janelinha desenhada
        (igual a reserva da Dock) — nunca inicial do nome nem
        bloco roxo solto."""
        E = 2
        s = tamanho * E
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        m = int(s * 0.02)
        d.rounded_rectangle([m, m, s - m - 1, s - m - 1],
                            radius=int(s * 0.235),
                            fill=(255, 255, 255, 255),
                            outline=(205, 212, 224, 255),
                            width=max(1, s // 170))
        cinza = (142, 142, 147, 255)
        wdt = max(2, int(s * 0.045))
        d.rounded_rectangle([s * .30, s * .32, s * .70, s * .68],
                            radius=int(s * 0.07), outline=cinza,
                            width=wdt)
        d.line([(s * .30, s * .44), (s * .70, s * .44)],
               fill=cinza, width=wdt)
        d.ellipse([s * .355, s * .365, s * .395, s * .405],
                  fill=cinza)
        return img.resize((tamanho, tamanho), Image.LANCZOS)

    def _com_sombra(img, forte=False):
        """Sombra suave embaixo do icone, dentro da propria
        imagem (o canvas mistura o alpha com o papel de
        parede): levanta o fundinho branco do fundo, igual
        ao iPad/Mac, sem laje."""
        folga = 10 if forte else 8
        tela_img = Image.new(
            "RGBA", (img.width + folga * 2,
                     img.height + folga * 2), (0, 0, 0, 0))
        sombra = Image.new("RGBA", tela_img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [folga + 2, folga + (7 if forte else 5),
             folga + img.width - 2,
             folga + img.height + (3 if forte else 1)],
            radius=int(img.width * 0.235),
            fill=(6, 14, 26, 150 if forte else 105))
        tela_img.alpha_composite(
            sombra.filter(ImageFilter.GaussianBlur(
                5 if forte else 4)))
        tela_img.alpha_composite(img, (folga, folga))
        return tela_img

    def _icone(chave, tamanho=92, forte=False):
        chave_cache = (chave, tamanho, forte)
        if chave_cache in _cache_icone:
            return _cache_icone[chave_cache]
        caminho = ""
        if chave.startswith("launcher:"):
            _li = _item_launcher(chave) or {}
            caminho = _li.get("icone") or ""
            if caminho and not os.path.exists(caminho):
                caminho = os.path.join(
                    HOME, ".local/share/computador-retro/"
                    "launcher-icones", os.path.basename(caminho))
        else:
            for base in (os.path.join(
                    HOME, ".local/share/icons/liquidglass/apps/128"),
                    os.path.join(PROJ, "assets/icones-originais")):
                tentativa = os.path.join(base, chave + ".png")
                if os.path.exists(tentativa):
                    caminho = tentativa
                    break
        img = None
        if caminho and os.path.exists(caminho):
            try:
                img = _com_fundinho(
                    Image.open(caminho).convert("RGBA"), tamanho)
            except Exception:
                img = None
        if img is None:
            img = _icone_reserva(tamanho)
        ph = ImageTk.PhotoImage(_com_sombra(img, forte))
        _cache_icone[chave_cache] = ph
        return ph

    def _rotulo(nome, px=15, maximo_larg=168):
        """Nome embaixo do icone em PIL 2x com sombra macia
        (antes dois textos do canvas deslocados 1px, borrado
        de perto) e reticencias se passar da largura da
        coluna — nome longo nao invade o vizinho."""
        chave_cache = (nome, px, maximo_larg)
        if chave_cache in _cache_rotulo:
            return _cache_rotulo[chave_cache]
        E = 2
        fonte = _fonte("SemiBold", px * E)
        medidor = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        texto = nome
        maximo = maximo_larg * E
        while texto and medidor.textlength(
                texto, font=fonte) > maximo:
            texto = texto[:-1].rstrip()
            if medidor.textlength(texto + "\u2026",
                                  font=fonte) <= maximo:
                texto += "\u2026"
                break
        caixa = medidor.textbbox((0, 0), texto, font=fonte)
        larg = caixa[2] - caixa[0] + 16 * E
        alt = caixa[3] - caixa[1] + 14 * E
        img = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
        sombra = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).text(
            ((larg - (caixa[2] - caixa[0])) // 2 - caixa[0],
             (alt - (caixa[3] - caixa[1])) // 2 - caixa[1] + 2 * E),
            texto, font=fonte, fill=(4, 10, 20, 190))
        img.alpha_composite(
            sombra.filter(ImageFilter.GaussianBlur(2 * E)))
        ImageDraw.Draw(img).text(
            ((larg - (caixa[2] - caixa[0])) // 2 - caixa[0],
             (alt - (caixa[3] - caixa[1])) // 2 - caixa[1]),
            texto, font=fonte, fill=(255, 255, 255, 255))
        ph = ImageTk.PhotoImage(
            img.resize((larg // E, alt // E), Image.LANCZOS))
        _cache_rotulo[chave_cache] = ph
        return ph

    _placa = {}

    def _placa_hover(larg=136, alt=156):
        """Placa de vidro atras do icone sob o mouse: branco
        translucido com fio de luz, raio combinando com o
        fundinho — o resto da tela fica sem vidro."""
        chave_placa = (larg, alt)
        if chave_placa not in _placa:
            E = 2
            larg, alt = larg * E, alt * E
            img = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle(
                [E, E, larg - E - 1, alt - E - 1],
                radius=26 * E, fill=(255, 255, 255, 34),
                outline=(255, 255, 255, 84), width=E)
            d.line([(26 * E, 2 * E), (larg - 26 * E, 2 * E)],
                   fill=(255, 255, 255, 110), width=E)
            _placa[chave_placa] = ImageTk.PhotoImage(
                img.resize((larg // E, alt // E), Image.LANCZOS))
        return _placa[chave_placa]

    _cache_dica = {}

    def _pilula_dica(texto):
        """Pilula da dica/aviso em vidro fosco PIL 2x, largura
        medida no texto de verdade — antes a largura era
        chute (6px por letra) e o texto vazava dos dois
        lados da pilula."""
        if texto in _cache_dica:
            return _cache_dica[texto]
        E = 2
        fonte = _fonte("Medium", 14 * E)
        medidor = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        larg_texto = int(medidor.textlength(texto, font=fonte))
        larg = larg_texto + 56 * E
        alt = 42 * E
        img = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
        # sombra macia embaixo, dentro da imagem
        sombra = Image.new("RGBA", (larg, alt + 10 * E),
                           (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [6 * E, 8 * E, larg - 6 * E, alt + 4 * E],
            radius=21 * E, fill=(4, 10, 20, 130))
        base = Image.new("RGBA", (larg, alt + 10 * E),
                         (0, 0, 0, 0))
        base.alpha_composite(
            sombra.filter(ImageFilter.GaussianBlur(4 * E)))
        # vidro: degrade azul-marinho translucido + fio de luz
        vidro = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
        mascara = Image.new("L", (larg, alt), 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            [0, 0, larg - 1, alt - 1], radius=21 * E, fill=255)
        for y in range(alt):
            t = y / max(1, alt - 1)
            cor = (round(38 + (16 - 38) * t),
                   round(58 + (34 - 58) * t),
                   round(84 + (56 - 84) * t),
                   round(196 + (214 - 196) * t))
            ImageDraw.Draw(vidro).line([(0, y), (larg, y)],
                                       fill=cor)
        vidro.putalpha(mascara)
        d = ImageDraw.Draw(vidro)
        d.rounded_rectangle([E, E, larg - E - 1, alt - E - 1],
                            radius=20 * E,
                            outline=(170, 205, 240, 120), width=E)
        d.line([(24 * E, 2 * E), (larg - 24 * E, 2 * E)],
               fill=(255, 255, 255, 120), width=E)
        caixa = medidor.textbbox((0, 0), texto, font=fonte)
        d.text(((larg - larg_texto) // 2 - caixa[0],
                (alt - (caixa[3] - caixa[1])) // 2 - caixa[1]),
               texto, font=fonte, fill=(238, 245, 255, 255))
        base.alpha_composite(vidro, (0, 0))
        ph = ImageTk.PhotoImage(
            base.resize((larg // E, (alt + 10 * E) // E),
                        Image.LANCZOS))
        _cache_dica[texto] = ph
        return ph

    _geracao = {"n": 0}

    def desenhar(aviso="", so_fundo=False):
        # Sem apagar a tela: a geração nova nasce POR CIMA da
        # antiga (mesma aurora) e a antiga só sai no fim.
        # Antes era delete("all") + redesenhar: sem compositor
        # isso é um frame vazio azul-marinho no meio — a tela
        # "apagava e aparecia outra" a cada expose/troca de
        # papel (relato 2026-12-26 16:07).
        _geracao["n"] += 1
        gen = f"gen{_geracao['n']}"
        antigas = [t for t in tela.find_all()
                   if any(x.startswith("gen")
                          for x in tela.gettags(t))]
        estado["hover"] = None
        for bx, by, bloco in _fundo():
            refs.append(bloco)
            tela.create_image(bx, by, anchor="nw", image=bloco,
                              tags=(gen,))
        if not so_fundo:
            itens = estado["dados"]["itens"]
            g = _grade(w, h, len(itens))
            estado["grade"] = g
            placa = _placa_hover(g["cel_w"] - 14, g["cel_h"] - 6)
            for i, item in enumerate(itens):
                tag = f"item{i}"
                if isinstance(item.get("slot"), int):
                    # lugar da grade: posicao sai da resolucao
                    # atual (TV trocou de modo, a grade refaz)
                    item["x"] = (g["x0"] + (item["slot"]
                                 % g["colunas"]) * g["cel_w"])
                    item["y"] = (g["y0"] + (item["slot"]
                                 // g["colunas"]) * g["cel_h"])
                else:
                    # posicao livre (arrastado): nunca fora da
                    # tela, mesmo se foi salvo numa resolucao maior
                    item["x"] = max(64, min(w - 64, item["x"]))
                    item["y"] = max(100, min(h - 210, item["y"]))
                # placa de hover escondida atras do icone+nome
                tela.create_image(
                    item["x"], item["y"] + 14,
                    image=placa,
                    tags=(gen, tag, f"placa{i}"), state="hidden")
                refs.append(placa)
                tela.create_image(item["x"], item["y"],
                                  image=_icone(item["chave"],
                                               g["icone"]),
                                  tags=(gen, tag, f"icone{i}"))
                tela.create_image(
                    item["x"], item["y"] + g["icone"] // 2 + 20,
                    image=_rotulo(item["nome"], g["fonte"],
                                  g["cel_w"] - 12),
                    tags=(gen, tag, f"rotulo{i}"))
            texto = aviso or ("Arraste os ícones pra organizar · "
                              "clique abre o app · solte sobre a "
                              "Dock pra fixar lá")
            # encostada na Dock: nao cobre o nome de icone que
            # esteja na ultima fileira (antes cobria o da Galeria)
            tela.create_image(w // 2, h - 154,
                              image=_pilula_dica(texto),
                              tags=(gen, "dica"))
            refs.append(_pilula_dica(texto))
        for item_id in antigas:
            tela.delete(item_id)
        # refs guarda as PhotoImage vivas; poda o excesso
        del refs[:-400]

    def _item_em(x, y):
        g = estado.get("grade") or _grade(
            w, h, len(estado["dados"]["itens"]))
        for i in range(len(estado["dados"]["itens"]) - 1, -1, -1):
            item = estado["dados"]["itens"][i]
            if abs(x - item["x"]) <= g["cel_w"] // 2 and \
                    abs(y - item["y"] - 14) <= g["cel_h"] // 2:
                return i
        return None

    def pressionar(e):
        i = _item_em(e.x, e.y)
        estado["arrasto"] = ({"i": i, "x0": e.x, "y0": e.y,
                              "dx": e.x - estado["dados"]["itens"][i]["x"],
                              "dy": e.y - estado["dados"]["itens"][i]["y"],
                              "moveu": False} if i is not None else None)

    def mover(e):
        a = estado["arrasto"]
        if not a:
            return
        if not a["moveu"] and abs(e.x - a["x0"]) + abs(e.y - a["y0"]) < 10:
            return
        if not a["moveu"]:
            # levantou: icone um pouco maior com sombra forte
            item0 = estado["dados"]["itens"][a["i"]]
            _g = estado.get("grade") or _grade(w, h, 24)
            tela.itemconfigure(
                f"icone{a['i']}",
                image=_icone(item0["chave"], _g["icone"] + 8,
                             forte=True))
            tela.itemconfigure(f"placa{a['i']}", state="hidden")
            estado["hover"] = None
            tela.configure(cursor="hand2")
        a["moveu"] = True
        item = estado["dados"]["itens"][a["i"]]
        nx = max(70, min(w - 70, e.x - a["dx"]))
        ny = max(120, min(h - 60, e.y - a["dy"]))
        tela.move(f"item{a['i']}", nx - item["x"], ny - item["y"])
        tela.tag_raise(f"item{a['i']}")
        item["x"], item["y"] = nx, ny

    def soltar(e):
        a = estado["arrasto"]; estado["arrasto"] = None
        if not a:
            return
        item = estado["dados"]["itens"][a["i"]]
        if not a["moveu"]:
            abrir(item["chave"])
            return
        if e.y > h - 140:  # soltou sobre a Dock
            por_na_dock(item)
            item.pop("slot", None)
            item["y"] = h - 260
            salvar(estado["dados"])
            desenhar(f"{item['nome']} fixado na Dock")
            return
        item["y"] = min(item["y"], h - 210)
        item.pop("slot", None)   # arrastou: vira posicao livre
        salvar(estado["dados"])
        desenhar(f"{item['nome']} ficou aqui — posição salva")

    def menu(e):
        i = _item_em(e.x, e.y)
        if i is None:
            return
        item = estado["dados"]["itens"][i]
        m = MenuVidro(r, tearoff=0, font=("Noto Sans", 13))
        m.add_command(label=f"Abrir {item['nome']}",
                      command=lambda: abrir(item["chave"]))
        m.add_command(label="Fixar na Dock",
                      command=lambda: (por_na_dock(item),
                                       desenhar(f"{item['nome']} fixado "
                                                "na Dock")))
        m.add_separator()
        m.add_command(label="Remover da Tela de Início",
                      command=lambda: (remover(item["chave"]),
                                       estado.update(dados=ler()),
                                       desenhar()))
        m.tk_popup(e.x_root, e.y_root)

    def passar_mouse(e):
        if estado["arrasto"]:
            return
        i = _item_em(e.x, e.y)
        if i == estado["hover"]:
            return
        if estado["hover"] is not None:
            tela.itemconfigure(f"placa{estado['hover']}",
                               state="hidden")
        estado["hover"] = i
        if i is not None:
            tela.itemconfigure(f"placa{i}", state="normal")
            tela.tag_raise(f"icone{i}")
            tela.tag_raise(f"rotulo{i}")
        tela.configure(cursor="hand2" if i is not None else "")

    tela.bind("<Motion>", passar_mouse)
    tela.bind("<ButtonPress-1>", pressionar)
    tela.bind("<B1-Motion>", mover)
    tela.bind("<ButtonRelease-1>", soltar)
    tela.bind("<Button-3>", menu)

    # Janela arredondada por cima (XShape) que muda de tamanho
    # deixa os cantos expostos cinza sem repintar: redesenha a
    # area de trabalho quando uma regiao e exposta (debounce).
    _expose = {"id": None}
    def _exposto(_e=None):
        # expose pequeno (canto de janela arredondada) não
        # redesenha a tela toda; só região grande de verdade
        if _e is not None and getattr(_e, "width", 0) \
                and _e.width < 240 and _e.height < 200:
            return
        if _expose["id"]:
            r.after_cancel(_expose["id"])
        def _redesenhar():
            _expose["id"] = None
            if not estado["arrasto"]:
                desenhar()
        _expose["id"] = r.after(900, _redesenhar)
    tela.bind("<Expose>", _exposto)

    def vigiar():
        # a Biblioteca pode pôr ícone novo aqui: recarrega sozinho;
        # trocar de área de trabalho troca o fundo: redesenha
        try:
            mtime = os.path.getmtime(CONF)
        except Exception:
            mtime = None
        papel = _papel()
        if papel != estado.get("papel") and not estado["arrasto"]:
            estado["papel"] = papel
            desenhar()
        if mtime != estado["mtime"] and not estado["arrasto"]:
            estado["mtime"] = mtime
            estado["dados"] = ler()
            desenhar()
        # icones regenerados pela atualizacao/conferencia com a
        # tela ja aberta: o carimbo do gerar-icones-v9 muda, o
        # cache de PhotoImage (chave sem mtime) e limpo e a tela
        # redesenha com os icones novos, sem reiniciar o PC
        try:
            icones_mtime = os.path.getmtime(os.path.join(
                HOME, ".local/share/icons/liquidglass/geracao.json"))
        except Exception:
            icones_mtime = None
        if icones_mtime != estado["icones_mtime"] \
                and not estado["arrasto"]:
            estado["icones_mtime"] = icones_mtime
            _cache_icone.clear()
            desenhar()
        # Sem r.lower() periódico: medido no Xvfb sem
        # compositor (2026-12-26 16:07) ele enterrava a
        # aurora+ícones embaixo do desktop do Mint 700 ms
        # depois de ela aparecer — some e volta conforme o
        # WM reempilha. Quem mantém esta camada atrás dos
        # apps é o tipo "desktop" da janela; barra/Ilha/Dock
        # são janelas próprias acima dela.
        r.after(1200, vigiar)

    # Primeiro frame = só a aurora, já cobrindo o Mint; ícones
    # e dica entram logo depois sobre a MESMA aurora. Antes a
    # janela só aparecia depois de decodificar aurora HQ +
    # todos os ícones/rótulos, e barra/Ilha/Dock já tinham
    # nascido sobre o desktop do Mint nesse meio-tempo.
    desenhar(so_fundo=True)
    r.update()
    _sinal_entrada("entrada-aurora-pronta")
    estado["papel"] = _papel()
    try:
        estado["mtime"] = os.path.getmtime(CONF)
    except Exception:
        pass
    try:
        estado["icones_mtime"] = os.path.getmtime(os.path.join(
            HOME, ".local/share/icons/liquidglass/geracao.json"))
    except Exception:
        estado["icones_mtime"] = None
    r.after(30, desenhar)
    r.after(1200, vigiar)

    # Resolução da TV mudou depois do login: ajusta NO LUGAR
    # (janela/canvas/fundo novos sobre a aurora atual), sem
    # matar o processo. O vigiar_resolucao do macbook.py faz
    # execv: a janela some, o Mint aparece, e a tela renasce
    # segundos depois — exatamente o "apaga e aparece outra
    # coisa" do relato. Confirma o tamanho novo em duas
    # olhadas seguidas pra não reagir no meio da troca de
    # modo da TV; nunca no meio de um arrasto.
    _res = {"visto": None}

    def _vigiar_resolucao():
        nonlocal w, h
        try:
            atual = tamanho_tela_atual()
            if atual and atual != (w, h) \
                    and not estado["arrasto"]:
                if _res["visto"] == atual:
                    w, h = atual
                    _res["visto"] = None
                    r.geometry(f"{w}x{h}+0+0")
                    tela.configure(width=w, height=h)
                    _cache_fundo.clear()
                    desenhar()
                else:
                    _res["visto"] = atual
            else:
                _res["visto"] = None
        except Exception:
            pass
        r.after(1500, _vigiar_resolucao)

    r.after(1500, _vigiar_resolucao)
    r.mainloop()


if __name__ == "__main__":
    main()
