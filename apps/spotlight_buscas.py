#!/usr/bin/env python3
"""Buscas recentes do Spotlight do Computador Retro.

Igual ao Spotlight do MacBook: o que voce buscou de verdade (e
abriu/executou a partir da busca) fica guardado neste aparelho, em
spotlight-buscas.json, e aparece ao abrir o Spotlight vazio, pra
refazer a busca com um toque. Repetir a mesma busca so traz ela
pro topo e soma na contagem, sem duplicar. Maximo de 12 buscas;
busca curtinha (1 letra) ou gigante nao entra.

Desliga em Ajustes > Busca > Buscas Recentes (config
historico_buscas). Desligado, nada novo e anotado e a secao some.

Uso: spotlight_buscas.py [listar|limpar|--teste]
"""
import datetime, json, os, re, sys, unicodedata

HOME = os.path.expanduser("~")
DATA = os.path.join(HOME, ".local/share/computador-retro")
CONF = os.path.join(HOME, ".config/computador-retro/config.json")
ARQUIVO = os.path.join(DATA, "spotlight-buscas.json")
MAX_ITENS = 12
MAX_TEXTO = 120


def ativo():
    """Interruptor dos Ajustes (padrao ligado)."""
    try:
        with open(CONF, encoding="utf-8") as f:
            return json.load(f).get("historico_buscas", True) is not False
    except Exception:
        return True


def _chave(texto):
    """Mesma busca com/sem acento e maiuscula conta como uma so."""
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return texto.lower()


def historico():
    """Itens do mais novo pro mais antigo: [{texto, quando, vezes}]."""
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            dados = json.load(f)
        return [i for i in dados
                if isinstance(i, dict) and i.get("texto")]
    except Exception:
        return []


def _salvar(itens):
    os.makedirs(DATA, exist_ok=True)
    tmp = ARQUIVO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=1)
    os.chmod(tmp, 0o600)
    os.replace(tmp, ARQUIVO)


def registrar(texto, agora=None):
    """Anota uma busca de verdade. Devolve True se entrou (ou se
    voltou pro topo), False se foi ignorada (desligado, curta
    demais ou grande demais pra guardar)."""
    if not ativo():
        return False
    texto = re.sub(r"\s+", " ", str(texto or "")).strip()
    if len(texto) < 2 or len(texto) > MAX_TEXTO:
        return False
    agora = agora or datetime.datetime.now()
    chave = _chave(texto)
    vezes = 1
    resto = []
    for item in historico():
        if _chave(item.get("texto", "")) == chave:
            vezes = int(item.get("vezes", 1)) + 1
        else:
            resto.append(item)
    resto.insert(0, {"texto": texto,
                     "quando": agora.isoformat(timespec="seconds"),
                     "vezes": vezes})
    _salvar(resto[:MAX_ITENS])
    return True


def apagar(texto):
    chave = _chave(str(texto or ""))
    itens = [i for i in historico()
             if _chave(i.get("texto", "")) != chave]
    _salvar(itens)
    return itens


def limpar():
    _salvar([])
    return []


def sub_rotulo(item, agora=None):
    """'hoje 12:41 · 3 vezes · Enter busca de novo'."""
    try:
        import area_transferencia as _at
        quando = _at.quando_rotulo(item.get("quando"), agora)
    except Exception:
        quando = ""
    vezes = int(item.get("vezes", 1))
    partes = [p for p in (quando,
                          f"{vezes} vezes" if vezes > 1 else "")
              if p]
    partes.append("Enter busca de novo")
    return " · ".join(partes)


def _teste():
    assert registrar("chaveiro cassia")
    assert registrar("  chaveiro   cassia ")
    itens = historico()
    assert len(itens) == 1 and itens[0]["vezes"] == 2, itens
    assert registrar("Chaveiro Cássia")
    itens = historico()
    assert len(itens) == 1 and itens[0]["vezes"] == 3, itens
    assert registrar("125 + 375")
    assert not registrar("a")
    assert not registrar("x" * (MAX_TEXTO + 1))
    assert [i["texto"] for i in historico()] == \
        ["125 + 375", "Chaveiro Cássia"]
    apagar("125 + 375")
    assert [i["texto"] for i in historico()] == ["Chaveiro Cássia"]
    limpar()
    assert historico() == []
    print("spotlight_buscas: teste ok")


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    comando = sys.argv[1] if len(sys.argv) > 1 else "listar"
    if comando == "--teste":
        _teste()
    elif comando == "limpar":
        limpar()
        print("buscas recentes apagadas")
    else:
        for item in historico():
            print(f"{item['texto']}  ({sub_rotulo(item)})")
