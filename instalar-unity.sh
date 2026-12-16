#!/usr/bin/env bash
# Instala o Unity Hub oficial pra Linux (AppImage) em ~/.local/unity.
# O Hub tem centenas de MB e o editor varios GB: instala so sob pedido.
set -eu
case "$(uname -m)" in
  x86_64) ;;
  *) echo "O Unity Hub oficial pra Linux e x86_64. No UTM SE do iPad (ARM64)"
     echo "ele nao roda direto; use um PC ou o Unity Learn na web."
     exit 1 ;;
esac
mkdir -p "$HOME/.local/unity"
echo "Baixando o Unity Hub oficial..."
curl -L --fail -o "$HOME/.local/unity/UnityHub.AppImage" \
  "https://public-cdn.cloud.unity3d.com/hub/prod/UnityHubSetup.AppImage"
chmod +x "$HOME/.local/unity/UnityHub.AppImage"
echo "Unity Hub instalado. Abrindo..."
exec "$HOME/.local/unity/UnityHub.AppImage" --no-sandbox
