#!/usr/bin/env python3
"""Interruptor da Biblioteca (Ajustes > Tela de Inicio) valendo.

"Biblioteca de Apps" (biblioteca_apps) so salvava no config.json:
o icone continuava na Dock e a Biblioteca abria do mesmo jeito
pela Dock, pelo menu e pelo agente. Agora a Dock le daqui e tira
o icone (e poe de volta ao religar), e abrir a Biblioteca com o
interruptor desligado mostra um aviso com botao pra religar --
nada de fingir que abriu. Padrao: ligada, igual ao interruptor.
Leitura com cache pelo mtime do config, pra Dock nao abrir o
arquivo a cada passada do vigia (leve no Core 2 Duo/UTM SE).

Uso: biblioteca_ajustes.py [--teste]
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


def ligada():
    """A Biblioteca de Apps esta ligada nos Ajustes?"""
    return _config().get("biblioteca_apps", True) is not False


def definir_ligada(valor):
    """Liga/desliga gravando no config.json (botao do aviso)."""
    cfg = {}
    try:
        with open(CONF, encoding="utf-8") as f:
            dados = json.load(f)
        if isinstance(dados, dict):
            cfg = dados
    except Exception:
        pass
    cfg["biblioteca_apps"] = bool(valor)
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    with open(CONF, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
    _cache["mtime"] = None
    return ligada()


if __name__ == "__main__":
    if "--teste" in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            CONF = os.path.join(tmp, "config.json")
            _cache["mtime"] = None
            assert ligada(), "sem config: ligada"
            with open(CONF, "w", encoding="utf-8") as f:
                json.dump({"biblioteca_apps": False}, f)
            assert not ligada()
            assert definir_ligada(True) and ligada()
            # nao apaga o resto do config ao religar
            with open(CONF, encoding="utf-8") as f:
                assert json.load(f)["biblioteca_apps"] is True
            assert not definir_ligada(False) and not ligada()
        print("biblioteca_ajustes: teste ok")
    else:
        print("sim" if ligada() else "nao")
