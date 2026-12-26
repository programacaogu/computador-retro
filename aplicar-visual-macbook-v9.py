#!/usr/bin/env python3
"""v10.3 tudo MacBook (barra de menus, menus/dialogos/scrollbars
de vidro, notificacoes, login) sobre a v10.2: apps padrao estilo MacBook, Biblioteca de Aplicativos no
lugar da aba de apps, Dock ABERTA na tela inicial (esconde com app
aberto, volta ao desktop: apps/dock_vigia.py), semaforo classico
vermelho/amarelo/verde em todas as janelas, ponteiro estilo MacBook,
Spotlight igual ao da Apple com o Muse.
Uso: aplicar-visual-macbook-v9.py [HOME]"""
import os, subprocess, sys

HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")
PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJ, "apps"))
from apps_v9 import APPS  # registro oficial dos apps

DOCK = ["arquivos","biblioteca","launcher","notas","firefox","spotify","youtube","gmail",
        "maps","chatgpt","canva","calculadora","ajustes","appstore","skydive","muse","galeria",
        "lixeira"]
# Login/atalho pelo abrir_app.py (2026-12-24, medido): sem ele cada
# boot recompilava Ilha/Dock/Barra e cada Ctrl+Espaco recompilava o
# apps_v9.py inteiro (893 KB) antes do Spotlight aparecer.
NOMES_EXTRA = {"biblioteca": ("Biblioteca", f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" biblioteca'),
               "spotlight": ("Spotlight", f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" spotlight'),
               # Lixeira no fim da Dock, igual ao MacBook: abre os
               # Arquivos ja dentro da Lixeira (icone proprio em
               # gerar-icones-v9.py; o docklet do Plank fica invisivel
               # sem gvfs, que o instalador nao traz)
               "lixeira": ("Lixeira", f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/apps_v9.py" arquivos lixeira')}

def write(rel, text):
    p = os.path.join(HOME, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(text)
    return p

INICIAR = f'python3 "{PROJ}/apps/iniciar_autostart.py"'
# Autostarts escalonados com log (correcao 2026-12-26): delay +
# nome; log em ~/.local/share/computador-retro/autostart-<nome>.log.
# Configurar Muse espera a Configuracao Inicial fechar/concluir.
def exec_auto(delay, nome, cmd):
    return f"Exec={INICIAR} {delay} {nome} -- {cmd}\n"

def main():
    # Semaforo classico (vermelho/amarelo/verde a esquerda, simbolos no
    # hover, cinza na janela inativa): gera o tema XFWM LiquidGlass SEMPRE
    # aqui tambem — antes so o aplicar-visual-ipad-mac.sh gerava, entao uma
    # atualizacao/home nova ficava com o nome do tema mas sem os botoes.
    subprocess.run([sys.executable, os.path.join(PROJ,"gerar-semaforo-v5.py"), HOME],
                   check=False)
    # base v8 (aurora, desktop limpa, janelas arredondadas, semaforo CHM|).
    # A Dock quem monta/preserva e este script (abaixo): o v8 nao
    # cria a lista dele aqui, senao numa home nova o v9 preservaria
    # a lista do v8 em vez da lista padrao certa.
    subprocess.run([sys.executable, os.path.join(PROJ,"aplicar-visual-macbook-v8.py"), HOME],
                   check=False,
                   env={**os.environ,
                        "COMPUTADOR_RETRO_SEM_DOCK_V8": "1"})
    # Icones: falha NAO pode sumir (2026-12-26 17:44, PC real: a
    # geracao nova nao chegou e a atualizacao anunciou sucesso com
    # o fundinho velho). Continua aplicando o resto (autostarts
    # etc.), mas sai com erro no fim pra quem chamou registrar e
    # nao anunciar sucesso falso; a conferencia do
    # atualizar-sistema.sh tenta gerar de novo.
    icones = subprocess.run(
        [sys.executable, os.path.join(PROJ,"gerar-icones-v9.py"), HOME],
        check=False)
    if icones.returncode != 0:
        print("ERRO: gerar-icones-v9.py falhou "
              f"(codigo {icones.returncode}); icones podem estar "
              "velhos, a conferencia vai tentar de novo.",
              file=sys.stderr)
    subprocess.run([sys.executable, os.path.join(PROJ,"gerar-cursor-mac.py"), HOME], check=False)

    # .desktop de todos os apps (Spotlight/Launchpad/menu enxergam todos)
    apps = {a[1]: (a[0], a[2]) for a in APPS}
    apps.update(NOMES_EXTRA)
    for chave, (nome, cmd) in apps.items():
        icone = os.path.join(HOME, f".local/share/icons/liquidglass/apps/128/{chave}.png")
        write(f".local/share/applications/liquid-{chave}.desktop",
              "[Desktop Entry]\nType=Application\n"
              f"Name={nome}\nExec=sh -c '{cmd}'\nIcon={icone}\n"
              "Categories=Utility;\nTerminal=false\n")

    # Dock: so os principais; o resto fica na Biblioteca/Spotlight.
    # Dock ja personalizada NAO reseta (2026-12-26 noite): este
    # script roda no atualizar-sistema.sh e antes apagava todos
    # os launchers e voltava a lista padrao — app fixado pelo
    # Gustavo e o Bambu Studio sumiam da Dock a cada atualizacao,
    # e item removido pelo botao direito ressuscitava. Existindo
    # DockItems com arquivos validos, a lista dele fica como esta
    # (orfaos fixados entram antes da Lixeira); a lista padrao so
    # nasce numa instalacao sem Dock configurada.
    launchers = os.path.join(HOME, ".config/plank/dock1/launchers")
    os.makedirs(launchers, exist_ok=True)
    import re as _re
    preservados = []
    try:
        with open(os.path.join(HOME, ".config/plank/dock1/settings"),
                  encoding="utf-8") as _f:
            _texto = _f.read()
        _m = _re.search(r"DockItems=\[(.*?)\]", _texto, _re.S)
        preservados = (_re.findall(r"'([^']+\.dockitem)'",
                                   _m.group(1)) if _m else [])
        preservados = [n for n in preservados
                       if os.path.exists(os.path.join(launchers, n))]
        def _numero(n):
            cabeca = n.split("-", 1)[0]
            return int(cabeca) if cabeca.isdigit() else 999
        for orfao in sorted(os.listdir(launchers)):
            if orfao.endswith(".dockitem") \
                    and orfao not in preservados:
                pos = next((i for i, n in enumerate(preservados)
                            if "lixeira" in n.lower()
                            or _numero(n) > _numero(orfao)),
                           len(preservados))
                preservados.insert(pos, orfao)
    except Exception:
        preservados = []
    if preservados:
        # Lixeira sempre no fim (nao sai pelo botao direito);
        # config antiga sem ela ganha a dela de volta
        if not any("appstore" in n.lower() for n in preservados):
            write(".config/plank/dock1/launchers/15-appstore.dockitem",
                  "[PlankDockItemPreferences]\n"
                  f"Launcher=file://{HOME}/.local/share/applications/liquid-appstore.desktop\n")
            _pos = next((i for i, n in enumerate(preservados)
                         if "lixeira" in n.lower()), len(preservados))
            preservados.insert(_pos, "15-appstore.dockitem")
        if not any("lixeira" in n.lower() for n in preservados):
            write(".config/plank/dock1/launchers/16-lixeira.dockitem",
                  "[PlankDockItemPreferences]\n"
                  f"Launcher=file://{HOME}/.local/share/applications/liquid-lixeira.desktop\n")
            preservados.append("16-lixeira.dockitem")
        nomes_dock = preservados
    else:
        for old in os.listdir(launchers):
            os.remove(os.path.join(launchers, old))
        for i, chave in enumerate(DOCK):
            write(f".config/plank/dock1/launchers/{i:02d}-{chave}.dockitem",
                  "[PlankDockItemPreferences]\n"
                  f"Launcher=file://{HOME}/.local/share/applications/liquid-{chave}.desktop\n")
        nomes_dock = [f"{i:02d}-{c}.dockitem"
                      for i, c in enumerate(DOCK)]

    # Tamanho/zoom da Dock tambem em arquivo (vale sem gsettings).
    # DockItems vai no arquivo tambem: sem ele o Plank relia a pasta
    # de launchers na ordem do disco e os icones abriam embaralhados
    # (Maps/Muse/YouTube na frente), mesmo com o gsettings certo.
    dock_items = ", ".join(f"'{n}'" for n in nomes_dock)
    write(".config/plank/dock1/settings",
          "[PlankDockPreferences]\nIconSize=50\nZoomEnabled=true\n"
          "ZoomPercent=155\nTheme=LiquidGlass\nPosition=3\n"
          "HideMode=0\nUnhideDelay=0\nHideDelay=350\n"
          f"DockItems=[{dock_items}]\n")
    # Dock moderna Liquid Glass (v10.6): vidro translucido limpo,
    # SEM reflexo/glow retro, pontas bem redondinhas (raio 30, quase
    # metade da altura; 46 estourava e o Plank desenhava quadrado).
    write(".local/share/plank/themes/LiquidGlass/dock.theme",
          "[PlankTheme]\nTopRoundness=30\nBottomRoundness=30\n"
          "LineWidth=1\nOuterStrokeColor=210;;255;;240;;170\n"
          "FillStartColor=238;;246;;255;;132\n"
          "FillEndColor=226;;240;;255;;118\n"
          "InnerStrokeColor=255;;255;;255;;80\n\n"
          "[PlankDockTheme]\nHorizPadding=2.6\nTopPadding=2.2\n"
          "BottomPadding=2.4\nItemPadding=3.0\nIndicatorSize=4\n"
          "IconShadowSize=1.2\nUrgentBounceHeight=1.6666666666666667\n"
          "LaunchBounceHeight=0.625\nFadeOpacity=1\nClickTime=300\n"
          "UrgentBounceTime=600\nLaunchBounceTime=600\nActiveTime=300\n"
          "SlideTime=300\nFadeTime=250\nHideTime=250\nGlowSize=0\n"
          "GlowTime=10000\nGlowPulseTime=2000\nUrgentHueShift=150\n"
          "ItemMoveTime=450\nCascadeHide=true\nBadgeColor=0;;0;;0;;0\n")
    # Dock aberta na tela inicial (v10.1): comeca visivel ('none') e o
    # vigia (apps/dock_vigia.py) esconde ('auto') quando um app abre e
    # reabre ao voltar pro desktop. Zoom estilo Mac, ponteiro MacCursor.
    write(".config/gtk-3.0/settings.ini",
          "[Settings]\ngtk-cursor-theme-name=MacCursor\ngtk-cursor-theme-size=32\n"
          "gtk-theme-name=Materia-light\ngtk-icon-theme-name=Papirus\n"
          "gtk-font-name=Noto Sans 11\n")
    write(".config/computador-retro/dock-v9.txt",
          "v10.1: Dock aberta na tela inicial (hide-mode none), esconde "
          "com app aberto (auto) via apps/dock_vigia.py; Ajustes > Tela "
          "de Inicio > Manter a Dock visivel na tela inicial\n")
    autostart = (
        "[Desktop Entry]\nType=Application\nName=Dock e ponteiro MacBook\n"
        + exec_auto(3, "dock", "sh -c \"") +
        "S=net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/; "
        "gsettings set $S hide-mode 'none'; "
        "gsettings set $S unhide-delay 0; "
        "gsettings set $S hide-delay 350; "
        "gsettings set $S icon-size 50; "
        "gsettings set $S zoom-enabled true; "
        "gsettings set $S zoom-percent 155; "
        "gsettings set $S theme LiquidGlass; "
        "gsettings set $S position 'bottom'; "
        f"gsettings set $S dock-items \"[{','.join(chr(39)+n+chr(39) for n in nomes_dock)}]\"; "
        "gsettings set org.gnome.desktop.interface cursor-theme MacCursor; "
        "gsettings set org.gnome.desktop.interface cursor-size 32; "
        "xsetroot -cursor_name left_ptr 2>/dev/null; "
        # Dock em vidro liquido bem arredondada (20:32): janela
        # propria com o mesmo efeito do Spotlight; o Plank nao
        # faz refracao. Ela le os itens da configuracao acima.
        f"pkill -x plank 2>/dev/null; python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/dock_vidro.py\""
        "\"\nX-GNOME-Autostart-enabled=true\n")
    write(".config/autostart/dock-macbook-v9.desktop", autostart)

    # Spotlight igual ao da Apple: Ctrl+Espaco (e Cmd/Super+Espaco)
    write(".config/autostart/spotlight-atalho.desktop",
          "[Desktop Entry]\nType=Application\nName=Spotlight (atalho)\n"
          + exec_auto(4, "spotlight-atalho", "sh -c \"") +
          f"xfconf-query -c xfce4-keyboard-shortcuts -p '/commands/custom/<Primary>space' -n -t string -s 'python3 {PROJ}/apps/abrir_app.py {PROJ}/apps/apps_v9.py spotlight'; "
          f"xfconf-query -c xfce4-keyboard-shortcuts -p '/commands/custom/<Super>space' -n -t string -s 'python3 {PROJ}/apps/abrir_app.py {PROJ}/apps/apps_v9.py spotlight'\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Muse no Spotlight: configuracao na 1a entrada
    write(".config/autostart/muse-spotlight.desktop",
          "[Desktop Entry]\nType=Application\nName=Muse Spotlight\n"
          f"Exec=sh -c 'python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/apps_v9.py\" muse'\n"
          "X-GNOME-Autostart-enabled=false\n")
    if not os.path.exists(os.path.join(HOME, ".config/computador-retro/muse.json")):
        write(".config/autostart/configurar-muse.desktop",
              "[Desktop Entry]\nType=Application\nName=Configurar Muse\n"
              f"Exec={INICIAR} 6 configurar-muse\n"
              "X-GNOME-Autostart-enabled=true\n")
    # Configuracao inicial estilo MacBook (2026-12-19): assistente
    # de boas-vindas com idioma, Wi-Fi, tela de update, conta,
    # aparencia e papel de parede. --primeira-vez so abre em
    # instalacao nova e marca concluido; quem ja usa nao e
    # interrompido. Reabrir pra testar: Ajustes > Geral.
    write(".config/autostart/configuracao-inicial.desktop",
          "[Desktop Entry]\nType=Application\n"
          "Name=Configuração Inicial\n"
          f"Exec={INICIAR} 5 configuracao-inicial -- python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/configuracao_inicial.py\" "
          "--primeira-vez\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Ilha Dinamica (v10): pílula no topo, desativável nos Ajustes
    write(".config/autostart/ilha-dinamica.desktop",
          "[Desktop Entry]\nType=Application\nName=Ilha Dinâmica\n"
          f"Exec={INICIAR} 2 ilha -- python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/ilha.py\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Guardiao de memoria (2026-12-24): aos 95% fecha cache, app
    # parado e .exe/Wine ocioso, nunca o app em uso/documento.
    write(".config/autostart/guardiao-memoria.desktop",
          "[Desktop Entry]\nType=Application\n"
          "Name=Guardião de Memória do Computador Retrô\n"
          f"Exec={INICIAR} 8 guardiao -- python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/guardiao_memoria.py\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Bloqueio automatico (2026-12-24): Ajustes > Tela e Brilho >
    # Bloqueio (Nunca/2/5/15 min sem mouse/teclado abre a tela de
    # bloqueio). O vigia le o config.json e dorme quando desligado.
    write(".config/autostart/bloqueio-automatico.desktop",
          "[Desktop Entry]\nType=Application\n"
          "Name=Bloqueio Automático do Computador Retrô\n"
          f"Exec={INICIAR} 9 bloqueio -- python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/bloqueio_automatico.py\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Ponte iPhone (2026-12-24): interacao PC <-> iPhone sem app
    # (QR + codigo, pagina no Safari). So sobe se ligada nos
    # Ajustes > AirDrop e iPhone; desligada, sai sozinha.
    write(".config/autostart/ponte-iphone.desktop",
          "[Desktop Entry]\nType=Application\n"
          "Name=Ponte iPhone do Computador Retrô\n"
          f"Exec={INICIAR} 10 ponte-iphone -- python3 \"{PROJ}/apps/ponte_iphone.py\" --servidor\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Janelas divididas ao abrir (2026-12-25): abriu app novo, as
    # janelas se dividem na tela naquele momento; depois nada se
    # mexe sozinho. Interruptor em Ajustes > Multitarefa e Gestos.
    write(".config/autostart/janelas-divididas.desktop",
          "[Desktop Entry]\nType=Application\n"
          "Name=Janelas Divididas ao Abrir\n"
          f"Exec={INICIAR} 11 janelas-divididas -- python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/janelas_divididas.py\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Areas de trabalho (2026-12-25): Ctrl+T mostra a lateral
    # esquerda; cada area guarda apps/janelas, fundo e config.
    write(".config/autostart/areas-trabalho.desktop",
          "[Desktop Entry]\nType=Application\n"
          "Name=Áreas de Trabalho\n"
          f"Exec={INICIAR} 12 areas-trabalho -- python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/areas_trabalho.py\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Vigia da Dock (v10.1): aberta na tela inicial, escondida com app
    # aberto/maximizado/tela cheia, reabre ao voltar pro desktop.
    # o vigia antigo (hide-mode do Plank) nao roda mais: a Dock
    # de vidro aberta/escondida se decide sozinha (dock_vidro.py)
    write(".config/autostart/dock-vigia.desktop",
          "[Desktop Entry]\nType=Application\nName=Dock na tela inicial\n"
          f"Exec=python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/dock_vigia.py\"\n"
          "X-GNOME-Autostart-enabled=false\n")
    # Semaforo em todas as janelas: reaplica tema+layout no login via
    # xfconf (vale na hora, mesmo se o xfwm4.xml tiver sido sobrescrito
    # pelo xfconfd) e regenera os botoes se faltarem.
    write(".config/autostart/semaforo-mac.desktop",
          "[Desktop Entry]\nType=Application\nName=Semaforo MacBook\n"
          + exec_auto(1, "semaforo", "sh -c \"") +
          f"python3 \\\"{PROJ}/gerar-semaforo-v5.py\\\" >/dev/null 2>&1; "
          "xfconf-query -c xfwm4 -p /general/theme -s LiquidGlass 2>/dev/null || "
          "xfconf-query -c xfwm4 -p /general/theme -n -t string -s LiquidGlass; "
          "xfconf-query -c xfwm4 -p /general/button_layout -s 'CHM|' 2>/dev/null || "
          "xfconf-query -c xfwm4 -p /general/button_layout -n -t string -s 'CHM|'; "
          "xfconf-query -c xfwm4 -p /general/title_alignment -s center 2>/dev/null || "
          "xfconf-query -c xfwm4 -p /general/title_alignment -n -t string -s center\"\n"
          "X-GNOME-Autostart-enabled=true\n")

    # ---- v10.3 TUDO MACBOOK: menus, dialogos, scrollbars, entradas,
    # botoes, abas, listas e notificacoes em vidro arredondado ----
    write(".config/gtk-3.0/gtk.css", """/* Computador Retro v10.3 - tudo MacBook */
* { font-family: "Noto Sans"; -gtk-icon-style: regular; }
window, dialog, .background { background-color: #f2f2f7; color: #1d1d1f; }
headerbar, .titlebar { background: #fbfbfd;
  border-bottom: 1px solid #dcdce6; box-shadow: none; padding: 6px 10px; }
headerbar button, .titlebar button { border-radius: 999px; }
button { background: #ffffff; border: 1px solid #dcdce6; border-radius: 999px;
  padding: 6px 16px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }
button:hover { background: #f5f5fa; }
button:active, button:checked { background: #0071e3; color: #ffffff; }
button.suggested-action { background: #0071e3; color: #ffffff; border-color: #0071e3; }
button.destructive-action { background: #ff3b30; color: #ffffff; border-color: #ff3b30; }
entry, searchentry { background: #e9e9f0; border: 1px solid #dcdce6;
  border-radius: 999px; padding: 7px 14px; caret-color: #0071e3; }
entry:focus { border-color: #0071e3; box-shadow: 0 0 0 3px rgba(0,113,227,.25); }
menu, .menu, popover, .popover { background: rgba(251,251,253,.97);
  border: 1px solid #dcdce6; border-radius: 26px; padding: 8px;
  box-shadow: 0 12px 34px rgba(0,0,0,.22); }
menuitem, modelbutton { border-radius: 16px; padding: 6px 12px; }
menuitem:hover, modelbutton:hover { background: #0071e3; color: #ffffff; }
separator { background: #e0e0e8; margin: 5px 10px; min-height: 1px; }
scrollbar { background: transparent; border: none; }
scrollbar slider { background: #c7c7cc; border-radius: 999px;
  min-width: 8px; min-height: 40px; margin: 2px; }
scrollbar slider:hover { background: #aeaeb2; }
scrollbar button { min-width: 0; min-height: 0; padding: 0; border: none;
  background: transparent; box-shadow: none; }
notebook > header { background: #ececf1; border: none; }
notebook > header tab { border-radius: 999px; padding: 5px 16px; margin: 4px 2px; }
notebook > header tab:checked { background: #ffffff;
  box-shadow: 0 1px 4px rgba(0,0,0,.14); }
treeview, list, row { background: #ffffff; }
row { border-radius: 18px; padding: 4px 8px; }
row:selected, treeview:selected { background: #0071e3; color: #ffffff; }
sidebar, .sidebar { background: #ececf1; }
tooltip { background: rgba(40,40,46,.92); color: #ffffff;
  border-radius: 18px; padding: 5px 10px; border: none; }
switch { border-radius: 999px; background: #d8d8de; }
switch:checked { background: #34c759; }
switch slider { border-radius: 999px; background: #ffffff;
  box-shadow: 0 1px 4px rgba(0,0,0,.25); }
scale trough { background: #e4e4ec; border-radius: 999px; min-height: 10px; }
scale highlight { background: #0071e3;
  border-radius: 999px; }
scale slider { background: #ffffff; border: 1px solid #dcdce6;
  border-radius: 999px; min-width: 26px; min-height: 26px;
  box-shadow: 0 2px 7px rgba(0,0,0,.2); }
progressbar trough { background: #e4e4ec; border-radius: 999px; }
progressbar progress { background: #0071e3; border-radius: 999px; }
check, radio { border-radius: 8px; }
check:checked, radio:checked { background: #0071e3; color: #ffffff; }
.xfce4-panel { background: rgba(22,40,63,.72); color: #ffffff;
  border: none; box-shadow: none; }
.xfce4-panel button { background: transparent; border: none; box-shadow: none; }
#XfceNotifyWindow { background: rgba(251,251,253,.97); color: #1d1d1f;
  border: 1px solid #dcdce6; border-radius: 36px; padding: 14px;
  box-shadow: 0 14px 38px rgba(0,0,0,.24); }
#XfceNotifyWindow label { color: #1d1d1f; }
""")
    write(".config/gtk-4.0/gtk.css",
          '@import url("../gtk-3.0/gtk.css");\n')
    # Barra de menus MacBook (topo) + painel antigo escondido
    write(".config/autostart/barra-menus-macbook.desktop",
          "[Desktop Entry]\nType=Application\nName=Barra de menus MacBook\n"
          f"Exec={INICIAR} 1 barra-menus -- python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/barra_menus.py\"\n"
          "X-GNOME-Autostart-enabled=true\n")
    # Painel do Mint NAO roda na sessao Retro (2026-12-26 18:22:
    # "mouse embaixo levanta uma segunda dock"). O jeito antigo
    # (autohide-behavior=2 + size=28) e justamente "esconde e
    # levanta no hover da borda" -- a borda da Dock. Agora quem
    # cuida e pc/painel-mint.sh: mascara de autostart persistida
    # (abaixo, vale ja no proximo login mesmo antes do autostart
    # rodar), xfce4-panel --quit limpo (kill faz o session
    # manager relancar) e vigia leve contra ressurreicao.
    # Sair do Computador Retro (painel-mint.sh restaurar) tira a
    # mascara e sobe o painel de volta.
    write(".config/autostart/xfce4-panel.desktop",
          "[Desktop Entry]\nType=Application\n"
          "Name=Painel do Mint (desligado pelo Computador Retrô)\n"
          "Comment=Na sessão Retrô quem fica embaixo é a Dock; "
          "o painel volta pelo Sair do Computador Retrô\n"
          "Exec=xfce4-panel\nHidden=true\n"
          "X-GNOME-Autostart-enabled=false\n")
    write(".config/autostart/painel-escondido.desktop",
          "[Desktop Entry]\nType=Application\nName=Painel do Mint desligado\n"
          + exec_auto(1, "painel-escondido",
                      f"sh \"{PROJ}/pc/painel-mint.sh\" vigiar")
          + "X-GNOME-Autostart-enabled=true\n")
    # Terminal com cara de MacBook: vidro escuro arredondado, sem menu antigo
    write(".config/xfce4/terminal/terminalrc",
          "[Configuration]\nFontName=Noto Sans Mono 12\n"
          "ColorForeground=#f5f5f7\nColorBackground=#1c1c22\n"
          "ColorCursor=#64d2ff\nMiscMenubarDefault=FALSE\n"
          "MiscToolbarDefault=FALSE\nMiscBordersDefault=TRUE\n"
          "ScrollingBar=TERMINAL_SCROLLBAR_NONE\n"
          "BackgroundMode=TERMINAL_BACKGROUND_TRANSPARENT\n"
          "BackgroundDarkness=0.92\nTitleMode=TERMINAL_TITLE_REPLACE\n"
          "CustomTitle=Terminal\n")
    print("v10.3 tudo MacBook aplicado: Biblioteca de Aplicativos, Dock aberta na "
          "tela inicial (vigia), semaforo em todas as janelas, ponteiro "
          "MacBook, Spotlight com o Muse")
    if icones.returncode != 0:
        sys.exit(1)

if __name__ == "__main__":
    main()
