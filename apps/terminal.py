#!/usr/bin/env python3
"""Terminal do Computador Retrô — igual ao Terminal do macOS.

Janela centralizada de vidro escuro com semáforo, título
"usuário — -bash — 80×24", linha "Last login:" com a hora real e
prompt no formato do MacBook ("MacBook:~ gustavo$ "). Os comandos
rodam de verdade no shell do sistema, na pasta atual: cd, clear,
exit, histórico com ↑/↓ e Ctrl+L funcionam como no Mac, e também
os atalhos de edição do Terminal do MacBook: Ctrl+A/Ctrl+E vão
pro início/fim do comando, Ctrl+U apaga a linha, Ctrl+K apaga
até o fim, Ctrl+W apaga a palavra anterior e Ctrl+C cancela a
linha (ou interrompe o comando rodando), mostrando ^C. Tab
autocompleta o caminho sendo digitado, como no Terminal do
macOS: completa até onde der, põe "/" no fim de pasta e, se
houver mais de uma opção sem avanço, lista as opções e redesenha
o prompt com o comando intacto.

Abas de verdade dentro da janela, como no MacBook: Cmd+T (ou
Ctrl+T, ou o botão +) abre uma aba nova na pasta atual, cada aba
com seu texto, histórico, pasta e comando rodando; clicar troca,
o × fecha só aquela aba (a última fecha a janela), Cmd+W (ou Ctrl+Shift+W) fecha a
aba e Cmd+1..9 pula direto pra uma aba. Cmd+F (Ctrl+F) abre a
busca com destaque e contagem, Cmd+/Cmd-/Cmd+0 (Ctrl) mudam o
tamanho da fonte, e a saída entende cores ANSI de 256 cores e
truecolor, fundo colorido, negrito/itálico/sublinhado e o \r das
barras de progresso. cd - volta pra pasta anterior e history
lista o histórico da aba. O histórico fica salvo entre aberturas
(como o ~/.zsh_history do MacBook) e Ctrl+R abre a busca reversa
do bash: (reverse-i-search)`termo': comando, com o trecho achado
destacado; digitar procura, Ctrl+R de novo acha o anterior,
Enter roda o comando achado, Tab põe ele na linha pra editar,
Esc/Ctrl+G volta pra linha que estava sendo digitada e
history -c limpa o histórico salvo.

Divisão de painel igual à do Terminal do MacBook: Cmd+D (ou
Ctrl+Shift+D, ou o botão de divisão na faixa da aba) divide a aba
em dois painéis, um embaixo do outro, cada um com sessão, pasta,
histórico e comando próprios rodando de verdade; clicar num painel
foca nele (fio de cor no topo marca o painel ativo), a divisória
com a pílula no meio arrasta pra mudar a proporção, Cmd+D de novo
(ou Ctrl+Alt+↑/↓) alterna o foco e Shift+Cmd+D (ou Ctrl+Alt+D, ou
o botão de novo) fecha a divisão. Sair (exit/Cmd+W) de um painel
fecha só ele — o outro assume a aba inteira; o × da aba fecha a
aba toda.

Marcas igual às do Terminal do MacBook: cada comando executado
vira uma marca automática com hora, pasta, duração e código de
saída. O botão de marcador na faixa da aba (ou Ctrl+Shift+M)
abre o painel com os comandos desta aba/painel — tocar numa
linha pula pra aquele comando no texto (linha destacada), o
botão de copiar copia o comando e o de tocar roda ele de novo.
Cmd+↑/Cmd+↓ (Ctrl+↑/Ctrl+↓ no teclado do UTM SE) pula entre
os comandos sem abrir o painel, e clear limpa as marcas junto.

Botão direito no texto abre o menu igual ao do Terminal do
macOS: Copiar (só com seleção), Colar (só com algo copiado,
entra na linha do comando sem rodar sozinho), Selecionar Tudo,
Buscar (com a seleção já preenchida), Marcas, Perfis com
submenu (o atual marcado e desligado), Nova Aba, Dividir
Painel/Fechar Divisão, Limpar, Salvar Saída como Texto em
Downloads e Fechar Aba. Cmd+C/Cmd+V/Cmd+A do MacBook viram
Ctrl+Shift+C/V/A aqui (Ctrl+C continua cancelando).

Uso: terminal.py [comando...]  (com comando, ele roda ao abrir e a
janela fica aberta, igual ao "executar no Terminal" do macOS).
"""
import datetime, getpass, os, re, subprocess, sys, threading, time

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "apps"))

BARRA = "#2e2e36"     # barra de título escura, como o Terminal do macOS
ABA = "#24242c"       # faixa da aba, um tom abaixo da barra
CORPO = "#1b1b21"     # fundo do perfil escuro do Terminal
TEXTO = "#f5f5f7"
SUAVE = "#aeaeb2"
CURSOR = "#e8e8ed"
FONTE = ("Noto Sans Mono", 13)
FONTE_B = ("Noto Sans Mono", 13, "bold")

# Perfis do Terminal do MacBook: fundo, texto, texto suave,
# prompt, cursor e seleção de cada um.
PERFIS = [
    ("pro", "Pro", "#1b1b21", "#f5f5f7", "#aeaeb2", "#30d158",
     "#e8e8ed", "#2f5f8f"),
    ("basico", "Básico", "#ffffff", "#1d1d1f", "#6e6e73", "#007aff",
     "#1d1d1f", "#b3d7ff"),
    ("oceano", "Oceano", "#0a3d62", "#ffffff", "#a9cce8", "#64d2ff",
     "#ffffff", "#1d6fb8"),
    ("grama", "Grama", "#0f6b35", "#fff6a5", "#bfe6c8", "#ffd60a",
     "#fff6a5", "#1d8a4a"),
    ("areias", "Areias Vermelhas", "#8c2b1d", "#ffe8d6", "#f0bda6",
     "#ffb340", "#ffe8d6", "#b44a2e"),
    ("romance", "Romance", "#f5ecd7", "#3b2f1e", "#8a7a5c", "#b25f00",
     "#3b2f1e", "#e8d5a8"),
    ("homebrew", "Homebrew", "#000000", "#00ff66", "#2fae5f",
     "#00ff66", "#00ff66", "#0a4a24"),
    ("aerogel", "Aerogel Prata", "#d9dee6", "#1d2733", "#5b6b7d",
     "#0057b8", "#1d2733", "#a9c4e4"),
]


def main():
    import tkinter as tk
    usuario = getpass.getuser()
    # Nome do computador como no macOS (Ajustes > Geral > Nome):
    # o que estiver salvo, senão "MacBook" — nada de nome de servidor
    # aparecendo no prompt.
    maquina = "MacBook"
    try:
        salvo = open(os.path.expanduser(
            "~/.config/computador-retro/nome-computador.txt"),
            encoding="utf-8").read().strip()
        if salvo:
            maquina = salvo
    except Exception:
        pass
    shell = os.path.basename(os.environ.get("SHELL", "/bin/bash")) or "bash"
    # Abas de verdade: cada sessão é uma aba com texto, pasta,
    # histórico e processo próprios. "estado" e "texto" são
    # proxies pra sessão ativa, então todo o resto do código
    # continua falando com a aba da frente.
    sessoes = []
    atual = [0]
    painel_ativo = [None]  # painel focado (a aba ou a divisão dela)
    contador_tty = [0]
    fonte_tam = [13]
    perfil_atual = ["pro"]
    try:
        _salvo = open(os.path.expanduser(
            "~/.config/computador-retro/terminal-perfil.txt"),
            encoding="utf-8").read().strip()
        if any(pf[0] == _salvo for pf in PERFIS):
            perfil_atual[0] = _salvo
    except Exception:
        pass

    def perfil():
        return next(pf for pf in PERFIS if pf[0] == perfil_atual[0])

    def _arq_historico():
        return os.path.expanduser(
            "~/.local/share/computador-retro/terminal-historico.txt")

    def _carregar_historico():
        # Como o ~/.zsh_history do MacBook: os comandos das
        # aberturas anteriores ja nascem no historico da aba
        # (seta pra cima e Ctrl+R acham eles).
        try:
            with open(_arq_historico(), encoding="utf-8") as f:
                linhas = [ln.rstrip("\n") for ln in f if ln.strip()]
            return linhas[-500:]
        except Exception:
            return []

    def _salvar_historico(comando):
        try:
            arq = _arq_historico()
            os.makedirs(os.path.dirname(arq), exist_ok=True)
            with open(arq, "a", encoding="utf-8") as f:
                f.write(comando.replace("\n", " ") + "\n")
        except Exception:
            pass

    class _EstadoProxy:
        def _s(self):
            if painel_ativo[0] is not None:
                return painel_ativo[0]
            return sessoes[atual[0]]
        def __getitem__(self, k):
            return self._s()[k]
        def __setitem__(self, k, v):
            self._s()[k] = v
    estado = _EstadoProxy()

    class _TextoProxy:
        def __getattr__(self, nome):
            return getattr(estado._s()["texto"], nome)
    texto = _TextoProxy()

    def todas_sessoes():
        # Abas + divisões: perfil, fonte e busca valem pra todos
        # os painéis, não só pras abas da faixa.
        todas = []
        for sessao in sessoes:
            todas.append(sessao)
            if sessao.get("divisao") is not None:
                todas.append(sessao["divisao"])
        return todas

    def fonte_mono(negrito=False, italico=False):
        estilo = " ".join(x for x in
                          ("bold" if negrito else "",
                           "italic" if italico else "") if x)
        return ("Noto Sans Mono", fonte_tam[0], estilo) if estilo \
            else ("Noto Sans Mono", fonte_tam[0])

    def _fonte_ui(tam, negrito=False):
        from PIL import ImageFont
        nomes = (("NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf")
                 if negrito else
                 ("NotoSans-Regular.ttf", "DejaVuSans.ttf"))
        for nome in nomes:
            for pasta_f in ("/usr/share/fonts/truetype/noto/",
                            "/usr/share/fonts/truetype/dejavu/"):
                try:
                    return ImageFont.truetype(pasta_f + nome, tam)
                except Exception:
                    pass
        return ImageFont.load_default()

    r = tk.Tk(className="liquid-terminal")
    try:
        # Sem isto o botao direito nascia tk.Menu cru: caixa
        # branca quadrada no meio da janela escura (foto
        # 2026-12-25). tema_tk instala o menu de vidro do
        # sistema; o fundo escuro do Terminal volta logo abaixo.
        from macbook import tema_tk
        tema_tk(r)
    except Exception:
        pass
    # seta como cursor padrao do processo: o menu de vidro e os
    # paineis nascem depois e herdavam o X do X11
    r.option_add("*cursor", "arrow")
    r.option_add("*Canvas.cursor", "arrow")
    r.option_add("*Toplevel.cursor", "arrow")
    r.title("Terminal"); r.configure(bg=CORPO, cursor="arrow")
    # altura na grade de linhas: sem linha cortada no topo ao abrir
    largura, altura = 980, 692
    x = max(0, (r.winfo_screenwidth() - largura) // 2)
    y = max(40, (r.winfo_screenheight() - altura) // 2)
    r.geometry(f"{largura}x{altura}+{x}+{y}")
    r.minsize(640, 440)
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(r, w=largura, h=altura)
    except Exception:
        pass

    # Barra de título escura com semáforo e título bem no centro
    # (place, não pack: o semáforo não empurra o título), fio de
    # luz no topo e divisória suave embaixo, igual ao Terminal
    # do macOS. O tamanho no título é o real da grade (colunas ×
    # linhas medidas na janela), atualizado ao redimensionar.
    tk.Frame(r, bg="#4a4a56", height=1).pack(fill="x")
    topo = tk.Frame(r, bg=BARRA, height=52, cursor="arrow")
    topo.pack(fill="x"); topo.pack_propagate(False)
    try:
        from macbook import semaforo
        def _zoom():
            from macbook import alternar_zoom
            alternar_zoom(r)
        semaforo(topo, BARRA, ao_fechar=r.destroy,
                 ao_minimizar=r.iconify, ao_maximizar=_zoom,
                 tamanho=14).place(x=16, rely=0.5, anchor="w")
    except Exception:
        pass
    titulo_canvas = tk.Canvas(topo, width=480, height=28, bg=BARRA,
                              highlightthickness=0, bd=0,
                              cursor="arrow")
    titulo_canvas.place(relx=0.5, rely=0.5, anchor="center")
    # Botão de perfis no canto direito da barra de título, como o
    # ajustes do Terminal do MacBook: controles desenhados.
    perfis_btn = tk.Canvas(topo, width=34, height=34, bg=BARRA,
                           highlightthickness=0, bd=0, cursor="hand2")
    perfis_btn.place(relx=1.0, x=-14, rely=0.5, anchor="e")
    _imgs_btn = []

    def _desenhar_btn_perfis(hover=False):
        try:
            from PIL import Image, ImageDraw, ImageTk
        except Exception:
            return
        E = 4
        img = Image.new("RGBA", (34 * E, 34 * E), (46, 46, 54, 255))
        d = ImageDraw.Draw(img)
        tom = (72, 72, 84) if (hover or
                               painel_perfis[0] is not None) \
            else (54, 54, 64)
        d.rounded_rectangle([2 * E, 2 * E, 32 * E, 32 * E],
                            radius=9 * E, fill=tom + (255,),
                            outline=(96, 96, 110, 255), width=E)
        for y, cx in ((11, 21), (17, 12), (23, 19)):
            d.line([(8 * E, y * E), (26 * E, y * E)],
                   fill=(210, 210, 218, 255), width=2 * E)
            d.ellipse([(cx - 3) * E, (y - 3) * E, (cx + 3) * E,
                       (y + 3) * E], fill=(46, 46, 54, 255),
                      outline=(245, 245, 247, 255), width=2 * E)
        foto = ImageTk.PhotoImage(img.resize((34, 34), Image.LANCZOS))
        _imgs_btn[:] = [foto]
        perfis_btn.delete("all")
        perfis_btn.create_image(0, 0, image=foto, anchor="nw")
    painel_perfis = [None]
    _desenhar_btn_perfis()
    perfis_btn.bind("<Enter>", lambda e: _desenhar_btn_perfis(True))
    perfis_btn.bind("<Leave>", lambda e: _desenhar_btn_perfis(False))
    perfis_btn.bind("<Button-1>", lambda e: alternar_perfis())
    _cache_titulo = {}

    def _desenhar_titulo(txt):
        if txt in _cache_titulo:
            foto = _cache_titulo[txt]
        else:
            try:
                from PIL import Image, ImageDraw, ImageTk
            except Exception:
                return
            E = 4
            img = Image.new("RGBA", (480 * E, 28 * E),
                            (46, 46, 54, 255))
            d = ImageDraw.Draw(img)
            d.text((240 * E, 14 * E), txt,
                   font=_fonte_ui(13 * E, negrito=True),
                   fill=(245, 245, 247, 255), anchor="mm")
            foto = ImageTk.PhotoImage(
                img.resize((480, 28), Image.LANCZOS))
            _cache_titulo.clear()
            _cache_titulo[txt] = foto
        titulo_canvas.delete("all")
        titulo_canvas.create_image(0, 0, image=foto, anchor="nw")
    tk.Frame(r, bg="#17171d", height=1).pack(fill="x")

    # Faixa da aba, como a barra de abas do Terminal do MacBook:
    # aba ativa em pílula com gradiente (imagem 4x reduzida, sem
    # serrilha), glifo >_ desenhado, × que fecha a janela e botão
    # + que abre um Terminal novo de verdade na pasta atual. À
    # direita, a pasta atual em cinza suave.
    faixa_aba = tk.Frame(r, bg=ABA, height=42, cursor="arrow")
    faixa_aba.pack(fill="x"); faixa_aba.pack_propagate(False)
    aba_canvas = tk.Canvas(faixa_aba, width=860, height=32, bg=ABA,
                           highlightthickness=0, bd=0, cursor="hand2")
    aba_canvas.place(x=14, rely=0.5, anchor="w")
    mais_canvas = tk.Canvas(faixa_aba, width=32, height=32, bg=ABA,
                            highlightthickness=0, bd=0, cursor="hand2")
    mais_canvas.place(relx=1.0, x=-14, rely=0.5, anchor="e")
    # Botão de divisão de painel, como o do Terminal do MacBook:
    # retângulo dividido ao meio desenhado; cheio quando a aba da
    # frente está dividida. Clicar divide, clicar de novo fecha.
    divisao_canvas = tk.Canvas(faixa_aba, width=32, height=32, bg=ABA,
                               highlightthickness=0, bd=0,
                               cursor="hand2")
    divisao_canvas.place(relx=1.0, x=-54, rely=0.5, anchor="e")
    # Botão de marcas, como as marcas do Terminal do MacBook:
    # marcador desenhado com selo de quantos comandos a aba já
    # tem marcados. Clicar abre/fecha o painel de marcas.
    marcas_canvas = tk.Canvas(faixa_aba, width=32, height=32, bg=ABA,
                              highlightthickness=0, bd=0,
                              cursor="hand2")
    marcas_canvas.place(relx=1.0, x=-94, rely=0.5, anchor="e")
    painel_marcas = [None]
    _imgs_marcas = []

    def _desenhar_btn_marcas(hover=False):
        try:
            from PIL import Image, ImageDraw, ImageTk
        except Exception:
            return
        E = 4
        img = Image.new("RGBA", (32 * E, 32 * E), (36, 36, 44, 255))
        d = ImageDraw.Draw(img)
        tom = (72, 72, 84) if (hover or
                               painel_marcas[0] is not None) \
            else (54, 54, 64)
        d.rounded_rectangle([2 * E, 2 * E, 30 * E, 30 * E],
                            radius=9 * E, fill=tom + (255,),
                            outline=(96, 96, 110, 255), width=E)
        # marcador: retangulo com o recorte em V embaixo
        pts = [(11, 6), (21, 6), (21, 26), (16, 21), (11, 26)]
        d.polygon([(x * E, y * E) for x, y in pts],
                  fill=(255, 159, 10, 255))
        d.line([(x * E, y * E) for x, y in pts + [pts[0]]],
               fill=(245, 245, 247, 255), width=2 * E, joint="curve")
        # selo com a contagem real de marcas da aba da frente
        qtd = 0
        if sessoes:
            painel = painel_ativo[0] or sessoes[atual[0]]
            qtd = len(painel.get("marcas") or [])
        if qtd:
            d.ellipse([20 * E, 1 * E, 31 * E, 12 * E],
                      fill=(10, 132, 255, 255),
                      outline=(36, 36, 44, 255), width=E)
            d.text((25.5 * E, 6.5 * E), str(min(qtd, 9)),
                   font=_fonte_ui(8 * E, negrito=True),
                   fill=(255, 255, 255, 255), anchor="mm")
        foto = ImageTk.PhotoImage(img.resize((32, 32), Image.LANCZOS))
        _imgs_marcas[:] = [foto]
        marcas_canvas.delete("all")
        marcas_canvas.create_image(0, 0, image=foto, anchor="nw")
    _desenhar_btn_marcas()
    marcas_canvas.bind("<Enter>",
                       lambda e: _desenhar_btn_marcas(True))
    marcas_canvas.bind("<Leave>",
                       lambda e: _desenhar_btn_marcas(False))
    marcas_canvas.bind("<Button-1>",
                       lambda e: alternar_marcas())
    _imgs_aba = []
    _imgs_mais = []
    _imgs_divisao = []
    _aba_largura = [860]
    _tab_w = [320]
    _hover_aba = [None]

    def _rotulo_aba(sessao):
        if sessao.get("processo"):
            return f"{sessao['processo']} — -{shell}"
        pasta = sessao["pasta"]
        nome = "~" if pasta == os.path.expanduser("~") else \
            os.path.basename(pasta.rstrip(os.sep)) or pasta
        return f"{nome} — -{shell}"

    def _desenhar_abas():
        try:
            from PIL import Image, ImageDraw, ImageTk
        except Exception:
            return
        if not sessoes:
            return
        E = 4
        W = max(200, _aba_largura[0])
        n = len(sessoes)
        gap = 6
        tab_w = (W - gap * (n - 1)) / n
        _tab_w[0] = tab_w
        img = Image.new("RGBA", (W * E, 32 * E), (36, 36, 44, 255))
        d = ImageDraw.Draw(img)
        fonte = _fonte_ui(13 * E)
        for i, sessao in enumerate(sessoes):
            ativa = i == atual[0]
            x0 = i * (tab_w + gap)
            x1 = x0 + tab_w
            if ativa:
                # pílula ativa: gradiente delicado + fio de luz
                grad = Image.new("RGBA", (int(tab_w * E), 30 * E),
                                 (0, 0, 0, 0))
                dg = ImageDraw.Draw(grad)
                for j in range(30 * E):
                    t = j / (30 * E)
                    cor = tuple(int(a + (b - a) * t) for a, b in
                                zip((84, 84, 98), (60, 60, 72)))
                    dg.line([(0, j), (tab_w * E, j)],
                            fill=cor + (255,))
                mascara = Image.new("L", grad.size, 0)
                ImageDraw.Draw(mascara).rounded_rectangle(
                    [0, 0, grad.size[0] - 1, grad.size[1] - 1],
                    radius=10 * E, fill=255)
                img.paste(grad, (int(x0 * E) + E, E), mascara)
                d = ImageDraw.Draw(img)
                d.rounded_rectangle(
                    [(x0 + 1) * E, E, (x1 - 1) * E, 31 * E],
                    radius=10 * E, outline=(122, 122, 138, 255),
                    width=E)
                d.line([((x0 + 14) * E, 2 * E),
                        ((x1 - 14) * E, 2 * E)],
                       fill=(180, 180, 196, 170), width=E)
            else:
                # inativa apagada de verdade (antes quase igual
                # a ativa e nao dava pra saber onde estava)
                d.rounded_rectangle(
                    [(x0 + 1) * E, E, (x1 - 1) * E, 31 * E],
                    radius=10 * E,
                    fill=(48, 48, 58, 255)
                    if _hover_aba[0] == i else (38, 38, 46, 255),
                    outline=(58, 58, 68, 255), width=E)
            # rótulo truncado com … se apertar, medido pra centrar
            # o grupo ícone+rótulo na aba
            rotulo = _rotulo_aba(sessao)
            disp = (tab_w - 72) * E
            while rotulo and d.textlength(rotulo, font=fonte) > disp:
                rotulo = rotulo[:-2].rstrip() + "…"
                if len(rotulo) <= 2:
                    break
            larg_txt = d.textlength(rotulo, font=fonte) / E
            # glifo do Terminal: quadradinho com >_ desenhado
            gx = x0 + (tab_w - (18 + 8 + larg_txt)) / 2
            d.rounded_rectangle([gx * E, 7 * E, (gx + 18) * E, 25 * E],
                                radius=5 * E, fill=(22, 22, 28, 255),
                                outline=(90, 90, 104, 255), width=E)
            d.line([((gx + 4) * E, 12 * E), ((gx + 8) * E, 16 * E),
                    ((gx + 4) * E, 20 * E)],
                   fill=(48, 209, 88, 255), width=2 * E, joint="curve")
            d.line([((gx + 9) * E, 21 * E), ((gx + 14) * E, 21 * E)],
                   fill=(245, 245, 247, 255), width=2 * E)
            cor_txt = (245, 245, 247, 255) if ativa else \
                (205, 205, 212, 255) if _hover_aba[0] == i else \
                (142, 142, 150, 255)
            d.text(((gx + 26) * E, 16 * E), rotulo,
                   font=fonte, fill=cor_txt, anchor="lm")
            # x de fechar so na aba ativa ou sob o mouse, igual
            # ao MacBook (antes toda aba tinha x aceso)
            if tab_w > 90 and (ativa or _hover_aba[0] == i):
                cx, cy, k = (x1 - 16) * E, 16 * E, 4 * E
                for ax, ay, bx, by in ((cx - k, cy - k, cx + k, cy + k),
                                       (cx - k, cy + k, cx + k, cy - k)):
                    d.line([(ax, ay), (bx, by)],
                           fill=(174, 174, 178, 255), width=2 * E)
                    for px, py in ((ax, ay), (bx, by)):
                        d.ellipse([px - E, py - E, px + E, py + E],
                                  fill=(174, 174, 178, 255))
        foto = ImageTk.PhotoImage(img.resize((W, 32), Image.LANCZOS))
        _imgs_aba[:] = [foto] + _imgs_aba[:3]
        aba_canvas.configure(width=W)
        aba_canvas.delete("all")
        aba_canvas.create_image(0, 0, image=foto, anchor="nw")

    def _desenhar_mais(hover=False):
        try:
            from PIL import Image, ImageDraw, ImageTk
        except Exception:
            return
        E = 4
        img = Image.new("RGBA", (32 * E, 32 * E), (36, 36, 44, 255))
        d = ImageDraw.Draw(img)
        tom = (72, 72, 84) if hover else (54, 54, 64)
        d.ellipse([4 * E, 4 * E, 28 * E, 28 * E], fill=tom + (255,),
                   outline=(96, 96, 110, 255), width=E)
        for ax, ay, bx, by in ((16, 11, 16, 21), (11, 16, 21, 16)):
            d.line([(ax * E, ay * E), (bx * E, by * E)],
                   fill=(245, 245, 247, 255), width=2 * E)
            for px, py in ((ax * E, ay * E), (bx * E, by * E)):
                d.ellipse([px - E, py - E, px + E, py + E],
                          fill=(245, 245, 247, 255))
        foto = ImageTk.PhotoImage(img.resize((32, 32), Image.LANCZOS))
        _imgs_mais[:] = [foto]
        mais_canvas.delete("all")
        mais_canvas.create_image(0, 0, image=foto, anchor="nw")
    _desenhar_mais()
    mais_canvas.bind("<Enter>", lambda e: _desenhar_mais(True))
    mais_canvas.bind("<Leave>", lambda e: _desenhar_mais(False))
    mais_canvas.bind("<Button-1>", lambda e: nova_aba())

    def _desenhar_btn_divisao(hover=False):
        try:
            from PIL import Image, ImageDraw, ImageTk
        except Exception:
            return
        dividida = bool(sessoes and
                        sessoes[atual[0]].get("divisao") is not None)
        E = 4
        img = Image.new("RGBA", (32 * E, 32 * E), (36, 36, 44, 255))
        d = ImageDraw.Draw(img)
        tom = (72, 72, 84) if (hover or dividida) else (54, 54, 64)
        d.rounded_rectangle([2 * E, 2 * E, 30 * E, 30 * E],
                            radius=9 * E, fill=tom + (255,),
                            outline=(96, 96, 110, 255), width=E)
        # retângulo com a divisória horizontal no meio; o painel
        # de baixo tingido quando a divisão está aberta
        d.rounded_rectangle([8 * E, 7 * E, 24 * E, 25 * E],
                            radius=3 * E,
                            fill=(22, 22, 28, 255),
                            outline=(210, 210, 218, 255), width=2 * E)
        if dividida:
            d.rounded_rectangle([9 * E, 17 * E, 23 * E, 24 * E],
                                radius=2 * E, fill=(48, 209, 88, 255))
        d.line([(8 * E, 16 * E), (24 * E, 16 * E)],
               fill=(210, 210, 218, 255), width=2 * E)
        foto = ImageTk.PhotoImage(img.resize((32, 32), Image.LANCZOS))
        _imgs_divisao[:] = [foto]
        divisao_canvas.delete("all")
        divisao_canvas.create_image(0, 0, image=foto, anchor="nw")
    _desenhar_btn_divisao()
    divisao_canvas.bind("<Enter>",
                        lambda e: _desenhar_btn_divisao(True))
    divisao_canvas.bind("<Leave>",
                        lambda e: _desenhar_btn_divisao(False))
    divisao_canvas.bind("<Button-1>",
                        lambda e: alternar_divisao())

    def _clique_aba(e):
        if not sessoes:
            return
        passo = _tab_w[0] + 6
        i = min(len(sessoes) - 1, max(0, int(e.x // passo)))
        local = e.x - i * passo
        if _tab_w[0] > 90 and local > _tab_w[0] - 30:
            fechar_aba(sessoes[i], inteiro=True)
        else:
            ativar_aba(i)
    aba_canvas.bind("<Button-1>", _clique_aba)

    def _hover_abas(e):
        if not sessoes:
            return
        passo = _tab_w[0] + 6
        i = min(len(sessoes) - 1, max(0, int(e.x // passo)))
        if i != _hover_aba[0]:
            _hover_aba[0] = i
            _desenhar_abas()

    def _sair_abas(_e=None):
        if _hover_aba[0] is not None:
            _hover_aba[0] = None
            _desenhar_abas()
    aba_canvas.bind("<Motion>", _hover_abas)
    aba_canvas.bind("<Leave>", _sair_abas)

    def _faixa_redimensionou(e):
        nova = max(200, e.width - 14 - 132)
        if abs(nova - _aba_largura[0]) > 2:
            _aba_largura[0] = nova
            _desenhar_abas()
    faixa_aba.bind("<Configure>", _faixa_redimensionou)
    tk.Frame(r, bg="#101016", height=1).pack(fill="x")

    # Barra de busca (Cmd+F/Ctrl+F), como a do Terminal do
    # MacBook: pílula com lupa, contagem "3 de 12" e setas pra
    # anterior/próxima. Fica escondida até pedirem.
    busca_frame = tk.Frame(r, bg=ABA, height=46, cursor="arrow")
    busca_frame.pack(fill="x", before=None)
    busca_frame.pack_propagate(False)
    busca_frame.pack_forget()
    busca_canvas = tk.Canvas(busca_frame, width=340, height=32, bg=ABA,
                             highlightthickness=0, bd=0,
                             cursor="xterm")
    busca_canvas.place(x=14, rely=0.5, anchor="w")
    busca_entry = tk.Entry(busca_frame, bg="#34343e", fg=TEXTO,
                           insertbackground=TEXTO, relief="flat",
                           bd=0, highlightthickness=0,
                           font=("Noto Sans", 13), cursor="xterm",
                           selectbackground="#2f5f8f",
                           selectforeground="white")
    busca_entry.place(x=52, rely=0.5, anchor="w", width=272, height=28)
    busca_conta = tk.Canvas(busca_frame, width=140, height=32, bg=ABA,
                            highlightthickness=0, bd=0,
                            cursor="arrow")
    busca_conta.place(x=366, rely=0.5, anchor="w")
    busca_botoes = tk.Canvas(busca_frame, width=104, height=32, bg=ABA,
                             highlightthickness=0, bd=0, cursor="hand2")
    busca_botoes.place(relx=1.0, x=-14, rely=0.5, anchor="e")
    _imgs_busca = []
    _busca_foco = [False]
    _busca_placeholder = [False]
    _hover_busca_btn = [None]
    busca_aberta = [False]
    busca_idx = [0]
    busca_total = [0]

    def _desenhar_busca():
        try:
            from PIL import Image, ImageDraw, ImageTk
        except Exception:
            return
        E = 4
        img = Image.new("RGBA", (340 * E, 32 * E), (36, 36, 44, 255))
        d = ImageDraw.Draw(img)
        # fundo igual ao do campo (sem costura retangular dentro
        # da pilula); com foco, anel azul como nos outros apps
        d.rounded_rectangle([E, E, 339 * E, 31 * E], radius=10 * E,
                            fill=(52, 52, 62, 255),
                            outline=(10, 132, 255, 255)
                            if _busca_foco[0] else
                            (96, 96, 110, 255),
                            width=(2 if _busca_foco[0] else 1) * E)
        if not _busca_foco[0]:
            d.line([(16 * E, 2 * E), (324 * E, 2 * E)],
                   fill=(140, 140, 156, 130), width=E)
        # lupa desenhada
        d.ellipse([14 * E, 9 * E, 26 * E, 21 * E],
                  outline=(174, 174, 178, 255), width=2 * E)
        d.line([(24 * E, 19 * E), (30 * E, 25 * E)],
               fill=(174, 174, 178, 255), width=2 * E)
        foto = ImageTk.PhotoImage(img.resize((340, 32), Image.LANCZOS))
        img2 = Image.new("RGBA", (140 * E, 32 * E), (36, 36, 44, 255))
        d2 = ImageDraw.Draw(img2)
        termo = "" if _busca_placeholder[0] else busca_entry.get()
        if termo and busca_total[0]:
            txt = f"{busca_idx[0] + 1} de {busca_total[0]}"
        elif termo:
            txt = "Sem resultados"
        else:
            txt = ""
        if txt:
            d2.text((6 * E, 16 * E), txt, font=_fonte_ui(12 * E),
                    fill=(174, 174, 178, 255), anchor="lm")
        foto2 = ImageTk.PhotoImage(img2.resize((140, 32), Image.LANCZOS))
        img3 = Image.new("RGBA", (104 * E, 32 * E), (36, 36, 44, 255))
        d3 = ImageDraw.Draw(img3)
        for idx_b, (cx, sentido) in enumerate(((18, -1), (54, 1))):
            d3.ellipse([(cx - 14) * E, 2 * E, (cx + 14) * E, 30 * E],
                       fill=(72, 72, 84, 255)
                       if _hover_busca_btn[0] == idx_b else
                       (54, 54, 64, 255),
                       outline=(110, 110, 124, 255)
                       if _hover_busca_btn[0] == idx_b else
                       (96, 96, 110, 255), width=E)
            d3.line([((cx - 5) * E, (16 + 3 * sentido) * E),
                     (cx * E, (16 - 4 * sentido) * E),
                     ((cx + 5) * E, (16 + 3 * sentido) * E)],
                    fill=(245, 245, 247, 255), width=2 * E,
                    joint="curve")
        cx = 90
        d3.ellipse([(cx - 14) * E, 2 * E, (cx + 14) * E, 30 * E],
                   fill=(72, 72, 84, 255)
                   if _hover_busca_btn[0] == 2 else (54, 54, 64, 255),
                   outline=(110, 110, 124, 255)
                   if _hover_busca_btn[0] == 2 else
                   (96, 96, 110, 255), width=E)
        k = 4
        for ax, ay, bx, by in ((cx - k, 16 - k, cx + k, 16 + k),
                               (cx - k, 16 + k, cx + k, 16 - k)):
            d3.line([(ax * E, ay * E), (bx * E, by * E)],
                    fill=(245, 245, 247, 255), width=2 * E)
        foto3 = ImageTk.PhotoImage(img3.resize((104, 32), Image.LANCZOS))
        _imgs_busca[:] = [foto, foto2, foto3]
        for canvas, f in ((busca_canvas, foto), (busca_conta, foto2),
                          (busca_botoes, foto3)):
            canvas.delete("all")
            canvas.create_image(0, 0, image=f, anchor="nw")

    def _clique_busca_botoes(e):
        if e.x < 36:
            atualizar_busca(-1)
        elif e.x < 72:
            atualizar_busca(1)
        else:
            fechar_busca()
    busca_botoes.bind("<Button-1>", _clique_busca_botoes)

    def _hover_busca(e):
        novo = 0 if e.x < 36 else 1 if e.x < 72 else 2
        if novo != _hover_busca_btn[0]:
            _hover_busca_btn[0] = novo
            _desenhar_busca()
    busca_botoes.bind("<Motion>", _hover_busca)
    busca_botoes.bind("<Leave>", lambda e: (
        _hover_busca_btn.__setitem__(0, None), _desenhar_busca()))
    busca_canvas.bind("<Button-1>",
                      lambda e: busca_entry.focus_force())

    def _busca_ganhou_foco(_e=None):
        _busca_foco[0] = True
        if _busca_placeholder[0]:
            _busca_placeholder[0] = False
            busca_entry.delete(0, "end")
            busca_entry.configure(fg=TEXTO)
        _desenhar_busca()

    def _busca_perdeu_foco(_e=None):
        _busca_foco[0] = False
        if not busca_entry.get():
            _busca_placeholder[0] = True
            busca_entry.configure(fg=SUAVE)
            busca_entry.insert(0, "Buscar")
        _desenhar_busca()
    busca_entry.bind("<FocusIn>", _busca_ganhou_foco)
    busca_entry.bind("<FocusOut>", _busca_perdeu_foco)

    corpo = tk.Frame(r, bg=perfil()[2])
    corpo.pack(fill="both", expand=True)

    def _cor_foco(pf):
        # prompt misturado com o fundo: marca o painel ativo sem
        # a linha verde neon de ponta a ponta da foto de antes
        try:
            a = tuple(int(pf[5][i:i + 2], 16) for i in (1, 3, 5))
            b = tuple(int(pf[2][i:i + 2], 16) for i in (1, 3, 5))
            return "#%02x%02x%02x" % tuple(
                int(x * 0.35 + y * 0.65) for x, y in zip(a, b))
        except Exception:
            return pf[5]

    def criar_sessao(pasta):
        pf = perfil()
        frame = tk.Frame(corpo, bg=pf[2])
        frame.place(x=0, y=0, relwidth=1, relheight=1)
        t = tk.Text(frame, bg=pf[2], fg=pf[3], font=fonte_mono(), bd=0,
                    highlightthickness=0, wrap="word", padx=16, pady=14,
                    spacing1=0, spacing3=1, cursor="xterm",
                    insertbackground=pf[6], insertwidth=9,
                    insertontime=5000, insertofftime=200,
                    selectbackground=pf[7],
                    selectforeground="white")
        t.pack(side="left", fill="both", expand=True)
        # Barra de rolagem fina e arredondada (imagem 4x, sem
        # serrilha) encostada na direita, como a do macOS: só
        # aparece quando há texto fora da tela e dá pra arrastar.
        rolagem = tk.Canvas(frame, width=12, bg=pf[2],
                            highlightthickness=0, bd=0,
                            cursor="arrow")
        rolagem.pack(side="right", fill="y")
        # Fio de cor no topo do painel focado (só aparece com a
        # aba dividida, pra saber onde o teclado está).
        foco_linha = tk.Frame(frame, bg=_cor_foco(pf), height=2)
        sessao = {"pasta": pasta, "anterior": None,
                  "divisao": None, "pai": None, "fracao": 0.5,
                  "divisor": None, "img_divisor": None,
                  "foco_linha": foco_linha,
                  "historico": _carregar_historico(),
                  "indice": None, "rodando": None, "processo": None,
                  "busca_hist": None,
                  "inicio_linha": None, "texto": t, "frame": frame,
                  "rolagem": rolagem, "ansi": [],
                  "numero": contador_tty[0], "rol": (0.0, 1.0),
                  "cache_rol": {}, "hover_rol": False, "marcas": [],
                  "marca_idx": None}
        contador_tty[0] += 1

        def _desenhar_rolagem():
            ini, fim = sessao["rol"]
            alt = rolagem.winfo_height()
            rolagem.delete("all")
            if alt <= 40 or (ini <= 0.001 and fim >= 0.999):
                return
            # recuada dos cantos arredondados (antes o polegar
            # encostava no canto de baixo da janela)
            y0 = int(12 + ini * (alt - 24))
            y1 = min(alt - 12,
                     max(int(12 + fim * (alt - 24)), y0 + 36))
            chave = (alt, y0, y1, sessao["hover_rol"])
            foto = sessao["cache_rol"].get(chave)
            if foto is None:
                try:
                    from PIL import Image, ImageDraw, ImageTk
                except Exception:
                    return
                E = 4
                _fundo = tuple(int(perfil()[2][i:i + 2], 16)
                               for i in (1, 3, 5))
                img = Image.new("RGBA", (12 * E, alt * E),
                                _fundo + (255,))
                _d = ImageDraw.Draw(img)
                _larg = (2, 10) if sessao["hover_rol"] else (3, 9)
                _d.rounded_rectangle(
                    [_larg[0] * E, y0 * E, _larg[1] * E, y1 * E],
                    radius=3 * E,
                    fill=(130, 130, 144, 255)
                    if sessao["hover_rol"] else (90, 90, 102, 255),
                    outline=(170, 170, 182, 120), width=E)
                foto = ImageTk.PhotoImage(
                    img.resize((12, alt), Image.LANCZOS))
                sessao["cache_rol"] = {chave: foto}
            rolagem.create_image(0, 0, image=foto, anchor="nw")

        def _ao_rolar(ini, fim):
            sessao["rol"] = (float(ini), float(fim))
            _desenhar_rolagem()
        t.configure(yscrollcommand=_ao_rolar)
        rolagem.bind("<Configure>", lambda e: _desenhar_rolagem())

        def _arrastar(e):
            alt = rolagem.winfo_height()
            if alt > 12:
                t.yview_moveto(max(0.0, min(1.0,
                                            (e.y - 6) / (alt - 12))))
        rolagem.bind("<Button-1>", _arrastar)
        rolagem.bind("<B1-Motion>", _arrastar)
        rolagem.bind("<Enter>", lambda e: (
            sessao.__setitem__("hover_rol", True),
            _desenhar_rolagem()))
        rolagem.bind("<Leave>", lambda e: (
            sessao.__setitem__("hover_rol", False),
            _desenhar_rolagem()))
        t.tag_configure("suave", foreground=pf[4])
        t.tag_configure("prompt", foreground=pf[5])
        t.tag_configure("prompt_nome", foreground=pf[3],
                        font=fonte_mono(negrito=True))
        t.tag_configure("negrito", font=fonte_mono(negrito=True))
        t.tag_configure("italico", font=fonte_mono(italico=True))
        t.tag_configure("sublinhado", underline=True)
        t.tag_configure("busca", background="#ffd60a",
                        foreground="#1b1b21")
        t.tag_configure("busca_atual", background="#ff9f0a",
                        foreground="#1b1b21")
        t.tag_configure("marca", background="#31435c")
        # Cores ANSI básicas no tom do perfil escuro do Mac;
        # 256 cores/truecolor são criadas sob demanda no escrever.
        for cod, cor in ((30, "#636366"), (31, "#ff6961"),
                         (32, "#30d158"), (33, "#ffd60a"),
                         (34, "#64d2ff"), (35, "#ff9ff3"),
                         (36, "#64d2ff"), (37, TEXTO),
                         (90, "#8e8e93"), (91, "#ff6961"),
                         (92, "#30d158"), (93, "#ffd60a"),
                         (94, "#64d2ff"), (95, "#ff9ff3"),
                         (96, "#7de3fc"), (97, "#ffffff")):
            t.tag_configure(f"ansi{cod}", foreground=cor)
        t.tag_raise("marca")
        t.tag_raise("busca")
        t.tag_raise("busca_atual")
        ligar_teclas(sessao)
        return sessao

    def pasta_curta(sessao=None):
        casa = os.path.expanduser("~")
        pasta = (sessao or estado._s())["pasta"]
        if pasta == casa:
            return "~"
        if pasta.startswith(casa + os.sep):
            return "~" + pasta[len(casa):]
        return pasta

    def prompt():
        return f"{maquina}:{pasta_curta()} {usuario}$ "

    def _atualizar_cabecalho():
        if not sessoes:
            return
        _desenhar_abas()
        _desenhar_btn_divisao()
        try:
            import tkinter.font as tkfont
            f = tkfont.Font(font=fonte_mono())
            larg_char = f.measure("M") or 8
            altura_linha = f.metrics("linespace") or 20
            t = estado._s()["texto"]
            cols = max(20, (t.winfo_width() - 32) // larg_char)
            linhas = max(5, (t.winfo_height() - 28) //
                         (altura_linha + 1))
            _desenhar_titulo(
                f"{usuario} — -{shell} — {cols}×{linhas}")
        except Exception:
            pass

    def _cor_256(n):
        if n < 16:
            base = ("#636366", "#ff6961", "#30d158", "#ffd60a",
                    "#64d2ff", "#ff9ff3", "#64d2ff", "#f5f5f7",
                    "#8e8e93", "#ff6961", "#30d158", "#ffd60a",
                    "#64d2ff", "#ff9ff3", "#7de3fc", "#ffffff")
            return base[n]
        if n < 232:
            n -= 16
            niveis = (0, 95, 135, 175, 215, 255)
            return "#%02x%02x%02x" % (niveis[n // 36],
                                      niveis[(n // 6) % 6],
                                      niveis[n % 6])
        v = 8 + 10 * (n - 232)
        return "#%02x%02x%02x" % (v, v, v)

    def escrever(trecho, tag=None, sessao=None):
        # Saída com cores ANSI (ls --color, grep --color, pip,
        # git) é desenhada colorida como num Terminal de verdade:
        # básicas, 256 cores, truecolor, fundo, negrito, itálico
        # e sublinhado. OSC (título da janela etc.) e o sino somem,
        # e o \r das barras de progresso reescreve a linha.
        sessao = sessao or estado._s()
        t = sessao["texto"]
        trecho = re.sub(r"\x1b\][^\x07\x1b]*(\x07|\x1b\\)", "",
                        trecho).replace("\x07", "")
        trecho = trecho.replace("\r\n", "\n")
        if "\r" in trecho:
            trecho = trecho.split("\r")[-1]
            try:
                t.delete("end-1c linestart", "end-1c")
            except Exception:
                pass
        ansi = sessao["ansi"]

        def _trocar(prefixo, novo):
            ansi[:] = [x for x in ansi
                       if not x.startswith(prefixo)]
            if novo:
                ansi.append(novo)

        def _tag_cor(cor, fundo=False):
            nome = ("fundo_" if fundo else "cor_") + cor[1:]
            if nome not in t.tag_names():
                t.tag_configure(nome, **{"background" if fundo
                                         else "foreground": cor})
                t.tag_raise("busca")
                t.tag_raise("busca_atual")
            return nome

        if "\x1b[" in trecho:
            for parte in re.split(r"(\x1b\[[0-9;]*m)", trecho):
                m = re.fullmatch(r"\x1b\[([0-9;]*)m", parte)
                if m:
                    codigos = [int(c) if c else 0 for c in
                               (m.group(1) or "0").split(";")]
                    i = 0
                    while i < len(codigos):
                        cod = codigos[i]
                        if cod == 0:
                            ansi.clear()
                        elif cod == 1 and "negrito" not in ansi:
                            ansi.append("negrito")
                        elif cod == 3 and "italico" not in ansi:
                            ansi.append("italico")
                        elif cod == 4 and "sublinhado" not in ansi:
                            ansi.append("sublinhado")
                        elif cod == 22 and "negrito" in ansi:
                            ansi.remove("negrito")
                        elif cod == 23 and "italico" in ansi:
                            ansi.remove("italico")
                        elif cod == 24 and "sublinhado" in ansi:
                            ansi.remove("sublinhado")
                        elif 30 <= cod <= 37 or 90 <= cod <= 97:
                            _trocar("ansi", f"ansi{cod}")
                            _trocar("cor_", None)
                        elif 40 <= cod <= 47 or 100 <= cod <= 107:
                            mapa = {40: "#636366", 41: "#ff6961",
                                    42: "#30d158", 43: "#ffd60a",
                                    44: "#64d2ff", 45: "#ff9ff3",
                                    46: "#64d2ff", 47: TEXTO,
                                    100: "#8e8e93", 101: "#ff6961",
                                    102: "#30d158", 103: "#ffd60a",
                                    104: "#64d2ff", 105: "#ff9ff3",
                                    106: "#7de3fc", 107: "#ffffff"}
                            _trocar("fundo_",
                                    _tag_cor(mapa[cod], fundo=True))
                        elif cod == 39:
                            _trocar("ansi", None)
                            _trocar("cor_", None)
                        elif cod == 49:
                            _trocar("fundo_", None)
                        elif cod in (38, 48):
                            fundo = cod == 48
                            cor = None
                            if i + 2 < len(codigos) and \
                                    codigos[i + 1] == 5:
                                cor = _cor_256(codigos[i + 2] % 256)
                                i += 2
                            elif i + 4 < len(codigos) and \
                                    codigos[i + 1] == 2:
                                cor = "#%02x%02x%02x" % tuple(
                                    max(0, min(255, c)) for c in
                                    codigos[i + 2:i + 5])
                                i += 4
                            if cor:
                                if fundo:
                                    _trocar("fundo_", _tag_cor(
                                        cor, fundo=True))
                                else:
                                    _trocar("ansi", None)
                                    _trocar("cor_", _tag_cor(cor))
                        i += 1
                    continue
                parte = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", parte)
                if parte:
                    t.insert("end", parte,
                             tuple(ansi) or (tag or ()))
            t.see("end")
            return
        t.insert("end", trecho, tag or ())
        t.see("end")

    def nova_linha(sessao=None):
        sessao = sessao or estado._s()
        escrever(f"{maquina}:{pasta_curta(sessao)} ", "prompt_nome",
                 sessao=sessao)
        escrever(f"{usuario}$ ", "prompt", sessao=sessao)
        sessao["inicio_linha"] = sessao["texto"].index("insert-0c")
        sessao["texto"].mark_set("insert", "end")
        if sessao is estado._s():
            _atualizar_cabecalho()

    def limpar(sessao=None):
        sessao = sessao or estado._s()
        sessao["busca_hist"] = None
        sessao["marcas"] = []
        sessao["marca_idx"] = None
        sessao["texto"].delete("1.0", "end")
        nova_linha(sessao)
        _desenhar_btn_marcas()

    def executar(comando, sessao=None):
        sessao = sessao or estado._s()
        comando = comando.strip()
        if not comando:
            nova_linha(sessao); return
        if not sessao["historico"] or \
                sessao["historico"][-1] != comando:
            sessao["historico"].append(comando)
            _salvar_historico(comando)
        sessao["indice"] = None
        try:
            _linha_marca = int((sessao["inicio_linha"]
                                or "1.0").split(".")[0])
        except Exception:
            _linha_marca = 1
        marca = {"comando": comando, "linha": _linha_marca,
                 "hora": datetime.datetime.now(),
                 "pasta": pasta_curta(sessao), "codigo": None,
                 "duracao": None, "inicio": time.monotonic()}
        sessao["marcas"].append(marca)
        del sessao["marcas"][:-50]
        sessao["marca_idx"] = None
        sessao["texto"].tag_remove("marca", "1.0", "end")
        _desenhar_btn_marcas()

        def _fechar_marca(codigo):
            marca["codigo"] = codigo
            marca["duracao"] = max(
                0.0, time.monotonic() - marca["inicio"])
            if painel_marcas[0] is not None:
                _desenhar_painel_marcas()
        if comando in ("exit", "logout"):
            fechar_aba(sessao); return
        if comando == "clear":
            limpar(sessao); return
        if comando == "history -c":
            sessao["historico"] = []
            try:
                os.remove(_arq_historico())
            except Exception:
                pass
            _fechar_marca(0)
            nova_linha(sessao); return
        if comando == "history":
            for i, cmd in enumerate(sessao["historico"], 1):
                escrever(f"{i:5d}  {cmd}\n", sessao=sessao)
            _fechar_marca(0)
            nova_linha(sessao); return
        if comando == "cd" or comando.startswith("cd "):
            destino = comando[2:].strip().strip("\"'") or "~"
            if destino == "-":
                if not sessao["anterior"]:
                    escrever(f"-{shell}: cd: OLDPWD not set\n",
                             sessao=sessao)
                    _fechar_marca(1)
                    nova_linha(sessao); return
                destino = sessao["anterior"]
                voltar = True
            else:
                voltar = False
            destino = os.path.expanduser(os.path.expandvars(destino))
            if not os.path.isabs(destino):
                destino = os.path.join(sessao["pasta"], destino)
            destino = os.path.normpath(destino)
            _cd_ok = os.path.isdir(destino)
            if _cd_ok:
                sessao["anterior"] = sessao["pasta"]
                sessao["pasta"] = destino
                if voltar:
                    escrever(pasta_curta(sessao) + "\n",
                             sessao=sessao)
            else:
                escrever(f"-{shell}: cd: {comando[2:].strip()}: "
                         "pasta não encontrada\n", sessao=sessao)
            _fechar_marca(0 if _cd_ok else 1)
            nova_linha(sessao); return

        def trabalho():
            # ls/grep coloridos como no Terminal do MacBook (a
            # saída passa por cano, então pede a cor na mão; o
            # escrever() desenha os códigos ANSI).
            rodar_cmd = comando
            primeiro = comando.split(None, 1)[0] if comando else ""
            if primeiro in ("ls", "grep", "egrep", "fgrep") and \
                    "--color" not in comando:
                rodar_cmd = comando.replace(
                    primeiro, primeiro + " --color=always", 1)
            sessao["processo"] = primeiro
            r.after(0, _desenhar_abas)
            _codigo = 1
            try:
                proc = subprocess.Popen(
                    rodar_cmd, shell=True, cwd=sessao["pasta"],
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, bufsize=1,
                    env={**os.environ, "TERM": "xterm-256color",
                         "LS_COLORS": "di=1;36:ln=1;35:ex=1;32:"
                         "*.png=35:*.jpg=35:*.jpeg=35:*.gif=35:"
                         "*.zip=31:*.gz=31:*.pdf=33:*.3mf=33:"
                         "*.stl=33"})
                sessao["rodando"] = proc
                for linha in proc.stdout:
                    r.after(0, escrever, linha, None, sessao)
                proc.wait()
                _codigo = proc.returncode
            except Exception as erro:
                r.after(0, escrever, f"{erro}\n", None, sessao)
            finally:
                sessao["rodando"] = None
                sessao["processo"] = None
                r.after(0, _fechar_marca, _codigo)
                r.after(0, _desenhar_abas)
                r.after(0, nova_linha, sessao)
        threading.Thread(target=trabalho, daemon=True).start()

    def ao_enter(_e=None):
        if estado["busca_hist"] is not None:
            return fechar_busca_hist(rodar=True)
        inicio = estado["inicio_linha"] or "1.0"
        comando = texto.get(inicio, "end-1c")
        escrever("\n")
        if estado["rodando"] is None:
            executar(comando)
        return "break"

    def trocar_linha(novo):
        inicio = estado["inicio_linha"]
        if inicio:
            texto.delete(inicio, "end-1c")
            texto.insert(inicio, novo)
            texto.mark_set("insert", "end")
            texto.see("end")

    def historico(delta):
        if estado["busca_hist"] is not None:
            return abrir_busca_hist() if delta < 0 else \
                _tecla_busca_hist(type("E", (), {"keysym": "Down",
                                                 "char": "",
                                                 "state": 0})())
        hist = estado["historico"]
        if not hist or estado["rodando"] is not None:
            return "break"
        if estado["indice"] is None:
            estado["indice"] = len(hist) - 1 if delta < 0 else len(hist)
        else:
            estado["indice"] = max(0, min(len(hist),
                                           estado["indice"] + delta))
        trocar_linha(hist[estado["indice"]]
                     if estado["indice"] < len(hist) else "")
        return "break"

    def _procurar_hist(termo, desde=None, direcao=-1):
        hist = estado["historico"]
        if not hist:
            return None
        if desde is None:
            desde = len(hist) - 1 if direcao < 0 else 0
        i = desde
        while 0 <= i < len(hist):
            if termo.lower() in hist[i].lower():
                return i
            i += direcao
        return None

    def _desenhar_busca_hist():
        # Linha do bash: (reverse-i-search)`termo': comando, com
        # o cursor dentro das aspas e o trecho achado destacado.
        b = estado["busca_hist"]
        inicio = estado["inicio_linha"]
        if not b or not inicio:
            return
        hist = estado["historico"]
        cmd = hist[b["indice"]] if b["indice"] is not None else ""
        rotulo = ("(failed reverse-i-search)"
                  if b["termo"] and not cmd else "(reverse-i-search)")
        prefixo = rotulo + "`"
        texto.delete(inicio, "end-1c")
        texto.insert(inicio, prefixo, "suave")
        texto.insert("end-1c", b["termo"], "prompt")
        texto.insert("end-1c", "': ", "suave")
        if cmd:
            pos = cmd.lower().find(b["termo"].lower()) \
                if b["termo"] else -1
            if pos >= 0:
                texto.insert("end-1c", cmd[:pos])
                texto.insert("end-1c",
                             cmd[pos:pos + len(b["termo"])],
                             "busca_atual")
                texto.insert("end-1c", cmd[pos + len(b["termo"]):])
            else:
                texto.insert("end-1c", cmd)
        texto.mark_set(
            "insert", f"{inicio}+{len(prefixo) + len(b['termo'])}c")
        texto.see("end")

    def abrir_busca_hist(_e=None):
        # Ctrl+R como no Terminal do MacBook (bash): procura no
        # historico enquanto digita; Ctrl+R de novo acha o
        # comando anterior com o mesmo trecho.
        if estado["rodando"] is not None:
            return "break"
        b = estado["busca_hist"]
        if b is not None:
            if b["indice"] is not None:
                achado = _procurar_hist(b["termo"], b["indice"] - 1)
                if achado is not None:
                    b["indice"] = achado
            _desenhar_busca_hist()
            return "break"
        inicio = estado["inicio_linha"]
        original = texto.get(inicio, "end-1c") if inicio else ""
        if inicio:
            # A busca ocupa o lugar do prompt, como no bash.
            comeco = texto.index(f"{inicio} linestart")
            texto.delete(comeco, inicio)
            estado["inicio_linha"] = comeco
        estado["busca_hist"] = {
            "termo": original, "original": original,
            "indice": _procurar_hist(original)}
        _desenhar_busca_hist()
        return "break"

    def fechar_busca_hist(aceitar=False, rodar=False):
        b = estado["busca_hist"]
        if b is None:
            return "break"
        hist = estado["historico"]
        cmd = hist[b["indice"]] if b["indice"] is not None else ""
        estado["busca_hist"] = None
        texto.delete("end-1c linestart", "end-1c")
        nova_linha()
        trocar_linha(cmd if (aceitar or rodar) and cmd
                     else b["original"])
        if rodar and cmd:
            escrever("\n")
            executar(cmd)
        return "break"

    def _tecla_busca_hist(e):
        # Enquanto a busca esta aberta, toda tecla mexe nela:
        # nada vaza pra linha de comando por baixo.
        b = estado["busca_hist"]
        if e.keysym in ("Return", "KP_Enter"):
            return fechar_busca_hist(rodar=True)
        if e.keysym in ("Escape", "Tab", "Left", "Right",
                        "Home", "End"):
            return fechar_busca_hist(
                aceitar=e.keysym != "Escape")
        if e.keysym == "BackSpace":
            b["termo"] = b["termo"][:-1]
            b["indice"] = _procurar_hist(b["termo"])
            _desenhar_busca_hist()
            return "break"
        if e.keysym == "Up":
            return abrir_busca_hist()
        if e.keysym == "Down":
            if b["indice"] is not None:
                achado = _procurar_hist(b["termo"], b["indice"] + 1,
                                        direcao=1)
                if achado is not None:
                    b["indice"] = achado
            _desenhar_busca_hist()
            return "break"
        if e.state & 0x4:  # Ctrl
            if e.keysym.lower() == "r":
                return abrir_busca_hist()
            if e.keysym.lower() in ("g", "c"):
                return fechar_busca_hist()
            if e.keysym.lower() == "u":
                b["termo"] = ""
                b["indice"] = _procurar_hist("")
                _desenhar_busca_hist()
            elif e.keysym.lower() == "w":
                b["termo"] = b["termo"].rstrip().rsplit(" ", 1)[0] \
                    if " " in b["termo"].rstrip() else ""
                b["indice"] = _procurar_hist(b["termo"])
                _desenhar_busca_hist()
            return "break"
        if e.char and ord(e.char) >= 32:
            b["termo"] += e.char
            b["indice"] = _procurar_hist(b["termo"])
            _desenhar_busca_hist()
        return "break"

    def proteger(e):
        if estado["busca_hist"] is not None:
            return _tecla_busca_hist(e)
        # Nada de apagar o prompt nem editar o que já rodou.
        inicio = estado["inicio_linha"]
        if inicio and texto.compare("insert", "<", inicio):
            # Clicou no texto antigo (ou no outro painel) e
            # comecou a digitar: o cursor pula pro prompt e a
            # letra entra, como no Terminal do MacBook — nada
            # de engolir a primeira letra do comando.
            texto.mark_set("insert", "end")
            texto.see("end")
            if e.keysym not in ("Left", "Right", "Up", "Down",
                                "Home", "End") and not (
                    e.char and ord(e.char) >= 32
                    and not (e.state & 0x4)):
                return "break"
        if e.keysym == "BackSpace" and inicio and \
                texto.compare("insert", "<=", inicio):
            return "break"
        if e.keysym == "Home" and inicio:
            texto.mark_set("insert", inicio)
            return "break"
        return None

    def edicao_teclado(acao):
        # Atalhos de edição do Terminal do MacBook (bash): mexem só
        # no comando sendo digitado, nunca no prompt nem no que já
        # rodou.
        inicio = estado["inicio_linha"]
        if not inicio:
            return "break"
        if acao == "inicio":
            texto.mark_set("insert", inicio)
        elif acao == "fim":
            texto.mark_set("insert", "end")
        elif acao == "apagar_linha":
            texto.delete(inicio, "end-1c")
            texto.mark_set("insert", inicio)
        elif acao == "apagar_ate_fim":
            if texto.compare("insert", ">=", inicio):
                texto.delete("insert", "end-1c")
        elif acao == "apagar_palavra":
            if texto.compare("insert", ">", inicio):
                antes = texto.get(inicio, "insert")
                corte = len(antes.rstrip())
                while corte > 0 and not antes[corte - 1].isspace():
                    corte -= 1
                texto.delete(f"{inicio}+{corte}c", "insert")
        texto.see("insert")
        return "break"

    def cancelar(_e=None):
        # Ctrl+C como no Mac: interrompe o comando rodando ou
        # cancela a linha sendo digitada, mostrando ^C e abrindo
        # um prompt novo.
        if estado["busca_hist"] is not None:
            return fechar_busca_hist()
        if estado["rodando"] is not None:
            try:
                estado["rodando"].terminate()
            except Exception:
                pass
            escrever("^C\n")
            return "break"
        escrever("^C\n")
        estado["indice"] = None
        nova_linha()
        return "break"

    def completar_tab(_e=None):
        # Tab como no Terminal do macOS: autocompleta a última
        # palavra do comando como caminho da pasta atual (aceita
        # "~/" e subpastas). Opção única completa tudo ("/" se for
        # pasta, espaço se for arquivo); várias completam até o
        # prefixo comum e, sem avanço, listam as opções e
        # redesenham o prompt sem perder o que foi digitado.
        if estado["busca_hist"] is not None:
            return fechar_busca_hist(aceitar=True)
        inicio = estado["inicio_linha"]
        if not inicio or estado["rodando"] is not None:
            return "break"
        linha = texto.get(inicio, "end-1c")
        corte = max(linha.rfind(" "), linha.rfind("\t")) + 1
        parcial = linha[corte:]
        if not parcial:
            return "break"
        if "/" in parcial:
            prefixo, _, nome = parcial.rpartition("/")
            prefixo += "/"
        else:
            prefixo, nome = "", parcial
        base = os.path.expanduser(prefixo) if prefixo else ""
        pasta = (base if os.path.isabs(base)
                 else os.path.join(estado["pasta"], base))
        try:
            opcoes = sorted(n for n in os.listdir(pasta)
                            if n.startswith(nome)
                            and (nome.startswith(".")
                                 or not n.startswith(".")))
        except OSError:
            return "break"
        if not opcoes:
            return "break"
        comum = os.path.commonprefix(opcoes)
        if len(opcoes) == 1:
            fim = ("/" if os.path.isdir(os.path.join(pasta, opcoes[0]))
                   else " ")
            novo = linha[:corte] + prefixo + opcoes[0] + fim
        elif len(comum) > len(nome):
            novo = linha[:corte] + prefixo + comum
        else:
            escrever("\n" + "  ".join(
                n + ("/" if os.path.isdir(os.path.join(pasta, n))
                     else "") for n in opcoes) + "\n")
            nova_linha()
            escrever(linha)
            return "break"
        trocar_linha(novo)
        return "break"

    def ativar_aba(i, focar=True):
        if not sessoes:
            return
        atual[0] = max(0, min(i, len(sessoes) - 1))
        sessao = sessoes[atual[0]]
        paineis = [sessao] + ([sessao["divisao"]]
                              if sessao["divisao"] is not None
                              else [])
        if painel_ativo[0] not in paineis:
            painel_ativo[0] = sessao
        if painel_marcas[0] is not None:
            painel_marcas[0].destroy()
            painel_marcas[0] = None
        sessao["frame"].lift()
        if sessao["divisao"] is not None:
            sessao["divisao"]["frame"].lift()
            if sessao["divisor"] is not None:
                tk.Misc.lift(sessao["divisor"])
        _atualizar_foco_paineis()
        _atualizar_cabecalho()
        _desenhar_btn_marcas()
        if busca_aberta[0]:
            atualizar_busca()
        if focar:
            alvo = painel_ativo[0]["texto"]
            alvo.after_idle(alvo.focus_force)

    def aplicar_perfil(nome, salvar=True):
        if not any(pf[0] == nome for pf in PERFIS):
            return
        perfil_atual[0] = nome
        pf = perfil()
        corpo.configure(bg=pf[2])
        r.configure(bg=pf[2])
        for sessao in todas_sessoes():
            sessao["frame"].configure(bg=pf[2])
            sessao["rolagem"].configure(bg=pf[2])
            sessao["foco_linha"].configure(bg=_cor_foco(pf))
            sessao["cache_rol"] = {}
            t = sessao["texto"]
            t.configure(bg=pf[2], fg=pf[3], insertbackground=pf[6],
                        selectbackground=pf[7])
            t.tag_configure("suave", foreground=pf[4])
            t.tag_configure("prompt", foreground=pf[5])
            t.tag_configure("prompt_nome", foreground=pf[3])
            t.tag_configure("ansi37", foreground=pf[3])
            t.tag_configure("ansi97", foreground=pf[3])
            t.tag_configure("marca", background="#d6e4f5"
                            if nome in ("basico", "romance",
                                        "aerogel") else "#31435c")
        for sessao in sessoes:
            if sessao["divisor"] is not None:
                sessao["divisor"].configure(bg=pf[2])
                sessao["img_divisor"] = None
                _desenhar_divisor(sessao)
        if salvar:
            try:
                pasta_cfg = os.path.expanduser(
                    "~/.config/computador-retro")
                os.makedirs(pasta_cfg, exist_ok=True)
                with open(os.path.join(pasta_cfg,
                                       "terminal-perfil.txt"),
                          "w", encoding="utf-8") as f:
                    f.write(nome + "\n")
            except Exception:
                pass
        if painel_perfis[0] is not None:
            _desenhar_painel_perfis()
        if painel_marcas[0] is not None:
            _desenhar_painel_marcas()

    def alternar_perfis(_e=None):
        if painel_perfis[0] is not None:
            fechar_perfis()
        else:
            mostrar_perfis()
        return "break"

    def fechar_perfis(_e=None):
        if painel_perfis[0] is not None:
            painel_perfis[0].destroy()
            painel_perfis[0] = None
        _desenhar_btn_perfis()
        texto.focus_force()
        return "break"

    _imgs_painel = []
    _hover_perfil = [None]

    def _desenhar_painel_perfis():
        canvas = painel_perfis[0]
        if canvas is None:
            return
        try:
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
        except Exception:
            return
        E = 4
        W, H = 780, 400
        fundo = tuple(int(perfil()[2][i:i + 2], 16) for i in (1, 3, 5))
        img = Image.new("RGBA", (W * E, H * E), fundo + (255,))
        sombra = Image.new("RGBA", (W * E, H * E), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [14 * E, 16 * E, (W - 14) * E, (H - 10) * E],
            radius=22 * E, fill=(0, 0, 0, 150))
        img.alpha_composite(sombra.filter(
            ImageFilter.GaussianBlur(8 * E)))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([10 * E, 8 * E, (W - 10) * E, (H - 14) * E],
                            radius=22 * E, fill=(44, 44, 52, 255),
                            outline=(110, 110, 124, 255), width=E)
        d.line([(56 * E, 10 * E), ((W - 56) * E, 10 * E)],
               fill=(170, 170, 182, 120), width=E)
        d.text((34 * E, 30 * E), "Perfis",
               font=_fonte_ui(19 * E, negrito=True),
               fill=(245, 245, 247, 255), anchor="lm")
        d.text((34 * E, 56 * E),
               "Como os perfis do Terminal do MacBook. "
               "Clicar aplica em todas as abas e fica salvo.",
               font=_fonte_ui(12 * E), fill=(174, 174, 178, 255),
               anchor="lm")
        # x de fechar
        cx, cy, k = (W - 38) * E, 34 * E, 5 * E
        d.ellipse([cx - 13 * E, cy - 13 * E, cx + 13 * E, cy + 13 * E],
                  fill=(72, 72, 84, 255), outline=(110, 110, 124, 255),
                  width=E)
        for ax, ay, bx, by in ((cx - k, cy - k, cx + k, cy + k),
                               (cx - k, cy + k, cx + k, cy - k)):
            d.line([(ax, ay), (bx, by)], fill=(245, 245, 247, 255),
                   width=2 * E)
        for i, pf in enumerate(PERFIS):
            col, lin = i % 4, i // 4
            x0 = 33 + col * 182
            y0 = 84 + lin * 132
            x1, y1 = x0 + 168, y0 + 118
            escolhido = pf[0] == perfil_atual[0]
            d.rounded_rectangle(
                [x0 * E, y0 * E, x1 * E, y1 * E], radius=14 * E,
                fill=(58, 58, 68, 255),
                outline=(10, 132, 255, 255) if escolhido else
                (130, 130, 144, 255) if _hover_perfil[0] == i else
                (84, 84, 96, 255),
                width=(3 if escolhido else 1) * E)
            # mini Terminal do perfil: fundo, semaforo e linhas
            mx0, my0, mx1, my1 = x0 + 12, y0 + 12, x1 - 12, y0 + 78
            d.rounded_rectangle([mx0 * E, my0 * E, mx1 * E, my1 * E],
                                radius=9 * E,
                                fill=tuple(int(pf[2][j:j + 2], 16)
                                           for j in (1, 3, 5)) + (255,),
                                outline=(110, 110, 124, 160), width=E)
            for j, cor in enumerate(((255, 95, 86), (255, 189, 46),
                                     (39, 201, 63))):
                d.ellipse([(mx0 + 8 + j * 13) * E, (my0 + 7) * E,
                           (mx0 + 15 + j * 13) * E, (my0 + 14) * E],
                          fill=cor + (255,))
            mono = _fonte_ui(10 * E, negrito=True)
            d.text(((mx0 + 10) * E, (my0 + 30) * E), "MacBook:~ $",
                   font=mono,
                   fill=tuple(int(pf[5][j:j + 2], 16)
                              for j in (1, 3, 5)) + (255,), anchor="lm")
            d.text(((mx0 + 10) * E, (my0 + 48) * E), "ls -1",
                   font=mono,
                   fill=tuple(int(pf[3][j:j + 2], 16)
                              for j in (1, 3, 5)) + (255,), anchor="lm")
            d.rounded_rectangle([(mx0 + 52) * E, (my0 + 42) * E,
                                 (mx0 + 58) * E, (my0 + 54) * E],
                                radius=1 * E,
                                fill=tuple(int(pf[6][j:j + 2], 16)
                                           for j in (1, 3, 5)) + (255,))
            d.text((((x0 + x1) // 2) * E, (y0 + 97) * E), pf[1],
                   font=_fonte_ui(13 * E, negrito=escolhido),
                   fill=(245, 245, 247, 255), anchor="mm")
            if escolhido:
                bx, by = (x1 - 16) * E, (y0 + 16) * E
                d.ellipse([bx - 11 * E, by - 11 * E, bx + 11 * E,
                           by + 11 * E], fill=(10, 132, 255, 255))
                d.line([(bx - 5 * E, by), (bx - 1 * E, by + 4 * E),
                        (bx + 6 * E, by - 4 * E)],
                       fill=(255, 255, 255, 255), width=2 * E,
                       joint="curve")
        d.text(((W // 2) * E, (H - 34) * E),
               "Ctrl+Shift+P abre e fecha  ·  Esc fecha",
               font=_fonte_ui(11 * E), fill=(142, 142, 147, 255),
               anchor="mm")
        foto = ImageTk.PhotoImage(img.resize((W, H), Image.LANCZOS))
        _imgs_painel[:] = [foto]
        canvas.configure(bg=perfil()[2])
        canvas.delete("all")
        canvas.create_image(0, 0, image=foto, anchor="nw")

    def _perfil_no_clique(e):
        for i in range(len(PERFIS)):
            x0 = 33 + (i % 4) * 182
            y0 = 84 + (i // 4) * 132
            if x0 <= e.x <= x0 + 168 and y0 <= e.y <= y0 + 118:
                return i
        return None

    def mostrar_perfis():
        canvas = tk.Canvas(r, width=780, height=400, bg=perfil()[2],
                           highlightthickness=0, bd=0, cursor="arrow")
        canvas.place(relx=0.5, rely=0.5, anchor="center")
        painel_perfis[0] = canvas
        _desenhar_painel_perfis()
        _desenhar_btn_perfis(True)

        def clicar(e):
            if e.x > 780 - 64 and e.y < 60:
                fechar_perfis(); return
            i = _perfil_no_clique(e)
            if i is not None:
                aplicar_perfil(PERFIS[i][0])
        canvas.bind("<Button-1>", clicar)
        def _mover(e):
            novo = _perfil_no_clique(e)
            canvas.configure(
                cursor="hand2" if novo is not None or
                (e.x > 780 - 64 and e.y < 60) else "arrow")
            if novo != _hover_perfil[0]:
                _hover_perfil[0] = novo
                _desenhar_painel_perfis()
        canvas.bind("<Motion>", _mover)
        canvas.focus_force()
        canvas.bind("<Escape>", fechar_perfis)
        canvas.bind("<Control-Shift-P>", fechar_perfis)
        tk.Misc.lift(canvas)



    # Marcas: painel com os comandos da aba/painel da frente,
    # como as marcas do Terminal do MacBook. Tocar pula pro
    # comando no texto, copiar copia, tocar roda de novo.
    _imgs_marcas_painel = []
    _hover_marca = [None]
    _marca_copiada = [None]
    _marcas_linhas = []

    def _fmt_duracao(seg):
        if seg is None:
            return ""
        if seg < 0.1:
            return "<0,1 s"
        if seg < 1:
            return ("%.1f s" % seg).replace(".", ",")
        if seg < 60:
            return "%d s" % round(seg)
        return "%d min %02d s" % (int(seg) // 60, int(seg) % 60)

    def alternar_marcas(_e=None):
        if painel_marcas[0] is not None:
            fechar_marcas()
        else:
            mostrar_marcas()
        return "break"

    def fechar_marcas(_e=None):
        if painel_marcas[0] is not None:
            painel_marcas[0].destroy()
            painel_marcas[0] = None
        _hover_marca[0] = None
        _desenhar_btn_marcas()
        texto.focus_force()
        return "break"

    def _ir_para_marca(sessao, indice):
        marcas = sessao["marcas"]
        if not (0 <= indice < len(marcas)):
            return
        sessao["marca_idx"] = indice
        linha = marcas[indice]["linha"]
        t = sessao["texto"]
        t.tag_remove("marca", "1.0", "end")
        t.tag_add("marca", "%d.0" % linha, "%d.0" % (linha + 1))
        t.see("%d.0" % linha)
        try:
            t.yview("%d.0" % max(1, linha - 1))
        except Exception:
            pass

    def pular_marca(delta):
        # Cmd+seta do MacBook: sobe/desce entre os comandos.
        sessao = estado._s()
        marcas = sessao["marcas"]
        if not marcas:
            return "break"
        idx = sessao["marca_idx"]
        if delta < 0:
            novo = len(marcas) - 1 if idx is None else idx - 1
            if novo < 0:
                return "break"
            _ir_para_marca(sessao, novo)
        else:
            if idx is None:
                return "break"
            if idx + 1 >= len(marcas):
                sessao["marca_idx"] = None
                sessao["texto"].tag_remove("marca", "1.0", "end")
                sessao["texto"].see("end")
            else:
                _ir_para_marca(sessao, idx + 1)
        return "break"

    def _desenhar_painel_marcas():
        canvas = painel_marcas[0]
        if canvas is None:
            return
        try:
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
        except Exception:
            return
        E = 4
        W, H = 780, 452
        fundo = tuple(int(perfil()[2][i:i + 2], 16) for i in (1, 3, 5))
        img = Image.new("RGBA", (W * E, H * E), fundo + (255,))
        sombra = Image.new("RGBA", (W * E, H * E), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle(
            [14 * E, 16 * E, (W - 14) * E, (H - 10) * E],
            radius=22 * E, fill=(0, 0, 0, 150))
        img.alpha_composite(sombra.filter(
            ImageFilter.GaussianBlur(8 * E)))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([10 * E, 8 * E, (W - 10) * E, (H - 14) * E],
                            radius=22 * E, fill=(44, 44, 52, 255),
                            outline=(110, 110, 124, 255), width=E)
        d.line([(56 * E, 10 * E), ((W - 56) * E, 10 * E)],
               fill=(170, 170, 182, 120), width=E)
        # marcador desenhado ao lado do titulo
        pts = [(34, 22), (48, 22), (48, 46), (41, 39), (34, 46)]
        d.polygon([(x * E, y * E) for x, y in pts],
                  fill=(255, 159, 10, 255))
        d.line([(x * E, y * E) for x, y in pts + [pts[0]]],
               fill=(245, 245, 247, 255), width=2 * E, joint="curve")
        d.text((60 * E, 30 * E), "Marcas",
               font=_fonte_ui(19 * E, negrito=True),
               fill=(245, 245, 247, 255), anchor="lm")
        sessao = estado._s()
        marcas = sessao["marcas"]
        d.text((60 * E, 56 * E),
               "Cada comando desta aba vira uma marca. Tocar pula "
               "pra ele no texto.",
               font=_fonte_ui(12 * E), fill=(174, 174, 178, 255),
               anchor="lm")
        # selo com a contagem real
        rotulo = ("1 comando" if len(marcas) == 1
                  else "%d comandos" % len(marcas))
        larg = d.textlength(rotulo, font=_fonte_ui(11 * E)) / E + 22
        d.rounded_rectangle([(W - 64 - larg) * E, 20 * E,
                             (W - 64) * E, 44 * E], radius=12 * E,
                            fill=(58, 58, 68, 255),
                            outline=(96, 96, 110, 255), width=E)
        d.text(((W - 64 - larg / 2) * E, 32 * E), rotulo,
               font=_fonte_ui(11 * E, negrito=True),
               fill=(245, 245, 247, 255), anchor="mm")
        cx, cy, k = (W - 38) * E, 32 * E, 5 * E
        d.ellipse([cx - 13 * E, cy - 13 * E, cx + 13 * E, cy + 13 * E],
                  fill=(72, 72, 84, 255), outline=(110, 110, 124, 255),
                  width=E)
        for ax, ay, bx, by in ((cx - k, cy - k, cx + k, cy + k),
                               (cx - k, cy + k, cx + k, cy - k)):
            d.line([(ax, ay), (bx, by)], fill=(245, 245, 247, 255),
                   width=2 * E)
        _marcas_linhas[:] = []
        if not marcas:
            pts = [(W // 2 - 16, 168), (W // 2 + 16, 168),
                   (W // 2 + 16, 224), (W // 2, 208),
                   (W // 2 - 16, 224)]
            d.polygon([(x * E, y * E) for x, y in pts],
                      fill=(72, 72, 84, 255))
            d.line([(x * E, y * E) for x, y in pts + [pts[0]]],
                   fill=(142, 142, 147, 255), width=2 * E,
                   joint="curve")
            d.text(((W // 2) * E, 252 * E),
                   "Nenhum comando marcado ainda",
                   font=_fonte_ui(15 * E, negrito=True),
                   fill=(245, 245, 247, 255), anchor="mm")
            d.text(((W // 2) * E, 280 * E),
                   "Rode um comando no Terminal e ele aparece aqui.",
                   font=_fonte_ui(12 * E), fill=(174, 174, 178, 255),
                   anchor="mm")
        else:
            fonte_cmd = _fonte_ui(13 * E, negrito=True)
            for i, marca in enumerate(reversed(marcas[-7:])):
                y0 = 84 + i * 50
                y1 = y0 + 44
                _marcas_linhas.append((y0, y1, marca))
                hover = _hover_marca[0] == i
                d.rounded_rectangle(
                    [33 * E, y0 * E, (W - 33) * E, y1 * E],
                    radius=12 * E,
                    fill=(66, 66, 78, 255) if hover else (54, 54, 64, 255),
                    outline=(110, 110, 124, 255) if hover
                    else (84, 84, 96, 255), width=E)
                if marca["codigo"] is None:
                    cor, estado_txt = (255, 214, 10, 255), "rodando"
                elif marca["codigo"] == 0:
                    cor, estado_txt = (48, 209, 88, 255), "terminou bem"
                else:
                    cor = (255, 105, 97, 255)
                    estado_txt = "código %s" % marca["codigo"]
                d.ellipse([48 * E, (y0 + 16) * E, 60 * E,
                           (y0 + 28) * E], fill=cor)
                cmd = marca["comando"]
                while cmd and d.textlength(
                        cmd, font=fonte_cmd) > 528 * E:
                    cmd = cmd[:-2].rstrip() + "…"
                    if len(cmd) <= 2:
                        break
                d.text((72 * E, (y0 + 15) * E), cmd, font=fonte_cmd,
                       fill=(245, 245, 247, 255), anchor="lm")
                detalhe = "%s  ·  %s  ·  %s" % (
                    marca["pasta"],
                    marca["hora"].strftime("%H:%M:%S"), estado_txt)
                if marca["duracao"] is not None:
                    detalhe += "  ·  " + _fmt_duracao(marca["duracao"])
                d.text((72 * E, (y0 + 33) * E), detalhe,
                       font=_fonte_ui(11 * E),
                       fill=(174, 174, 178, 255), anchor="lm")
                # botoes desenhados: copiar e rodar de novo
                for bx, tipo in ((W - 148, "copiar"),
                                 (W - 108, "rodar")):
                    copiado = (tipo == "copiar" and
                               _marca_copiada[0] == id(marca))
                    d.ellipse([(bx - 15) * E, (y0 + 7) * E,
                               (bx + 15) * E, (y0 + 37) * E],
                              fill=(48, 209, 88, 255) if copiado
                              else (72, 72, 84, 255),
                              outline=(110, 110, 124, 255), width=E)
                    if copiado:
                        d.line([((bx - 6) * E, (y0 + 22) * E),
                                ((bx - 2) * E, (y0 + 27) * E),
                                ((bx + 7) * E, (y0 + 16) * E)],
                               fill=(255, 255, 255, 255), width=2 * E,
                               joint="curve")
                    elif tipo == "copiar":
                        d.rounded_rectangle(
                            [(bx - 2) * E, (y0 + 13) * E,
                             (bx + 8) * E, (y0 + 29) * E],
                            radius=2 * E,
                            outline=(245, 245, 247, 255), width=2 * E)
                        d.rounded_rectangle(
                            [(bx - 8) * E, (y0 + 16) * E,
                             (bx + 2) * E, (y0 + 32) * E],
                            radius=2 * E, fill=(72, 72, 84, 255),
                            outline=(245, 245, 247, 255), width=2 * E)
                    else:
                        d.polygon([((bx - 5) * E, (y0 + 14) * E),
                                   ((bx - 5) * E, (y0 + 30) * E),
                                   ((bx + 8) * E, (y0 + 22) * E)],
                                  fill=(48, 209, 88, 255))
        d.text(((W // 2) * E, (H - 34) * E),
               "Ctrl+Shift+M abre e fecha  ·  Cmd+seta pra cima/baixo "
               "pula entre comandos  ·  Esc fecha",
               font=_fonte_ui(11 * E), fill=(142, 142, 147, 255),
               anchor="mm")
        foto = ImageTk.PhotoImage(img.resize((W, H), Image.LANCZOS))
        _imgs_marcas_painel[:] = [foto]
        canvas.configure(bg=perfil()[2])
        canvas.delete("all")
        canvas.create_image(0, 0, image=foto, anchor="nw")
        _desenhar_btn_marcas(True)

    def mostrar_marcas():
        if painel_perfis[0] is not None:
            fechar_perfis()
        canvas = tk.Canvas(r, width=780, height=452, bg=perfil()[2],
                           highlightthickness=0, bd=0, cursor="arrow")
        canvas.place(relx=0.5, rely=0.5, anchor="center")
        painel_marcas[0] = canvas
        _marca_copiada[0] = None
        _desenhar_painel_marcas()

        def clicar(e):
            if e.x > 780 - 64 and e.y < 60:
                fechar_marcas(); return
            for y0, y1, marca in _marcas_linhas:
                if y0 <= e.y <= y1:
                    sessao = estado._s()
                    if 780 - 163 <= e.x <= 780 - 133:
                        r.clipboard_clear()
                        r.clipboard_append(marca["comando"])
                        _marca_copiada[0] = id(marca)
                        _desenhar_painel_marcas()
                        return
                    if 780 - 123 <= e.x <= 780 - 93:
                        if sessao["rodando"] is not None:
                            return
                        comando = marca["comando"]
                        fechar_marcas()
                        trocar_linha(comando)
                        escrever("\n")
                        executar(comando)
                        return
                    indice = sessao["marcas"].index(marca)
                    fechar_marcas()
                    _ir_para_marca(sessao, indice)
                    return
        canvas.bind("<Button-1>", clicar)

        def _mover(e):
            novo = None
            for i, (y0, y1, _m) in enumerate(_marcas_linhas):
                if y0 <= e.y <= y1:
                    novo = i
            canvas.configure(
                cursor="hand2" if novo is not None or
                (e.x > 780 - 64 and e.y < 60) else "arrow")
            if novo != _hover_marca[0]:
                _hover_marca[0] = novo
                _desenhar_painel_marcas()
        canvas.bind("<Motion>", _mover)
        canvas.focus_force()
        canvas.bind("<Escape>", fechar_marcas)
        canvas.bind("<Control-Shift-M>", fechar_marcas)
        tk.Misc.lift(canvas)

    def _atualizar_foco_paineis():
        for sessao in sessoes:
            paineis = [sessao] + ([sessao["divisao"]]
                                  if sessao["divisao"] is not None
                                  else [])
            for painel in paineis:
                if len(paineis) > 1 and painel is painel_ativo[0]:
                    painel["foco_linha"].place(x=0, y=0, relwidth=1,
                                               height=2)
                    painel["foco_linha"].lift()
                else:
                    painel["foco_linha"].place_forget()

    def _relayout(sessao):
        div = sessao["divisao"]
        if div is None:
            # rely/height explicitos: senao o place antigo da
            # divisao (rely=0.5) continua valendo e o painel
            # promovido fica preso na metade de baixo.
            sessao["frame"].place(x=0, y=0, rely=0, relwidth=1,
                                  relheight=1, height=0)
            if sessao["divisor"] is not None:
                sessao["divisor"].place_forget()
        else:
            fracao = max(0.25, min(0.75, sessao["fracao"]))
            sessao["fracao"] = fracao
            sessao["frame"].place(x=0, y=0, rely=0, relwidth=1,
                                  relheight=fracao, height=-9)
            div["frame"].place(x=0, rely=fracao, y=9, relwidth=1,
                               relheight=1 - fracao, height=-9)
            if sessao["divisor"] is not None:
                sessao["divisor"].place(x=0, rely=fracao, y=-6,
                                        relwidth=1, height=13)
                tk.Misc.lift(sessao["divisor"])
        _atualizar_foco_paineis()
        # Redimensionar mantem o prompt a vista nos dois paineis,
        # como no MacBook (nada de prompt escondido embaixo da
        # divisoria depois de arrastar).
        for painel in [sessao] + ([div] if div is not None else []):
            t = painel["texto"]
            t.after_idle(lambda t=t: t.see("end"))

    def _desenhar_divisor(sessao):
        canvas = sessao["divisor"]
        if canvas is None:
            return
        larg = canvas.winfo_width()
        if larg <= 40:
            return
        try:
            from PIL import Image, ImageDraw, ImageTk
        except Exception:
            return
        E = 4
        fundo = tuple(int(perfil()[2][i:i + 2], 16)
                      for i in (1, 3, 5))
        img = Image.new("RGBA", (larg * E, 13 * E), fundo + (255,))
        d = ImageDraw.Draw(img)
        d.line([(0, 6 * E), (larg * E, 6 * E)],
               fill=(74, 74, 86, 255), width=E)
        cx = larg // 2
        d.rounded_rectangle([(cx - 28) * E, 2 * E, (cx + 28) * E,
                             11 * E],
                            radius=5 * E, fill=(66, 66, 78, 255),
                            outline=(122, 122, 138, 255), width=E)
        d.line([((cx - 14) * E, 3 * E), ((cx + 14) * E, 3 * E)],
               fill=(180, 180, 196, 150), width=E)
        for dx in (-11, 0, 11):
            d.ellipse([(cx + dx - 2) * E, 5 * E,
                       (cx + dx + 2) * E, 8 * E],
                      fill=(210, 210, 218, 255))
        foto = ImageTk.PhotoImage(img.resize((larg, 13), Image.LANCZOS))
        sessao["img_divisor"] = foto
        canvas.delete("all")
        canvas.create_image(0, 0, image=foto, anchor="nw")

    def dividir_painel(_e=None):
        # Cmd+D do MacBook: divide a aba em dois painéis com
        # sessões de verdade; já dividida, alterna o foco.
        if not sessoes:
            return "break"
        sessao = sessoes[atual[0]]
        if sessao["divisao"] is not None:
            return alternar_painel()
        div = criar_sessao(estado._s()["pasta"])
        div["pai"] = sessao
        sessao["divisao"] = div
        sessao["fracao"] = 0.5
        divisor = tk.Canvas(corpo, height=13, bg=perfil()[2],
                            highlightthickness=0, bd=0,
                            cursor="sb_v_double_arrow")
        sessao["divisor"] = divisor
        divisor.bind("<Configure>",
                     lambda e, s=sessao: _desenhar_divisor(s))

        def _arrastar(e, s=sessao):
            alt = corpo.winfo_height()
            if alt > 80:
                s["fracao"] = (e.y_root - corpo.winfo_rooty()) / alt
                _relayout(s)
                _desenhar_divisor(s)
        divisor.bind("<Button-1>", _arrastar)
        divisor.bind("<B1-Motion>", _arrastar)
        painel_ativo[0] = div
        sessao["frame"].lift()
        div["frame"].lift()
        _relayout(sessao)
        agora = datetime.datetime.now()
        escrever(f"Last login: {agora.strftime('%a %b %d %H:%M:%S')} "
                 f"on ttys{div['numero']:03d}\n", "suave",
                 sessao=div)
        nova_linha(div)
        div["texto"].after_idle(div["texto"].focus_force)
        _atualizar_cabecalho()
        return "break"

    def fechar_divisao(sessao=None):
        sessao = sessao or (estado._s()["pai"] or estado._s())
        div = sessao["divisao"]
        if div is None:
            return "break"
        if div["rodando"] is not None:
            try:
                div["rodando"].terminate()
            except Exception:
                pass
        div["frame"].destroy()
        if sessao["divisor"] is not None:
            sessao["divisor"].destroy()
        sessao["divisao"] = None
        sessao["divisor"] = None
        sessao["img_divisor"] = None
        painel_ativo[0] = sessao
        sessao["frame"].lift()
        _relayout(sessao)
        sessao["texto"].after_idle(sessao["texto"].focus_force)
        _atualizar_cabecalho()
        return "break"

    def alternar_divisao(_e=None):
        # Botão da faixa da aba: divide, ou fecha a divisão.
        if sessoes and sessoes[atual[0]]["divisao"] is not None:
            return fechar_divisao(sessoes[atual[0]])
        return dividir_painel()

    def alternar_painel(_e=None):
        if not sessoes:
            return "break"
        sessao = sessoes[atual[0]]
        div = sessao["divisao"]
        if div is None:
            return "break"
        painel_ativo[0] = div if painel_ativo[0] is sessao else sessao
        _atualizar_foco_paineis()
        _atualizar_cabecalho()
        alvo = painel_ativo[0]["texto"]
        alvo.after_idle(alvo.focus_force)
        return "break"

    def nova_aba(pasta=None):
        if pasta is None:
            pasta = estado._s()["pasta"] if sessoes else \
                os.path.expanduser("~")
        sessao = criar_sessao(pasta)
        sessoes.append(sessao)
        ativar_aba(len(sessoes) - 1)
        # "Last login:" com a hora real, como o macOS mostra em
        # cada aba nova (ttys000, ttys001, ...).
        agora = datetime.datetime.now()
        escrever(f"Last login: {agora.strftime('%a %b %d %H:%M:%S')} "
                 f"on ttys{sessao['numero']:03d}\n", "suave",
                 sessao=sessao)
        nova_linha(sessao)
        return sessao

    def fechar_aba(sessao=None, inteiro=False):
        # exit/Cmd+W fecha o painel focado; o × da aba fecha a
        # aba inteira (inteiro=True), divisão junto.
        sessao = sessao or estado._s()
        if sessao["pai"] is not None and not inteiro:
            return fechar_divisao(sessao["pai"])
        aba = sessao["pai"] or sessao
        div = aba["divisao"]
        if div is not None and not inteiro and sessao is aba:
            # Saiu do painel de cima: o de baixo assume a aba.
            if aba["rodando"] is not None:
                try:
                    aba["rodando"].terminate()
                except Exception:
                    pass
            i = sessoes.index(aba)
            aba["frame"].destroy()
            if aba["divisor"] is not None:
                aba["divisor"].destroy()
            div["pai"] = None
            div["divisao"] = None
            div["divisor"] = None
            sessoes[i] = div
            painel_ativo[0] = div
            div["frame"].lift()
            _relayout(div)
            ativar_aba(i)
            return
        if len(sessoes) <= 1:
            r.destroy()
            return
        for painel in [aba] + ([div] if div is not None else []):
            if painel["rodando"] is not None:
                try:
                    painel["rodando"].terminate()
                except Exception:
                    pass
            painel["frame"].destroy()
        if aba["divisor"] is not None:
            aba["divisor"].destroy()
        i = sessoes.index(aba)
        sessoes.pop(i)
        painel_ativo[0] = None
        ativar_aba(min(i, len(sessoes) - 1))

    def nova_janela(_e=None):
        try:
            subprocess.Popen([sys.executable,
                              os.path.join(PROJ, "apps/terminal.py")],
                             cwd=estado._s()["pasta"])
        except Exception:
            pass
        return "break"

    def mostrar_busca(_e=None):
        if not busca_aberta[0]:
            busca_aberta[0] = True
            busca_frame.pack(fill="x", before=corpo)
            busca_frame.pack_propagate(False)
        if _busca_placeholder[0]:
            _busca_placeholder[0] = False
            busca_entry.delete(0, "end")
            busca_entry.configure(fg=TEXTO)
        _desenhar_busca()
        busca_entry.focus_force()
        busca_entry.select_range(0, "end")
        atualizar_busca()
        return "break"

    def fechar_busca(_e=None):
        busca_aberta[0] = False
        busca_frame.pack_forget()
        for sessao in todas_sessoes():
            sessao["texto"].tag_remove("busca", "1.0", "end")
            sessao["texto"].tag_remove("busca_atual", "1.0", "end")
        texto.focus_force()
        return "break"

    def atualizar_busca(direcao=0):
        t = estado._s()["texto"]
        t.tag_remove("busca", "1.0", "end")
        t.tag_remove("busca_atual", "1.0", "end")
        termo = "" if _busca_placeholder[0] else busca_entry.get()
        achados = []
        if termo:
            pos = "1.0"
            while True:
                pos = t.search(termo, pos, stopindex="end",
                               nocase=True)
                if not pos:
                    break
                achados.append(pos)
                pos = f"{pos}+{len(termo)}c"
        busca_total[0] = len(achados)
        if achados:
            busca_idx[0] = (busca_idx[0] + direcao) % len(achados) \
                if direcao else min(busca_idx[0], len(achados) - 1)
            for pos in achados:
                t.tag_add("busca", pos, f"{pos}+{len(termo)}c")
            atual_pos = achados[busca_idx[0]]
            t.tag_remove("busca", atual_pos,
                         f"{atual_pos}+{len(termo)}c")
            t.tag_add("busca_atual", atual_pos,
                      f"{atual_pos}+{len(termo)}c")
            # digitar ja mostra o achado (antes contava "1 de 2"
            # com o destaque fora da tela)
            t.see(atual_pos)
        else:
            busca_idx[0] = 0
        _desenhar_busca()
        return "break"

    def ajustar_fonte(delta):
        fonte_tam[0] = 13 if delta == 0 else max(
            10, min(20, fonte_tam[0] + delta))
        for sessao in todas_sessoes():
            t = sessao["texto"]
            t.configure(font=fonte_mono())
            t.tag_configure("prompt_nome",
                            font=fonte_mono(negrito=True))
            t.tag_configure("negrito", font=fonte_mono(negrito=True))
            t.tag_configure("italico", font=fonte_mono(italico=True))
        _atualizar_cabecalho()
        return "break"

    _redim = {"id": None}
    def _ao_redimensionar(_e=None):
        if _redim["id"]:
            r.after_cancel(_redim["id"])
        _redim["id"] = r.after(160, _atualizar_cabecalho)

    def _selecao(sessao=None):
        sessao = sessao or estado._s()
        t = sessao["texto"]
        try:
            return t.get("sel.first", "sel.last")
        except Exception:
            return ""

    def copiar_selecao(_e=None):
        trecho = _selecao()
        if trecho:
            r.clipboard_clear()
            r.clipboard_append(trecho)
        return "break"

    def colar(_e=None):
        sessao = estado._s()
        if sessao["rodando"] is not None or \
                sessao["busca_hist"] is not None:
            return "break"
        try:
            trecho = r.clipboard_get()
        except Exception:
            return "break"
        # Colar nunca roda sozinho: quebra de linha vira espaço
        # e o texto entra na linha do comando, pra conferir
        # antes do Enter, igual ao aviso do Terminal do macOS.
        trecho = " ".join(trecho.replace("\r", "\n").split("\n"))
        trecho = trecho.strip()
        if not trecho:
            return "break"
        t = sessao["texto"]
        inicio = sessao["inicio_linha"] or "end-1c"
        try:
            a, b = t.index("sel.first"), t.index("sel.last")
            if t.compare(a, ">=", inicio):
                t.delete(a, b)
        except Exception:
            pass
        if t.compare("insert", "<", inicio):
            t.mark_set("insert", "end-1c")
        t.insert("insert", trecho)
        t.tag_remove("sel", "1.0", "end")
        t.see("insert")
        t.focus_force()
        return "break"

    def selecionar_tudo(_e=None):
        t = estado._s()["texto"]
        t.tag_remove("sel", "1.0", "end")
        t.tag_add("sel", "1.0", "end-1c")
        t.focus_force()
        return "break"

    def _buscar_selecao():
        trecho = _selecao().strip().split("\n")[0][:60]
        mostrar_busca()
        if trecho:
            _busca_placeholder[0] = False
            busca_entry.delete(0, "end")
            busca_entry.insert(0, trecho)
            atualizar_busca()

    def salvar_saida():
        sessao = estado._s()
        conteudo = sessao["texto"].get("1.0", "end-1c")
        pasta = os.path.expanduser("~/Downloads")
        os.makedirs(pasta, exist_ok=True)
        base = "saida-terminal-" + datetime.datetime.now().strftime(
            "%Y%m%d-%H%M%S")
        destino = os.path.join(pasta, base + ".txt")
        n = 2
        while os.path.exists(destino):
            destino = os.path.join(pasta, f"{base}-{n}.txt")
            n += 1
        with open(destino, "w", encoding="utf-8") as f:
            f.write(conteudo + "\n")
        try:
            import foco
            foco.notificar("Terminal", "Saída salva em Downloads/"
                           + os.path.basename(destino))
        except Exception:
            pass
        sessao["texto"].focus_force()

    def _menu_terminal(evento, sessao):
        """Botão direito no texto, igual ao Terminal do macOS:
        o painel clicado vira o focado e o menu traz copiar/
        colar/selecionar, buscar, marcas, perfis, aba, divisão,
        limpar, salvar a saída e fechar a aba."""
        aba = sessao["pai"] or sessao
        if aba in sessoes:
            atual[0] = sessoes.index(aba)
            painel_ativo[0] = sessao
            _atualizar_foco_paineis()
            _atualizar_cabecalho()
        sessao["texto"].focus_force()
        fonte = ("Noto Sans", 13)
        estilo = dict(tearoff=0, font=fonte, bg="#2c2c34",
                      fg="#f5f5f7", activebackground="#0a84ff",
                      activeforeground="white")
        menu = tk.Menu(r, **estilo)
        tem_sel = bool(_selecao(sessao))
        try:
            tem_copia = bool(r.clipboard_get().strip())
        except Exception:
            tem_copia = False
        menu.add_command(label="  Copiar", accelerator="Ctrl+Shift+C",
                         state="normal" if tem_sel else "disabled",
                         command=copiar_selecao)
        menu.add_command(label="  Colar", accelerator="Ctrl+Shift+V",
                         state="normal" if tem_copia and
                         sessao["rodando"] is None else "disabled",
                         command=colar)
        menu.add_command(label="  Selecionar Tudo",
                         accelerator="Ctrl+Shift+A",
                         command=selecionar_tudo)
        menu.add_separator()
        menu.add_command(label="  Buscar\u2026", accelerator="Ctrl+F",
                         command=_buscar_selecao)
        menu.add_command(label="  Marcas\u2026",
                         accelerator="Ctrl+Shift+M",
                         command=lambda: alternar_marcas())
        sub = tk.Menu(menu, **estilo)
        for pf in PERFIS:
            sub.add_command(
                label="  " + pf[1] + (" (atual)"
                                      if pf[0] == perfil_atual[0]
                                      else ""),
                state="disabled" if pf[0] == perfil_atual[0]
                else "normal",
                command=lambda nome=pf[0]: aplicar_perfil(nome))
        menu.add_cascade(label="  Perfil", menu=sub)
        menu.add_separator()
        menu.add_command(label="  Nova Aba", accelerator="Ctrl+T",
                         command=lambda: nova_aba())
        dividida = aba["divisao"] is not None
        menu.add_command(
            label="  Fechar Divisão" if dividida
            else "  Dividir Painel",
            accelerator="Ctrl+Shift+D",
            command=lambda: fechar_divisao(aba) if dividida
            else dividir_painel())
        menu.add_command(label="  Limpar", accelerator="Ctrl+L",
                         state="disabled" if sessao["rodando"]
                         is not None else "normal",
                         command=lambda: limpar(sessao))
        menu.add_separator()
        menu.add_command(label="  Salvar Saída como Texto\u2026",
                         command=salvar_saida)
        menu.add_command(label="  Fechar Aba",
                         accelerator="Ctrl+Shift+W",
                         foreground="#ff6961",
                         activeforeground="white",
                         command=lambda: fechar_aba(sessao))
        menu.tk_popup(evento.x_root, evento.y_root)
        # o cartao do menu de vidro nasce sem cursor proprio e
        # herdava o X do X11 no canto (foto 2026-12-25)
        for _m in (menu, sub):
            for _jan in (getattr(_m, "_janela", None),
                         getattr(_m, "_canvas", None)):
                try:
                    _jan.configure(cursor="arrow")
                except Exception:
                    pass
        return "break"

    def ligar_teclas(sessao):
        t = sessao["texto"]

        def focar():
            aba = sessao["pai"] or sessao
            if aba in sessoes:
                mudou = (painel_ativo[0] is not sessao or
                         atual[0] != sessoes.index(aba))
                atual[0] = sessoes.index(aba)
                painel_ativo[0] = sessao
                if mudou:
                    _atualizar_foco_paineis()
                    _atualizar_cabecalho()
        t.bind("<Tab>", lambda e: (focar(), completar_tab())[1])
        t.bind("<Return>", lambda e: (focar(), ao_enter())[1])
        t.bind("<Up>", lambda e: (focar(), historico(-1))[1])
        t.bind("<Down>", lambda e: (focar(), historico(1))[1])
        t.bind("<Control-l>",
               lambda e: (focar(), limpar(), "break")[2])
        t.bind("<Control-a>",
               lambda e: (focar(), edicao_teclado("inicio"))[1])
        t.bind("<Control-e>",
               lambda e: (focar(), edicao_teclado("fim"))[1])
        t.bind("<Control-u>",
               lambda e: (focar(), edicao_teclado("apagar_linha"))[1])
        t.bind("<Control-k>",
               lambda e: (focar(), edicao_teclado("apagar_ate_fim"))[1])
        t.bind("<Control-w>",
               lambda e: (focar(), edicao_teclado("apagar_palavra"))[1])
        t.bind("<Control-c>", lambda e: (focar(), cancelar())[1])
        t.bind("<Control-r>",
               lambda e: (focar(), abrir_busca_hist())[1])
        t.bind("<Control-g>", lambda e: (focar(),
               fechar_busca_hist() if estado["busca_hist"]
               else "break")[1])
        # Cmd no MacBook = Ctrl aqui (teclado do UTM SE): abas,
        # busca, fonte e janela nova.
        t.bind("<Control-t>", lambda e: (nova_aba(), "break")[1])
        t.bind("<Mod4-t>", lambda e: (nova_aba(), "break")[1])
        t.bind("<Mod4-w>", lambda e: (fechar_aba(), "break")[1])
        t.bind("<Control-Shift-W>",
               lambda e: (focar(), fechar_aba(), "break")[2])
        # Divisão de painel: Cmd+D divide/alterna o foco,
        # Shift+Cmd+D fecha a divisão (Ctrl+Shift+D / Ctrl+Alt+D
        # no teclado do UTM SE).
        t.bind("<Mod4-d>", lambda e: (focar(), dividir_painel())[1])
        t.bind("<Control-Shift-D>",
               lambda e: (focar(), dividir_painel())[1])
        t.bind("<Mod4-Shift-D>",
               lambda e: (focar(), fechar_divisao())[1])
        t.bind("<Control-Alt-d>",
               lambda e: (focar(), fechar_divisao())[1])
        t.bind("<Control-Alt-Up>",
               lambda e: (focar(), alternar_painel())[1])
        t.bind("<Control-Alt-Down>",
               lambda e: (focar(), alternar_painel())[1])
        t.bind("<Control-n>", nova_janela)
        t.bind("<Mod4-n>", nova_janela)
        t.bind("<Control-f>", mostrar_busca)
        t.bind("<Control-Shift-P>", alternar_perfis)
        t.bind("<Control-Shift-M>",
               lambda e: (focar(), alternar_marcas())[1])
        t.bind("<Mod4-Shift-M>",
               lambda e: (focar(), alternar_marcas())[1])
        t.bind("<Control-Up>",
               lambda e: (focar(), pular_marca(-1))[1])
        t.bind("<Control-Down>",
               lambda e: (focar(), pular_marca(1))[1])
        t.bind("<Mod4-Up>",
               lambda e: (focar(), pular_marca(-1))[1])
        t.bind("<Mod4-Down>",
               lambda e: (focar(), pular_marca(1))[1])
        t.bind("<Escape>", lambda e: fechar_busca_hist()
               if estado["busca_hist"] is not None else
               fechar_marcas()
               if painel_marcas[0] is not None else
               fechar_perfis()
               if painel_perfis[0] is not None else None)
        t.bind("<Mod4-f>", mostrar_busca)
        t.bind("<Control-equal>", lambda e: ajustar_fonte(1))
        t.bind("<Control-plus>", lambda e: ajustar_fonte(1))
        t.bind("<Control-minus>", lambda e: ajustar_fonte(-1))
        t.bind("<Control-0>", lambda e: ajustar_fonte(0))
        t.bind("<Control-Tab>",
               lambda e: (ativar_aba((atual[0] + 1) % len(sessoes)),
                          "break")[1])
        t.bind("<Control-ISO_Left_Tab>",
               lambda e: (ativar_aba((atual[0] - 1) % len(sessoes)),
                          "break")[1])
        for i in range(1, 10):
            t.bind(f"<Control-Key-{i}>",
                   lambda e, i=i: (ativar_aba(i - 1), "break")[1]
                   if i <= len(sessoes) else "break")
        t.bind("<Key>", proteger)
        # Sem barra de rolagem grossa à vista, como no macOS: rola
        # com a rodinha do mouse / gesto de dois dedos.
        t.bind("<MouseWheel>",
               lambda e: t.yview_scroll(-1 if e.delta > 0 else 1,
                                        "units"))
        t.bind("<Button-4>", lambda e: t.yview_scroll(-1, "units"))
        t.bind("<Button-5>", lambda e: t.yview_scroll(1, "units"))
        # focus_force (não só focus_set): a janela flutua sem
        # moldura do WM, então é o app que precisa pegar o teclado
        # ao abrir e ao clicar, igual às outras janelas do sistema.
        t.bind("<Button-1>", lambda e: (focar(),
                                        t.after_idle(t.focus_force)))
        t.bind("<Button-3>",
               lambda e, s=sessao: _menu_terminal(e, s))

        def _soltou(_e=None, s=sessao):
            tt = s["texto"]
            inicio = s["inicio_linha"]
            if inicio and tt.compare("insert", "<", inicio):
                tt.mark_set("insert", "end-1c")
        t.bind("<ButtonRelease-1>", _soltou)
        # Cmd+C/V/A do MacBook: Ctrl+Shift aqui, porque Ctrl+C
        # cancela o comando e Ctrl+A vai pro início da linha.
        t.bind("<Control-Shift-C>",
               lambda e: (focar(), copiar_selecao())[1])
        t.bind("<Control-Shift-V>",
               lambda e: (focar(), colar())[1])
        t.bind("<Control-Shift-A>",
               lambda e: (focar(), selecionar_tudo())[1])
        t.bind("<Mod4-c>", lambda e: (focar(), copiar_selecao())[1])
        t.bind("<Mod4-v>", lambda e: (focar(), colar())[1])
        t.bind("<Mod4-a>", lambda e: (focar(), selecionar_tudo())[1])
        t.bind("<Configure>", _ao_redimensionar)

    busca_entry.bind("<KeyRelease>",
                     lambda e: atualizar_busca()
                     if e.keysym not in ("Return", "Escape") else None)
    busca_entry.bind("<Return>", lambda e: atualizar_busca(1))
    busca_entry.bind("<Shift-Return>", lambda e: atualizar_busca(-1))
    busca_entry.bind("<Escape>", fechar_busca)
    busca_entry.bind("<Control-f>", mostrar_busca)

    nova_aba(os.path.expanduser("~"))
    def _abrir():
        r.lift()
        texto.focus_force()
        # O "Last login" não pode nascer rolado pra fora: se tudo
        # cabe na janela, volta pro topo ao abrir.
        try:
            total = int(texto.index("end-1c").split(".")[0])
            if total <= 24:
                texto.yview_moveto(0)
        except Exception:
            pass
    r.after(600, _abrir)

    comando_inicial = " ".join(sys.argv[1:]).strip()
    if comando_inicial:
        def rodar_inicial():
            escrever(comando_inicial + "\n")
            executar(comando_inicial)
        r.after(350, rodar_inicial)

    r.mainloop()


if __name__ == "__main__":
    main()
