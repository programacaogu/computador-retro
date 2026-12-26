#!/usr/bin/env python3
"""Abre um app do Computador Retrô sem recompilar o arquivo a
cada clique.

Por que: o Python só guarda bytecode compilado de módulo
importado; o arquivo principal é recompilado inteiro em toda
abertura. Medido em 2026-12-24 nesta máquina: compilar o
apps_v9.py (893 KB, Notas/Relógio/Biblioteca/Spotlight...)
custa 294 ms de CPU antes da janela aparecer — no UTM SE do
iPad, que emula o processador, isso vira segundos por clique.

Este abridor guarda o bytecode compilado em
~/.cache/computador-retro/bytecode/ (conferindo data e
tamanho do arquivo-fonte, igual ao .pyc normal) e executa
direto dele. Editou o app? A data muda, recompila uma vez e
atualiza o cache sozinho. Primeira abertura: compila e guarda
(igual a antes, mais a gravação do cache). Desliga com
COMPUTADOR_RETRO_SEM_CACHE=1.

Uso: python3 abrir_app.py <app.py> [argumentos...]
     python3 abrir_app.py --precompilar   (aquece todos os apps)
"""
import hashlib
import importlib.util
import json
import marshal
import os
import signal
import struct
import subprocess
import sys
import time

CACHE = os.path.join(os.path.expanduser("~"), ".cache",
                     "computador-retro", "bytecode")


def caminho_cache(fonte):
    chave = hashlib.sha1(fonte.encode("utf-8")).hexdigest()[:12]
    nome = os.path.splitext(os.path.basename(fonte))[0]
    return os.path.join(
        CACHE, f"{nome}-{chave}.{sys.implementation.cache_tag}.pyc")


def compilar(fonte):
    with open(fonte, "rb") as f:
        return compile(f.read(), fonte, "exec", dont_inherit=True)


def guardar(fonte, codigo):
    """Grava o bytecode com cabeçalho igual ao .pyc (magic,
    flags, data e tamanho da fonte). Falha aqui nunca impede
    o app de abrir: cache é otimização, não requisito."""
    try:
        st = os.stat(fonte)
        os.makedirs(CACHE, exist_ok=True)
        destino = caminho_cache(fonte)
        tmp = destino + f".tmp{os.getpid()}"
        with open(tmp, "wb") as f:
            f.write(importlib.util.MAGIC_NUMBER)
            f.write(struct.pack("<III", 0, int(st.st_mtime) & 0xFFFFFFFF,
                                st.st_size & 0xFFFFFFFF))
            f.write(marshal.dumps(codigo))
        os.replace(tmp, destino)
    except Exception:
        pass


def carregar(fonte):
    """Bytecode do cache se a fonte não mudou; senão None."""
    try:
        st = os.stat(fonte)
        with open(caminho_cache(fonte), "rb") as f:
            dados = f.read()
        if dados[:4] != importlib.util.MAGIC_NUMBER:
            return None
        _flags, mtime, tamanho = struct.unpack("<III", dados[4:16])
        if mtime != (int(st.st_mtime) & 0xFFFFFFFF):
            return None
        if tamanho != (st.st_size & 0xFFFFFFFF):
            return None
        return marshal.loads(dados[16:])
    except Exception:
        return None


def codigo_de(fonte):
    if os.environ.get("COMPUTADOR_RETRO_SEM_CACHE") == "1":
        return compilar(fonte)
    codigo = carregar(fonte)
    if codigo is None:
        codigo = compilar(fonte)
        guardar(fonte, codigo)
    return codigo


def atualizado(fonte):
    """Cache já serve para esta fonte? Só lê o cabeçalho de
    16 bytes — é o que roda no login, tem que ser quase nada."""
    try:
        st = os.stat(fonte)
        with open(caminho_cache(fonte), "rb") as f:
            cab = f.read(16)
        if cab[:4] != importlib.util.MAGIC_NUMBER:
            return False
        _flags, mtime, tamanho = struct.unpack("<III", cab[4:16])
        return (mtime == (int(st.st_mtime) & 0xFFFFFFFF)
                and tamanho == (st.st_size & 0xFFFFFFFF))
    except Exception:
        return False


def precompilar(arquivos):
    t0 = time.perf_counter()
    total = novos = 0
    for fonte in arquivos:
        try:
            if not atualizado(fonte):
                guardar(fonte, compilar(fonte))
                novos += 1
                print(f"  {os.path.basename(fonte)}")
            total += os.path.getsize(caminho_cache(fonte))
        except Exception as e:
            print(f"  {os.path.basename(fonte)}: pulado ({e})")
    print(f"{len(arquivos)} apps conferidos, {novos} "
          f"(re)compilados em {time.perf_counter() - t0:.2f} s, "
          f"cache de {total / 1048576:.1f} MB em {CACHE}")


def _nascimento(pid):
    """Starttime do processo (mesma conta do guardiao)."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            stat = f.read().decode("utf-8", "replace")
        resto = stat[stat.rfind(")") + 2:].split()
        if resto[0] == "Z":
            return None
        return int(resto[19]) / os.sysconf("SC_CLK_TCK")
    except (OSError, ValueError, IndexError):
        return None


def acordar_comprimido(fonte, args):
    """Clique em app comprimido acorda o que ja esta aberto.

    O guardiao comprime o app parado e congela (SIGSTOP);
    ele volta quando a RAM cai ou quando a janela reaparece
    na tela. Mas app minimizado nao reaparece sozinho: o
    clique na Dock/Biblioteca/Spotlight caia aqui e abria
    uma SEGUNDA copia (medido: 74 -> 148 MB, original
    congelado com o estado preso) -- no PC de 2 GB, o
    contrario do que comprimir queria. Agora o abridor
    (caminho unico de Dock/Biblioteca/Spotlight/Tela de
    Inicio) confere o registro do guardiao: mesmo arquivo,
    mesmos argumentos, nascimento conferido (pid
    reaproveitado nao acorda ninguem) -> WILLNEED pelo
    helper se houver + SIGCONT na familia + traz a janela
    pra frente se der, e nao abre copia. Quem limpa o
    registro e o guardiao (reconciliar: acordado por fora
    sai do registro com folga de 30 s). Quem espera
    (servidor/mensageiro) nao congela e nao entra aqui.
    Sem registro, o custo e um stat. Desliga com
    COMPUTADOR_RETRO_SEM_ACORDAR=1."""
    if os.environ.get("COMPUTADOR_RETRO_SEM_ACORDAR") == "1":
        return False
    base = os.path.join(os.path.expanduser("~"), ".local",
                        "share", "computador-retro")
    try:
        with open(os.path.join(base, "comprimidos.json"),
                  encoding="utf-8") as f:
            registro = json.load(f)
    except (OSError, ValueError):
        return False
    if not isinstance(registro, dict) or not registro:
        return False
    for pid_txt, info in registro.items():
        if not isinstance(info, dict) or \
                not info.get("congelado", True):
            continue
        try:
            pid = int(pid_txt)
        except ValueError:
            continue
        nascimento = _nascimento(pid)
        if nascimento is None or abs(
                nascimento - info.get("nascimento", -1)) > 0.01:
            continue    # morreu ou pid reaproveitado
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmd = [p.decode("utf-8", "replace")
                       for p in f.read().split(b"\0") if p]
        except OSError:
            continue
        # O processo aberto e `abrir_app.py fonte args...`
        # (argv[0] vira a fonte dentro dele, mas o cmdline
        # do kernel guarda o lancamento). Mesmo arquivo e
        # mesmos argumentos: Arquivos nao acorda Lixeira.
        if fonte not in cmd:
            continue
        if cmd[cmd.index(fonte) + 1:] != list(args):
            continue
        _acordar_familia(base, pid, info)
        return True
    return False


def _trazer_pra_frente(pid):
    """Mapeia/levanta/ativa as janelas do processo ja aberto.

    So windowactivate nao restaurava app minimizado do Retro:
    a janela e overrideredirect (o xfwm4 nao gerencia) e o
    _NET_ACTIVE_WINDOW nao mapeia nada -- clicar no icone da
    Dock com o app minimizado nao mostrava nada (medido
    2026-12-26 noite). windowmap traz a janela e a pilula de
    minimizada some sozinha ao ver a janela de volta. As
    janelas do processo sao achadas pelo _NET_WM_PID que o
    macbook.marcar_pid_x poe (janela Tk nao marca sozinha;
    sem a marca, search --pid vinha vazio e passados 20 s o
    clique abria outra copia do app)."""
    if not os.environ.get("DISPLAY"):
        return
    # App do Retro minimizado vira a pilula "<app> (minimizada)"
    # e so ele mesmo se restaura (janela overrideredirect
    # withdrawn mapeada por fora o Tk desmapeia de volta): o
    # pedido vai como propriedade _RETRO_RESTAURAR na pilula,
    # que o vigia dela confere a cada 500 ms.
    try:
        r = subprocess.run(
            ["xdotool", "search", "--pid", str(pid)],
            capture_output=True, text=True, timeout=3)
        wids = [w for w in r.stdout.split() if w.isdigit()]
    except (OSError, subprocess.TimeoutExpired):
        wids = []
    pilulas = []
    for wid in wids:
        try:
            nome = subprocess.run(
                ["xdotool", "getwindowname", wid],
                capture_output=True, text=True,
                timeout=3).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            nome = ""
        if nome.lower().endswith("(minimizada)"):
            pilulas.append(int(wid))
    if pilulas:
        try:
            import ctypes
            x11 = ctypes.CDLL("libX11.so.6")
            x11.XOpenDisplay.restype = ctypes.c_void_p
            disp = x11.XOpenDisplay(None)
            if disp:
                atomo = x11.XInternAtom(
                    ctypes.c_void_p(disp),
                    b"_RETRO_RESTAURAR", False)
                valor = (ctypes.c_ulong * 1)(1)
                for wid in pilulas:
                    x11.XChangeProperty(
                        ctypes.c_void_p(disp),
                        ctypes.c_ulong(wid),
                        ctypes.c_ulong(atomo),
                        ctypes.c_ulong(6), 32, 0, valor, 1)
                x11.XFlush(ctypes.c_void_p(disp))
                x11.XCloseDisplay(ctypes.c_void_p(disp))
        except Exception:
            pass
    try:
        subprocess.run(
            ["xdotool", "search", "--pid", str(pid),
             "windowmap", "windowraise", "windowactivate"],
            capture_output=True, timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        pass


def _acordar_familia(base, pid, info):
    """WILLNEED + SIGCONT na familia + janela pra frente."""
    familia = info.get("familia") or [pid]
    nasc_familia = info.get("familia_nascimentos") or {}
    helper_bin = os.path.join(base, "comprimir-helper")
    helper_py = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "comprimir_helper.py")
    for filho in familia:
        esperado = nasc_familia.get(str(filho))
        if esperado is not None:
            atual = _nascimento(filho)
            if atual is None or abs(atual - esperado) > 0.01:
                continue
        if os.path.isfile(helper_bin) and os.access(
                helper_bin, os.X_OK):
            try:
                subprocess.run(
                    [helper_bin, helper_py, str(filho),
                     "willneed"], capture_output=True,
                    timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                pass    # pagina volta ao tocar, sem travar
        try:
            os.kill(filho, signal.SIGCONT)
        except OSError:
            pass
    # Traz a janela pra frente (minimizada nao reaparece
    # sozinha). Sem xdotool/display, acordar ja vale:
    # o app volta do ponto onde estava.
    _trazer_pra_frente(pid)


def _registro_comprimidos():
    base = os.path.join(os.path.expanduser("~"), ".local",
                        "share", "computador-retro")
    try:
        with open(os.path.join(base, "comprimidos.json"),
                  encoding="utf-8") as f:
            registro = json.load(f)
    except (OSError, ValueError):
        return base, {}
    return base, registro if isinstance(registro, dict) else {}


def acordar_exe_comprimido(caminho, args):
    """.exe comprimido pelo guardiao acorda no clique.

    O guardiao comprime .exe parado sem fechar; clicar no
    mesmo arquivo pelo abrir-exe abria uma SEGUNDA copia pelo
    Wine, com o original congelado segurando o estado. Aqui:
    mesmo arquivo (caminho Unix, ou Windows C:\\ dentro do
    prefixo, ou Z:\\ fora dele -- os mapeamentos padrao do
    Wine), mesmos argumentos, nascimento conferido -> acorda
    e o abrir-exe nao lanca Wine nenhum. Nome igual em outra
    pasta nao acorda (mapeamento desconhecido abre novo, que
    e o comportamento seguro). Desliga igual:
    COMPUTADOR_RETRO_SEM_ACORDAR=1."""
    if os.environ.get("COMPUTADOR_RETRO_SEM_ACORDAR") == "1":
        return False
    base, registro = _registro_comprimidos()
    if not registro:
        return False
    caminho = os.path.abspath(caminho)
    nome = os.path.basename(caminho).lower()
    prefixo = os.path.abspath(os.environ.get(
        "WINEPREFIX",
        os.path.join(os.path.expanduser("~"),
                     ".wine-computador-retro")))
    drive_c = os.path.join(prefixo, "drive_c")
    win = {"z:" + caminho.replace("/", "\\").lower()}
    if caminho == drive_c or caminho.startswith(drive_c + os.sep):
        rel = os.path.relpath(caminho, drive_c)
        win.add("c:\\" + rel.replace("/", "\\").lower())
    for pid_txt, info in registro.items():
        if not isinstance(info, dict) or \
                not info.get("congelado", True):
            continue
        try:
            pid = int(pid_txt)
        except ValueError:
            continue
        nascimento = _nascimento(pid)
        if nascimento is None or abs(
                nascimento - info.get("nascimento", -1)) > 0.01:
            continue
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmd = [p.decode("utf-8", "replace")
                       for p in f.read().split(b"\0") if p]
        except OSError:
            continue
        for i, token in enumerate(cmd):
            limpo = token.strip("\"'")
            if limpo.replace("\\", "/").rsplit("/", 1)[-1].lower() \
                    != nome:
                continue
            mesmo = (
                os.path.abspath(limpo) == caminho
                or limpo.replace("/", "\\").lower() in win)
            if not mesmo:
                continue
            if cmd[i + 1:] != list(args):
                continue
            _acordar_familia(base, pid, info)
            return True
    return False


_NAVEGADOR_CHROMIUM = {"chrome", "chromium", "chromium-browser",
                       "google-chrome", "brave", "vivaldi",
                       "opera"}


def _comprimidos_vivos():
    """(pid, info, cmdline) de cada comprimido congelado que
    ainda e ele mesmo (nascimento conferido)."""
    base, registro = _registro_comprimidos()
    for pid_txt, info in registro.items():
        if not isinstance(info, dict) or \
                not info.get("congelado", True):
            continue    # quem espera nao congela
        try:
            pid = int(pid_txt)
        except ValueError:
            continue
        nascimento = _nascimento(pid)
        if nascimento is None or abs(
                nascimento - info.get("nascimento", -1)) > 0.01:
            continue    # morreu ou pid reaproveitado
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmd = [p.decode("utf-8", "replace")
                       for p in f.read().split(b"\0") if p]
        except OSError:
            continue
        if cmd:
            yield base, pid, info, cmd


def _principal(cmd):
    """Processo principal, nao aba/infra do navegador."""
    return not any(t.startswith("--type=") or
                   t.startswith("-contentproc") for t in cmd)


def acordar_perfil(diretorio, url):
    """Webapp (Spotify/YouTube/Gmail/Canva...) comprimido.

    Esses apps abrem pelo abrir-webapp/abrir-canva, fora do
    caminho dos apps Python: clicar no Spotify comprimido
    lancava um Chromium novo com o mesmo perfil, que
    encaminha o clique pra instancia congelada -- a janela
    nunca aparecia e o estado ficava preso (medido: contador
    parado, copia lancada). Aqui: perfil igual e mesma URL =
    acorda e nao lanca (0); perfil igual, URL outra (atalho)
    = acorda e lanca mesmo assim, pra URL nova chegar na
    instancia acordada (2); nada = lanca normal (1)."""
    if os.environ.get("COMPUTADOR_RETRO_SEM_ACORDAR") == "1":
        return 1
    token_perfil = "--user-data-dir=" + os.path.abspath(diretorio)
    for base, pid, info, cmd in _comprimidos_vivos():
        nome = os.path.basename(cmd[0].strip("\"'")).lower()
        if nome not in _NAVEGADOR_CHROMIUM or not _principal(cmd):
            continue
        if token_perfil not in cmd:
            continue
        _acordar_familia(base, pid, info)
        return 0 if "--app=" + url in cmd else 2
    return 1


def acordar_programa(nomes, tokens=()):
    """Firefox/emulador comprimido acorda no clique.

    Mesmo furo do webapp: Firefox encaminha pra instancia
    remota congelada e a janela nao aparece; RetroArch abria
    segunda copia do mesmo jogo (RAM dobrada no PC de 2 GB).
    Casa o nome do programa (argv0) e todos os tokens pedidos
    (o arquivo do jogo, por exemplo); entre varios, acorda o
    comprimido mais recente. 0 = acordou, 1 = lanca normal.
    Quem chama decide: com URL/arquivo novo, acordar e lancar
    mesmo assim encaminha o pedido pra instancia acordada."""
    if os.environ.get("COMPUTADOR_RETRO_SEM_ACORDAR") == "1":
        return 1
    nomes = {n.lower() for n in nomes}
    tokens = [os.path.abspath(t) if os.path.sep in t else t
              for t in tokens]
    melhor = None
    for base, pid, info, cmd in _comprimidos_vivos():
        nome = os.path.basename(cmd[0].strip("\"'")).lower()
        if nome not in nomes or not _principal(cmd):
            continue
        cmd_abs = [os.path.abspath(t) if os.path.sep in t else t
                   for t in cmd]
        if not all(t in cmd or t in cmd_abs for t in tokens):
            continue
        if melhor is None or info.get("quando", 0) > \
                melhor[2].get("quando", 0):
            melhor = (base, pid, info)
    if melhor is None:
        return 1
    _acordar_familia(*melhor)
    return 0


def _ja_aberto(fonte, args):
    """App ja aberto nao abre em dobro: traz pra frente.

    Clicar de novo no icone da Dock (ou Biblioteca/Spotlight/
    Tela de Inicio, todos passam por aqui) abria uma SEGUNDA
    copia do mesmo app — medido 2026-12-26: clique duplo
    rapido = 2 Notas, terceiro clique = 3, RAM multiplicada
    no Core 2 Duo de 4 GB com HD lento, onde o clique
    impaciente enquanto a janela nao aparece e o normal.
    Igual ao Mac: se o mesmo arquivo com os mesmos argumentos
    ja esta aberto, o clique so traz a janela pra frente
    (e acorda com SIGCONT se estiver congelado fora do
    registro do guardiao). Trava em
    ~/.config/computador-retro/abertos/<hash>.pid gravada
    ANTES de executar, pra corrida do clique duplo rapido
    (a primeira janela ainda nem apareceu) tambem cair aqui;
    pid reusado nao segura ninguem (cmdline conferido) e
    processo vivo sem janela ha mais de 20 s (travado/morto
    por dentro) nao bloqueia reabrir. Excecoes, que tem que
    rodar de novo a cada clique: Spotlight (alternancia de
    fechar), executar atalho, rodar app Muft e Terminal
    (varias janelas de proposito). Desliga com
    COMPUTADOR_RETRO_SEM_INSTANCIA_UNICA=1.
    Retorna o caminho da trava se este processo e o dono
    (limpar ao sair), ou None se ja estava aberto."""
    nome = os.path.basename(fonte)
    if os.environ.get("COMPUTADOR_RETRO_SEM_INSTANCIA_UNICA") == "1":
        return ""
    if nome == "terminal.py":
        return ""
    if nome == "apps_v9.py" and list(args)[:1] == ["spotlight"]:
        return ""
    if nome == "atalhos_usuario.py" and \
            list(args)[:1] == ["executar"]:
        return ""
    if nome == "muft_playground.py" and list(args)[:1] == ["rodar"]:
        return ""
    chave = hashlib.sha1(
        (fonte + "\0" + "\0".join(args)).encode("utf-8")
    ).hexdigest()[:16]
    pasta = os.path.join(os.path.expanduser("~"), ".config",
                         "computador-retro", "abertos")
    trava = os.path.join(pasta, chave + ".pid")
    try:
        with open(trava, encoding="utf-8") as f:
            pid = int(f.read().strip())
    except Exception:
        pid = None
    if pid and pid != os.getpid():
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmd = [p.decode("utf-8", "replace")
                       for p in f.read().split(b"\0") if p]
        except OSError:
            cmd = []
        # o processo aberto e `abrir_app.py fonte args...`
        if fonte in cmd and \
                cmd[cmd.index(fonte) + 1:] == list(args):
            idade = None
            try:
                idade = time.time() - os.path.getmtime(trava)
            except OSError:
                pass
            janela = False
            if os.environ.get("DISPLAY"):
                try:
                    r = subprocess.run(
                        ["xdotool", "search", "--pid", str(pid)],
                        capture_output=True, text=True, timeout=3)
                    janela = bool(r.stdout.strip())
                except (OSError, subprocess.TimeoutExpired):
                    janela = False
            if janela or (idade is not None and idade < 20):
                try:
                    os.kill(pid, signal.SIGCONT)
                except OSError:
                    pass
                if janela:
                    _trazer_pra_frente(pid)
                return None    # ja estava aberto: nao abre copia
    try:
        os.makedirs(pasta, exist_ok=True)
        tmp = trava + f".tmp{os.getpid()}"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
        os.replace(tmp, trava)
    except Exception:
        return ""
    return trava


def _limpar_trava(trava):
    if not trava:
        return
    try:
        with open(trava, encoding="utf-8") as f:
            if int(f.read().strip()) == os.getpid():
                os.remove(trava)
    except Exception:
        pass


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    if sys.argv[1] == "--precompilar":
        if len(sys.argv) > 2:
            arquivos = [os.path.abspath(a) for a in sys.argv[2:]]
        else:
            aqui = os.path.dirname(os.path.abspath(__file__))
            arquivos = sorted(
                os.path.join(aqui, n) for n in os.listdir(aqui)
                if n.endswith(".py") and n != "abrir_app.py"
                and ".bak" not in n)
        precompilar(arquivos)
        return 0
    if sys.argv[1] == "--acordar-exe":
        # Chamado pelo abrir-exe: 0 = acordou o comprimido,
        # nao lanca Wine; 1 = abre normal.
        if len(sys.argv) < 3:
            return 1
        return 0 if acordar_exe_comprimido(
            sys.argv[2], sys.argv[3:]) else 1
    if sys.argv[1] == "--acordar-perfil":
        # Chamado pelo abrir-webapp/abrir-canva: 0 = acordou o
        # mesmo app, nao lanca; 2 = acordou, lanca pra URL nova
        # chegar; 1 = abre normal.
        if len(sys.argv) < 4:
            return 1
        return acordar_perfil(sys.argv[2], sys.argv[3])
    if sys.argv[1] == "--acordar-programa":
        # Chamado pelo abrir-firefox/abrir-jogo:
        # --acordar-programa nome1,nome2 [token...]
        if len(sys.argv) < 3:
            return 1
        return acordar_programa(sys.argv[2].split(","),
                                sys.argv[3:])
    fonte = os.path.abspath(sys.argv[1])
    if acordar_comprimido(fonte, sys.argv[2:]):
        return 0    # ja estava aberto, comprimido: acordou
    trava = _ja_aberto(fonte, sys.argv[2:])
    if trava is None:
        return 0    # ja estava aberto: janela veio pra frente
    codigo = codigo_de(fonte)
    # Igual a rodar `python3 fonte.py ...`: argv[0] é a fonte e
    # a pasta dela é a primeira do sys.path (imports entre apps).
    sys.argv = [fonte] + sys.argv[2:]
    pasta = os.path.dirname(fonte)
    if sys.path and os.path.abspath(sys.path[0]) == os.path.dirname(
            os.path.abspath(__file__)):
        sys.path[0] = pasta
    elif pasta not in sys.path:
        sys.path.insert(0, pasta)
    # Blindagem ImageTk (2026-12-26): sem o pacote
    # python3-pil.imagetk o app quebrava ao abrir; o macbook
    # registra o PhotoImage de reserva pro processo inteiro
    try:
        import macbook as _macbook
        _macbook.garantir_imagetk()
    except Exception:
        pass
    globais = {"__name__": "__main__", "__file__": fonte,
               "__package__": None, "__loader__": None,
               "__spec__": None, "__cached__": caminho_cache(fonte)}
    try:
        exec(codigo, globais)
    finally:
        _limpar_trava(trava)
    return 0


if __name__ == "__main__":
    sys.exit(main())
