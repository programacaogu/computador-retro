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
import json, os, re, shutil, subprocess, sys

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
    comando = (f'python3 "{PROJ}/apps/apps_v9.py" notas')
    return adicionar("PES27", comando, icone, "#127a34")


def abrir(item):
    subprocess.Popen(item["comando"], shell=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def por_na_dock(item):
    """Cria o atalho na Dock (Plank). Vale ao reabrir a Dock/login."""
    _gerar_desktops(ler())
    pasta = os.path.join(HOME, ".config/plank/dock1/launchers")
    os.makedirs(pasta, exist_ok=True)
    existentes = sorted(os.listdir(pasta))
    numero = len(existentes)
    nome = f"{numero:02d}-launcher-{_slug(item['nome'])}.dockitem"
    with open(os.path.join(pasta, nome), "w", encoding="utf-8") as f:
        f.write("[PlankDockItemPreferences]\nLauncher=file://" +
                os.path.join(HOME, ".local/share/applications",
                             f"launcher-{_slug(item['nome'])}.desktop") + "\n")
    return nome


# ------------------------------------------------------------------ UI
def app_launcher():
    import tkinter as tk
    from tkinter import filedialog
    sys.path.insert(0, os.path.join(PROJ, "apps"))
    from liquid import _rr, BotaoPilula
    dados = ler()
    if not dados["itens"]:
        adicionar_exemplo()
        dados = ler()
    r = tk.Tk(); r.title("Launcher")
    r.geometry("1060x700+110+50"); r.configure(bg=FUNDO)
    r.minsize(760, 520)
    try:
        from macbook import semaforo
        semaforo(r, FUNDO, ao_fechar=r.destroy, ao_minimizar=r.iconify,
                 ao_maximizar=lambda: r.geometry("1180x760")).place(x=16, y=14)
    except Exception:
        pass
    tk.Label(r, text="Launcher", font=("Noto Sans", 26, "bold"),
             bg=FUNDO, fg="white").pack(pady=(20, 2))
    tk.Label(r, text="Seus ícones personalizados · clique seleciona, "
                     "dois cliques abre",
             font=("Noto Sans", 12), bg=FUNDO, fg="#8fa3c4").pack(pady=(0, 8))
    grade = tk.Frame(r, bg=FUNDO); grade.pack(fill="both", expand=True,
                                              padx=36, pady=8)
    status = tk.Label(r, text="", font=("Noto Sans", 12), bg=FUNDO,
                      fg="#aebad0")
    status.pack(pady=(2, 4))
    refs, sel = [], [0]

    def thumb(item, tamanho=72):
        if item.get("icone") and os.path.isfile(item["icone"]):
            try:
                from PIL import Image, ImageDraw, ImageTk
                img = Image.open(item["icone"]).convert("RGBA")
                img.thumbnail((tamanho, tamanho))
                tela = Image.new("RGBA", (tamanho, tamanho), (0, 0, 0, 0))
                tela.paste(img, ((tamanho - img.width) // 2,
                                 (tamanho - img.height) // 2), img)
                mascara = Image.new("L", (tamanho, tamanho), 0)
                ImageDraw.Draw(mascara).rounded_rectangle(
                    [0, 0, tamanho, tamanho], radius=20, fill=255)
                tela.putalpha(mascara)
                return ImageTk.PhotoImage(tela)
            except Exception:
                pass
        return None

    def desenhar():
        for w in grade.winfo_children():
            w.destroy()
        refs.clear()
        itens = dados["itens"]
        sel[0] = max(0, min(sel[0], max(len(itens) - 1, 0)))
        for col in range(6):
            grade.columnconfigure(col, weight=1, minsize=150)
        for i, item in enumerate(itens):
            c = tk.Canvas(grade, width=150, height=128, bg=FUNDO,
                          highlightthickness=0, bd=0, cursor="hand2")
            c.grid(row=i // 6, column=i % 6, sticky="nsew", padx=6, pady=6)
            escolhido = i == sel[0]
            _rr(c, 2, 3, 148, 126, 36,
                fill="#21365c" if escolhido else "#182842",
                outline="#7ea6d8" if escolhido else "#2e4468",
                width=2 if escolhido else 1)
            ph = thumb(item)
            if ph:
                refs.append(ph); c.create_image(75, 52, image=ph)
            else:
                _rr(c, 39, 16, 111, 88, 28, fill=item.get("cor", "#34c759"),
                    outline="")
                c.create_text(75, 52, text=item["nome"][:1].upper(),
                              fill="white", font=("Noto Sans", 30, "bold"))
            c.create_text(75, 106, text=item["nome"], fill="white",
                          font=("Noto Sans", 11, "bold"), width=140)
            c.bind("<Button-1>", lambda e, i=i: (sel.__setitem__(0, i),
                                                 desenhar()))
            c.bind("<Double-Button-1>",
                   lambda e, it=item: (abrir(it),
                                        status.config(
                                            text=f"Abrindo {it['nome']}…")))
        status.config(text=f"{len(itens)} atalho(s) · selecionado: " +
                      (itens[sel[0]]["nome"] if itens else "nenhum"))

    def formulario(item=None):
        d = tk.Toplevel(r); d.title("Atalho do Launcher")
        d.geometry("520x430"); d.configure(bg="#f2f2f7"); d.transient(r)
        tk.Label(d, text="Editar atalho" if item else "Novo atalho",
                 font=("Noto Sans", 20, "bold"), bg="#f2f2f7",
                 fg="#1d1d1f").pack(pady=(18, 8))
        campos = {}
        for rotulo, chave, valor in [
                ("Nome", "nome", item["nome"] if item else ""),
                ("Comando ou arquivo", "comando",
                 item["comando"] if item else ""),
                ("Imagem do ícone (opcional)", "icone",
                 item.get("icone", "") if item else "")]:
            tk.Label(d, text=rotulo, font=("Noto Sans", 12, "bold"),
                     bg="#f2f2f7", fg="#1d1d1f").pack(anchor="w", padx=28)
            linha = tk.Frame(d, bg="#f2f2f7"); linha.pack(fill="x", padx=28,
                                                          pady=(2, 10))
            e = tk.Entry(linha, font=("Noto Sans", 13), relief="flat",
                         bg="white", highlightthickness=1,
                         highlightbackground="#dcdce6")
            e.insert(0, valor); e.pack(side="left", fill="x", expand=True,
                                       ipady=8)
            campos[chave] = e
            if chave == "icone":
                def escolher():
                    caminho = filedialog.askopenfilename(
                        title="Escolha a imagem do ícone",
                        filetypes=[("Imagens", "*.png *.jpg *.jpeg *.webp"),
                                   ("Todos", "*.*")])
                    if caminho:
                        e.delete(0, "end"); e.insert(0, caminho)
                BotaoPilula(linha, "#f2f2f7", "Escolher…", escolher,
                            cor="#e8e8ed", fg="#1d1d1f").pack(side="left",
                                                              padx=(8, 0))
        cor = tk.StringVar(value=item.get("cor", CORES[0]) if item
                           else CORES[len(dados["itens"]) % len(CORES)])
        linha_cor = tk.Frame(d, bg="#f2f2f7"); linha_cor.pack(pady=4)
        tk.Label(linha_cor, text="Cor (sem imagem):", bg="#f2f2f7",
                 font=("Noto Sans", 12)).pack(side="left", padx=6)
        for c in CORES:
            tk.Radiobutton(linha_cor, variable=cor, value=c, bg="#f2f2f7",
                           fg=c, activebackground="#f2f2f7",
                           selectcolor="#f2f2f7").pack(side="left")
        def gravar():
            nome = campos["nome"].get().strip()
            comando = campos["comando"].get().strip()
            if not nome or not comando:
                status.config(text="Preencha nome e comando.")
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
        BotaoPilula(d, "#f2f2f7", "Salvar atalho", gravar).pack(pady=16)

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
            status.config(text=f"“{item['nome']}” vai aparecer na Dock "
                               "no próximo login/reabertura da Dock")
    for texto, cmd, cor, fg in [
            ("＋ Adicionar", lambda: formulario(), "#0a84ff", "white"),
            ("Editar / trocar ícone",
             lambda: selecionado() and formulario(selecionado()),
             "#243a5c", "white"),
            ("←", lambda: mover(-1), "#243a5c", "white"),
            ("→", lambda: mover(1), "#243a5c", "white"),
            ("Pôr na Dock", dock, "#243a5c", "white"),
            ("Remover", remover, "#5c2430", "white")]:
        BotaoPilula(barra, FUNDO, texto, cmd, cor=cor, fg=fg).pack(
            side="left", padx=5)
    r.bind("<Escape>", lambda e: r.destroy())
    desenhar()
    r.mainloop()


if __name__ == "__main__":
    if "--adicionar-exemplo" in sys.argv:
        print(adicionar_exemplo())
    elif "--listar" in sys.argv:
        print(json.dumps(ler(), ensure_ascii=False, indent=1))
    else:
        app_launcher()
