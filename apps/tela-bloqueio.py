#!/usr/bin/env python3
"""Bloqueio e senha em DUAS telas separadas (v10.6, pedido do Gustavo).

1) Tela de bloqueio: so papel de parede, data, relogio grande e
   widgets. Clique/Enter desliza para a tela de senha.
2) Tela de senha (separada): fundo desfocado/escurecido, avatar,
   nome e campo de senha SO COM NUMEROS (letra nao entra, nem
   colando), com teclado numerico redondinho estilo iPhone para
   clicar. Esc volta para a tela de bloqueio.
Personalizavel em Ajustes > Tela de Bloqueio.
Uso: tela-bloqueio.py [--demo segundos] [--login|--senha]
"""
import datetime, json, os, sys, time
import tkinter as tk

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
except Exception:
    Image = None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import configuracoes
    CFG = configuracoes.ler_bloqueio()
    CONFIG = {}
    try:
        with open(os.path.expanduser(
                "~/.config/computador-retro/config.json"),
                encoding="utf-8") as f:
            CONFIG = json.load(f)
    except Exception:
        pass
    PAPEL = configuracoes.papel_parede_atual(CONFIG, CFG)
except Exception:
    CFG, PAPEL = {}, None

from macbook import agora as _agora_demo, formatar_hora
try:
    import usuarios as _usuarios
except Exception:
    _usuarios = None

def _hora():
    # formato de Ajustes > Data e Hora (24/12h), sem segundos
    # no relogio grande, igual ao MacBook
    return formatar_hora(_agora_demo(), segundos=False)

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
        "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]

def fonte_relogio():
    estilo = CFG.get("relogio_estilo", "classico")
    tamanho = int(CFG.get("relogio_tamanho", 108))
    if estilo == "arredondado":
        return ("Noto Sans", tamanho, "bold")
    # classico/fino: relogio grande e fino, como no MacBook
    return ("Noto Sans", tamanho)

def texto_data():
    agora = _agora_demo().timetuple()
    formato = CFG.get("data_formato", "completa")
    if formato == "sem_data":
        return ""
    if formato == "curta":
        return _agora_demo().strftime("%d/%m/%Y")
    return (f"{DIAS[agora.tm_wday].capitalize()}, {agora.tm_mday} de "
            f"{MESES[agora.tm_mon-1]}")

def widgets():
    linhas = []
    # sem dado real, sem widget (nada de placeholder na tela)
    if CFG.get("widget_bateria", True):
        nivel = "do aparelho"
        base = "/sys/class/power_supply"
        try:
            for nome in sorted(os.listdir(base)):
                if nome.startswith("BAT"):
                    nivel = open(os.path.join(
                        base, nome, "capacity")).read().strip() + "%"
                    break
        except Exception:
            pass
        if nivel != "do aparelho":
            linhas.append(f"Bateria: {nivel}")
    if CFG.get("widget_calendario", True):
        evento = "nenhum evento hoje"
        try:
            caminho = os.path.expanduser(
                "~/.local/share/computador-retro/eventos.json")
            with open(caminho, encoding="utf-8") as f:
                eventos = json.load(f)
            hoje = datetime.date.today().isoformat()
            if eventos.get(hoje):
                primeiro = eventos[hoje][0]
                if isinstance(primeiro, dict):
                    primeiro = primeiro.get("titulo") or ""
                linhas.append(f"Hoje: {primeiro}")
        except Exception:
            pass
    return linhas

def fundo(w, h, desfocar_mais=0, escurecer_mais=0):
    if not (PAPEL and Image):
        return None
    img = Image.open(PAPEL).convert("RGB")
    escala = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * escala), int(img.height * escala)),
                     Image.LANCZOS)
    x = (img.width - w) // 2; y = (img.height - h) // 2
    img = img.crop((x, y, x + w, y + h))
    desfoque = int(CFG.get("desfoque") or 0) / 2 + desfocar_mais
    if desfoque:
        img = img.filter(ImageFilter.GaussianBlur(desfoque))
    escurecer = int(CFG.get("escurecer") or 0) / 100 + escurecer_mais
    if escurecer:
        img = Image.blend(img, Image.new("RGB", (w, h), (0, 0, 0)),
                          min(escurecer, 0.85))
    # degradê suave embaixo (e um toque em cima), como no MacBook,
    # para data/relógio/nome lerem bem sobre qualquer papel de parede
    sombra = Image.new("L", (1, h), 0)
    px = sombra.load()
    for yy in range(h):
        t = yy / max(h - 1, 1)
        base = 70 * max(0.0, (t - 0.55) / 0.45) ** 1.5
        topo = 36 * max(0.0, (0.22 - t) / 0.22)
        px[0, yy] = int(min(255, base + topo))
    img = Image.composite(Image.new("RGB", (w, h), (4, 10, 20)), img,
                          sombra.resize((w, h)))
    return img

def avatar(diametro=88, usuario=None):
    foto = ""
    if usuario is not None and _usuarios is not None:
        foto = _usuarios.foto_caminho(usuario)
    if not foto:
        foto = os.path.expanduser(CFG.get("foto") or "")
    if foto and os.path.isfile(foto) and Image:
        img = Image.open(foto).convert("RGB")
        lado = min(img.size)
        img = img.crop(((img.width - lado) // 2, (img.height - lado) // 2,
                        (img.width + lado) // 2, (img.height + lado) // 2))
        img = img.resize((diametro, diametro), Image.LANCZOS)
        mascara = Image.new("L", (diametro, diametro), 0)
        ImageDraw.Draw(mascara).ellipse([0, 0, diametro, diametro], fill=255)
        img.putalpha(mascara)
        return ImageTk.PhotoImage(img)
    return None


# ---- vidro desenhado em PIL (cache: nada redesenha por tecla) ----
_CACHE_VIDRO = {}


def _rgb(cor):
    cor = (cor or "#2f7df6").lstrip("#")
    return tuple(int(cor[i:i + 2], 16) for i in (0, 2, 4))


def _mistura(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _gradiente_vertical(largura, altura, topo, base):
    faixa = Image.new("RGB", (1, altura))
    px = faixa.load()
    for y in range(altura):
        px[0, y] = _mistura(topo, base, y / max(altura - 1, 1))
    return faixa.resize((largura, altura))


def _vidro(chave, desenhar):
    if chave not in _CACHE_VIDRO:
        _CACHE_VIDRO[chave] = ImageTk.PhotoImage(desenhar())
    return _CACHE_VIDRO[chave]


def pilula_vidro(largura, altura, estado="normal", raio=None,
                 plano=False):
    """Pílula Liquid Glass: gradiente, fio de luz no topo, sombra macia.
    Devolve imagem com 10px de respiro pra sombra (centrar no canvas)."""
    def desenhar():
        e, pad = 3, 10
        W, H = (largura + 2 * pad) * e, (altura + 2 * pad) * e
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        caixa = [pad * e, pad * e, W - pad * e, H - pad * e]
        r_px = (altura // 2 if raio is None else raio) * e
        sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [caixa[0], caixa[1] + 4 * e, caixa[2], caixa[3] + 4 * e],
            r_px, fill=(2, 8, 18, 110))
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(5 * e)))
        if plano:
            # interior chapado = cor exata do Entry, sem retangulo
            cores = {"erro": (58, 36, 46), "foco": (33, 54, 82),
                     "normal": (29, 48, 73)}
            topo = base = cores.get(estado, cores["normal"])
            borda = ((255, 150, 140, 220) if estado == "erro" else
                     (190, 220, 255, 235) if estado == "foco" else
                     (150, 190, 235, 190))
        elif estado == "erro":
            topo, base, borda = (74, 42, 52), (46, 28, 40), (255, 150, 140, 220)
        elif estado == "foco":
            topo, base, borda = (44, 66, 102), (26, 42, 68), (190, 220, 255, 235)
        else:
            topo, base, borda = (38, 58, 90), (24, 40, 64), (150, 190, 235, 190)
        corpo = _gradiente_vertical(W, H, topo, base).convert("RGBA")
        corpo.putalpha(232)
        mascara = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mascara).rounded_rectangle(caixa, r_px, fill=255)
        img.paste(corpo, (0, 0), mascara)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle(caixa, r_px, outline=borda, width=e)
        # fio de luz só no topo, como vidro (sem gloss velho)
        if r_px >= altura * e // 2:
            d.arc([caixa[0] + e, caixa[1] + e, caixa[2] - e, caixa[3] - e],
                  195, 345, fill=(255, 255, 255, 90), width=e)
        else:
            d.line([caixa[0] + r_px, caixa[1] + e,
                    caixa[2] - r_px, caixa[1] + e],
                   fill=(255, 255, 255, 70), width=e)
        return img.resize((largura + 2 * pad, altura + 2 * pad),
                          Image.LANCZOS)
    return _vidro(("pilula", largura, altura, estado, raio, plano),
                  desenhar)


def disco_vidro(raio, estado="normal"):
    """Tecla redonda de vidro do teclado numérico (3 estados em cache)."""
    def desenhar():
        e, pad = 3, 8
        lado = (raio * 2 + 2 * pad) * e
        img = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        caixa = [pad * e, pad * e, lado - pad * e, lado - pad * e]
        sombra = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).ellipse(
            [caixa[0], caixa[1] + 3 * e, caixa[2], caixa[3] + 3 * e],
            fill=(2, 8, 18, 100))
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(4 * e)))
        if estado == "apertado":
            topo, base, borda = (96, 140, 200), (62, 98, 152), (210, 232, 255, 240)
        elif estado == "hover":
            topo, base, borda = (58, 86, 128), (38, 60, 94), (190, 220, 255, 230)
        else:
            topo, base, borda = (46, 70, 108), (30, 48, 76), (150, 190, 235, 185)
        corpo = _gradiente_vertical(lado, lado, topo, base).convert("RGBA")
        corpo.putalpha(228)
        mascara = Image.new("L", (lado, lado), 0)
        ImageDraw.Draw(mascara).ellipse(caixa, fill=255)
        img.paste(corpo, (0, 0), mascara)
        d = ImageDraw.Draw(img)
        d.ellipse(caixa, outline=borda, width=e)
        d.arc([caixa[0] + e, caixa[1] + e, caixa[2] - e, caixa[3] - e],
              200, 340, fill=(255, 255, 255, 85), width=e)
        return img.resize((raio * 2 + 2 * pad, raio * 2 + 2 * pad),
                          Image.LANCZOS)
    return _vidro(("disco", raio, estado), desenhar)


def avatar_pessoa(cor, diametro):
    """Avatar sem foto: pessoa desenhada (cabeça + ombros), SEM inicial,
    igual aos Ajustes. Gradiente da cor do usuário + anel fino + sombra."""
    def desenhar():
        e, pad = 3, 10
        lado = (diametro + 2 * pad) * e
        img = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        caixa = [pad * e, pad * e, lado - pad * e, lado - pad * e]
        sombra = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).ellipse(
            [caixa[0], caixa[1] + 5 * e, caixa[2], caixa[3] + 5 * e],
            fill=(2, 8, 18, 120))
        img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(6 * e)))
        base = _rgb(cor)
        corpo = _gradiente_vertical(
            lado, lado, _mistura(base, (255, 255, 255), 0.28),
            _mistura(base, (0, 0, 0), 0.18)).convert("RGBA")
        mascara = Image.new("L", (lado, lado), 0)
        ImageDraw.Draw(mascara).ellipse(caixa, fill=255)
        img.paste(corpo, (0, 0), mascara)
        # pessoa branca suave recortada pelo círculo
        pessoa = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        dp = ImageDraw.Draw(pessoa)
        cx = lado / 2
        r_cabeca = diametro * e * 0.19
        cy_cabeca = pad * e + diametro * e * 0.38
        dp.ellipse([cx - r_cabeca, cy_cabeca - r_cabeca,
                    cx + r_cabeca, cy_cabeca + r_cabeca],
                   fill=(255, 255, 255, 242))
        dp.ellipse([cx - diametro * e * 0.34,
                    pad * e + diametro * e * 0.60,
                    cx + diametro * e * 0.34,
                    pad * e + diametro * e * 1.22],
                   fill=(255, 255, 255, 242))
        pessoa.putalpha(Image.composite(
            pessoa.getchannel("A"), Image.new("L", (lado, lado), 0),
            mascara))
        img.alpha_composite(pessoa)
        d = ImageDraw.Draw(img)
        d.ellipse(caixa, outline=(255, 255, 255, 215), width=2 * e)
        d.arc([caixa[0] + 2 * e, caixa[1] + 2 * e,
               caixa[2] - 2 * e, caixa[3] - 2 * e],
              200, 340, fill=(255, 255, 255, 70), width=e)
        return img.resize((diametro + 2 * pad, diametro + 2 * pad),
                          Image.LANCZOS)
    return _vidro(("avatar", cor, diametro), desenhar)


def main():
    demo = 0
    if "--demo" in sys.argv:
        demo = float(sys.argv[sys.argv.index("--demo") + 1])
    comecar_senha = "--login" in sys.argv or "--senha" in sys.argv
    root = tk.Tk()
    root.title("Computador Retro")
    root.attributes("-fullscreen", True)
    try:
        root.config(cursor="left_ptr")
    except Exception:
        pass
    root.configure(bg="#06121f")
    w = root.winfo_screenwidth(); h = root.winfo_screenheight()
    canvas = tk.Canvas(root, width=w, height=h, highlightthickness=0,
                       bg="#06121f")
    canvas.pack(fill="both", expand=True)
    refs = []
    fundos = {}  # fundo desfocado em cache: Esc/trocar usuário não
    # re-desfoca 1920x1200 de novo (leve pro Core 2 Duo/UTM SE)
    estado = {"tela": "senha" if comecar_senha else "bloqueio",
              "relogio": None, "relogio_sombra": None, "senha": None,
              "erro": None, "campo_pilula": None, "relogio_texto": ""}
    # usuarios de verdade: quem esta selecionado na tela de senha
    lista_usuarios = []
    selecionado = {"id": None}
    if _usuarios is not None:
        try:
            lista_usuarios = _usuarios.listar()
            selecionado["id"] = _usuarios.atual()["id"]
        except Exception:
            lista_usuarios = []

    def usuario_selecionado():
        for u in lista_usuarios:
            if u["id"] == selecionado["id"]:
                return u
        return lista_usuarios[0] if lista_usuarios else None

    nome = CFG.get("nome") or "Gustavo"
    cor = CFG.get("relogio_cor", "#ffffff")

    def _fundo(desfocar_mais=0, escurecer_mais=0):
        chave = (desfocar_mais, escurecer_mais)
        if chave not in fundos:
            img = fundo(w, h, desfocar_mais, escurecer_mais)
            fundos[chave] = ImageTk.PhotoImage(img) if img else None
        if fundos[chave] is not None:
            canvas.create_image(0, 0, anchor="nw", image=fundos[chave])

    def _limpar():
        # campo antigo morre de verdade (sem fantasma/acúmulo) e as
        # fotos da tela anterior saem da memória
        if estado["senha"] is not None:
            try:
                estado["senha"].destroy()
            except Exception:
                pass
            estado["senha"] = None
        refs.clear()
        canvas.delete("all")

    def desenhar_bloqueio():
        """Tela 1 (bloqueio): data, relogio, widgets. SEM avatar,
        SEM nome, SEM campo de senha — isso e a outra tela."""
        estado["tela"] = "bloqueio"
        _limpar(); _fundo()
        data = texto_data()
        if data:
            # sombra macia de 1px (antes 2-3px preto duro = crescent)
            canvas.create_text(w/2, h*0.135 + 1, text=data,
                               fill="#16283f",
                               font=("Noto Sans", 20, "bold"))
            canvas.create_text(w/2, h*0.135, text=data, fill=cor,
                               font=("Noto Sans", 20, "bold"))
        estado["relogio_texto"] = _hora()
        estado["relogio_sombra"] = canvas.create_text(
            w/2, h*0.25 + 2, text=estado["relogio_texto"],
            fill="#16283f", font=fonte_relogio())
        estado["relogio"] = canvas.create_text(
            w/2, h*0.25, text=estado["relogio_texto"], fill=cor,
            font=fonte_relogio())
        linhas = widgets()
        if linhas:
            largura, altura = 460, 38 * len(linhas) + 20
            x0, y0 = w/2 - largura/2, h*0.40
            if Image:
                canvas.create_image(w/2, y0 + altura/2,
                                    image=pilula_vidro(largura, altura, raio=24))
            else:
                from liquid import _rr
                _rr(canvas, x0, y0, x0 + largura, y0 + altura, 24,
                    fill="#243a5c", outline="#8fb3e8", width=1)
            for i, linha in enumerate(linhas):
                if i:
                    canvas.create_line(x0 + 24, y0 + 10 + i * 38,
                                       x0 + largura - 24, y0 + 10 + i * 38,
                                       fill="#5b7ca8")
                canvas.create_text(x0 + 26, y0 + 29 + i * 38, text=linha,
                                   fill="white", anchor="w",
                                   font=("Noto Sans", 15))
        # pílula de vidro medida no texto (antes largura fixa com sobra)
        aviso = "Clique ou pressione Enter para desbloquear"
        try:
            import tkinter.font as tkfont
            largura_aviso = tkfont.Font(
                family="Noto Sans", size=14).measure(aviso) + 52
        except Exception:
            largura_aviso = 464
        if Image:
            canvas.create_image(w/2, h*0.86 + 21,
                                image=pilula_vidro(largura_aviso, 42))
        else:
            from liquid import _rr
            _rr(canvas, w/2 - largura_aviso/2, h*0.86,
                w/2 + largura_aviso/2, h*0.86 + 42, 21,
                fill="#16283f", outline="#7ea6d8", width=1)
        canvas.create_text(w/2, h*0.86 + 21, text=aviso,
                           fill="#eaf2ff", font=("Noto Sans", 14))

    def desenhar_senha():
        """Tela 2 (senha), separada: fundo desfocado, avatar, nome e
        campo de senha. Nada de relogio grande aqui."""
        estado["tela"] = "senha"
        estado["relogio"] = estado["relogio_sombra"] = None
        _limpar(); _fundo(desfocar_mais=14, escurecer_mais=0.28)
        cx, cy, r = w/2, h*0.24, 48
        usuario = usuario_selecionado()
        nome = usuario["nome"] if usuario else nome
        foto = avatar(r * 2, usuario)
        if foto:
            refs.append(foto)
            canvas.create_oval(cx-r, cy-r+4, cx+r, cy+r+4,
                               fill="#0d1c30", outline="")
            canvas.create_image(cx, cy, image=foto)
            canvas.create_oval(cx-r, cy-r, cx+r, cy+r,
                               outline="#eaf2ff", width=2)
        elif Image:
            # pessoa desenhada, SEM inicial (igual aos Ajustes)
            canvas.create_image(
                cx, cy, image=avatar_pessoa(
                    (usuario or {}).get("cor", "#2f7df6"), r * 2))
        else:
            canvas.create_oval(cx-r, cy-r, cx+r, cy+r,
                               fill=(usuario or {}).get("cor", "#2f7df6"),
                               outline="#eaf2ff", width=2)
        canvas.create_text(cx, cy + r + 41, text=nome, fill="#16283f",
                           font=("Noto Sans", 25, "bold"))
        canvas.create_text(cx, cy + r + 40, text=nome, fill="white",
                           font=("Noto Sans", 25, "bold"))
        from liquid import _rr, somente_numeros
        # campo alinhado com a largura do teclado (256px), vidro com
        # estado de foco/erro; o Entry mora dentro, sem canto quadrado
        y_campo = cy + r + 88
        if Image:
            estado["campo_pilula"] = canvas.create_image(
                cx, y_campo, image=pilula_vidro(256, 48, plano=True), tags="campo")
        else:
            estado["campo_pilula"] = None
            _rr(canvas, cx - 128, y_campo - 24, cx + 128, y_campo + 24,
                24, fill="#16283f", outline="#7ea6d8", width=1)
        senha = tk.Entry(root, show="●", font=("Noto Sans", 17),
                         relief="flat", bg="#1d3049", fg="white",
                         insertbackground="white", insertwidth=2,
                         justify="center", highlightthickness=0,
                         cursor="xterm")
        somente_numeros(senha)  # so digitos 0-9, nem colando entra letra
        canvas.create_window(cx, y_campo, window=senha,
                             width=232, height=40, tags="campo")
        estado["senha"] = senha

        def _campo_estado(nome_estado):
            try:
                senha.config(bg={"erro": "#3a242e", "foco": "#213652"}.get(
                    nome_estado, "#1d3049"))
            except Exception:
                pass
            if estado["campo_pilula"] is not None and Image:
                try:
                    canvas.itemconfigure(
                        estado["campo_pilula"],
                        image=pilula_vidro(256, 48, nome_estado, plano=True))
                except Exception:
                    pass
        estado["campo_estado"] = _campo_estado
        senha.bind("<FocusIn>", lambda _e: _campo_estado("foco"))
        senha.bind("<FocusOut>", lambda _e: _campo_estado("normal"))
        senha.bind("<Button-1>",
                   lambda _e: senha.after(10, senha.focus_force))
        estado["erro"] = canvas.create_text(
            cx, cy + r + 130, text="Senha só com números",
            fill="#dbeafe", font=("Noto Sans", 13))
        # teclado numerico redondinho estilo iPhone (clicavel), vidro
        # com hover/apertado em cache; ⌫ e ✓ desenhados (glifo era miudo)
        def tecla(rotulo, coluna, linha, acao):
            tx = cx + (coluna - 1) * 92
            ty = cy + r + 180 + linha * 84
            raio_t = 36
            if Image:
                circulo = canvas.create_image(
                    tx, ty, image=disco_vidro(raio_t))
            else:
                circulo = canvas.create_oval(
                    tx - raio_t, ty - raio_t, tx + raio_t, ty + raio_t,
                    fill="#22344f", outline="#7ea6d8", width=1)
            itens = [circulo]
            if rotulo == "apagar":
                itens.append(canvas.create_polygon(
                    tx - 15, ty, tx - 6, ty - 10, tx + 15, ty - 10,
                    tx + 15, ty + 10, tx - 6, ty + 10,
                    fill="", outline="white", width=2, joinstyle="round"))
                itens.append(canvas.create_line(
                    tx - 1, ty - 5, tx + 9, ty + 5, fill="white",
                    width=2, capstyle="round"))
                itens.append(canvas.create_line(
                    tx + 9, ty - 5, tx - 1, ty + 5, fill="white",
                    width=2, capstyle="round"))
            elif rotulo == "confirmar":
                itens.append(canvas.create_line(
                    tx - 11, ty + 1, tx - 3, ty + 9, tx + 13, ty - 9,
                    fill="white", width=3, capstyle="round",
                    joinstyle="round"))
            else:
                itens.append(canvas.create_text(
                    tx, ty, text=rotulo, fill="white",
                    font=("Noto Sans", 23)))

            def _trocar(nome_estado):
                if Image:
                    try:
                        canvas.itemconfigure(
                            circulo, image=disco_vidro(raio_t, nome_estado))
                    except Exception:
                        pass
            def apertar(_e=None):
                _trocar("apertado")
                acao()
                # ✓ certo destroi a janela: nada de focus depois disso
                try:
                    if not root.winfo_exists():
                        return
                except Exception:
                    return
                canvas.after(140, lambda: _trocar("normal"))
                try:
                    senha.focus_set()
                except Exception:
                    pass
            for item in itens:
                canvas.tag_bind(item, "<Button-1>", apertar)
                canvas.tag_bind(item, "<Enter>", lambda _e: (
                    _trocar("hover"),
                    canvas.config(cursor="hand2")))
                canvas.tag_bind(item, "<Leave>", lambda _e: (
                    _trocar("normal"),
                    canvas.config(cursor="left_ptr")))
        for i, digito in enumerate("123456789"):
            tecla(digito, i % 3, i // 3,
                  lambda d=digito: senha.insert("end", d))
        tecla("apagar", 0, 3, lambda: senha.delete(
            max(len(senha.get()) - 1, 0), "end"))
        tecla("0", 1, 3, lambda: senha.insert("end", "0"))
        tecla("confirmar", 2, 3, sair)
        if len(lista_usuarios) > 1:
            # trocar de usuario aqui mesmo, num cartao de vidro:
            # avatar-pessoa + nome de cada um, clicou seleciona
            y_sel = min(max(cy + r + 180 + 3 * 84 + 86, h * 0.84),
                        h - 96)
            largura = len(lista_usuarios) * 116
            if Image:
                canvas.create_image(
                    cx, y_sel - 4,
                    image=pilula_vidro(max(largura + 44, 300), 148, raio=24))
            canvas.create_text(cx, y_sel - 56, text="Entrar como",
                               fill="#dbeafe", font=("Noto Sans", 13))
            for i, u in enumerate(lista_usuarios):
                ux = cx - largura / 2 + 58 + i * 116
                escolhido = u["id"] == selecionado["id"]
                foto_u = avatar(54, u)
                if foto_u:
                    refs.append(foto_u)
                    circulo = canvas.create_image(ux, y_sel, image=foto_u)
                    anel = canvas.create_oval(
                        ux - 28, y_sel - 28, ux + 28, y_sel + 28,
                        outline="white" if escolhido else "#7ea6d8",
                        width=3 if escolhido else 1)
                    itens = [circulo, anel]
                elif Image:
                    circulo = canvas.create_image(
                        ux, y_sel,
                        image=avatar_pessoa(u.get("cor", "#2f7df6"), 54))
                    itens = [circulo]
                    if escolhido:
                        itens.append(canvas.create_oval(
                            ux - 31, y_sel - 31, ux + 31, y_sel + 31,
                            outline="white", width=3))
                else:
                    circulo = canvas.create_oval(
                        ux - 27, y_sel - 27, ux + 27, y_sel + 27,
                        fill=u.get("cor", "#2f7df6"),
                        outline="white" if escolhido else "#7ea6d8",
                        width=3 if escolhido else 1)
                    itens = [circulo]
                rotulo = canvas.create_text(
                    ux, y_sel + 46, text=u["nome"],
                    fill="white" if escolhido else "#b9c9de",
                    font=("Noto Sans", 13,
                          "bold" if escolhido else "normal"))
                itens.append(rotulo)
                def escolher(_e=None, uid=u["id"]):
                    selecionado["id"] = uid
                    desenhar_senha()
                for item in itens:
                    canvas.tag_bind(item, "<Button-1>", escolher)
                    canvas.tag_bind(
                        item, "<Enter>",
                        lambda _e: canvas.config(cursor="hand2"))
                    canvas.tag_bind(
                        item, "<Leave>",
                        lambda _e: canvas.config(cursor="left_ptr"))
        canvas.create_text(cx, h*0.95,
                           text="Esc volta para a tela de bloqueio",
                           fill="#b9c9de", font=("Noto Sans", 12))
        senha.focus_set()
        senha.bind("<Return>", lambda e: sair())
        senha.bind("<Escape>", lambda e: desenhar_bloqueio())

    def desbloquear(_e=None):
        # desliza: a tela de bloqueio sobe e some, entra a de senha
        if estado["tela"] != "bloqueio":
            return
        for passo in range(1, 9):
            canvas.move("all", 0, -h // 14)
            root.update(); time.sleep(0.022)
        desenhar_senha()

    def sair(_e=None, verificar=True):
        if verificar and _usuarios is not None and lista_usuarios:
            usuario = usuario_selecionado()
            digitada = estado["senha"].get() if estado["senha"] else ""
            if not _usuarios.verificar(usuario["id"], digitada):
                if estado["erro"]:
                    canvas.itemconfigure(
                        estado["erro"], text="Senha incorreta",
                        fill="#ffb3ab")
                # erro visivel: campo vermelho e tremidinha curta,
                # volta exato pro lugar (so visual)
                if estado.get("campo_estado"):
                    estado["campo_estado"]("erro")
                for dx in (-8, 8, -6, 6, -3, 3, 0):
                    canvas.move("campo", dx, 0)
                    root.update(); time.sleep(0.03)
                    canvas.move("campo", -dx, 0)
                if estado.get("campo_estado"):
                    estado["campo_estado"]("foco")
                if estado["senha"]:
                    estado["senha"].delete(0, "end")
                    estado["senha"].focus_set()
                return
            if usuario["id"] != _usuarios.atual()["id"]:
                # entra como o outro: guarda as coisas do atual e
                # traz as dele antes de abrir a area de trabalho
                try:
                    _usuarios.trocar(usuario["id"], digitada)
                except ValueError:
                    return
        try:
            for a in [0.85, 0.65, 0.45, 0.25, 0.1]:
                root.attributes("-alpha", a); root.update(); time.sleep(0.05)
        except Exception:
            pass
        root.destroy()
        os._exit(0)

    def tick():
        # so redesenha quando o minuto vira (nada por segundo)
        if estado["relogio"]:
            agora = _hora()
            if agora != estado["relogio_texto"]:
                estado["relogio_texto"] = agora
                canvas.itemconfigure(estado["relogio"], text=agora)
                canvas.itemconfigure(estado["relogio_sombra"], text=agora)
        root.after(1000, tick)

    def clique(_e=None):
        if estado["tela"] == "bloqueio":
            desbloquear()
    def enter(_e=None):
        if estado["tela"] == "bloqueio":
            desbloquear()
    def esc(_e=None):
        if estado["tela"] == "senha":
            desenhar_bloqueio()
        else:
            sair()
    root.bind("<Button-1>", clique)
    root.bind("<Return>", enter)
    root.bind("<Escape>", esc)
    if comecar_senha:
        desenhar_senha()
    else:
        desenhar_bloqueio()
    tick()
    if demo:
        root.after(int(demo * 1000), lambda: sair(verificar=False))
    root.mainloop()

if __name__ == "__main__":
    main()
