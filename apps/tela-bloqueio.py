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

from macbook import agora as _agora_demo

def _hora():
    return _agora_demo().strftime('%H:%M')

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
                linhas.append(f"Hoje: {eventos[hoje][0]}")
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

def avatar(diametro=88):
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
    estado = {"tela": "senha" if comecar_senha else "bloqueio",
              "relogio": None, "relogio_sombra": None, "senha": None}
    nome = CFG.get("nome") or "Gustavo"
    cor = CFG.get("relogio_cor", "#ffffff")

    def _fundo(desfocar_mais=0, escurecer_mais=0):
        img = fundo(w, h, desfocar_mais, escurecer_mais)
        if img is not None:
            photo = ImageTk.PhotoImage(img); refs.append(photo)
            canvas.create_image(0, 0, anchor="nw", image=photo)

    def desenhar_bloqueio():
        """Tela 1 (bloqueio): data, relogio, widgets. SEM avatar,
        SEM nome, SEM campo de senha — isso e a outra tela."""
        estado["tela"] = "bloqueio"; estado["senha"] = None
        canvas.delete("all"); _fundo()
        data = texto_data()
        if data:
            canvas.create_text(w/2, h*0.135 + 2, text=data,
                               fill="#0a1420",
                               font=("Noto Sans", 20, "bold"))
            canvas.create_text(w/2, h*0.135, text=data, fill=cor,
                               font=("Noto Sans", 20, "bold"))
        estado["relogio_sombra"] = canvas.create_text(
            w/2, h*0.25 + 3, text=_hora(), fill="#0a1420",
            font=fonte_relogio())
        estado["relogio"] = canvas.create_text(
            w/2, h*0.25, text=_hora(), fill=cor, font=fonte_relogio())
        linhas = widgets()
        if linhas:
            largura, altura = 460, 34 * len(linhas) + 24
            x0, y0 = w/2 - largura/2, h*0.40
            from liquid import _rr
            _rr(canvas, x0, y0 + 3, x0 + largura, y0 + altura + 3, 28,
                fill="#0a1626", outline="")
            _rr(canvas, x0, y0, x0 + largura, y0 + altura, 28,
                fill="#243a5c", outline="#8fb3e8", width=1)
            for i, linha in enumerate(linhas):
                canvas.create_text(x0 + 26, y0 + 30 + i * 34, text=linha,
                                   fill="white", anchor="w",
                                   font=("Noto Sans", 15))
        from liquid import _rr
        _rr(canvas, w/2 - 232, h*0.86, w/2 + 232, h*0.86 + 40, 20,
            fill="#16283f", outline="#7ea6d8", width=1)
        canvas.create_text(w/2, h*0.86 + 20,
                           text="Clique ou pressione Enter para desbloquear",
                           fill="#eaf2ff", font=("Noto Sans", 14))

    def desenhar_senha():
        """Tela 2 (senha), separada: fundo desfocado, avatar, nome e
        campo de senha. Nada de relogio grande aqui."""
        estado["tela"] = "senha"
        estado["relogio"] = estado["relogio_sombra"] = None
        canvas.delete("all"); _fundo(desfocar_mais=14, escurecer_mais=0.28)
        cx, cy, r = w/2, h*0.24, 46
        foto = avatar(r * 2)
        canvas.create_oval(cx-r, cy-r+5, cx+r, cy+r+5, fill="#0a1420",
                           outline="")
        if foto:
            refs.append(foto)
            canvas.create_image(cx, cy, image=foto)
            canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline="white",
                               width=2)
        else:
            canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill="#2f7df6",
                               outline="white", width=2)
            canvas.create_text(cx, cy, text=nome[0].upper(), fill="white",
                               font=("Noto Sans", 46, "bold"))
        canvas.create_text(cx, cy + r + 38, text=nome, fill="#0a1420",
                           font=("Noto Sans", 25, "bold"))
        canvas.create_text(cx, cy + r + 36, text=nome, fill="white",
                           font=("Noto Sans", 25, "bold"))
        from liquid import _rr, somente_numeros
        _rr(canvas, cx - 130, cy + r + 58, cx + 130, cy + r + 102, 22,
            fill="#16283f", outline="#7ea6d8", width=1)
        senha = tk.Entry(root, show="●", font=("Noto Sans", 17),
                         relief="flat", bg="#16283f", fg="white",
                         insertbackground="white", justify="center",
                         highlightthickness=0)
        somente_numeros(senha)  # so digitos 0-9, nem colando entra letra
        canvas.create_window(cx, cy + r + 80, window=senha,
                             width=232, height=36)
        estado["senha"] = senha
        canvas.create_text(cx, cy + r + 122,
                           text="Senha só com números",
                           fill="#dbeafe", font=("Noto Sans", 13))
        # teclado numerico redondinho estilo iPhone (clicavel)
        def tecla(rotulo, coluna, linha, acao):
            tx = cx + (coluna - 1) * 92
            ty = cy + r + 172 + linha * 84
            raio_t = 33
            circulo = canvas.create_oval(
                tx - raio_t, ty - raio_t, tx + raio_t, ty + raio_t,
                fill="#22344f", outline="#7ea6d8", width=1)
            texto_t = canvas.create_text(
                tx, ty, text=rotulo, fill="white",
                font=("Noto Sans", 22 if rotulo.isdigit() else 18))
            def apertar(_e=None):
                canvas.itemconfigure(circulo, fill="#3d5a85")
                acao()
                canvas.after(140, lambda: canvas.itemconfigure(
                    circulo, fill="#22344f"))
                senha.focus_set()
            canvas.tag_bind(circulo, "<Button-1>", apertar)
            canvas.tag_bind(texto_t, "<Button-1>", apertar)
        for i, digito in enumerate("123456789"):
            tecla(digito, i % 3, i // 3,
                  lambda d=digito: senha.insert("end", d))
        tecla("⌫", 0, 3, lambda: senha.delete(
            max(len(senha.get()) - 1, 0), "end"))
        tecla("0", 1, 3, lambda: senha.insert("end", "0"))
        tecla("✓", 2, 3, sair)
        canvas.create_text(cx, h*0.95, text="Esc volta para a tela de bloqueio",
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

    def sair(_e=None):
        try:
            for a in [0.85, 0.65, 0.45, 0.25, 0.1]:
                root.attributes("-alpha", a); root.update(); time.sleep(0.05)
        except Exception:
            pass
        root.destroy()

    def tick():
        if estado["relogio"]:
            canvas.itemconfigure(estado["relogio"], text=_hora())
            canvas.itemconfigure(estado["relogio_sombra"], text=_hora())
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
        root.after(int(demo * 1000), sair)
    root.mainloop()

if __name__ == "__main__":
    main()
