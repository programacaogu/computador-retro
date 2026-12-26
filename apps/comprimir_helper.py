#!/usr/bin/env python3
"""Helper de compressao de app do Computador Retro.

Pedido do Gustavo (2026-12-24): "N e para fechar app,
comprime ele e depois q a ram cair ou abrir de novo
descomprime".

Comprimir um app sem fechar = MADV_PAGEOUT nas paginas
privadas dele (process_madvise): o kernel manda as
paginas anonimas pro swap -- com o zram do
proteger-memoria.sh, elas ficam COMPRIMIDAS na propria
RAM (zstd, ~1/3 do tamanho) e o resto volta pra RAM
livre. O app continua aberto, com estado, janela e
arquivo; so esta congelado (SIGSTOP do guardiao).
Descomprimir = MADV_WILLNEED (kernel traz as paginas de
volta) + SIGCONT: o app volta do ponto onde estava.

Por que um helper separado: process_madvise em OUTRO
processo exige CAP_SYS_PTRACE (sem ela, EPERM -- medido
nesta maquina, ate em filho proprio e dentro de user
namespace). O guardiao roda como usuario comum, entao
o proteger-memoria.sh copia o binario do python3 pra
~/.local/share/computador-retro/comprimir-helper e da
so essa capability pra copia (setcap cap_sys_ptrace+ep,
com sudo uma vez). Este script e o que a copia executa:
ele so aceita PAGEOUT/WILLNEED, so em processo do MESMO
usuario, e so nas faixas rw privadas (anonimas e de
arquivo privado; compartilhada, vdso/vvar e stack ficam
de fora). Nao e um ptrace generico disfarcado.

Uso:
  comprimir-helper comprimir_helper.py PID pageout
  comprimir-helper comprimir_helper.py PID willneed
  python3 comprimir_helper.py --auto-teste
Saida: uma linha JSON {ok, bytes, erro}.
"""
import ctypes, json, os, sys, time

MADV_WILLNEED = 3
MADV_PAGEOUT = 21
# pidfd_open/process_madvise: mesmos numeros em x86_64,
# aarch64 e i386 (tabela generica do kernel).
SYS_PIDFD_OPEN = 434
SYS_PROCESS_MADVISE = 440


class _IOV(ctypes.Structure):
    _fields_ = [("iov_base", ctypes.c_void_p),
                ("iov_len", ctypes.c_size_t)]


_libc = ctypes.CDLL("libc.so.6", use_errno=True)


def _faixas(pid):
    """Faixas rw privadas do processo (o que da pra
    comprimir sem mexer em pagina dos outros)."""
    faixas = []
    with open(f"/proc/{pid}/maps") as f:
        for linha in f:
            partes = linha.split()
            if len(partes) < 2 or not partes[1].startswith("rw"):
                continue
            if partes[1][3] != "p":      # compartilhada: nao
                continue
            nome = partes[5] if len(partes) > 5 else ""
            if nome in ("[vdso]", "[vvar]", "[vsyscall]",
                        "[stack]") or nome.startswith("[stack:"):
                continue
            ini, fim = partes[0].split("-")
            faixas.append((int(ini, 16), int(fim, 16) - int(ini, 16)))
    return faixas


def madvise_processo(pid, advice):
    """(ok, bytes, erro) do process_madvise neste pid."""
    try:
        faixas = _faixas(pid)
    except OSError as e:
        return False, 0, f"maps: {e.strerror or e}"
    if not faixas:
        return False, 0, "sem faixas rw privadas"
    ctypes.set_errno(0)
    pidfd = _libc.syscall(SYS_PIDFD_OPEN, pid, 0)
    if pidfd < 0:
        erro = ctypes.get_errno()
        return False, 0, f"pidfd_open: {os.strerror(erro)}"
    try:
        iovs = (_IOV * len(faixas))(
            *[_IOV(base, tam) for base, tam in faixas])
        ctypes.set_errno(0)
        r = _libc.syscall(SYS_PROCESS_MADVISE, pidfd, iovs,
                          len(faixas), advice, 0)
        if r < 0:
            erro = ctypes.get_errno()
            return False, 0, os.strerror(erro)
        return True, int(r), None
    finally:
        os.close(pidfd)


def _smaps(pid):
    valores = {}
    try:
        with open(f"/proc/{pid}/smaps_rollup") as f:
            for linha in f:
                if ":" in linha:
                    chave, resto = linha.split(":", 1)
                    partes = resto.split()
                    if partes and partes[0].isdigit():
                        valores[chave] = int(partes[0]) / 1024
    except OSError:
        pass
    return valores


def auto_teste(mb=150):
    """Comprime ESTE processo (sem capability nenhuma:
    process_madvise em si mesmo e permitido) e mede:
    quanto de RAM volta, quanto tempo leva pra voltar, e
    se o conteudo sai identico. Dois tipos de pagina:
    anonima (a memoria de um app; sai pro swap/zram --
    nesta maquina de teste swappiness=1 e ela NAO saiu,
    pswpout=0 medido; no PC do Gustavo o
    proteger-memoria.sh poe swappiness=100 + zram, que e
    a condicao pra ela sair comprimida) e de arquivo
    compartilhado (sai sem depender de swap; prova o
    ciclo pageout/willneed e o tempo de volta). Em outro
    processo quem faz e este mesmo codigo rodando na
    copia com cap_sys_ptrace."""
    import hashlib, mmap, tempfile
    dados = bytearray()
    bloco = 0
    while len(dados) < mb * 1048576:
        # Texto repetido com variacao, parecido com a
        # memoria de um app de verdade (nao e zero, que
        # comprimiria a quase nada e mentiria o numero).
        dados += (b"computador-retro documento do usuario "
                  b"bloco %d " % bloco) * 20000
        bloco += 1
    dados = dados[:mb * 1048576]
    for i in range(0, len(dados), 4096):
        dados[i] = dados[i]
    hash_antes = hashlib.sha256(dados).hexdigest()
    antes = _smaps(os.getpid())
    t0 = time.time()
    ok, _bytes, erro = madvise_processo(os.getpid(),
                                        MADV_PAGEOUT)
    t_comprimir = time.time() - t0
    time.sleep(1.0)
    meio = _smaps(os.getpid())
    t0 = time.time()
    ok2, _b, erro2 = madvise_processo(os.getpid(),
                                      MADV_WILLNEED)
    for i in range(0, len(dados), 4096):
        dados[i] = dados[i]
    t_voltar = time.time() - t0
    depois = _smaps(os.getpid())
    resultado = {
        "ok": bool(ok and ok2
                   and hash_antes
                   == hashlib.sha256(dados).hexdigest()),
        "erro": erro or erro2,
        "mb_alocados": mb,
        "anonima_rss_antes_mb": round(antes.get("Rss", 0)),
        "anonima_rss_comprimido_mb": round(meio.get("Rss", 0)),
        "anonima_swap_mb": round(meio.get("SwapPss", 0)),
        "anonima_rss_depois_mb": round(depois.get("Rss", 0)),
        "tempo_comprimir_s": round(t_comprimir, 2),
        "tempo_voltar_s": round(t_voltar, 2),
        "conteudo_identico": hash_antes
        == hashlib.sha256(dados).hexdigest(),
    }
    del dados
    # Pagina de arquivo: mesmo ciclo, sem depender de swap.
    arquivo = tempfile.TemporaryFile()
    arquivo.truncate(mb * 1048576)
    mm = mmap.mmap(arquivo.fileno(), mb * 1048576,
                   mmap.MAP_SHARED,
                   mmap.PROT_READ | mmap.PROT_WRITE)
    bloco = b"computador-retro documento " * 40000
    for i in range(0, mb * 1048576, len(bloco)):
        mm[i:i + len(bloco)] = bloco[:mb * 1048576 - i]
    hash_arq = hashlib.sha256(mm).hexdigest()
    antes = _smaps(os.getpid())
    libc = _libc
    addr = ctypes.addressof(ctypes.c_char.from_buffer(mm))
    t0 = time.time()
    libc.madvise(ctypes.c_void_p(addr), mb * 1048576,
                 MADV_PAGEOUT)
    t_comprimir = time.time() - t0
    time.sleep(1.0)
    meio = _smaps(os.getpid())
    t0 = time.time()
    libc.madvise(ctypes.c_void_p(addr), mb * 1048576,
                 MADV_WILLNEED)
    for i in range(0, mb * 1048576, 4096):
        mm[i] = mm[i]
    t_voltar = time.time() - t0
    depois = _smaps(os.getpid())
    resultado.update({
        "arquivo_rss_antes_mb": round(antes.get("Rss", 0)),
        "arquivo_rss_comprimido_mb": round(meio.get("Rss", 0)),
        "arquivo_rss_depois_mb": round(depois.get("Rss", 0)),
        "arquivo_tempo_comprimir_s": round(t_comprimir, 2),
        "arquivo_tempo_voltar_s": round(t_voltar, 2),
        "arquivo_conteudo_identico": hash_arq
        == hashlib.sha256(mm).hexdigest(),
    })
    return resultado


def main():
    if "--auto-teste" in sys.argv:
        print(json.dumps(auto_teste(), ensure_ascii=False))
        return
    if len(sys.argv) != 3 or sys.argv[2] not in (
            "pageout", "willneed"):
        print(json.dumps({"ok": False, "bytes": 0,
                          "erro": "uso: PID pageout|willneed"}))
        sys.exit(2)
    pid = int(sys.argv[1])
    # So processo do mesmo usuario (root do instalador
    # nao usa isto; o guardiao e o dono dos apps dele).
    try:
        uid_alvo = os.stat(f"/proc/{pid}").st_uid
    except OSError as e:
        print(json.dumps({"ok": False, "bytes": 0,
                          "erro": f"pid: {e.strerror or e}"}))
        sys.exit(1)
    if uid_alvo != os.getuid():
        print(json.dumps({"ok": False, "bytes": 0,
                          "erro": "processo de outro usuario"}))
        sys.exit(1)
    advice = (MADV_PAGEOUT if sys.argv[2] == "pageout"
              else MADV_WILLNEED)
    ok, bytes_, erro = madvise_processo(pid, advice)
    print(json.dumps({"ok": ok, "bytes": bytes_,
                      "erro": erro}, ensure_ascii=False))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
