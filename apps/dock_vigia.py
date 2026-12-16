#!/usr/bin/env python3
"""Vigia da Dock (v10.1): Dock aberta na tela inicial, escondida com app aberto.

Pedido do Gustavo: "deixa a Dock aberta quando estiver na tela inicial".
Nenhum hide-mode do Plank faz exatamente isso:
  none            -> sempre visivel (tambem por cima de app maximizado)
  auto            -> sempre escondida, so aparece com o mouse embaixo
  intelligent / dodge-* -> foge da janela ativa/maximizada, mas continua
                     visivel com janela aberta longe dela
Entao este vigia alterna o hide-mode conforme a tela:
  tela inicial/desktop (nenhuma janela de app aberta) -> 'none'  (aberta)
  qualquer janela de app aberta (maximizada, tela cheia ou normal,
  com o mouse longe da Dock)                          -> 'auto'  (esconde,
                     volta com o mouse bem embaixo, como no macOS)
  voltou pra tela inicial                             -> 'none' de novo

Respeita Ajustes > Tela de Inicio:
  dock_tela_inicial (padrao ligado): desligado = comportamento antigo
                     (sempre 'auto', escondida ate o mouse ir embaixo)
  dock_visivel      (padrao ligado): desligado = Dock sempre escondida

Janelas sao listadas com xdotool (ja vem no setup.sh); o estado
maximizada/tela cheia e confirmado com xprop quando ele existe
(x11-utils, tambem no setup.sh). Painel, Dock e desktop nao contam
como "app aberto" (tipo DOCK/DESKTOP ou classes conhecidas).

Uso:
  dock_vigia.py            # daemon (autostart)
  dock_vigia.py --once     # aplica uma vez e sai
  dock_vigia.py --status   # mostra o que enxerga e o modo decidido
"""
import json, os, subprocess, sys, time

HOME = os.path.expanduser("~")
CONFIG = os.path.join(HOME, ".config/computador-retro/config.json")
TRAVA = os.path.join(HOME, ".config/computador-retro/dock-vigia.pid")
PLANK = ("net.launchpad.plank.dock.settings:"
         "/net/launchpad/plank/docks/dock1/")
INTERVALO = 0.6  # segundos entre olhadas (leve: so xdotool)

# classes que sao a propria tela inicial/moldura, nao um app aberto
CLASSES_IGNORADAS = {
    "plank", "xfce4-panel", "xfdesktop", "xfce4-notifyd", "xfwm4",
    "gala", "mutter", "conky", "tint2", "polybar", "ulauncher",
    "albert", "rofi", "dunst", "notify-osd",
}
TIPOS_IGNORADOS = ("_NET_WM_WINDOW_TYPE_DOCK",
                   "_NET_WM_WINDOW_TYPE_DESKTOP",
                   "_NET_WM_WINDOW_TYPE_TOOLBAR",
                   "_NET_WM_WINDOW_TYPE_MENU",
                   "_NET_WM_WINDOW_TYPE_SPLASH",
                   "_NET_WM_WINDOW_TYPE_NOTIFICATION")


def ler_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def decidir_modo(janelas_app, cfg):
    """Puro/testavel: lista de janelas de app abertas + config -> hide-mode."""
    if not cfg.get("dock_visivel", True):
        return "auto"
    if not cfg.get("dock_tela_inicial", True):
        return "auto"
    return "none" if not janelas_app else "auto"


def _rodar(cmd, timeout=3):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def _tela():
    saida = _rodar(["xdotool", "getdisplaygeometry"])
    try:
        w, h = saida.split()
        return int(w), int(h)
    except Exception:
        return 0, 0


def _info_xprop(wid):
    """(tipo, estados) via xprop; ('', []) se xprop nao existir."""
    saida = _rodar(["xprop", "-id", str(wid),
                    "_NET_WM_WINDOW_TYPE", "_NET_WM_STATE"])
    tipo, estados = "", []
    for linha in saida.splitlines():
        if "_NET_WM_WINDOW_TYPE" in linha and "=" in linha:
            tipo = linha.split("=", 1)[1].strip()
        if "_NET_WM_STATE" in linha and "=" in linha:
            estados = [e.strip() for e in linha.split("=", 1)[1].split(",")]
    return tipo, estados


def janelas_de_app():
    """Janelas visiveis de aplicativos (sem painel/Dock/desktop/ilha).

    Devolve lista de dicts {id, classe, titulo, maximizada, tela_cheia}.
    """
    ids = _rodar(["xdotool", "search", "--onlyvisible", "--name", "."])
    if not ids:
        return []
    tela_w, tela_h = _tela()
    apps = []
    for wid in ids.splitlines():
        wid = wid.strip()
        if not wid.isdigit():
            continue
        classe = _rodar(["xdotool", "getwindowclassname", wid]).lower()
        titulo = _rodar(["xdotool", "getwindowname", wid])
        # sem xprop a Dock aparece com classe vazia e titulo "plank"
        if classe in CLASSES_IGNORADAS or titulo.strip().lower() in \
                ("plank", "xfce4-panel", "área de trabalho", "desktop"):
            continue
        tipo, estados = _info_xprop(wid)
        if any(t in tipo for t in TIPOS_IGNORADOS):
            continue
        if "_NET_WM_STATE_SKIP_TASKBAR" in estados and \
                "_NET_WM_STATE_ABOVE" in estados:
            continue  # ilha dinamica / overlays flutuantes
        geo = _rodar(["xdotool", "getwindowgeometry", "--shell", wid])
        valores = {}
        for linha in geo.splitlines():
            if "=" in linha:
                k, _, v = linha.partition("=")
                valores[k.strip()] = v.strip()
        try:
            w, h = int(valores.get("WIDTH", 0)), int(valores.get("HEIGHT", 0))
        except ValueError:
            w = h = 0
        if w < 40 or h < 40:
            continue  # janelinha invisivel/auxiliar
        maximizada = ("_NET_WM_STATE_MAXIMIZED_VERT" in estados and
                      "_NET_WM_STATE_MAXIMIZED_HORZ" in estados)
        tela_cheia = "_NET_WM_STATE_FULLSCREEN" in estados
        if not estados and tela_w and tela_h:
            # sem xprop: infere pelo tamanho ocupando (quase) a tela toda
            tela_cheia = w >= tela_w * 0.99 and h >= tela_h * 0.99
            maximizada = w >= tela_w * 0.98 and h >= tela_h * 0.88
        apps.append({"id": wid, "classe": classe, "titulo": titulo,
                     "maximizada": maximizada, "tela_cheia": tela_cheia})
    return apps


def aplicar_modo(modo):
    """So chama o gsettings quando o modo muda (nao fica martelando)."""
    atual = _rodar(["gsettings", "get", PLANK, "hide-mode"]).strip("'")
    if atual == modo:
        return False
    _rodar(["gsettings", "set", PLANK, "hide-mode", modo])
    if modo == "auto":
        # escondida, mas volta na hora com o mouse bem embaixo
        _rodar(["gsettings", "set", PLANK, "unhide-delay", "0"])
        _rodar(["gsettings", "set", PLANK, "hide-delay", "350"])
    return True


def passo():
    cfg = ler_config()
    apps = janelas_de_app()
    modo = decidir_modo(apps, cfg)
    aplicar_modo(modo)
    return modo, apps, cfg


def _instancia_unica():
    try:
        with open(TRAVA, encoding="utf-8") as f:
            pid = int(f.read().strip())
        os.kill(pid, 0)
        return False  # ja tem um vigia rodando
    except Exception:
        pass
    os.makedirs(os.path.dirname(TRAVA), exist_ok=True)
    with open(TRAVA, "w", encoding="utf-8") as f:
        f.write(str(os.getpid()))
    return True


def main():
    if "--status" in sys.argv:
        modo, apps, cfg = passo()
        print("config:", {k: cfg.get(k, True) for k in
                          ("dock_visivel", "dock_tela_inicial")})
        print("janelas de app abertas:", len(apps))
        for a in apps:
            print(" -", a["classe"] or "?", "|", a["titulo"][:60],
                  "| maximizada" if a["maximizada"] else "",
                  "| tela cheia" if a["tela_cheia"] else "")
        print("hide-mode decidido:", modo,
              "(none = Dock aberta na tela inicial)" if modo == "none"
              else "(auto = escondida, mouse embaixo mostra)")
        return
    if "--once" in sys.argv:
        passo()
        return
    if not _instancia_unica():
        return
    while True:
        try:
            passo()
        except Exception:
            pass  # nunca derruba a sessao por causa da Dock
        time.sleep(INTERVALO)


if __name__ == "__main__":
    main()
