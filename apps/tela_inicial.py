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
  valendo ao reabrir a Dock/próximo login;
- botão direito num ícone: Abrir / Remover da Tela de Início.

Uso: tela_inicial.py   (camada da área de trabalho, fica atrás
das janelas, da barra de menus, da Ilha e da Dock)
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from macbook import MenuVidro

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(HOME, ".config/computador-retro/tela-inicial.json")

PADRAO = [("notas", "Notas"), ("arquivos", "Arquivos"),
          ("calculadora", "Calculadora"), ("atalhos", "Atalhos"),
          ("ajustes", "Configurações"), ("biblioteca", "Biblioteca"),
          ("relogio", "Relógio"), ("galeria", "Galeria")]


def _posicao_grade(indice):
    return 150 + (indice % 6) * 176, 200 + (indice // 6) * 196


def ler():
    try:
        with open(CONF, encoding="utf-8") as f:
            dados = json.load(f)
        if isinstance(dados, dict) and isinstance(dados.get("itens"), list):
            return dados
    except Exception:
        pass
    itens = [{"chave": c, "nome": n,
              "x": _posicao_grade(i)[0], "y": _posicao_grade(i)[1]}
             for i, (c, n) in enumerate(PADRAO)]
    return {"itens": itens}


def salvar(dados):
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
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
    ocupadas = {(round(i["x"] / 176), round(i["y"] / 196))
                for i in dados["itens"]}
    indice = 0
    while (round(_posicao_grade(indice)[0] / 176),
           round(_posicao_grade(indice)[1] / 196)) in ocupadas:
        indice += 1
    x, y = _posicao_grade(indice)
    item = {"chave": chave, "nome": nome, "x": x, "y": y}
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
    Launcher). Vale ao reabrir a Dock/próximo login."""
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
    nome = f"{len(os.listdir(pasta)):02d}-inicio-{chave}.dockitem"
    if not any(chave in n for n in os.listdir(pasta)):
        with open(os.path.join(pasta, nome), "w", encoding="utf-8") as f:
            f.write("[PlankDockItemPreferences]\nLauncher=file://"
                    + desktop + "\n")
    return nome


# ------------------------------------------------------------------ UI
def main():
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
              "aviso_ate": 0, "hover": None}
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

    def _papel():
        # o papel escolhido (Ajustes/area de trabalho) vale aqui
        # tambem: antes era sempre a aurora, entao trocar o fundo
        # nao aparecia na tela inicial
        for arquivo in ("config.json", "tela-bloqueio.json"):
            try:
                with open(os.path.join(
                        HOME, ".config/computador-retro", arquivo),
                        encoding="utf-8") as f:
                    caminho = json.load(f).get("papel_parede") or ""
                caminho = os.path.expanduser(caminho)
                if caminho and os.path.isfile(caminho):
                    return caminho
            except Exception:
                pass
        return os.path.join(PROJ, "assets/papel-de-parede-aurora.jpg")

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
        regra da Dock. Desenha em 2x e reduz: canto limpo."""
        E = 2
        lado = tamanho * E
        w0, h0 = img.size
        pontos = [(int(w0 * .10), int(h0 * .10)),
                   (int(w0 * .90), int(h0 * .10)),
                   (int(w0 * .10), int(h0 * .90)),
                   (int(w0 * .90), int(h0 * .90))]
        tile = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        if all(img.getpixel(pt)[3] > 240 and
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

    def _rotulo(nome):
        """Nome embaixo do icone em PIL 2x com sombra macia
        (antes dois textos do canvas deslocados 1px, borrado
        de perto) e reticencias se passar da largura da
        coluna — nome longo nao invade o vizinho."""
        if nome in _cache_rotulo:
            return _cache_rotulo[nome]
        E = 2
        fonte = _fonte("SemiBold", 15 * E)
        medidor = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        texto = nome
        maximo = 168 * E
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
        _cache_rotulo[nome] = ph
        return ph

    _placa = {}

    def _placa_hover():
        """Placa de vidro atras do icone sob o mouse: branco
        translucido com fio de luz, raio combinando com o
        fundinho — o resto da tela fica sem vidro."""
        if "ph" not in _placa:
            E = 2
            larg, alt = 136 * E, 156 * E
            img = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle(
                [E, E, larg - E - 1, alt - E - 1],
                radius=26 * E, fill=(255, 255, 255, 34),
                outline=(255, 255, 255, 84), width=E)
            d.line([(26 * E, 2 * E), (larg - 26 * E, 2 * E)],
                   fill=(255, 255, 255, 110), width=E)
            _placa["ph"] = ImageTk.PhotoImage(
                img.resize((larg // E, alt // E), Image.LANCZOS))
        return _placa["ph"]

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

    def desenhar(aviso=""):
        refs.clear()
        estado["hover"] = None
        tela.delete("all")
        for bx, by, bloco in _fundo():
            refs.append(bloco)
            tela.create_image(bx, by, anchor="nw", image=bloco)
        for i, item in enumerate(estado["dados"]["itens"]):
            tag = f"item{i}"
            # placa de hover escondida atras do icone+nome
            placa = tela.create_image(
                item["x"], item["y"] + 14, image=_placa_hover(),
                tags=(tag, f"placa{i}"), state="hidden")
            refs.append(_placa_hover())
            tela.create_image(item["x"], item["y"],
                              image=_icone(item["chave"]),
                              tags=(tag, f"icone{i}"))
            tela.create_image(item["x"], item["y"] + 68,
                              image=_rotulo(item["nome"]),
                              tags=(tag, f"rotulo{i}"))
        texto = aviso or ("Arraste os ícones pra organizar · "
                          "clique abre o app · solte sobre a Dock "
                          "pra fixar lá")
        # encostada na Dock: nao cobre o nome de icone que
        # esteja na ultima fileira (antes cobria o da Galeria)
        tela.create_image(w // 2, h - 154,
                          image=_pilula_dica(texto),
                          tags="dica")
        refs.append(_pilula_dica(texto))

    def _item_em(x, y):
        for i in range(len(estado["dados"]["itens"]) - 1, -1, -1):
            item = estado["dados"]["itens"][i]
            if abs(x - item["x"]) <= 62 and abs(y - item["y"] + 8) <= 78:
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
            tela.itemconfigure(
                f"icone{a['i']}",
                image=_icone(item0["chave"], 100, forte=True))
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
            item["y"] = h - 260
            salvar(estado["dados"])
            desenhar(f"{item['nome']} fixado na Dock "
                     "(aparece ao reabrir a Dock)")
            return
        item["y"] = min(item["y"], h - 240)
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
        r.lower()
        r.after(700, vigiar)

    desenhar()
    estado["papel"] = _papel()
    try:
        estado["mtime"] = os.path.getmtime(CONF)
    except Exception:
        pass
    r.after(700, vigiar)
    r.mainloop()


if __name__ == "__main__":
    main()
