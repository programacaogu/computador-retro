#!/usr/bin/env python3
"""Enxuga o prefixo do Wine do Computador Retrô.

O wineboot copia todas as DLLs do Wine instalado para dentro do
prefixo (medido: prefixo novo de 688 MB, 625 MB só de system32,
cópias idênticas às de /usr/lib/.../wine). Num iPad/PC fraco isso
é disco e tempo de cópia à toa: aqui cada arquivo do prefixo que
é idêntico (tamanho + conteúdo conferidos) ao do Wine instalado
vira um link simbólico para o original.

Segurança: só linka o que é idêntico byte a byte; arquivo que um
instalador trocou (conteúdo diferente) fica como está. Instalador
que apaga e cria de novo (NSIS/Inno) cria arquivo próprio sem
tocar no sistema. Escrever por cima do link seguiria para o
arquivo do Wine, que numa máquina de usuário é do root — a
escrita falha em vez de estragar.

Uso: enxugar-prefixo-exe.py [prefixo]
Sem argumento usa $WINEPREFIX ou ~/.wine-computador-retro.
Idempotente: rodar de novo só confere o que ainda é cópia.

--preparar [prefixo]: prefixo ainda novo (sem system.reg) já
nasce enxuto — os links são criados ANTES do wineboot, que
então não copia os ~600 MB de DLLs (medido 2026-12-24:
prefixo nasce com 62 MB em vez de 652 MB e some a passada
de enxugar de ~6,6 s na segunda abertura). Prefixo que já
existe não é tocado por este modo.
"""
import filecmp
import os
import platform
import sys

# Onde o Wine guarda as DLLs de verdade, por arquitetura.
# system32 = 64-bit, syswow64 = 32-bit (prefixo wow64).
PARES = [
    ("drive_c/windows/system32",
     ["/usr/lib/x86_64-linux-gnu/wine/x86_64-windows",
      "/usr/lib/wine/x86_64-windows",
      "/usr/lib64/wine/x86_64-windows"]),
    ("drive_c/windows/syswow64",
     ["/usr/lib/i386-linux-gnu/wine/i386-windows",
      "/usr/lib/wine/i386-windows",
      "/usr/lib32/wine/i386-windows"]),
    # ARM64 (UTM SE): Wine ARM guarda em aarch64-windows.
    ("drive_c/windows/system32",
     ["/usr/lib/aarch64-linux-gnu/wine/aarch64-windows",
      "/usr/lib/wine/aarch64-windows"]),
]


def enxugar(prefixo):
    trocados = 0
    bytes_liberados = 0
    achou_wine = False
    for rel, candidatos in PARES:
        base = os.path.join(prefixo, rel)
        dlldir = next((d for d in candidatos if os.path.isdir(d)),
                      None)
        if not os.path.isdir(base) or dlldir is None:
            continue
        achou_wine = True
        for raiz, _dirs, arquivos in os.walk(base):
            sub = os.path.relpath(raiz, base)
            for nome in arquivos:
                caminho = os.path.join(raiz, nome)
                if os.path.islink(caminho):
                    continue
                original = os.path.join(dlldir, sub, nome)
                if not os.path.isfile(original):
                    # drivers/*.sys no prefixo, *.sys solto no Wine
                    original = os.path.join(dlldir, nome)
                if not os.path.isfile(original):
                    continue
                try:
                    if os.path.getsize(original) != \
                            os.path.getsize(caminho):
                        continue
                    if not filecmp.cmp(caminho, original,
                                       shallow=False):
                        continue
                    tamanho = os.path.getsize(caminho)
                    os.remove(caminho)
                    os.symlink(original, caminho)
                except OSError:
                    continue
                trocados += 1
                bytes_liberados += tamanho
    return trocados, bytes_liberados, achou_wine


def preparar(prefixo):
    """Links antes do wineboot, só em prefixo novo. Devolve
    quantos links criou (0 = prefixo já existia ou sem Wine)."""
    if os.path.isfile(os.path.join(prefixo, "system.reg")):
        return 0
    if platform.machine() in ("aarch64", "arm64"):
        pares = [PARES[2]]
    else:
        pares = PARES[:2]
    criados = 0
    for rel, candidatos in pares:
        dlldir = next((d for d in candidatos if os.path.isdir(d)),
                      None)
        if dlldir is None:
            continue
        base = os.path.join(prefixo, rel)
        # system32 já povoado = prefixo em uso, não mexe.
        if os.path.isdir(base) and os.listdir(base):
            continue
        os.makedirs(base, exist_ok=True)
        for nome in os.listdir(dlldir):
            original = os.path.join(dlldir, nome)
            if not os.path.isfile(original):
                continue
            try:
                os.symlink(original, os.path.join(base, nome))
                criados += 1
            except OSError:
                continue
        # drivers/*.sys: o wineboot copia os .sys para cá.
        drivers = os.path.join(base, "drivers")
        os.makedirs(drivers, exist_ok=True)
        for nome in os.listdir(dlldir):
            if not nome.endswith(".sys"):
                continue
            try:
                os.symlink(os.path.join(dlldir, nome),
                           os.path.join(drivers, nome))
                criados += 1
            except OSError:
                continue
    return criados


def main():
    args = [a for a in sys.argv[1:] if a != "--preparar"]
    prefixo = (args[0] if args else
               os.environ.get("WINEPREFIX") or
               os.path.expanduser("~/.wine-computador-retro"))
    if "--preparar" in sys.argv[1:]:
        criados = preparar(prefixo)
        if criados:
            print(f"Prefixo novo preparado: {criados} links, "
                  "o Wine não vai copiar as DLLs.")
        return 0
    if not os.path.isdir(os.path.join(prefixo, "drive_c")):
        print(f"Prefixo não encontrado: {prefixo}")
        return 1
    trocados, liberados, achou_wine = enxugar(prefixo)
    if not achou_wine:
        print("DLLs do Wine instalado não encontradas; "
              "prefixo não enxugado.")
        return 1
    # Marca: o abrir-exe usa para saber que já enxugou e não
    # varrer o prefixo a cada clique.
    try:
        with open(os.path.join(prefixo, ".computador-retro-enxuto"),
                  "w") as f:
            f.write(f"{trocados} links\n")
    except OSError:
        pass
    print(f"Prefixo enxuto: {trocados} cópias viraram link, "
          f"{liberados // (1024 * 1024)} MB liberados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
