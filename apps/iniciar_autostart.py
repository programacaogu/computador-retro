#!/usr/bin/env python3
"""Iniciador escalonado dos autostarts do Computador Retrô.

Correção 2026-12-26 (PC real do Gustavo, Core 2 Duo/Mint): antes
~14 autostarts subiam ao mesmo tempo no login, sem delay e sem
log — erro de processo que morria se perdia e a Configuração
Inicial brigava com o Configurar Muse (duas janelas azuis
presas, Dock escondida). Agora cada autostart passa por aqui:

  iniciar_autostart.py <delay-segundos> <nome> -- <comando...>
  iniciar_autostart.py <delay> configurar-muse   (sem comando:
      espera a Configuração Inicial concluir/fechar primeiro)

Saída (stdout+stderr) vai pra
~/.local/share/computador-retro/autostart-<nome>.log

Entrada numa tela só (2026-12-26 16:07, relato do Gustavo:
"carrega uma tela, depois apaga essa tela e aparece de novo
uma coisa completamente diferente"): antes a barra nascia
aos 1 s, a Ilha aos 2 s e a Dock aos 3 s sobre o desktop do
Mint, e a Tela de Início (aurora + ícones) só chegava aos
4 s cobrindo tudo — cada superfície num tempo, fundo
trocando no meio. Agora quem manda na ordem é este arquivo
(vale mesmo se o aplicar-visual/atualizar reescrever os
delays dos .desktop):

- tela-inicial e painel-escondido sobem JÁ (delay ignorado):
  a aurora é a cortina que cobre o Mint, o painel some cedo;
- barra-menus/ilha/dock esperam o sinal "aurora pintada"
  (a Tela de Início escreve entrada-aurora-pronta depois do
  primeiro desenho) e só então sobem, com 0/0,35/0,7 s de
  respiro entre elas pro HD lento não tomar 3 imports de
  Python no mesmo instante — aparecem juntas, sobre a
  aurora, nunca sobre o desktop do Mint;
- o resto (guardião, bloqueio, ponte, áreas, atualização)
  continua escalonado como estava: é invisível e o HD
  morrendo não aguenta 14 autostarts de uma vez.
"""
import json
import os
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(HOME, ".config", "computador-retro")
LOG_DIR = os.path.join(HOME, ".local", "share", "computador-retro")

# Sinais da entrada (epoch dentro do arquivo). A Tela de
# Início apaga o "pronta" ao nascer e reescreve quando a
# aurora já está pintada na tela.
ENTRADA_INICIADA = os.path.join(CONF, "entrada-iniciada")
AURORA_PRONTA = os.path.join(CONF, "entrada-aurora-pronta")

# Superfícies visíveis da entrada: sobem já / esperam a aurora.
SEM_ESPERA = {"tela-inicial", "painel-escondido"}
ESPERA_AURORA = {"barra-menus": 0.0, "ilha": 0.35, "dock": 0.7}


def _epoch_arquivo(caminho):
    try:
        with open(caminho, encoding="utf-8") as f:
            return float(f.read().strip())
    except Exception:
        return None


def _gravar_epoch(caminho):
    try:
        os.makedirs(CONF, exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(f"{time.time():.3f}\n")
    except Exception:
        pass


def _tela_inicial_rodando():
    try:
        r = subprocess.run(["pgrep", "-f", "tela_inicial.py"],
                           capture_output=True, timeout=5)
        return r.returncode == 0
    except Exception:
        return False


def esperar_aurora(log, respiro):
    """Barra/Ilha/Dock só nascem sobre a aurora já pintada.

    Teto de 20 s: se a Tela de Início quebrar, as superfícies
    sobem mesmo assim (registrado no log) em vez de o login
    ficar sem barra/Dock. Relançamento no meio da sessão
    (abrir-computador-retro.sh): aurora antiga + Tela de
    Início rodando = libera sem esperar.
    """
    t0 = time.time()
    limite = t0 + 20
    while time.time() < limite:
        pronta = _epoch_arquivo(AURORA_PRONTA)
        iniciada = _epoch_arquivo(ENTRADA_INICIADA)
        if pronta is not None and pronta >= t0 - 3:
            break                    # pintou neste login
        if iniciada is not None and iniciada >= t0 - 10:
            if pronta is not None and pronta >= iniciada:
                break                # pintou depois de iniciar
        elif time.time() - t0 > 3 and pronta is not None \
                and _tela_inicial_rodando():
            break                    # meio da sessão, já está lá
        time.sleep(0.1)
    else:
        log.write("aurora não sinalizou em 20s; subindo mesmo "
                  "assim (veja autostart-tela-inicial.log)\n")
        log.flush()
    if respiro:
        time.sleep(respiro)


def _setup_pendente():
    """True se a Configuração Inicial ainda vai abrir/está aberta."""
    try:
        with open(os.path.join(CONF, "config.json"),
                  encoding="utf-8") as f:
            cfg = json.load(f)
        if cfg.get("configurado") or \
                cfg.get("configuracao_inicial_concluida"):
            return False
    except Exception:
        pass
    if os.path.isfile(os.path.join(CONF,
                                   "configuracao-inicial.pendente")):
        return True
    # sem config.json ainda = instalação nova, setup vai abrir
    return not os.path.isfile(os.path.join(CONF, "config.json"))


def _setup_rodando():
    try:
        r = subprocess.run(
            ["pgrep", "-f", "configuracao_inicial.py"],
            capture_output=True, timeout=5)
        return r.returncode == 0
    except Exception:
        return False


def esperar_setup(log):
    """Configurar Muse só depois da Configuração Inicial.

    Espera até ela concluir (configurado no config.json) ou ser
    fechada pelo Gustavo (processo some). Teto de 30 min pra não
    ficar um processo zumbi pra sempre se algo travar.
    """
    limite = time.time() + 30 * 60
    # dá tempo do setup subir antes de concluir que não vem
    time.sleep(5)
    while time.time() < limite:
        if not _setup_pendente() and not _setup_rodando():
            return
        if _setup_pendente() and not _setup_rodando():
            # setup foi fechado sem concluir (Esc/X): libera o
            # Muse mesmo assim, ele volta no próximo login
            time.sleep(3)
            if not _setup_rodando():
                log.write("setup fechado sem concluir; "
                          "liberando Configurar Muse\n")
                log.flush()
                return
        time.sleep(2)
    log.write("teto de espera do setup; liberando mesmo assim\n")
    log.flush()


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        return 2
    try:
        delay = max(0.0, float(args[0]))
    except ValueError:
        delay = 0.0
    nome = "".join(c if c.isalnum() or c in "-_" else "-"
                   for c in args[1]) or "autostart"
    resto = args[2:]
    if resto and resto[0] == "--":
        resto = resto[1:]
    # Entrada numa tela só: o delay do .desktop não manda nas
    # superfícies visíveis (ver docstring). A cortina de
    # aurora e o esconder-painel vão já; barra/Ilha/Dock
    # esperam a aurora pintada, não um relógio.
    if nome in SEM_ESPERA or nome in ESPERA_AURORA:
        delay = 0.0
    if nome == "tela-inicial":
        _gravar_epoch(ENTRADA_INICIADA)
        try:
            os.remove(AURORA_PRONTA)
        except OSError:
            pass
    if delay:
        time.sleep(delay)
    os.makedirs(LOG_DIR, exist_ok=True)
    log_path = os.path.join(LOG_DIR, f"autostart-{nome}.log")
    with open(log_path, "a", encoding="utf-8") as log:
        log.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} "
                  f"{nome} (delay {delay:g}s) ===\n")
        log.flush()
        if nome in ESPERA_AURORA:
            esperar_aurora(log, ESPERA_AURORA[nome])
        if nome == "configurar-muse":
            if os.path.isfile(os.path.join(CONF, "muse.json")):
                log.write("muse.json já existe; nada a fazer\n")
                return 0
            esperar_setup(log)
            resto = [sys.executable,
                     os.path.join(PROJ, "apps", "abrir_app.py"),
                     os.path.join(PROJ, "apps", "apps_v9.py"),
                     "configurar-muse"]
        if not resto:
            log.write("sem comando; nada a fazer\n")
            return 0
        log.write("comando: " + " ".join(resto) + "\n")
        log.flush()
        try:
            # exec: o processo vira o app, log continua valendo
            os.dup2(log.fileno(), 1)
            os.dup2(log.fileno(), 2)
            os.execvp(resto[0], resto)
        except Exception as e:
            log.write(f"ERRO ao iniciar: {e}\n")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
