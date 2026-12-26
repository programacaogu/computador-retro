#!/usr/bin/env python3
"""Exportar/importar TODAS as configuracoes do Computador Retro.

Um unico arquivo .zip que o Gustavo configura do jeito dele, exporta e
manda aqui pra virar o padrao. Dentro vai: manifest.json, config.json
(aparencia, memoria virtual, modos, dock, apps), muse.json SEM a chave
de API, tela-bloqueio.json, foco.json (modos de Foco),
atalhos-usuario.json (atalhos criados por ele), launcher.json, o
papel de parede (imagem de verdade) e a foto do usuario, se houver.
Nenhum segredo entra no arquivo.
Uso: configuracoes.py exportar <arquivo.zip> | importar <arquivo.zip> | listar <arquivo.zip>
"""
import json, os, shutil, sys, zipfile

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(HOME, ".config/computador-retro")
FORMATO = "computador-retro-configuracoes"
VERSAO_FORMATO = 1
# chaves que NUNCA saem no export (segredos)
SEGREDOS = {"chave", "api_key", "token", "senha", "password", "codigo_hash"}

BLOQUEIO_PADRAO = {
    "papel_parede": "",            # vazio = aurora padrao
    "relogio_estilo": "classico",  # classico | fino | negrito | arredondado
    "relogio_cor": "#ffffff",
    "relogio_tamanho": 96,
    "data_formato": "completa",    # completa | curta | sem_data
    "widget_clima": True,
    "widget_bateria": True,
    "widget_calendario": True,
    "nome": "Gustavo",
    "foto": "",
    "desfoque": 0,                 # 0..30
    "escurecer": 0,                # 0..80 (%)
}

def _ler_json(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao

def _salvar_json(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

def _sem_segredos(dados):
    if isinstance(dados, dict):
        return {k: _sem_segredos(v) for k, v in dados.items()
                if k.lower() not in SEGREDOS}
    if isinstance(dados, list):
        return [_sem_segredos(v) for v in dados]
    return dados

def ler_bloqueio():
    cfg = dict(BLOQUEIO_PADRAO)
    cfg.update(_ler_json(os.path.join(CONF, "tela-bloqueio.json"), {}))
    return cfg

def salvar_bloqueio(cfg):
    dados = dict(BLOQUEIO_PADRAO); dados.update(cfg)
    _salvar_json(os.path.join(CONF, "tela-bloqueio.json"), dados)
    return dados

def papel_parede_atual(config=None, bloqueio=None):
    """Caminho real da imagem de papel de parede em uso."""
    candidatos = []
    if bloqueio and bloqueio.get("papel_parede"):
        candidatos.append(os.path.expanduser(bloqueio["papel_parede"]))
    if config and config.get("papel_parede"):
        candidatos.append(os.path.expanduser(config["papel_parede"]))
    candidatos += [os.path.join(HOME, "Pictures/papel-de-parede-aurora.jpg"),
                   os.path.join(PROJ, "assets/papel-de-parede-aurora-1890.jpg"),
                   os.path.join(PROJ, "assets/papel-de-parede-aurora.jpg")]
    for c in candidatos:
        if c and os.path.isfile(c):
            return c
    return None

def dock_atual():
    """Apps da dock, lidos dos launchers do Plank (ordem incluida)."""
    pasta = os.path.join(HOME, ".config/plank/dock1/launchers")
    apps = []
    try:
        for nome in sorted(os.listdir(pasta)):
            if nome.endswith(".dockitem"):
                # 03-spotify.dockitem -> spotify
                apps.append(nome.split("-", 1)[-1][:-len(".dockitem")])
    except Exception:
        pass
    return apps

def exportar(destino):
    config = _sem_segredos(_ler_json(os.path.join(CONF, "config.json"), {}))
    muse = _sem_segredos(_ler_json(os.path.join(CONF, "muse.json"),
                                   {"modo": "offline"}))
    bloqueio = ler_bloqueio()
    config["dock_apps"] = dock_atual() or config.get("dock_apps", [])
    papel = papel_parede_atual(config, bloqueio)
    foto = os.path.expanduser(bloqueio.get("foto") or "")
    # Foco, atalhos criados por ele e Launcher viajam junto (v10.9),
    # sem segredos; modo de Foco ativo nao viaja ligado
    foco = _sem_segredos(_ler_json(os.path.join(CONF, "foco.json"), {}))
    if isinstance(foco, dict):
        foco["ativo"] = None; foco["origem"] = None
    atalhos = _sem_segredos(_ler_json(
        os.path.join(CONF, "atalhos-usuario.json"), {"atalhos": []}))
    launcher = _sem_segredos(_ler_json(
        os.path.join(CONF, "launcher.json"), {"itens": []}))
    conteudo = ["manifest.json", "config.json", "muse.json",
                "tela-bloqueio.json", "foco.json",
                "atalhos-usuario.json", "launcher.json"]
    if papel:
        conteudo.append("papel-de-parede" + os.path.splitext(papel)[1].lower())
    if foto and os.path.isfile(foto):
        conteudo.append("foto-usuario" + os.path.splitext(foto)[1].lower())
    manifest = {"formato": FORMATO, "versao_formato": VERSAO_FORMATO,
                "sistema": "Computador Retrô",
                "conteudo": conteudo,
                "nota": "Sem senhas nem chaves de API. Importe em Ajustes > "
                        "Exportar Configurações."}
    os.makedirs(os.path.dirname(os.path.abspath(destino)), exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        z.writestr("config.json", json.dumps(config, ensure_ascii=False, indent=2))
        z.writestr("muse.json", json.dumps(muse, ensure_ascii=False, indent=2))
        z.writestr("tela-bloqueio.json",
                   json.dumps(bloqueio, ensure_ascii=False, indent=2))
        z.writestr("foco.json",
                   json.dumps(foco, ensure_ascii=False, indent=2))
        z.writestr("atalhos-usuario.json",
                   json.dumps(atalhos, ensure_ascii=False, indent=2))
        z.writestr("launcher.json",
                   json.dumps(launcher, ensure_ascii=False, indent=2))
        if papel:
            z.write(papel, "papel-de-parede" +
                    os.path.splitext(papel)[1].lower())
        if foto and os.path.isfile(foto):
            z.write(foto, conteudo[-1])
    return {"arquivo": destino, "conteudo": conteudo,
            "tamanho": os.path.getsize(destino)}

def listar(caminho):
    with zipfile.ZipFile(caminho) as z:
        return z.namelist()

def importar(caminho):
    with zipfile.ZipFile(caminho) as z:
        nomes = z.namelist()
        manifest = json.loads(z.read("manifest.json"))
        if manifest.get("formato") != FORMATO:
            raise ValueError("Este arquivo não é de configurações do Computador Retrô.")
        config = _sem_segredos(json.loads(z.read("config.json")))
        muse_novo = _sem_segredos(json.loads(z.read("muse.json")))
        bloqueio = json.loads(z.read("tela-bloqueio.json"))
        os.makedirs(CONF, exist_ok=True)
        # papel de parede e foto voltam pra Pictures, com caminho novo
        for nome in nomes:
            if nome.startswith("papel-de-parede."):
                destino = os.path.join(HOME, "Pictures",
                                       "papel-de-parede-personalizado" +
                                       os.path.splitext(nome)[1])
                os.makedirs(os.path.dirname(destino), exist_ok=True)
                with z.open(nome) as origem, open(destino, "wb") as saida:
                    shutil.copyfileobj(origem, saida)
                config["papel_parede"] = destino
                bloqueio["papel_parede"] = destino
            if nome.startswith("foto-usuario."):
                destino = os.path.join(HOME, "Pictures",
                                       "foto-usuario" + os.path.splitext(nome)[1])
                os.makedirs(os.path.dirname(destino), exist_ok=True)
                with z.open(nome) as origem, open(destino, "wb") as saida:
                    shutil.copyfileobj(origem, saida)
                bloqueio["foto"] = destino
    # muse: mantem as chaves locais existentes (nunca viajam no arquivo)
    muse_atual = _ler_json(os.path.join(CONF, "muse.json"), {})
    if muse_atual.get("chave"):
        muse_novo["chave"] = muse_atual["chave"]
    chaves_locais = {i.get("provedor"): i.get("chave")
                     for i in muse_atual.get("fila_ias") or []
                     if i.get("chave")}
    for item in muse_novo.get("fila_ias") or []:
        if chaves_locais.get(item.get("provedor")):
            item["chave"] = chaves_locais[item["provedor"]]
    _salvar_json(os.path.join(CONF, "config.json"), config)
    _salvar_json(os.path.join(CONF, "muse.json"), muse_novo)
    salvar_bloqueio(bloqueio)
    # arquivos novos (v10.9): pacotes antigos sem eles continuam valendo
    with zipfile.ZipFile(caminho) as z:
        for nome in ("foco.json", "atalhos-usuario.json", "launcher.json"):
            if nome in nomes:
                dados = _sem_segredos(json.loads(z.read(nome)))
                if nome == "foco.json" and isinstance(dados, dict):
                    dados["ativo"] = None; dados["origem"] = None
                _salvar_json(os.path.join(CONF, nome), dados)
    return {"importado": nomes, "dock_apps": config.get("dock_apps", [])}

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "exportar":
        print(json.dumps(exportar(sys.argv[2]), ensure_ascii=False))
    elif len(sys.argv) >= 3 and sys.argv[1] == "importar":
        print(json.dumps(importar(sys.argv[2]), ensure_ascii=False))
    elif len(sys.argv) >= 3 and sys.argv[1] == "listar":
        print("\n".join(listar(sys.argv[2])))
    else:
        print(__doc__); sys.exit(1)
