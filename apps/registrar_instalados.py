#!/usr/bin/env python3
"""App instalado (.exe/.apk) vira app reconhecido na hora.

Relato do Gustavo 2026-12-26 19:43: "assim que instalar um exe ou
apk deve ser reconhecido". Depois que um instalador .exe termina
(ou durante, pelo vigia) e depois que um .apk instala no
Waydroid, este registrador gera um .desktop em
~/.local/share/applications/ com nome e ícone extraídos do
próprio app. Biblioteca, Spotlight e Tela de Início já leem os
.desktop do sistema, e dá pra fixar na Dock igual app nativo --
sem caçar arquivo em pasta.

Uso:
  registrar_instalados.py exe           varre o prefixo Wine
  registrar_instalados.py apk [pacote]  varre o Waydroid
  registrar_instalados.py vigiar-exe    varre por 10 min (instalador)
"""
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import zipfile

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPS_DIR = os.path.join(HOME, ".local/share/applications")
ICONES_DIR = os.path.join(HOME, ".local/share/icons/retro-instalados")
PREFIXO = os.environ.get(
    "WINEPREFIX", os.path.join(HOME, ".wine-computador-retro"))

# Executáveis internos do Windows/Wine que nunca são "app instalado"
IGNORAR_EXE = {
    "unins000.exe", "uninstall.exe", "setup.exe", "install.exe",
    "installer.exe", "vcredist_x64.exe", "vcredist_x86.exe",
    "dxsetup.exe", "wineboot.exe", "explorer.exe", "iexplore.exe",
    "notepad.exe", "regedit.exe", "winemenubuilder.exe",
    "conhost.exe", "rundll32.exe", "msiexec.exe", "winhlp32.exe",
    "hh.exe", "wordpad.exe", "cmd.exe", "control.exe",
}


def slug(nome):
    nome = unicodedata.normalize("NFKD", nome)
    nome = "".join(c for c in nome if not unicodedata.combining(c))
    nome = re.sub(r"[^A-Za-z0-9]+", "-", nome).strip("-").lower()
    return nome or "app"


def nome_bonito(bruto):
    nome = re.sub(r"[_-]+", " ", bruto).strip()
    nome = re.sub(r"\s+", " ", nome)
    return nome[:60] or "App"


def extrair_icone_exe(exe, destino):
    """Ícone do próprio .exe via wrestool/icotool (icoutils), se
    existirem; senão ícone genérico. Nunca inventa arte."""
    if shutil.which("wrestool") and shutil.which("icotool"):
        try:
            tmp = destino + ".ico"
            subprocess.run(["wrestool", "-x", "-t", "14", "-o", tmp, exe],
                           capture_output=True, timeout=20)
            if os.path.isfile(tmp) and os.path.getsize(tmp) > 0:
                subprocess.run(["icotool", "-x", "-o",
                                os.path.dirname(destino), tmp],
                               capture_output=True, timeout=20)
                candidatos = sorted(
                    (os.path.join(os.path.dirname(destino), f)
                     for f in os.listdir(os.path.dirname(destino))
                     if f.endswith(".png")),
                    key=lambda f: os.path.getsize(f), reverse=True)
                if candidatos:
                    shutil.copyfile(candidatos[0], destino)
                    return destino
        except Exception:
            pass
    return "application-x-executable"


def extrair_icone_apk(apk, destino):
    """Ícone de dentro do .apk (mipmap/drawable png maior)."""
    try:
        with zipfile.ZipFile(apk) as z:
            candidatos = [n for n in z.namelist()
                          if n.lower().endswith(".png")
                          and ("mipmap" in n or "ic_launcher" in n
                               or "icon" in n.lower())]
            if candidatos:
                maior = max(candidatos,
                            key=lambda n: z.getinfo(n).file_size)
                with z.open(maior) as origem, open(destino, "wb") as saida:
                    shutil.copyfileobj(origem, saida)
                if os.path.getsize(destino) > 0:
                    return destino
    except Exception:
        pass
    return "application-vnd.android.package-archive"


def nome_do_apk(apk):
    """Rótulo do app via aapt/aapt2 se existir; senão o arquivo."""
    for ferramenta in ("aapt2", "aapt"):
        if shutil.which(ferramenta):
            try:
                r = subprocess.run(
                    [ferramenta, "dump", "badging", apk],
                    capture_output=True, text=True, timeout=20)
                m = re.search(r"application-label:'([^']+)'", r.stdout)
                if m:
                    return m.group(1)
            except Exception:
                pass
    return nome_bonito(os.path.splitext(os.path.basename(apk))[0])


def gravar_desktop(tipo, nome, exec_cmd, icone, comentario):
    os.makedirs(APPS_DIR, exist_ok=True)
    arquivo = os.path.join(
        APPS_DIR, "retro-%s-%s.desktop" % (tipo, slug(nome)))
    conteudo = (
        "[Desktop Entry]\nType=Application\nName=%s\nComment=%s\n"
        "Exec=%s\nIcon=%s\nTerminal=false\n"
        "Categories=Utility;\nX-ComputadorRetro-Instalado=%s\n"
        % (nome, comentario, exec_cmd, icone, tipo))
    antigo = ""
    if os.path.isfile(arquivo):
        antigo = open(arquivo, encoding="utf-8").read()
    if antigo != conteudo:
        with open(arquivo, "w", encoding="utf-8") as f:
            f.write(conteudo)
        os.chmod(arquivo, 0o755)
        print("reconhecido: %s (%s)" % (nome, arquivo))
        return arquivo
    return None


def atualizar_indice():
    for cmd in (["update-desktop-database", APPS_DIR],):
        if shutil.which(cmd[0]):
            subprocess.run(cmd, capture_output=True, timeout=30)


def registrar_exe():
    """Varre Program Files do prefixo Wine e registra cada app."""
    drive_c = os.path.join(PREFIXO, "drive_c")
    registrados = []
    if not os.path.isdir(drive_c):
        return registrados
    os.makedirs(ICONES_DIR, exist_ok=True)
    vistos = set()
    for base in ("Program Files", "Program Files (x86)"):
        raiz = os.path.join(drive_c, base)
        if not os.path.isdir(raiz):
            continue
        for pasta_app in sorted(os.listdir(raiz)):
            caminho_pasta = os.path.join(raiz, pasta_app)
            if not os.path.isdir(caminho_pasta):
                continue
            exes = []
            for atual, _dirs, arquivos in os.walk(caminho_pasta):
                if atual[len(caminho_pasta):].count(os.sep) > 2:
                    continue
                for arq in arquivos:
                    if arq.lower().endswith(".exe") \
                            and arq.lower() not in IGNORAR_EXE:
                        exes.append(os.path.join(atual, arq))
            if not exes:
                continue
            # o executável principal: maior arquivo, nome parecido
            # com a pasta ganha
            def nota(exe):
                nome = os.path.splitext(os.path.basename(exe))[0].lower()
                return (slug(nome) == slug(pasta_app),
                        os.path.getsize(exe))
            exe = max(exes, key=nota)
            nome = nome_bonito(pasta_app)
            if slug(nome) in vistos:
                continue
            vistos.add(slug(nome))
            icone = extrair_icone_exe(
                exe, os.path.join(ICONES_DIR, slug(nome) + ".png"))
            abrir = os.path.join(PROJ, "abrir-exe")
            gravado = gravar_desktop(
                "exe", nome,
                '"%s" "%s"' % (abrir, exe), icone,
                "Programa do Windows instalado (Wine)")
            if gravado:
                registrados.append(nome)
    if registrados:
        atualizar_indice()
    return registrados


def registrar_apk(pacote=None, apk=None):
    """Registra apps do Waydroid (ou um .apk recém-instalado)."""
    registrados = []
    os.makedirs(ICONES_DIR, exist_ok=True)
    abrir = os.path.join(PROJ, "abrir-apk")
    if apk and os.path.isfile(apk):
        nome = nome_do_apk(apk)
        icone = extrair_icone_apk(
            apk, os.path.join(ICONES_DIR, slug(nome) + ".png"))
        alvo = pacote or apk
        gravado = gravar_desktop(
            "apk", nome, '"%s" "%s"' % (abrir, alvo), icone,
            "App Android instalado (Waydroid)")
        if gravado:
            registrados.append(nome)
            atualizar_indice()
        return registrados
    if not shutil.which("waydroid"):
        return registrados
    try:
        r = subprocess.run(["waydroid", "app", "list"],
                           capture_output=True, text=True, timeout=30)
    except Exception:
        return registrados
    nome_atual = None
    for linha in r.stdout.splitlines():
        linha = linha.strip()
        if linha.startswith("Name:"):
            nome_atual = linha.split(":", 1)[1].strip()
        elif linha.startswith("packageName:"):
            pacote = linha.split(":", 1)[1].strip()
            if pacote.startswith("com.android.") \
                    or pacote.startswith("org.lineageos."):
                continue
            nome = nome_bonito(nome_atual or pacote.rsplit(".", 1)[-1])
            gravado = gravar_desktop(
                "apk", nome, '"%s" "%s"' % (abrir, pacote),
                "application-vnd.android.package-archive",
                "App Android instalado (Waydroid)")
            if gravado:
                registrados.append(nome)
    if registrados:
        atualizar_indice()
    return registrados


def vigiar_exe(segundos=600):
    """Durante um instalador .exe: registra assim que o app nasce."""
    fim = time.time() + segundos
    while time.time() < fim:
        registrar_exe()
        time.sleep(10)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "exe"
    if modo == "exe":
        registrar_exe()
    elif modo == "vigiar-exe":
        vigiar_exe()
    elif modo == "apk":
        pacote = sys.argv[2] if len(sys.argv) > 2 else None
        apk = sys.argv[3] if len(sys.argv) > 3 else None
        registrar_apk(pacote, apk)
    else:
        print("Uso: registrar_instalados.py exe|vigiar-exe|apk [pacote] [arquivo.apk]",
              file=sys.stderr)
        sys.exit(2)
