#!/usr/bin/env python3
"""Bloqueio automatico do Computador Retro (2026-12-24).

Ajustes > Tela e Brilho > Bloqueio: Nunca / 2 / 5 / 15 minutos
(config.json, chave bloqueio_auto). Antes o segmentado so salvava
a escolha e nada bloqueava; este vigia faz valer: le o tempo sem
mouse/teclado direto do X (XScreenSaverQueryInfo, libXss via
ctypes, sem processo externo) e, ao passar do limite, abre a tela
de bloqueio (tela-bloqueio.py, a mesma do menu).

Leve pro PC fraco/UTM SE: uma olhada a cada 5 s (30 s quando esta
desligado), sem janela, sem Tk. Instancia unica por flock.
Depois de bloquear, so arma de novo quando houver atividade de
verdade (desbloquear usa mouse/teclado, entao o contador do X
zera sozinho); se a tela de bloqueio fechar sem atividade, nao
fica reabrindo em loop.

Uso: bloqueio_automatico.py [--teste-segundos N]
     --teste-segundos ignora o config e usa N segundos (teste).
"""
import ctypes, fcntl, json, os, subprocess, sys, time

CONFIG = os.path.expanduser("~/.config/computador-retro/config.json")
TRAVA = os.path.expanduser(
    "~/.local/share/computador-retro/bloqueio-automatico.lock")
AQUI = os.path.dirname(os.path.abspath(__file__))


_limite_cache = {"marca": None, "valor": None}


def limite_segundos():
    # cache por data+tamanho: ligado, o vigia relia o
    # config.json a cada poucos segundos pra sempre
    try:
        st = os.stat(CONFIG)
        marca = (st.st_mtime_ns, st.st_size)
    except Exception:
        marca = None
    if marca is not None and marca == _limite_cache["marca"]:
        return _limite_cache["valor"]
    try:
        with open(CONFIG, encoding="utf-8") as f:
            valor = str(json.load(f).get("bloqueio_auto", "nunca"))
    except Exception:
        return None
    resultado = int(valor) * 60 if valor in ("2", "5", "15") \
        else None  # "nunca" ou qualquer outra coisa: desligado
    _limite_cache["marca"] = marca
    _limite_cache["valor"] = resultado
    return resultado


class IdleX:
    """Tempo sem entrada (ms) via XScreenSaverQueryInfo."""

    def __init__(self):
        self.x11 = ctypes.CDLL("libX11.so.6")
        self.xss = ctypes.CDLL("libXss.so.1")
        self.x11.XOpenDisplay.restype = ctypes.c_void_p
        self.x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        self.x11.XDefaultRootWindow.restype = ctypes.c_ulong
        self.x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]

        class Info(ctypes.Structure):
            _fields_ = [("window", ctypes.c_ulong),
                        ("state", ctypes.c_int),
                        ("kind", ctypes.c_int),
                        ("til_or_since", ctypes.c_ulong),
                        ("idle", ctypes.c_ulong),
                        ("event_mask", ctypes.c_ulong)]

        self._Info = Info
        self.xss.XScreenSaverAllocInfo.restype = ctypes.POINTER(Info)
        self.xss.XScreenSaverQueryInfo.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(Info)]
        self.display = self.x11.XOpenDisplay(None)
        if not self.display:
            raise RuntimeError("sem display X")
        self.raiz = self.x11.XDefaultRootWindow(self.display)
        self.info = self.xss.XScreenSaverAllocInfo()

    def segundos(self):
        if not self.xss.XScreenSaverQueryInfo(
                self.display, self.raiz, self.info):
            return None
        return self.info.contents.idle / 1000.0


def bloqueio_aberto():
    return subprocess.run(
        ["pgrep", "-f", "apps/tela-bloqueio.py"],
        capture_output=True).returncode == 0


def bloquear():
    subprocess.Popen(
        [sys.executable, os.path.join(AQUI, "abrir_app.py"),
         os.path.join(AQUI, "tela-bloqueio.py")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True)


def main():
    teste = None
    for arg in sys.argv[1:]:
        if arg.startswith("--teste-segundos="):
            teste = max(1, int(arg.split("=", 1)[1]))
    os.makedirs(os.path.dirname(TRAVA), exist_ok=True)
    trava = open(TRAVA, "w")
    try:
        fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return 0  # ja tem um vigia rodando
    try:
        idle = IdleX()
    except Exception:
        return 0  # sem X/libXss nao ha como medir; nao inventa
    armado = True
    anterior = None
    while True:
        limite = teste if teste is not None else limite_segundos()
        if limite is None:
            armado = True
            time.sleep(30)  # desligado: quase nao acorda
            continue
        parado = idle.segundos()
        if parado is None:
            time.sleep(5)
            continue
        if anterior is not None and parado < anterior - 0.5:
            armado = True  # contador zerou: atividade de verdade
        anterior = parado
        if armado and parado >= limite and not bloqueio_aberto():
            bloquear()
            armado = False  # so rearma com atividade (acima)
        # dorme ate perto do limite, no maximo 5 s por olhada
        falta = limite - parado
        time.sleep(1 if teste is not None else
                   max(1.0, min(5.0, falta)) if falta > 0 else 5.0)


if __name__ == "__main__":
    sys.exit(main())
