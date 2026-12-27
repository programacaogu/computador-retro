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
#   ./atualizar-sistema.sh --conferir so confere e conserta o basico
#                                     (autostarts, permissoes, atalho
#                                     do Spotlight, pacotes faltando),
#                                     sem pesquisar atualizacao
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
    --conferir) MODO="conferir" ;;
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

# uma verificacao por vez. Anti-bug 2026-12-26 noite: a trava era
# so a pasta criada com mkdir -- desligar o PC (ou kill -9) no meio
# da atualizacao deixava a pasta pra sempre e NENHUMA atualizacao
# futura rodava, em silencio (so uma linha no log). Agora a trava
# grava dono (pid + boot): dono morto, pid reusado por outro
# programa ou trava de outro boot = resto de desligamento, libera.
# Pasta sem dono so barra se for nova (quem criou esta gravando).
LOCK="$LOG_DIR/atualizando.lock"
trava_viva() {
  local pid boot boot_atual cmd
  [ -f "$1/pid" ] || return 1
  pid="$(cat "$1/pid" 2>/dev/null)"
  case "$pid" in ''|*[!0-9]*) return 1 ;; esac
  boot="$(cat "$1/boot" 2>/dev/null)"
  boot_atual="$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
  if [ -n "$boot" ] && [ -n "$boot_atual" ] \
       && [ "$boot" != "$boot_atual" ]; then
    return 1
  fi
  [ -d "/proc/$pid" ] || return 1
  cmd="$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null)"
  case "$cmd" in *atualizar-sistema*) return 0 ;; *) return 1 ;; esac
}
if ! mkdir "$LOCK" 2>/dev/null; then
  # Relato 20:22: clicar e ficar "verificando" sem senha pode
  # ser a verificacao do boot ainda rodando segurando a trava.
  # No clique (interativo), espera ela terminar com teto e
  # progresso, em vez de sair calado ou rodar infinito.
  if [ -n "${RETRO_ATUALIZACAO_INTERATIVA:-}" ]; then
    espera_trava=0
    while ! mkdir "$LOCK" 2>/dev/null; do
      if ! trava_viva "$LOCK" && [ -f "$LOCK/pid" ]; then
        rm -rf "$LOCK"; continue
      fi
      if [ "$espera_trava" -ge 120 ]; then
        registrar "Outra verificação está demorando demais (2 minutos). Parei esta; clica em Tentar de novo daqui a pouco."
        sair 1
      fi
      registrar "Outra verificação já está rodando; esperando ela terminar (${espera_trava}s)..."
      sleep 5; espera_trava=$((espera_trava+5))
    done
    TRAVA_PEGA=1
  elif trava_viva "$LOCK" \
       || { [ ! -f "$LOCK/pid" ] \
            && [ -n "$(find "$LOCK" -maxdepth 0 -mmin -2 \
                        2>/dev/null)" ]; }; then
    registrar "Outra verificação de atualização já está rodando."
    sair 0
  fi
  if [ -z "${TRAVA_PEGA:-}" ]; then
    registrar "Trava de atualização velha (desligamento no meio?) removida; verificando de novo."
    rm -rf "$LOCK"
    if ! mkdir "$LOCK" 2>/dev/null; then
      registrar "Outra verificação de atualização já está rodando."
      sair 0
    fi
  fi
fi
echo $$ > "$LOCK/pid"
cat /proc/sys/kernel/random/boot_id > "$LOCK/boot" 2>/dev/null || true
soltar_trava() {
  if [ "$(cat "$LOCK/pid" 2>/dev/null)" = "$$" ]; then
    rm -rf "$LOCK"
  fi
}
trap 'soltar_trava' EXIT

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
    "aviso": __import__("os").environ.get("AVISO_REPARO", ""),
}
# Erro permanente do apt (20:08: erro sumiu ao fechar a tela):
# vai junto no status pros Ajustes mostrarem ao reabrir.
try:
    import os as _os
    _erro = json.load(open(_os.path.join(
        _os.path.dirname(sys.argv[1]), "erro-instalacao.json"),
        encoding="utf-8"))
    if _erro.get("causa"):
        dados["erro_apt"] = _erro
except Exception:
    pass
import os
tmp = sys.argv[1] + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    f.write(json.dumps(dados, ensure_ascii=False, indent=2))
os.replace(tmp, sys.argv[1])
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

# --- autoconserto (2026-12-26, "alguma coisinha boba") -------------------
# Auditoria desse dia: atualizar NAO e instalar. O atualizador so
# rodava o aplicar-visual (engolindo o erro com >/dev/null) e um
# chmod parcial; autostart novo (tela-inicial, atualizacao), pacote
# novo (python3-pil.imagetk quebrou os Ajustes) e atalho do
# Spotlight nunca chegavam no PC pela atualizacao. Pior: o atalho
# Ctrl+Espaco era registrado no login com xfconf-query -n (so cria,
# nao sobrescreve) -- propriedade velha apontando pra caminho
# morto ficava pra sempre e o Spotlight "nao abria". Esta funcao
# confere e conserta sozinha, sem travar esperando senha: pacote
# faltando tenta sudo -n (sem senha em cache, desiste na hora,
# registra e avisa uma vez por dia). Nao mexe em escolha do
# Gustavo: Dock/Ilha desligadas nos Ajustes e compositor desligado
# por modo desempenho/reduzir transparencia ficam como estao.
AVISO_REPARO=""
# Reinicia so as superficies que ja estavam rodando (Dock, barra,
# Ilha, Tela de Inicio) pra icone/codigo novo valer na hora, sem
# ressuscitar superficie que o usuario fechou nem brigar com o
# autostart no boot. A Tela de Inicio tambem percebe o carimbo
# dos icones sozinha; a Dock idem pela assinatura — isto e a
# garantia pra versao antiga ainda rodando em memoria.
reiniciar_superficies_rodando() {
  [ -n "${DISPLAY:-}" ] || return 0
  local superficie rodando=""
  for superficie in dock_vidro barra_menus ilha tela_inicial; do
    if pgrep -f "apps/$superficie.py" >/dev/null 2>&1; then
      rodando="$rodando $superficie"
      pkill -f "apps/$superficie.py" >/dev/null 2>&1 || true
    fi
  done
  [ -n "$rodando" ] || return 0
  sleep 1
  for superficie in $rodando; do
    (python3 "$SCRIPT_DIR/apps/abrir_app.py" \
      "$SCRIPT_DIR/apps/$superficie.py" >/dev/null 2>&1 &)
  done
  registrar "Superficies reiniciadas pra valer o visual novo:$rodando"
}
# Dependências DURANTE a atualização (relato 2026-12-26 19:55:
# "por que não instala esse trem enquanto está atualizando e tem
# que ficar depois?"). Antes o autoconserto abria uma janela
# separada DEPOIS de atualizar, e um pacote sem nome nesta
# distro (materia-gtk-theme) virava erro sem saída. Agora a
# instalação é parte do mesmo fluxo: progresso nas mesmas
# linhas que os Ajustes mostram, senha uma vez só pedida na
# própria janela de atualização (marcador RETRO_PEDE_SENHA na
# saída; a senha volta por uma linha no stdin e fica só na
# memória), e a atualização só termina quando tudo instalou ou
# o que faltou foi dito em português, sem beco sem saída.
# $1 = caminho do dependencias.sh (o da versão nova, quando
# chamado antes de aplicar; o instalado, na conferência).
DEPS_TENTOU=""
instalar_dependencias_durante() {
  # uma tentativa por atualizacao: senha pedida uma vez so,
  # mesmo com a conferencia rodando de novo depois de aplicar
  [ -n "$DEPS_TENTOU" ] && return 0
  DEPS_TENTOU=1
  local script_deps="$1" faltando_deps=""
  [ -f "$script_deps" ] || return 0
  registrar "Conferindo as peças do Bambu, EXE, APK e App Store..."
  faltando_deps="$(timeout 90 bash "$script_deps" --conferir 2>/dev/null || true)"
  [ -n "$faltando_deps" ] || return 0
  registrar "Dependências faltando, instalando durante a atualização (tudo de uma vez): $(printf '%s' "$faltando_deps" | tr '\n' ' ')"
  if [ -n "${COMPUTADOR_RETRO_SEM_APT:-}" ]; then
    registrar "Instalação de dependências pulada (COMPUTADOR_RETRO_SEM_APT)."
    AVISO_REPARO="Faltam algumas peças pro Bambu, EXE, APK e App Store funcionarem, e aqui eu não consigo instalar sozinho. Você não precisa fazer nada."
    export AVISO_REPARO
    return 0
  fi
  if ! command -v apt-get >/dev/null 2>&1; then
    AVISO_REPARO="Não consegui instalar as peças que faltam pro Bambu, EXE e APK. Você não precisa fazer nada: o sistema segue funcionando e eu tento de novo na próxima atualização."
    export AVISO_REPARO
    registrar "$AVISO_REPARO"
    return 0
  fi
  if ! sudo -n true 2>/dev/null; then
    if [ -n "${RETRO_ATUALIZACAO_INTERATIVA:-}" ]; then
      # senha na própria janela de atualização, uma vez só
      echo "RETRO_PEDE_SENHA"
      local senha=""
      IFS= read -r senha || senha=""
      if [ -z "$senha" ]; then
        AVISO_REPARO="Atualizei o sistema, mas sem a senha não instalei as peças que faltam pro Bambu, EXE e APK. Clica em Verificar agora, digita tua senha uma vez e eu instalo tudo sozinho."
        export AVISO_REPARO
        registrar "$AVISO_REPARO"
        return 0
      fi
      if ! printf '%s\n' "$senha" | sudo -S -v 2>/dev/null; then
        AVISO_REPARO="A senha não foi aceita, então as peças que faltam pro Bambu, EXE e APK não instalaram. O sistema atualizou e segue funcionando; clica em Verificar agora e digita a senha certa que eu instalo tudo sozinho."
        export AVISO_REPARO
        registrar "$AVISO_REPARO"
        return 0
      fi
      senha=""
    else
      # boot/sem janela: nada de janela depois; aviso nos
      # Ajustes e instala no próximo clique, durante.
      AVISO_REPARO="Faltam algumas peças pro Bambu, EXE, APK e App Store funcionarem. Clica em Verificar agora, digita tua senha uma vez e eu instalo tudo sozinho, durante a própria atualização."
      export AVISO_REPARO
      registrar "$AVISO_REPARO"
      return 0
    fi
  fi
  registrar "Instalando as peças que faltam agora, durante a atualização..."
  timeout 1800 bash "$script_deps" --instalar 2>&1 | tee -a "$LOG"
  if [ "${PIPESTATUS[0]}" -eq 0 ]; then
    registrar "Dependências instaladas e conferidas durante a atualização."
  else
    # Causa real do registro permanente (erro-instalacao.json),
    # não aviso genérico: o erro não some ao fechar a tela e os
    # Ajustes mostram causa + detalhe do apt ao reabrir (20:08).
    local causa_erro
    causa_erro="$(python3 - "$CONFIG_DIR/erro-instalacao.json" <<'PY' 2>/dev/null || true
import json, sys
try:
    print(json.load(open(sys.argv[1], encoding="utf-8")).get("causa", ""))
except Exception:
    pass
PY
)"
    AVISO_REPARO="Não consegui instalar todas as peças que faltam agora. ${causa_erro:-O erro ficou registrado em Ajustes > Atualizações.} Enquanto isso, algum app (Bambu, .exe ou .apk) pode não abrir."
    export AVISO_REPARO
    registrar "$AVISO_REPARO"
  fi
  return 0
}
conferir_e_consertar() {
  registrar "Conferindo o sistema e consertando o que precisar..."
  local consertos=0 auto="$HOME/.config/autostart" f nome
  mkdir -p "$auto" "$CONFIG_DIR"

  # permissoes: o tar do GitHub pode trazer script sem +x e o
  # .desktop chama pc/abrir-computador-retro.sh direto (sem sh)
  chmod +x "$SCRIPT_DIR"/*.sh "$SCRIPT_DIR"/abrir-* \
           "$SCRIPT_DIR"/pc/*.sh "$SCRIPT_DIR"/pc/*.py \
           "$SCRIPT_DIR"/apps/*.py 2>/dev/null || true

  # Dock desligada herdada (video 2026-12-26 19:09: painel do
  # Mint sumiu, Dock do Retro invisivel na Tela de Inicio):
  # dock_visivel/dock_tela_inicial=false sem marca de origem
  # nunca foi escolha dele nos Ajustes -- religa UMA vez, com
  # aviso, e marca a origem (dock_vidro.migrar_config_dock_
  # herdada; a pilula de aviso sobre a Dock fica pendente na
  # marca ate ela mostrar). Com a marca presente, false e
  # escolha consciente posterior e nao se mexe. A propria
  # Dock tambem migra ao nascer, se o conferir nao rodar.
  local saida_dock
  saida_dock="$(timeout 30 python3 - "$SCRIPT_DIR" <<'PY' 2>/dev/null || echo "DOCK_MIGRACAO=falhou"
import sys
sys.path.insert(0, sys.argv[1] + "/apps")
from dock_vidro import migrar_config_dock_herdada
r = migrar_config_dock_herdada()
print("DOCK_RELIGOU=1" if r.get("religou") else "DOCK_RELIGOU=0")
PY
)"
  case "$saida_dock" in
    *DOCK_RELIGOU=1*)
      registrar "Autoconserto: a Dock estava desligada numa configuracao antiga e foi religada (origem marcada; desligar depois nos Ajustes sera respeitado)."
      avisar "A Dock estava desligada numa configuração antiga e foi religada. Pra desligar de verdade: Ajustes > Tela de Início > Mostrar Dock."
      consertos=$((consertos+1))
      ;;
    *DOCK_MIGRACAO=falhou*)
      registrar "Autoconserto: migracao da Dock nao rodou (a Dock tenta de novo ao nascer; detalhe no dock.log)."
      ;;
  esac

  # autostarts que SO o instalar-pc.sh criava: se faltarem (PC
  # instalado antes deles existirem), a atualizacao cria agora
  if [ ! -f "$auto/tela-inicial-retro.desktop" ]; then
    cat > "$auto/tela-inicial-retro.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Tela inicial do Computador Retrô
Exec=python3 "$SCRIPT_DIR/apps/iniciar_autostart.py" 0 tela-inicial -- python3 "$SCRIPT_DIR/apps/abrir_app.py" "$SCRIPT_DIR/apps/tela_inicial.py"
X-GNOME-Autostart-enabled=true
EOF
    registrar "Autoconserto: autostart da tela inicial estava faltando; criado."
    consertos=$((consertos+1))
  fi
  if [ ! -f "$auto/atualizacao-automatica.desktop" ]; then
    cat > "$auto/atualizacao-automatica.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Atualização do Computador Retrô
Exec=python3 "$SCRIPT_DIR/apps/iniciar_autostart.py" 20 atualizacao -- sh -c "$SCRIPT_DIR/atualizar-sistema.sh --ao-ligar"
Icon=software-update-available
Terminal=false
X-GNOME-Autostart-enabled=true
EOF
    registrar "Autoconserto: autostart da atualização estava faltando; criado."
    consertos=$((consertos+1))
  fi

  # autostarts essenciais presentes mas desligados/escondidos
  # (gerenciador de sessao do XFCE grava Hidden=true ao desmarcar;
  # muse-spotlight e dock-vigia sao false de proposito, fora da lista)
  for nome in tela-inicial-retro atualizacao-automatica \
              dock-macbook-v9 ilha-dinamica barra-menus-macbook \
              spotlight-atalho painel-escondido semaforo-mac \
              guardiao-memoria bloqueio-automatico ponte-iphone \
              janelas-divididas areas-trabalho configuracao-inicial; do
    f="$auto/$nome.desktop"
    [ -f "$f" ] || continue
    if grep -qi '^Hidden=true' "$f" \
       || grep -qi '^X-GNOME-Autostart-enabled=false' "$f"; then
      sed -i '/^[Hh]idden=/d; s/^X-GNOME-Autostart-enabled=.*/X-GNOME-Autostart-enabled=true/I' "$f"
      grep -qi '^X-GNOME-Autostart-enabled=true' "$f" \
        || echo "X-GNOME-Autostart-enabled=true" >> "$f"
      registrar "Autoconserto: autostart $nome estava desligado; religado."
      consertos=$((consertos+1))
    fi
    # Exec apontando pra outra pasta (instalacao antiga/movida):
    # so registra -- quem reescreve esses e o aplicar-visual
    if ! grep -q "$SCRIPT_DIR" "$f"; then
      registrar "Autoconserto: autostart $nome nao aponta pra $SCRIPT_DIR (conferir no proximo aplicar-visual)."
    fi
  done

  # Spotlight: quem escuta Ctrl+Espaco e o xfsettingsd, pelo
  # registro no xfconf. Re-registra SEM -n (sobrescreve caminho
  # velho/morto); -n so como reserva pra propriedade nova.
  if [ -n "${DISPLAY:-}" ] && command -v xfconf-query >/dev/null 2>&1; then
    xfconf-query() { timeout 5 command xfconf-query "$@"; }
    local tecla atual alvo="python3 $SCRIPT_DIR/apps/abrir_app.py $SCRIPT_DIR/apps/apps_v9.py spotlight"
    for tecla in "<Primary>space" "<Super>space"; do
      atual="$(xfconf-query -c xfce4-keyboard-shortcuts \
                 -p "/commands/custom/$tecla" 2>/dev/null || true)"
      if [ "$atual" != "$alvo" ]; then
        xfconf-query -c xfce4-keyboard-shortcuts \
          -p "/commands/custom/$tecla" -s "$alvo" 2>/dev/null \
        || xfconf-query -c xfce4-keyboard-shortcuts \
             -p "/commands/custom/$tecla" -n -t string \
             -s "$alvo" 2>/dev/null || true
        registrar "Autoconserto: atalho do Spotlight ($tecla) estava '${atual:-vazio}'; registrado de novo."
        consertos=$((consertos+1))
      fi
    done
    # compositor: sem ele o vidro/Ilha quebram. Religa so se nao
    # foi escolha nos Ajustes (desempenho/reduzir transparencia)
    local comp modo reduzir
    comp="$(xfconf-query -c xfwm4 -p /general/use_compositing 2>/dev/null || echo "")"
    modo="$(ler_config modo visual)"
    reduzir="$(ler_config reduzir_transparencia false)"
    if [ "$comp" = "false" ] && [ "$modo" != "desempenho" ] \
       && [ "$reduzir" != "true" ]; then
      xfconf-query -c xfwm4 -p /general/use_compositing -s true \
        2>/dev/null || true
      registrar "Autoconserto: compositor do xfwm4 estava desligado sem ser escolha dos Ajustes; religado."
      consertos=$((consertos+1))
    fi
  fi

  # Dependencias: JA VEM INSTALADO e DURANTE a atualizacao
  # (relatos 2026-12-26 19:40/19:42/19:55). Lista unica em
  # pc/dependencias.sh; instala no mesmo fluxo, senha uma vez
  # na propria janela de atualizacao, nada de janela depois.
  instalar_dependencias_durante "$SCRIPT_DIR/pc/dependencias.sh"

  # associacoes .exe/.msi/.bat + jogo/android/ios (relato
  # 2026-12-26 18:22: sistema ja era pra abrir EXE nativo; a
  # associacao so existia no setup UTM e nao chegava via
  # atualizacao). Idempotente, sem sudo, mescla mimeapps.
  timeout 60 bash "$SCRIPT_DIR/associacoes/instalar-associacoes.sh" \
    >>"$LOG" 2>&1 || registrar "Autoconserto: associacoes nao registraram (veja o log)."

  # painel do Mint: nao ressuscita no hover (relato 18:22,
  # segunda dock). So esconde com a camada ativa/bandeira;
  # se ele saiu pro Mint de proposito, nao briga.
  if [ -f "$CONFIG_DIR/painel-mint-escondido" ] \
     || pgrep -f "apps/dock_vidro.py" >/dev/null 2>&1; then
    timeout 30 sh "$SCRIPT_DIR/pc/painel-mint.sh" esconder >>"$LOG" 2>&1 || true
  fi

  # Bambu Studio: Dock aponta pro abridor gerado; regenera o
  # abridor novo (erro visivel, reserva sem FUSE) na atualizacao
  if [ -f "$HOME/.local/opt/bambu-studio/BambuStudio.AppImage" ]; then
    timeout 60 bash "$SCRIPT_DIR/pc/instalar-bambu.sh" --so-atalhos \
      >>"$LOG" 2>&1 || registrar "Autoconserto: atalhos do Bambu nao regeneraram (veja o log)."
  fi

  # icones (2026-12-26 17:44, PC real na 10.13.1 com fundinho
  # velho): quem ja esta na versao nova nunca mais passava pelo
  # aplicar-visual, entao icone que nao regenerou na atualizacao
  # ficava velho pra sempre. A conferencia regenera o que mudou
  # (gerador/assets) ou falta — incremental pelo carimbo do
  # gerar-icones-v9.py, ~0,1 s quando esta tudo certo, entao
  # pode rodar em todo boot. Falha vai pro log + aviso nos
  # Ajustes e tenta de novo na proxima conferencia; nunca
  # anuncia sucesso falso.
  local saida_icones status_icones
  registrar "Conferindo os ícones..."
  saida_icones="$(timeout 240 python3 "$SCRIPT_DIR/gerar-icones-v9.py" "$HOME" 2>&1)"
  status_icones=$?
  printf '%s\n' "$saida_icones" >> "$LOG"
  if [ "$status_icones" -ne 0 ]; then
    registrar "Autoconserto: gerar os icones falhou (detalhe acima no log); tento de novo na proxima conferencia."
    if [ -z "$AVISO_REPARO" ]; then
      AVISO_REPARO="Os icones nao regeneraram nesta conferencia (detalhe no log de atualizacoes); vou tentar de novo na proxima vez que ligar."
    else
      AVISO_REPARO="$AVISO_REPARO Os icones tambem nao regeneraram nesta conferencia; vou tentar de novo na proxima vez que ligar."
    fi
    export AVISO_REPARO
  else
    case "$saida_icones" in
      *ICONES_REGENERADOS=[1-9]*)
        registrar "Autoconserto: icones regenerados; reiniciando as superficies abertas."
        consertos=$((consertos+1))
        reiniciar_superficies_rodando
        ;;
    esac
  fi

  [ "$consertos" -gt 0 ] \
    && registrar "Autoconserto: $consertos conserto(s) aplicado(s)."
  return 0
}

if [ "$MODO" = "conferir" ]; then
  conferir_e_consertar
  gravar_status "conferencia" ""
  sair 0
fi

# --- pesquisa o repositorio no GitHub ------------------------------------
TOKEN=""
[ -f "$TOKEN_FILE" ] && TOKEN="$(tr -d ' \n' < "$TOKEN_FILE")"
baixar() { # url, destino, limite_segundos (pacote pede mais)
  local limite="${3:-60}"
  if [ -n "$TOKEN" ]; then
    curl -fsSL --connect-timeout 10 --max-time "$limite" \
         -H "Authorization: Bearer $TOKEN" \
         -H "Accept: application/vnd.github.raw+json" "$1" -o "$2"
  else
    curl -fsSL --connect-timeout 10 --max-time "$limite" "$1" -o "$2"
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
  registrar "Procurando versão nova..."
  if ! baixar "$URL_VERSAO" "$TMP_JSON" 30; then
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
  if [ "$MODO" != "check" ] && [ "$MODO" != "simular" ]; then
    conferir_e_consertar
  fi
  if [ -n "$AVISO_REPARO" ]; then
    avisar "Você já está na versão mais recente ($VERSAO_LOCAL), mas uma parte do visual nao aplicou (detalhe em Ajustes > Atualizações); vou tentar de novo na proxima vez que ligar."
    gravar_status "atualizado-com-aviso" "$VERSAO_REMOTA"
  else
    avisar "Você já está na versão mais recente ($VERSAO_LOCAL)."
    gravar_status "atualizado" "$VERSAO_REMOTA"
  fi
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
trap 'rm -rf "$TMP_DIR"; soltar_trava' EXIT
if [ -n "$TOKEN" ]; then
  URL_PACOTE="https://api.github.com/repos/$REPO/tarball/$BRANCH"
else
  URL_PACOTE="https://codeload.github.com/$REPO/tar.gz/refs/heads/$BRANCH"
fi
# pacote inteiro: 60s no total derrubava internet lenta pra sempre
if ! baixar "$URL_PACOTE" "$TMP_DIR/pacote.tar.gz" 600; then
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
if ! tar --no-same-owner -xzf "$TMP_DIR/pacote.tar.gz" -C "$TMP_DIR/extraido" \
       --strip-components=1; then
  registrar "Pacote de atualização quebrado ou incompleto. Nada foi alterado."
  gravar_status "pacote-quebrado" "$VERSAO_REMOTA"
  sair 1
fi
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

# Dependências da versão nova DURANTE a atualização, antes de
# aplicar: senha uma vez só, na própria janela de atualização,
# progresso nas mesmas linhas. Se algo não instalar, o aviso
# fica em AVISO_REPARO e o sucesso final diz isso em português
# (nada de janela depois, nada de erro cru como beco).
instalar_dependencias_durante "$TMP_DIR/extraido/pc/dependencias.sh"

# backup da versao atual (sem os jogos, que nunca sao tocados).
# Anti-bug 2026-12-26 noite: backup/aplicar nao conferiam erro --
# tar falhando no meio (HD falhando, disco cheio) ainda anunciava
# "atualizado" e gravava sucesso, com o sistema meio velho meio
# novo. Agora: backup falhou, nem comeca; aplicar falhou ou a
# versao gravada nao bate, restaura o backup e avisa a falha.
BACKUP="$LOG_DIR/backup-$VERSAO_LOCAL-$(date '+%Y%m%d-%H%M%S')"
mkdir -p "$BACKUP"
# __pycache__ fora: app aberto (os Ajustes clicando Verificar
# agora, por exemplo) escreve .pyc enquanto o tar le, e o tar
# sai com erro "arquivo mudou enquanto lia" -- backup falhava
# e a atualizacao nao instalava (visto no teste 2026-12-26
# 16:40). Cache nao e dado do usuario, nao precisa de backup.
# O erro do tar vai pro log, nao some.
( cd "$SCRIPT_DIR" && tar --exclude='./jogos' --exclude='./.git' \
    --exclude='__pycache__' --exclude='*.pyc' -cf - . 2>>"$LOG" ) \
  | ( cd "$BACKUP" && tar --no-same-owner -xf - 2>>"$LOG" )
estados=("${PIPESTATUS[@]}")
if [ "${estados[0]}" -ne 0 ] || [ "${estados[1]}" -ne 0 ]; then
  registrar "Não consegui fazer o backup da versão atual. Nada foi alterado."
  gravar_status "falha-backup" "$VERSAO_REMOTA"
  sair 1
fi
restaurar_backup() {
  ( cd "$BACKUP" && tar --exclude='./jogos' \
      --exclude='__pycache__' --exclude='*.pyc' -cf - . ) \
    | ( cd "$SCRIPT_DIR" && tar --no-same-owner -xf - )
}

# aplica por cima, preservando jogos e arquivos do usuario
( cd "$TMP_DIR/extraido" && tar --exclude='./jogos' --exclude='./.git' \
    --exclude='./github-token' -cf - . ) \
  | ( cd "$SCRIPT_DIR" && tar --no-same-owner -xf - )
estados=("${PIPESTATUS[@]}")
if [ "${estados[0]}" -ne 0 ] || [ "${estados[1]}" -ne 0 ]; then
  registrar "Falha ao aplicar a atualização no meio; restaurando a versão anterior."
  restaurar_backup
  gravar_status "falha-ao-aplicar" "$VERSAO_REMOTA"
  avisar "Não consegui terminar a atualização; a versão anterior foi restaurada e seus jogos e arquivos estão intactos."
  sair 1
fi
VERSAO_APLICADA="$(python3 - "$SCRIPT_DIR/version.json" << 'PY' 2>/dev/null || echo ""
import json, sys
print(json.load(open(sys.argv[1], encoding="utf-8"))["versao"])
PY
)"
if [ "$VERSAO_APLICADA" != "$VERSAO_REMOTA" ]; then
  registrar "Versão gravada ($VERSAO_APLICADA) não bate com a nova ($VERSAO_REMOTA); restaurando a versão anterior."
  restaurar_backup
  gravar_status "falha-ao-aplicar" "$VERSAO_REMOTA"
  avisar "Não consegui terminar a atualização; a versão anterior foi restaurada e seus jogos e arquivos estão intactos."
  sair 1
fi
# poda: backup de cada atualizacao nunca era apagado e ia enchendo
# o HD; ficam os 2 mais novos (o desta e o anterior)
python3 - "$LOG_DIR" << 'PY' 2>/dev/null || true
import os, shutil, sys
base = sys.argv[1]
try:
    backups = [os.path.join(base, n) for n in os.listdir(base)
               if n.startswith("backup-")
               and os.path.isdir(os.path.join(base, n))]
except Exception:
    backups = []
backups.sort(key=lambda p: os.path.getmtime(p), reverse=True)
for velho in backups[2:]:
    shutil.rmtree(velho, ignore_errors=True)
PY
# reaplica o visual da versao nova (Dock na tela inicial, semaforo,
# autostarts) sem esperar reinstalar; nao mexe em jogos/arquivos.
# Antes a saida ia pra /dev/null: se o aplicar-visual quebrava
# (pacote faltando, por exemplo), os autostarts velhos ficavam e
# ninguem sabia. Agora vai pro log e o autoconserto confere depois.
VISUAL_OK=1
if ! python3 "$SCRIPT_DIR/aplicar-visual-macbook-v9.py" >>"$LOG" 2>&1; then
  VISUAL_OK=0
  registrar "AVISO: aplicar-visual falhou (detalhe acima no log); seguindo pro autoconserto, que tenta gerar os icones de novo."
fi
conferir_e_consertar
# o autoconserto pode ter consertado os icones; se ainda ha aviso
# de reparo pendente, o sucesso nao e limpo (nada de anunciar
# "atualizado" com fundinho velho, 2026-12-26 17:44)
if [ -n "$AVISO_REPARO" ]; then
  VISUAL_OK=0
fi
if [ -n "${DISPLAY:-}" ]; then
  pkill -x plank >/dev/null 2>&1 || true
  # Reinicia a camada visual (2026-12-26 16:55, PC real): antes,
  # se a Dock velha estava rodando, o atualizador nao relancava
  # nada e o codigo novo nunca entrava sem reiniciar o PC -- a
  # correcao da Dock da 10.13.0 "nao funcionou" porque quem
  # rodava era a Dock da 10.12. Mata e relanca Dock, barra de
  # menus e Ilha pra versao nova valer na hora. A Tela de
  # Inicio entra se estava rodando: ela guarda os icones em
  # cache na memoria e ficava com o fundinho velho (17:44).
  TELA_RODANDO=0
  pgrep -f "apps/tela_inicial.py" >/dev/null 2>&1 && TELA_RODANDO=1
  for superficie in dock_vidro barra_menus ilha tela_inicial; do
    pkill -f "apps/$superficie.py" >/dev/null 2>&1 || true
  done
  sleep 1
  for superficie in barra_menus ilha dock_vidro; do
    (python3 "$SCRIPT_DIR/apps/abrir_app.py" \
      "$SCRIPT_DIR/apps/$superficie.py" >/dev/null 2>&1 &)
  done
  if [ "$TELA_RODANDO" -eq 1 ]; then
    (python3 "$SCRIPT_DIR/apps/abrir_app.py" \
      "$SCRIPT_DIR/apps/tela_inicial.py" >/dev/null 2>&1 &)
  fi
fi

VERSAO_LOCAL="$VERSAO_REMOTA"
if [ "$VISUAL_OK" -eq 1 ]; then
  avisar "Computador Retrô atualizado para a versão $VERSAO_REMOTA. Seus jogos e arquivos foram mantidos."
  gravar_status "atualizado-agora" "$VERSAO_REMOTA"
else
  avisar "Computador Retrô atualizado para a versão $VERSAO_REMOTA, mas uma parte do visual nao aplicou (detalhe em Ajustes > Atualizações); vou tentar de novo na proxima vez que ligar. Seus jogos e arquivos foram mantidos."
  gravar_status "atualizado-com-aviso" "$VERSAO_REMOTA"
fi
sair 0
