#!/usr/bin/env python3
"""Assistente de Configuração Inicial do Computador Retrô.

Pedido do Gustavo (2026-12-19): "vamos configurar uma tela de
configurações iniciais... Reforma igual à configuração inicial do
MacBook" e, no meio da reforma, "daí vc coloca uma tela de update
caso não estiver na versão mais recente".

Estilo macOS Setup Assistant sobre a aurora dele: cartão de vidro
bem arredondado, progresso visível, Voltar/Continuar/Pular, sem
emoji, sem iniciais em menu, sem faixa branca, Ilha fechada preta
sem câmera/relógio. Nada fake: sem Apple ID, iCloud, Face ID,
Apple Pencil ou saúde da bateria.

Etapas (todas salvando de verdade nas configurações que já existem):
  1. Boas-vindas/Olá
  2. Idioma — salva em config.json ("idioma") e já troca o idioma
     do próprio assistente nas etapas seguintes
  3. Wi-Fi — redes reais via nmcli quando existe; no UTM a rede é
     compartilhada do iPad, então mostra o estado real e Pular
  4. Atualização — verifica de verdade o version.json do
     repositório programacaogu/computador-retro; se houver versão
     nova, mostra atual x nova + novidades e "Atualizar agora"
     roda o atualizar-sistema.sh real (backup, preserva jogos e
     arquivos), com o andamento real do log, sem % inventada.
     Sem internet: diz que não conseguiu verificar e segue.
  5. Nome e senha da conta — nome vai pra tela de bloqueio,
     senha só com números (hash em config.json, igual aos Ajustes)
  6. Aparência claro/escuro com prévia — salva "aparencia" e o
     cartão do assistente muda na hora
  7. Ilha Dinâmica sim/não com prévia das duas telas — salva
     "ilha_dinamica" (mesma chave de Ajustes > Ilha Dinâmica) e a
     Ilha do topo do assistente reflete na hora
  8. Papel de parede — aurora do Gustavo como padrão + opções
     reais geradas em ~/Pictures; salva e o fundo muda na hora
  9. Pronto — marca concluído (config.json "configurado") e, no
     primeiro uso, cai na tela de bloqueio

Uso:
  configuracao_inicial.py              abre o assistente
  configuracao_inicial.py --primeira-vez
      só abre se ainda não foi concluído E é instalação nova
      (sem config.json ou com a marca configuracao-inicial.pendente);
      quem já usa o sistema não é interrompido. Ao terminar, abre
      a tela de bloqueio.
  configuracao_inicial.py --reabrir    reabre pra testar (Ajustes)
  configuracao_inicial.py --etapa N    abre direto na etapa N (teste)
  configuracao_inicial.py --simular-update 10.12.0
      teste da tela de update sem baixar nada (igual ao --simular
      do atualizar-sistema.sh); a tela avisa que é simulação
"""
import datetime, hashlib, json, os, shutil, subprocess, sys, threading
import time
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import configuracoes
except Exception:
    configuracoes = None
try:
    from liquid import somente_numeros
except Exception:
    def somente_numeros(entrada):
        return entrada

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF_DIR = os.path.join(HOME, ".config/computador-retro")
CONFIG = os.path.join(CONF_DIR, "config.json")
PENDENTE = os.path.join(CONF_DIR, "configuracao-inicial.pendente")
STATUS_UPDATE = os.path.join(CONF_DIR, "atualizacao-status.json")
REPO_PADRAO = "programacaogu/computador-retro"

IDIOMAS = [("pt-BR", "Português", "Português (Brasil)"),
           ("en", "English", "English (US)"),
           ("es", "Español", "Español")]

T = {
 "pt-BR": {
  "ola": "Olá", "bem_vindo": "Bem-vindo ao Computador Retrô",
  "bem_vindo_sub": "Vamos deixar tudo do seu jeito em poucos passos.",
  "continuar": "Continuar", "voltar": "Voltar", "pular": "Pular",
  "etapa": "Etapa {n} de {total}",
  "idioma_t": "Idioma", "idioma_sub": "Escolha o idioma do sistema.",
  "wifi_t": "Wi-Fi",
  "wifi_sub": "Escolha a sua rede para conectar.",
  "wifi_utm": "Aqui a internet vem compartilhada do iPad pelo UTM, "
              "então não há rede Wi-Fi pra escolher dentro do sistema. "
              "Pra trocar de rede, é nos Ajustes do iPad.",
  "rede_t": "Rede",
  "wifi_cabo": "Este computador já está conectado por cabo de "
               "rede, então não precisa escolher Wi-Fi aqui. "
               "É só continuar.",
  "wifi_sem_lista": "Não encontrei rede Wi-Fi pra escolher "
                    "aqui. Você pode pular e conectar depois "
                    "nas configurações de rede deste "
                    "computador.",
  "wifi_estado": "Estado da rede: {estado}",
  "conectado": "conectado", "sem_conexao": "sem conexão detectada",
  "wifi_senha": "Senha da rede", "conectar": "Conectar",
  "wifi_conectando": "Conectando em {rede}…",
  "wifi_ok": "Conectado em {rede}.",
  "wifi_erro": "Não consegui conectar. Confira a senha e tente de novo.",
  "update_t": "Atualização de software",
  "update_verificando": "Verificando se há uma versão mais recente…",
  "update_atualizado": "Seu Computador Retrô está atualizado.",
  "update_versao_atual": "Versão instalada: {v}",
  "update_nova": "Há uma versão mais recente disponível.",
  "update_atual_x_nova": "Você está na {atual} e a mais recente é a {nova}.",
  "update_novidades": "O que muda:",
  "atualizar_agora": "Atualizar agora",
  "lembrar_depois": "Lembrar depois",
  "update_sem_internet": "Não consegui verificar se há atualização "
                         "(sem internet, ou o GitHub não respondeu). "
                         "Você pode verificar depois em Ajustes > Atualizações.",
  "update_baixando": "Atualizando… seus jogos, arquivos e "
                     "configurações são preservados, com cópia da "
                     "versão atual.",
  "update_pronto": "Atualizado para a versão {v}.",
  "update_falhou": "A atualização não terminou. Nada foi apagado; "
                   "tente de novo depois em Ajustes > Atualizações.",
  "simulacao": "simulação de teste — nenhuma atualização real",
  "conta_t": "Crie a sua conta",
  "conta_sub": "Esse nome aparece na tela de bloqueio.",
  "nome": "Nome", "senha": "Senha (só números)",
  "senha2": "Confirme a senha",
  "senha_dica": "Pelo menos 4 números. É a senha de desbloqueo "
                "deste computador, guardada de forma segura.",
  "senha_curta": "Use pelo menos 4 números.",
  "senha_difere": "As senhas não são iguais.",
  "nome_vazio": "Escreva um nome.",
  "definir_depois": "Definir depois",
  "aparencia_t": "Aparência",
  "aparencia_sub": "Escolha como o sistema fica. Dá pra mudar depois "
                  "em Ajustes > Aparência.",
  "claro": "Claro", "escuro": "Escuro",
  "ilha_t": "Ilha Dinâmica",
  "ilha_sub": "A pílula preta no topo da tela, que mostra música, "
              "timer e avisos. Dá pra mudar depois em Ajustes > "
              "Ilha Dinâmica.",
  "ilha_com": "Com Ilha Dinâmica", "ilha_sem": "Sem Ilha Dinâmica",
  "resumo_ilha": "Ilha Dinâmica", "ligada": "Ligada",
  "desligada": "Desligada",
  "papel_t": "Papel de parede",
  "papel_sub": "A aurora é o padrão. Toque numa opção pra ver na hora.",
  "pronto_t": "Tudo pronto, {nome}!",
  "pronto_sub": "Seu Computador Retrô está configurado do seu jeito.",
  "comecar": "Começar a usar",
  "resumo_idioma": "Idioma", "resumo_aparencia": "Aparência",
  "resumo_papel": "Papel de parede", "resumo_versao": "Versão",
  "resumo_senha_definida": "Senha de desbloqueo definida",
  "resumo_senha_depois": "Senha de desbloqueo: definir depois",
 },
 "en": {
  "ola": "Hello", "bem_vindo": "Welcome to Computador Retrô",
  "bem_vindo_sub": "Let's set everything up your way in a few steps.",
  "continuar": "Continue", "voltar": "Back", "pular": "Skip",
  "etapa": "Step {n} of {total}",
  "idioma_t": "Language", "idioma_sub": "Choose the system language.",
  "wifi_t": "Wi-Fi",
  "wifi_sub": "Choose your network to connect.",
  "wifi_utm": "Here the internet is shared from the iPad through UTM, "
              "so there is no Wi-Fi network to pick inside the system. "
              "To change networks, use the iPad Settings.",
  "rede_t": "Network",
  "wifi_cabo": "This computer is already connected by network "
               "cable, so there is no Wi-Fi to pick here. "
               "Just continue.",
  "wifi_sem_lista": "I could not find a Wi-Fi network to pick "
                    "here. You can skip and connect later in "
                    "this computer's network settings.",
  "wifi_estado": "Network status: {estado}",
  "conectado": "connected", "sem_conexao": "no connection detected",
  "wifi_senha": "Network password", "conectar": "Connect",
  "wifi_conectando": "Connecting to {rede}…",
  "wifi_ok": "Connected to {rede}.",
  "wifi_erro": "Could not connect. Check the password and try again.",
  "update_t": "Software Update",
  "update_verificando": "Checking for a newer version…",
  "update_atualizado": "Your Computador Retrô is up to date.",
  "update_versao_atual": "Installed version: {v}",
  "update_nova": "A newer version is available.",
  "update_atual_x_nova": "You are on {atual} and the latest is {nova}.",
  "update_novidades": "What's new:",
  "atualizar_agora": "Update now",
  "lembrar_depois": "Remind me later",
  "update_sem_internet": "Could not check for updates (no internet or "
                         "GitHub did not answer). You can check "
                         "later in Settings > Updates.",
  "update_baixando": "Updating… your games, files and settings are "
                     "preserved, with a copy of the current version.",
  "update_pronto": "Updated to version {v}.",
  "update_falhou": "The update did not finish. Nothing was erased; "
                   "try again later in Settings > Updates.",
  "simulacao": "test simulation — no real update",
  "conta_t": "Create your account",
  "conta_sub": "This name shows on the lock screen.",
  "nome": "Name", "senha": "Password (numbers only)",
  "senha2": "Confirm password",
  "senha_dica": "At least 4 numbers. This is this computer's "
                "unlock password, stored safely.",
  "senha_curta": "Use at least 4 numbers.",
  "senha_difere": "Passwords do not match.",
  "nome_vazio": "Type a name.",
  "definir_depois": "Set up later",
  "aparencia_t": "Appearance",
  "aparencia_sub": "Choose how the system looks. You can change it "
                  "later in Settings > Appearance.",
  "claro": "Light", "escuro": "Dark",
  "ilha_t": "Dynamic Island",
  "ilha_sub": "The black pill at the top of the screen, showing "
              "music, timers and alerts. You can change it later in "
              "Settings > Dynamic Island.",
  "ilha_com": "With Dynamic Island", "ilha_sem": "Without Dynamic Island",
  "resumo_ilha": "Dynamic Island", "ligada": "On",
  "desligada": "Off",
  "papel_t": "Wallpaper",
  "papel_sub": "The aurora is the default. Tap an option to preview it.",
  "pronto_t": "All set, {nome}!",
  "pronto_sub": "Your Computador Retrô is set up your way.",
  "comecar": "Start using",
  "resumo_idioma": "Language", "resumo_aparencia": "Appearance",
  "resumo_papel": "Wallpaper", "resumo_versao": "Version",
  "resumo_senha_definida": "Unlock password set",
  "resumo_senha_depois": "Unlock password: set up later",
 },
 "es": {
  "ola": "Hola", "bem_vindo": "Bienvenido a Computador Retrô",
  "bem_vindo_sub": "Vamos a dejar todo a tu manera en pocos pasos.",
  "continuar": "Continuar", "voltar": "Atrás", "pular": "Omitir",
  "etapa": "Paso {n} de {total}",
  "idioma_t": "Idioma", "idioma_sub": "Elige el idioma del sistema.",
  "wifi_t": "Wi-Fi",
  "wifi_sub": "Elige tu red para conectar.",
  "wifi_utm": "Aquí internet viene compartido del iPad por UTM, así "
              "que no hay red Wi-Fi para elegir dentro del sistema. "
              "Para cambiar de red, usa los Ajustes del iPad.",
  "rede_t": "Red",
  "wifi_cabo": "Este computador ya está conectado por cable de "
               "red, así que no hay Wi-Fi para elegir aquí. "
               "Solo continúa.",
  "wifi_sem_lista": "No encontré una red Wi-Fi para elegir "
                    "aquí. Puedes omitir y conectar después "
                    "en los ajustes de red de este "
                    "computador.",
  "wifi_estado": "Estado de la red: {estado}",
  "conectado": "conectado", "sem_conexao": "sin conexión detectada",
  "wifi_senha": "Contraseña de la red", "conectar": "Conectar",
  "wifi_conectando": "Conectando a {rede}…",
  "wifi_ok": "Conectado a {rede}.",
  "wifi_erro": "No pude conectar. Revisa la contraseña e inténtalo otra vez.",
  "update_t": "Actualización de software",
  "update_verificando": "Comprobando si hay una versión más reciente…",
  "update_atualizado": "Tu Computador Retrô está actualizado.",
  "update_versao_atual": "Versión instalada: {v}",
  "update_nova": "Hay una versión más reciente disponible.",
  "update_atual_x_nova": "Estás en la {atual} y la más reciente es la {nova}.",
  "update_novidades": "Novedades:",
  "atualizar_agora": "Actualizar ahora",
  "lembrar_depois": "Recordar después",
  "update_sem_internet": "No pude comprobar si hay actualización (sin "
                         "internet, o GitHub no respondió). Puedes "
                         "comprobarlo después en Ajustes > Actualizaciones.",
  "update_baixando": "Actualizando… tus juegos, archivos y ajustes se "
                     "conservan, con copia de la versión actual.",
  "update_pronto": "Actualizado a la versión {v}.",
  "update_falhou": "La actualización no terminó. Nada se borró; "
                   "inténtalo después en Ajustes > Actualizaciones.",
  "simulacao": "simulación de prueba — ninguna actualización real",
  "conta_t": "Crea tu cuenta",
  "conta_sub": "Este nombre aparece en la pantalla de bloqueo.",
  "nome": "Nombre", "senha": "Contraseña (solo números)",
  "senha2": "Confirma la contraseña",
  "senha_dica": "Al menos 4 números. Es la contraseña de "
                "desbloqueo de este computador, guardada de "
                "forma segura.",
  "senha_curta": "Usa al menos 4 números.",
  "senha_difere": "Las contraseñas no coinciden.",
  "nome_vazio": "Escribe un nombre.",
  "definir_depois": "Definir después",
  "aparencia_t": "Apariencia",
  "aparencia_sub": "Elige cómo se ve el sistema. Puedes cambiarlo "
                  "después en Ajustes > Apariencia.",
  "claro": "Claro", "escuro": "Oscuro",
  "ilha_t": "Isla Dinámica",
  "ilha_sub": "La píldora negra en la parte superior, que muestra "
              "música, temporizador y avisos. Puedes cambiarlo "
              "después en Ajustes > Isla Dinámica.",
  "ilha_com": "Con Isla Dinámica", "ilha_sem": "Sin Isla Dinámica",
  "resumo_ilha": "Isla Dinámica", "ligada": "Activada",
  "desligada": "Desactivada",
  "papel_t": "Fondo de pantalla",
  "papel_sub": "La aurora es el predeterminado. Toca una opción para verla.",
  "pronto_t": "¡Todo listo, {nome}!",
  "pronto_sub": "Tu Computador Retrô está configurado a tu manera.",
  "comecar": "Empezar a usar",
  "resumo_idioma": "Idioma", "resumo_aparencia": "Apariencia",
  "resumo_papel": "Fondo de pantalla", "resumo_versao": "Versión",
  "resumo_senha_definida": "Contraseña de desbloqueo definida",
  "resumo_senha_depois": "Contraseña de desbloqueo: definir después",
 },
}

ETAPAS = ["boas_vindas", "idioma", "wifi", "atualizacao", "conta",
          "aparencia", "ilha", "papel", "pronto"]


# ---------------------------------------------------------------- config
def ler_config():
    try:
        from configuracoes import ler_json_seguro
        dados = ler_json_seguro(CONFIG, {})
    except Exception:
        dados = {}
    return dados if isinstance(dados, dict) else {}


def salvar_config(dados):
    from configuracoes import salvar_json_atomico
    salvar_json_atomico(CONFIG, dados, indent=2)


def ler_bloqueio():
    if configuracoes:
        return configuracoes.ler_bloqueio()
    return {"nome": "Gustavo", "papel_parede": ""}


def salvar_bloqueio(cfg):
    if configuracoes:
        configuracoes.salvar_bloqueio(cfg)


def versao_local():
    for caminho in (os.path.join(PROJ, "version.json"),
                    os.path.expanduser("~/computador-retro/version.json")):
        try:
            with open(caminho, encoding="utf-8") as f:
                return str(json.load(f)["versao"])
        except Exception:
            continue
    return "0.0.0"


def _partes(v):
    p = [int(x) for x in str(v).strip().lstrip("v").split(".")
         if x.isdigit()]
    return p + [0] * (3 - len(p))


def verificar_update(cfg, simulada=""):
    """Verificação real, igual à do atualizar-sistema.sh: lê o
    version.json do repositório e compara. Retorna dict com
    estado: atualizado | nova | sem_conexao."""
    local = versao_local()
    if simulada:
        return {"estado": "nova" if _partes(simulada) > _partes(local)
                else "atualizado",
                "local": local, "remota": simulada,
                "novidades": ["Tela de atualização na configuração "
                              "inicial, igual à do MacBook",
                              "Correções e polimentos do visual"],
                "simulada": True}
    repo = cfg.get("repositorio") or REPO_PADRAO
    branch = cfg.get("branch") or "main"
    url = f"https://raw.githubusercontent.com/{repo}/{branch}/version.json"
    try:
        import urllib.request
        req = urllib.request.Request(
            url, headers={"User-Agent": "Computador-Retro"})
        with urllib.request.urlopen(req, timeout=10) as r:
            dados = json.loads(r.read().decode("utf-8"))
        remota = str(dados["versao"])
    except Exception:
        return {"estado": "sem_conexao", "local": local, "remota": "",
                "novidades": [], "simulada": False}
    estado = "nova" if _partes(remota) > _partes(local) else "atualizado"
    novidades = [str(n) for n in dados.get("novidades") or []][:4]
    # grava o mesmo status que Ajustes > Atualizações lê
    try:
        os.makedirs(CONF_DIR, exist_ok=True)
        with open(STATUS_UPDATE, "w", encoding="utf-8") as f:
            json.dump({
                "ultima_verificacao":
                    datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "versao_local": local, "versao_remota": remota,
                "resultado": "versao-nova-disponivel"
                             if estado == "nova" else "atualizado",
            }, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
    return {"estado": estado, "local": local, "remota": remota,
            "novidades": novidades, "simulada": False}


# ---------------------------------------------------------------- rede
def _no_utm():
    # Ambiente MEDIDO (mesma prova dos Ajustes): so chama de
    # UTM com virtualizacao QEMU/UTM detectada. No PC real a
    # etapa de rede nunca fala de iPad/UTM (2026-12-26).
    try:
        r = subprocess.run(["systemd-detect-virt"],
                           capture_output=True, text=True,
                           timeout=3)
        if (r.stdout or "").strip().lower() in ("qemu", "kvm"):
            return True
    except Exception:
        pass
    for nome in ("product_name", "sys_vendor", "board_name",
                 "board_vendor"):
        try:
            with open(os.path.join("/sys/class/dmi/id", nome),
                      encoding="utf-8", errors="ignore") as f:
                texto = f.read().strip().lower()
        except Exception:
            continue
        if "qemu" in texto or "utm" in texto:
            return True
    return False


def estado_rede():
    try:
        r = subprocess.run(["ip", "route", "show", "default"],
                           capture_output=True, text=True, timeout=4)
        return bool((r.stdout or "").strip())
    except Exception:
        return False


def redes_wifi():
    """Redes reais via nmcli; [] quando não há Wi-Fi de verdade
    (UTM entrega rede compartilhada, sem interface Wi-Fi)."""
    if not shutil.which("nmcli"):
        return []
    try:
        r = subprocess.run(
            ["nmcli", "-t", "-f", "SSID,SIGNAL,SECURITY,IN-USE",
             "dev", "wifi", "list", "--rescan", "no"],
            capture_output=True, text=True, timeout=12)
        redes, vistas = [], set()
        for linha in (r.stdout or "").splitlines():
            partes = linha.replace("\\:", "\x00").split(":")
            if len(partes) < 4:
                continue
            ssid = partes[0].replace("\x00", ":").strip()
            if not ssid or ssid in vistas:
                continue
            vistas.add(ssid)
            try:
                sinal = int(partes[1])
            except Exception:
                sinal = 0
            redes.append({"ssid": ssid, "sinal": sinal,
                          "segura": bool(partes[2].strip()),
                          "conectada": partes[3].strip() == "*"})
        return sorted(redes, key=lambda x: -x["sinal"])[:6]
    except Exception:
        return []


def conectar_wifi(ssid, senha):
    cmd = ["nmcli", "dev", "wifi", "connect", ssid]
    if senha:
        cmd += ["password", senha]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=45)
        return r.returncode == 0
    except Exception:
        return False


# ---------------------------------------------------------------- papeis
def _gradiente(caminho, topo, base, brilhos):
    from PIL import Image, ImageDraw, ImageFilter
    w, h = 1920, 1200
    # degradê numa tirinha de 1px esticada e brilhos desenhados
    # pequenos e ampliados: mesmo visual, gerar os papéis novos
    # caiu de segundos pra quase nada (2026-12-21, galeria dos
    # Ajustes gera os que faltam ao abrir)
    tira = Image.new("RGB", (1, h))
    td = ImageDraw.Draw(tira)
    for y in range(h):
        t = y / (h - 1)
        td.point((0, y),
                 fill=tuple(round(topo[i] + (base[i] - topo[i]) * t)
                            for i in range(3)))
    img = tira.resize((w, h))
    camada = Image.new("RGB", (w // 4, h // 4), (0, 0, 0))
    dc = ImageDraw.Draw(camada)
    for (cx, cy, raio, cor) in brilhos:
        dc.ellipse([(cx - raio) // 4, (cy - raio) // 4,
                    (cx + raio) // 4, (cy + raio) // 4], fill=cor)
    camada = camada.filter(
        ImageFilter.GaussianBlur(45)).resize((w, h), Image.BILINEAR)
    from PIL import ImageChops
    img = ImageChops.screen(img, camada)
    img.save(caminho, quality=90)
    return caminho


def papeis_disponiveis():
    """Aurora do Gustavo (padrão) + opções reais em ~/Pictures."""
    opcoes = []
    aurora = None
    try:
        from configuracoes import aurora_hq
        _hq = aurora_hq()
    except Exception:
        _hq = os.path.join(PROJ, "assets/papel-de-parede-aurora-1890.jpg")
    from configuracoes import pasta_usuario as _pasta_img
    for caminho in (_hq,
                    _pasta_img("imagens", "papel-de-parede-aurora.jpg"),
                    os.path.join(HOME, "Pictures/papel-de-parede-aurora.jpg"),
                    os.path.join(PROJ, "assets/papel-de-parede-aurora.jpg")):
        if os.path.isfile(caminho):
            aurora = caminho
            break
    if aurora:
        opcoes.append(("Aurora", aurora))
    pasta = _pasta_img("imagens", "computador-retro-papeis")
    modelos = [
        ("Maré azul", "mare-azul.jpg", (6, 24, 64), (4, 90, 120),
         [(420, 260, 520, (10, 60, 110)), (1560, 880, 620, (0, 70, 90))]),
        ("Pôr do sol", "por-do-sol.jpg", (38, 16, 66), (150, 52, 40),
         [(960, 980, 640, (120, 50, 10)), (300, 200, 420, (60, 20, 80))]),
        ("Grafite", "grafite.jpg", (16, 16, 22), (52, 54, 66),
         [(1500, 240, 560, (30, 32, 44)), (360, 940, 500, (22, 24, 34))]),
        ("Violeta", "violeta.jpg", (26, 10, 58), (84, 30, 120),
         [(480, 300, 560, (70, 24, 110)), (1520, 920, 600, (40, 16, 90))]),
        ("Floresta", "floresta.jpg", (6, 34, 30), (10, 78, 58),
         [(420, 880, 600, (8, 70, 44)), (1560, 260, 520, (6, 52, 60))]),
        ("Meia-noite", "meia-noite.jpg", (4, 8, 26), (14, 26, 58),
         [(960, 240, 640, (10, 26, 70)), (300, 980, 480, (8, 18, 48))]),
        ("Amanhecer rosa", "amanhecer-rosa.jpg", (58, 22, 62),
         (168, 84, 92),
         [(960, 1020, 660, (150, 70, 60)), (340, 240, 460, (80, 30, 80))]),
    ]
    try:
        os.makedirs(pasta, exist_ok=True)
        for nome, arquivo, topo, base, brilhos in modelos:
            caminho = os.path.join(pasta, arquivo)
            if not os.path.isfile(caminho):
                _gradiente(caminho, topo, base, brilhos)
            opcoes.append((nome, caminho))
    except Exception:
        pass
    return opcoes


def aplicar_papel(caminho):
    """Salva nos dois lugares que o sistema lê e aplica no desktop."""
    cfg = ler_config(); cfg["papel_parede"] = caminho
    salvar_config(cfg)
    bloq = ler_bloqueio(); bloq["papel_parede"] = caminho
    salvar_bloqueio(bloq)
    # monitor real (HDMI-1) e todas as areas: antes so monitor0/
    # monitor1/Virtual-1 na area 0, o desktop do PC nao mudava
    try:
        from configuracoes import aplicar_papel_xfconf
        aplicar_papel_xfconf(caminho)
    except Exception:
        pass


# ---------------------------------------------------------------- desenho
_FONTES = {}


def fonte(peso, px):
    chave = (peso, px)
    if chave not in _FONTES:
        from PIL import ImageFont
        f = None
        for fp in (f"/usr/share/fonts/truetype/noto/NotoSans-{peso}.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            try:
                f = ImageFont.truetype(fp, px)
                break
            except Exception:
                pass
        _FONTES[chave] = f
    return _FONTES[chave]


def _rgb(cor):
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))


class Assistente(tk.Tk):
    def __init__(self, primeira_vez=False, reabrir=False, etapa=0,
                 simular_update=""):
        super().__init__()
        # Nasce escondida (2026-12-26, mesmo flash azul da
        # Biblioteca): mapeava com o canvas navy vazio e o
        # desenhar() so vinha 150ms depois do mainloop. Quem
        # chama desenha e deiconify (ver main()).
        self.withdraw()
        self.primeira_vez = primeira_vez
        self.reabrir = reabrir
        self.simular_update = simular_update
        self.cfg = ler_config()
        self.bloq = ler_bloqueio()
        self.idioma = self.cfg.get("idioma") or "pt-BR"
        if self.idioma not in T:
            self.idioma = "pt-BR"
        self.aparencia = self.cfg.get("aparencia") or "claro"
        self.ilha = self.cfg.get("ilha_dinamica", True) is not False
        self._valores = {}
        self.nome = self.bloq.get("nome") or "Gustavo"
        self.senha_definida = bool(self.cfg.get("codigo_hash"))
        self.papeis = papeis_disponiveis()
        papel_atual = (self.bloq.get("papel_parede")
                       or self.cfg.get("papel_parede") or "")
        self.papel_idx = 0
        for i, (_n, caminho) in enumerate(self.papeis):
            if caminho == papel_atual:
                self.papel_idx = i
        self.etapa = max(0, min(etapa, len(ETAPAS) - 1))
        self.regioes = []          # (x0,y0,x1,y1,acao)
        self.entradas = []
        self.erro = ""
        self.update_info = None    # resultado da verificação
        self.update_estado = "verificando"
        self.update_log = ""
        self.wifi_lista = None
        self.wifi_sel = None
        self.wifi_msg = ""
        self._foto = None
        self._bg_cache = {}
        self._hover = None        # retangulo sob o mouse
        self._apertado = None     # retangulo pressionado
        self._campo_focado = None
        self._mini_cache = {}
        self._sombra_cache = {}
        self.title("Configuração Inicial")
        # tela cheia de verdade mesmo sem gerenciador de janelas
        # (UTM/Xvfb): geometria explícita no tamanho da tela
        self.geometry(f"{self.winfo_screenwidth()}x"
                      f"{self.winfo_screenheight()}+0+0")
        self.attributes("-fullscreen", True)
        self.configure(bg="#06121f")
        self.canvas = tk.Canvas(self, highlightthickness=0, bg="#06121f")
        self.canvas.pack(fill="both", expand=True)
        self.configure(cursor="left_ptr")
        self.canvas.configure(cursor="left_ptr")
        self.canvas.bind("<Motion>", self._mover)
        self.canvas.bind("<ButtonPress-1>", self._pressionar)
        self.canvas.bind("<ButtonRelease-1>", self._soltar)
        self.after(250, self.focus_force)
        self.bind("<Return>", lambda e: self._enter())
        self.bind_all("<Escape>", lambda e: self._esc())
        self._tick_relogio()

    # ---------- textos / tema
    def t(self, chave, **kw):
        texto = T[self.idioma].get(chave) or T["pt-BR"].get(chave, chave)
        return texto.format(**kw) if kw else texto

    @property
    def escuro(self):
        return self.aparencia == "escuro"

    def cores(self):
        if self.escuro:
            return {"cartao": (28, 28, 32, 255), "txt": "#f5f5f7",
                    "sub": "#aeaeb8", "linha": (64, 64, 72, 255),
                    "campo": "#2c2c30", "opcao": (46, 46, 54, 255),
                    "opcao_hover": (58, 58, 68, 255),
                    "opcao_sel": (22, 54, 88, 255),
                    "cartao_topo": (40, 40, 48), "cartao_base": (24, 24, 29)}
        return {"cartao": (250, 250, 252, 255), "txt": "#1d1d1f",
                "sub": "#6e6e73", "linha": (216, 216, 224, 255),
                "campo": "#ffffff", "opcao": (238, 238, 243, 255),
                "opcao_hover": (228, 228, 236, 255),
                "opcao_sel": (212, 231, 250, 255),
                "cartao_topo": (255, 255, 255), "cartao_base": (241, 241, 246)}

    # ---------- fundo
    def _fundo(self, w, h):
        caminho = (self.papeis[self.papel_idx][1]
                   if self.papeis else None)
        chave = (caminho, w, h)
        if chave in self._bg_cache:
            return self._bg_cache[chave].copy()
        from PIL import Image, ImageFilter
        img = None
        if caminho and os.path.isfile(caminho):
            try:
                img = Image.open(caminho).convert("RGB")
                escala = max(w / img.width, h / img.height)
                img = img.resize((int(img.width * escala) + 1,
                                  int(img.height * escala) + 1),
                                 Image.LANCZOS)
                x = (img.width - w) // 2; y = (img.height - h) // 2
                img = img.crop((x, y, x + w, y + h))
                img = img.filter(ImageFilter.GaussianBlur(6))
                img = Image.blend(img, Image.new("RGB", (w, h), (2, 6, 16)),
                                  0.28)
            except Exception:
                img = None
        if img is None:
            img = Image.new("RGB", (w, h), (8, 18, 38))
        self._bg_cache = {chave: img}
        return img.copy()

    # ---------- desenho principal
    def desenhar(self):
        from PIL import Image, ImageDraw, ImageFilter, ImageTk
        w = max(self.winfo_screenwidth(), 900)
        h = max(self.winfo_screenheight(), 640)
        for nome_campo in ("nome", "senha", "senha2", "wifi_senha"):
            entrada = getattr(self, "_entrada_" + nome_campo, None)
            if entrada is not None:
                try:
                    self._valores[nome_campo] = entrada.get()
                except Exception:
                    pass
        for e in self.entradas:
            e.destroy()
        self.entradas = []
        self.regioes = []
        self.canvas.delete("all")
        img = self._fundo(w, h).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        cor = self.cores()

        # barra superior escura translúcida (sem faixa branca),
        # Ilha fechada preta no centro, relógio real à direita
        for yy in range(46):
            t_barra = yy / 45
            d.line([0, yy, w, yy], fill=(
                round(12 + (5 - 12) * t_barra),
                round(18 + (8 - 18) * t_barra),
                round(30 + (16 - 30) * t_barra), 255))
        d.line([0, 46, w, 46], fill=(120, 140, 165, 255))
        d.text((28, 23), "Computador Retrô", font=fonte("Bold", 17),
               fill=(255, 255, 255, 240), anchor="lm")
        agora = datetime.datetime.now()
        dias = {"pt-BR": ("seg.", "ter.", "qua.", "qui.", "sex.",
                          "sáb.", "dom."),
                "en": ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"),
                "es": ("lun.", "mar.", "mié.", "jue.", "vie.",
                       "sáb.", "dom.")}
        meses = {"pt-BR": ("jan.", "fev.", "mar.", "abr.", "mai.",
                           "jun.", "jul.", "ago.", "set.", "out.",
                           "nov.", "dez."),
                 "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
                        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
                 "es": ("ene.", "feb.", "mar.", "abr.", "may.",
                        "jun.", "jul.", "ago.", "sept.", "oct.",
                        "nov.", "dic.")}
        if self.idioma == "en":
            data_txt = (f"{dias['en'][agora.weekday()]} "
                        f"{meses['en'][agora.month - 1]} {agora.day}")
        else:
            data_txt = (f"{dias[self.idioma][agora.weekday()]} "
                        f"{agora.day} de "
                        f"{meses[self.idioma][agora.month - 1]}")
        d.text((w - 28, 23),
               data_txt + "   " + agora.strftime("%H:%M"),
               font=fonte("SemiBold", 17), fill=(255, 255, 255, 240),
               anchor="rm")
        if self.ilha:
            ilha_w, ilha_h = 210, 34
            d.rounded_rectangle([w / 2 - ilha_w / 2, 6,
                                 w / 2 + ilha_w / 2, 6 + ilha_h],
                                radius=ilha_h / 2, fill=(0, 0, 0, 255),
                                outline=(74, 78, 88, 255), width=1)

        # cartão de vidro bem arredondado
        cw, ch = min(980, w - 140), min(790, h - 190)
        x0, y0 = (w - cw) // 2, (h - ch) // 2 + 16
        x1, y1 = x0 + cw, y0 + ch
        chave_sombra = (w, h, x0, y0, x1, y1)
        if chave_sombra not in self._sombra_cache:
            sombra = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(sombra).rounded_rectangle(
                [x0, y0 + 16, x1, y1 + 16], radius=44,
                fill=(0, 0, 0, 115))
            self._sombra_cache = {
                chave_sombra: sombra.filter(ImageFilter.GaussianBlur(24))}
        img.alpha_composite(self._sombra_cache[chave_sombra])
        self._degrade(img, [x0, y0, x1, y1], 44,
                      cor["cartao_topo"], cor["cartao_base"])
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([x0, y0, x1, y1], radius=44,
                            outline=(224, 226, 233, 255)
                            if not self.escuro else (72, 72, 82, 255),
                            width=1)
        d.line([x0 + 44, y0 + 1, x1 - 44, y0 + 1],
               fill=(255, 255, 255, 255) if not self.escuro
               else (92, 92, 104, 255))
        self.cartao = (x0, y0, x1, y1)
        cx = w // 2

        if True:
            # fechar SEMPRE visivel (correcao 2026-12-26: no PC
            # real a janela prendeu sem saida no primeiro uso;
            # fechar nao marca concluido, volta no proximo login)
            fx, fy = x1 - 40, y0 + 40
            hover_fechar = self._estado(fx - 18, fy - 18, fx + 18, fy + 18)
            d.ellipse([fx - 15, fy - 15, fx + 15, fy + 15],
                      fill=(255, 59, 48, 255) if hover_fechar
                      else cor["opcao"])
            cor_x = (255, 255, 255) if hover_fechar else _rgb(cor["sub"])
            d.line([fx - 5, fy - 5, fx + 5, fy + 5], fill=cor_x, width=3)
            d.line([fx + 5, fy - 5, fx - 5, fy + 5], fill=cor_x, width=3)
            self._regiao(fx - 18, fy - 18, fx + 18, fy + 18, self.destroy)

        etapa = ETAPAS[self.etapa]
        desenhar_etapa = getattr(self, "_etapa_" + etapa)
        desenhar_etapa(d, img, cx, x0, y0, x1, y1, cor)

        # progresso estilo Mac: pontinhos + "Etapa X de Y"
        total = len(ETAPAS)
        py = y1 - 122
        largura = (total - 1) * 22
        d.rounded_rectangle([cx - largura / 2 - 11, py - 2,
                             cx + largura / 2 + 11, py + 2], radius=2,
                            fill=cor["linha"])
        for i in range(total):
            px = cx - largura / 2 + i * 22
            if i == self.etapa:
                d.rounded_rectangle([px - 11, py - 4, px + 11, py + 4],
                                    radius=4, fill=_rgb("#0a84ff"))
            else:
                preench = _rgb("#0a84ff") if i < self.etapa else \
                    (150, 150, 160)
                d.ellipse([px - 4, py - 4, px + 4, py + 4],
                          fill=preench + (255,))
        d.text((cx, py + 26),
               self.t("etapa", n=self.etapa + 1, total=total),
               font=fonte("Regular", 15), fill=_rgb(cor["sub"]),
               anchor="mm")

        self._botoes(d, x0, y1, x1, cor)
        if self.erro:
            f_erro = fonte("SemiBold", 17)
            tw_erro = d.textlength(self.erro, font=f_erro)
            d.rounded_rectangle(
                [cx - tw_erro / 2 - 22, y1 - 186,
                 cx + tw_erro / 2 + 22, y1 - 146], radius=20,
                fill=(255, 233, 231, 255) if not self.escuro
                else (76, 34, 36, 255),
                outline=(255, 170, 165, 255), width=1)
            d.text((cx, y1 - 166), self.erro, font=f_erro,
                   fill=_rgb("#ff3b30"), anchor="mm")
        if self.simular_update and etapa == "atualizacao":
            f_sim = fonte("SemiBold", 14)
            tw_sim = d.textlength(self.t("simulacao"), font=f_sim)
            d.rounded_rectangle(
                [cx - tw_sim / 2 - 18, y0 + 16,
                 cx + tw_sim / 2 + 18, y0 + 46], radius=15,
                fill=(255, 243, 222, 255) if not self.escuro
                else (76, 56, 24, 255),
                outline=(255, 205, 140, 255), width=1)
            d.text((cx, y0 + 31), self.t("simulacao"), font=f_sim,
                   fill=_rgb("#ff9f0a"), anchor="mm")

        self._foto = ImageTk.PhotoImage(img.convert("RGB"))
        self.canvas.create_image(0, 0, anchor="nw", image=self._foto)
        for entrada, ex, ey, ew, eh in getattr(self, "_campos", []):
            self.canvas.create_window(ex, ey, window=entrada,
                                      width=ew, height=eh)
        self._campos = []
        if self.entradas:
            alvo = getattr(self, "_entrada_" + str(self._campo_focado),
                           None)
            if alvo not in self.entradas:
                alvo = self.entradas[0]
            try:
                alvo.focus_set()
                alvo.icursor("end")
            except Exception:
                pass

    def _regiao(self, x0, y0, x1, y1, acao):
        self.regioes.append((x0, y0, x1, y1, acao))

    def _estado(self, x0, y0, x1, y1):
        # True se o retangulo esta sob o mouse ou pressionado
        caixa = (round(x0), round(y0), round(x1), round(y1))
        return caixa in (self._hover, self._apertado)

    def _degrade(self, img, caixa, raio, topo, base):
        from PIL import Image, ImageDraw
        x0, y0, x1, y1 = [int(v) for v in caixa]
        alt = max(y1 - y0, 1)
        tira = Image.new("RGB", (1, alt))
        td = ImageDraw.Draw(tira)
        for yy in range(alt):
            t = yy / max(alt - 1, 1)
            td.point((0, yy), fill=tuple(
                round(topo[i] + (base[i] - topo[i]) * t)
                for i in range(3)))
        bloco = tira.resize((max(x1 - x0, 1), alt)).convert("RGBA")
        mascara = Image.new("L", bloco.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            [0, 0, bloco.width - 1, bloco.height - 1], radius=raio,
            fill=255)
        img.paste(bloco, (x0, y0), mascara)

    def _sombra_suave(self, d, caixa, raio):
        # cores ja misturadas com o fundo: neste PIL, desenhar com
        # alpha substitui o pixel em vez de misturar
        x0, y0, x1, y1 = caixa
        tons = ((16, 16, 20), (19, 19, 24), (22, 22, 28)) \
            if self.escuro else \
            ((219, 221, 230), (228, 230, 237), (235, 237, 242))
        for i, tom in enumerate(tons):
            d.rounded_rectangle(
                [x0 - i, y0 + 3 + i * 2, x1 + i, y1 + 3 + i * 2],
                radius=raio + i, fill=tom + (255,))

    def _truncar(self, d, texto, f, largura):
        if d.textlength(texto, font=f) <= largura:
            return texto
        while texto and d.textlength(texto + "…", font=f) > largura:
            texto = texto[:-1]
        return texto + "…"

    def _visto(self, d, mx, my, raio=15):
        d.ellipse([mx - raio - 2, my - raio - 1, mx + raio + 2,
                   my + raio + 3],
                  fill=(16, 16, 20, 255) if self.escuro
                  else (214, 216, 225, 255))
        d.ellipse([mx - raio, my - raio, mx + raio, my + raio],
                  fill=_rgb("#0a84ff") + (255,),
                  outline=(255, 255, 255, 235), width=2)
        d.line([mx - 6, my, mx - 1, my + 6], fill=(255, 255, 255),
               width=3)
        d.line([mx - 1, my + 6, mx + 7, my - 6],
               fill=(255, 255, 255), width=3)

    def _miniatura(self, caminho, largura, altura):
        chave = (caminho, largura, altura)
        if chave not in self._mini_cache:
            from PIL import Image
            mini = Image.open(caminho).convert("RGB")
            escala = max(largura / mini.width, altura / mini.height)
            mini = mini.resize((int(mini.width * escala) + 1,
                                int(mini.height * escala) + 1),
                               Image.LANCZOS)
            mx = (mini.width - largura) // 2
            my = (mini.height - altura) // 2
            self._mini_cache[chave] = mini.crop(
                (mx, my, mx + largura, my + altura))
        return self._mini_cache[chave].copy()

    def _botao(self, d, x, y, texto, acao, principal=False,
               cor=None, ancora="centro", ativo=True):
        cor = cor or self.cores()
        f = fonte("SemiBold", 19)
        tw = d.textlength(texto, font=f)
        seta = 0
        if principal and texto == self.t("continuar"):
            seta = 1
        elif texto == self.t("voltar"):
            seta = -1
        bw, bh = tw + 56 + (22 if seta else 0), 50
        if ancora == "direita":
            x0 = x - bw
        elif ancora == "esquerda":
            x0 = x
        else:
            x0 = x - bw / 2
        y0 = y - bh / 2
        estado = self._estado(x0, y0, x0 + bw, y0 + bh)
        apertado = (round(x0), round(y0), round(x0 + bw),
                    round(y0 + bh)) == self._apertado
        self._sombra_suave(d, [x0, y0, x0 + bw, y0 + bh], 25)
        if principal:
            if not ativo:
                topo_b, base_b = (168, 178, 192), (146, 156, 172)
            elif apertado:
                topo_b, base_b = (0, 104, 214), (0, 92, 196)
            elif estado:
                topo_b, base_b = (64, 156, 255), (10, 132, 255)
            else:
                topo_b, base_b = (38, 142, 255), (0, 118, 240)
            # degrade so do botao, recortado na pilula
            from PIL import Image as _Img, ImageDraw as _IDr
            bloco = _Img.new("RGBA", (int(bw), int(bh)), (0, 0, 0, 0))
            bd = _IDr.Draw(bloco)
            for yy in range(int(bh)):
                t = yy / max(bh - 1, 1)
                bd.line([0, yy, bw, yy], fill=tuple(
                    round(topo_b[i] + (base_b[i] - topo_b[i]) * t)
                    for i in range(3)) + (255,))
            masc = _Img.new("L", bloco.size, 0)
            _IDr.Draw(masc).rounded_rectangle(
                [0, 0, bloco.width - 1, bloco.height - 1], radius=25,
                fill=255)
            d._image.paste(bloco, (int(x0), int(y0)), masc)
            d = _IDr.Draw(d._image, "RGBA")
            d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=25,
                                outline=(255, 255, 255, 90), width=1)
            cor_texto = (255, 255, 255)
        else:
            d.rounded_rectangle(
                [x0, y0, x0 + bw, y0 + bh], radius=25,
                fill=cor["opcao_hover"] if estado else cor["opcao"],
                outline=cor["linha"], width=1)
            cor_texto = _rgb(cor["txt"])
        tx = x0 + bw / 2 - (11 if seta > 0 else -11 if seta < 0 else 0)
        d.text((tx, y), texto, font=f, fill=cor_texto, anchor="mm")
        if seta:
            sx = x0 + bw - 30 if seta > 0 else x0 + 30
            d.line([sx - 4 * seta, y - 7, sx + 4 * seta, y],
                   fill=cor_texto, width=3)
            d.line([sx + 4 * seta, y, sx - 4 * seta, y + 7],
                   fill=cor_texto, width=3)
        if ativo:
            self._regiao(x0, y0, x0 + bw, y0 + bh, acao)
        return bw

    def _botoes(self, d, x0, y1, x1, cor):
        etapa = ETAPAS[self.etapa]
        by = y1 - 52
        if self.etapa > 0 and etapa != "pronto":
            self._botao(d, x0 + 44, by, self.t("voltar"), self._voltar,
                        cor=cor, ancora="esquerda")
        # botão principal / pular por etapa
        if etapa == "boas_vindas":
            self._botao(d, x1 - 44, by, self.t("continuar"),
                        self._avancar, principal=True, cor=cor,
                        ancora="direita")
        elif etapa == "wifi":
            if self.wifi_lista:
                self._botao(d, x1 - 44, by, self.t("continuar"),
                            self._avancar, principal=True, cor=cor,
                            ancora="direita")
                self._botao(d, x1 - 44 - 190, by, self.t("pular"),
                            self._avancar, cor=cor, ancora="direita")
            else:
                self._botao(d, x1 - 44, by, self.t("continuar"),
                            self._avancar, principal=True, cor=cor,
                            ancora="direita")
        elif etapa == "atualizacao":
            info = self.update_info or {}
            if self.update_estado == "verificando":
                self._botao(d, x1 - 44, by, self.t("continuar"),
                            self._avancar, cor=cor, ancora="direita")
            elif self.update_estado == "atualizando":
                pass  # sem botão enquanto atualiza de verdade
            elif info.get("estado") == "nova" and \
                    self.update_estado != "atualizado":
                self._botao(d, x1 - 44, by, self.t("atualizar_agora"),
                            self._atualizar_agora, principal=True,
                            cor=cor, ancora="direita")
                self._botao(d, x1 - 44 - 250, by,
                            self.t("lembrar_depois"), self._avancar,
                            cor=cor, ancora="direita")
            else:
                self._botao(d, x1 - 44, by, self.t("continuar"),
                            self._avancar, principal=True, cor=cor,
                            ancora="direita")
        elif etapa == "conta":
            self._botao(d, x1 - 44, by, self.t("continuar"),
                        self._conta_continuar, principal=True, cor=cor,
                        ancora="direita")
            self._botao(d, x1 - 44 - 190, by, self.t("definir_depois"),
                        self._conta_depois, cor=cor, ancora="direita")
        elif etapa == "pronto":
            self._botao(d, (x0 + x1) / 2, by, self.t("comecar"),
                        self._concluir, principal=True, cor=cor)
        else:
            self._botao(d, x1 - 44, by, self.t("continuar"),
                        self._avancar, principal=True, cor=cor,
                        ancora="direita")

    def _titulo(self, d, cx, y, titulo, subtitulo, cor):
        d.text((cx, y), titulo, font=fonte("Bold", 40),
               fill=_rgb(cor["txt"]), anchor="mm")
        if subtitulo:
            self._texto_quebrado(d, cx, y + 52, subtitulo,
                                 fonte("Regular", 19), cor["sub"], 760)

    def _texto_quebrado(self, d, cx, y, texto, f, cor, largura_max):
        palavras, linhas, atual = texto.split(), [], ""
        for palavra in palavras:
            teste = (atual + " " + palavra).strip()
            if d.textlength(teste, font=f) <= largura_max or not atual:
                atual = teste
            else:
                linhas.append(atual); atual = palavra
        if atual:
            linhas.append(atual)
        for i, linha in enumerate(linhas):
            d.text((cx, y + i * 27), linha, font=f, fill=_rgb(cor),
                   anchor="mm")
        return y + len(linhas) * 27

    def _icone_circulo(self, d, cx, cy, raio, cor_fundo, desenhar):
        from PIL import Image, ImageDraw
        ss = 3
        lado = int(raio * 2 * ss)
        disco = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        dd = ImageDraw.Draw(disco)
        base = _rgb(cor_fundo)
        claro = tuple(min(255, round(c + (255 - c) * 0.34)) for c in base)
        escuro = tuple(round(c * 0.82) for c in base)
        for yy in range(lado):
            t = yy / max(lado - 1, 1)
            dd.line([0, yy, lado, yy], fill=tuple(
                round(claro[i] + (escuro[i] - claro[i]) * t)
                for i in range(3)) + (255,))
        mascara = Image.new("L", (lado, lado), 0)
        ImageDraw.Draw(mascara).ellipse([0, 0, lado - 1, lado - 1],
                                        fill=255)
        disco.putalpha(mascara)
        disco = disco.resize((int(raio * 2), int(raio * 2)),
                             Image.LANCZOS)
        # sombra macia + disco
        d.ellipse([cx - raio, cy - raio + 5, cx + raio, cy + raio + 5],
                  fill=(14, 14, 18, 255) if self.escuro
                  else (216, 218, 227, 255))
        d._image.alpha_composite(disco, (int(cx - raio), int(cy - raio)))
        d2 = ImageDraw.Draw(d._image, "RGBA")
        d2.ellipse([cx - raio, cy - raio, cx + raio, cy + raio],
                   outline=(255, 255, 255, 70), width=1)
        desenhar(d2, cx, cy, raio)
        return d2

    # ---------- etapas
    def _etapa_boas_vindas(self, d, img, cx, x0, y0, x1, y1, cor):
        def sol(dd, x, y, r):
            # aurora desenhada: arco de luz sobre montanhas simples
            for i, cor_arco in enumerate(("#30d158", "#64d2ff", "#bf5af2")):
                dd.arc([x - r * 0.62 + i * 7, y - r * 0.72 + i * 7,
                        x + r * 0.62 - i * 7, y + r * 0.55 - i * 7],
                       start=200, end=340, fill=_rgb(cor_arco), width=9)
            dd.polygon([(x - r * 0.66, y + r * 0.52),
                        (x - r * 0.18, y - r * 0.02),
                        (x + r * 0.12, y + r * 0.52)],
                       fill=(255, 255, 255, 235))
            dd.polygon([(x - r * 0.05, y + r * 0.52),
                        (x + r * 0.38, y + r * 0.08),
                        (x + r * 0.66, y + r * 0.52)],
                       fill=(215, 232, 255, 235))
        self._icone_circulo(d, cx, y0 + 238, 88, "#0b2a52", sol)
        d.text((cx, y0 + 408), self.t("ola"), font=fonte("Bold", 84),
               fill=_rgb(cor["txt"]), anchor="mm")
        d.text((cx, y0 + 498), self.t("bem_vindo"),
               font=fonte("SemiBold", 30), fill=_rgb(cor["txt"]),
               anchor="mm")
        d.text((cx, y0 + 546), self.t("bem_vindo_sub"),
               font=fonte("Regular", 20), fill=_rgb(cor["sub"]),
               anchor="mm")

    def _opcao_linha(self, d, cx, y, largura, titulo, subtitulo,
                     selecionada, acao, cor):
        x0, x1 = cx - largura / 2, cx + largura / 2
        estado = self._estado(x0, y - 37, x1, y + 37)
        if estado and not selecionada:
            self._sombra_suave(d, [x0, y - 37, x1, y + 37], 20)
        d.rounded_rectangle(
            [x0, y - 37, x1, y + 37], radius=20,
            fill=cor["opcao_sel"] if selecionada
            else cor["opcao_hover"] if estado else cor["opcao"],
            outline=_rgb("#0a84ff") + (255,) if selecionada
            else cor["linha"], width=2 if selecionada else 1)
        f_tit = fonte("SemiBold", 21)
        d.text((x0 + 30, y - (11 if subtitulo else 0)),
               self._truncar(d, titulo, f_tit, largura - 120),
               font=f_tit, fill=_rgb(cor["txt"]), anchor="lm")
        if subtitulo:
            f_sub = fonte("Regular", 16)
            d.text((x0 + 30, y + 17),
                   self._truncar(d, subtitulo, f_sub, largura - 120),
                   font=f_sub, fill=_rgb(cor["sub"]), anchor="lm")
        if selecionada:
            self._visto(d, x1 - 38, y, 14)
        else:
            sx = x1 - 34
            d.line([sx - 4, y - 8, sx + 4, y], fill=_rgb(cor["sub"]),
                   width=3)
            d.line([sx + 4, y, sx - 4, y + 8], fill=_rgb(cor["sub"]),
                   width=3)
        self._regiao(x0, y - 37, x1, y + 37, acao)

    def _etapa_idioma(self, d, img, cx, x0, y0, x1, y1, cor):
        def globo(dd, x, y, r):
            dd.ellipse([x - 30, y - 30, x + 30, y + 30],
                       outline=(255, 255, 255), width=4)
            dd.ellipse([x - 13, y - 30, x + 13, y + 30],
                       outline=(255, 255, 255), width=3)
            dd.line([x - 30, y, x + 30, y], fill=(255, 255, 255), width=3)
        self._icone_circulo(d, cx, y0 + 118, 52, "#0a84ff", globo)
        self._titulo(d, cx, y0 + 228, self.t("idioma_t"),
                     self.t("idioma_sub"), cor)
        y = y0 + 388
        for codigo, nome, detalhe in IDIOMAS:
            self._opcao_linha(
                d, cx, y, 560, nome, detalhe, self.idioma == codigo,
                lambda c=codigo: self._escolher_idioma(c), cor)
            y += 100

    def _escolher_idioma(self, codigo):
        self.idioma = codigo
        self.cfg = ler_config(); self.cfg["idioma"] = codigo
        salvar_config(self.cfg)
        self.desenhar()

    def _etapa_wifi(self, d, img, cx, x0, y0, x1, y1, cor):
        def ondas(dd, x, y, r):
            for raio in (34, 23, 12):
                dd.arc([x - raio, y - raio + 14, x + raio, y + raio + 14],
                       start=215, end=325, fill=(255, 255, 255), width=6)
            dd.ellipse([x - 5, y + 20, x + 5, y + 30],
                       fill=(255, 255, 255))
        self._icone_circulo(d, cx, y0 + 118, 52, "#0a84ff", ondas)
        if self.wifi_lista is None:
            self.wifi_lista = redes_wifi()
        if self.wifi_lista:
            self._titulo(d, cx, y0 + 228, self.t("wifi_t"),
                         self.t("wifi_sub"), cor)
            y = y0 + 330
            for rede in self.wifi_lista[:5]:
                detalhe = ("conectada" if rede["conectada"] else
                           f"sinal {rede['sinal']}%"
                           + (" · com senha" if rede["segura"] else ""))
                self._opcao_linha(
                    d, cx, y, 600, rede["ssid"], detalhe,
                    self.wifi_sel == rede["ssid"],
                    lambda s=rede["ssid"]: self._wifi_selecionar(s), cor)
                y += 86
            if self.wifi_sel and not any(
                    r["conectada"] and r["ssid"] == self.wifi_sel
                    for r in self.wifi_lista):
                self._campo(cx, y + 6, 420, self.t("wifi_senha"),
                            "wifi_senha", cor, senha=True)
                self._botao(d, cx + 320, y + 6, self.t("conectar"),
                            self._wifi_conectar, principal=True, cor=cor)
            if self.wifi_msg:
                d.text((cx, y1 - 150), self.wifi_msg,
                       font=fonte("SemiBold", 17), fill=_rgb(cor["sub"]),
                       anchor="mm")
        else:
            if _no_utm():
                titulo, texto = self.t("wifi_t"), self.t("wifi_utm")
            elif estado_rede():
                titulo, texto = self.t("rede_t"), self.t("wifi_cabo")
            else:
                titulo = self.t("rede_t")
                texto = self.t("wifi_sem_lista")
            self._titulo(d, cx, y0 + 228, titulo, "", cor)
            y = self._texto_quebrado(d, cx, y0 + 320, texto,
                                     fonte("Regular", 20), cor["sub"],
                                     720)
            estado = self.t("conectado") if estado_rede() \
                else self.t("sem_conexao")
            f_estado = fonte("SemiBold", 19)
            texto_estado = self.t("wifi_estado", estado=estado)
            tw_estado = d.textlength(texto_estado, font=f_estado)
            largura_pilula = tw_estado + 96
            d.rounded_rectangle(
                [cx - largura_pilula / 2, y + 44,
                 cx + largura_pilula / 2, y + 112], radius=34,
                fill=cor["opcao"], outline=cor["linha"], width=1)
            ponto = "#30d158" if estado_rede() else "#ff9f0a"
            px = cx - tw_estado / 2 - 26
            d.ellipse([px - 16, y + 62, px + 16, y + 94],
                      fill=(28, 66, 42, 255) if self.escuro
                      else (204, 244, 217, 255)
                      if ponto == "#30d158" else (255, 236, 204, 255))
            d.ellipse([px - 9, y + 69, px + 9, y + 87],
                      fill=_rgb(ponto) + (255,))
            d.text((cx + 14, y + 78), texto_estado, font=f_estado,
                   fill=_rgb(cor["txt"]), anchor="mm")

    def _wifi_selecionar(self, ssid):
        self.wifi_sel = ssid
        self.wifi_msg = ""
        self.desenhar()

    def _wifi_conectar(self):
        senha = ""
        entrada = getattr(self, "_entrada_wifi_senha", None)
        if entrada is not None:
            senha = entrada.get()
        self.wifi_msg = self.t("wifi_conectando", rede=self.wifi_sel)
        self.desenhar()

        def trabalho():
            ok = conectar_wifi(self.wifi_sel, senha)
            self.after(0, lambda: self._wifi_resultado(ok))
        threading.Thread(target=trabalho, daemon=True).start()

    def _wifi_resultado(self, ok):
        if ok:
            self.wifi_msg = self.t("wifi_ok", rede=self.wifi_sel)
            self.wifi_lista = redes_wifi()
        else:
            self.wifi_msg = self.t("wifi_erro")
        self.desenhar()

    # ---------- atualização
    def _etapa_atualizacao(self, d, img, cx, x0, y0, x1, y1, cor):
        def seta(dd, x, y, r):
            dd.arc([x - 28, y - 28, x + 28, y + 28], start=40, end=330,
                   fill=(255, 255, 255), width=7)
            dd.polygon([(x + 30, y - 34), (x + 12, y - 30),
                        (x + 28, y - 14)], fill=(255, 255, 255))
        self._icone_circulo(d, cx, y0 + 118, 52, "#30d158", seta)
        self._titulo(d, cx, y0 + 228, self.t("update_t"), "", cor)
        if self.update_info is None and \
                self.update_estado == "verificando":
            self._iniciar_verificacao()
        info = self.update_info or {}
        y = y0 + 330
        if self.update_estado == "verificando":
            # anel girando de verdade enquanto verifica
            angulo = (time.time() * 220) % 360
            d.arc([cx - 34, y - 34, cx + 34, y + 34], start=angulo,
                  end=angulo + 270, fill=_rgb("#0a84ff"), width=8)
            d.text((cx, y + 84), self.t("update_verificando"),
                   font=fonte("Regular", 20), fill=_rgb(cor["sub"]),
                   anchor="mm")
            self.after(120, self._redesenhar_se_update)
        elif self.update_estado == "atualizando":
            angulo = (time.time() * 220) % 360
            d.arc([cx - 34, y - 34, cx + 34, y + 34], start=angulo,
                  end=angulo + 270, fill=_rgb("#0a84ff"), width=8)
            self._texto_quebrado(d, cx, y + 84,
                                 self.t("update_baixando"),
                                 fonte("Regular", 19), cor["sub"], 720)
            if self.update_log:
                d.text((cx, y + 190), self.update_log[:92],
                       font=fonte("Regular", 16), fill=_rgb(cor["sub"]),
                       anchor="mm")
            self.after(300, self._redesenhar_se_update)
        elif info.get("estado") == "nova" and \
                self.update_estado != "atualizado":
            d.text((cx, y), self.t("update_nova"),
                   font=fonte("SemiBold", 26), fill=_rgb(cor["txt"]),
                   anchor="mm")
            d.text((cx, y + 48),
                   self.t("update_atual_x_nova", atual=info["local"],
                          nova=info["remota"]),
                   font=fonte("Regular", 20), fill=_rgb(cor["sub"]),
                   anchor="mm")
            novidades = info.get("novidades") or []
            if novidades:
                yy = y + 112
                d.text((cx - 340, yy), self.t("update_novidades"),
                       font=fonte("SemiBold", 18), fill=_rgb(cor["txt"]),
                       anchor="lm")
                yy += 34
                altura_caixa = len(novidades[:3]) * 46 + 18
                d.rounded_rectangle(
                    [cx - 356, yy - 8, cx + 356, yy - 8 + altura_caixa],
                    radius=22, fill=cor["opcao"], outline=cor["linha"],
                    width=1)
                for i_nov, novidade in enumerate(novidades[:3]):
                    ly = yy + 23 + i_nov * 46
                    if i_nov:
                        d.line([cx - 326, ly - 23, cx + 326, ly - 23],
                               fill=cor["linha"])
                    d.ellipse([cx - 330, ly - 4, cx - 322, ly + 4],
                              fill=_rgb("#0a84ff") + (255,))
                    f_nov = fonte("Regular", 16)
                    d.text((cx - 306, ly),
                           self._truncar(d, novidade, f_nov, 620),
                           font=f_nov, fill=_rgb(cor["sub"]),
                           anchor="lm")
        elif info.get("estado") == "sem_conexao":
            def alerta(dd, x, yy, r):
                dd.line([x, yy - 24, x, yy + 8], fill=(255, 255, 255),
                        width=8)
                dd.ellipse([x - 5, yy + 18, x + 5, yy + 28],
                           fill=(255, 255, 255))
            self._icone_circulo(d, cx, y + 6, 44, "#ff9f0a", alerta)
            self._texto_quebrado(d, cx, y + 96,
                                 self.t("update_sem_internet"),
                                 fonte("Regular", 20), cor["sub"], 720)
            d.text((cx, y + 210),
                   self.t("update_versao_atual", v=info.get("local", "")),
                   font=fonte("Regular", 18), fill=_rgb(cor["sub"]),
                   anchor="mm")
        else:  # atualizado (ou acabou de atualizar)
            def certo(dd, x, yy, r):
                dd.line([x - 24, yy, x - 6, yy + 18],
                        fill=(255, 255, 255), width=9)
                dd.line([x - 6, yy + 18, x + 26, yy - 20],
                        fill=(255, 255, 255), width=9)
            self._icone_circulo(d, cx, y + 6, 46, "#30d158", certo)
            if self.update_estado == "atualizado":
                texto = self.t("update_pronto",
                               v=info.get("remota") or versao_local())
            else:
                texto = self.t("update_atualizado")
            d.text((cx, y + 102), texto, font=fonte("SemiBold", 26),
                   fill=_rgb(cor["txt"]), anchor="mm")
            d.text((cx, y + 148),
                   self.t("update_versao_atual",
                          v=info.get("local") or versao_local()),
                   font=fonte("Regular", 19), fill=_rgb(cor["sub"]),
                   anchor="mm")

    def _redesenhar_se_update(self):
        if ETAPAS[self.etapa] == "atualizacao" and \
                self.update_estado in ("verificando", "atualizando"):
            self.desenhar()

    def _iniciar_verificacao(self):
        if getattr(self, "_verificando", False):
            return
        self._verificando = True

        def trabalho():
            info = verificar_update(ler_config(), self.simular_update)
            self.after(0, lambda: self._verificacao_pronta(info))
        threading.Thread(target=trabalho, daemon=True).start()

    def _verificacao_pronta(self, info):
        self._verificando = False
        self.update_info = info
        self.update_estado = "pronto"
        if ETAPAS[self.etapa] == "atualizacao":
            self.desenhar()

    def _atualizar_agora(self):
        self.update_estado = "atualizando"
        self.update_log = ""
        self.desenhar()
        script = os.path.join(PROJ, "atualizar-sistema.sh")

        def trabalho():
            ok = False
            try:
                cmd = ["bash", script]
                if self.simular_update:
                    cmd += ["--simular", self.simular_update]
                proc = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True)
                for linha in proc.stdout:
                    linha = linha.strip()
                    if linha:
                        # andamento real: última linha do updater
                        self.update_log = linha
                proc.wait()
                ok = proc.returncode == 0
            except Exception:
                ok = False
            self.after(0, lambda: self._update_terminou(ok))
        threading.Thread(target=trabalho, daemon=True).start()

    def _update_terminou(self, ok):
        if ok and not self.simular_update:
            # confere de verdade a versão que ficou instalada
            self.update_info = {"estado": "atualizado",
                                "local": versao_local(),
                                "remota": versao_local(),
                                "novidades": [], "simulada": False}
            self.update_estado = "atualizado"
        elif ok and self.simular_update:
            self.update_estado = "atualizado"
        else:
            self.update_estado = "pronto"
            self.erro = self.t("update_falhou")
        if ETAPAS[self.etapa] == "atualizacao":
            self.desenhar()

    # ---------- conta
    def _campo(self, cx, y, largura, rotulo, nome, cor, senha=False,
               numerico=False, valor=""):
        # rótulo acima, campo arredondado (desenhado no redesenho via
        # janela Tk sobre o cartão)
        entrada = tk.Entry(
            self, font=("Noto Sans", 19), relief="flat",
            bg=cor["campo"], fg=cor["txt"],
            insertbackground=cor["txt"], highlightthickness=0,
            show="•" if senha else "")
        if numerico:
            somente_numeros(entrada)
        entrada.bind("<Control-a>",
                     lambda e: (entrada.select_range(0, "end"), "break")[1])
        entrada.bind("<FocusIn>",
                     lambda e, n=nome: self._foco_campo(n))
        valor = self._valores.get(nome, valor)
        if valor:
            entrada.insert(0, valor)
        self.entradas.append(entrada)
        setattr(self, "_entrada_" + nome, entrada)
        if not hasattr(self, "_campos"):
            self._campos = []
        self._campos.append((entrada, cx, y, largura - 36, 40))
        return entrada

    def _foco_campo(self, nome):
        if self._campo_focado != nome:
            self._campo_focado = nome
            self.desenhar()

    def _campo_com_rotulo(self, d, cx, y, largura, rotulo, nome, cor,
                          **kw):
        focado = self._campo_focado == nome or (
            self._campo_focado is None and nome == "nome")
        erro_campo = bool(self.erro) and nome in ("senha", "senha2")
        d.text((cx - largura / 2 + 6, y - 44), rotulo,
               font=fonte("SemiBold", 16),
               fill=_rgb("#0a84ff") if focado and not erro_campo
               else _rgb(cor["sub"]), anchor="lm")
        if focado or erro_campo:
            cor_anel = "#ff3b30" if erro_campo else "#0a84ff"
            d.rounded_rectangle(
                [cx - largura / 2 - 3, y - 30, cx + largura / 2 + 3,
                 y + 30], radius=19,
                outline=(255, 183, 178, 255) if erro_campo
                else (40, 84, 134, 255) if self.escuro
                else (168, 206, 255, 255), width=3)
        d.rounded_rectangle(
            [cx - largura / 2, y - 27, cx + largura / 2, y + 27],
            radius=16, fill=_rgb(cor["campo"]) + (255,),
            outline=_rgb("#ff3b30") + (255,) if erro_campo
            else _rgb("#0a84ff") + (255,) if focado else cor["linha"],
            width=2 if focado or erro_campo else 1)
        return self._campo(cx, y, largura, rotulo, nome, cor, **kw)

    def _etapa_conta(self, d, img, cx, x0, y0, x1, y1, cor):
        # avatar: pessoa desenhada recortada no circulo (sem inicial)
        from PIL import Image, ImageDraw
        ss, raio_av = 3, 52
        lado = raio_av * 2 * ss
        av = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        ad = ImageDraw.Draw(av)
        for yy in range(lado):
            t = yy / max(lado - 1, 1)
            ad.line([0, yy, lado, yy], fill=(
                round(64 + (0 - 64) * t), round(156 + (104 - 156) * t),
                255, 255))
        ad.ellipse([lado / 2 - 19 * ss, 20 * ss, lado / 2 + 19 * ss,
                    58 * ss], fill=(255, 255, 255, 255))
        ad.ellipse([lado / 2 - 36 * ss, 66 * ss, lado / 2 + 36 * ss,
                    122 * ss], fill=(255, 255, 255, 255))
        masc_av = Image.new("L", (lado, lado), 0)
        ImageDraw.Draw(masc_av).ellipse([0, 0, lado - 1, lado - 1],
                                         fill=255)
        av.putalpha(masc_av)
        av = av.resize((raio_av * 2, raio_av * 2), Image.LANCZOS)
        d.ellipse([cx - raio_av, y0 + 66 + 5, cx + raio_av,
                   y0 + 170 + 5],
                  fill=(14, 14, 18, 255) if self.escuro
                  else (216, 218, 227, 255))
        img.alpha_composite(av, (int(cx - raio_av), int(y0 + 66)))
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([cx - raio_av, y0 + 66, cx + raio_av, y0 + 170],
                  outline=(255, 255, 255, 90), width=1)
        self._titulo(d, cx, y0 + 232, self.t("conta_t"),
                     self.t("conta_sub"), cor)
        self._campo_com_rotulo(
            d, cx, y0 + 356, 520, self.t("nome"), "nome", cor,
            valor=self.nome)
        self._campo_com_rotulo(
            d, cx, y0 + 462, 520, self.t("senha"), "senha", cor,
            senha=True, numerico=True)
        self._campo_com_rotulo(
            d, cx, y0 + 568, 520, self.t("senha2"), "senha2", cor,
            senha=True, numerico=True)
        if not self.erro:
            d.text((cx, y0 + 612), self.t("senha_dica"),
                   font=fonte("Regular", 16), fill=_rgb(cor["sub"]),
                   anchor="mm")

    def _conta_continuar(self):
        nome = self._entrada_nome.get().strip()
        senha = self._entrada_senha.get().strip()
        senha2 = self._entrada_senha2.get().strip()
        if not nome:
            self.erro = self.t("nome_vazio"); self.desenhar(); return
        if not senha.isdigit() or len(senha) < 4:
            self.erro = self.t("senha_curta"); self.desenhar(); return
        if senha != senha2:
            self.erro = self.t("senha_difere"); self.desenhar(); return
        self._salvar_conta(nome, senha)
        self._avancar()

    def _conta_depois(self):
        nome = self._entrada_nome.get().strip() or self.nome
        self._salvar_conta(nome, None)
        self._avancar()

    def _salvar_conta(self, nome, senha):
        self.nome = nome
        self.bloq = ler_bloqueio(); self.bloq["nome"] = nome
        salvar_bloqueio(self.bloq)
        self.cfg = ler_config(); self.cfg["nome_usuario"] = nome
        if senha:
            self.cfg["codigo_hash"] = hashlib.sha256(
                senha.encode()).hexdigest()
            self.senha_definida = True
        salvar_config(self.cfg)

    # ---------- aparência
    def _etapa_aparencia(self, d, img, cx, x0, y0, x1, y1, cor):
        self._titulo(d, cx, y0 + 108, self.t("aparencia_t"),
                     self.t("aparencia_sub"), cor)
        for i, (valor, rotulo) in enumerate(
                (("claro", self.t("claro")), ("escuro", self.t("escuro")))):
            px = cx - 215 + i * 430
            py = y0 + 390
            selecionada = self.aparencia == valor
            estado_card = self._estado(px - 190, py - 140,
                                       px + 190, py + 140)
            if estado_card or selecionada:
                self._sombra_suave(
                    d, [px - 190, py - 140, px + 190,
                        py + 140], 28)
            d.rounded_rectangle(
                [px - 190, py - 140, px + 190, py + 140], radius=28,
                fill=cor["opcao_sel"] if selecionada
                else cor["opcao_hover"] if estado_card else cor["opcao"],
                outline=_rgb("#0a84ff") + (255,) if selecionada
                else cor["linha"], width=3 if selecionada else 1)
            # prévia de janela no tema
            fundo = "#f2f2f7" if valor == "claro" else "#16161a"
            cartao = "#ffffff" if valor == "claro" else "#2c2c2e"
            lateral = "#e8e8ee" if valor == "claro" else "#1f1f24"
            texto = "#1d1d1f" if valor == "claro" else "#f5f5f7"
            sub = "#c7c7cc" if valor == "claro" else "#48484e"
            jx0, jy0, jx1, jy1 = px - 150, py - 104, px + 150, py + 84
            d.rounded_rectangle([jx0, jy0, jx1, jy1], radius=18,
                                fill=_rgb(fundo) + (255,))
            d.rounded_rectangle([jx0, jy0, jx0 + 92, jy1], radius=18,
                                fill=_rgb(lateral) + (255,))
            d.rectangle([jx0 + 74, jy0, jx0 + 92, jy1],
                        fill=_rgb(lateral) + (255,))
            for j, cor_ponto in enumerate(("#ff5f57", "#febc2e", "#28c840")):
                d.ellipse([jx0 + 14 + j * 22, jy0 + 12,
                           jx0 + 28 + j * 22, jy0 + 26],
                          fill=_rgb(cor_ponto) + (255,))
            for j in range(3):
                d.rounded_rectangle(
                    [jx0 + 14, jy0 + 48 + j * 34, jx0 + 78,
                     jy0 + 66 + j * 34], radius=9,
                    fill=_rgb(sub) + (255,))
            d.rounded_rectangle([jx0 + 112, jy0 + 20, jx1 - 18, jy0 + 78],
                                radius=14, fill=_rgb(cartao) + (255,))
            d.rounded_rectangle([jx0 + 112, jy0 + 92, jx1 - 18, jy1 - 16],
                                radius=14, fill=_rgb(cartao) + (255,))
            d.text((px, py + 108), rotulo, font=fonte("SemiBold", 21),
                   fill=_rgb(cor["txt"]), anchor="mm")
            if selecionada:
                self._visto(d, px + 152, py - 108)
            self._regiao(px - 190, py - 140, px + 190, py + 140,
                         lambda v=valor: self._escolher_aparencia(v))

    def _escolher_aparencia(self, valor):
        self.aparencia = valor
        self.cfg = ler_config(); self.cfg["aparencia"] = valor
        salvar_config(self.cfg)
        self.desenhar()

    # ---------- Ilha Dinâmica
    def _etapa_ilha(self, d, img, cx, x0, y0, x1, y1, cor):
        from PIL import Image, ImageDraw
        self._titulo(d, cx, y0 + 108, self.t("ilha_t"),
                     self.t("ilha_sub"), cor)
        for i, (valor, rotulo) in enumerate(
                ((True, self.t("ilha_com")), (False, self.t("ilha_sem")))):
            px = cx - 215 + i * 430
            py = y0 + 400
            selecionada = self.ilha == valor
            estado_card = self._estado(px - 190, py - 150,
                                       px + 190, py + 150)
            if estado_card or selecionada:
                self._sombra_suave(
                    d, [px - 190, py - 150, px + 190,
                        py + 150], 28)
            d.rounded_rectangle(
                [px - 190, py - 150, px + 190, py + 150], radius=28,
                fill=cor["opcao_sel"] if selecionada
                else cor["opcao_hover"] if estado_card else cor["opcao"],
                outline=_rgb("#0a84ff") + (255,) if selecionada
                else cor["linha"], width=3 if selecionada else 1)
            # prévia da tela: aurora, barra superior, Ilha (ou não)
            # e Dock de vidro embaixo, igual ao sistema
            tx0, ty0, tx1, ty1 = px - 152, py - 116, px + 152, py + 76
            larg_t, alt_t = tx1 - tx0, ty1 - ty0
            try:
                tela = self._miniatura(
                    self.papeis[0][1], larg_t, alt_t).convert("RGBA")
            except Exception:
                tela = Image.new("RGBA", (larg_t, alt_t), (10, 30, 58, 255))
            td = ImageDraw.Draw(tela, "RGBA")
            td.rectangle([0, 0, larg_t, 24], fill=(6, 10, 20, 150))
            td.text((larg_t - 12, 13),
                    datetime.datetime.now().strftime("%H:%M"),
                    font=fonte("SemiBold", 12), fill=(255, 255, 255),
                    anchor="rm")
            if valor:
                # Ilha preta fechada, sem câmera e sem relógio
                td.rounded_rectangle(
                    [larg_t / 2 - 52, 4, larg_t / 2 + 52, 26], radius=11,
                    fill=(0, 0, 0, 255), outline=(255, 255, 255, 50),
                    width=1)
            # Dock de vidro flutuando embaixo, icones no fundinho branco
            td.rounded_rectangle(
                [larg_t / 2 - 104, alt_t - 38, larg_t / 2 + 104,
                 alt_t - 10], radius=14, fill=(240, 244, 250, 205),
                outline=(255, 255, 255, 160), width=1)
            for j, cor_icone in enumerate(
                    ("#0a84ff", "#30d158", "#ff9f0a", "#bf5af2",
                     "#ff375f")):
                ix = larg_t / 2 - 72 + j * 36
                td.rounded_rectangle(
                    [ix - 13, alt_t - 34, ix + 13, alt_t - 14], radius=7,
                    fill=(255, 255, 255, 255))
                td.rounded_rectangle(
                    [ix - 9, alt_t - 30, ix + 9, alt_t - 18], radius=5,
                    fill=_rgb(cor_icone) + (255,))
            mascara = Image.new("L", (larg_t, alt_t), 0)
            ImageDraw.Draw(mascara).rounded_rectangle(
                [0, 0, larg_t - 1, alt_t - 1], radius=18, fill=255)
            img.paste(tela, (tx0, ty0), mascara)
            d = ImageDraw.Draw(img, "RGBA")
            d.rounded_rectangle([tx0, ty0, tx1, ty1], radius=18,
                                outline=cor["linha"], width=1)
            d.text((px, py + 116), rotulo, font=fonte("SemiBold", 21),
                   fill=_rgb(cor["txt"]), anchor="mm")
            if selecionada:
                self._visto(d, px + 152, py - 118)
            self._regiao(px - 190, py - 150, px + 190, py + 150,
                         lambda v=valor: self._escolher_ilha(v))

    def _escolher_ilha(self, valor):
        self.ilha = valor
        self.cfg = ler_config(); self.cfg["ilha_dinamica"] = valor
        salvar_config(self.cfg)
        self.desenhar()

    # ---------- papel de parede
    def _etapa_papel(self, d, img, cx, x0, y0, x1, y1, cor):
        from PIL import Image, ImageDraw
        self._titulo(d, cx, y0 + 104, self.t("papel_t"),
                     self.t("papel_sub"), cor)
        largura, altura = 196, 124
        espaco_x, espaco_y = 26, 62
        colunas = 4
        total = colunas * largura + (colunas - 1) * espaco_x
        inicio_x = cx - total / 2
        for i, (nome, caminho) in enumerate(self.papeis):
            coluna, linha = i % colunas, i // colunas
            px0 = inicio_x + coluna * (largura + espaco_x)
            px1 = px0 + largura
            py = y0 + 320 + linha * (altura + espaco_y)
            py0, py1 = py - altura / 2, py + altura / 2
            selecionada = i == self.papel_idx
            estado = self._estado(px0, py0, px1, py1 + 40)
            if estado or selecionada:
                self._sombra_suave(d, [px0, py0, px1, py1], 20)
            try:
                mini = self._miniatura(caminho, largura, altura)
                mascara = Image.new("L", (largura, altura), 0)
                ImageDraw.Draw(mascara).rounded_rectangle(
                    [0, 0, largura - 1, altura - 1], radius=20, fill=255)
                img.paste(mini, (int(px0), int(py0)), mascara)
                d = ImageDraw.Draw(img, "RGBA")
            except Exception:
                d.rounded_rectangle([px0, py0, px1, py1], radius=20,
                                    fill=cor["opcao"])
            d.rounded_rectangle(
                [px0, py0, px1, py1], radius=20,
                outline=_rgb("#0a84ff") + (255,) if selecionada
                else (255, 255, 255, 200) if estado else cor["linha"],
                width=3 if selecionada else 2 if estado else 1)
            d.text(((px0 + px1) / 2, py1 + 26), nome,
                   font=fonte("SemiBold" if selecionada else "Regular",
                              17),
                   fill=_rgb("#0a84ff") if selecionada
                   else _rgb(cor["txt"]), anchor="mm")
            if selecionada:
                self._visto(d, px1 - 24, py0 + 24)
            self._regiao(px0, py0, px1, py1 + 40,
                         lambda i=i: self._escolher_papel(i))

    def _escolher_papel(self, indice):
        self.papel_idx = indice
        aplicar_papel(self.papeis[indice][1])
        self.desenhar()

    # ---------- pronto
    def _etapa_pronto(self, d, img, cx, x0, y0, x1, y1, cor):
        def certo(dd, x, y, r):
            dd.line([x - 30, y, x - 8, y + 22], fill=(255, 255, 255),
                    width=11)
            dd.line([x - 8, y + 22, x + 32, y - 24],
                    fill=(255, 255, 255), width=11)
        self._icone_circulo(d, cx, y0 + 126, 58, "#30d158", certo)
        self._titulo(d, cx, y0 + 246,
                     self.t("pronto_t", nome=self.nome),
                     self.t("pronto_sub"), cor)
        nome_idioma = dict((c, n) for c, n, _d in IDIOMAS)[self.idioma]
        linhas = [
            (self.t("resumo_idioma"), nome_idioma),
            (self.t("resumo_aparencia"),
             self.t("claro") if self.aparencia == "claro"
             else self.t("escuro")),
            (self.t("resumo_ilha"),
             self.t("ligada") if self.ilha else self.t("desligada")),
            (self.t("resumo_papel"),
             self.papeis[self.papel_idx][0] if self.papeis else "—"),
            (self.t("resumo_versao"), versao_local()),
            ("", self.t("resumo_senha_definida") if self.senha_definida
             else self.t("resumo_senha_depois")),
        ]
        largura = 560
        yy = y0 + 356
        d.rounded_rectangle([cx - largura / 2, yy - 28,
                             cx + largura / 2, yy + len(linhas) * 44 - 16],
                            radius=24, fill=cor["opcao"],
                            outline=cor["linha"], width=1)
        for i_linha, (rotulo, valor) in enumerate(linhas):
            if i_linha:
                d.line([cx - largura / 2 + 28, yy - 22,
                        cx + largura / 2 - 28, yy - 22],
                       fill=cor["linha"])
            if rotulo:
                d.text((cx - largura / 2 + 30, yy), rotulo,
                       font=fonte("Regular", 18), fill=_rgb(cor["sub"]),
                       anchor="lm")
                d.text((cx + largura / 2 - 30, yy), valor,
                       font=fonte("SemiBold", 18), fill=_rgb(cor["txt"]),
                       anchor="rm")
            else:
                d.text((cx, yy), valor, font=fonte("Regular", 18),
                       fill=_rgb(cor["sub"]), anchor="mm")
            yy += 44

    # ---------- navegação
    def _avancar(self):
        self.erro = ""
        self._hover = self._apertado = None
        self._campo_focado = None
        if self.etapa < len(ETAPAS) - 1:
            self.etapa += 1
            self.desenhar()

    def _voltar(self):
        self.erro = ""
        self._hover = self._apertado = None
        self._campo_focado = None
        if self.etapa > 0:
            self.etapa -= 1
            self.desenhar()

    def _concluir(self):
        self.cfg = ler_config()
        self.cfg["configurado"] = True
        self.cfg["configuracao_inicial_concluida"] = \
            datetime.datetime.now().isoformat(timespec="seconds")
        salvar_config(self.cfg)
        try:
            os.remove(PENDENTE)
        except Exception:
            pass
        primeira = self.primeira_vez
        self.destroy()
        if primeira:
            # depois da configuração inicial, tela de bloqueio
            try:
                subprocess.Popen(
                    [sys.executable,
                     os.path.join(PROJ, "apps", "tela-bloqueio.py")],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass

    def _regiao_em(self, x, y):
        for x0, y0, x1, y1, acao in reversed(self.regioes):
            if x0 <= x <= x1 and y0 <= y <= y1:
                return (round(x0), round(y0), round(x1), round(y1)), acao
        return None, None

    def _mover(self, evento):
        caixa, _acao = self._regiao_em(evento.x, evento.y)
        self.canvas.configure(cursor="hand2" if caixa else "left_ptr")
        if caixa != self._hover:
            self._hover = caixa
            self.desenhar()

    def _pressionar(self, evento):
        caixa, _acao = self._regiao_em(evento.x, evento.y)
        if caixa and caixa != self._apertado:
            self._apertado = caixa
            self.desenhar()

    def _soltar(self, evento):
        caixa, acao = self._regiao_em(evento.x, evento.y)
        apertado, self._apertado = self._apertado, None
        if acao and caixa == apertado:
            acao()
        elif apertado:
            self.desenhar()

    def _enter(self):
        etapa = ETAPAS[self.etapa]
        if etapa == "conta":
            self._conta_continuar()
        elif etapa == "pronto":
            self._concluir()
        elif etapa == "atualizacao" and \
                self.update_estado == "atualizando":
            pass
        else:
            self._avancar()

    def _esc(self):
        # Esc sempre fecha (nao conclui): ninguem fica preso
        self.destroy()

    def _tick_relogio(self):
        # relógio real da barra superior, atualizado a cada 20 s
        # (sem redesenhar no meio de digitação/atualização)
        if ETAPAS[self.etapa] not in ("conta", "wifi", "atualizacao"):
            self.desenhar()
        self.after(20000, self._tick_relogio)


def deve_abrir_primeira_vez():
    cfg = ler_config()
    if cfg.get("configurado") or cfg.get("configuracao_inicial_concluida"):
        return False
    # instalação nova: sem config.json ainda, ou instalador deixou a marca
    return not os.path.isfile(CONFIG) or os.path.isfile(PENDENTE)


def main():
    args = sys.argv[1:]
    primeira_vez = "--primeira-vez" in args
    reabrir = "--reabrir" in args
    etapa = 0
    if "--etapa" in args:
        try:
            etapa = int(args[args.index("--etapa") + 1]) - 1
        except Exception:
            etapa = 0
    simular = ""
    if "--simular-update" in args:
        try:
            simular = args[args.index("--simular-update") + 1]
        except Exception:
            simular = ""
    if primeira_vez and not deve_abrir_primeira_vez():
        print("Configuração inicial já concluída; nada a fazer.")
        return
    app = Assistente(primeira_vez=primeira_vez, reabrir=reabrir,
                     etapa=etapa, simular_update=simular)
    # Primeiro frame completo, sem flash azul (2026-12-26):
    # desenha escondida, so entao mapeia.
    app.desenhar()
    app.deiconify()
    app.update()
    app.mainloop()


if __name__ == "__main__":
    main()
