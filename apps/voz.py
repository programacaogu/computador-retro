#!/usr/bin/env python3
"""Voz do Skydive (v10.8): ele fala, o sistema entende, executa e
RESPONDE FALANDO.

Ouvir (nesta ordem, com troca automatica igual a fila de IAs):
 1. Whisper na nuvem via Groq (plano gratis, chave dele) — se o
    credito acabar (429), avisa e cai pro proximo;
 2. Gemini na nuvem (audio inline, chave dele);
 3. Vosk local em portugues (~52 MB, offline, leve pra UTM);
 4. whisper/whisper-cpp se estiver instalado.
Falar: Piper local pt-BR (~63 MB, offline) > edge-tts > espeak-ng.
Instalar tudo: instalar-voz.sh (venv proprio, sem mexer no sistema).
"""
import base64, json, os, re, shutil, subprocess, sys, urllib.error
import urllib.request, uuid

DADOS = os.path.expanduser("~/.local/share/computador-retro")
VENV = os.path.join(DADOS, "venv-voz")
MODELO_VOSK = os.environ.get(
    "CR_VOSK_MODELO", os.path.join(DADOS, "vosk-modelo-pt"))
VOZ_PIPER = os.environ.get(
    "CR_PIPER_VOZ", os.path.join(DADOS, "voz-piper-pt.onnx"))


def _python_voz():
    p = os.path.join(VENV, "bin", "python")
    return p if os.path.exists(p) else sys.executable


def _chave(cfg, provedor):
    for item in (cfg or {}).get("fila_ias") or []:
        if item.get("provedor") == provedor and item.get("chave"):
            return item["chave"].strip()
    if (cfg or {}).get("provedor") == provedor:
        return ((cfg or {}).get("chave") or "").strip()
    return ""


def _groq_whisper(wav, chave):
    limite = uuid.uuid4().hex
    with open(wav, "rb") as f:
        audio = f.read()
    partes = []
    for nome, valor in (("model", "whisper-large-v3-turbo"),
                        ("language", "pt")):
        partes.append(f"--{limite}\r\nContent-Disposition: form-data; "
                      f'name="{nome}"\r\n\r\n{valor}\r\n'.encode())
    partes.append(f"--{limite}\r\nContent-Disposition: form-data; "
                  f'name="file"; filename="voz.wav"\r\n'
                  f"Content-Type: audio/wav\r\n\r\n".encode()
                  + audio + b"\r\n")
    partes.append(f"--{limite}--\r\n".encode())
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/audio/transcriptions",
        data=b"".join(partes), headers={
            "Authorization": f"Bearer {chave}",
            "Content-Type": f"multipart/form-data; boundary={limite}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r).get("text", "").strip()


def _gemini_audio(wav, chave):
    with open(wav, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    corpo = json.dumps({"contents": [{"parts": [
        {"text": "Transcreva este audio em portugues, so o texto falado."},
        {"inline_data": {"mime_type": "audio/wav", "data": b64}}]}]}).encode()
    req = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.0-flash:generateContent?key={chave}",
        data=corpo, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    return d["candidates"][0]["content"]["parts"][0]["text"].strip()


def _vosk_local(wav):
    codigo = (
        "import wave,json,sys\n"
        "from vosk import Model,KaldiRecognizer\n"
        "wf=wave.open(sys.argv[2])\n"
        "rec=KaldiRecognizer(Model(sys.argv[1]),wf.getframerate())\n"
        "txt=''\n"
        "while True:\n"
        " d=wf.readframes(4000)\n"
        " if not d: break\n"
        " if rec.AcceptWaveform(d): txt+=json.loads(rec.Result())['text']+' '\n"
        "txt+=json.loads(rec.FinalResult())['text']\n"
        "print(txt.strip())\n")
    r = subprocess.run([_python_voz(), "-c", codigo, MODELO_VOSK, wav],
                       capture_output=True, text=True, timeout=180)
    return (r.stdout or "").strip().splitlines()[-1] if r.stdout.strip() else ""


def transcrever(wav, cfg=None, avisar=None):
    """Audio -> texto, trocando de IA se o credito acabar.
    Devolve (texto, origem, avisos)."""
    avisos = []
    tentativas = []
    if _chave(cfg, "groq"):
        tentativas.append(("Groq Whisper (nuvem)",
                           lambda: _groq_whisper(wav, _chave(cfg, "groq"))))
    if _chave(cfg, "gemini"):
        tentativas.append(("Gemini (nuvem)",
                           lambda: _gemini_audio(wav, _chave(cfg, "gemini"))))
    if os.path.isdir(MODELO_VOSK):
        tentativas.append(("Vosk local", lambda: _vosk_local(wav)))
    for nome, fn in tentativas:
        try:
            texto = fn()
            if texto:
                return texto, nome, avisos
            motivo = "não entendeu"
        except urllib.error.HTTPError as e:
            motivo = ("crédito/quota acabou" if e.code in (402, 429)
                      else f"erro {e.code}")
        except Exception as e:
            motivo = type(e).__name__
        aviso = f"{nome}: {motivo}, trocando de reconhecedor."
        avisos.append(aviso)
        if avisar:
            avisar(aviso)
    return "", "", avisos


_NUMEROS = {"zero": 0, "um": 1, "uma": 1, "dois": 2, "duas": 2,
            "tres": 3, "três": 3, "quatro": 4, "cinco": 5, "seis": 6,
            "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11,
            "doze": 12, "treze": 13, "catorze": 14, "quinze": 15,
            "dezesseis": 16, "dezessete": 17, "dezoito": 18,
            "dezenove": 19, "vinte": 20, "trinta": 30, "quarenta": 40,
            "cinquenta": 50, "sessenta": 60, "setenta": 70,
            "oitenta": 80, "noventa": 90, "cem": 100, "cento": 100,
            "duzentos": 200, "trezentos": 300, "quatrocentos": 400,
            "quinhentos": 500, "seiscentos": 600, "setecentos": 700,
            "oitocentos": 800, "novecentos": 900, "mil": 1000}


def normalizar_comando(texto):
    """'duzentos e cinquenta mais dez por cento' -> '250 + 10%'."""
    t = " " + texto.lower().strip() + " "
    t = t.replace(" por cento", "%").replace(" mais ", " + ")
    t = t.replace(" menos ", " - ").replace(" vezes ", " x ")
    t = t.replace(" dividido por ", " / ")
    padrao = re.compile(r"\b(?:" + "|".join(_NUMEROS) +
                        r")(?:\s+e\s+(?:" + "|".join(_NUMEROS) + r"))*\b")

    def troca(m):
        total = 0
        for palavra in m.group(0).split():
            if palavra in _NUMEROS:
                v = _NUMEROS[palavra]
                total = total * v if v == 1000 and total else total + v
        return str(total)
    return padrao.sub(troca, t).strip()


def gravar(destino, segundos=7, parar=None):
    """Grava do microfone (parec/arecord). False se nao ha microfone."""
    for cmd in (["parec", "--file-format=wav", "--rate=16000",
                 "--channels=1", destino],
                ["arecord", "-q", "-f", "S16_LE", "-r", "16000",
                 "-c", "1", destino]):
        if not shutil.which(cmd[0]):
            continue
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
            limite = segundos * 10
            while limite > 0 and proc.poll() is None:
                if parar and parar():
                    break
                subprocess.run(["sleep", "0.1"])
                limite -= 1
            proc.terminate()
            return os.path.exists(destino) and os.path.getsize(destino) > 8000
        except Exception:
            continue
    return False


def tem_microfone():
    for cmd in (["parec", "--list-sources"], ["arecord", "-l"]):
        if shutil.which(cmd[0]):
            r = subprocess.run(cmd, capture_output=True, text=True)
            if "Source" in (r.stdout or "") or "card" in (r.stdout or ""):
                return True
    return False


def gerar_fala(texto, destino):
    """Texto -> arquivo de audio falado. Devolve a origem ou ''."""
    piper = os.path.join(VENV, "bin", "piper")
    if os.path.exists(VOZ_PIPER) and (os.path.exists(piper)
                                      or shutil.which("piper")):
        r = subprocess.run([piper if os.path.exists(piper) else "piper",
                            "-m", VOZ_PIPER, "-f", destino],
                           input=texto.encode(), capture_output=True,
                           timeout=120)
        if r.returncode == 0 and os.path.exists(destino):
            return "Piper local pt-BR"
    edge = os.path.join(VENV, "bin", "edge-tts")
    if os.path.exists(edge) or shutil.which("edge-tts"):
        mp3 = destino + ".mp3"
        r = subprocess.run([edge if os.path.exists(edge) else "edge-tts",
                            "--voice", "pt-BR-FranciscaNeural",
                            "--text", texto, "--write-media", mp3],
                           capture_output=True, timeout=60)
        if r.returncode == 0 and os.path.exists(mp3):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3,
                            destino], capture_output=True)
            if os.path.exists(destino):
                return "edge-tts (nuvem gratis)"
    for nome in ("espeak-ng", "espeak"):
        if shutil.which(nome):
            r = subprocess.run([nome, "-v", "pt-br", "-w", destino, texto],
                               capture_output=True, timeout=60)
            if r.returncode == 0 and os.path.exists(destino):
                return nome + " local"
    return ""


def falar(texto):
    """Gera e toca a resposta falada. Devolve a origem ou ''."""
    limpo = re.sub(r"[*#>`]", "", texto or "").strip()
    if not limpo:
        return ""
    destino = f"/tmp/skydive-resposta-{os.getpid()}.wav"
    origem = gerar_fala(limpo[:600], destino)
    if not origem:
        return ""
    for cmd in (["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet",
                 destino], ["paplay", destino], ["aplay", "-q", destino]):
        if shutil.which(cmd[0]):
            subprocess.run(cmd, capture_output=True, timeout=120)
            break
    return origem
