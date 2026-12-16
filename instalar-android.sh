#!/usr/bin/env bash
# Instala o Waydroid (Android em container, codigo aberto) pelo
# repositorio oficial repo.waydro.id. Precisa de kernel com binder;
# no UTM SE pode nao ter — o script avisa sem fingir.
set -u
if command -v waydroid >/dev/null 2>&1; then
  echo "Waydroid ja instalado."
else
  echo "Adicionando o repositorio oficial do Waydroid..."
  curl -s https://repo.waydro.id | sudo bash || {
    echo "Nao consegui adicionar o repositorio do Waydroid."
    echo "Veja https://docs.waydro.id/usage/install-on-desktops"
    exit 1; }
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y waydroid || {
    echo "Nao consegui instalar o Waydroid neste sistema."
    exit 1; }
fi
echo "Baixando a imagem do Android (leva tempo e precisa de Wi-Fi)..."
sudo waydroid init || {
  echo "O Waydroid instalou, mas a inicializacao falhou."
  echo "No UTM SE o kernel pode nao ter o modulo binder que o Android"
  echo "precisa. Num PC Linux comum costuma funcionar."
  exit 1; }
echo "Android pronto. Clique num .apk ou rode ./abrir-apk app.apk"
waydroid session start >/dev/null 2>&1 &
sleep 3
waydroid show-full-ui >/dev/null 2>&1 &
