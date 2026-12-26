#!/usr/bin/env bash
# Atualizacao automatica do Computador Retro.
#
# Toda vez que o PC liga e o Gustavo entra, este script pesquisa o
# repositorio no GitHub, compara a versao (version.json) e, se tiver
# versao mais recente, baixa e instala. Jogos e arquivos do usuario
# NUNCA sao apagados. Sem internet, ele desiste em silencio e tenta
# de novo na proxima vez que ligar.
#
# Uso:
#   ./atualizar-sistema.sh            verifica e instala se tiver nova
#   ./atualizar-sistema.sh --check    so verifica, nao instala
#   ./atualizar-sistema.sh --ao-ligar modo do boot/login (respeita o
#                                     liga/desliga dos Ajustes)
#   ./atualizar-sistema.sh --force    reinstala a versao do repositorio
#   ./atualizar-sistema.sh --simular 9.9.9
#                                     teste: finge que a versao nova e
#                                     9.9.9, sem baixar nem instalar nada
#
# Repositorio publico: funciona sem senha nenhuma.
# Repositorio privado: coloque um token do GitHub (somente leitura)
# no arquivo ~/.config/computador-retro/github-token, com permissao
# 600. Nenhum token vem embutido neste script.
set -u

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CONFIG_DIR="$HOME/.config/computador-retro"
CONFIG="$CONFIG_DIR/config.json"
STATUS="$CONFIG_DIR/atualizacao-status.json"
TOKEN_FILE="$CONFIG_DIR/github-token"
LOG_DIR="$HOME/.local/share/computador-retro"
LOG="$LOG_DIR/atualizacoes.log"
REPO_PADRAO="programacaogu/computador-retro"
BRANCH_PADRAO="main"
MODO="instalar"
SIMULADA=""

for arg in "$@"; do
  case "$arg" in
    --check) MODO="check" ;;
    --ao-ligar) MODO="ao-ligar" ;;
    --force) MODO="force" ;;
    --simular) MODO="simular" ;;
    [0-9]*.[0-9]*.[0-9]*) SIMULADA="$arg" ;;
  esac
done

mkdir -p "$CONFIG_DIR" "$LOG_DIR"
registrar() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG"
}
avisar() {
  registrar "$*"
  if [ -n "${DISPLAY:-}" ] && command -v notify-send >/dev/null 2>&1; then
    notify-send "Computador Retrô" "$*" 2>/dev/null || true
  fi
}
sair() { # no boot, nunca travar a entrada do usuario
  if [ "$MODO" = "ao-ligar" ]; then exit 0; else exit "${1:-0}"; fi
}

# --- configuracao (Ajustes > Atualizacoes) -------------------------------
ler_config() {
  python3 - "$CONFIG" "$1" "$2" << 'PY' 2>/dev/null || echo "$2"
import json, sys
try:
    dados = json.load(open(sys.argv[1], encoding="utf-8"))
    valor = dados.get(sys.argv[2], sys.argv[3])
    print(str(valor).lower() if isinstance(valor, bool) else valor)
except Exception:
    print(sys.argv[3])
PY
}
AUTOMATICA="$(ler_config atualizacoes_automaticas true)"
REPO="$(ler_config repositorio "$REPO_PADRAO")"
BRANCH="$(ler_config branch "$BRANCH_PADRAO")"
[ -n "${COMPUTADOR_RETRO_REPO:-}" ] && REPO="$COMPUTADOR_RETRO_REPO"

if [ "$MODO" = "ao-ligar" ] && [ "$AUTOMATICA" != "true" ]; then
  registrar "Atualização automática desligada nos Ajustes. Nada a fazer."
  exit 0
fi

# uma verificacao por vez
LOCK="$LOG_DIR/atualizando.lock"
if ! mkdir "$LOCK" 2>/dev/null; then
  registrar "Outra verificação de atualização já está rodando."
  sair 0
fi
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

# --- versao local ---------------------------------------------------------
VERSAO_LOCAL="$(python3 - "$SCRIPT_DIR/version.json" << 'PY' 2>/dev/null || cat "$SCRIPT_DIR/VERSAO.txt" 2>/dev/null || echo "0.0.0"
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["versao"])
PY
)"
VERSAO_LOCAL="$(echo "$VERSAO_LOCAL" | tr -d ' \n')"

gravar_status() { # resultado, versao_remota
  python3 - "$STATUS" "$VERSAO_LOCAL" "${2:-}" "$1" << 'PY' 2>/dev/null || true
import json, sys, datetime
dados = {
    "ultima_verificacao": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    "versao_local": sys.argv[2],
    "versao_remota": sys.argv[3],
    "resultado": sys.argv[4],
}
open(sys.argv[1], "w", encoding="utf-8").write(
    json.dumps(dados, ensure_ascii=False, indent=2))
PY
}

comparar() { # imprime: nova | igual | antiga  ($1 remota, $2 local)
  python3 - "$1" "$2" << 'PY'
import sys
def partes(v):
    return [int(p) for p in v.strip().lstrip("v").split(".") if p.isdigit()]
remota, local = partes(sys.argv[1]), partes(sys.argv[2])
remota += [0] * (3 - len(remota)); local += [0] * (3 - len(local))
print("nova" if remota > local else "igual" if remota == local else "antiga")
PY
}

# --- pesquisa o repositorio no GitHub ------------------------------------
TOKEN=""
[ -f "$TOKEN_FILE" ] && TOKEN="$(tr -d ' \n' < "$TOKEN_FILE")"
baixar() { # url, destino
  if [ -n "$TOKEN" ]; then
    curl -fsSL --max-time 60 -H "Authorization: Bearer $TOKEN" \
         -H "Accept: application/vnd.github.raw+json" "$1" -o "$2"
  else
    curl -fsSL --max-time 60 "$1" -o "$2"
  fi
}

if [ "$MODO" = "simular" ]; then
  VERSAO_REMOTA="${SIMULADA:-9.9.9}"
  registrar "Teste de atualização: versão local $VERSAO_LOCAL, versão simulada no GitHub $VERSAO_REMOTA."
else
  TMP_JSON="$(mktemp)"
  if [ -n "$TOKEN" ]; then
    URL_VERSAO="https://api.github.com/repos/$REPO/contents/version.json?ref=$BRANCH"
  else
    URL_VERSAO="https://raw.githubusercontent.com/$REPO/$BRANCH/version.json"
  fi
  if ! baixar "$URL_VERSAO" "$TMP_JSON"; then
    registrar "Não consegui pesquisar o repositório $REPO (sem internet, repositório ainda não criado ou privado sem token). Tento de novo na próxima vez que ligar."
    gravar_status "sem-conexao-ou-repositorio" ""
    rm -f "$TMP_JSON"
    sair 0
  fi
  VERSAO_REMOTA="$(python3 - "$TMP_JSON" << 'PY' 2>/dev/null || echo ""
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["versao"])
PY
)"
  rm -f "$TMP_JSON"
  if [ -z "$VERSAO_REMOTA" ]; then
    registrar "O repositório respondeu, mas não achei a versão nele."
    gravar_status "resposta-invalida" ""
    sair 0
  fi
fi

COMPARACAO="$(comparar "$VERSAO_REMOTA" "$VERSAO_LOCAL")"
registrar "Versão instalada: $VERSAO_LOCAL. Versão no GitHub: $VERSAO_REMOTA."

if [ "$COMPARACAO" != "nova" ] && [ "$MODO" != "force" ]; then
  avisar "Você já está na versão mais recente ($VERSAO_LOCAL)."
  gravar_status "atualizado" "$VERSAO_REMOTA"
  sair 0
fi

if [ "$MODO" = "check" ] || [ "$MODO" = "simular" ]; then
  avisar "Tem versão nova disponível: $VERSAO_REMOTA (você está na $VERSAO_LOCAL)."
  gravar_status "versao-nova-disponivel" "$VERSAO_REMOTA"
  sair 0
fi

# --- baixa, confere e instala a versao nova ------------------------------
avisar "Baixando a versão $VERSAO_REMOTA do Computador Retrô..."
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"; rmdir "$LOCK" 2>/dev/null || true' EXIT
if [ -n "$TOKEN" ]; then
  URL_PACOTE="https://api.github.com/repos/$REPO/tarball/$BRANCH"
else
  URL_PACOTE="https://codeload.github.com/$REPO/tar.gz/refs/heads/$BRANCH"
fi
if ! baixar "$URL_PACOTE" "$TMP_DIR/pacote.tar.gz"; then
  registrar "Falha ao baixar a atualização. Nada foi alterado."
  gravar_status "falha-download" "$VERSAO_REMOTA"
  sair 1
fi
# seguranca: nada de caminho absoluto nem de sair da pasta
if tar -tzf "$TMP_DIR/pacote.tar.gz" | grep -Eq '(^/|(^|/)\.\.(/|$))'; then
  registrar "Pacote de atualização recusado por segurança. Nada foi alterado."
  gravar_status "pacote-recusado" "$VERSAO_REMOTA"
  sair 1
fi
mkdir -p "$TMP_DIR/extraido"
tar -xzf "$TMP_DIR/pacote.tar.gz" -C "$TMP_DIR/extraido" --strip-components=1
VERSAO_PACOTE="$(python3 - "$TMP_DIR/extraido/version.json" << 'PY' 2>/dev/null || echo ""
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["versao"])
PY
)"
if [ "$VERSAO_PACOTE" != "$VERSAO_REMOTA" ]; then
  registrar "Versão do pacote ($VERSAO_PACOTE) não bate com a anunciada ($VERSAO_REMOTA). Nada foi alterado."
  gravar_status "versao-nao-bate" "$VERSAO_REMOTA"
  sair 1
fi

# backup da versao atual (sem os jogos, que nunca sao tocados)
BACKUP="$LOG_DIR/backup-$VERSAO_LOCAL-$(date '+%Y%m%d-%H%M%S')"
mkdir -p "$BACKUP"
( cd "$SCRIPT_DIR" && tar --exclude='./jogos' --exclude='./.git' -cf - . ) \
  | ( cd "$BACKUP" && tar -xf - ) || true

# aplica por cima, preservando jogos e arquivos do usuario
( cd "$TMP_DIR/extraido" && tar --exclude='./jogos' --exclude='./.git' \
    --exclude='./github-token' -cf - . ) \
  | ( cd "$SCRIPT_DIR" && tar -xf - )
chmod +x "$SCRIPT_DIR/atualizar-sistema.sh" "$SCRIPT_DIR/abrir-jogo" \
         "$SCRIPT_DIR"/*.sh 2>/dev/null || true
# reaplica o visual da versao nova (Dock na tela inicial, semaforo,
# autostarts) sem esperar reinstalar; nao mexe em jogos/arquivos
python3 "$SCRIPT_DIR/aplicar-visual-macbook-v9.py" >/dev/null 2>&1 || true
if [ -n "${DISPLAY:-}" ]; then
  pkill -x plank >/dev/null 2>&1 || true
  pgrep -f "apps/dock_vidro.py$" >/dev/null 2>&1 || \
    (python3 "$SCRIPT_DIR/apps/abrir_app.py" "$SCRIPT_DIR/apps/dock_vidro.py" >/dev/null 2>&1 &)
fi

VERSAO_LOCAL="$VERSAO_REMOTA"
avisar "Computador Retrô atualizado para a versão $VERSAO_REMOTA. Seus jogos e arquivos foram mantidos."
gravar_status "atualizado-agora" "$VERSAO_REMOTA"
sair 0
