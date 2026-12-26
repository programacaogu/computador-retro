#!/usr/bin/env python3
"""Launcher do Computador Retrô (v10.5) — aba de ícones personalizados.

Pedido do Gustavo (2026-12-16): uma aba Launcher para ele colocar os
ícones dele. Aqui ele adiciona um atalho (nome + comando/arquivo),
troca o ícone por uma imagem dele, remove, reordena (← →), manda pra
Dock e cada atalho também aparece na busca do Spotlight.

Tudo fica salvo em ~/.config/computador-retro/launcher.json e as
imagens copiadas para ~/.local/share/computador-retro/launcher-icones/
(nada some se o arquivo original mudar de lugar).

Uso:
  launcher.py                      # abre a aba
  launcher.py --adicionar-exemplo  # cria o exemplo PES27 (ícone próprio)
  launcher.py --listar             # lista os atalhos salvos
"""
import json, os, re, shutil, subprocess, sys, unicodedata

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(HOME, ".config/computador-retro/launcher.json")
ICONES = os.path.join(HOME, ".local/share/computador-retro/launcher-icones")
FUNDO = "#0d1626"
CORES = ["#34c759", "#0a84ff", "#bf5af2", "#ff9f0a", "#ff375f",
         "#64d2ff", "#ffd60a", "#1d1d1f"]


def ler():
    try:
        with open(CONF, encoding="utf-8") as f:
            dados = json.load(f)
        if isinstance(dados, dict) and isinstance(dados.get("itens"), list):
            return dados
    except Exception:
        pass
    return {"itens": []}


def salvar(dados):
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    with open(CONF, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    _gerar_desktops(dados)


def _slug(nome):
    s = re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-")
    return s or "atalho"


def _gerar_desktops(dados):
    """Um .desktop por atalho: aparece em menus/busca do sistema."""
    pasta = os.path.join(HOME, ".local/share/applications")
    os.makedirs(pasta, exist_ok=True)
    for item in dados["itens"]:
        caminho = os.path.join(pasta, f"launcher-{_slug(item['nome'])}.desktop")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("[Desktop Entry]\nType=Application\n"
                    f"Name={item['nome']}\n"
                    f"Exec=sh -c '{item['comando']}'\n"
                    f"Icon={item.get('icone') or 'applications-other'}\n"
                    "Categories=Utility;\nTerminal=false\n")


def copiar_icone(origem, nome):
    os.makedirs(ICONES, exist_ok=True)
    destino = os.path.join(ICONES, _slug(nome) +
                           os.path.splitext(origem)[1].lower())
    shutil.copyfile(origem, destino)
    return destino


def adicionar(nome, comando, icone="", cor="#34c759"):
    dados = ler()
    item = {"nome": nome, "comando": comando,
            "icone": copiar_icone(icone, nome) if icone and
                     os.path.isfile(icone) else "",
            "cor": cor}
    dados["itens"] = [i for i in dados["itens"] if i["nome"] != nome]
    dados["itens"].append(item)
    salvar(dados)
    return item


def icone_exemplo_pes27():
    """Ícone personalizado de exemplo, desenhado na hora (flat, sem
    reflexo retrô, pontas bem arredondadas): bola sobre verde."""
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(ICONES, exist_ok=True)
    caminho = os.path.join(ICONES, "pes27-exemplo.png")
    s = 512
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([16, 16, s - 16, s - 16], radius=120,
                        fill=(18, 122, 52, 255))
    d.ellipse([126, 96, 386, 356], fill=(255, 255, 255, 255))
    d.polygon([(256, 176), (316, 220), (293, 292), (219, 292),
               (196, 220)], fill=(24, 24, 30, 255))
    for x, y in [(256, 96), (386, 190), (340, 330), (172, 330), (126, 190)]:
        d.line([(256, 226), (x, y)], fill=(24, 24, 30, 255), width=10)
    fonte = None
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
        if os.path.exists(p):
            fonte = ImageFont.truetype(p, 92)
            break
    d.text((256, 430), "PES27", font=fonte, fill=(255, 255, 255, 255),
           anchor="mm")
    img.save(caminho)
    return caminho


def adicionar_exemplo():
    icone = icone_exemplo_pes27()
    comando = (f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" notas')
    return adicionar("PES27", comando, icone, "#127a34")


def abrir(item):
    subprocess.Popen(item["comando"], shell=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def por_na_dock(item):
    """Cria o atalho na Dock (Plank) e registra no DockItems: a
    Dock aberta percebe e o ícone aparece na hora. Antes o
    arquivo ficava órfão fora do settings e nunca aparecia, e
    cada clique criava outro .dockitem duplicado (anti-bug
    2026-12-26 noite)."""
    _gerar_desktops(ler())
    pasta = os.path.join(HOME, ".config/plank/dock1/launchers")
    os.makedirs(pasta, exist_ok=True)
    existentes = sorted(os.listdir(pasta))
    slug = _slug(item["nome"])
    nome = next((n for n in existentes
                 if n.endswith(f"-launcher-{slug}.dockitem")), None)
    if nome is None:
        numeros = [int(n.split("-", 1)[0]) for n in existentes
                   if n.split("-", 1)[0].isdigit()]
        nome = (f"{(max(numeros) + 1) if numeros else 0:02d}"
                f"-launcher-{slug}.dockitem")
        with open(os.path.join(pasta, nome), "w", encoding="utf-8") as f:
            f.write("[PlankDockItemPreferences]\nLauncher=file://" +
                    os.path.join(HOME, ".local/share/applications",
                                 f"launcher-{slug}.desktop") + "\n")
    try:
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        import dock_vidro
        dock_vidro.registrar_na_dock(nome)
    except Exception:
        pass
    return nome


# ------------------------------------------------------------------ UI
def app_launcher():
    import tkinter as tk
    from macbook import (abrir_arquivo, salvar_arquivo)
    sys.path.insert(0, os.path.join(PROJ, "apps"))
    from liquid import BotaoPilula
    from macbook import (_fonte_menu, _quebrar_fonte, menu_contexto,
                         tema_tk)
    dados = ler()
    if not dados["itens"]:
        adicionar_exemplo()
        dados = ler()
    r = tk.Tk(); r.title("Launcher")
    r.geometry("1060x700"); r.configure(bg=FUNDO)
    r.minsize(760, 520)
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(r, w=1060, h=700)
    except Exception:
        pass
    try:
        from macbook import semaforo
        semaforo(r, FUNDO, ao_fechar=r.destroy, ao_minimizar=r.iconify,
                 ao_maximizar=lambda: r.geometry("1180x760")).place(x=16, y=14)
    except Exception:
        pass
    tk.Label(r, text="Launcher", font=("Noto Sans", 26, "bold"),
             bg=FUNDO, fg="white").pack(pady=(18, 2))
    tk.Label(r, text="Seus ícones personalizados · Ctrl+F buscar · Esc limpar",
             font=("Noto Sans", 12), bg=FUNDO, fg="#8fa3c4").pack(pady=(0, 8))

    # --- busca em pilula de vidro escuro (polimento 2026-12-25) ---
    # Antes: retangulo quadrado e clicar/digitar nao entrava sem
    # WM (o placeholder ficava e o Esc fechava a janela). Agora
    # pilula desenhada em PIL 3x com lupa, anel azul no foco, X
    # pra limpar e foco forçado na janela antes do campo.
    busca_estado = {"foco": False, "foto": None}
    pilula = tk.Canvas(r, width=400, height=42, bg=FUNDO,
                       highlightthickness=0, bd=0, cursor="xterm")
    pilula.pack(pady=(0, 4))
    busca = tk.Entry(pilula, font=("Noto Sans", 13), relief="flat",
                     bg="#1d2f4d", fg="#8fa3c4", justify="left",
                     insertbackground="white", highlightthickness=0,
                     bd=0)
    busca.insert(0, "Buscar")
    janela_busca = pilula.create_window(44, 21, window=busca,
                                        anchor="w", width=312,
                                        height=26)

    def _termo():
        t = busca.get().strip()
        return "" if t == "Buscar" else t

    def desenhar_busca():
        from PIL import Image, ImageDraw, ImageTk
        E, W, H = 3, 400, 42
        focado = busca_estado["foco"]
        im = Image.new("RGB", (W * E, H * E), (13, 22, 38))
        d = ImageDraw.Draw(im, "RGBA")
        caixa = [1 * E, 1 * E, (W - 1) * E - 1, (H - 1) * E - 1]
        masc = Image.new("L", im.size, 0)
        ImageDraw.Draw(masc).rounded_rectangle(
            caixa, radius=20 * E, fill=255)
        grad = Image.new("RGB", im.size)
        gd = ImageDraw.Draw(grad)
        topo, base = (33, 52, 84), (25, 41, 68)
        for y in range(H * E):
            t = y / max(1, H * E - 1)
            gd.line([(0, y), (W * E, y)], fill=tuple(
                round(topo[i] + (base[i] - topo[i]) * t)
                for i in range(3)))
        im.paste(grad, (0, 0), masc)
        d = ImageDraw.Draw(im, "RGBA")
        d.line([(24 * E, 2 * E), ((W - 24) * E, 2 * E)],
               fill=(255, 255, 255, 52), width=E)
        d.rounded_rectangle(
            caixa, radius=20 * E,
            outline=(10, 132, 255, 255) if focado
            else (62, 88, 132, 255), width=round(1.6 * E) if focado
            else E)
        # lupa desenhada, centrada na pilula
        cx, cy, raio = 25, H / 2, 7
        cor = (190, 205, 228, 255)
        d.ellipse(((cx - raio) * E, (cy - raio) * E,
                   (cx + raio) * E, (cy + raio) * E),
                  outline=cor, width=round(2 * E))
        d.line([(cx + 5) * E, (cy + 5) * E, (cx + 10) * E,
                (cy + 10) * E], fill=cor, width=round(2.2 * E))
        if _termo():
            # X pra limpar, circulo discreto igual ao MacBook
            xx = W - 24
            d.ellipse([(xx - 9) * E, (cy - 9) * E, (xx + 9) * E,
                       (cy + 9) * E], fill=(255, 255, 255, 46))
            for dx, dy in ((-3.4, -3.4), (3.4, 3.4)):
                d.line([(xx + dx) * E, (cy + dy) * E,
                        (xx - dx) * E, (cy - dy) * E],
                       fill=(220, 230, 245, 255),
                       width=round(1.8 * E))
        foto = ImageTk.PhotoImage(im.resize((W, H), Image.LANCZOS))
        busca_estado["foto"] = foto
        pilula.delete("pilula")
        pilula.create_image(0, 0, anchor="nw", image=foto,
                            tags="pilula")
        pilula.tag_lower("pilula")

    def _sem_acento(texto):
        return "".join(c for c in unicodedata.normalize("NFD", texto)
                       if not unicodedata.combining(c)).lower()

    def _visiveis():
        t = _sem_acento(_termo())
        return [(i, item) for i, item in enumerate(dados["itens"])
                if not t or t in _sem_acento(item["nome"])]
    grade = tk.Frame(r, bg=FUNDO); grade.pack(fill="both", expand=True,
                                              padx=30, pady=8)
    status = tk.Label(r, text="", font=("Noto Sans", 12), bg=FUNDO,
                      fg="#aebad0")
    status.pack(pady=(2, 4))
    refs, sel, hover = [], [0], [None]
    cartoes, menu_atual = {}, [None]

    def _rgb(cor):
        try:
            return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))
        except Exception:
            return (52, 199, 89)

    def _tile(d, im, cx, topo, item, tam=78):
        """Fundinho branco do iPad com o desenho certo dentro:
        imagem recortada no squircle ou cor com play desenhado."""
        from PIL import Image, ImageDraw
        E = 3
        x1, y1 = (cx - tam / 2) * E, topo * E
        x2, y2 = (cx + tam / 2) * E, (topo + tam) * E
        # sombra suave sob o tile
        sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [x1, y1 + 3 * E, x2, y2 + 3 * E], radius=20 * E,
            fill=(0, 0, 0, 90))
        from PIL import ImageFilter
        im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(3 * E)))
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle([x1, y1, x2, y2], radius=20 * E,
                            fill=(255, 255, 255, 255),
                            outline=(205, 212, 224, 255), width=E)
        img = None
        if item.get("icone") and os.path.isfile(item["icone"]):
            try:
                img = Image.open(item["icone"]).convert("RGBA")
            except Exception:
                img = None
        if img is not None:
            # cobre o tile inteiro, recortado no mesmo raio
            lado = (tam - 12) * E
            escala = max(lado / img.width, lado / img.height)
            img = img.resize((max(1, round(img.width * escala)),
                              max(1, round(img.height * escala))),
                             Image.LANCZOS)
            recorte = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
            recorte.paste(img, ((lado - img.width) // 2,
                                (lado - img.height) // 2), img)
            masc = Image.new("L", (lado, lado), 0)
            ImageDraw.Draw(masc).rounded_rectangle(
                [0, 0, lado - 1, lado - 1], radius=16 * E, fill=255)
            im.paste(recorte, (int(x1 + 6 * E), int(y1 + 6 * E)),
                     masc)
            d = ImageDraw.Draw(im, "RGBA")
            d.rounded_rectangle([x1, y1, x2, y2], radius=20 * E,
                                outline=(0, 0, 0, 36), width=E)
        else:
            # sem imagem: cor do atalho recuada no fundinho branco,
            # play desenhado (nada de inicial nem emoji)
            cor = _rgb(item.get("cor", "#34c759"))
            m = 7 * E
            masc = Image.new("L", im.size, 0)
            ImageDraw.Draw(masc).rounded_rectangle(
                [x1 + m, y1 + m, x2 - m, y2 - m], radius=15 * E,
                fill=255)
            # reaplica o degradê só dentro do recorte
            grad = Image.new("RGBA", im.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(grad)
            for yy in range(int(y1 + m), int(y2 - m)):
                t = (yy - y1 - m) / max(1, (y2 - y1 - 2 * m))
                tom = tuple(round(min(255, c * (1.14 - 0.22 * t)))
                            for c in cor)
                gd.line([(x1 + m, yy), (x2 - m, yy)],
                        fill=tom + (255,))
            im.paste(grad, (0, 0), masc)
            d = ImageDraw.Draw(im, "RGBA")
            px, py = cx * E, (topo + tam / 2) * E
            d.polygon([(px - 9 * E, py - 13 * E),
                       (px - 9 * E, py + 13 * E),
                       (px + 14 * E, py)], fill=(255, 255, 255, 255))
        return d

    def _cartao(item, escolhido, em_cima):
        from PIL import Image, ImageDraw, ImageTk
        E, W, H = 3, 152, 142
        im = Image.new("RGBA", (W * E, H * E), (13, 22, 38, 255))
        caixa = [2 * E, 2 * E, (W - 2) * E - 1, (H - 2) * E - 1]
        masc = Image.new("L", im.size, 0)
        ImageDraw.Draw(masc).rounded_rectangle(
            caixa, radius=24 * E, fill=255)
        if escolhido:
            topo, base = (38, 66, 112), (27, 49, 88)
        elif em_cima:
            topo, base = (34, 57, 95), (25, 43, 72)
        else:
            topo, base = (26, 44, 76), (20, 35, 62)
        grad = Image.new("RGBA", im.size)
        gd = ImageDraw.Draw(grad)
        for y in range(H * E):
            t = y / max(1, H * E - 1)
            gd.line([(0, y), (W * E, y)], fill=tuple(
                round(topo[i] + (base[i] - topo[i]) * t)
                for i in range(3)) + (255,))
        im.paste(grad, (0, 0), masc)
        d = ImageDraw.Draw(im, "RGBA")
        d.line([(26 * E, 3 * E), ((W - 26) * E, 3 * E)],
               fill=(255, 255, 255, 56), width=E)
        d.rounded_rectangle(
            caixa, radius=24 * E,
            outline=(126, 166, 216, 255) if escolhido
            else (53, 80, 124, 255),
            width=round(1.8 * E) if escolhido else E)
        d = _tile(d, im, W / 2, 13, item)
        # nome em até 2 linhas medidas na fonte, com reticências:
        # antes vazava pra fora do cartão e cortava na borda
        fonte = _fonte_menu("SemiBold", 13 * E)
        linhas = _quebrar_fonte(d, item["nome"], fonte, 132 * E)
        y = 104
        for linha in linhas:
            caixa_txt = d.textbbox((0, 0), linha, font=fonte)
            larg = caixa_txt[2] - caixa_txt[0]
            d.text(((W * E - larg) / 2 - caixa_txt[0],
                    y * E - caixa_txt[1]), linha, font=fonte,
                   fill=(255, 255, 255, 255))
            y += 17
        return ImageTk.PhotoImage(
            im.convert("RGB").resize((W, H), Image.LANCZOS))

    def _pintar(i):
        # redesenha so o cartao (redesenhar a grade no hover
        # destruia o canvas sob o mouse e entrava em loop
        # Enter/Leave, apagando os cartoes da foto)
        if i not in cartoes:
            return
        c, item = cartoes[i]
        ph = _cartao(item, i == sel[0], i == hover[0])
        c._foto = ph
        c.delete("cartao")
        c.create_image(0, 0, anchor="nw", image=ph, tags="cartao")

    def _hover(i, saindo=None):
        anterior = hover[0]
        if saindo is not None and anterior != saindo:
            return
        if anterior == i:
            return
        hover[0] = i
        if anterior is not None:
            _pintar(anterior)
        if i is not None:
            _pintar(i)

    def desenhar():
        for w in grade.winfo_children():
            w.destroy()
        refs.clear(); cartoes.clear()
        visiveis = _visiveis()
        if visiveis and sel[0] not in [i for i, _ in visiveis]:
            sel[0] = visiveis[0][0]
        for col in range(6):
            grade.columnconfigure(col, weight=1, minsize=152)
        if not visiveis:
            tk.Label(grade, text="Nenhum atalho com esse nome",
                     font=("Noto Sans", 17, "bold"), bg=FUNDO,
                     fg="#dbe5f5").grid(row=0, column=0, columnspan=6,
                                        pady=(90, 4))
            tk.Label(grade,
                     text="Confira a busca ou adicione um atalho novo",
                     font=("Noto Sans", 12), bg=FUNDO,
                     fg="#8fa3c4").grid(row=1, column=0, columnspan=6)
        for pos, (i, item) in enumerate(visiveis):
            c = tk.Canvas(grade, width=152, height=142, bg=FUNDO,
                          highlightthickness=0, bd=0, cursor="hand2")
            c.grid(row=pos // 6, column=pos % 6, sticky="n",
                   padx=5, pady=5)
            ph = _cartao(item, i == sel[0], i == hover[0])
            refs.append(ph)
            c._foto = ph
            c.create_image(0, 0, anchor="nw", image=ph, tags="cartao")
            cartoes[i] = (c, item)
            c.bind("<Button-1>", lambda e, i=i: (
                sel.__setitem__(0, i), desenhar()))
            c.bind("<Double-Button-1>",
                   lambda e, it=item: (abrir(it),
                                        status.config(
                                            text=f"Abrindo {it['nome']}…")))
            c.bind("<Enter>", lambda e, i=i: _hover(i))
            c.bind("<Leave>", lambda e, i=i: _hover(None, saindo=i))
            c.bind("<Button-3>",
                   lambda e, i=i, it=item: _menu_cartao(e, i, it))
        if visiveis:
            n = len(visiveis)
            status.config(
                text=f"{n} atalho{'s' if n != 1 else ''} · "
                     "selecionado: " + dados["itens"][sel[0]]["nome"])
        else:
            status.config(text="Nenhum atalho com esse nome")
        desenhar_busca()

    def _menu_cartao(e, i, item):
        sel[0] = i
        desenhar()
        m = menu_contexto(r, [
            ("Abrir", lambda: (abrir(item), status.config(
                text=f"Abrindo {item['nome']}…"))),
            ("Editar / trocar ícone", lambda: formulario(item)),
            None,
            ("Mover para a esquerda", lambda: mover(-1)),
            ("Mover para a direita", lambda: mover(1)),
            ("Pôr na Dock", dock),
            None,
            ("Remover", remover),
        ])
        menu_atual[0] = m
        m.tk_popup(e.x_root, e.y_root)

    def formulario(item=None):
        d = tk.Toplevel(r); d.title("Atalho do Launcher")
        d.geometry("540x540"); d.configure(bg="#f5f5f7")
        d.transient(r)
        try:
            from macbook import semaforo as _sem
            _sem(d, "#f5f5f7", ao_fechar=d.destroy).place(x=14, y=12)
        except Exception:
            pass
        cab = tk.Frame(d, bg="#f5f5f7"); cab.pack(pady=(26, 4))
        previa = tk.Canvas(cab, width=72, height=72, bg="#f5f5f7",
                           highlightthickness=0, bd=0)
        previa.pack(side="left", padx=(0, 14))
        textos = tk.Frame(cab, bg="#f5f5f7"); textos.pack(side="left")
        tk.Label(textos, text="Editar atalho" if item else "Novo atalho",
                 font=("Noto Sans", 21, "bold"), bg="#f5f5f7",
                 fg="#1d1d1f").pack(anchor="w")
        tk.Label(textos, text="Ele aparece aqui, na busca e na Dock",
                 font=("Noto Sans", 12), bg="#f5f5f7",
                 fg="#6e6e73").pack(anchor="w", pady=(2, 0))
        campos, pilulas_campo = {}, {}
        cor = tk.StringVar(value=item.get("cor", CORES[0]) if item
                           else CORES[len(dados["itens"]) % len(CORES)])

        def desenhar_previa():
            from PIL import Image, ImageDraw, ImageTk
            E, W = 3, 72
            im = Image.new("RGBA", (W * E, W * E), (245, 245, 247, 255))
            falso = {"nome": campos.get("nome").get()
                     if "nome" in campos else "",
                     "icone": campos.get("icone").get().strip()
                     if "icone" in campos else "",
                     "cor": cor.get()}
            if falso["icone"] and not os.path.isfile(falso["icone"]):
                falso["icone"] = ""
            _tile(ImageDraw.Draw(im, "RGBA"), im, W / 2, 2, falso,
                  tam=68)
            foto = ImageTk.PhotoImage(
                im.convert("RGB").resize((W, W), Image.LANCZOS))
            previa._foto = foto
            previa.delete("all")
            previa.create_image(0, 0, anchor="nw", image=foto)

        def campo(rotulo, chave, valor, com_escolher=False):
            tk.Label(d, text=rotulo, font=("Noto Sans", 12, "bold"),
                     bg="#f5f5f7", fg="#1d1d1f").pack(anchor="w",
                                                      padx=32,
                                                      pady=(10, 4))
            linha = tk.Frame(d, bg="#f5f5f7")
            linha.pack(fill="x", padx=32)
            larg = 330 if com_escolher else 476
            pil = tk.Canvas(linha, width=larg, height=42,
                            bg="#f5f5f7", highlightthickness=0, bd=0,
                            cursor="xterm")
            pil.pack(side="left")
            e = tk.Entry(pil, font=("Noto Sans", 13), relief="flat",
                         bg="white", fg="#1d1d1f",
                         insertbackground="#1d1d1f",
                         highlightthickness=0, bd=0)
            e.insert(0, valor)
            pil.create_window(16, 21, window=e, anchor="w",
                              width=larg - 32, height=26)
            campos[chave] = e
            pilulas_campo[chave] = (pil, larg)
            e.bind("<FocusIn>", lambda _e: desenhar_campo(chave, True))
            e.bind("<FocusOut>",
                   lambda _e: desenhar_campo(chave, False))
            e.bind("<KeyRelease>", lambda _e: desenhar_previa())
            pil.bind("<Button-1>", lambda _e, e=e: (
                d.focus_force(), e.focus_set(),
                e.after(10, e.focus_force)))
            e.bind("<Button-1>", lambda _e, e=e: (
                d.focus_force(), e.after(10, e.focus_force)))
            desenhar_campo(chave, False)
            if com_escolher:
                def escolher():
                    caminho = abrir_arquivo(
                        title="Escolha a imagem do ícone",
                        filetypes=[("Imagens", "*.png *.jpg *.jpeg *.webp"),
                                   ("Todos", "*.*")])
                    if caminho:
                        e.delete(0, "end"); e.insert(0, caminho)
                        desenhar_previa()
                BotaoPilula(linha, "#f5f5f7", "Escolher…", escolher,
                            cor="#e8e8ed", fg="#1d1d1f").pack(
                                side="left", padx=(10, 0))
            return e

        def desenhar_campo(chave, focado, erro=False):
            from PIL import Image, ImageDraw, ImageTk
            pil, larg = pilulas_campo[chave]
            E, H = 3, 42
            im = Image.new("RGB", (larg * E, H * E), (245, 245, 247))
            dr = ImageDraw.Draw(im, "RGBA")
            caixa = [1 * E, 1 * E, (larg - 1) * E - 1, (H - 1) * E - 1]
            dr.rounded_rectangle(caixa, radius=13 * E,
                                 fill=(255, 255, 255, 255),
                                 outline=(255, 59, 48, 255) if erro
                                 else (10, 132, 255, 255) if focado
                                 else (210, 210, 218, 255),
                                 width=round(1.8 * E) if focado or erro
                                 else E)
            foto = ImageTk.PhotoImage(
                im.resize((larg, H), Image.LANCZOS))
            pil._foto = foto
            pil.delete("fundo")
            pil.create_image(0, 0, anchor="nw", image=foto,
                             tags="fundo")
            pil.tag_lower("fundo")

        campo("Nome", "nome", item["nome"] if item else "")
        campo("Comando ou arquivo", "comando",
              item["comando"] if item else "")
        campo("Imagem do ícone (opcional)", "icone",
              item.get("icone", "") if item else "", com_escolher=True)
        tk.Label(d, text="Cor (sem imagem)",
                 font=("Noto Sans", 12, "bold"), bg="#f5f5f7",
                 fg="#1d1d1f").pack(anchor="w", padx=32, pady=(14, 6))
        linha_cor = tk.Frame(d, bg="#f5f5f7"); linha_cor.pack(anchor="w",
                                                              padx=32)
        swatches = {}

        def desenhar_swatches():
            from PIL import Image, ImageDraw, ImageTk
            E, W = 3, 38
            for c in CORES:
                im = Image.new("RGBA", (W * E, W * E),
                               (245, 245, 247, 255))
                dr = ImageDraw.Draw(im, "RGBA")
                cx = W / 2
                if cor.get() == c:
                    dr.ellipse([(cx - 17) * E, (cx - 17) * E,
                                (cx + 17) * E, (cx + 17) * E],
                               outline=(10, 132, 255, 255),
                               width=round(2.2 * E))
                dr.ellipse([(cx - 13) * E, (cx - 13) * E,
                            (cx + 13) * E, (cx + 13) * E],
                           fill=_rgb(c) + (255,),
                           outline=(0, 0, 0, 40), width=E)
                if cor.get() == c:
                    dr.line([(cx - 6) * E, cx * E, (cx - 1.5) * E,
                             (cx + 5) * E], fill=(255, 255, 255, 255),
                            width=round(2.4 * E))
                    dr.line([(cx - 1.5) * E, (cx + 5) * E,
                             (cx + 7) * E, (cx - 5.5) * E],
                            fill=(255, 255, 255, 255),
                            width=round(2.4 * E))
                foto = ImageTk.PhotoImage(
                    im.convert("RGB").resize((W, W), Image.LANCZOS))
                cv = swatches[c]
                cv._foto = foto
                cv.delete("all")
                cv.create_image(0, 0, anchor="nw", image=foto)

        for c in CORES:
            cv = tk.Canvas(linha_cor, width=38, height=38,
                           bg="#f5f5f7", highlightthickness=0, bd=0,
                           cursor="hand2")
            cv.pack(side="left", padx=3)
            swatches[c] = cv
            cv.bind("<Button-1>", lambda _e, c=c: (
                cor.set(c), desenhar_swatches(), desenhar_previa()))
        desenhar_swatches()
        aviso = tk.Label(d, text="", font=("Noto Sans", 12),
                         bg="#f5f5f7", fg="#d70015")
        aviso.pack(pady=(10, 0))

        def gravar():
            nome = campos["nome"].get().strip()
            comando = campos["comando"].get().strip()
            faltando = [k for k, v in (("nome", nome),
                                       ("comando", comando)) if not v]
            for chave in ("nome", "comando"):
                desenhar_campo(chave, False, erro=chave in faltando)
            if faltando:
                aviso.config(text="Preencha nome e comando.")
                campos[faltando[0]].focus_set()
                return
            if item:
                dados["itens"].remove(item)
            icone = campos["icone"].get().strip()
            novo = {"nome": nome, "comando": comando,
                    "icone": copiar_icone(icone, nome)
                    if icone and os.path.isfile(icone) and
                    os.path.abspath(icone) != os.path.abspath(
                        item.get("icone", "")) else
                    (item.get("icone", "") if item else ""),
                    "cor": cor.get()}
            dados["itens"].append(novo); salvar(dados)
            sel[0] = len(dados["itens"]) - 1
            d.destroy(); desenhar()
            status.config(text=f"Atalho “{nome}” salvo no Launcher")
        linha_botoes = tk.Frame(d, bg="#f5f5f7")
        linha_botoes.pack(pady=(6, 22))
        BotaoPilula(linha_botoes, "#f5f5f7", "Cancelar", d.destroy,
                    cor="#e8e8ed", fg="#1d1d1f").pack(side="left",
                                                      padx=6)
        BotaoPilula(linha_botoes, "#f5f5f7", "Salvar atalho",
                    gravar).pack(side="left", padx=6)
        desenhar_previa()
        # centrado sobre a janela, cantos recortados igual diálogo
        r.update_idletasks()
        x = r.winfo_rootx() + (r.winfo_width() - 540) // 2
        y = r.winfo_rooty() + (r.winfo_height() - 540) // 2
        d.geometry(f"540x540+{max(x, 16)}+{max(y, 44)}")
        try:
            from macbook import flutuar_arredondado as _flutuar
            _flutuar(d, raio=22, posicao="manter", w=540, h=540)
        except Exception:
            pass
        d.bind("<Escape>", lambda _e: d.destroy())
        for e in campos.values():
            e.bind("<Return>", lambda _e: gravar())
        d.focus_force()
        campos["nome"].focus_set()
        campos["nome"].after(10, campos["nome"].focus_force)
        campos["nome"].icursor("end")

    barra = tk.Frame(r, bg=FUNDO); barra.pack(pady=(4, 18))

    def selecionado():
        return dados["itens"][sel[0]] if dados["itens"] else None

    def remover():
        item = selecionado()
        if item:
            dados["itens"].remove(item); salvar(dados); desenhar()
            status.config(text=f"“{item['nome']}” removido do Launcher.")

    def mover(delta):
        i, j = sel[0], sel[0] + delta
        if 0 <= j < len(dados["itens"]):
            dados["itens"][i], dados["itens"][j] = \
                dados["itens"][j], dados["itens"][i]
            sel[0] = j; salvar(dados); desenhar()

    def dock():
        item = selecionado()
        if item:
            por_na_dock(item)
            status.config(text=f"“{item['nome']}” agora está na Dock")

    def botao_chevron(sentido, comando):
        # setinha desenhada: o glifo de seta da fonte virava
        # quadradinho no botão (foto antes 12:22)
        cv = tk.Canvas(barra, width=52, height=42, bg=FUNDO,
                       highlightthickness=0, bd=0, cursor="hand2")
        estado_cv = {"foto": None}

        def desenhar_cv(em_cima=False, apertado=False):
            from PIL import Image, ImageDraw, ImageTk
            E, W, H = 3, 52, 42
            im = Image.new("RGB", (W * E, H * E), (13, 22, 38))
            dr = ImageDraw.Draw(im, "RGBA")
            cor = (52, 78, 122) if apertado else \
                (45, 68, 108) if em_cima else (36, 58, 92)
            dr.rounded_rectangle(
                [1 * E, 1 * E, (W - 1) * E - 1, (H - 2) * E - 1],
                radius=20 * E, fill=cor + (255,),
                outline=(255, 255, 255, 36), width=E)
            cx, cy = W / 2, H / 2
            dr.line([(cx - sentido * 4) * E, (cy - 8) * E,
                     (cx + sentido * 5) * E, cy * E,
                     (cx - sentido * 4) * E, (cy + 8) * E],
                    fill=(255, 255, 255, 255), width=round(2.6 * E),
                    joint="curve")
            foto = ImageTk.PhotoImage(
                im.resize((W, H), Image.LANCZOS))
            estado_cv["foto"] = foto
            cv.delete("all")
            cv.create_image(0, 0, anchor="nw", image=foto)
        desenhar_cv()
        cv.bind("<Enter>", lambda _e: desenhar_cv(em_cima=True))
        cv.bind("<Leave>", lambda _e: desenhar_cv())
        cv.bind("<Button-1>", lambda _e: (desenhar_cv(apertado=True),
                                          comando()))
        cv.bind("<ButtonRelease-1>",
                lambda _e: desenhar_cv(em_cima=True))
        return cv

    BotaoPilula(barra, FUNDO, "+ Adicionar",
                lambda: formulario()).pack(side="left", padx=5)
    BotaoPilula(barra, FUNDO, "Editar / trocar ícone",
                lambda: selecionado() and formulario(selecionado()),
                cor="#243a5c").pack(side="left", padx=5)
    botao_chevron(-1, lambda: mover(-1)).pack(side="left", padx=5)
    botao_chevron(1, lambda: mover(1)).pack(side="left", padx=5)
    BotaoPilula(barra, FUNDO, "Pôr na Dock", dock,
                cor="#243a5c").pack(side="left", padx=5)
    BotaoPilula(barra, FUNDO, "Remover", remover,
                cor="#5c2430").pack(side="left", padx=5)

    def navegar(delta):
        indices = [i for i, _ in _visiveis()]
        if indices:
            pos = indices.index(sel[0]) if sel[0] in indices else 0
            pos = max(0, min(len(indices) - 1, pos + delta))
            sel[0] = indices[pos]
            desenhar()

    def abrir_selecionado():
        item = selecionado()
        if item:
            abrir(item)
            status.config(text=f"Abrindo {item['nome']}…")

    def _seta(delta):
        if delta in (-1, 1) and r.focus_get() == busca and _termo():
            return
        navegar(delta)

    def _extremo(delta):
        if r.focus_get() == busca and _termo():
            return
        navegar(delta)
    r.bind("<Left>", lambda e: _seta(-1))
    r.bind("<Right>", lambda e: _seta(1))
    r.bind("<Up>", lambda e: _seta(-6))
    r.bind("<Down>", lambda e: _seta(6))
    r.bind("<Home>", lambda e: _extremo(-len(dados["itens"])))
    r.bind("<End>", lambda e: _extremo(len(dados["itens"])))
    r.bind("<Prior>", lambda e: navegar(-18))
    r.bind("<Next>", lambda e: navegar(18))
    r.bind("<Return>", lambda e: abrir_selecionado())

    def _esc(_e=None):
        m = menu_atual[0]
        if m is not None and getattr(m, "_janela", None) is not None:
            return "break"  # Esc fecha o menu, nao o Launcher
        if _termo():
            busca.delete(0, "end"); busca.insert(0, "Buscar")
            busca.config(fg="#8fa3c4")
            r.focus_set(); desenhar()
        else:
            r.destroy()
        return "break"
    r.bind("<Escape>", _esc)
    busca.bind("<Escape>", _esc)

    def _focar_busca(_e=None):
        r.focus_force()
        busca.focus_set()
        busca.after(10, busca.focus_force)
        if busca.get() == "Buscar":
            busca.delete(0, "end"); busca.config(fg="white")
        elif busca.get():
            busca.selection_range(0, "end"); busca.icursor("end")
        return "break"
    for _seq in ("<Control-f>", "<Command-f>"):
        r.bind(_seq, _focar_busca)
        busca.bind(_seq, _focar_busca)

    def _buscou(e=None):
        if e is not None and e.keysym in (
                "Left", "Right", "Up", "Down", "Prior", "Next",
                "Home", "End", "Return", "KP_Enter", "Escape"):
            return
        desenhar()
    busca.bind("<KeyRelease>", _buscou)
    busca.bind("<FocusIn>", lambda e: (
        busca_estado.update(foco=True),
        busca.delete(0, "end"), busca.config(fg="white"),
        desenhar_busca()) if busca.get() == "Buscar" else (
        busca_estado.update(foco=True), desenhar_busca()))
    busca.bind("<FocusOut>", lambda e: (
        busca_estado.update(foco=False),
        busca.insert(0, "Buscar"), busca.config(fg="#8fa3c4"),
        desenhar_busca()) if not busca.get().strip() else (
        busca_estado.update(foco=False), desenhar_busca()))

    def _clique_busca(e):
        if _termo() and e.x > 356:
            busca.delete(0, "end")
            busca.config(fg="white")
            desenhar()
        _focar_busca()
    pilula.bind("<Button-1>", _clique_busca)
    busca.bind("<Button-1>", lambda _e: _focar_busca())
    desenhar()
    r.focus_force()
    r.mainloop()

if __name__ == "__main__":
    if "--adicionar-exemplo" in sys.argv:
        print(adicionar_exemplo())
    elif "--listar" in sys.argv:
        print(json.dumps(ler(), ensure_ascii=False, indent=1))
    else:
        app_launcher()
