#!/usr/bin/env python3
"""Tela de bloqueio estilo MacBook, personalizavel em
Ajustes > Tela de Bloqueio: papel de parede, estilo/cor/tamanho do
relogio, formato da data, widgets (clima, bateria, calendario),
nome e foto do usuario, desfoque e escurecimento do fundo.
Clique ou Enter para entrar. Uso: tela-bloqueio.py [--demo segundos]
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

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
        "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]

def fonte_relogio():
    estilo = CFG.get("relogio_estilo", "classico")
    tamanho = int(CFG.get("relogio_tamanho", 96))
    if estilo == "fino":
        return ("Noto Sans", tamanho)
    if estilo == "arredondado":
        return ("Noto Sans", tamanho, "bold")
    return ("Noto Sans", tamanho, "bold")

def texto_data():
    agora = time.localtime()
    formato = CFG.get("data_formato", "completa")
    if formato == "sem_data":
        return ""
    if formato == "curta":
        return time.strftime("%d/%m/%Y")
    return (f"{DIAS[agora.tm_wday]}, {agora.tm_mday} de "
            f"{MESES[agora.tm_mon-1]}")

def widgets():
    linhas = []
    if CFG.get("widget_clima", True):
        linhas.append("🌤️  Clima — abra o app Clima pra previsão")
    if CFG.get("widget_bateria", True):
        nivel = "bateria do iPad (UTM)"
        base = "/sys/class/power_supply"
        try:
            for nome in sorted(os.listdir(base)):
                if nome.startswith("BAT"):
                    nivel = open(os.path.join(
                        base, nome, "capacity")).read().strip() + "%"
                    break
        except Exception:
            pass
        linhas.append(f"🔋  Bateria: {nivel}")
    if CFG.get("widget_calendario", True):
        evento = "nenhum evento hoje"
        try:
            caminho = os.path.expanduser(
                "~/.local/share/computador-retro/eventos.json")
            with open(caminho, encoding="utf-8") as f:
                eventos = json.load(f)
            hoje = datetime.date.today().isoformat()
            if eventos.get(hoje):
                evento = eventos[hoje][0]
        except Exception:
            pass
        linhas.append(f"📅  Hoje: {evento}")
    return linhas

def fundo(w, h):
    if not (PAPEL and Image):
        return None
    img = Image.open(PAPEL).convert("RGB")
    escala = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * escala), int(img.height * escala)),
                     Image.LANCZOS)
    x = (img.width - w) // 2; y = (img.height - h) // 2
    img = img.crop((x, y, x + w, y + h))
    if CFG.get("desfoque"):
        img = img.filter(ImageFilter.GaussianBlur(
            int(CFG["desfoque"]) / 2))
    if CFG.get("escurecer"):
        img = Image.blend(img, Image.new("RGB", (w, h), (0, 0, 0)),
                          int(CFG["escurecer"]) / 100)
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
    root = tk.Tk()
    root.title("Computador Retro")
    root.attributes("-fullscreen", True)
    root.configure(bg="#06121f")
    w = root.winfo_screenwidth(); h = root.winfo_screenheight()
    canvas = tk.Canvas(root, width=w, height=h, highlightthickness=0,
                       bg="#06121f")
    canvas.pack(fill="both", expand=True)
    refs = []
    img = fundo(w, h)
    if img is not None:
        photo = ImageTk.PhotoImage(img); refs.append(photo)
        canvas.create_image(0, 0, anchor="nw", image=photo)
    cor = CFG.get("relogio_cor", "#ffffff")
    data = texto_data()
    if data:
        canvas.create_text(w/2, h*0.14, text=data, fill=cor,
                           font=("Noto Sans", 22, "bold"))
    relogio = canvas.create_text(w/2, h*0.25, text=time.strftime("%H:%M"),
                                 fill=cor, font=fonte_relogio())
    linhas = widgets()
    if linhas:
        largura, altura = 460, 34 * len(linhas) + 24
        x0, y0 = w/2 - largura/2, h*0.40
        canvas.create_rectangle(x0, y0, x0 + largura, y0 + altura,
                                fill="#142030", outline="#3a4a63", width=1)
        for i, linha in enumerate(linhas):
            canvas.create_text(x0 + 26, y0 + 30 + i * 34, text=linha,
                               fill="white", anchor="w",
                               font=("Noto Sans", 15))
    nome = CFG.get("nome") or "Gustavo"
    cx, cy, r = w/2, h*0.74, 44
    foto = avatar(r * 2)
    if foto:
        refs.append(foto)
        canvas.create_image(cx, cy, image=foto)
        canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline="white", width=3)
    else:
        canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill="#2f7df6",
                           outline="white", width=3)
        canvas.create_text(cx, cy, text=nome[0].upper(), fill="white",
                           font=("Noto Sans", 40, "bold"))
    canvas.create_text(cx, cy + r + 34, text=nome, fill="white",
                       font=("Noto Sans", 24, "bold"))
    canvas.create_text(cx, cy + r + 72,
                       text="Clique ou pressione Enter para entrar",
                       fill="#dbeafe", font=("Noto Sans", 15))

    def tick():
        canvas.itemconfigure(relogio, text=time.strftime("%H:%M"))
        root.after(1000, tick)
    tick()

    def sair(_e=None):
        try:
            for a in [0.85, 0.65, 0.45, 0.25, 0.1]:
                root.attributes("-alpha", a); root.update(); time.sleep(0.05)
        except Exception:
            pass
        root.destroy()
    root.bind("<Button-1>", sair)
    root.bind("<Return>", sair)
    root.bind("<Escape>", sair)
    if demo:
        root.after(int(demo * 1000), sair)
    root.mainloop()

if __name__ == "__main__":
    main()
