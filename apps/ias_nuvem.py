#!/usr/bin/env python3
"""Fila de IAs na nuvem com troca automatica (v10.8).

Padrao inspirado no LiteLLM (github.com/BerriAI/litellm, nucleo MIT):
uma fila de provedores; se um retorna sem credito/quota (429/402),
chave invalida ou erro, tenta o proximo sozinho e avisa na tela.
Nao usamos o LiteLLM em si: ele e pesado pra UTM (proxy + dezenas de
dependencias) e teve incidentes de supply-chain no PyPI em 2026; aqui
sao ~150 linhas so com a biblioteca padrao, mesmo comportamento.

So chaves proprias do Gustavo, de planos gratuitos oficiais. Nada de
conta de terceiro nem burlar limite: quando o credito gratis de um
acaba, usa o proximo da fila dele. Local/offline = ultimo recurso.
"""
import json, os, subprocess, sys, urllib.error, urllib.request

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# mesma config do Configurar Muse (apps_v9.MUSE_CONF)
MUSE_CONF = os.path.join(os.path.expanduser("~"), ".config",
                         "computador-retro", "muse.json")

# provedor -> (nome, url chat OpenAI-compativel, modelo padrao,
#              onde pegar a chave gratis, nota do plano gratis)
PROVEDORES = {
    "groq": ("Groq", "https://api.groq.com/openai/v1/chat/completions",
             "llama-3.3-70b-versatile", "https://console.groq.com/keys",
             "Nuvem gratuita, sem cartão. Cerca de 1.000 pedidos/dia."),
    "gemini": ("Gemini", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
               "gemini-2.0-flash", "https://aistudio.google.com/apikey",
               "Nuvem gratuita, sem cartão. Limite diário no AI Studio."),
    "openrouter": ("OpenRouter", "https://openrouter.ai/api/v1/chat/completions",
                   "openrouter/free", "https://openrouter.ai/keys",
                   "Nuvem gratuita: modelos :free, cerca de 50 pedidos/dia."),
    "sambanova": ("SambaNova", "https://api.sambanova.ai/v1/chat/completions",
                  "Meta-Llama-3.3-70B-Instruct", "https://cloud.sambanova.ai/",
                  "Nuvem gratuita, sem cartão. Limite diário por modelo."),
    "mistral": ("Mistral", "https://api.mistral.ai/v1/chat/completions",
                "mistral-small-latest", "https://console.mistral.ai/",
                "Nuvem: confira o modo grátis no console (limites lá)."),
    "cerebras": ("Cerebras", "https://api.cerebras.ai/v1/chat/completions",
                 "llama-3.3-70b", "https://cloud.cerebras.ai/",
                 "Nuvem: crédito de teste (pede cartão, expira)."),
}
ORDEM_PADRAO = ["groq", "gemini", "openrouter", "sambanova",
                "mistral", "cerebras"]

SISTEMA = ("Você é o Muse, agente amigável do Computador Retrô do "
           "Gustavo. Responda em português, curto e direto.")


def fila_da_config(cfg):
    """Fila ordenada [{provedor, chave, modelo, url}] da config.
    Aceita o formato novo (fila_ias) e o antigo (provedor+chave)."""
    fila = []
    for item in cfg.get("fila_ias") or []:
        prov = item.get("provedor")
        if prov in PROVEDORES:
            fila.append({"provedor": prov,
                         "chave": (item.get("chave") or "").strip(),
                         "modelo": (item.get("modelo") or "").strip(),
                         "url": (item.get("url") or "").strip()})
    if not fila and (cfg.get("chave") or "").strip():
        prov = cfg.get("provedor", "groq")
        if prov in PROVEDORES:
            fila.append({"provedor": prov, "chave": cfg["chave"].strip(),
                         "modelo": "", "url": ""})
    return fila


def _motivo_erro(codigo, corpo):
    texto = (corpo or "").lower()
    if codigo in (402, 429) or any(p in texto for p in (
            "quota", "rate limit", "insufficient", "credit",
            "exceeded", "billing")):
        return "crédito/quota acabou"
    if codigo in (401, 403):
        return "chave recusada"
    return f"erro {codigo}"


def ler_config():
    """Config do Configurar Muse, lida do disco a cada chamada:
    Skydive/Muft sao processos separados do Configurar Muse, entao
    chave salva la vale aqui na hora, sem reiniciar nada."""
    try:
        with open(MUSE_CONF, encoding="utf-8") as f:
            cfg = json.load(f)
        return cfg if isinstance(cfg, dict) else {}
    except Exception:
        return {}


def estado(cfg=None):
    """IA configurada de verdade? {configurada, provedores:[nomes
    com chave, na ordem da fila]}. Sem chave = sem IA, e quem chama
    tem que dizer isso, nunca fingir que pensou."""
    cfg = ler_config() if cfg is None else cfg
    nomes = [PROVEDORES[i["provedor"]][0]
             for i in fila_da_config(cfg) if i["chave"]]
    return {"configurada": bool(nomes), "provedores": nomes}


def abrir_configurar():
    """1 clique ate o Configurar Muse (onde ele cola a chave gratis)."""
    subprocess.Popen(
        [sys.executable, os.path.join(PROJ, "apps/abrir_app.py"),
         os.path.join(PROJ, "apps/apps_v9.py"), "configurar-muse"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True)


def _chamar(item, texto, timeout=30, sistema=None):
    nome, url_padrao, modelo_padrao, _link, _nota = PROVEDORES[item["provedor"]]
    corpo = json.dumps({
        "model": item["modelo"] or modelo_padrao,
        "messages": [{"role": "system", "content": sistema or SISTEMA},
                     {"role": "user", "content": texto}]}).encode()
    req = urllib.request.Request(
        item["url"] or url_padrao, data=corpo, headers={
            "Content-Type": "application/json",
            # sem User-Agent proprio alguns provedores recusam o
            # "Python-urllib" padrao com 403 e a IA parecia morta
            "User-Agent": "ComputadorRetro/1.0 (Skydive)",
            "Authorization": f"Bearer {item['chave']}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    conteudo = d["choices"][0]["message"]["content"]
    if isinstance(conteudo, list):  # alguns devolvem partes
        conteudo = "".join(p.get("text", "") for p in conteudo
                           if isinstance(p, dict))
    return (conteudo or "").strip()


def responder(texto, cfg, avisar=None, sistema=None, timeout=30):
    """Tenta a fila de IAs na nuvem na ordem. Devolve
    (resposta, provedor_usado, avisos) ou (None, None, avisos) se
    nenhuma nuvem respondeu. avisar(texto) e chamado a cada troca,
    pra mostrar na tela."""
    avisos = []
    fila = [i for i in fila_da_config(cfg) if i["chave"]]
    for pos, item in enumerate(fila):
        nome = PROVEDORES[item["provedor"]][0]
        try:
            resposta = _chamar(item, texto, timeout=timeout,
                               sistema=sistema)
            if resposta:
                return resposta, item["provedor"], avisos
            motivo = "resposta vazia"
        except urllib.error.HTTPError as e:
            try:
                corpo = e.read().decode("utf-8", "ignore")[:400]
            except Exception:
                corpo = ""
            motivo = _motivo_erro(e.code, corpo)
        except Exception as e:
            motivo = f"sem conexão ({type(e).__name__})"
        proximo = fila[pos + 1] if pos + 1 < len(fila) else None
        if proximo:
            nome_prox = PROVEDORES[proximo["provedor"]][0]
            # motivo de verdade: antes tudo virava "credito acabou",
            # ate sem internet ou chave recusada
            aviso = (f"{nome} não respondeu ({motivo}), "
                     f"troquei pra {nome_prox}.")
        else:
            aviso = f"{nome} não respondeu ({motivo})."
        avisos.append(aviso)
        if avisar:
            avisar(aviso)
    return None, None, avisos


def perguntar(texto, sistema=None, cfg=None, avisar=None, timeout=45):
    """Ponte unica Skydive/Muft/Spotlight -> IA na nuvem.
    Devolve (resposta, nome_do_provedor, avisos, motivo):
      - respondeu: (texto, "Groq", avisos, None)
      - sem chave: (None, None, [], "sem_chave")
      - chave tem, mas ninguem respondeu (sem internet, quota,
        chave recusada...): (None, None, avisos, "falhou")
    Nunca devolve resposta enlatada se passando por IA."""
    cfg = ler_config() if cfg is None else cfg
    if not estado(cfg)["configurada"]:
        return None, None, [], "sem_chave"
    resposta, prov, avisos = responder(
        texto, cfg, avisar=avisar, sistema=sistema, timeout=timeout)
    if resposta:
        return resposta, PROVEDORES[prov][0], avisos, None
    return None, None, avisos, "falhou"


MSG_SEM_CHAVE = (
    "Ainda não tenho IA configurada, então não consigo conversar "
    "de verdade — e não vou fingir. Aperta Configurar IA, cola "
    "uma chave grátis (Groq/Gemini, sem cartão) e salva. Ações "
    "locais funcionam sem IA: abrir apps, calcular, lembrete, "
    "nota e criar app no Muft.")

MSG_FALHOU = (
    "Sua IA está configurada, mas nenhuma respondeu agora — "
    "confere a internet e a chave em Configurar IA. Não vou "
    "inventar uma resposta. As ações locais seguem funcionando "
    "sem IA.")
