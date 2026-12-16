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
import json, urllib.error, urllib.request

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


def _chamar(item, texto, timeout=30):
    nome, url_padrao, modelo_padrao, _link, _nota = PROVEDORES[item["provedor"]]
    corpo = json.dumps({
        "model": item["modelo"] or modelo_padrao,
        "messages": [{"role": "system", "content": SISTEMA},
                     {"role": "user", "content": texto}]}).encode()
    req = urllib.request.Request(
        item["url"] or url_padrao, data=corpo, headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {item['chave']}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    return d["choices"][0]["message"]["content"].strip()


def responder(texto, cfg, avisar=None):
    """Tenta a fila de IAs na nuvem na ordem. Devolve
    (resposta, provedor_usado, avisos) ou (None, None, avisos) se
    nenhuma nuvem respondeu (ai quem chama cai pro local/offline).
    avisar(texto) e chamado a cada troca, pra mostrar na tela."""
    avisos = []
    fila = [i for i in fila_da_config(cfg) if i["chave"]]
    for pos, item in enumerate(fila):
        nome = PROVEDORES[item["provedor"]][0]
        try:
            resposta = _chamar(item, texto)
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
            aviso = (f"Crédito do {nome} acabou ({motivo}), "
                     f"troquei pra {nome_prox}.")
        else:
            aviso = f"{nome} não respondeu ({motivo})."
        avisos.append(aviso)
        if avisar:
            avisar(aviso)
    return None, None, avisos
