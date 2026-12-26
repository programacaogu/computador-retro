#!/usr/bin/env python3
"""AirDrop de verdade no PC (AWDL) — módulo opcional do Computador Retrô.

Contexto honesto, sem fingir:
- O AirDrop da Apple roda sobre o AWDL, um enlace Wi-Fi próprio.
  Ferramentas de código aberto recentes (Owly, do t4t5, licença MIT;
  antes OWL+OpenDrop do laboratório SEEMOO) implementam esse enlace
  no Linux, mas dependem da placa Wi-Fi: ela precisa aceitar modo
  monitor com injeção de quadros (e, em muitos modelos, só funciona
  no modo exclusivo, em que o Wi-Fi comum cai enquanto o AirDrop
  está ligado).
- O modo "somente contatos" do iPhone/iPad exige certificados
  assinados pela Apple. Sem eles, funciona com o aparelho da Apple
  em "Todos" / "Todos por 10 minutos".
- Dentro de máquina virtual (UTM SE no iPad, por exemplo) NÃO
  funciona: a VM não tem acesso direto à placa Wi-Fi. É por isso
  que este módulo é só do pacote PC, rodando no Linux Mint de
  verdade, no hardware de verdade.
- Se a placa não serve, o plano B continua sendo o LocalSend
  (apps/airdrop.py): transfere de verdade pelo mesmo Wi-Fi, mas
  NÃO é AirDrop e a tela diz isso.

Este arquivo é a cola entre o Computador Retrô e o Owly:
  detectar   identifica a placa Wi-Fi e diz a chance, sem prometer
  ligar      sobe o rádio AWDL + receptor, com aceitar/recusar
  desligar   desce tudo e devolve a placa ao NetworkManager
  estado     mostra se está ligado, nome, pedidos pendentes
  aceitar N / recusar N   responde a um pedido de recebimento
  nome "X"   nome deste aparelho (ver aviso no código/README)
  confirmar sim|nao       perguntar antes de aceitar cada arquivo

A ferramenta em si (Owly) NÃO vem embutida no zip: o
instalar-airdrop.sh baixa o .deb oficial do GitHub do projeto na
hora da instalação.
"""
import json, os, re, shutil, signal, socket, subprocess, sys
import threading, time

HOME = os.path.expanduser("~")
CONF_DIR = os.path.join(HOME, ".config/computador-retro")
CONF = os.path.join(CONF_DIR, "airdrop-real.json")
ESTADO = os.path.join(CONF_DIR, "airdrop-real-estado.json")
SOCK = os.path.join(CONF_DIR, "airdrop-real.sock")
LOG = os.path.join(CONF_DIR, "airdrop-real.log")
DESTINO = os.path.join(HOME, "Downloads", "AirDrop")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PADRAO = {"nome": "Computador Retrô", "confirmar": True}

# --- o que se sabe das placas (tabela pública do Owly, dez/2026) ----
# driver -> (veredito, explicação curta)
DRIVERS_BONS = {
    "mt7925e": ("boa", "MediaTek MT7925: testada, Wi-Fi continua conectado (modo compartilhado)."),
    "mt76x2u": ("boa", "MediaTek MT7612U USB: testada em modo exclusivo (Wi-Fi cai enquanto ligado)."),
    "rtw89_8851be": ("boa", "Realtek RTL8851BE: testada, Wi-Fi continua conectado."),
    "rtw89_8852ae": ("boa", "Realtek RTL8852AE: testada, Wi-Fi continua conectado."),
    "rtw89_8852be": ("boa", "Realtek RTL8852BE: testada, Wi-Fi continua conectado."),
    "rtw89_8852ce": ("boa", "Realtek RTL8852CE: testada nos dois modos."),
    "rtw89_8922ae": ("possivel", "Realtek RTL8922AE: testada em modo exclusivo (Wi-Fi cai enquanto ligado)."),
    "rtw88_8822be": ("possivel", "Realtek RTL8822BE: testada em modo exclusivo."),
    "rtw88_8822bu": ("possivel", "Realtek RTL8812BU USB: testada em modo exclusivo."),
    "ath9k": ("boa", "Atheros (ath9k, ex. AR9287/AR9280): clássica do OWL, modo monitor ativo de verdade."),
    "ath9k_htc": ("boa", "Atheros AR9271 USB: testada."),
    "carl9170": ("possivel", "Atheros USB (carl9170): verificada em monitor puro no canal 44."),
}
DRIVERS_RUINS = {
    "rtw88_8821ce": "Realtek RTL8821CE: sincroniza mas não transfere e o Wi-Fi costuma cair depois.",
    "rtw88_8821au": "Realtek RTL8821AU USB: sincroniza mas nenhum dado passa.",
    "ath11k_pci": "Qualcomm ath11k: não cria a interface monitor que os modos precisam.",
    "ath12k_wifi7_pci": "Qualcomm ath12k: não recebe nada do iPhone no modo compartilhado.",
    "mt7927": "MediaTek MT7927: enviar até vai, receber expira.",
}
# Intel (iwlwifi) depende do modelo: novos funcionam em exclusivo,
# antigos falham feio. PCI ID -> veredito
INTEL_BONS = {"2526", "a370", "2723", "02f0", "2725", "51f0", "51f1",
              "7a70", "7740", "272b", "e440"}  # 9260..BE200/AX*
INTEL_RUINS = {"095a", "24fb", "24f3", "24fd"}  # 7265, 3168, 8260, 8265


def _rodar(cmd, timeout=8):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout)
        return (r.stdout or "") + (r.stderr or "")
    except Exception:
        return ""


def ler_conf():
    dados = dict(PADRAO)
    try:
        with open(CONF, encoding="utf-8") as f:
            dados.update(json.load(f))
    except Exception:
        pass
    return dados


def salvar_conf(dados):
    os.makedirs(CONF_DIR, exist_ok=True)
    with open(CONF, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def _interfaces_wifi():
    achadas = []
    base = "/sys/class/net"
    try:
        nomes = sorted(os.listdir(base))
    except Exception:
        return achadas
    for nome in nomes:
        if nome in ("awdl0", "mon0", "awdlibss0", "owlygo0"):
            continue
        if not os.path.exists(os.path.join(base, nome, "wireless")) and \
           not os.path.exists(os.path.join(base, nome, "phy80211")):
            continue
        info = {"interface": nome, "driver": "", "pci_id": "",
                "descricao": "", "monitor": None, "canal": None,
                "conectada": False}
        try:
            alvo = os.readlink(os.path.join(base, nome, "device", "driver"))
            info["driver"] = os.path.basename(alvo)
        except Exception:
            pass
        try:
            with open(os.path.join(base, nome, "device", "modalias"),
                      encoding="utf-8") as f:
                m = re.search(r"v0000([0-9A-Fa-f]{4})d0000([0-9A-Fa-f]{4})",
                              f.read())
                if m:
                    info["pci_id"] = (m.group(1) + ":" + m.group(2)).lower()
        except Exception:
            pass
        # descrição legível via lspci/lsusb, se existirem
        if info["pci_id"]:
            saida = _rodar(["lspci", "-nn", "-d", info["pci_id"]])
            if saida.strip():
                info["descricao"] = saida.strip().split(": ", 1)[-1]
        # modo monitor suportado? pergunta pro phy via iw
        phy = ""
        try:
            phy = os.path.basename(os.readlink(
                os.path.join(base, nome, "phy80211")))
        except Exception:
            pass
        if phy and shutil.which("iw"):
            saida = _rodar(["iw", "phy", phy, "info"])
            bloco = re.search(r"Supported interface modes:(.*?)\n\t?[A-Z]",
                              saida, re.S)
            if bloco:
                info["monitor"] = "monitor" in bloco.group(1)
            elif saida:
                info["monitor"] = "monitor" in saida
        if shutil.which("iw"):
            link = _rodar(["iw", "dev", nome, "link"])
            info["conectada"] = "Connected to" in link
            m = re.search(r"freq:\s*(\d+)", link)
            if m:
                info["canal"] = _freq_para_canal(int(m.group(1)))
        achadas.append(info)
    return achadas


def _freq_para_canal(freq):
    if freq == 2484:
        return 14
    if 2412 <= freq <= 2472:
        return (freq - 2407) // 5
    if 5000 <= freq <= 5900:
        return (freq - 5000) // 5
    return None


def _virtualizado():
    virt = _rodar(["systemd-detect-virt"]).strip()
    if virt and virt != "none":
        return virt
    for caminho in ("/sys/devices/virtual/dmi/id/product_name",
                    "/sys/devices/virtual/dmi/id/sys_vendor"):
        try:
            texto = open(caminho, encoding="utf-8").read().strip()
            if re.search(r"qemu|virtualbox|vmware|utm|parallels|kvm",
                         texto, re.I):
                return texto
        except Exception:
            pass
    return ""


def detectar():
    """Devolve dict com interfaces, veredito e explicação em português."""
    interfaces = _interfaces_wifi()
    virt = _virtualizado()
    owly = shutil.which("owly") or ""
    resultado = {"interfaces": interfaces, "virtualizado": virt,
                 "owly_instalado": bool(owly), "owly_caminho": owly,
                 "veredito": "", "resumo": "", "detalhes": []}
    if not interfaces:
        resultado["veredito"] = "sem_placa"
        resultado["resumo"] = ("Nenhuma placa Wi-Fi encontrada neste "
                               "ambiente. Sem placa Wi-Fi de verdade não "
                               "há AirDrop: aqui não dá pra provar "
                               "transferência nenhuma.")
        if virt:
            resultado["detalhes"].append(
                f"Ambiente virtualizado detectado ({virt}): máquina "
                "virtual não tem acesso direto à placa Wi-Fi, então o "
                "AirDrop de verdade não funciona dentro dela — é o "
                "caso do UTM SE no iPad. No PC com Linux Mint "
                "instalado no hardware, aí sim.")
        resultado["detalhes"].append(
            "Plano B que funciona em qualquer rede: LocalSend "
            "(app AirDrop do Computador Retrô), sem fingir que é "
            "AirDrop.")
        return resultado

    melhor = None
    ordem = {"boa": 3, "possivel": 2, "incerta": 1, "improvavel": 0}
    for iface in interfaces:
        driver, pci = iface["driver"], iface["pci_id"]
        modelo = pci.split(":")[-1] if pci else ""
        if driver in DRIVERS_BONS:
            veredito, texto = DRIVERS_BONS[driver]
        elif driver in DRIVERS_RUINS:
            veredito, texto = "improvavel", DRIVERS_RUINS[driver]
        elif driver == "iwlwifi" and modelo in INTEL_BONS:
            veredito, texto = ("possivel",
                               "Intel (AX200/AX201/AX210/AX211/BE200 e "
                               "parentes): testada em modo exclusivo — "
                               "o Wi-Fi comum cai enquanto o AirDrop "
                               "está ligado e volta ao desligar.")
        elif driver == "iwlwifi" and modelo in INTEL_RUINS:
            veredito, texto = ("improvavel",
                               "Intel antiga (7265/3168/8260/8265): o "
                               "firmware trava ou reseta ao tentar o "
                               "enlace do AirDrop.")
        elif driver == "mt7921e":
            veredito, texto = ("possivel",
                               "MediaTek MT7921/MT7922: só em modo "
                               "exclusivo/ativo, com opt-in; o modo "
                               "compartilhado falha.")
        elif iface["monitor"] is False:
            veredito, texto = ("improvavel",
                               "A placa não anuncia modo monitor, que é "
                               "o mínimo pra falar o enlace do AirDrop.")
        elif iface["monitor"]:
            veredito, texto = ("incerta",
                               "A placa aceita modo monitor, mas esse "
                               "modelo não está na tabela de testadas. "
                               "Pode funcionar, pode não — só testando "
                               "com um iPhone/iPad por perto pra saber.")
        else:
            veredito, texto = ("incerta",
                               "Não consegui confirmar o modo monitor "
                               "desta placa (falta o comando iw?). Sem "
                               "prometer: só o teste real diz.")
        iface["veredito"], iface["explicacao"] = veredito, texto
        if melhor is None or ordem[veredito] > ordem[melhor["veredito"]]:
            melhor = iface

    resultado["veredito"] = melhor["veredito"]
    nome_placa = melhor["descricao"] or melhor["driver"] or \
        melhor["interface"]
    resultado["resumo"] = f"Placa: {nome_placa} ({melhor['interface']}). " \
                          + melhor["explicacao"]
    canal = melhor.get("canal")
    if canal and canal not in (6, 44, 149):
        resultado["detalhes"].append(
            f"O Wi-Fi está conectado no canal {canal}. No modo "
            "compartilhado (Wi-Fi continua conectado) o roteador "
            "precisa estar no canal 6, 44 ou 149. No modo exclusivo "
            "isso não importa, mas o Wi-Fi cai enquanto o AirDrop "
            "está ligado.")
    elif canal:
        resultado["detalhes"].append(
            f"O Wi-Fi está no canal {canal}, que serve pro modo "
            "compartilhado (6, 44 ou 149).")
    if virt:
        resultado["detalhes"].append(
            f"Ambiente virtualizado ({virt}): mesmo enxergando uma "
            "interface, sem acesso direto à placa o AirDrop de "
            "verdade não funciona aqui dentro.")
    if not owly:
        resultado["detalhes"].append(
            "A ferramenta (Owly) ainda não está instalada: rode "
            "instalar-airdrop.sh pra baixar o pacote oficial.")
    else:
        doctor = _rodar([owly, "doctor"], timeout=20).strip()
        if doctor:
            resultado["detalhes"].append("Diagnóstico do próprio Owly "
                                         "(owly doctor):\n" + doctor)
    resultado["detalhes"].append(
        "No iPhone/iPad, o AirDrop precisa estar em 'Todos' ou "
        "'Todos por 10 minutos': o modo 'somente contatos' exige "
        "certificados da Apple que nenhuma ferramenta aberta tem.")
    return resultado


def _imprimir_deteccao(r):
    print("== AirDrop de verdade: sua placa tem chance? ==")
    print(r["resumo"])
    for d in r["detalhes"]:
        print()
        print(d)
    print()
    print("Veredito:", {"boa": "chance boa (modelo testado)",
                        "possivel": "possível (testado, com ressalvas)",
                        "incerta": "incerta (não testada)",
                        "improvavel": "improvável nesta placa",
                        "sem_placa": "sem placa Wi-Fi aqui"}
          .get(r["veredito"], r["veredito"]))
    print("Isso é diagnóstico, não promessa: a prova é um iPhone/iPad "
          "enxergando este PC na tela de compartilhar > AirDrop.")


# ---------------- supervisor (ligar/desligar/aceitar) ----------------
def _estado():
    try:
        with open(ESTADO, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"ligado": False, "pedidos": []}


def _salvar_estado(dados):
    os.makedirs(CONF_DIR, exist_ok=True)
    with open(ESTADO, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def _pid_vivo(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except Exception:
        return False


def _ilha(texto, progresso=None):
    try:
        cmd = ["python3", os.path.join(PROJ, "apps", "ilha.py"),
               "airdrop", str(int(progresso)) if progresso is not None
               else "0", texto]
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
    except Exception:
        pass


def _notificar(titulo, texto):
    if shutil.which("notify-send"):
        try:
            subprocess.Popen(["notify-send", titulo, texto],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        except Exception:
            pass


class Supervisor:
    """Segura o rádio (owly radio up) e o receptor (owly receive).

    Aceitar/recusar chega por um socket Unix local, pra Ajustes e
    Ilha conseguirem responder sem terminal. Pedidos expiram em
    ~15 s (limite do próprio receptor), então a notificação sai na
    hora e a tela de Ajustes mostra os botões enquanto há pedido.
    """

    def __init__(self):
        self.conf = ler_conf()
        self.radio = None
        self.receptor = None
        self.pedidos = {}
        self.parar = threading.Event()
        self.lock = threading.Lock()

    def _log(self, msg):
        try:
            os.makedirs(CONF_DIR, exist_ok=True)
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(time.strftime("%H:%M:%S ") + msg + "\n")
        except Exception:
            pass
        print(msg, flush=True)

    def _publicar(self, ligado=True, erro=""):
        with self.lock:
            pedidos = [dict(p) for p in self.pedidos.values()]
        _salvar_estado({"ligado": ligado, "pid": os.getpid(),
                        "nome": self.conf.get("nome", PADRAO["nome"]),
                        "confirmar": bool(self.conf.get("confirmar", True)),
                        "pedidos": pedidos, "erro": erro,
                        "desde": time.strftime("%Y-%m-%d %H:%M:%S")})

    def _comando_receptor(self, owly):
        cmd = [owly, "receive", "--json", "--dir", DESTINO]
        # Nome do aparelho: só passa --name se esta versão do Owly
        # anunciar a opção no --help. Sem isso, o nome que o iPhone
        # vê segue o nome do computador (hostname) — não inventamos
        # uma opção que a ferramenta não tem.
        ajuda = _rodar([owly, "receive", "--help"], timeout=10)
        if "--name" in ajuda:
            cmd += ["--name", self.conf.get("nome", PADRAO["nome"])]
        else:
            self._log("Aviso: esta versão do Owly não tem opção de "
                      "nome; no iPhone vai aparecer o nome do "
                      "computador (hostname). O nome configurado "
                      "vale pra tela do Computador Retrô e pro "
                      "LocalSend.")
        if not self.conf.get("confirmar", True):
            cmd.append("--accept")
        return cmd

    def _ler_eventos(self):
        for linha in self.receptor.stdout:
            linha = linha.strip()
            if not linha:
                continue
            try:
                ev = json.loads(linha)
            except Exception:
                self._log("receptor: " + linha)
                continue
            tipo = ev.get("event")
            if tipo == "ready":
                self._log("AirDrop ligado: este PC está visível na "
                          "tela de compartilhar do iPhone/iPad "
                          "(AirDrop em 'Todos').")
                self._publicar(True)
                _ilha("AirDrop ligado")
            elif tipo == "request":
                pedido = {"id": ev.get("id"),
                          "de": ev.get("sender", "Aparelho"),
                          "itens": ev.get("items", []),
                          "expira_em": time.time() +
                          float(ev.get("timeout", 15))}
                with self.lock:
                    self.pedidos[pedido["id"]] = pedido
                self._publicar(True)
                itens = ", ".join(str(i) for i in pedido["itens"]) or \
                    "arquivo"
                self._log(f"Pedido de {pedido['de']}: {itens} "
                          f"(id {pedido['id']})")
                _notificar("AirDrop",
                           f"{pedido['de']} quer enviar: {itens}. "
                           "Aceite ou recuse em Ajustes > AirDrop.")
                _ilha(f"{pedido['de']} quer enviar {itens}")
            elif tipo in ("withdrawn", "received", "failed", "urls"):
                with self.lock:
                    self.pedidos.pop(ev.get("id"), None)
                self._publicar(True)
                if tipo == "received":
                    caminhos = ev.get("paths", [])
                    self._log("Recebido: " + ", ".join(caminhos))
                    _ilha("Recebido pelo AirDrop", 100)
                    _notificar("AirDrop recebido",
                               ", ".join(os.path.basename(c)
                                         for c in caminhos) or
                               "Arquivo salvo em Downloads/AirDrop")
                elif tipo == "failed":
                    self._log("Falhou: " + str(ev.get("reason", "")))
                    _notificar("AirDrop falhou",
                               str(ev.get("reason", "erro desconhecido")))
                elif tipo == "urls":
                    self._log("Links recebidos (não abro sozinho): " +
                              ", ".join(ev.get("urls", [])))
            else:
                self._log("evento: " + linha)

    def _servidor_controle(self):
        try:
            os.unlink(SOCK)
        except Exception:
            pass
        srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        srv.bind(SOCK)
        srv.listen(4)
        srv.settimeout(1.0)
        while not self.parar.is_set():
            try:
                conn, _ = srv.accept()
            except socket.timeout:
                continue
            except Exception:
                break
            with conn:
                dados = b""
                while b"\n" not in dados:
                    bloco = conn.recv(4096)
                    if not bloco:
                        break
                    dados += bloco
                resposta = {"ok": False}
                try:
                    pedido = json.loads(dados.decode() or "{}")
                    if pedido.get("acao") in ("aceitar", "recusar"):
                        resposta = {"ok": self._responder(
                            pedido.get("id"),
                            pedido["acao"] == "aceitar")}
                    elif pedido.get("acao") == "estado":
                        resposta = {"ok": True, "estado": _estado()}
                except Exception as erro:
                    resposta = {"ok": False, "erro": str(erro)}
                conn.sendall((json.dumps(resposta) + "\n").encode())
        srv.close()
        try:
            os.unlink(SOCK)
        except Exception:
            pass

    def _responder(self, ident, aceitar):
        if not self.receptor or self.receptor.poll() is not None:
            return False
        with self.lock:
            existe = ident in self.pedidos
            self.pedidos.pop(ident, None)
        try:
            self.receptor.stdin.write(
                json.dumps({"id": ident, "accept": bool(aceitar)}) + "\n")
            self.receptor.stdin.flush()
        except Exception:
            return False
        self._log(("Aceito" if aceitar else "Recusado") +
                  f" pedido {ident}" + ("" if existe else " (já tinha expirado?)"))
        self._publicar(True)
        return True

    def rodar(self):
        owly = shutil.which("owly")
        if not owly:
            print("O Owly ainda não está instalado. Rode "
                  "instalar-airdrop.sh primeiro (ele baixa o pacote "
                  "oficial). Enquanto isso, o LocalSend continua "
                  "funcionando pelo app AirDrop.", file=sys.stderr)
            return 1
        os.makedirs(DESTINO, exist_ok=True)
        self._log("Subindo o rádio AWDL (owly radio up)…")
        self.radio = subprocess.Popen(
            [owly, "radio", "up", "--json"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        pronto = False
        inicio = time.time()
        while time.time() - inicio < 60:
            linha = self.radio.stdout.readline()
            if not linha:
                break
            self._log("rádio: " + linha.strip())
            try:
                if json.loads(linha).get("event") == "ready":
                    pronto = True
                    break
            except Exception:
                pass
        if not pronto:
            self._log("O rádio não subiu. Rode 'owly doctor' ou o "
                      "detector (airdrop_real.py detectar) pra ver o "
                      "que está no caminho — placa, canal do roteador "
                      "ou firewall são os suspeitos de sempre.")
            self._publicar(False, erro="rádio não subiu")
            self._encerrar()
            return 1
        cmd = self._comando_receptor(owly)
        self._log("Receptor: " + " ".join(cmd))
        self.receptor = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, bufsize=1)
        self._publicar(True)
        threading.Thread(target=self._servidor_controle,
                         daemon=True).start()
        try:
            self._ler_eventos()
        except KeyboardInterrupt:
            pass
        finally:
            self._encerrar()
            self._publicar(False)
        return 0

    def _encerrar(self):
        self.parar.set()
        for proc in (self.receptor, self.radio):
            if proc and proc.poll() is None:
                try:
                    proc.send_signal(signal.SIGTERM)
                    proc.wait(timeout=8)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
        self._log("AirDrop desligado; a placa volta pro Wi-Fi comum.")


def _controle(acao, ident=None):
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(5)
            s.connect(SOCK)
            s.sendall((json.dumps({"acao": acao, "id": ident}) +
                       "\n").encode())
            dados = b""
            while b"\n" not in dados:
                bloco = s.recv(4096)
                if not bloco:
                    break
                dados += bloco
        return json.loads(dados.decode() or "{}")
    except Exception as erro:
        return {"ok": False, "erro": str(erro)}


def ligar():
    estado = _estado()
    if estado.get("ligado") and _pid_vivo(estado.get("pid", 0)):
        print("AirDrop já está ligado.")
        return 0
    if not shutil.which("owly"):
        print("O Owly ainda não está instalado. Rode "
              "instalar-airdrop.sh (baixa o pacote oficial do "
              "projeto). Sem ele, o plano B é o LocalSend pelo app "
              "AirDrop — transfere de verdade, mas não é AirDrop.")
        return 1
    os.makedirs(CONF_DIR, exist_ok=True)
    log = open(LOG, "a", encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, os.path.abspath(__file__), "_supervisor"],
        stdout=log, stderr=log, start_new_session=True)
    for _ in range(50):
        time.sleep(0.4)
        estado = _estado()
        if estado.get("ligado") and estado.get("pid") == proc.pid:
            print("AirDrop ligado. No iPhone/iPad: Compartilhar > "
                  "AirDrop (em 'Todos' ou 'Todos por 10 minutos') e "
                  "toque neste computador.")
            return 0
        if proc.poll() is not None:
            break
    print("Não consegui ligar. Veja o log em " + LOG +
          " e rode o detector: airdrop_real.py detectar")
    return 1


def desligar():
    estado = _estado()
    pid = estado.get("pid")
    if not estado.get("ligado") or not _pid_vivo(pid or 0):
        _salvar_estado({"ligado": False, "pedidos": []})
        print("AirDrop já estava desligado.")
        return 0
    os.kill(int(pid), signal.SIGTERM)
    for _ in range(30):
        if not _pid_vivo(pid):
            break
        time.sleep(0.3)
    _salvar_estado({"ligado": False, "pedidos": []})
    print("AirDrop desligado; a placa volta pro Wi-Fi comum.")
    return 0


def main():
    args = sys.argv[1:]
    cmd = args[0] if args else "detectar"
    if cmd == "detectar":
        r = detectar()
        if "--json" in args:
            print(json.dumps(r, ensure_ascii=False, indent=2))
        else:
            _imprimir_deteccao(r)
        return 0 if r["veredito"] in ("boa", "possivel") else 2
    if cmd == "_supervisor":
        return Supervisor().rodar()
    if cmd == "ligar":
        return ligar()
    if cmd == "desligar":
        return desligar()
    if cmd == "alternar":
        estado = _estado()
        return desligar() if estado.get("ligado") and \
            _pid_vivo(estado.get("pid", 0)) else ligar()
    if cmd == "estado":
        estado = _estado()
        estado["ligado"] = bool(estado.get("ligado") and
                                _pid_vivo(estado.get("pid", 0)))
        estado["owly_instalado"] = bool(shutil.which("owly"))
        estado.update({k: ler_conf().get(k) for k in ("nome", "confirmar")})
        if "--json" in args:
            print(json.dumps(estado, ensure_ascii=False, indent=2))
        else:
            print("AirDrop de verdade:",
                  "ligado" if estado["ligado"] else "desligado",
                  "| nome:", estado["nome"],
                  "| perguntar antes:",
                  "sim" if estado["confirmar"] else "não",
                  "| Owly instalado:",
                  "sim" if estado["owly_instalado"] else "não")
            for p in estado.get("pedidos", []):
                print(f"  pedido {p['id']}: {p['de']} quer enviar "
                      + ", ".join(map(str, p.get("itens", []))))
        return 0
    if cmd in ("aceitar", "recusar"):
        if len(args) < 2:
            print(f"Uso: airdrop_real.py {cmd} NUMERO_DO_PEDIDO")
            return 2
        r = _controle(cmd, int(args[1]))
        print("Pronto." if r.get("ok") else
              "Não consegui responder (pedido expirou ou AirDrop "
              "desligado): " + str(r.get("erro", "")))
        return 0 if r.get("ok") else 1
    if cmd == "nome":
        if len(args) < 2:
            print("Nome atual:", ler_conf()["nome"])
            return 0
        conf = ler_conf()
        conf["nome"] = " ".join(args[1:]).strip()[:40] or PADRAO["nome"]
        salvar_conf(conf)
        print("Nome salvo:", conf["nome"],
              "(vale ao ligar de novo; se o Owly não tiver opção de "
              "nome, o iPhone mostra o nome do computador)")
        return 0
    if cmd == "confirmar":
        conf = ler_conf()
        conf["confirmar"] = (args[1].lower() in ("sim", "s", "1", "true")
                             if len(args) > 1 else True)
        salvar_conf(conf)
        print("Perguntar antes de aceitar:",
              "sim" if conf["confirmar"] else "não (aceita direto)")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
