#!/usr/bin/env bash
# ROM de 1 gigabyte: o sistema instalado tem que caber em 1 GB de
# armazenamento. Nao e limite de RAM.
# Tira documento, manual, idioma sobrando, cache e arquivo de traducao
# que nao seja portugues, ingles ou espanhol.
set -u

echo "== Enxugando para caber em 1 GB de ROM =="

sudo apt-get clean || true
sudo rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*.deb 2>/dev/null || true
sudo rm -rf /usr/share/doc/* /usr/share/man/* /usr/share/info/* 2>/dev/null || true

# Locales: mantem so pt, en e es.
sudo find /usr/share/locale -mindepth 1 -maxdepth 1 -type d \
  ! -name 'pt*' ! -name 'en*' ! -name 'es*' -exec rm -rf {} + 2>/dev/null || true

# Miniaturas e cache do usuario.
rm -rf "$HOME/.cache/thumbnails" "$HOME/.cache/mesa_shader_cache" 2>/dev/null || true

echo "Tamanho usado pelo sistema:"
df -h / || true
du -sh /usr 2>/dev/null || true
echo "ROM enxuta aplicada. Wine e navegador pesado ficam fora da ROM de 1 GB:"
echo "para .exe e navegador completo, instale depois, fora do limite de 1 GB."
