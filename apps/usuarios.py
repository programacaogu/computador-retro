#!/usr/bin/env python3
"""Usuários de verdade do Computador Retrô (pedido do Gustavo,
2026-12-25 01:02: "Ponha tbm usuários, caso tiver mais de um nos
ajustes").

Cada usuário tem nome, avatar (cor desenhada ou foto), senha só com
números própria e suas coisas separadas:
- configurações (config.json, tela-bloqueio.json, foco, atalhos,
  launcher, papel de parede...), áreas de trabalho
  (areas-trabalho.json), dados dos apps (notas, lembretes, alarmes,
  eventos...) e as pastas de arquivos (Desktop, Documents,
  Downloads, Pictures, Music, Videos, Projetos).

Como funciona, sem fingir: o Computador Retrô roda dentro de uma
conta só do Linux (no UTM SE e no PC), então a separação é da camada
do Retrô. Ao trocar de usuário, os arquivos do usuário atual são
guardados na pasta dele e os do outro entram no lugar — os apps
leem os mesmos caminhos de sempre e enxergam só as coisas de quem
entrou. Quem tiver acesso aos arquivos do Linux/UTM por fora ainda
consegue ver as pastas dos outros: não é criptografia nem conta do
Linux separada, e a tela dos Ajustes diz isso com todas as letras.

Senha: nunca em texto puro. Guardada com PBKDF2-HMAC-SHA256, sal
aleatório por usuário e 200 mil rodadas, no registro
~/.config/computador-retro/usuarios.json (0600). O código antigo
(codigo_hash sha256 puro no config.json) é migrado pra cá e apagado
do config; na primeira conferência certa ele vira PBKDF2.
"""
import hashlib, hmac, json, os, secrets, shutil, time

HOME = os.path.expanduser("~")
CONF_DIR = os.path.join(HOME, ".config/computador-retro")
DADOS_DIR = os.path.join(HOME, ".local/share/computador-retro")
REGISTRO = os.path.join(CONF_DIR, "usuarios.json")
PASTA_USUARIOS = os.path.join(CONF_DIR, "usuarios")

CORES_AVATAR = ["#2f7df6", "#bf5af2", "#ff375f", "#ff9f0a",
                "#30d158", "#64d2ff", "#ffd60a", "#8e8e93"]

# Pastas de arquivos que são de cada usuário, com o nome REAL no
# disco (correção 2026-12-26: no Mint pt são Documentos/Imagens/
# Área de Trabalho/Música/Vídeos; guardar só as em inglês deixava
# os arquivos de verdade visíveis pro outro usuário do Retrô).
_CHAVES_PASTAS = ("area_de_trabalho", "documentos", "downloads",
                  "imagens", "musica", "videos")


def _pastas_arquivos():
    """[(caminho ativo, nome guardado, principal)] das pastas de
    cada usuário: a real do sistema, a variante antiga em inglês
    se ela existir com algo dentro (Pictures das capturas) e
    Projetos."""
    import sys as _sys
    _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from configuracoes import pastas_usuario
    lista, vistos = [], set()
    for chave in _CHAVES_PASTAS:
        for i, caminho in enumerate(pastas_usuario(chave)):
            nome = os.path.basename(caminho)
            if nome in vistos:
                continue
            vistos.add(nome)
            lista.append((caminho, nome, i == 0))
    # variantes guardadas por versoes antigas (Documents/Pictures
    # no UTM) voltam tambem, mesmo sem existir a pasta ativa agora
    for nome in ("Desktop", "Documents", "Pictures", "Music",
                 "Videos", "Área de Trabalho", "Documentos",
                 "Imagens", "Música", "Vídeos"):
        if nome not in vistos:
            vistos.add(nome)
            lista.append((os.path.join(HOME, nome), nome, False))
    lista.append((os.path.join(HOME, "Projetos"), "Projetos", True))
    return lista

# Arquivos passageiros que NÃO são de usuário nenhum: pid, trava,
# comando entre vigias, evento da Ilha, estado da Ponte etc.
TRANSITORIOS = {
    "usuarios.json", "areas-comando.json", "areas-trocando",
    "ilha-evento.json", "ponte-estado.json", "ponte-avisos.json",
    "atualizacao-status.json", "comprimidos.json", "dock-v9.txt",
    "bloqueio-automatico.lock", "memoria.log.jsonl",
}


def _transitorio(nome):
    return (nome in TRANSITORIOS or nome.endswith(".pid")
            or nome.endswith(".lock") or nome.endswith(".tmp"))


def _ler_json(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def _salvar_registro(reg):
    os.makedirs(CONF_DIR, exist_ok=True)
    tmp = REGISTRO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=2)
    os.chmod(tmp, 0o600)
    os.replace(tmp, REGISTRO)


def _hash_senha(senha, sal=None):
    sal = sal or secrets.token_hex(16)
    derivado = hashlib.pbkdf2_hmac("sha256", senha.encode(),
                                   bytes.fromhex(sal), 200_000)
    return {"tipo": "pbkdf2", "sal": sal, "hash": derivado.hex()}


def _pasta(uid):
    return os.path.join(PASTA_USUARIOS, uid)


def _criar_pastas(uid):
    for sub in ("config", "dados", "arquivos"):
        os.makedirs(os.path.join(_pasta(uid), sub), exist_ok=True)
    for _ativa, nome, principal in _pastas_arquivos():
        if principal:
            os.makedirs(os.path.join(_pasta(uid), "arquivos", nome),
                        exist_ok=True)


def garantir():
    """Registro sempre existe: na primeira vez, o usuário atual nasce
    do que já havia (nome da tela de bloqueio, código antigo)."""
    reg = _ler_json(REGISTRO, None)
    if reg and reg.get("usuarios"):
        return reg
    bloq = _ler_json(os.path.join(CONF_DIR, "tela-bloqueio.json"), {})
    config = _ler_json(os.path.join(CONF_DIR, "config.json"), {})
    nome = (bloq.get("nome") or "Gustavo").strip() or "Gustavo"
    senha = None
    if config.get("codigo_hash"):
        senha = {"tipo": "sha256-legado", "hash": config["codigo_hash"]}
    uid = "u" + secrets.token_hex(4)
    reg = {"atual": uid, "usuarios": [{
        "id": uid, "nome": nome, "cor": CORES_AVATAR[0],
        "foto": "", "senha": senha, "criado": int(time.time()),
    }]}
    _criar_pastas(uid)
    _salvar_registro(reg)
    if config.get("codigo_hash"):
        # o hash sai do config.json: senha mora só no registro 0600
        config.pop("codigo_hash", None)
        try:
            with open(os.path.join(CONF_DIR, "config.json"), "w",
                      encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    return reg


def listar():
    return garantir()["usuarios"]


def atual():
    reg = garantir()
    for u in reg["usuarios"]:
        if u["id"] == reg["atual"]:
            return u
    return reg["usuarios"][0]


def _achar(reg, uid):
    for u in reg["usuarios"]:
        if u["id"] == uid:
            return u
    return None


def tem_senha(uid):
    u = _achar(garantir(), uid)
    return bool(u and u.get("senha"))


def foto_caminho(u):
    if u and u.get("foto"):
        caminho = os.path.join(_pasta(u["id"]), u["foto"])
        if os.path.isfile(caminho):
            return caminho
    return ""


def verificar(uid, senha):
    """Confere a senha do usuário. Sem senha definida, entra direto.
    Hash legado certo é promovido a PBKDF2 na hora."""
    reg = garantir()
    u = _achar(reg, uid)
    if not u:
        return False
    guardada = u.get("senha")
    if not guardada:
        return True
    senha = (senha or "").strip()
    if guardada.get("tipo") == "pbkdf2":
        derivado = hashlib.pbkdf2_hmac(
            "sha256", senha.encode(),
            bytes.fromhex(guardada["sal"]), 200_000).hex()
        return hmac.compare_digest(derivado, guardada["hash"])
    # sha256 puro do código antigo
    if hmac.compare_digest(hashlib.sha256(senha.encode()).hexdigest(),
                           guardada.get("hash", "")):
        u["senha"] = _hash_senha(senha)
        _salvar_registro(reg)
        return True
    return False


def criar(nome, senha, cor=None):
    nome = (nome or "").strip()
    if not nome:
        raise ValueError("Dê um nome ao usuário.")
    if senha and (not senha.isdigit() or len(senha) < 4):
        raise ValueError("A senha é só números, pelo menos 4.")
    reg = garantir()
    if any(u["nome"].lower() == nome.lower() for u in reg["usuarios"]):
        raise ValueError("Já existe um usuário com esse nome.")
    uid = "u" + secrets.token_hex(4)
    u = {"id": uid, "nome": nome,
         "cor": cor if cor in CORES_AVATAR else
                CORES_AVATAR[len(reg["usuarios"]) % len(CORES_AVATAR)],
         "foto": "", "senha": _hash_senha(senha) if senha else None,
         "criado": int(time.time())}
    reg["usuarios"].append(u)
    _criar_pastas(uid)
    _salvar_registro(reg)
    return u


def renomear(uid, nome):
    nome = (nome or "").strip()
    if not nome:
        raise ValueError("Dê um nome ao usuário.")
    reg = garantir()
    u = _achar(reg, uid)
    if not u:
        raise ValueError("Usuário não encontrado.")
    u["nome"] = nome
    _salvar_registro(reg)
    if uid == reg["atual"]:
        _nome_na_tela_bloqueio(nome)
    return u


def definir_cor(uid, cor):
    if cor not in CORES_AVATAR:
        return
    reg = garantir()
    u = _achar(reg, uid)
    if u:
        u["cor"] = cor
        _salvar_registro(reg)


def definir_foto(uid, caminho):
    """Copia a foto pra pasta do usuário (avatar.png, quadrada)."""
    reg = garantir()
    u = _achar(reg, uid)
    if not u or not os.path.isfile(caminho):
        raise ValueError("Foto não encontrada.")
    destino = os.path.join(_pasta(uid), "avatar.png")
    os.makedirs(_pasta(uid), exist_ok=True)
    try:
        from PIL import Image
        img = Image.open(caminho).convert("RGB")
        lado = min(img.size)
        img = img.crop(((img.width - lado) // 2,
                        (img.height - lado) // 2,
                        (img.width + lado) // 2,
                        (img.height + lado) // 2)).resize((256, 256))
        img.save(destino)
    except Exception:
        shutil.copyfile(caminho, destino)
    u["foto"] = "avatar.png"
    _salvar_registro(reg)
    return u


def tirar_foto(uid):
    reg = garantir()
    u = _achar(reg, uid)
    if u:
        u["foto"] = ""
        _salvar_registro(reg)


def definir_senha(uid, senha):
    if senha and (not senha.isdigit() or len(senha) < 4):
        raise ValueError("A senha é só números, pelo menos 4.")
    reg = garantir()
    u = _achar(reg, uid)
    if not u:
        raise ValueError("Usuário não encontrado.")
    u["senha"] = _hash_senha(senha) if senha else None
    _salvar_registro(reg)


def apagar(uid):
    reg = garantir()
    if uid == reg["atual"]:
        raise ValueError("Troque de usuário antes de apagar este.")
    if len(reg["usuarios"]) <= 1:
        raise ValueError("Tem que ficar pelo menos um usuário.")
    if not _achar(reg, uid):
        raise ValueError("Usuário não encontrado.")
    reg["usuarios"] = [u for u in reg["usuarios"] if u["id"] != uid]
    _salvar_registro(reg)
    shutil.rmtree(_pasta(uid), ignore_errors=True)


def _nome_na_tela_bloqueio(nome):
    caminho = os.path.join(CONF_DIR, "tela-bloqueio.json")
    bloq = _ler_json(caminho, {})
    bloq["nome"] = nome
    try:
        os.makedirs(CONF_DIR, exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(bloq, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def _guardar_ativos(uid):
    """Move config/dados/pastas ativos pra pasta do usuário."""
    _criar_pastas(uid)
    for origem, sub in ((CONF_DIR, "config"), (DADOS_DIR, "dados")):
        destino = os.path.join(_pasta(uid), sub)
        # limpa o guardado antigo: o ativo é a verdade agora
        for nome in os.listdir(destino):
            caminho = os.path.join(destino, nome)
            if os.path.isdir(caminho) and not os.path.islink(caminho):
                shutil.rmtree(caminho, ignore_errors=True)
            else:
                try:
                    os.remove(caminho)
                except OSError:
                    pass
        if not os.path.isdir(origem):
            continue
        for nome in os.listdir(origem):
            if _transitorio(nome) or nome == "usuarios":
                continue
            caminho = os.path.join(origem, nome)
            if os.path.islink(caminho):
                continue
            shutil.move(caminho, os.path.join(destino, nome))
    for ativa, nome, _principal in _pastas_arquivos():
        guardada = os.path.join(_pasta(uid), "arquivos", nome)
        if os.path.islink(ativa) or not os.path.isdir(ativa):
            continue
        shutil.rmtree(guardada, ignore_errors=True)
        shutil.move(ativa, guardada)


def _restaurar(uid):
    """Traz config/dados/pastas do usuário pros lugares ativos."""
    _criar_pastas(uid)
    for destino, sub in ((CONF_DIR, "config"), (DADOS_DIR, "dados")):
        guardado = os.path.join(_pasta(uid), sub)
        os.makedirs(destino, exist_ok=True)
        for nome in os.listdir(guardado):
            if _transitorio(nome):
                continue
            shutil.move(os.path.join(guardado, nome),
                        os.path.join(destino, nome))
    for ativa, nome, principal in _pastas_arquivos():
        guardada = os.path.join(_pasta(uid), "arquivos", nome)
        if os.path.islink(ativa):
            continue
        if os.path.isdir(guardada) and (
                principal or os.listdir(guardada)):
            if os.path.isdir(ativa):
                shutil.rmtree(ativa, ignore_errors=True)
            shutil.move(guardada, ativa)
        if principal:
            os.makedirs(ativa, exist_ok=True)


def trocar(uid, senha=""):
    """Troca de usuário de verdade: confere a senha, guarda as coisas
    do atual e restaura as do outro. Devolve o usuário que entrou."""
    reg = garantir()
    destino = _achar(reg, uid)
    if not destino:
        raise ValueError("Usuário não encontrado.")
    if uid == reg["atual"]:
        return destino
    if not verificar(uid, senha):
        raise ValueError("Senha incorreta.")
    _guardar_ativos(reg["atual"])
    _restaurar(uid)
    reg = garantir()
    reg["atual"] = uid
    _salvar_registro(reg)
    _nome_na_tela_bloqueio(destino["nome"])
    return destino
