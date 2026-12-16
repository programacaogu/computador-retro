#!/usr/bin/env bash
# Muse local: instala o Ollama e baixa um modelo leve (~1 GB).
# Depois disso o agente conversa sem internet. No UTM SE fica lento.
set -eu
if ! command -v ollama >/dev/null 2>&1; then
  echo "Instalando o Ollama..."
  curl -fsSL https://ollama.com/install.sh | sh
fi
MODELO="${1:-llama3.2:1b}"
echo "Baixando o modelo leve $MODELO (pode demorar)..."
ollama pull "$MODELO"
echo "Pronto. Em Configurar Muse, escolha o modo Local."
