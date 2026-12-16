#!/bin/bash
# Voz do Skydive: reconhecedor local (Vosk pt, ~52 MB) + voz local
# (Piper pt-BR, ~63 MB) num venv proprio. Nuvem (Groq Whisper /
# Gemini) usa as chaves gratis da fila de IAs, sem instalar nada.
set -e
DADOS="$HOME/.local/share/computador-retro"
mkdir -p "$DADOS"
if [ ! -x "$DADOS/venv-voz/bin/python" ]; then
  python3 -m venv "$DADOS/venv-voz"
fi
"$DADOS/venv-voz/bin/pip" install -q --upgrade vosk piper-tts edge-tts
if [ ! -d "$DADOS/vosk-modelo-pt" ]; then
  curl -L -o /tmp/vosk-pt.zip \
    https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip
  unzip -q -o /tmp/vosk-pt.zip -d "$DADOS"
  mv "$DADOS/vosk-model-small-pt-0.3" "$DADOS/vosk-modelo-pt"
fi
if [ ! -f "$DADOS/voz-piper-pt.onnx" ]; then
  BASE="https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium"
  curl -L -o "$DADOS/voz-piper-pt.onnx" "$BASE/pt_BR-faber-medium.onnx"
  curl -L -o "$DADOS/voz-piper-pt.onnx.json" "$BASE/pt_BR-faber-medium.onnx.json"
fi
echo "Voz pronta: fala no Skydive que ele entende, executa e responde falando."
