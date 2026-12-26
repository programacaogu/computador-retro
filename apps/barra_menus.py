#!/usr/bin/env python3
"""Barra de menus do Computador Retrô (v10.5).

SEM a faixa branca do topo (pedido do Gustavo, 2026-12-16): vidro
escuro transparente sobre a aurora, texto branco, e a Ilha Dinâmica
preta menor bem no centro, onde ficava a faixa. Nome do sistema e
menus (Arquivo, Editar, Exibir, Janela, Ajuda) à esquerda; Foco
(mostra o modo ativo e abre o painel rápido), Wi-Fi, busca
(Spotlight) e data/hora à direita. A barra também liga/desliga o
Foco pelo horário automático de cada modo. Menus abrem em
cartão arredondado de vidro. Substitui qualquer painel com cara de
sistema antigo. Uso: barra_menus.py [--demo segundos]
"""
import datetime, os, shutil, subprocess, sys
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from macbook import (_tem_compositor, agora, f, formatar_hora,
                     ler_config_sistema, menu_contexto, tema_tk,
                     vigiar_resolucao)

# vidro escuro transparente (nada de faixa branca/opaca)
VIDRO = "#16283f"
VIDRO_HOVER = "#243a5c"
TEXTO = "#ffffff"
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def sh(cmd):
    subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)

_trava_barra = None

def _instancia_unica():
    """Uma barra de menus só, venha o lançamento de onde vier.

    Anti-bug 2026-12-26 (noite, PC real): a barra não tinha
    trava própria — quem segurava a segunda cópia era só o
    abrir_app.py, e só quando a primeira também tinha vindo
    por ele. Lançada direto (primeiro boot do UTM) e depois
    pelo caminho normal (autostart,
    pc/abrir-computador-retro.sh), abria uma SEGUNDA barra
    por cima — relógio, menus e vigia de Foco em dobro no
    Core 2 Duo (medido: 2 processos). Trava flock segurada
    pelo processo (morreu, soltou; pid reusado não barra
    ninguém), com espera curta pra quem mata e relança no
    mesmo instante. Na troca de resolução o execv fecha o
    descritor (não-herdável) e a nova encarnação pega a
    trava de novo. O --demo (foto temporária) não passa
    aqui."""
    global _trava_barra
    if _trava_barra is not None:
        return True
    import fcntl, time
    pasta = os.path.join(os.path.expanduser("~"),
                         ".config/computador-retro")
    try:
        os.makedirs(pasta, exist_ok=True)
        fd = open(os.path.join(pasta, "barra-menus.lock"), "w")
    except Exception:
        return True    # sem trava, melhor abrir do que sumir
    for _ in range(15):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fd.write(str(os.getpid()))
            fd.flush()
            _trava_barra = fd
            return True
        except OSError:
            time.sleep(0.1)
    fd.close()
    return False

def main():
    demo = 0
    if "--demo" in sys.argv:
        demo = float(sys.argv[sys.argv.index("--demo") + 1])
    elif not _instancia_unica():
        return    # já tem uma barra na tela
    r = tk.Tk(); r.title("Barra de menus")
    r.overrideredirect(True); r.attributes("-topmost", True)
    w = r.winfo_screenwidth(); altura = 36
    r.geometry(f"{w}x{altura}+0+0")
    r.configure(bg=VIDRO); tema_tk(r)
    # Alpha so com compositor: sem ele o Tk simula a
    # transparencia com stipple e os furos mostravam o
    # canto preto da Ilha expandida como pontilhado no
    # canto superior esquerdo (foto 2026-12-25 03:05).
    # Sem compositor a barra fica opaca no mesmo tom.
    try:
        if _tem_compositor():
            r.attributes("-alpha", 0.72)
    except Exception:
        pass

    def abrir(app):
        return lambda: sh(f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" {app}')

    # --- itens que eram mortos (anti-bug 2026-12-26, noite) ---
    # Reiniciar/Desligar/Esvaziar Lixeira/Editar/Janela eram
    # lambda: None: clicava e nada acontecia, bem na barra do
    # PC real. Agora fazem o que o rotulo promete, com
    # confirmacao onde o Mac pede (as reticencias) e Esc/X
    # cancelando. Editar/Janela agem na janela de app da
    # frente (a ativa do xfwm4; sem gerenciador, a ultima da
    # lista do vigia da Dock, que ja ignora barra/Ilha/Dock).
    _zoom_salvo = {}

    def _janelas_app():
        try:
            import dock_vigia
            # minimizada entra na lista do vigia pro pontinho
            # da Dock, mas nao e janela da frente: Editar/
            # Janela nao podem agir nela
            return [a for a in dock_vigia.janelas_de_app() or []
                    if not a.get("minimizada")]
        except Exception:
            return []

    def _frente():
        apps = _janelas_app()
        if not apps:
            return None
        if shutil.which("xdotool"):
            try:
                ativo = subprocess.run(
                    ["xdotool", "getactivewindow"],
                    capture_output=True, text=True,
                    timeout=2).stdout.strip()
                for app in apps:
                    if app["id"] == ativo:
                        return app
            except Exception:
                pass
        return apps[-1]

    def _xdotool(*args):
        if not shutil.which("xdotool"):
            return
        subprocess.Popen(["xdotool", *args],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,
                         start_new_session=True)

    def _editar(combo):
        frente = _frente()
        if frente is None:
            return
        # espera o menu soltar o grab/foco antes de mandar a
        # tecla pra janela da frente
        r.after(180, lambda: _xdotool(
            "windowfocus", "--sync", frente["id"],
            "key", "--clearmodifiers", combo))

    def _minimizar():
        frente = _frente()
        if frente is None:
            return
        # App do sistema minimiza virando a pilula de
        # restaurar ao receber Ctrl+Super+M (sinal interno;
        # Super+M sozinho digitava "m" no campo focado); app
        # de fora (Bambu, Firefox) ignora a tecla e quem
        # minimiza e o xfwm4 — confere depois e so entao pede.
        _xdotool("windowfocus", "--sync", frente["id"],
                 "key", "--clearmodifiers", "ctrl+super+m")

        def _conferir():
            if any(app["id"] == frente["id"]
                   for app in _janelas_app()):
                _xdotool("windowminimize", frente["id"])
        r.after(450, _conferir)

    def _zoom():
        frente = _frente()
        if frente is None or not shutil.which("xdotool"):
            return
        wid = frente["id"]
        try:
            saida = subprocess.run(
                ["xdotool", "getwindowgeometry", "--shell", wid],
                capture_output=True, text=True,
                timeout=2).stdout
            geo = {}
            for linha in saida.splitlines():
                if "=" in linha:
                    k, _, v = linha.partition("=")
                    geo[k.strip()] = int(v)
        except Exception:
            return
        tela_w = r.winfo_screenwidth()
        tela_h = r.winfo_screenheight()
        salvo = _zoom_salvo.pop(wid, None)
        if salvo is not None:
            x, y, gw, gh = salvo
            _xdotool("windowmove", wid, str(x), str(y),
                     "windowsize", wid, str(gw), str(gh),
                     "windowfocus", wid)
        elif geo.get("WIDTH", 0) >= tela_w * 0.98 and \
                geo.get("HEIGHT", 0) >= tela_h * 0.88:
            # ja estava maximizada (pelo xfwm4): volta pra
            # uma janela centrada, como o Zoom do Mac desfaz
            gw, gh = int(tela_w * 0.75), int(tela_h * 0.75)
            _xdotool("windowmove", wid,
                     str((tela_w - gw) // 2),
                     str(altura + (tela_h - altura - gh) // 2),
                     "windowsize", wid, str(gw), str(gh),
                     "windowfocus", wid)
        else:
            _zoom_salvo[wid] = (geo.get("X", 0), geo.get("Y", 0),
                                geo.get("WIDTH", 800),
                                geo.get("HEIGHT", 600))
            # margens da janela flutuante do sistema (16 dos
            # lados, 96 do topo pra nao ficar embaixo da
            # barra/Ilha): zoom colado em 0,36 era desfeito
            # pelo sincronizador de sombra da propria janela
            _xdotool("windowmove", wid, "16", "96",
                     "windowsize", wid, str(tela_w - 32),
                     str(tela_h - 96 - 24),
                     "windowfocus", wid)

    def _trazer_tudo():
        apps = _janelas_app()
        if not apps:
            return
        args = []
        for app in apps:
            args += ["windowraise", app["id"]]
        args += ["windowfocus", apps[-1]["id"]]
        _xdotool(*args)

    def _energia(verbo, titulo, mensagem):
        from macbook import dialogo
        escolha = dialogo(r, titulo, mensagem,
                          botoes=("Cancelar", titulo.split()[0]))
        if escolha != titulo.split()[0]:
            return
        if shutil.which("systemctl"):
            subprocess.Popen(["systemctl", verbo],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,
                             start_new_session=True)
        elif shutil.which("xfce4-session-logout"):
            subprocess.Popen(
                ["xfce4-session-logout",
                 "--halt" if verbo == "poweroff" else "--reboot"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True)
        else:
            dialogo(r, "Não consegui " + titulo.split()[0].lower(),
                    "Este computador não respondeu ao pedido. "
                    "Use o botão de energia do gabinete.",
                    botoes=("OK",))

    def _esvaziar_lixeira():
        from macbook import dialogo
        base = os.path.join(os.path.expanduser("~"),
                            ".local/share/Trash")
        try:
            itens = os.listdir(os.path.join(base, "files"))
        except Exception:
            itens = []
        if not itens:
            dialogo(r, "A Lixeira já está vazia",
                    "Não há nada pra apagar.", botoes=("OK",))
            return
        quantos = ("1 item" if len(itens) == 1
                   else f"{len(itens)} itens")
        escolha = dialogo(
            r, "Esvaziar a Lixeira?",
            f"{quantos} serão apagados de vez. "
            "Não dá pra desfazer.",
            botoes=("Cancelar", "Esvaziar"))
        if escolha != "Esvaziar":
            return
        for sub in ("files", "info"):
            pasta = os.path.join(base, sub)
            try:
                for nome in os.listdir(pasta):
                    caminho = os.path.join(pasta, nome)
                    if os.path.isdir(caminho) and \
                            not os.path.islink(caminho):
                        shutil.rmtree(caminho, ignore_errors=True)
                    else:
                        os.remove(caminho)
            except Exception:
                pass
    menus = [
        ("Retrô", [("Sobre este MacBook", lambda: sh(
                    f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/ajustes.py"')),
               None,
               ("Ajustes do Sistema…", lambda: sh(
                    f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/ajustes.py"')),
               ("Biblioteca de Aplicativos", abrir("biblioteca")),
               ("Foco…", lambda: sh(f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/foco.py" painel')),
               ("Atalhos…", abrir("atalhos")),
               None,
               ("Bloquear Tela", lambda: sh(
                    f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/tela-bloqueio.py"')),
               ("Reiniciar…", lambda: _energia(
                   "reboot", "Reiniciar o computador?",
                   "Os aplicativos abertos serão fechados. "
                   "Salve o que estiver fazendo antes.")),
               ("Desligar…", lambda: _energia(
                   "poweroff", "Desligar o computador?",
                   "Os aplicativos abertos serão fechados. "
                   "Salve o que estiver fazendo antes."))]),
        ("Finder", [("Nova Janela do Finder", abrir("arquivos")),
                    ("Biblioteca de Aplicativos", abrir("biblioteca")),
                    None, ("Esvaziar Lixeira…",
                           _esvaziar_lixeira)]),
        ("Arquivo", [("Nova Nota", abrir("notas")),
                     ("Novo Lembrete", lambda: sh(
                         f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/lembretes.py"')),
                     ("Abrir Arquivos", abrir("arquivos"))]),
        ("Editar", [("Desfazer", lambda: _editar("ctrl+z")),
                    ("Refazer", lambda: _editar("ctrl+shift+z")),
                    None, ("Copiar", lambda: _editar("ctrl+c")),
                    ("Colar", lambda: _editar("ctrl+v"))]),
        ("Exibir", [("Spotlight", abrir("spotlight")),
                    ("Biblioteca de Aplicativos", abrir("biblioteca")),
                    ("Ilha Dinâmica", lambda: sh(
                        f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/ilha.py" --demo 6'))]),
        ("Janela", [("Áreas de Trabalho (Ctrl+T)", lambda: sh(
                        f'python3 "{PROJ}/apps/areas_trabalho.py" --mostrar')),
                    None,
                    ("Minimizar", _minimizar), ("Zoom", _zoom),
                    None, ("Trazer Tudo para a Frente",
                           _trazer_tudo)]),
        ("Ajuda", [("Ajuda do Computador Retrô", lambda: sh(
                        f'xdg-open "{PROJ}/AJUDA-Computador-Retro.md"')),
                   ("Perguntar ao Muse", abrir("spotlight"))]),
    ]
    # --- desenho da barra (PIL 3x, polimento 2026-12-25) ---
    # Antes: rotulos de texto a direita ("Ajustes Wi-Fi Buscar
    # Foco") e hover quadrado colado nas bordas. Agora: icones
    # desenhados igual MacBook, pilula arredondada recuada no
    # hover e no menu aberto, tudo na mesma linha de base.
    from PIL import Image, ImageDraw, ImageTk
    from macbook import _fonte_menu
    estado = {"hover": None, "aberto": None, "relogio": "",
              "foco": None, "regioes": [], "foto": None}
    tela = tk.Canvas(r, width=w, height=altura, bg=VIDRO,
                     highlightthickness=0, bd=0)
    tela.pack(fill="both", expand=True)

    def _texto(d, x, texto, fonte, cor=(255, 255, 255),
               ancora="l"):
        caixa = d.textbbox((0, 0), texto, font=fonte)
        larg = caixa[2] - caixa[0]
        if ancora == "r":
            x -= larg
        elif ancora == "c":
            x -= larg / 2
        d.text((x - caixa[0], altura * 3 / 2
                - (caixa[3] - caixa[1]) / 2 - caixa[1]),
               texto, font=fonte, fill=cor)
        return larg / 3

    def _icone(d, nome, cx):
        # icones brancos de traco, centrados em cx (px logicos)
        E = 3
        cy = altura / 2
        branco = (255, 255, 255, 242)
        if nome == "ajustes":
            # dois deslizantes (Central de Controle)
            for dy, kx in ((-5, 4), (5, -4)):
                d.rounded_rectangle(
                    [(cx - 10) * E, (cy + dy - 3.4) * E,
                     (cx + 10) * E, (cy + dy + 3.4) * E],
                    radius=3.4 * E, outline=branco,
                    width=round(1.7 * E))
                d.ellipse([(cx + kx - 2.6) * E,
                           (cy + dy - 2.6) * E,
                           (cx + kx + 2.6) * E,
                           (cy + dy + 2.6) * E], fill=branco)
        elif nome == "wifi":
            for raio in (11, 7.5, 4):
                d.arc([(cx - raio) * E, (cy + 6 - raio) * E,
                       (cx + raio) * E, (cy + 6 + raio) * E],
                      start=225, end=315, fill=branco,
                      width=round(2 * E))
            d.ellipse([(cx - 1.8) * E, (cy + 4.4) * E,
                       (cx + 1.8) * E, (cy + 8) * E], fill=branco)
        elif nome == "buscar":
            d.ellipse([(cx - 8) * E, (cy - 8) * E,
                       (cx + 4) * E, (cy + 4) * E],
                      outline=branco, width=round(2 * E))
            d.line([(cx + 3) * E, (cy + 3) * E,
                    (cx + 8.5) * E, (cy + 8.5) * E],
                   fill=branco, width=round(2.2 * E))
        elif nome == "foco":
            # lua crescente: circulo menos circulo deslocado
            lua = Image.new("RGBA", (26 * E, 26 * E), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lua)
            ld.ellipse([3 * E, 3 * E, 23 * E, 23 * E], fill=branco)
            ld.ellipse([10 * E, 0, 28 * E, 18 * E],
                       fill=(0, 0, 0, 0))
            # recorta de verdade com mascara
            masc = Image.new("L", lua.size, 0)
            md = ImageDraw.Draw(masc)
            md.ellipse([3 * E, 3 * E, 23 * E, 23 * E], fill=255)
            md.ellipse([10 * E, 0, 28 * E, 18 * E], fill=0)
            cor_lua = (216, 180, 254, 255) if estado["foco"] \
                else branco
            cheia = Image.new("RGBA", lua.size, cor_lua)
            return cheia, masc, (cx - 13) * E, (cy - 13) * E
        return None

    def desenhar():
        E = 3
        im = Image.new("RGB", (w * E, altura * E), (22, 40, 63))
        d = ImageDraw.Draw(im, "RGBA")
        # vidro escuro com degradê delicado + fio de luz embaixo
        for y in range(altura * E):
            t = y / max(1, altura * E - 1)
            d.line([(0, y), (w * E, y)], fill=(
                round(26 + (17 - 26) * t),
                round(46 + (32 - 46) * t),
                round(72 + (52 - 72) * t)))
        d.line([(0, altura * E - E), (w * E, altura * E - E)],
               fill=(255, 255, 255, 36), width=E)
        regioes = []
        f_menu = _fonte_menu("Regular", 14 * E)
        f_menu_b = _fonte_menu("SemiBold", 14 * E)
        f_dir = _fonte_menu("Regular", 13 * E)
        f_dir_b = _fonte_menu("SemiBold", 13 * E)
        x = 8
        for nome, itens in menus:
            fonte = f_menu_b if nome in ("Retrô", "Finder") \
                else f_menu
            larg_txt = d.textbbox((0, 0), nome,
                                  font=fonte)[2] / E
            larg = larg_txt + 20
            if estado["hover"] == nome or \
                    estado["aberto"] == nome:
                alfa = 62 if estado["aberto"] == nome else 40
                d.rounded_rectangle(
                    [x * E, 5 * E, (x + larg) * E,
                     (altura - 5) * E], radius=8 * E,
                    fill=(255, 255, 255, alfa))
            _texto(d, (x + 10) * E, nome, fonte)
            regioes.append((x, x + larg, nome, itens))
            x += larg + 2
        # direita: relogio, Foco, Buscar, Wi-Fi, Ajustes
        xr = w - 14
        larg_rel = d.textbbox((0, 0), estado["relogio"],
                              font=f_dir)[2] / E
        _texto(d, xr * E, estado["relogio"], f_dir, ancora="r")
        xr -= larg_rel + 10
        botoes = [("foco", lambda: sh(
                        f'python3 "{PROJ}/apps/abrir_app.py" '
                        f'"{PROJ}/apps/foco.py" painel')),
                  ("buscar", abrir("spotlight")),
                  ("wifi", lambda: sh(
                        f'python3 "{PROJ}/apps/abrir_app.py" '
                        f'"{PROJ}/apps/ajustes.py"')),
                  ("ajustes", lambda: sh(
                        f'python3 "{PROJ}/apps/abrir_app.py" '
                        f'"{PROJ}/apps/ajustes.py"'))]
        for nome, cmd in botoes:
            larg = 38
            if nome == "foco" and estado["foco"]:
                larg += d.textbbox(
                    (0, 0), estado["foco"], font=f_dir_b)[2] / E + 6
            x1 = xr - larg
            if estado["hover"] == nome:
                d.rounded_rectangle(
                    [x1 * E, 5 * E, xr * E, (altura - 5) * E],
                    radius=8 * E, fill=(255, 255, 255, 40))
            cx = x1 + 19
            colado = _icone(d, nome, cx)
            if colado is not None:
                cheia, masc, px, py = colado
                im.paste(cheia, (int(px), int(py)), masc)
                d = ImageDraw.Draw(im, "RGBA")
            if nome == "foco" and estado["foco"]:
                _texto(d, (x1 + 34) * E, estado["foco"], f_dir_b,
                       cor=(216, 180, 254))
            regioes.append((x1, xr, nome, cmd))
            xr = x1 - 2
        estado["regioes"] = regioes
        foto = ImageTk.PhotoImage(
            im.resize((w, altura), Image.LANCZOS))
        estado["foto"] = foto
        tela.delete("all")
        tela.create_image(0, 0, anchor="nw", image=foto)

    def _regiao(e):
        for x1, x2, nome, acao in estado["regioes"]:
            if x1 <= e.x <= x2:
                return nome, acao, x1
        return None, None, 0

    def _mover(e):
        nome, _acao, _x1 = _regiao(e)
        if nome != estado["hover"]:
            estado["hover"] = nome
            desenhar()

    def _clicar(e):
        nome, acao, x1 = _regiao(e)
        if nome is None:
            return
        if isinstance(acao, list):  # menu da esquerda
            m = menu_contexto(r, acao)
            estado["aberto"] = nome
            desenhar()
            m.tk_popup(int(x1) + 2, altura + 4)

            def limpar():
                if estado["aberto"] == nome:
                    estado["aberto"] = None
                    desenhar()
            r.after(250, lambda: _vigiar_menu(m, limpar))
        else:
            acao()

    def _vigiar_menu(m, limpar):
        if getattr(m, "_janela", None) is None:
            limpar()
        else:
            r.after(250, lambda: _vigiar_menu(m, limpar))

    tela.bind("<Motion>", _mover)
    tela.bind("<Leave>", lambda e: (
        estado.update(hover=None), desenhar()))
    tela.bind("<Button-1>", _clicar)
    dias = ["seg.", "ter.", "qua.", "qui.", "sex.", "sáb.", "dom."]
    meses = ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.",
             "ago.", "set.", "out.", "nov.", "dez."]
    voltas = [0]
    def tick():
        agora_dt = agora()
        cfg = ler_config_sistema()
        partes = []
        if cfg.get("relogio_dia_semana", True):
            partes.append(dias[agora_dt.weekday()])
        if cfg.get("relogio_data", True):
            partes.append(f"{agora_dt.day} de "
                          f"{meses[agora_dt.month-1]}")
        partes.append(formatar_hora(agora_dt, cfg))
        novo_relogio = "  ".join(partes)
        mudou = novo_relogio != estado["relogio"]
        estado["relogio"] = novo_relogio
        voltas[0] += 1
        if voltas[0] % 5 == 0:
            try:
                import foco as _foco
                _foco.verificar_horario()
                modo = _foco.modo_ativo()
                novo_foco = modo["nome"] if modo else None
                if novo_foco != estado["foco"]:
                    estado["foco"] = novo_foco
                    mudou = True
            except Exception:
                pass
        if mudou:
            desenhar()
        r.after(1000, tick)
    tick()
    desenhar()
    # resolucao da TV mudou depois do login: barra nasce de novo
    # na largura nova (senao fica curta, relogio no meio da tela)
    try:
        vigiar_resolucao(r, w, r.winfo_screenheight())
    except Exception:
        pass
    if demo:
        r.after(int(demo * 1000), r.destroy)
    r.mainloop()

if __name__ == "__main__":
    main()
