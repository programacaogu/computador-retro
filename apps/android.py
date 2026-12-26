#!/usr/bin/env python3
"""Apps Android (.apk) e iPhone (.ipa) no Computador Retro.

Visual MacBook: janela centralizada com semáforo, cartão de vidro,
pílula de estado real e linhas de informação estilo Ajustes.
APK: rota real pelo Waydroid (Android em container, codigo aberto).
IPA: app de iPhone/iPad nao roda em Linux/UTM — mostra as informacoes
reais do arquivo (nome, versao, icone) e como instalar no aparelho
de verdade (AltStore/SideStore), sem fingir que abriu.
Uso: android.py [apk|ipa] [arquivo]

Polimento visual 2026-12-25 (ordem do Gustavo 02:27: só visual):
o ícone ".apk"/".ipa" ia em texto sobre bloco colorido sem o
fundinho branco de 2026-12-24, a pílula de estado tinha largura
estimada por len(texto) com sobra vazia, as linhas de informação
eram um retângulo cinza de cantos retos, nome de arquivo longo
atropelava o rótulo e vazava da caixa, os botões passavam da
largura da janela (o terceiro cortado na borda; no iPhone com
arquivo as linhas e os botões ficavam abaixo da janela,
inalcançáveis), sobrava um vão cinza embaixo do cartão, não
havia fio divisor sob o título nem Esc pra fechar. Mesmo padrão
da Unity/ChatGPT polidos hoje: cartão preenchendo a janela com
conteúdo centrado em coluna de leitura, fundinho branco, pílula
medida no texto, caixa arredondada com truncamento medido,
botões em fileiras que cabem, cursor seta e Esc fecha. Textos e
ações iguais.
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


def _truncar(texto, fonte, largura_max):
    """Corta com reticências medindo na fonte de verdade, pra valor
    longo (nome de arquivo, bundle) não atropelar o rótulo nem
    vazar da caixa."""
    if largura_max < 24 or fonte.measure(texto) <= largura_max:
        return texto
    corte = texto
    while corte and fonte.measure(corte + "…") > largura_max:
        corte = corte[:-1]
    return corte.rstrip() + "…"


def janela(titulo, subtitulo):
    """Janela centralizada estilo MacBook, com semáforo no topo e
    cartão de vidro preenchendo a janela: no zoom o conteúdo fica
    centrado (espaços expansivos) em vez de colado no topo com
    vão cinza embaixo. Devolve a coluna de conteúdo (largura de
    leitura fixa, centrada como folha do macOS)."""
    import tkinter as tk
    r = tk.Tk(className="liquid-android")
    r.title(titulo); r.configure(bg=FUNDO, cursor="arrow")
    largura, altura = 760, 740
    x = max(0, (r.winfo_screenwidth() - largura) // 2)
    y = max(96, (r.winfo_screenheight() - altura) // 2)
    r.geometry(f"{largura}x{altura}+{x}+{y}")
    r.resizable(True, True); r.minsize(700, 740)
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(r, w=largura, h=altura)
    except Exception:
        pass
    try:
        from macbook import tema_tk; tema_tk(r)
    except Exception:
        pass
    topo = tk.Frame(r, bg=FUNDO)
    topo.pack(fill="x", padx=24, pady=(18, 10))
    try:
        from macbook import semaforo
        def _zoom():
            from macbook import alternar_zoom
            alternar_zoom(r)
        semaforo(topo, FUNDO, ao_fechar=r.destroy,
                 ao_minimizar=r.iconify, ao_maximizar=_zoom).pack(
                     side="left", padx=(0, 16))
    except Exception:
        pass
    tk.Label(topo, text=titulo, font=("Noto Sans", 24, "bold"),
             bg=FUNDO, fg="#1d1d1f").pack(side="left")
    tk.Label(topo, text="  " + subtitulo, font=("Noto Sans", 13),
             bg=FUNDO, fg="#6e6e73").pack(side="left", pady=(8, 0))
    tk.Frame(r, bg="#e4e4ee", height=1).pack(fill="x", padx=24)
    from liquid import CartaoVidro
    cartao = CartaoVidro(r, FUNDO, fundo="#ffffff", borda="#e4e4ee",
                         preencher=True)
    cartao.pack(fill="both", expand=True, padx=26, pady=14)
    c = cartao.corpo
    tk.Frame(c, bg="white").pack(fill="both", expand=True)
    conteudo = tk.Frame(c, bg="white")
    conteudo.pack(fill="x", padx=18)
    tk.Frame(c, bg="white").pack(fill="both", expand=True)
    _pad_job = [None]
    def _centrar_conteudo(_e=None):
        # largura de leitura fixa: no zoom a coluna não estica de
        # ponta a ponta, fica centrada como folha do macOS
        def _aplicar():
            _pad_job[0] = None
            largura_c = c.winfo_width()
            if largura_c < 200:
                return
            pad = max(18, (largura_c - 660) // 2)
            atual = conteudo.pack_info().get("padx", 18)
            try:
                atual = int(str(atual).split()[0])
            except Exception:
                atual = 18
            if abs(pad - atual) > 2:
                conteudo.pack_configure(padx=pad)
        if _pad_job[0] is not None:
            try:
                c.after_cancel(_pad_job[0])
            except Exception:
                pass
        _pad_job[0] = c.after(40, _aplicar)
    c.bind("<Configure>", _centrar_conteudo)
    return r, tk, conteudo


def _finalizar(r):
    """Cursor seta em tudo que não já tenha mãozinha (botões/
    semáforo) — fundo sem cursor próprio mostra o X do X11 — e
    Esc fecha, com foco de teclado na janela."""
    def _cursor_seta(widget=None):
        widget = widget or r
        try:
            if str(widget.cget("cursor")) in ("", "None"):
                widget.config(cursor="arrow")
        except Exception:
            pass
        for filho in widget.winfo_children():
            _cursor_seta(filho)
    _cursor_seta()
    r.bind("<Escape>", lambda e: r.destroy())
    r.focus_force()


def _icone_tile(tk, rotulo, cor, icone_bytes=None):
    """Ícone no fundinho branco (2026-12-24), igual Dock/Biblioteca:
    squircle branco com fio de borda e sombra macia; dentro, o
    bloco colorido ".apk"/".ipa" recuado — ou o ícone real do app
    do .ipa, com os cantos arredondados dentro do tile."""
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
    _e = 4
    _lado = 92 * _e
    img = Image.new("RGBA", (_lado, _lado), (0, 0, 0, 0))
    _m = 6 * _e
    _caixa = [_m, 4 * _e, _lado - _m - 1, _lado - 8 * _e - 1]
    _sombra = Image.new("RGBA", (_lado, _lado), (0, 0, 0, 0))
    ImageDraw.Draw(_sombra).rounded_rectangle(
        [_caixa[0], _caixa[1] + 3 * _e, _caixa[2],
         _caixa[3] + 3 * _e],
        radius=20 * _e, fill=(86, 104, 134, 72))
    img.alpha_composite(
        _sombra.filter(ImageFilter.GaussianBlur(3 * _e)))
    ImageDraw.Draw(img).rounded_rectangle(
        _caixa, radius=20 * _e, fill=(255, 255, 255, 255),
        outline=(216, 220, 230, 255), width=_e)
    _cx = (_caixa[0] + _caixa[2]) // 2
    _cy = (_caixa[1] + _caixa[3]) // 2
    glifo = None
    if icone_bytes:
        try:
            import io
            glifo = Image.open(io.BytesIO(icone_bytes)).convert("RGBA")
        except Exception:
            glifo = None
    if glifo is not None:
        _dentro = 60 * _e
        _esc = min(_dentro / glifo.width, _dentro / glifo.height)
        glifo = glifo.resize(
            (max(1, round(glifo.width * _esc)),
             max(1, round(glifo.height * _esc))), Image.LANCZOS)
        # cantos arredondados do ícone dentro do tile (antes era
        # um quadrado de cantos retos solto no cartão)
        _mascara = Image.new("L", glifo.size, 0)
        ImageDraw.Draw(_mascara).rounded_rectangle(
            [0, 0, glifo.width - 1, glifo.height - 1],
            radius=14 * _e, fill=255)
        glifo.putalpha(_mascara)
        img.alpha_composite(glifo, (_cx - glifo.width // 2,
                                    _cy - glifo.height // 2))
    else:
        from liquid import _fonte_pil, _rgb, _texto_pil
        _bloco = 60 * _e
        _caixa_bloco = [_cx - _bloco // 2, _cy - _bloco // 2,
                        _cx + _bloco // 2 - 1, _cy + _bloco // 2 - 1]
        ImageDraw.Draw(img).rounded_rectangle(
            _caixa_bloco, radius=16 * _e, fill=_rgb(cor) + (255,))
        _texto_pil(ImageDraw.Draw(img), _cx, _cy, rotulo,
                   _fonte_pil("Bold", 17 * _e), (255, 255, 255))
    return ImageTk.PhotoImage(img.resize((92, 92), Image.LANCZOS))


def cabecalho_cartao(tk, corpo, rotulo_icone, cor_icone, nome,
                     estado_texto, estado_cor, icone_bytes=None):
    """Ícone no fundinho branco + nome + pílula de estado real com
    largura medida no texto, como na tela do Unity."""
    from liquid import _rr
    from tkinter import font as _tkfont
    topo = tk.Frame(corpo, bg="white"); topo.pack(pady=(2, 0))
    try:
        _ic = _icone_tile(tk, rotulo_icone, cor_icone, icone_bytes)
        _l = tk.Label(topo, image=_ic, bg="white"); _l.image = _ic
        _l.pack(side="left", padx=(0, 18))
    except Exception:
        pass
    lado = tk.Frame(topo, bg="white"); lado.pack(side="left", anchor="w")
    tk.Label(lado, text=nome, font=("Noto Sans", 22, "bold"),
             bg="white", fg="#1d1d1f").pack(anchor="w")
    _fonte_pil = _tkfont.Font(family="Noto Sans", size=10)
    _larg_pil = 14 + 8 + 8 + _fonte_pil.measure(estado_texto) + 14
    pil = tk.Canvas(lado, width=_larg_pil, height=26, bg="white",
                    highlightthickness=0, bd=0)
    pil.pack(anchor="w", pady=(6, 0))
    _rr(pil, 1, 1, _larg_pil - 2, 24, 11, fill=FUNDO,
        outline="#e4e4ee")
    pil.create_oval(14, 9, 22, 17, fill=estado_cor, outline="")
    pil.create_text(30, 13, anchor="w", text=estado_texto,
                    font=("Noto Sans", 10), fill="#1d1d1f")
    return topo


def texto_central(tk, corpo, texto, fonte=("Noto Sans", 12),
                  fg="#3a3a3c", pady=(10, 2)):
    """Parágrafo centrado com quebra acompanhando a coluna (antes
    wraplength fixo de 600, sem relação com a largura real)."""
    rotulo = tk.Label(corpo, text=texto, font=fonte, bg="white",
                      fg=fg, wraplength=620, justify="center")
    rotulo.pack(padx=10, pady=pady)
    def _ajustar(_e=None):
        largura = corpo.winfo_width()
        if largura < 200:
            return
        novo = max(280, min(620, largura - 24))
        if abs(novo - int(rotulo.cget("wraplength"))) > 4:
            rotulo.configure(wraplength=novo)
    corpo.bind("<Configure>", _ajustar, add="+")
    return rotulo


def linhas_info(tk, corpo, linhas):
    """Linhas estilo Ajustes numa caixa arredondada (antes
    retângulo cinza de cantos retos): rótulo à esquerda, valor à
    direita truncado com reticências medindo na fonte."""
    from liquid import _rr
    from tkinter import font as _tkfont
    _altura_linha = 40
    caixa = tk.Canvas(corpo, height=_altura_linha * len(linhas),
                      bg="white", highlightthickness=0, bd=0)
    caixa.pack(fill="x", padx=8, pady=(10, 2))
    _fonte = _tkfont.Font(family="Noto Sans", size=12)
    _caixa_largura = [0]
    _caixa_job = [None]
    def _desenhar_caixa(_e=None):
        def _aplicar():
            _caixa_job[0] = None
            largura = caixa.winfo_width()
            altura = _altura_linha * len(linhas)
            if largura < 200 or largura == _caixa_largura[0]:
                return
            _caixa_largura[0] = largura
            caixa.delete("all")
            _rr(caixa, 1, 1, largura - 2, altura - 2, 16,
                fill=FUNDO, outline="#e9e9f0")
            for i, (rot, val) in enumerate(linhas):
                _cy = i * _altura_linha + _altura_linha // 2
                caixa.create_text(20, _cy, anchor="w", text=rot,
                                  font=("Noto Sans", 12),
                                  fill="#1d1d1f")
                _disp = largura - 40 - _fonte.measure(rot) - 28
                caixa.create_text(
                    largura - 20, _cy, anchor="e",
                    text=_truncar(val, _fonte, _disp),
                    font=("Noto Sans", 12), fill="#6e6e73")
                if i < len(linhas) - 1:
                    _y = (i + 1) * _altura_linha
                    caixa.create_line(20, _y, largura - 20, _y,
                                      fill="#e4e4ee")
        if _caixa_job[0] is not None:
            try:
                caixa.after_cancel(_caixa_job[0])
            except Exception:
                pass
        _caixa_job[0] = caixa.after(40, _aplicar)
    caixa.bind("<Configure>", _desenhar_caixa)
    return caixa


def botao(tk, pai, texto, cmd, cor="#0071e3", fg="white"):
    from liquid import BotaoPilula
    return BotaoPilula(pai, "white", texto, cmd, cor=cor, fg=fg)


def barra_botoes(tk, corpo, fileiras):
    """Botões em fileiras centradas que cabem na coluna (antes
    todos numa fileira só passavam da janela e o último ficava
    cortado na borda). Cada fileira: lista de (texto, cmd, cor,
    fg). Fileira de um botão só abaixo de outra fica centrada;
    pilha de botões sozinhos ganha a mesma largura."""
    bar = tk.Frame(corpo, bg="white"); bar.pack(pady=(14, 4))
    botoes = []
    for fileira in fileiras:
        linha = tk.Frame(bar, bg="white")
        linha.pack(pady=5)
        criados = []
        for texto, cmd, cor, fg in fileira:
            b = botao(tk, linha, texto, cmd, cor, fg)
            b.pack(side="left", padx=6)
            criados.append(b)
        botoes.append(criados)
    if len(botoes) > 1 and all(len(f) == 1 for f in botoes):
        # pilha: mesma largura, bordas alinhadas como no ChatGPT
        largura = max(int(b[0]["width"]) for b in botoes)
        for b in botoes:
            try:
                b[0].configure(width=largura)
                b[0]._desenhar()
            except Exception:
                pass
    return bar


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
    texto_central(tk, corpo, texto)
    linhas = [("Motor", "Waydroid (Android em container)"),
              ("Estado", "instalado" if tem else "não instalado"),
              ("Google Play Services", estado_play_services()),
              ("Play Store", "vem junto na imagem GAPPS"),
              ("Arquivo escolhido",
               os.path.basename(arquivo) if arquivo else "nenhum"),
              ("No iPad (UTM SE)", "pode não funcionar")]
    linhas_info(tk, corpo, linhas)
    def instalar_play():
        script = os.path.join(PROJ, "instalar-android.sh")
        if shutil.which("xfce4-terminal"):
            subprocess.Popen(["xfce4-terminal", "--hold", "-e",
                              f"bash {script} --play-services"])
        else:
            subprocess.Popen(["bash", script, "--play-services"])
    play = ("Instalar Google Play Services", instalar_play,
            "#34c759", "white")
    if tem:
        fileiras = [[play,
                     ("Abrir a tela do Android",
                      lambda: subprocess.Popen(
                          ["waydroid", "show-full-ui"]),
                      "#0071e3", "white")]]
        if arquivo:
            fileiras.append(
                [("Instalar e abrir este .apk",
                  lambda: subprocess.Popen(
                      [os.path.join(PROJ, "abrir-apk"), arquivo]),
                  "#34c759", "white")])
    else:
        def instalar():
            script = os.path.join(PROJ, "instalar-android.sh")
            if shutil.which("xfce4-terminal"):
                subprocess.Popen(["xfce4-terminal", "--hold", "-e",
                                  f"bash {script}"])
            else:
                subprocess.Popen(["bash", script])
        fileiras = [[play],
                    [("Instalar só o Waydroid (sem Google)",
                      instalar, "#e8e8ed", "#1d1d1f")]]
    barra_botoes(tk, corpo, fileiras)
    _finalizar(r)
    r.mainloop()


def tela_ipa(arquivo=""):
    r, tk, corpo = janela("iPhone (.ipa)", "Apps de iPhone e iPad")
    dados = None
    erro_leitura = None
    if arquivo and os.path.isfile(arquivo):
        try:
            dados = info_ipa(arquivo)
        except Exception as erro:
            erro_leitura = erro
    cabecalho_cartao(tk, corpo, ".ipa", "#1d1d1f", "Apps de iPhone",
                     "Não roda aqui: AltStore no seu iPad", "#ff9500",
                     icone_bytes=dados["icone"] if dados else None)
    if dados is not None:
        from tkinter import font as _tkfont
        _fonte_nome = _tkfont.Font(family="Noto Sans", size=15,
                                   weight="bold")
        _fonte_sub = _tkfont.Font(family="Noto Sans", size=11)
        tk.Label(corpo,
                 text=_truncar(
                     f"{dados['nome']}  •  versão {dados['versao']}",
                     _fonte_nome, 620),
                 font=("Noto Sans", 15, "bold"), bg="white",
                 fg="#1d1d1f").pack(pady=(8, 0))
        tk.Label(corpo,
                 text=_truncar(
                     f"{dados['bundle']}  •  {dados['tamanho_mb']} MB",
                     _fonte_sub, 620),
                 font=("Noto Sans", 11), bg="white",
                 fg="#6e6e73").pack(pady=(2, 2))
    elif erro_leitura is not None:
        texto_central(tk, corpo,
                      f"Não consegui ler esse .ipa: {erro_leitura}",
                      fg="#ff3b30", pady=(8, 2))
    texto = ("Vou ser sincero: app de iPhone/iPad (.ipa) não roda neste "
             "sistema. O iOS é fechado e não existe emulador dele pra "
             "este sistema — nenhum computador fora da Apple roda "
             ".ipa de verdade.\n\n"
             "O jeito real é instalar no seu iPhone/iPad com o AltStore "
             "ou o SideStore (grátis): o app fica 7 dias e renova "
             "sozinho no Wi-Fi de casa. Aqui eu mostro as informações "
             "do arquivo e guardo ele pra você mandar pro iPad pelo "
             "AirDrop.")
    texto_central(tk, corpo, texto)
    linhas_info(tk, corpo,
                [("Roda aqui?", "não — iOS é fechado"),
                 ("Jeito real", "AltStore ou SideStore no iPad"),
                 ("Conta Apple", "grátis, renova a cada 7 dias"),
                 ("Arquivo escolhido",
                  os.path.basename(arquivo) if arquivo else "nenhum")])
    barra_botoes(tk, corpo,
                 [[("Conhecer o AltStore",
                    lambda: subprocess.Popen(
                        [os.path.join(PROJ, "abrir-webapp"),
                         "altstore", "https://altstore.io/"]),
                    "#0071e3", "white"),
                   ("Conhecer o SideStore",
                    lambda: subprocess.Popen(
                        [os.path.join(PROJ, "abrir-webapp"),
                         "sidestore", "https://sidestore.io/"]),
                    "#e8e8ed", "#1d1d1f")]])
    _finalizar(r)
    r.mainloop()


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "apk"
    arquivo = sys.argv[2] if len(sys.argv) > 2 else ""
    if modo == "ipa":
        tela_ipa(arquivo)
    else:
        tela_apk(arquivo)
