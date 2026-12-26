#!/usr/bin/env python3
"""Interruptores da Busca (Ajustes > Busca) valendo no Spotlight.

"Mostrar Apps na Busca" (busca_apps) e "Mostrar Arquivos na
Busca" (busca_arquivos) so salvavam no config.json e o
Spotlight mostrava tudo do mesmo jeito. Agora o Spotlight le
daqui: desligado, o grupo some dos resultados, do contador e
da barra de filtros -- e arquivo nem e procurado no disco
(mais leve no Core 2 Duo/UTM SE). Padrao: ligado, igual ao
interruptor. Leitura com cache pelo mtime do config, pra nao
abrir o arquivo a cada tecla digitada.

Uso: busca_ajustes.py [apps|arquivos|--teste]
"""
import json, os, sys

HOME = os.path.expanduser("~")
CONF = os.path.join(HOME, ".config/computador-retro/config.json")
_cache = {"mtime": None, "cfg": {}}


def _config():
    try:
        mtime = os.stat(CONF).st_mtime_ns
    except Exception:
        return {}
    if _cache["mtime"] != mtime:
        try:
            with open(CONF, encoding="utf-8") as f:
                dados = json.load(f)
            _cache["cfg"] = dados if isinstance(dados, dict) else {}
        except Exception:
            _cache["cfg"] = {}
        _cache["mtime"] = mtime
    return _cache["cfg"]


def mostrar_apps():
    """Aplicativos, Meus Apps e Launcher aparecem na busca?"""
    return _config().get("busca_apps", True) is not False


def mostrar_arquivos():
    """Arquivos aparecem (e sao procurados) na busca?"""
    return _config().get("busca_arquivos", True) is not False


if __name__ == "__main__":
    if "--teste" in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            CONF = os.path.join(tmp, "config.json")
            _cache["mtime"] = None
            assert mostrar_apps() and mostrar_arquivos(), "sem config: ligado"
            with open(CONF, "w", encoding="utf-8") as f:
                json.dump({"busca_apps": False}, f)
            assert not mostrar_apps() and mostrar_arquivos()
            with open(CONF, "w", encoding="utf-8") as f:
                json.dump({"busca_apps": True,
                           "busca_arquivos": False}, f)
            # mtime pode empatar no mesmo ns em disco rapido:
            # no uso real o clique nos Ajustes e segundos antes
            os.utime(CONF, ns=(0, os.stat(CONF).st_mtime_ns + 1))
            assert mostrar_apps() and not mostrar_arquivos()
        print("busca_ajustes: teste ok")
    elif "arquivos" in sys.argv:
        print("sim" if mostrar_arquivos() else "nao")
    else:
        print("sim" if mostrar_apps() else "nao")
