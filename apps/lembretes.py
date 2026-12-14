#!/usr/bin/env python3
"""Lembretes do Computador Retro: aplicativo proprio, simples e leve."""
import json, os, tkinter as tk
from tkinter import messagebox

ARQUIVO = os.path.expanduser("~/.config/computador-retro/lembretes.json")

def carregar():
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def salvar(itens):
    os.makedirs(os.path.dirname(ARQUIVO), exist_ok=True)
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)

def main():
    itens = carregar()
    janela = tk.Tk()
    janela.title("Lembretes")
    janela.geometry("420x520")
    entrada = tk.Entry(janela, font=("Noto Sans", 14))
    entrada.pack(fill="x", padx=16, pady=16)
    lista = tk.Listbox(janela, font=("Noto Sans", 13))
    lista.pack(fill="both", expand=True, padx=16)
    for item in itens:
        lista.insert("end", item)
    def adicionar():
        texto = entrada.get().strip()
        if texto:
            itens.append(texto); lista.insert("end", texto); salvar(itens); entrada.delete(0, "end")
    def apagar():
        sel = lista.curselection()
        if sel:
            del itens[sel[0]]; lista.delete(sel[0]); salvar(itens)
    tk.Button(janela, text="Adicionar lembrete", command=adicionar).pack(pady=8)
    tk.Button(janela, text="Apagar selecionado", command=apagar).pack(pady=4)
    janela.mainloop()

if __name__ == "__main__":
    main()
