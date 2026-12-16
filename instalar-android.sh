#!/usr/bin/env bash
# Instala o Waydroid (Android em container, codigo aberto) pelo
# repositorio oficial repo.waydro.id, ja com Google Play Services +
# Play Store (imagem GAPPS oficial do proprio Waydroid, baixada de
# ota.waydro.id pelo comando waydroid init -s GAPPS).
#
# Uso:
#   instalar-android.sh                    # Waydroid + Play Services
#   instalar-android.sh --play-services    # idem (botao dos Ajustes)
#   instalar-android.sh --sem-google       # imagem VANILLA, sem Google
#   instalar-android.sh --verificar        # so mostra o estado real
#   instalar-android.sh --id-google        # codigo p/ registrar no Google
#   instalar-android.sh --forcar-reinstalar # apaga o Android atual e
#                                          # reinstala com GAPPS
#
# Sendo sincero: precisa de kernel com binder. No UTM SE do iPad pode
# nao ter — o script avisa sem fingir que funcionou.
set -u
MODO="gapps"
FORCAR=0
for arg in "$@"; do
  case "$arg" in
    --play-services|--gapps) MODO="gapps" ;;
    --sem-google|--vanilla) MODO="vanilla" ;;
    --verificar) MODO="verificar" ;;
    --id-google) MODO="id" ;;
    --forcar-reinstalar) FORCAR=1 ;;
  esac
done
REGISTRO="$HOME/.config/computador-retro/android-play-services.json"

estado() {
  echo "Arquitetura: $(uname -m)"
  if command -v waydroid >/dev/null 2>&1; then
    echo "Waydroid: instalado ($(command -v waydroid))"
  else
    echo "Waydroid: ainda nao instalado"
  fi
  if ls /dev/binder* >/dev/null 2>&1; then
    echo "Kernel binder: presente ($(ls /dev/binder* | head -1))"
  else
    echo "Kernel binder: AUSENTE aqui (sem /dev/binder) — o Android"
    echo "nao consegue ligar neste ambiente. Num PC Linux comum e no"
    echo "Codespaces com binder costuma funcionar; no UTM SE do iPad"
    echo "depende do kernel da maquina virtual."
  fi
  if [ -f "$REGISTRO" ]; then
    echo "Google Play Services: registrado como instalado (GAPPS)"
    cat "$REGISTRO"
  else
    echo "Google Play Services: instalador pronto, ainda nao instalado"
  fi
}

if [ "$MODO" = "verificar" ]; then
  estado
  exit 0
fi

if [ "$MODO" = "id" ]; then
  echo "Codigo do aparelho para registrar em"
  echo "https://www.google.com/android/uncertified :"
  echo "(a Play Store precisa ter sido aberta pelo menos uma vez)"
  sudo waydroid shell -- sh -c \
    'ANDROID_RUNTIME_ROOT=/apex/com.android.runtime sqlite3 /data/data/com.google.android.gsf/databases/gservices.db "select * from main where name = \"android_id\";"' \
    || echo "Nao consegui ler o codigo (Android ligado? Play Store aberta?)"
  exit 0
fi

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

if [ "$MODO" = "gapps" ]; then
  TIPO="GAPPS"
  echo "Baixando a imagem do Android COM Google Play Services e Play"
  echo "Store (imagem GAPPS oficial do Waydroid, de ota.waydro.id;"
  echo "leva tempo e precisa de Wi-Fi)..."
else
  TIPO="VANILLA"
  echo "Baixando a imagem do Android sem Google (VANILLA)..."
fi

if [ -d /var/lib/waydroid/images ] && [ "$FORCAR" = "1" ]; then
  echo "Apagando o Android atual para reinstalar como $TIPO"
  echo "(os apps e dados do Android serao apagados)..."
  waydroid session stop >/dev/null 2>&1 || true
  sudo rm -rf /var/lib/waydroid
fi

sudo waydroid init -s "$TIPO" || {
  echo "O Waydroid instalou, mas a inicializacao falhou."
  estado
  echo "Se ja existia um Android sem Google, rode de novo com"
  echo "--forcar-reinstalar (apaga os dados do Android) para trocar"
  echo "para a imagem com Play Services."
  exit 1; }

if [ "$MODO" = "gapps" ]; then
  mkdir -p "$(dirname "$REGISTRO")"
  printf '{"imagem": "GAPPS", "play_services": true, "play_store": true}\n' \
    > "$REGISTRO"
  echo "Google Play Services e Play Store instalados na imagem GAPPS."
  echo "Primeiro uso: abra a Play Store uma vez; se o Google disser"
  echo "que o aparelho nao e certificado, rode:"
  echo "  ./instalar-android.sh --id-google"
  echo "e registre o codigo em https://www.google.com/android/uncertified"
  echo "com a sua conta Google. Leva alguns minutos para liberar."
fi
echo "Android pronto. Clique num .apk ou rode ./abrir-apk app.apk"
waydroid session start >/dev/null 2>&1 &
sleep 3
waydroid show-full-ui >/dev/null 2>&1 &
