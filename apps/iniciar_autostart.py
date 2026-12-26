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
    if delay:
        time.sleep(delay)
    os.makedirs(LOG_DIR, exist_ok=True)
    log_path = os.path.join(LOG_DIR, f"autostart-{nome}.log")
    with open(log_path, "a", encoding="utf-8") as log:
        log.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} "
                  f"{nome} (delay {delay:g}s) ===\n")
        log.flush()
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
