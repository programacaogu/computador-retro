#!/usr/bin/env python3
"""Apps Android (.apk) e iPhone (.ipa) no Computador Retro.

APK: rota real pelo Waydroid (Android em container, codigo aberto).
IPA: app de iPhone/iPad nao roda em Linux/UTM — mostra as informacoes
reais do arquivo (nome, versao, icone) e como instalar no aparelho
de verdade (AltStore/SideStore), sem fingir que abriu.
Uso: android.py [apk|ipa] [arquivo]
"""
import os, plistlib, shutil, subprocess, sys, zipfile

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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


def janela(titulo):
    import tkinter as tk
    r = tk.Tk(className="liquid-android")
    r.title(titulo); r.configure(bg="#f2f2f7")
    r.geometry("640x560+320+110"); r.resizable(True, True)
    r.minsize(520, 440)
    return r, tk


def botao(pai, tk, texto, cmd, cor="#0071e3", fg="white"):
    b = tk.Button(pai, text=texto, command=cmd, bg=cor, fg=fg,
                  font=("Noto Sans", 13, "bold"), relief="flat", bd=0,
                  padx=18, pady=10, cursor="hand2",
                  activebackground=cor, activeforeground=fg)
    return b


def tela_apk(arquivo=""):
    r, tk = janela("Apps Android (.apk)")
    tk.Label(r, text="Apps Android (.apk)", font=("Noto Sans", 26, "bold"),
             bg="#f2f2f7", fg="#1d1d1f").pack(anchor="w", padx=28, pady=(24, 4))
    tem = shutil.which("waydroid")
    estado = ("Waydroid instalado: clique num .apk que ele instala e abre."
              if tem else
              "O Android roda aqui pelo Waydroid, um Android de verdade em "
              "container. Instale uma vez (precisa de Wi-Fi) e depois é só "
              "clicar nos arquivos .apk.\n\nSendo sincero: no UTM SE do iPad "
              "o kernel pode não ter o módulo que o Android precisa; num PC "
              "Linux comum costuma funcionar.")
    tk.Label(r, text=estado, font=("Noto Sans", 13), bg="#f2f2f7",
             fg="#3a3a3c", wraplength=560, justify="left").pack(
                 anchor="w", padx=28, pady=10)
    if arquivo:
        tk.Label(r, text=f"Arquivo escolhido: {os.path.basename(arquivo)}",
                 font=("Noto Sans", 13, "bold"), bg="#f2f2f7",
                 fg="#1d1d1f").pack(anchor="w", padx=28)
    bar = tk.Frame(r, bg="#f2f2f7"); bar.pack(anchor="w", padx=28, pady=18)
    if tem:
        botao(bar, tk, "Abrir a tela do Android",
              lambda: subprocess.Popen(["waydroid", "show-full-ui"])).pack(side="left")
        if arquivo:
            botao(bar, tk, "Instalar e abrir este .apk",
                  lambda: subprocess.Popen([os.path.join(PROJ, "abrir-apk"), arquivo]),
                  "#34c759").pack(side="left", padx=10)
    else:
        def instalar():
            script = os.path.join(PROJ, "instalar-android.sh")
            if shutil.which("xfce4-terminal"):
                subprocess.Popen(["xfce4-terminal", "--hold", "-e",
                                  f"bash {script}"])
            else:
                subprocess.Popen(["bash", script])
        botao(bar, tk, "Instalar suporte a .apk (Waydroid)", instalar).pack(side="left")
    r.mainloop()


def tela_ipa(arquivo=""):
    r, tk = janela("Apps de iPhone (.ipa)")
    tk.Label(r, text="Apps de iPhone (.ipa)", font=("Noto Sans", 26, "bold"),
             bg="#f2f2f7", fg="#1d1d1f").pack(anchor="w", padx=28, pady=(24, 4))
    if arquivo and os.path.isfile(arquivo):
        try:
            d = info_ipa(arquivo)
            if d["icone"]:
                try:
                    from PIL import Image, ImageTk
                    import io
                    img = Image.open(io.BytesIO(d["icone"])).convert("RGBA")
                    img.thumbnail((96, 96))
                    foto = ImageTk.PhotoImage(img)
                    lbl = tk.Label(r, image=foto, bg="#f2f2f7")
                    lbl.image = foto; lbl.pack(anchor="w", padx=28, pady=6)
                except Exception:
                    pass
            tk.Label(r, text=f"{d['nome']}  •  versão {d['versao']}",
                     font=("Noto Sans", 17, "bold"), bg="#f2f2f7",
                     fg="#1d1d1f").pack(anchor="w", padx=28)
            tk.Label(r, text=f"{d['bundle']}  •  {d['tamanho_mb']} MB",
                     font=("Noto Sans", 12), bg="#f2f2f7",
                     fg="#6e6e73").pack(anchor="w", padx=28, pady=(2, 8))
        except Exception as erro:
            tk.Label(r, text=f"Não consegui ler esse .ipa: {erro}",
                     font=("Noto Sans", 13), bg="#f2f2f7",
                     fg="#ff3b30", wraplength=560,
                     justify="left").pack(anchor="w", padx=28, pady=8)
    texto = ("Vou ser sincero: app de iPhone/iPad (.ipa) não roda neste "
             "sistema. O iOS é fechado e não existe emulador dele pra "
             "Linux nem pro UTM — nenhum computador fora da Apple roda "
             ".ipa de verdade.\n\n"
             "O jeito real de instalar esse arquivo é no seu iPhone/iPad, "
             "com o AltStore ou o SideStore (grátis): você instala o "
             "AltStore pelo computador uma vez, e depois ele coloca o "
             ".ipa no aparelho com a sua conta Apple gratuita. O app fica "
             "7 dias e renova sozinho no Wi-Fi de casa.\n\n"
             "Aqui eu consigo mostrar as informações do arquivo, como "
             "acima, e guardar ele pra você mandar pro iPad pelo AirDrop.")
    tk.Label(r, text=texto, font=("Noto Sans", 13), bg="#f2f2f7",
             fg="#3a3a3c", wraplength=560, justify="left").pack(
                 anchor="w", padx=28, pady=10)
    bar = tk.Frame(r, bg="#f2f2f7"); bar.pack(anchor="w", padx=28, pady=14)
    botao(bar, tk, "Conhecer o AltStore",
          lambda: subprocess.Popen([os.path.join(PROJ, "abrir-webapp"),
                                    "altstore", "https://altstore.io/"])).pack(side="left")
    botao(bar, tk, "Conhecer o SideStore",
          lambda: subprocess.Popen([os.path.join(PROJ, "abrir-webapp"),
                                    "sidestore", "https://sidestore.io/"]),
          "#e8e8ed", "#1d1d1f").pack(side="left", padx=10)
    r.mainloop()


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "apk"
    arquivo = sys.argv[2] if len(sys.argv) > 2 else ""
    if modo == "ipa":
        tela_ipa(arquivo)
    else:
        tela_apk(arquivo)
