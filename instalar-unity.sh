#!/usr/bin/env bash
# Instala o Unity Hub oficial pra Linux pelo repositorio da Unity
# (docs.unity.com/en-us/hub/install-hub-linux). O Hub 4 tem ~50 MB;
# o editor, varios GB: instala so sob pedido, no Wi-Fi.
set -eu
case "$(uname -m)" in
  x86_64) ;;
  aarch64|arm64)
    echo "No UTM SE do iPad (ARM64) a Unity nao suporta o Editor nem a"
    echo "licenca; o Hub ate abre, mas nao cria jogo. Use um PC ou o"
    echo "Unity Learn na web."
    exit 1 ;;
  *) echo "Arquitetura nao suportada pela Unity: $(uname -m)"; exit 1 ;;
esac
if command -v unityhub >/dev/null 2>&1; then
  echo "Unity Hub ja instalado. Abrindo..."
  exec unityhub
fi
echo "Adicionando o repositorio oficial da Unity..."
sudo install -d /etc/apt/keyrings
curl -fsSL https://hub.unity3d.com/linux/keys/public \
  | sudo gpg --dearmor --yes -o /etc/apt/keyrings/unityhub.gpg
sudo tee /etc/apt/sources.list.d/unityhub.sources >/dev/null <<'EOF'
Types: deb
URIs: https://hub.unity3d.com/linux/repos/deb
Suites: stable
Components: main
Signed-By: /etc/apt/keyrings/unityhub.gpg
EOF
sudo apt-get update -y
echo "Instalando o Unity Hub..."
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y unityhub
echo "Unity Hub instalado. Abrindo..."
exec unityhub
