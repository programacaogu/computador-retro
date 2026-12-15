#!/usr/bin/env python3
"""Tela de bloqueio estilo MacBook: aurora, relogio, usuario.
Clique ou Enter para entrar. Uso: tela-bloqueio.py [--demo segundos]
"""
import os, sys, time
import tkinter as tk

try:
    from PIL import Image, ImageTk
except Exception:
    Image = None

def wallpaper_path():
    for p in [os.path.expanduser("~/Pictures/papel-de-parede-aurora.jpg"),
              os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "assets", "papel-de-parede-aurora-1890.jpg")]:
        if os.path.exists(p):
            return p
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
    canvas = tk.Canvas(root, width=w, height=h, highlightthickness=0, bg="#06121f")
    canvas.pack(fill="both", expand=True)
    photo = None
    wp = wallpaper_path()
    if wp and Image:
        img = Image.open(wp).convert("RGB")
        # cobre a tela sem distorcer (corta o excesso)
        scale = max(w / img.width, h / img.height)
        img = img.resize((int(img.width * scale), int(img.height * scale)),
                         Image.LANCZOS)
        x = (img.width - w) // 2; y = (img.height - h) // 2
        img = img.crop((x, y, x + w, y + h))
        photo = ImageTk.PhotoImage(img)
        canvas.create_image(0, 0, anchor="nw", image=photo)
    dias = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
            "sexta-feira", "sábado", "domingo"]
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
             "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    agora = time.localtime()
    data = f"{dias[agora.tm_wday]}, {agora.tm_mday} de {meses[agora.tm_mon-1]}"
    canvas.create_text(w/2, h*0.16, text=data, fill="white",
                       font=("Noto Sans", 22, "bold"))
    relogio = canvas.create_text(w/2, h*0.27, text=time.strftime("%H:%M"),
                                 fill="white", font=("Noto Sans", 96, "bold"))
    # avatar + nome, como no Mac
    cx, cy, r = w/2, h*0.72, 44
    canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill="#2f7df6", outline="white", width=3)
    canvas.create_text(cx, cy, text="G", fill="white", font=("Noto Sans", 40, "bold"))
    canvas.create_text(cx, cy + r + 34, text="Gustavo", fill="white",
                       font=("Noto Sans", 24, "bold"))
    canvas.create_text(cx, cy + r + 72, text="Clique ou pressione Enter para entrar",
                       fill="#dbeafe", font=("Noto Sans", 15))

    def tick():
        canvas.itemconfigure(relogio, text=time.strftime("%H:%M"))
        root.after(1000, tick)
    tick()

    def sair(_e=None):
        # fade suave de saida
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
