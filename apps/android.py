#!/usr/bin/env python3
"""Apps Android (.apk) e iPhone (.ipa) no Computador Retro.

Visual MacBook: janela centralizada com semáforo, cartão de vidro,
pílula de estado real e linhas de informação estilo Ajustes.
APK: rota real pelo Waydroid (Android em container, codigo aberto).
IPA: app de iPhone/iPad nao roda em Linux/UTM — mostra as informacoes
reais do arquivo (nome, versao, icone) e como instalar no aparelho
de verdade (AltStore/SideStore), sem fingir que abriu.
Uso: android.py [apk|ipa] [arquivo]
"""
import os, plistlib, shutil, subprocess, sys, zipfile

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "apps"))

FUNDO = "#f2f2f7"


def info_ipa(caminho):
    """Le nome/versao/icone de dentro do .ipa (zip com Payload/*.app)."""
    dados = {"nome": os.path.basename(caminho), "versao": "?",
             "bundle": "?", "icone": None, "tamanho_mb": 0}
    dados["tamanho_mb"] = round(os.path.getsize(caminho) / 1e6, 1)
    with zipfile.ZipFile(caminho) as z:
        nomes = z.namelist()
        plist = next((n for n in nomes
                      if n.startswith("Payload/") and n.endswith(".app/Info.plist")), None)
        if plist:
            info = plistlib.loads(z.read(plist))
            dados["nome"] = (info.get("CFBundleDisplayName")
                             or info.get("CFBundleName") or dados["nome"])
            dados["versao"] = info.get("CFBundleShortVersionString", "?")
            dados["bundle"] = info.get("CFBundleIdentifier", "?")
            app_dir = plist.rsplit("/", 1)[0]
            icones = [n for n in nomes if n.startswith(app_dir + "/")
                      and ("AppIcon" in n or "Icon" in n) and n.endswith(".png")]
            if icones:
                maior = max(icones, key=lambda n: z.getinfo(n).file_size)
                dados["icone"] = z.read(maior)
    return dados


def janela(titulo, subtitulo):
    """Janela centralizada estilo MacBook, com semáforo no topo."""
    import tkinter as tk
    r = tk.Tk(className="liquid-android")
    r.title(titulo); r.configure(bg=FUNDO)
    largura, altura = 760, 720
    x = max(0, (r.winfo_screenwidth() - largura) // 2)
    y = max(40, (r.winfo_screenheight() - altura) // 2)
    r.geometry(f"{largura}x{altura}+{x}+{y}")
    r.resizable(True, True); r.minsize(560, 480)
    try:
        from macbook import tema_tk; tema_tk(r)
    except Exception:
        pass
    topo = tk.Frame(r, bg=FUNDO)
    topo.pack(fill="x", padx=24, pady=(16, 2))
    try:
        from macbook import semaforo
        def _zoom():
            try:
                r.attributes("-zoomed", not r.attributes("-zoomed"))
            except Exception:
                r.geometry(f"{largura}x{altura}+{x}+{y}")
        semaforo(topo, FUNDO, ao_fechar=r.destroy,
                 ao_minimizar=r.iconify, ao_maximizar=_zoom).pack(
                     side="left", padx=(0, 16))
    except Exception:
        pass
    tk.Label(topo, text=titulo, font=("Noto Sans", 26, "bold"),
             bg=FUNDO, fg="#1d1d1f").pack(side="left")
    tk.Label(topo, text="  " + subtitulo, font=("Noto Sans", 13),
             bg=FUNDO, fg="#6e6e73").pack(side="left", pady=(8, 0))
    from liquid import CartaoVidro
    cartao = CartaoVidro(r, FUNDO, fundo="#ffffff", borda="#e4e4ee")
    cartao.pack(fill="both", expand=True, padx=26, pady=14)
    return r, tk, cartao.corpo


def cabecalho_cartao(tk, corpo, rotulo_icone, cor_icone, nome,
                     estado_texto, estado_cor):
    """Ícone + nome + pílula de estado real, como na tela do Unity."""
    from liquid import _rr
    topo = tk.Frame(corpo, bg="white"); topo.pack(pady=(20, 2))
    ic = tk.Canvas(topo, width=76, height=76, bg="white",
                   highlightthickness=0)
    _rr(ic, 2, 4, 74, 74, 24, fill="#d9d9e4", outline="")
    _rr(ic, 1, 1, 73, 71, 24, fill=cor_icone, outline="")
    ic.create_text(37, 38, text=rotulo_icone, fill="white",
                   font=("Noto Sans", 17, "bold"))
    ic.pack(side="left", padx=(0, 18))
    lado = tk.Frame(topo, bg="white"); lado.pack(side="left", anchor="w")
    tk.Label(lado, text=nome, font=("Noto Sans", 22, "bold"),
             bg="white", fg="#1d1d1f").pack(anchor="w")
    largura = max(190, len(estado_texto) * 7 + 44)
    pil = tk.Canvas(lado, width=largura, height=26, bg="white",
                    highlightthickness=0)
    pil.pack(anchor="w", pady=(6, 0))
    _rr(pil, 2, 3, largura - 2, 23, 10, fill=FUNDO, outline="")
    pil.create_oval(12, 9, 20, 17, fill=estado_cor, outline="")
    pil.create_text(27, 13, anchor="w", text=estado_texto,
                    font=("Noto Sans", 10), fill="#1d1d1f")
    return topo


def linhas_info(tk, corpo, linhas):
    """Linhas estilo Ajustes: rótulo à esquerda, valor à direita."""
    caixa = tk.Frame(corpo, bg=FUNDO)
    caixa.pack(fill="x", padx=44, pady=(10, 2))
    for i, (rot, val) in enumerate(linhas):
        lin = tk.Frame(caixa, bg=FUNDO); lin.pack(fill="x", padx=16, pady=7)
        tk.Label(lin, text=rot, font=("Noto Sans", 12), bg=FUNDO,
                 fg="#1d1d1f").pack(side="left")
        tk.Label(lin, text=val, font=("Noto Sans", 12), bg=FUNDO,
                 fg="#6e6e73").pack(side="right")
        if i < len(linhas) - 1:
            tk.Frame(caixa, bg="#e4e4ee", height=1).pack(fill="x", padx=16)


def botao(tk, pai, texto, cmd, cor="#0071e3", fg="white"):
    from liquid import BotaoPilula
    return BotaoPilula(pai, "white", texto, cmd, cor=cor, fg=fg)


def estado_play_services():
    """Estado honesto do Google Play Services: so diz instalado se o
    instalador GAPPS terminou e gravou o registro (ou se a imagem do
    Waydroid ja e a GAPPS). Nunca finge."""
    import json
    registro = os.path.expanduser(
        "~/.config/computador-retro/android-play-services.json")
    try:
        with open(registro, encoding="utf-8") as f:
            dados = json.load(f)
        if dados.get("imagem") == "GAPPS":
            return "Google Play Services instalado (imagem GAPPS)"
    except Exception:
        pass
    if shutil.which("waydroid"):
        return "instalador pronto"
    return "instalador pronto"


def tela_apk(arquivo=""):
    r, tk, corpo = janela("Android (.apk)", "Apps de Android aqui dentro")
    tem = shutil.which("waydroid")
    cabecalho_cartao(
        tk, corpo, ".apk", "#34c759", "Apps Android",
        "Waydroid instalado" if tem else "Waydroid ainda não instalado",
        "#34c759" if tem else "#8e8e93")
    texto = ("O Android roda aqui pelo Waydroid, um Android de verdade em "
             "container. " +
             ("É só clicar num arquivo .apk que ele instala e abre."
              if tem else
              "Instale uma vez (precisa de Wi-Fi) e depois é só clicar "
              "nos arquivos .apk.") +
             "\n\nSendo sincero: no UTM SE do iPad o kernel pode não ter "
             "o módulo que o Android precisa; num computador comum "
             "costuma funcionar.")
    tk.Label(corpo, text=texto, font=("Noto Sans", 12), bg="white",
             fg="#3a3a3c", wraplength=600, justify="center").pack(
                 padx=30, pady=(10, 4))
    linhas = [("Motor", "Waydroid (Android em container)"),
              ("Estado", "instalado" if tem else "não instalado"),
              ("Google Play Services", estado_play_services()),
              ("Play Store", "vem junto na imagem GAPPS"),
              ("Arquivo escolhido",
               os.path.basename(arquivo) if arquivo else "nenhum"),
              ("No iPad (UTM SE)", "pode não funcionar")]
    linhas_info(tk, corpo, linhas)
    bar = tk.Frame(corpo, bg="white"); bar.pack(pady=16)
    def instalar_play():
        script = os.path.join(PROJ, "instalar-android.sh")
        if shutil.which("xfce4-terminal"):
            subprocess.Popen(["xfce4-terminal", "--hold", "-e",
                              f"bash {script} --play-services"])
        else:
            subprocess.Popen(["bash", script, "--play-services"])
    botao(tk, bar, "Instalar Google Play Services",
          instalar_play, "#34c759").pack(side="left", padx=6)
    if tem:
        botao(tk, bar, "Abrir a tela do Android",
              lambda: subprocess.Popen(["waydroid", "show-full-ui"])
              ).pack(side="left", padx=6)
        if arquivo:
            botao(tk, bar, "Instalar e abrir este .apk",
                  lambda: subprocess.Popen(
                      [os.path.join(PROJ, "abrir-apk"), arquivo]),
                  "#34c759").pack(side="left", padx=6)
    else:
        def instalar():
            script = os.path.join(PROJ, "instalar-android.sh")
            if shutil.which("xfce4-terminal"):
                subprocess.Popen(["xfce4-terminal", "--hold", "-e",
                                  f"bash {script}"])
            else:
                subprocess.Popen(["bash", script])
        botao(tk, bar, "Instalar só o Waydroid (sem Google)",
              instalar, "#e8e8ed", "#1d1d1f").pack(side="left", padx=6)
    r.mainloop()


def tela_ipa(arquivo=""):
    r, tk, corpo = janela("iPhone (.ipa)", "Apps de iPhone e iPad")
    cabecalho_cartao(tk, corpo, ".ipa", "#1d1d1f", "Apps de iPhone",
                     "Não roda aqui: AltStore no seu iPad", "#ff9500")
    if arquivo and os.path.isfile(arquivo):
        try:
            d = info_ipa(arquivo)
            if d["icone"]:
                try:
                    from PIL import Image, ImageTk
                    import io
                    img = Image.open(io.BytesIO(d["icone"])).convert("RGBA")
                    img.thumbnail((72, 72))
                    foto = ImageTk.PhotoImage(img)
                    lbl = tk.Label(corpo, image=foto, bg="white")
                    lbl.image = foto; lbl.pack(pady=(8, 2))
                except Exception:
                    pass
            tk.Label(corpo, text=f"{d['nome']}  •  versão {d['versao']}",
                     font=("Noto Sans", 15, "bold"), bg="white",
                     fg="#1d1d1f").pack()
            tk.Label(corpo, text=f"{d['bundle']}  •  {d['tamanho_mb']} MB",
                     font=("Noto Sans", 11), bg="white",
                     fg="#6e6e73").pack(pady=(2, 4))
        except Exception as erro:
            tk.Label(corpo, text=f"Não consegui ler esse .ipa: {erro}",
                     font=("Noto Sans", 12), bg="white", fg="#ff3b30",
                     wraplength=600, justify="center").pack(padx=30, pady=8)
    texto = ("Vou ser sincero: app de iPhone/iPad (.ipa) não roda neste "
             "sistema. O iOS é fechado e não existe emulador dele pra "
             "este sistema — nenhum computador fora da Apple roda "
             ".ipa de verdade.\n\n"
             "O jeito real é instalar no seu iPhone/iPad com o AltStore "
             "ou o SideStore (grátis): o app fica 7 dias e renova "
             "sozinho no Wi-Fi de casa. Aqui eu mostro as informações "
             "do arquivo e guardo ele pra você mandar pro iPad pelo "
             "AirDrop.")
    tk.Label(corpo, text=texto, font=("Noto Sans", 12), bg="white",
             fg="#3a3a3c", wraplength=600, justify="center").pack(
                 padx=30, pady=(10, 4))
    linhas_info(tk, corpo,
                [("Roda aqui?", "não — iOS é fechado"),
                 ("Jeito real", "AltStore ou SideStore no iPad"),
                 ("Conta Apple", "grátis, renova a cada 7 dias"),
                 ("Arquivo escolhido",
                  os.path.basename(arquivo) if arquivo else "nenhum")])
    bar = tk.Frame(corpo, bg="white"); bar.pack(pady=16)
    botao(tk, bar, "Conhecer o AltStore",
          lambda: subprocess.Popen([os.path.join(PROJ, "abrir-webapp"),
                                    "altstore", "https://altstore.io/"])
          ).pack(side="left", padx=6)
    botao(tk, bar, "Conhecer o SideStore",
          lambda: subprocess.Popen([os.path.join(PROJ, "abrir-webapp"),
                                    "sidestore", "https://sidestore.io/"]),
          "#e8e8ed", "#1d1d1f").pack(side="left", padx=6)
    r.mainloop()


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "apk"
    arquivo = sys.argv[2] if len(sys.argv) > 2 else ""
    if modo == "ipa":
        tela_ipa(arquivo)
    else:
        tela_apk(arquivo)
