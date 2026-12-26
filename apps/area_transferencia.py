#!/usr/bin/env python3
"""Historico da area de transferencia do Computador Retro.

Igual ao Spotlight do macOS novo: o que voce copia fica guardado
(neste aparelho, em clipboard-historico.json, so seu usuario le) e
aparece no Spotlight pra copiar de novo, buscar, apagar um item ou
limpar tudo. Quem anota e a Ilha Dinamica, que fica sempre rodando
e percebe cada copia nova; o Spotlight tambem anota o que estiver
copiado quando ele abre (cobre a Ilha desligada nos Ajustes).

Desliga em Ajustes > Busca > Historico da Area de Transferencia
(config historico_copiados). Desligado, nada novo e anotado.
Texto vazio ou gigante nao entra; repetir a mesma copia so traz o
item pro topo, sem duplicar. Maximo de 20 itens.
"""
import datetime, json, os, re, subprocess, sys

HOME = os.path.expanduser("~")
DATA = os.path.join(HOME, ".local/share/computador-retro")
CONF = os.path.join(HOME, ".config/computador-retro/config.json")
ARQUIVO = os.path.join(DATA, "clipboard-historico.json")
MAX_ITENS = 20
MAX_TEXTO = 8000


def ativo():
    """Interruptor dos Ajustes (padrao ligado)."""
    try:
        with open(CONF, encoding="utf-8") as f:
            return json.load(f).get("historico_copiados", True) is not False
    except Exception:
        return True


def historico():
    """Itens do mais novo pro mais antigo: [{texto, quando}]."""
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
    """Anota uma copia de verdade. Devolve True se entrou (ou se
    voltou pro topo), False se foi ignorada (desligado, vazio ou
    grande demais pra guardar)."""
    if not ativo():
        return False
    texto = str(texto or "")
    if not texto.strip() or len(texto) > MAX_TEXTO:
        return False
    agora = agora or datetime.datetime.now()
    itens = [i for i in historico() if i.get("texto") != texto]
    itens.insert(0, {"texto": texto,
                     "quando": agora.isoformat(timespec="seconds")})
    _salvar(itens[:MAX_ITENS])
    return True


# Quem segura a copia depois que quem copiou fecha: no X11 a
# area de transferencia mora no processo dono da selecao --
# o Spotlight copiava o resultado da conta, o Gustavo apertava
# Esc e colar no Notas/Bambu vinha vazio, porque o dono tinha
# morrido (medido 2026-12-26 noite; o instalador nem punha
# xclip/xsel no PC dele). O segurador e um python3-tk minimo
# (ja garantido pelo instalador) que le o texto pelo stdin --
# nunca pela linha de comando, que qualquer um le no ps --,
# assume a selecao e sai sozinho quando outra copia toma o
# lugar. Com xclip/xsel/wl-copy na maquina, eles fazem esse
# papel (forkam e seguram a selecao) e nenhum segurador nasce.
_SEGURADOR = (
    "import sys, tkinter as tk\n"
    "texto = sys.stdin.read()\n"
    "if not texto:\n"
    "    raise SystemExit\n"
    "r = tk.Tk(); r.withdraw()\n"
    "r.clipboard_clear(); r.clipboard_append(texto); r.update()\n"
    "def conferir():\n"
    "    try:\n"
    "        atual = r.clipboard_get()\n"
    "    except Exception:\n"
    "        atual = None\n"
    "    if atual != texto:\n"
    "        r.destroy(); return\n"
    "    r.after(1500, conferir)\n"
    "r.after(1500, conferir)\n"
    "r.mainloop()\n")


def copiar(texto, raiz=None):
    """Copia de verdade: cola em outro app mesmo depois que
    quem copiou (Spotlight) fechar. A janela atual assume na
    hora (colar imediato funciona) e o segurador assume em
    seguida, sem mudar o texto. Devolve True se algum caminho
    segurou a copia."""
    texto = str(texto or "")
    if not texto:
        return False
    if raiz is not None:
        try:
            raiz.clipboard_clear()
            raiz.clipboard_append(texto)
            raiz.update()
        except Exception:
            pass
    for cmd in (["xclip", "-selection", "clipboard"],
                ["xsel", "--clipboard", "--input"],
                ["wl-copy"]):
        try:
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL,
                                 start_new_session=True)
            p.communicate(texto.encode("utf-8"), timeout=2)
            if p.returncode == 0:
                return True
        except Exception:
            continue
    try:
        p = subprocess.Popen(
            [sys.executable, "-c", _SEGURADOR],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, start_new_session=True)
        p.stdin.write(texto.encode("utf-8"))
        p.stdin.close()
        return True
    except Exception:
        return raiz is not None


def apagar(texto):
    itens = [i for i in historico() if i.get("texto") != texto]
    _salvar(itens)
    return itens


def limpar():
    _salvar([])
    return []


def titulo(texto):
    """Primeira linha util, espacos juntados, pra mostrar na lista."""
    for linha in str(texto).splitlines():
        if linha.strip():
            return re.sub(r"\s+", " ", linha.strip())
    return ""


def tipo(texto):
    """Rotulo curto do que foi copiado, olhando o conteudo."""
    t = str(texto).strip()
    if re.fullmatch(r"https?://\S+", t):
        return "Link"
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", t):
        return "E-mail"
    if t.startswith(("/", "~/")) and "\n" not in t:
        return "Caminho de arquivo"
    linhas = [l for l in t.splitlines() if l.strip()]
    if len(linhas) > 1:
        return f"Texto · {len(linhas)} linhas"
    if re.fullmatch(r"-?[0-9][0-9\.,]*", t):
        return "Número"
    return f"{len(t)} caracteres"


def quando_rotulo(quando, agora=None):
    """'agora', 'há 5 min', 'hoje 08:12', 'ontem 21:40', '12 de dez'."""
    try:
        dt = datetime.datetime.fromisoformat(quando)
    except Exception:
        return ""
    agora = agora or datetime.datetime.now()
    segundos = (agora - dt).total_seconds()
    if segundos < 90:
        return "agora"
    if segundos < 3600:
        return f"há {int(segundos // 60)} min"
    if dt.date() == agora.date():
        return "hoje " + dt.strftime("%H:%M")
    if (agora.date() - dt.date()).days == 1:
        return "ontem " + dt.strftime("%H:%M")
    meses = ("jan", "fev", "mar", "abr", "mai", "jun",
             "jul", "ago", "set", "out", "nov", "dez")
    return f"{dt.day} de {meses[dt.month - 1]}"
