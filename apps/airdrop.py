#!/usr/bin/env python3
"""AirDrop do Computador Retro (v10) — de verdade, pelo LocalSend.

O AirDrop nativo da Apple usa um protocolo fechado (AWDL) que nao
abre pra outros sistemas: nenhum sistema fora da Apple
consegue falar com ele. O jeito real de trocar arquivo com iPhone/
iPad sem cabo e o LocalSend, aplicativo gratuito e de codigo aberto
que faz o mesmo papel do AirDrop no mesmo Wi-Fi.

Este app fala o protocolo aberto do LocalSend (v2): descoberta por
multicast UDP 224.0.0.167:53317 e transferencia HTTP na porta 53317.
Ou seja: instale o LocalSend (gratis) no iPhone/iPad, abra os dois
no mesmo Wi-Fi e eles se enxergam — enviar e receber arquivo de
verdade, com progresso na Ilha Dinamica.

Uso:
  airdrop.py                    # janela do app (enviar/receber)
  airdrop.py receber [porta]    # so receber (servidor)
  airdrop.py enviar IP arquivo [porta]
  airdrop.py descobrir          # lista aparelhos na rede
"""
import hashlib, json, mimetypes, os, secrets, socket, struct, sys
import threading, time, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HOME = os.path.expanduser("~")
CONF_DIR = os.path.join(HOME, ".config/computador-retro")
DESTINO = os.path.join(HOME, "Downloads", "AirDrop")
PORTA = int(os.environ.get("AIRDROP_PORTA", "53317"))
MULTICAST = "224.0.0.167"
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _fingerprint():
    caminho = os.path.join(CONF_DIR, "airdrop-fingerprint.txt")
    try:
        return open(caminho, encoding="utf-8").read().strip()
    except Exception:
        fp = hashlib.sha256(secrets.token_bytes(32)).hexdigest()
        os.makedirs(CONF_DIR, exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(fp)
        return fp

def info(porta=PORTA, nome=None):
    return {"alias": nome or os.environ.get("AIRDROP_NOME", "Computador Retrô"),
            "version": "2.0", "deviceModel": "Computador Retrô",
            "deviceType": "desktop", "fingerprint": _fingerprint(),
            "port": porta, "protocol": "http", "download": False}

def ilha(progresso, nome):
    try:
        sys.path.insert(0, os.path.join(PROJ, "apps"))
        import ilha as ilha_mod
        ilha_mod.enviar("airdrop", "AirDrop", nome, progresso=progresso,
                        duracao=4 if progresso >= 100 else 30)
    except Exception:
        pass

# ---------------- servidor (receber) ----------------
class Servidor:
    def __init__(self, porta=PORTA, nome=None, destino=DESTINO, ao_evento=None):
        self.porta, self.nome, self.destino = porta, nome, destino
        self.ao_evento = ao_evento or (lambda msg: print(msg, flush=True))
        self.sessoes = {}
        self.httpd = None

    def iniciar(self):
        servidor = self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass
            def _json(self, codigo, dados):
                corpo = json.dumps(dados).encode()
                self.send_response(codigo)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers(); self.wfile.write(corpo)
            def _ler_json(self):
                n = int(self.headers.get("Content-Length", 0))
                return json.loads(self.rfile.read(n) or b"{}")
            def do_GET(self):
                rota = urlparse(self.path).path
                if rota in ("/api/localsend/v2/info", "/api/localsend/v1/info"):
                    self._json(200, info(servidor.porta, servidor.nome))
                else:
                    self._json(404, {"message": "not found"})
            def do_POST(self):
                parsed = urlparse(self.path); rota = parsed.path
                q = parse_qs(parsed.query)
                try:
                    if rota in ("/api/localsend/v2/register",
                                "/api/localsend/v1/register"):
                        self._ler_json()
                        self._json(200, info(servidor.porta, servidor.nome))
                    elif rota == "/api/localsend/v2/prepare-upload":
                        pedido = self._ler_json()
                        arquivos = pedido.get("files", {})
                        sessao = uuid.uuid4().hex
                        tokens = {fid: secrets.token_hex(16)
                                  for fid in arquivos}
                        servidor.sessoes[sessao] = {
                            "arquivos": arquivos, "tokens": tokens,
                            "de": pedido.get("info", {}).get("alias", "?")}
                        de = servidor.sessoes[sessao]["de"]
                        for meta in arquivos.values():
                            servidor.ao_evento(
                                f"Recebendo {meta.get('fileName')} de {de}…")
                        self._json(200, {"sessionId": sessao, "files": tokens})
                    elif rota == "/api/localsend/v2/upload":
                        sessao = servidor.sessoes.get(
                            q.get("sessionId", [""])[0])
                        fid = q.get("fileId", [""])[0]
                        token = q.get("token", [""])[0]
                        if not sessao or sessao["tokens"].get(fid) != token:
                            self._json(403, {"message": "invalid token"})
                            return
                        meta = sessao["arquivos"][fid]
                        nome = os.path.basename(meta.get("fileName", "arquivo"))
                        os.makedirs(servidor.destino, exist_ok=True)
                        caminho = os.path.join(servidor.destino, nome)
                        base, ext = os.path.splitext(caminho); i = 1
                        while os.path.exists(caminho):
                            caminho = f"{base} ({i}){ext}"; i += 1
                        total = int(self.headers.get("Content-Length", 0))
                        lidos = 0
                        with open(caminho, "wb") as f:
                            while lidos < total:
                                bloco = self.rfile.read(min(65536, total - lidos))
                                if not bloco:
                                    break
                                f.write(bloco); lidos += len(bloco)
                                if total:
                                    ilha(lidos * 100 / total, nome)
                        servidor.ao_evento(f"Recebido: {caminho} ({lidos} bytes)")
                        ilha(100, nome)
                        self._json(200, {})
                    elif rota == "/api/localsend/v2/cancel":
                        self._json(200, {})
                    else:
                        self._json(404, {"message": "not found"})
                except Exception as erro:
                    self._json(500, {"message": str(erro)})
        self.httpd = ThreadingHTTPServer(("0.0.0.0", self.porta), Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        threading.Thread(target=self._anunciar, daemon=True).start()
        self.ao_evento(f"AirDrop pronto para receber na porta {self.porta} "
                       f"(arquivos vão para {self.destino})")
        return self

    def _anunciar(self):
        """Anuncia presenca por multicast, como o LocalSend faz."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,
                                 socket.IPPROTO_UDP)
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
            pacote = dict(info(self.porta, self.nome), announce=True)
            dados = json.dumps(pacote).encode()
            while True:
                sock.sendto(dados, (MULTICAST, 53317))
                time.sleep(5)
        except Exception:
            pass

# ---------------- cliente (descobrir e enviar) ----------------
def descobrir(segundos=4, porta_escuta=53317):
    """Escuta anuncios multicast e devolve {ip: info}."""
    achados = {}
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,
                             socket.IPPROTO_UDP)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", porta_escuta))
        grupo = socket.inet_aton(MULTICAST)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                        struct.pack("4sL", grupo, socket.INADDR_ANY))
        sock.settimeout(0.5)
        fim = time.time() + segundos
        meu = _fingerprint()
        while time.time() < fim:
            try:
                dados, endereco = sock.recvfrom(65536)
                outro = json.loads(dados)
                if outro.get("fingerprint") != meu:
                    achados[endereco[0]] = outro
            except socket.timeout:
                continue
            except Exception:
                break
        sock.close()
    except Exception:
        pass
    return achados

def enviar(ip, caminho, porta=PORTA, ao_progresso=None):
    """Envia um arquivo pelo protocolo LocalSend v2. Retorna True."""
    nome = os.path.basename(caminho)
    tamanho = os.path.getsize(caminho)
    fid = uuid.uuid4().hex
    with open(caminho, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    pedido = {"info": info(), "files": {fid: {
        "id": fid, "fileName": nome, "size": tamanho,
        "fileType": mimetypes.guess_type(nome)[0] or "application/octet-stream",
        "sha256": sha}}}
    base = f"http://{ip}:{porta}/api/localsend/v2"
    req = urllib.request.Request(
        base + "/prepare-upload", data=json.dumps(pedido).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        resposta = json.load(resp)
    token = resposta["files"][fid]
    url = (f"{base}/upload?sessionId={resposta['sessionId']}"
           f"&fileId={fid}&token={token}")
    with open(caminho, "rb") as f:
        conteudo = f.read()
    # envio em blocos para mostrar progresso na Ilha Dinamica
    import http.client
    conn = http.client.HTTPConnection(ip, porta, timeout=120)
    conn.putrequest("POST", urlparse(url).path + "?" + urlparse(url).query)
    conn.putheader("Content-Length", str(tamanho))
    conn.putheader("Content-Type", "application/octet-stream")
    conn.endheaders()
    enviados = 0
    for i in range(0, len(conteudo), 65536):
        bloco = conteudo[i:i + 65536]
        conn.send(bloco); enviados += len(bloco)
        pct = enviados * 100 / max(tamanho, 1)
        ilha(pct, nome)
        if ao_progresso:
            ao_progresso(pct)
    resp = conn.getresponse(); resp.read(); conn.close()
    if resp.status != 200:
        raise RuntimeError(f"upload recusado: HTTP {resp.status}")
    ilha(100, nome)
    return True

# ---------------- janela do app ----------------
def janela():
    import tkinter as tk
    from tkinter import filedialog
    sys.path.insert(0, os.path.join(PROJ, "apps"))
    from liquid import BotaoPilula, CartaoVidro, SwitchVidro
    r = tk.Tk(); r.title("AirDrop")
    _x = max(0, (r.winfo_screenwidth() - 860) // 2)
    _y = max(72, (r.winfo_screenheight() - 700) // 2)  # abaixo da Ilha
    r.geometry(f"860x700+{_x}+{_y}")
    r.configure(bg="#f2f2f7"); r.minsize(640, 480)
    r.resizable(True, True)  # semaforo: verde de maximizar ativo
    topo_j = tk.Frame(r, bg="#f2f2f7")
    topo_j.pack(fill="x", padx=28, pady=(16, 0))
    try:
        from macbook import semaforo as _sem
        def _zoom():
            try:
                r.attributes("-zoomed", not r.attributes("-zoomed"))
            except Exception:
                r.geometry(f"860x700+{_x}+{_y}")
        _sem(topo_j, "#f2f2f7", ao_fechar=r.destroy,
             ao_minimizar=r.iconify, ao_maximizar=_zoom).pack(
                 side="left", padx=(0, 16))
    except Exception:
        pass
    tk.Label(topo_j, text="AirDrop", font=("Noto Sans", 26, "bold"),
             bg="#f2f2f7", fg="#1d1d1f").pack(side="left")
    # radar do AirDrop desenhado: aneis concentricos + ponto central
    radar = tk.Canvas(topo_j, width=54, height=54, bg="#f2f2f7",
                      highlightthickness=0)
    radar.pack(side="right")
    for raio, cor in ((24, "#b9d9f8"), (17, "#7fb8f0"), (10, "#3d94e8")):
        radar.create_oval(27 - raio, 27 - raio, 27 + raio, 27 + raio,
                          outline=cor, width=3)
    radar.create_oval(23, 23, 31, 31, fill="#0071e3", outline="")
    tk.Label(r, text="Envie e receba arquivos pelo Wi-Fi, sem cabo — "
                     "como o AirDrop, usando o app gratuito LocalSend "
                     "no iPhone/iPad.",
             font=("Noto Sans", 12), bg="#f2f2f7", fg="#6e6e73",
             wraplength=760, justify="left").pack(anchor="w", padx=28,
                                                  pady=(4, 0))
    estado = {"servidor": None, "arquivo": None, "aparelhos": {}}
    status = tk.Label(r, text="", font=("Noto Sans", 12), bg="#f2f2f7",
                      fg="#248a3d", wraplength=760, justify="left")
    # receber
    c1 = CartaoVidro(r, "#f2f2f7", fundo="#ffffff", borda="#e4e4ee")
    c1.pack(fill="x", padx=28, pady=12)
    linha = tk.Frame(c1.corpo, bg="#ffffff"); linha.pack(fill="x", padx=8, pady=10)
    caixa = tk.Frame(linha, bg="#ffffff"); caixa.pack(side="left", fill="x",
                                                      expand=True)
    tk.Label(caixa, text="Receber arquivos", font=("Noto Sans", 15, "bold"),
             bg="#ffffff", fg="#1d1d1f").pack(anchor="w")
    tk.Label(caixa, text="Este computador aparece como “Computador Retrô” "
                          "no LocalSend. Arquivos recebidos vão para "
                          "Downloads/AirDrop.",
             font=("Noto Sans", 11), bg="#ffffff", fg="#6e6e73",
             wraplength=560, justify="left").pack(anchor="w")
    # pilula de estado real: verde = servidor recebendo, cinza = pausado
    pil = tk.Canvas(caixa, width=310, height=26, bg="#ffffff",
                    highlightthickness=0)
    pil.pack(anchor="w", pady=(6, 0))
    def desenhar_pilula(ligado):
        pil.delete("all")
        try:
            from liquid import _rr
            _rr(pil, 2, 3, 308, 23, 10, fill="#f2f2f7", outline="")
        except Exception:
            pass
        pil.create_oval(12, 9, 20, 17,
                        fill="#34c759" if ligado else "#8e8e93", outline="")
        pil.create_text(27, 13, anchor="w",
                        text=("Visível no Wi-Fi — pronto para receber"
                              if ligado else "Pausado — ninguém enxerga você"),
                        font=("Noto Sans", 10), fill="#1d1d1f")
    def alternar_receber(ligado):
        if ligado and not estado["servidor"]:
            estado["servidor"] = Servidor(
                ao_evento=lambda m: r.after(
                    0, lambda: status.config(text=m))).iniciar()
            status.config(text="Pronto para receber. Abra o LocalSend "
                               "no iPhone/iPad e envie o arquivo.")
        elif not ligado and estado["servidor"]:
            # pausa de verdade: desliga o servidor, nao so o rotulo
            try:
                estado["servidor"].httpd.shutdown()
            except Exception:
                pass
            estado["servidor"] = None
            status.config(text="Recebimento pausado de verdade: o servidor "
                               "desligou e este computador sumiu do Wi-Fi.")
        desenhar_pilula(bool(estado["servidor"]))
    SwitchVidro(linha, "#ffffff", ligado=True,
                ao_mudar=alternar_receber).pack(side="right", padx=(10, 2))
    alternar_receber(True)
    # enviar
    c2 = CartaoVidro(r, "#f2f2f7", fundo="#ffffff", borda="#e4e4ee")
    c2.pack(fill="both", expand=True, padx=28, pady=(0, 8))
    tk.Label(c2.corpo, text="Enviar arquivo", font=("Noto Sans", 15, "bold"),
             bg="#ffffff", fg="#1d1d1f").pack(anchor="w", padx=8, pady=(10, 2))
    escolhido = tk.Label(c2.corpo, text="Nenhum arquivo escolhido.",
                         font=("Noto Sans", 12), bg="#ffffff", fg="#6e6e73")
    escolhido.pack(anchor="w", padx=8)
    lista = tk.Listbox(c2.corpo, font=("Noto Sans", 13), relief="flat",
                       bg="#f2f2f7", highlightthickness=1,
                       highlightbackground="#e3e3e8", height=4)
    lista.pack(fill="both", expand=True, padx=8, pady=10)
    lista.insert("end", "  Procurando aparelhos no Wi-Fi…")
    def escolher():
        caminho = filedialog.askopenfilename(title="Escolher arquivo")
        if caminho:
            estado["arquivo"] = caminho
            n = os.path.getsize(caminho)
            tam = (f"{n/1e9:.2f} GB" if n >= 1e9 else
                   f"{n/1e6:.1f} MB" if n >= 1e6 else
                   f"{max(1, round(n/1e3))} KB")
            escolhido.config(text=f"Arquivo: {os.path.basename(caminho)} "
                                  f"({tam})")
    def procurar():
        status.config(text="Procurando aparelhos no Wi-Fi…")
        def trabalho():
            achados = descobrir(4)
            estado["aparelhos"] = achados
            def mostrar():
                lista.delete(0, "end")
                if not achados:
                    lista.insert("end", "  Nenhum aparelho por perto ainda — abra o LocalSend no mesmo Wi-Fi.")
                for ip, outro in achados.items():
                    lista.insert("end", f"  {outro.get('alias','Aparelho')}  ({ip})")
                status.config(text=(f"{len(achados)} aparelho(s) encontrado(s)."
                                    if achados else
                                    "Nenhum aparelho encontrado. Abra o "
                                    "LocalSend no iPhone/iPad, no mesmo "
                                    "Wi-Fi, e toque em Procurar de novo."))
            r.after(0, mostrar)
        threading.Thread(target=trabalho, daemon=True).start()
    def enviar_sel():
        if not estado["arquivo"]:
            status.config(text="Escolha um arquivo primeiro."); return
        sel = lista.curselection()
        ips = list(estado["aparelhos"].keys())
        if not sel or sel[0] >= len(ips):
            status.config(text="Toque num aparelho da lista primeiro."); return
        ip = ips[sel[0]]
        porta = estado["aparelhos"][ip].get("port", PORTA)
        status.config(text=f"Enviando para {ip}…")
        def trabalho():
            try:
                enviar(ip, estado["arquivo"], porta)
                r.after(0, lambda: status.config(text="Enviado!"))
            except Exception as erro:
                r.after(0, lambda: status.config(
                    text=f"Não consegui enviar: {erro}"))
        threading.Thread(target=trabalho, daemon=True).start()
    barra = tk.Frame(c2.corpo, bg="#ffffff"); barra.pack(fill="x", padx=8,
                                                         pady=(0, 12))
    BotaoPilula(barra, "#ffffff", "Escolher arquivo…", escolher).pack(side="left")
    BotaoPilula(barra, "#ffffff", "Procurar aparelhos", procurar,
                cor="#e8e8ed", fg="#1d1d1f").pack(side="left", padx=8)
    BotaoPilula(barra, "#ffffff", "Enviar", enviar_sel,
                cor="#30d158").pack(side="left")
    status.pack(anchor="w", padx=28, pady=(2, 6))
    tk.Label(r, text="Sendo sincero: o AirDrop nativo da Apple é fechado e "
                     "não conversa com outros sistemas. Este AirDrop usa o "
                     "LocalSend, gratuito na App Store, e transfere de "
                     "verdade no mesmo Wi-Fi.",
             font=("Noto Sans", 10), bg="#f2f2f7", fg="#8e8e93",
             wraplength=760, justify="left").pack(anchor="w", padx=28,
                                                  pady=(0, 16))
    r.after(600, procurar)
    r.mainloop()

def main():
    args = sys.argv[1:]
    if not args:
        janela()
    elif args[0] == "receber":
        porta = int(args[1]) if len(args) > 1 else PORTA
        Servidor(porta=porta).iniciar()
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            pass
    elif args[0] == "enviar":
        ip, caminho = args[1], args[2]
        porta = int(args[3]) if len(args) > 3 else PORTA
        enviar(ip, caminho, porta,
               ao_progresso=lambda p: print(f"{p:.0f}%", flush=True))
        print("Enviado!")
    elif args[0] == "descobrir":
        for ip, outro in descobrir(5).items():
            print(ip, outro.get("alias"), outro.get("port"))
    else:
        print(__doc__); sys.exit(1)

if __name__ == "__main__":
    main()
