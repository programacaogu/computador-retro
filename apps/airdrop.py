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
        self._anunciando = False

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
        class _ServidorHTTP(ThreadingHTTPServer):
            # religar logo depois de pausar nao pode dar
            # 'porta ocupada' (TIME_WAIT do socket anterior)
            allow_reuse_address = True
            daemon_threads = True
        self.httpd = _ServidorHTTP(("0.0.0.0", self.porta), Handler)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        threading.Thread(target=self._anunciar, daemon=True).start()
        self.ao_evento(f"AirDrop pronto para receber na porta {self.porta} "
                       f"(arquivos vão para {self.destino})")
        return self

    def parar(self):
        """Para de verdade: fecha o servidor e o anuncio no Wi-Fi
        (antes o anuncio continuava mesmo com o recebimento
        pausado, e a pilula dizia que ninguem enxergava)."""
        self._anunciando = False
        if self.httpd:
            try:
                self.httpd.shutdown()
            except Exception:
                pass
            try:
                self.httpd.server_close()
            except Exception:
                pass
            self.httpd = None

    def _anunciar(self):
        """Anuncia presenca por multicast, como o LocalSend faz."""
        self._anunciando = True
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,
                                 socket.IPPROTO_UDP)
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
            pacote = dict(info(self.porta, self.nome), announce=True)
            dados = json.dumps(pacote).encode()
            while self._anunciando:
                sock.sendto(dados, (MULTICAST, 53317))
                for _ in range(10):
                    if not self._anunciando:
                        break
                    time.sleep(0.5)
            sock.close()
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
    import tkinter.font as tkfont
    from macbook import (abrir_arquivo, salvar_arquivo)
    sys.path.insert(0, os.path.join(PROJ, "apps"))
    from liquid import BotaoPilula, CartaoVidro, SwitchVidro, _rr
    FUNDO = "#f2f2f7"
    r = tk.Tk(); r.title("AirDrop")
    _x = max(0, (r.winfo_screenwidth() - 860) // 2)
    _y = max(72, (r.winfo_screenheight() - 740) // 2)  # abaixo da Ilha
    r.geometry(f"860x740+{_x}+{_y}")
    r.configure(bg=FUNDO, cursor="arrow"); r.minsize(640, 520)
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(r, w=860, h=740)
    except Exception:
        pass
    r.resizable(True, True)  # semaforo: verde de maximizar ativo
    # Coluna centrada em largura de leitura: no zoom os cartoes
    # nao esticam de ponta a ponta com o texto estreito nem
    # sobra meio ecra vazio embaixo (foto antes 10:21).
    coluna = tk.Frame(r, bg=FUNDO)
    coluna.pack(fill="both", expand=True, padx=28, pady=(16, 14))
    topo_j = tk.Frame(coluna, bg=FUNDO)
    topo_j.pack(fill="x")
    try:
        from macbook import semaforo as _sem
        def _zoom():
            from macbook import alternar_zoom
            alternar_zoom(r)
        _sem(topo_j, FUNDO, ao_fechar=r.destroy,
             ao_minimizar=r.iconify, ao_maximizar=_zoom).pack(
                 side="left", padx=(0, 16))
    except Exception:
        pass
    tk.Label(topo_j, text="AirDrop", font=("Noto Sans", 26, "bold"),
             bg=FUNDO, fg="#1d1d1f").pack(side="left")
    # Radar no fundinho branco igual ao do iPad (2026-12-24):
    # squircle branco com fio de borda e sombra macia, glifo
    # centrado e alinhado com o titulo (antes ia solto).
    radar = tk.Canvas(topo_j, width=64, height=64, bg=FUNDO,
                      highlightthickness=0)
    radar.pack(side="right")
    _rr(radar, 5, 7, 60, 62, 15, fill="#dcdce6", outline="")
    _rr(radar, 4, 3, 59, 58, 15, fill="#ffffff", outline="#e3e3ea")
    for raio, cor in ((19, "#b9d9f8"), (13, "#7fb8f0"), (7, "#3d94e8")):
        radar.create_oval(31.5 - raio, 30.5 - raio, 31.5 + raio,
                          30.5 + raio, outline=cor, width=3)
    radar.create_oval(28.5, 27.5, 34.5, 33.5, fill="#0071e3",
                      outline="")
    subtitulo = tk.Label(
        coluna, text="Envie e receba arquivos pelo Wi-Fi, sem cabo — "
                     "como o AirDrop, usando o app gratuito LocalSend "
                     "no iPhone/iPad.",
        font=("Noto Sans", 12), bg=FUNDO, fg="#6e6e73",
        wraplength=760, justify="left")
    subtitulo.pack(anchor="w", pady=(6, 0))
    fio = tk.Frame(coluna, bg="#dcdce4", height=1)
    fio.pack(fill="x", pady=(12, 0))
    estado = {"servidor": None, "arquivo": None, "aparelhos": {},
              "sel": None, "hover": None, "procurando": True}
    # Area do aviso com altura reservada: trocar o texto nao
    # empurra os cartoes. Cor pelo tipo: verde ok, ambar aviso.
    area_status = tk.Frame(coluna, bg=FUNDO, height=42)
    status = tk.Label(area_status, text="", font=("Noto Sans", 12),
                      bg=FUNDO, fg="#248a3d", wraplength=760,
                      justify="left")

    def definir_status(texto, tipo="ok"):
        cores = {"ok": "#248a3d", "aviso": "#b25e09",
                 "neutro": "#6e6e73"}
        status.config(text=texto, fg=cores.get(tipo, "#248a3d"))

    # receber
    c1 = CartaoVidro(coluna, FUNDO, fundo="#ffffff", borda="#e4e4ee")
    c1.pack(fill="x", pady=(12, 12))
    linha = tk.Frame(c1.corpo, bg="#ffffff")
    linha.pack(fill="x", padx=10, pady=12)
    caixa = tk.Frame(linha, bg="#ffffff")
    caixa.pack(side="left", fill="x", expand=True)
    tk.Label(caixa, text="Receber arquivos",
             font=("Noto Sans", 15, "bold"),
             bg="#ffffff", fg="#1d1d1f").pack(anchor="w")
    desc_receber = tk.Label(
        caixa, text="Este computador aparece como “Computador Retrô” "
                    "no LocalSend. Arquivos recebidos vão para "
                    "Downloads/AirDrop.",
        font=("Noto Sans", 11), bg="#ffffff", fg="#6e6e73",
        wraplength=560, justify="left")
    desc_receber.pack(anchor="w", pady=(2, 0))
    # Pilula de estado medida no texto (antes largura fixa de
    # 310px com sobra vazia no estado pausado).
    pil = tk.Canvas(caixa, width=200, height=28, bg="#ffffff",
                    highlightthickness=0)
    pil.pack(anchor="w", pady=(8, 0))
    fonte_pil = tkfont.Font(family="Noto Sans", size=10)

    def desenhar_pilula(ligado):
        texto = ("Visível no Wi-Fi — pronto para receber" if ligado
                 else "Pausado — ninguém enxerga você")
        largura = fonte_pil.measure(texto) + 44
        pil.configure(width=largura)
        pil.delete("all")
        _rr(pil, 1, 2, largura - 1, 26, 12, fill="#f2f2f7",
            outline="")
        pil.create_oval(13, 10, 21, 18,
                        fill="#34c759" if ligado else "#8e8e93",
                        outline="")
        pil.create_text(28, 14, anchor="w", text=texto,
                        font=fonte_pil, fill="#1d1d1f")

    interruptor = None

    def alternar_receber(ligado):
        if ligado and not estado["servidor"]:
            try:
                def _evento(m):
                    # sem caminho completo nem bytes na tela
                    if m.startswith("AirDrop pronto"):
                        return
                    if m.startswith("Recebido:"):
                        m = ("Arquivo recebido em "
                             "Downloads/AirDrop.")
                    r.after(0, lambda: definir_status(m))
                estado["servidor"] = Servidor(
                    ao_evento=_evento).iniciar()
            except Exception:
                # Porta ocupada nao pode deixar o interruptor
                # ligado com a pilula em 'Pausado' (bug da foto
                # antes): volta o interruptor e avisa.
                estado["servidor"] = None
                if interruptor is not None:
                    interruptor.ligado = False
                    interruptor._x = 16
                    interruptor._desenhar()
                definir_status("Não consegui ligar o recebimento "
                               "agora (porta ocupada). Tente de novo "
                               "em alguns segundos.", "aviso")
                desenhar_pilula(False)
                return
            definir_status("Pronto para receber. Abra o LocalSend "
                           "no iPhone/iPad e envie o arquivo.")
        elif not ligado and estado["servidor"]:
            # pausa de verdade: desliga servidor e anuncio
            estado["servidor"].parar()
            estado["servidor"] = None
            definir_status("Recebimento pausado de verdade: o "
                           "servidor desligou e este computador "
                           "sumiu do Wi-Fi.", "neutro")
        desenhar_pilula(bool(estado["servidor"]))

    interruptor = SwitchVidro(linha, "#ffffff", ligado=True,
                              ao_mudar=alternar_receber)
    interruptor.pack(side="right", padx=(14, 2))
    alternar_receber(True)

    # enviar
    c2 = CartaoVidro(coluna, FUNDO, fundo="#ffffff", borda="#e4e4ee",
                     preencher=True)
    c2.pack(fill="both", expand=True)
    tk.Label(c2.corpo, text="Enviar arquivo",
             font=("Noto Sans", 15, "bold"),
             bg="#ffffff", fg="#1d1d1f").pack(anchor="w", padx=10,
                                              pady=(12, 4))
    # Arquivo escolhido numa pilula medida, nao texto solto.
    escolhido = tk.Canvas(c2.corpo, width=230, height=30,
                          bg="#ffffff", highlightthickness=0)
    escolhido.pack(anchor="w", padx=10)
    fonte_esc = tkfont.Font(family="Noto Sans", size=11)

    def desenhar_escolhido(texto, ativo=False):
        largura = min(fonte_esc.measure(texto) + 40,
                      max(230, c2.corpo.winfo_width() - 20))
        escolhido.configure(width=largura)
        escolhido.delete("all")
        _rr(escolhido, 1, 2, largura - 1, 28, 13,
            fill="#e8f3fe" if ativo else "#f2f2f7", outline="")
        escolhido.create_oval(13, 11, 21, 19,
                               fill="#0071e3" if ativo else "#c7c7cc",
                               outline="")
        escolhido.create_text(28, 15, anchor="w", text=texto,
                              font=fonte_esc,
                              fill="#1d1d1f" if ativo else "#6e6e73")

    desenhar_escolhido("Nenhum arquivo escolhido.")
    # Lista de aparelhos arredondada (antes Listbox cinza de
    # cantos retos com vao vazio): linhas de 46px com divisores
    # recuados, selecao em pilula azul, estado vazio centrado
    # com o radar. Clique e setas do teclado selecionam.
    lista = tk.Canvas(c2.corpo, bg="#ffffff", highlightthickness=0,
                      height=140,
                      cursor="arrow", takefocus=True)
    lista.pack(fill="both", expand=True, padx=10, pady=10)

    def desenhar_lista():
        lista.delete("all")
        w, h = lista.winfo_width(), lista.winfo_height()
        if w < 80 or h < 60:
            return
        _rr(lista, 1, 1, w - 1, h - 1, 16, fill="#f2f2f7",
            outline="#e3e3e8")
        aparelhos = list(estado["aparelhos"].items())
        if not aparelhos:
            cx, cy = w // 2, h // 2 - 26
            for raio, cor in ((30, "#cfe6fb"), (21, "#a8d2f7"),
                              (12, "#7fb8f0")):
                lista.create_oval(cx - raio, cy - raio, cx + raio,
                                  cy + raio, outline=cor, width=4)
            lista.create_oval(cx - 4, cy - 4, cx + 4, cy + 4,
                              fill="#0071e3", outline="")
            texto = ("Procurando aparelhos no Wi-Fi…"
                     if estado["procurando"] else
                     "Nenhum aparelho por perto ainda")
            lista.create_text(cx, cy + 52, text=texto,
                              font=("Noto Sans", 13, "bold"),
                              fill="#1d1d1f")
            lista.create_text(
                cx, cy + 76,
                text="Abra o LocalSend no iPhone/iPad, no mesmo "
                     "Wi-Fi.",
                font=("Noto Sans", 11), fill="#6e6e73")
            return
        y = 8
        for i, (ip, outro) in enumerate(aparelhos):
            if y + 46 > h - 6:
                break
            if estado["sel"] == i:
                _rr(lista, 8, y, w - 8, y + 46, 12, fill="#0071e3",
                    outline="")
                cor_nome, cor_ip = "#ffffff", "#d6ebff"
            elif estado["hover"] == i:
                _rr(lista, 8, y, w - 8, y + 46, 12, fill="#e9e9ef",
                    outline="")
                cor_nome, cor_ip = "#1d1d1f", "#6e6e73"
            else:
                cor_nome, cor_ip = "#1d1d1f", "#6e6e73"
                if i:
                    lista.create_line(24, y, w - 24, y,
                                      fill="#e0e0e6")
            lista.create_oval(24, y + 17, 36, y + 29,
                              fill="#34c759", outline="")
            lista.create_text(48, y + 23, anchor="w",
                              text=outro.get("alias", "Aparelho"),
                              font=("Noto Sans", 13, "bold"),
                              fill=cor_nome)
            lista.create_text(w - 24, y + 23, anchor="e", text=ip,
                              font=("Noto Sans", 11), fill=cor_ip)
            y += 46

    def _linha_em(evento):
        aparelhos = list(estado["aparelhos"])
        i = (evento.y - 8) // 46
        return i if 0 <= i < len(aparelhos) else None

    def _clicar_lista(evento):
        i = _linha_em(evento)
        if i is not None:
            estado["sel"] = i
            lista.focus_set()
            desenhar_lista()

    def _hover_lista(evento):
        i = _linha_em(evento)
        lista.configure(cursor="hand2" if i is not None else "arrow")
        if i != estado["hover"]:
            estado["hover"] = i
            desenhar_lista()

    def _tecla_lista(evento):
        aparelhos = list(estado["aparelhos"])
        if not aparelhos:
            return
        atual = estado["sel"] if estado["sel"] is not None else -1
        if evento.keysym == "Down":
            estado["sel"] = min(len(aparelhos) - 1, atual + 1)
        elif evento.keysym == "Up":
            estado["sel"] = max(0, atual - 1)
        else:
            return
        desenhar_lista()

    lista.bind("<Button-1>", _clicar_lista)
    lista.bind("<Motion>", _hover_lista)
    lista.bind("<Leave>", lambda e: (estado.update(hover=None),
                                     desenhar_lista()))
    lista.bind("<Key>", _tecla_lista)
    lista.bind("<Configure>", lambda e: desenhar_lista())

    def escolher():
        caminho = abrir_arquivo(title="Escolher arquivo")
        if caminho:
            estado["arquivo"] = caminho
            n = os.path.getsize(caminho)
            tam = (f"{n/1e9:.2f} GB" if n >= 1e9 else
                   f"{n/1e6:.1f} MB" if n >= 1e6 else
                   f"{max(1, round(n/1e3))} KB")
            desenhar_escolhido(
                f"{os.path.basename(caminho)} ({tam})", ativo=True)

    def procurar():
        estado["procurando"] = True
        desenhar_lista()
        definir_status("Procurando aparelhos no Wi-Fi…", "neutro")
        def trabalho():
            achados = descobrir(4)
            estado["aparelhos"] = achados
            estado["sel"] = None
            estado["procurando"] = False
            def mostrar():
                desenhar_lista()
                if achados:
                    definir_status(
                        f"{len(achados)} aparelho(s) encontrado(s).")
                else:
                    definir_status(
                        "Nenhum aparelho encontrado. Abra o "
                        "LocalSend no iPhone/iPad, no mesmo Wi-Fi, "
                        "e toque em Procurar de novo.", "aviso")
            r.after(0, mostrar)
        threading.Thread(target=trabalho, daemon=True).start()

    def enviar_sel():
        if not estado["arquivo"]:
            definir_status("Escolha um arquivo primeiro.", "aviso")
            return
        ips = list(estado["aparelhos"].keys())
        if estado["sel"] is None or estado["sel"] >= len(ips):
            definir_status("Toque num aparelho da lista primeiro.",
                           "aviso")
            return
        ip = ips[estado["sel"]]
        porta = estado["aparelhos"][ip].get("port", PORTA)
        definir_status(f"Enviando para {ip}…", "neutro")
        def trabalho():
            try:
                enviar(ip, estado["arquivo"], porta)
                r.after(0, lambda: definir_status("Enviado!"))
            except Exception as erro:
                r.after(0, lambda: definir_status(
                    f"Não consegui enviar: {erro}", "aviso"))
        threading.Thread(target=trabalho, daemon=True).start()

    barra = tk.Frame(c2.corpo, bg="#ffffff")
    barra.pack(fill="x", padx=10, pady=(0, 12))
    BotaoPilula(barra, "#ffffff", "Escolher arquivo…",
                escolher).pack(side="left")
    BotaoPilula(barra, "#ffffff", "Procurar aparelhos", procurar,
                cor="#e8e8ed", fg="#1d1d1f").pack(side="left", padx=8)
    BotaoPilula(barra, "#ffffff", "Enviar", enviar_sel,
                cor="#30d158").pack(side="right")
    area_status.pack(fill="x", pady=(10, 0))
    area_status.pack_propagate(False)
    status.pack(anchor="w")
    rodape = tk.Label(
        coluna, text="Sendo sincero: o AirDrop nativo da Apple é "
                     "fechado e não conversa com outros sistemas. "
                     "Este AirDrop usa o LocalSend, gratuito na App "
                     "Store, e transfere de verdade no mesmo Wi-Fi.",
        font=("Noto Sans", 10), bg=FUNDO, fg="#8e8e93",
        wraplength=760, justify="left")
    rodape.pack(anchor="w", pady=(4, 0))

    # Redimensionar assentado: coluna centrada e textos com a
    # largura de verdade, sem redesenhar a cada pixel.
    ajuste = {"job": None}

    def _ajustar():
        ajuste["job"] = None
        w = r.winfo_width()
        margem = max(28, (w - 920) // 2)
        coluna.pack_configure(padx=margem)
        largura = max(320, min(920, w - 2 * margem))
        subtitulo.configure(wraplength=largura)
        status.configure(wraplength=largura)
        rodape.configure(wraplength=largura)
        desc_receber.configure(
            wraplength=max(280, largura - 190))
        desenhar_lista()

    def _agendar_ajuste(_e=None):
        if ajuste["job"] is not None:
            r.after_cancel(ajuste["job"])
        ajuste["job"] = r.after(120, _ajustar)

    r.bind("<Configure>", _agendar_ajuste, add="+")

    def _cursor_seta(widget=None):
        # Fundo sem cursor proprio mostra o X do X11; seta em
        # tudo, mao so nos controles (botao/interruptor ja tem).
        widget = widget or r
        try:
            if str(widget.cget("cursor")) in ("", "None"):
                widget.config(cursor="arrow")
        except Exception:
            pass
        for filho in widget.winfo_children():
            _cursor_seta(filho)

    r.after(300, _cursor_seta)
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
