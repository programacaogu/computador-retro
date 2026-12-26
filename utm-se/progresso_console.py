#!/usr/bin/env python3
"""Porcentagem GRANDE na tela preta do primeiro boot (antes da tela bonita).

Só biblioteca padrão (o Python3 já vem na imagem do Ubuntu, sem
instalar nada). Lê o mesmo estado JSON da tela gráfica
(apps/tela_instalacao.py) e desenha no console: porcentagem em
números gigantes, barra, etapa em português simples e tempo
decorrido real. É a resposta direta pra agonia de ficar meia hora
olhando "status: running" sem saber quanto falta.

Uso: progresso_console.py [caminho-do-estado]  (padrão /tmp/...)
Sai sozinho quando o estado marca pronto ou erro.
"""
import json, sys, time

ESTADO = sys.argv[1] if len(sys.argv) > 1 else \
    "/tmp/computador-retro-instalacao.json"

# Dígitos gigantes 5x5 com bloco cheio
DIGITOS = {
    "0": [" ███ ", "█   █", "█   █", "█   █", " ███ "],
    "1": ["  █  ", " ██  ", "  █  ", "  █  ", " ███ "],
    "2": [" ███ ", "█   █", "   █ ", "  █  ", "█████"],
    "3": ["████ ", "    █", " ███ ", "    █", "████ "],
    "4": ["█   █", "█   █", "█████", "    █", "    █"],
    "5": ["█████", "█    ", "████ ", "    █", "████ "],
    "6": [" ███ ", "█    ", "████ ", "█   █", " ███ "],
    "7": ["█████", "    █", "   █ ", "  █  ", "  █  "],
    "8": [" ███ ", "█   █", " ███ ", "█   █", " ███ "],
    "9": [" ███ ", "█   █", " ████", "    █", " ███ "],
    "%": ["██   █", "██  █ ", "   █  ", "  █ ██", " █  ██"],
}


def ler():
    try:
        with open(ESTADO, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"porcentagem": 0, "etapa": "Preparando a instalação",
                "detalhe": "", "inicio": time.time()}


def gigante(texto):
    linhas = ["", "", "", "", ""]
    for ch in texto:
        desenho = DIGITOS.get(ch, ["     "] * 5)
        for i in range(5):
            linhas[i] += desenho[i] + "  "
    return linhas


def fmt_decorrido(segundos):
    segundos = max(0, int(segundos))
    h, resto = divmod(segundos, 3600)
    m, s = divmod(resto, 60)
    return f"{h} h {m:02d} min" if h else f"{m} min {s:02d} s"


def main():
    while True:
        e = ler()
        pct = max(0.0, min(100.0, float(e.get("porcentagem", 0))))
        pronto = bool(e.get("pronto")) or pct >= 100
        erro = str(e.get("erro") or "")
        etapa = "Pronto!" if pronto else str(e.get("etapa") or "Instalando")
        detalhe = str(e.get("detalhe") or "")
        inicio = float(e.get("inicio") or time.time())
        barra_largura = 50
        cheio = int(barra_largura * pct / 100)
        barra = "█" * cheio + "░" * (barra_largura - cheio)

        sys.stdout.write("\033[H\033[2J")  # limpa e volta pro topo
        print()
        print("   Computador Retrô — instalando")
        print("   Não desligue o iPad. Dá pra ver quanto falta:")
        print()
        for linha in gigante(f"{pct:.0f}%"):
            print("   " + linha)
        print()
        print(f"   [{barra}]")
        print()
        print(f"   {erro or etapa}")
        if detalhe and not erro:
            print(f"   {detalhe}")
        print(f"   Tempo decorrido: {fmt_decorrido(time.time() - inicio)}")
        sys.stdout.flush()
        if pronto or erro:
            return
        time.sleep(1)


if __name__ == "__main__":
    main()
