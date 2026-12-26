#!/usr/bin/env python3
"""Ponte iPhone do Computador Retro -- interacao PC <-> iPhone
sem instalar aplicativo nenhum no iPhone.

O PC abre um servico leve no Wi-Fi de casa e mostra um QR Code
(apps/qr.py, gerado aqui mesmo) com um codigo de pareamento de
6 digitos. O Gustavo aponta a camera do iPhone, o Safari abre a
pagina da ponte ja pareado e dali ele consegue, de verdade:

  - enviar fotos, videos e arquivos pro PC (caem em
    ~/Downloads/iPhone, transmitidos em pedacos -- arquivo
    grande nao enche a RAM do PC fraco);
  - baixar arquivos que o PC deixou em ~/Downloads/Para o iPhone;
  - mandar texto pra area de transferencia do PC e pegar o
    texto que esta copiado no PC;
  - mandar um link pra abrir no navegador do PC, e receber um
    link do PC pra tocar e abrir no iPhone;
  - mandar um aviso que aparece na Ilha Dinamica.
  - virar teclado e mouse do PC (touchpad + digitar + teclas),
    so se o interruptor proprio estiver ligado nos Ajustes --
    util no PC sem teclado; o texto digitado nao fica gravado;
  - ver a tela do PC no iPhone (foto leve da tela a cada 2 s,
    interruptor proprio desligado por padrao) e tocar na foto
    pra clicar naquele ponto, se o controle tambem estiver
    ligado -- o touchpad deixa de ser cego;
  - receber os avisos do PC: o que aparece na Ilha Dinamica
    (timer/alarme terminou, guardiao de memoria, atualizacao,
    AirDrop concluido) tambem cai na pagina da Ponte, com
    faixa e contador -- so com interruptor proprio ligado
    (desligado por padrao: aviso pode ser particular), sem
    ecoar o que veio do proprio iPhone e sem musica/
    cronometro. Sendo sincero: com a pagina fechada o Safari
    nao entrega aviso de endereco local -- o aviso espera na
    lista e aparece ao abrir a pagina/icone;
  - ver e mexer nos Lembretes do PC: a pagina mostra os
    lembretes de verdade (o mesmo arquivo do app Lembretes),
    adiciona novo (texto, lista e data/hora opcionais),
    conclui/reabre no circulo e apaga -- so com interruptor
    proprio ligado (desligado por padrao: lembrete pode ser
    particular). O app Lembretes aberto no PC recarrega
    sozinho quando o iPhone mexe, e lembrete criado no PC
    aparece na pagina aberta sem atualizar;
  - ver e mexer nas Notas do PC: a pagina mostra as notas de
    verdade (o mesmo notas.json do app Notas, fixadas primeiro,
    sem as Apagadas Recentemente), abre pra ler e editar, cria
    nova na pasta escolhida (Notas/Ideias/Trabalho), fixa/
    desafixa e apaga pra Apagadas Recentemente (30 dias, igual
    ao app) -- so com interruptor proprio ligado (desligado por
    padrao: nota pode ser particular). A lista que a pagina
    vigia a cada 4 s leva so titulo e previa (leve pro PC
    fraco); o texto inteiro so vai quando ele toca numa nota.
    Se a nota mudar no PC enquanto ele edita no iPhone, salvar
    nao passa por cima: a chave nao bate e ele e avisado. O app
    Notas aberto no PC recarrega sozinho quando o iPhone mexe,
    sem perder edicao em curso no PC;
  - ver e mexer no Calendario do PC: a pagina mostra os
    proximos eventos de verdade (os mesmos eventos.json e
    calendarios.json do app Calendario, agrupados por dia, com
    a cor e o nome de cada calendario; calendario escondido no
    PC nao vai), cria evento novo (titulo, data e calendario
    entre os que existem) e apaga com confirmacao -- so com
    interruptor proprio ligado (desligado por padrao: evento
    pode ser particular). Leve pro PC fraco: a vigia de 4 s
    leva so os proximos 60 dias, ate 100 eventos. Apagar com
    chave velha (evento mexido no PC) nao apaga outro evento.
    O app Calendario aberto no PC recarrega sozinho quando o
    iPhone mexe, e evento criado no PC aparece na pagina
    aberta sem atualizar;
  - e o caminho de volta e vivo: arquivo/texto/link que o PC
    manda aparece sozinho na pagina aberta do iPhone (sem
    atualizar), e quando o iPhone baixa um arquivo o PC fica
    sabendo (nome, aparelho e hora na janela da Ponte).

Sendo sincero: isto nao e AirDrop nem Handoff (protocolos
fechados da Apple). E uma pagina local no mesmo Wi-Fi, com
codigo de pareamento -- quem nao tem o codigo nao entra. Quem
pareia fica lembrado por 180 dias (token guardado so como hash
no PC, cookie longo no Safari), entao reiniciar o PC nao pede
codigo de novo; "Esquecer aparelhos" revoga de verdade, e
"Novo codigo" troca so o codigo de quem ainda vai parear.
O PC tambem anuncia o nome fixo ponte-retro.local na rede
(mDNS proprio, em Python puro, so enquanto a ponte esta
ligada): o icone na Tela de Inicio aberto por esse endereco
continua funcionando mesmo se o roteador trocar o IP do PC.
Se algum roteador bloquear esse anuncio, o QR pelo IP segue
valendo do mesmo jeito.
No PC com Mint no mesmo Wi-Fi funciona direto. Dentro do UTM
SE no iPad a rede compartilhada da maquina virtual em geral
NAO deixa o iPhone alcancar o servico -- la o caminho continua
sendo o LocalSend (apps/airdrop.py). Nada sai da rede de casa:
sem nuvem, sem conta, sem GitHub/Drive.

Uso:
  ponte_iphone.py              # janela (QR, codigo, controles)
  ponte_iphone.py --servidor   # so o servico (autostart; so sobe
                               # se Ajustes > AirDrop > Ponte
                               # iPhone estiver ligado)
  ponte_iphone.py --estado     # estado em JSON (Ajustes le daqui)
  ponte_iphone.py --parar      # desliga o servico
  ponte_iphone.py --esquecer   # revoga os aparelhos lembrados
"""
import datetime, hashlib, hmac, html, io, json, mimetypes, os
import re, secrets
import shutil
import signal, socket, struct, subprocess, sys, threading, time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOME = os.path.expanduser("~")
AQUI = os.path.dirname(os.path.abspath(__file__))
CONF = os.path.join(HOME, ".config/computador-retro/config.json")
DADOS = os.path.join(HOME, ".local/share/computador-retro")
ESTADO = os.path.join(DADOS, "ponte-estado.json")
PIDFILE = os.path.join(DADOS, "ponte.pid")
TEXTO_ARQ = os.path.join(DADOS, "ponte-texto.txt")
APARELHOS_ARQ = os.path.join(DADOS, "ponte-aparelhos.json")
ILHA_EVENTO = os.path.join(DADOS, "ilha-evento.json")
AVISOS_ARQ = os.path.join(DADOS, "ponte-avisos.json")
LEMBRETES_ARQ = os.path.join(
    HOME, ".config/computador-retro/lembretes.json")
LISTAS_LEMBRETES_ARQ = os.path.join(
    HOME, ".config/computador-retro/listas-lembretes.json")
LISTAS_FIXAS = ("Lembretes", "Compras", "Trabalho")
MAX_LEMBRETES_PAGINA = 200
NOTAS_ARQ = os.path.join(DADOS, "notas.json")
PASTAS_NOTAS = ("Notas", "Ideias", "Trabalho")
MAX_NOTAS_PAGINA = 100
MAX_NOTA_TEXTO = 100_000
EVENTOS_ARQ = os.path.join(DADOS, "eventos.json")
CALENDARIOS_ARQ = os.path.join(DADOS, "calendarios.json")
MAX_EVENTOS_PAGINA = 100
DIAS_EVENTOS_PAGINA = 60
MAX_AVISOS = 10
VALIDADE_LEMBRADO = 180 * 86400      # pareou uma vez, fica 180 dias
MAX_APARELHOS = 8
RECEBIDOS = os.environ.get(
    "PONTE_RECEBIDOS", os.path.join(HOME, "Downloads", "iPhone"))
PARA_IPHONE = os.environ.get(
    "PONTE_PARA_IPHONE",
    os.path.join(HOME, "Downloads", "Para o iPhone"))
PORTA = int(os.environ.get("PONTE_PORTA", "53318"))
MAX_ARQUIVO = 2 * 1024 ** 3          # 2 GB por arquivo, em pedacos
MAX_TEXTO = 200_000
NOME_LOCAL = "ponte-retro.local"     # endereco fixo na rede (mDNS)
MDNS_GRUPO = "224.0.0.251"
MDNS_PORTA = int(os.environ.get("PONTE_MDNS_PORTA", "5353"))


def config():
    try:
        with open(CONF, encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, dict) else {}
    except Exception:
        return {}


def ligada_no_ajustes():
    return config().get("ponte_iphone") is True


def ip_da_rede():
    """O endereco deste PC no Wi-Fi de casa (pra montar o QR)."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("1.1.1.1", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip and not ip.startswith("127."):
            return ip
    except Exception:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None,
                                       socket.AF_INET):
            ip = info[4][0]
            if ip.startswith(("192.168.", "10.")) or \
                    re.match(r"172\.(1[6-9]|2\d|3[01])\.", ip):
                return ip
    except Exception:
        pass
    return "127.0.0.1"


class AnuncianteLocal:
    """Anuncia ponte-retro.local na rede (mDNS/Bonjour, o mesmo
    caminho que o iPhone usa pra achar impressora e AirPlay).

    Sem isso o icone da ponte na Tela de Inicio guarda o IP do
    dia do pareamento -- e morre no dia em que o roteador der
    outro IP pro PC. Com o nome fixo, o iPhone pergunta "quem e
    ponte-retro.local?" e este fio responde com o IP atual.

    Leve pro PC fraco: um socket UDP, so acorda quando alguem
    pergunta, confere troca de IP a cada 30 s. Se a porta 5353
    estiver ocupada de um jeito que nao deixe compartilhar, ou
    a rede nao tiver multicast, ele simplesmente nao sobe
    (ok=False) e a ponte segue pelo IP do QR, sem fingir.
    """

    def __init__(self, nome=NOME_LOCAL, porta=MDNS_PORTA):
        self.nome = nome
        self.porta = porta
        self.ok = False
        self._sock = None
        self._parar = threading.Event()
        self._fio = None
        self._ip_anunciado = ""

    # ---- pacote DNS (so o pedaco que o mDNS precisa) ----
    def _nome_bytes(self):
        return b"".join(bytes([len(p)]) + p.encode()
                        for p in self.nome.split(".")) + b"\x00"

    def _resposta(self, ip, ttl=120, pergunta=b"", id_=0):
        # cabecalho: resposta autoritativa, sem pergunta ecoada
        # (o mDNS nao ecoa) ou com, quando veio pergunta unicast
        qd = 1 if pergunta else 0
        cab = struct.pack(">HHHHHH", id_, 0x8400, qd, 1, 0, 0)
        registro = (self._nome_bytes()
                    + struct.pack(">HHIH", 1, 0x8001, ttl, 4)
                    + socket.inet_aton(ip))
        return cab + pergunta + registro

    def _anunciar(self, ttl=120):
        ip = ip_da_rede()
        if ip.startswith("127."):
            return False
        try:
            self._sock.sendto(self._resposta(ip, ttl),
                              (MDNS_GRUPO, self.porta))
            self._ip_anunciado = ip
            return True
        except Exception:
            return False

    def _perguntas(self, dados):
        """[(nome, tipo, unicast, trecho_da_pergunta)] do pacote."""
        if len(dados) < 12:
            return []
        _id, flags, qd = struct.unpack(">HHH", dados[:6])
        if flags & 0x8000:            # e resposta, nao pergunta
            return []
        pos, achadas = 12, []
        for _ in range(qd):
            inicio, rotulos = pos, []
            while pos < len(dados):
                tam = dados[pos]
                if tam == 0:
                    pos += 1
                    break
                if tam & 0xC0:        # compressao: nao vem em
                    return achadas    # pergunta mDNS de verdade
                rotulos.append(dados[pos + 1:pos + 1 + tam])
                pos += 1 + tam
            if pos + 4 > len(dados):
                return achadas
            tipo, classe = struct.unpack(">HH", dados[pos:pos + 4])
            pos += 4
            achadas.append((".".join(
                r.decode("utf-8", "replace") for r in rotulos),
                tipo, bool(classe & 0x8000), dados[inicio:pos]))
        return achadas

    def _ouvir(self):
        ultimo_confere = 0
        while not self._parar.is_set():
            try:
                dados, origem = self._sock.recvfrom(4096)
            except socket.timeout:
                dados, origem = b"", None
            except Exception:
                break
            agora = time.time()
            if agora - ultimo_confere > 30:
                ultimo_confere = agora
                if ip_da_rede() != self._ip_anunciado:
                    self._anunciar()   # IP trocou: avisa a rede
            if not dados:
                continue
            for nome, tipo, unicast, trecho in self._perguntas(dados):
                if nome.lower() != self.nome or tipo not in (1, 255):
                    continue
                ip = ip_da_rede()
                if ip.startswith("127."):
                    continue
                try:
                    if unicast or origem[1] != self.porta:
                        self._sock.sendto(
                            self._resposta(ip, pergunta=trecho),
                            origem)
                    else:
                        self._sock.sendto(self._resposta(ip),
                                          (MDNS_GRUPO, self.porta))
                except Exception:
                    pass

    def iniciar(self):
        if os.environ.get("PONTE_SEM_MDNS") == "1":
            return self
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            if hasattr(socket, "SO_REUSEPORT"):
                try:
                    s.setsockopt(socket.SOL_SOCKET,
                                 socket.SO_REUSEPORT, 1)
                except Exception:
                    pass
            s.bind(("", self.porta))
            # entra no grupo multicast pela interface do Wi-Fi
            # (e pela padrao, se forem diferentes)
            interfaces = {"0.0.0.0", ip_da_rede()}
            for iface in interfaces:
                try:
                    s.setsockopt(
                        socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                        socket.inet_aton(MDNS_GRUPO)
                        + socket.inet_aton(iface))
                except Exception:
                    pass
            s.setsockopt(socket.IPPROTO_IP,
                         socket.IP_MULTICAST_TTL, 255)
            s.settimeout(5)
            self._sock = s
            self.ok = True
        except Exception:
            self.ok = False
            return self
        self._fio = threading.Thread(target=self._ouvir, daemon=True)
        self._fio.start()
        # ok so vira verdade se o anuncio saiu de verdade;
        # se a rede/sistema barrar, a janela diz indisponivel
        self.ok = self._anunciar()
        # segundo anuncio logo depois: quem perdeu o primeiro
        # (Wi-Fi acordando) pega o segundo
        threading.Timer(1.0, self._anunciar).start()
        return self

    def parar(self):
        self._parar.set()
        if self._sock is not None:
            self._anunciar(ttl=0)     # adeus: apaga da rede
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None
        self.ok = False


def nome_seguro(nome):
    nome = os.path.basename((nome or "").replace("\\", "/"))
    nome = nome.replace("\x00", "").strip().lstrip(".")
    if not nome:
        nome = "arquivo"
    return nome[:180]


def destino_livre(pasta, nome):
    base, ext = os.path.splitext(nome)
    caminho = os.path.join(pasta, nome)
    i = 2
    while os.path.exists(caminho):
        caminho = os.path.join(pasta, f"{base} ({i}){ext}")
        i += 1
    return caminho


def tamanho_bonito(n):
    for unidade, limite in (("GB", 1024 ** 3), ("MB", 1024 ** 2),
                            ("KB", 1024)):
        if n >= limite:
            return f"{n / limite:.1f} {unidade}".replace(".", ",")
    return f"{n} B"


# ---------- area de transferencia do PC ----------
def _rodar(cmd, entrada=None):
    try:
        r = subprocess.run(cmd, input=entrada, capture_output=True,
                           timeout=5)
        return r.returncode == 0, r.stdout
    except Exception:
        return False, b""


def copiar_no_pc(texto):
    """Poe o texto na area de transferencia do PC. Devolve como foi."""
    bruto = texto.encode("utf-8")
    for cmd in (["xclip", "-selection", "clipboard"],
                ["xsel", "--clipboard", "--input"],
                ["wl-copy"]):
        if shutil.which(cmd[0]) and _rodar(cmd, bruto)[0]:
            return cmd[0]
    os.makedirs(DADOS, exist_ok=True)
    with open(TEXTO_ARQ, "w", encoding="utf-8") as f:
        f.write(texto)
    return "arquivo"


def colar_do_pc():
    for cmd in (["xclip", "-selection", "clipboard", "-o"],
                ["xsel", "--clipboard", "--output"],
                ["wl-paste", "--no-newline"]):
        if shutil.which(cmd[0]):
            ok, saida = _rodar(cmd)
            if ok:
                return saida.decode("utf-8", "replace")
    try:
        with open(TEXTO_ARQ, encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def avisar_ilha(titulo, texto):
    try:
        sys.path.insert(0, AQUI)
        import ilha
        ilha.enviar("notificacao", titulo, texto)
    except Exception:
        pass


def abrir_link_no_pc(url):
    if os.environ.get("PONTE_SEM_ABRIR") == "1":
        return False
    try:
        subprocess.Popen(["xdg-open", url],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
        return True
    except Exception:
        return False


# ---------- iPhone como teclado e mouse do PC ----------
# So com interruptor proprio ligado nos Ajustes (padrao desligado:
# quem pareou pra mandar foto nao ganha o teclado junto). Executa
# com xdotool na sessao grafica do PC; sem xdotool/display, diz
# que nao foi -- nunca finge. O texto digitado NUNCA fica gravado
# (pode ser senha): o estado guarda so "digitou N caracteres".
TECLAS_CONTROLE = {
    "enter": "Return", "apagar": "BackSpace", "tab": "Tab",
    "esc": "Escape", "espaco": "space", "delete": "Delete",
    "esquerda": "Left", "direita": "Right", "cima": "Up",
    "baixo": "Down", "inicio": "Home", "fim": "End",
    "copiar": "ctrl+c", "colar": "ctrl+v", "cortar": "ctrl+x",
    "desfazer": "ctrl+z", "tudo": "ctrl+a", "salvar": "ctrl+s",
}


def controle_ligado():
    return config().get("ponte_controle") is True


def tela_ligada():
    # interruptor proprio: parear pra foto nao ganha a tela junto
    return config().get("ponte_tela") is True


def avisos_ligado():
    # interruptor proprio: aviso do PC pode ser particular
    return config().get("ponte_avisos") is True


def lembretes_ligado():
    # interruptor proprio: lembrete pode ser particular
    return config().get("ponte_lembretes") is True


def notas_ligado():
    # interruptor proprio: nota pode ser particular
    return config().get("ponte_notas") is True


def calendario_ligado():
    # interruptor proprio: evento pode ser particular
    return config().get("ponte_calendario") is True


_LEMBRETES_TRAVA = threading.Lock()


def _normalizar_lembrete(item):
    # mesmo formato que apps/lembretes.py carrega e salva
    if isinstance(item, str):
        return {"texto": item, "feito": False, "lista": "Lembretes",
                "data": datetime.datetime.now().isoformat(
                    timespec="seconds"),
                "sinalizado": False, "notas": "", "prioridade": 0}
    if not isinstance(item, dict) or not item.get("texto"):
        return None
    prio = item.get("prioridade") or 0
    return {"texto": str(item["texto"])[:500],
            "feito": bool(item.get("feito")),
            "lista": str(item.get("lista", "Lembretes"))[:40],
            "data": str(item.get("data", "")),
            "sinalizado": bool(item.get("sinalizado")),
            "notas": str(item.get("notas", ""))[:2000],
            "prioridade": max(0, min(3, int(prio)))
            if str(prio).isdigit() else 0}


def _ler_lembretes():
    try:
        with open(LEMBRETES_ARQ, encoding="utf-8") as f:
            dados = json.load(f)
    except Exception:
        return []
    itens = []
    for item in dados if isinstance(dados, list) else []:
        normal = _normalizar_lembrete(item)
        if normal:
            itens.append(normal)
    return itens


def _salvar_lembretes(itens):
    os.makedirs(os.path.dirname(LEMBRETES_ARQ), exist_ok=True)
    tmp = LEMBRETES_ARQ + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)
    os.replace(tmp, LEMBRETES_ARQ)


def listas_lembretes():
    listas = list(LISTAS_FIXAS)
    try:
        with open(LISTAS_LEMBRETES_ARQ, encoding="utf-8") as f:
            dados = json.load(f)
        for item in dados if isinstance(dados, list) else []:
            nome = str(item.get("nome", "")).strip()[:40] \
                if isinstance(item, dict) else ""
            if nome and nome not in listas:
                listas.append(nome)
    except Exception:
        pass
    return listas


def _chave_lembrete(item):
    # identidade sem inventar campo novo no arquivo (o app
    # Lembretes apagaria um id ao salvar): impressao do item;
    # iguais de verdade ganham numero de ocorrencia na lista
    bruto = json.dumps([item["texto"], item["lista"], item["data"],
                        item["feito"]], ensure_ascii=False)
    return hashlib.sha1(bruto.encode()).hexdigest()[:16]


def _data_lembrete_texto(item):
    try:
        quando = datetime.datetime.fromisoformat(item["data"])
    except Exception:
        return ""
    dias = (quando.date() - datetime.date.today()).days
    rotulo = {0: "hoje", 1: "amanhã", -1: "ontem"}.get(
        dias, quando.strftime("%d/%m"))
    return f"{rotulo} às {quando:%H:%M}"


def lembretes_publicos():
    # pendentes primeiro (prioridade, depois data), concluidos
    # no fim -- igual ao app Lembretes do PC
    itens = _ler_lembretes()
    vistos = {}
    publicos = []
    for item in itens:
        chave = _chave_lembrete(item)
        ocorrencia = vistos.get(chave, 0)
        vistos[chave] = ocorrencia + 1
        publicos.append({
            "chave": f"{chave}:{ocorrencia}",
            "texto": item["texto"], "feito": item["feito"],
            "lista": item["lista"],
            "quando": _data_lembrete_texto(item),
            "sinalizado": item["sinalizado"],
            "prioridade": item["prioridade"]})
    publicos.sort(key=lambda i: (
        i["feito"], -i["prioridade"]))
    return publicos[:MAX_LEMBRETES_PAGINA]


def executar_lembrete(dados):
    """(ok, descricao, erro): adiciona, conclui/reabre ou
    apaga no arquivo de verdade, com trava pra nao brigar
    com outra mexida ao mesmo tempo."""
    acao = str(dados.get("acao") or "")
    with _LEMBRETES_TRAVA:
        itens = _ler_lembretes()
        if acao == "adicionar":
            texto = str(dados.get("texto") or "").strip()[:500]
            if not texto:
                return False, "", "escreva o lembrete"
            lista = str(dados.get("lista") or "Lembretes")
            if lista not in listas_lembretes():
                lista = "Lembretes"
            data = str(dados.get("data") or "").strip()
            if data:
                try:
                    data = datetime.datetime.fromisoformat(
                        data).isoformat(timespec="seconds")
                except Exception:
                    return False, "", "data inválida"
            else:
                # sem data, nasce agora -- igual ao app do PC,
                # pra aparecer em Hoje e na lista dele
                data = datetime.datetime.now().isoformat(
                    timespec="seconds")
            itens.append({"texto": texto, "feito": False,
                          "lista": lista, "data": data,
                          "sinalizado": False, "notas": "",
                          "prioridade": 0})
            _salvar_lembretes(itens)
            return True, f"criou lembrete: {texto[:60]}", ""
        if acao in ("alternar", "apagar"):
            chave, _, ocorrencia = str(
                dados.get("chave") or "").partition(":")
            try:
                ocorrencia = int(ocorrencia or 0)
            except Exception:
                ocorrencia = 0
            vistos = 0
            for pos, item in enumerate(itens):
                if _chave_lembrete(item) != chave:
                    continue
                if vistos != ocorrencia:
                    vistos += 1
                    continue
                if acao == "alternar":
                    item["feito"] = not item["feito"]
                    _salvar_lembretes(itens)
                    return True, (
                        ("concluiu" if item["feito"] else "reabriu")
                        + f" lembrete: {item['texto'][:60]}"), ""
                texto = item["texto"]
                del itens[pos]
                _salvar_lembretes(itens)
                return True, f"apagou lembrete: {texto[:60]}", ""
            return False, "", "esse lembrete já mudou no PC"
        return False, "", "ação desconhecida"



_NOTAS_TRAVA = threading.Lock()


def _ler_notas():
    # cru, sem normalizar: o app Notas guarda campos que a
    # Ponte nao conhece (fmt do negrito etc.) e eles tem que
    # sobreviver a uma mexida pelo iPhone
    try:
        with open(NOTAS_ARQ, encoding="utf-8") as f:
            dados = json.load(f)
    except Exception:
        return []
    return [n for n in dados if isinstance(n, dict)] \
        if isinstance(dados, list) else []


def _salvar_notas(itens):
    os.makedirs(os.path.dirname(NOTAS_ARQ), exist_ok=True)
    tmp = NOTAS_ARQ + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=1)
    os.replace(tmp, NOTAS_ARQ)


def _titulo_nota(nota):
    texto = str(nota.get("x") or "")
    return (texto.split("\n")[0].strip()[:40]
            or str(nota.get("t") or "").strip()[:40]
            or "Sem título")


def _chave_nota(nota):
    # identidade sem inventar campo novo no arquivo (o app
    # Notas apagaria um id ao salvar): impressao do conteudo;
    # iguais de verdade ganham numero de ocorrencia na lista.
    # Se a nota mudar no PC, a chave muda junto -- e salvar
    # pelo iPhone nao passa por cima da edicao do PC.
    bruto = json.dumps(
        [str(nota.get("t") or ""), str(nota.get("x") or ""),
         str(nota.get("pasta") or ""), str(nota.get("data") or ""),
         bool(nota.get("fixada"))], ensure_ascii=False)
    return hashlib.sha1(bruto.encode()).hexdigest()[:16]


def _quando_nota(nota):
    try:
        quando = datetime.datetime.fromisoformat(
            str(nota.get("data") or ""))
    except Exception:
        return ""
    dias = (quando.date() - datetime.date.today()).days
    rotulo = {0: "hoje", 1: "amanhã", -1: "ontem"}.get(
        dias, quando.strftime("%d/%m"))
    return f"{rotulo} às {quando:%H:%M}"


def _notas_vivas(itens):
    # Apagadas Recentemente nao vao pro iPhone: la e so o que
    # esta vivo no app Notas
    return [n for n in itens if not n.get("apagada_em")]


def notas_publicas():
    # fixadas primeiro, depois a mais recente -- igual ao app.
    # So titulo e previa: a pagina vigia a cada 4 s e o texto
    # inteiro de 100 notas pesaria no PC fraco; ele vai quando
    # o iPhone toca numa nota (acao "abrir").
    vistos = {}
    publicas = []
    for nota in _notas_vivas(_ler_notas()):
        chave = _chave_nota(nota)
        ocorrencia = vistos.get(chave, 0)
        vistos[chave] = ocorrencia + 1
        linhas = [l.strip() for l in
                  str(nota.get("x") or "").split("\n")[1:]
                  if l.strip()]
        publicas.append({
            "chave": f"{chave}:{ocorrencia}",
            "titulo": _titulo_nota(nota),
            "previa": " ".join(linhas)[:160],
            "pasta": nota.get("pasta")
                     if nota.get("pasta") in PASTAS_NOTAS
                     else "Notas",
            "fixada": bool(nota.get("fixada")),
            "quando": _quando_nota(nota),
            "_data": str(nota.get("data") or "")})
    # fixadas primeiro; dentro de cada grupo, a mais recente
    fixadas = sorted([n for n in publicas if n["fixada"]],
                     key=lambda n: n["_data"], reverse=True)
    resto = sorted([n for n in publicas if not n["fixada"]],
                   key=lambda n: n["_data"], reverse=True)
    saida = (fixadas + resto)[:MAX_NOTAS_PAGINA]
    for nota in saida:
        del nota["_data"]
    return saida


def _achar_nota(itens, chave_bruta):
    chave, _, ocorrencia = str(chave_bruta or "").partition(":")
    try:
        ocorrencia = int(ocorrencia or 0)
    except Exception:
        ocorrencia = 0
    vistos = 0
    for nota in _notas_vivas(itens):
        if _chave_nota(nota) != chave:
            continue
        if vistos != ocorrencia:
            vistos += 1
            continue
        return nota
    return None


def _nota_completa(itens, nota):
    chave = _chave_nota(nota)
    ocorrencia = 0
    for outra in _notas_vivas(itens):
        if outra is nota:
            break
        if _chave_nota(outra) == chave:
            ocorrencia += 1
    return {"chave": f"{chave}:{ocorrencia}",
            "titulo": _titulo_nota(nota),
            "texto": str(nota.get("x") or ""),
            "pasta": nota.get("pasta")
                     if nota.get("pasta") in PASTAS_NOTAS
                     else "Notas",
            "fixada": bool(nota.get("fixada"))}


def executar_nota(dados):
    """(ok, descricao, erro, nota): abre, cria, edita, fixa ou
    apaga no notas.json de verdade, com trava. Apagar manda
    pra Apagadas Recentemente, igual ao app Notas."""
    acao = str(dados.get("acao") or "")
    with _NOTAS_TRAVA:
        itens = _ler_notas()
        if acao == "adicionar":
            texto = str(dados.get("texto") or "")[:MAX_NOTA_TEXTO]
            if not texto.strip():
                return False, "", "escreva a nota", None
            pasta = str(dados.get("pasta") or "Notas")
            if pasta not in PASTAS_NOTAS:
                pasta = "Notas"
            nota = {"t": texto.split("\n")[0][:40] or "Sem título",
                    "x": texto.rstrip("\n"), "pasta": pasta,
                    "fixada": False, "fmt": [],
                    "data": datetime.datetime.now().isoformat(
                        timespec="seconds")}
            itens.insert(0, nota)
            _salvar_notas(itens)
            return (True, f"criou nota: {_titulo_nota(nota)[:60]}",
                    "", None)
        if acao in ("abrir", "editar", "fixar", "apagar"):
            nota = _achar_nota(itens, dados.get("chave"))
            if nota is None:
                return (False, "",
                        "essa nota já mudou no PC — abra de novo",
                        None)
            if acao == "abrir":
                return True, "", "", _nota_completa(itens, nota)
            if acao == "fixar":
                nota["fixada"] = not bool(nota.get("fixada"))
                _salvar_notas(itens)
                return (True,
                        ("fixou" if nota["fixada"] else "desafixou")
                        + f" nota: {_titulo_nota(nota)[:60]}",
                        "", _nota_completa(itens, nota))
            if acao == "apagar":
                nota["apagada_em"] = \
                    datetime.datetime.now().isoformat(
                        timespec="seconds")
                nota["fixada"] = False
                _salvar_notas(itens)
                return (True,
                        "apagou nota (Apagadas Recentemente): "
                        + _titulo_nota(nota)[:60], "", None)
            texto = str(dados.get("texto") or "")[:MAX_NOTA_TEXTO]
            if not texto.strip():
                return False, "", "a nota ficou vazia", None
            pasta = str(dados.get("pasta") or nota.get("pasta")
                        or "Notas")
            if pasta not in PASTAS_NOTAS:
                pasta = "Notas"
            texto = texto.rstrip("\n")
            if texto != str(nota.get("x") or ""):
                nota["x"] = texto
                nota["t"] = texto.split("\n")[0][:40] \
                    or "Sem título"
                # as posicoes do negrito/italico do PC nao valem
                # mais pro texto novo: sai a formatacao, o texto
                # fica inteiro
                nota["fmt"] = []
                nota["data"] = datetime.datetime.now().isoformat(
                    timespec="seconds")
            nota["pasta"] = pasta
            _salvar_notas(itens)
            return (True, f"editou nota: {_titulo_nota(nota)[:60]}",
                    "", _nota_completa(itens, nota))
        return False, "", "ação desconhecida", None


_CALENDARIO_TRAVA = threading.Lock()
_DIAS_SEMANA = ("segunda-feira", "terça-feira", "quarta-feira",
                "quinta-feira", "sexta-feira", "sábado", "domingo")
_MESES = ("janeiro", "fevereiro", "março", "abril", "maio",
          "junho", "julho", "agosto", "setembro", "outubro",
          "novembro", "dezembro")


def _ler_eventos():
    # cru, sem normalizar: evento pode ter campo que a Ponte
    # nao conhece e ele tem que sobreviver a uma mexida pelo
    # iPhone (mesmo cuidado do notas.json)
    try:
        with open(EVENTOS_ARQ, encoding="utf-8") as f:
            dados = json.load(f)
    except Exception:
        return {}
    if not isinstance(dados, dict):
        return {}
    return {str(dia): lista for dia, lista in dados.items()
            if isinstance(lista, list)}


def _salvar_eventos(eventos):
    os.makedirs(os.path.dirname(EVENTOS_ARQ), exist_ok=True)
    tmp = EVENTOS_ARQ + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(eventos, f, ensure_ascii=False, indent=1)
    os.replace(tmp, EVENTOS_ARQ)


def _ler_calendarios():
    # mesma leitura do app Calendario: sem arquivo vale o
    # "Meu calendario" azul; evento antigo em texto puro e dele
    try:
        with open(CALENDARIOS_ARQ, encoding="utf-8") as f:
            dados = json.load(f)
    except Exception:
        dados = None
    if not isinstance(dados, list) or not dados:
        dados = [{"nome": "Meu calendário", "cor": "#007aff",
                  "visivel": True}]
    calendarios = [c for c in dados
                   if isinstance(c, dict) and c.get("nome")]
    if not any(c["nome"] == "Meu calendário" for c in calendarios):
        calendarios.insert(0, {"nome": "Meu calendário",
                               "cor": "#007aff", "visivel": True})
    saida = []
    for c in calendarios:
        cor = str(c.get("cor") or "#007aff")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", cor):
            cor = "#007aff"
        saida.append({"nome": str(c["nome"])[:60], "cor": cor,
                      "visivel": bool(c.get("visivel", True))})
    return saida


def calendarios_publicos():
    # so os visiveis: calendario escondido no PC nao vai pro
    # iPhone, nem pra escolher ao criar evento
    return [{"nome": c["nome"], "cor": c["cor"]}
            for c in _ler_calendarios() if c["visivel"]]


def _info_evento(evento):
    """(titulo, nome do calendario) de qualquer evento."""
    if isinstance(evento, dict):
        return (str(evento.get("titulo") or ""),
                str(evento.get("calendario") or "Meu calendário"))
    return str(evento), "Meu calendário"


def _chave_evento(dia_iso, evento):
    # identidade sem inventar campo novo no arquivo (o app
    # Calendario apagaria um id ao salvar): impressao do dia e
    # do evento inteiro, campos extras incluidos; iguais de
    # verdade ganham numero de ocorrencia. Se o evento mudar
    # no PC, a chave muda junto -- apagar com chave velha nao
    # apaga outro evento.
    bruto = json.dumps([dia_iso, evento], ensure_ascii=False,
                       sort_keys=True, default=str)
    return hashlib.sha1(bruto.encode()).hexdigest()[:16]


def _eventos_com_chave(eventos):
    """[(chave_com_ocorrencia, dia_iso, posicao, evento)] na
    ordem do arquivo (dia crescente, ordem da lista do dia):
    a mesma travessia pra listar e pra apagar, pra ocorrencia
    bater dos dois lados."""
    vistos = {}
    saida = []
    for dia_iso in sorted(eventos):
        for pos, evento in enumerate(eventos[dia_iso]):
            chave = _chave_evento(dia_iso, evento)
            ocorrencia = vistos.get(chave, 0)
            vistos[chave] = ocorrencia + 1
            saida.append((f"{chave}:{ocorrencia}", dia_iso,
                          pos, evento))
    return saida


def _rotulo_dia_evento(dia, hoje):
    if dia == hoje:
        return "Hoje"
    if dia == hoje + datetime.timedelta(days=1):
        return "Amanhã"
    return (f"{_DIAS_SEMANA[dia.weekday()]}, {dia.day} de "
            f"{_MESES[dia.month - 1]}"
            + (f" de {dia.year}" if dia.year != hoje.year
               else ""))


def eventos_publicos():
    # proximos de verdade, agrupaveis por dia na pagina:
    # hoje ate DIAS_EVENTOS_PAGINA dias, calendario visivel,
    # ate MAX_EVENTOS_PAGINA -- leve pra vigia de 4 s
    calendarios = {c["nome"]: c for c in _ler_calendarios()}
    hoje = datetime.date.today()
    limite = hoje + datetime.timedelta(days=DIAS_EVENTOS_PAGINA)
    publicos = []
    for chave, dia_iso, _pos, evento in _eventos_com_chave(
            _ler_eventos()):
        try:
            dia = datetime.date.fromisoformat(dia_iso)
        except Exception:
            continue
        if dia < hoje or dia > limite:
            continue
        titulo, nome = _info_evento(evento)
        if not titulo.strip():
            continue
        cal = calendarios.get(nome)
        if cal is not None and not cal["visivel"]:
            continue
        publicos.append({
            "chave": chave, "titulo": titulo[:200],
            "data": dia_iso,
            "dia": _rotulo_dia_evento(dia, hoje),
            "calendario": nome,
            "cor": cal["cor"] if cal else "#8e8e93"})
        if len(publicos) >= MAX_EVENTOS_PAGINA:
            break
    return publicos


def executar_evento(dados):
    """(ok, descricao, erro): cria ou apaga no eventos.json
    de verdade, com trava. Calendarios nao sao tocados."""
    acao = str(dados.get("acao") or "")
    with _CALENDARIO_TRAVA:
        eventos = _ler_eventos()
        if acao == "adicionar":
            titulo = str(dados.get("titulo") or "").strip()[:200]
            if not titulo:
                return False, "", "escreva o evento"
            try:
                dia = datetime.date.fromisoformat(
                    str(dados.get("data") or "").strip())
            except Exception:
                return False, "", "escolha a data do evento"
            if dia < datetime.date.today():
                return (False, "",
                        "escolha hoje ou um dia depois")
            visiveis = [c["nome"] for c in _ler_calendarios()
                        if c["visivel"]]
            if not visiveis:
                return (False, "",
                        "todos os calendários estão escondidos "
                        "no PC")
            nome = str(dados.get("calendario") or "")
            if nome not in visiveis:
                nome = visiveis[0]
            eventos.setdefault(dia.isoformat(), []).append(
                {"titulo": titulo, "calendario": nome})
            _salvar_eventos(eventos)
            quando = _rotulo_dia_evento(
                dia, datetime.date.today()).lower()
            return (True,
                    f"criou evento: {titulo[:60]} ({quando})", "")
        if acao == "apagar":
            alvo = str(dados.get("chave") or "")
            for chave, dia_iso, pos, evento in _eventos_com_chave(
                    eventos):
                if chave != alvo:
                    continue
                titulo, _nome = _info_evento(evento)
                del eventos[dia_iso][pos]
                if not eventos[dia_iso]:
                    del eventos[dia_iso]
                _salvar_eventos(eventos)
                return (True,
                        f"apagou evento: {titulo[:60]}", "")
            return (False, "",
                    "esse evento já mudou no PC — abra de novo")
        return False, "", "ação desconhecida"


# o que vale mandar pro iPhone: aviso de verdade, nao o que muda
# toda hora (musica, cronometro, volume, brilho, foco)
TIPOS_AVISO = {"notificacao", "timer", "atualizacao", "bateria",
               "airdrop"}


def _aviso_vale(evento):
    tipo = str(evento.get("tipo") or "")
    titulo = str(evento.get("titulo") or "").strip()
    if tipo not in TIPOS_AVISO or not titulo:
        return False
    # AirDrop so quando conclui, nao a cada % do progresso
    if tipo == "airdrop":
        try:
            if float(evento.get("progresso") or 0) < 100:
                return False
        except Exception:
            return False
    # sem eco: o que o proprio iPhone mandou nao volta pra ele
    if titulo in ("Do iPhone", "Aviso do iPhone") or \
            titulo.startswith("iPhone "):
        return False
    return True


def _ler_evento_ilha():
    try:
        with open(ILHA_EVENTO, encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, dict) else {}
    except Exception:
        return {}


_TELA_CACHE = {"quando": 0.0, "jpeg": b"", "largura": 0, "altura": 0}
_TELA_TRAVA = threading.Lock()


def capturar_tela(max_largura=960):
    """Foto leve da tela do PC (JPEG), ou None sem fingir.

    Cache de 0,8 s: a pagina pede a cada 2 s e o PC fraco nao
    captura duas vezes a toa. Reduz pra no maximo 960 px de
    largura -- no iPhone le-se o essencial e o arquivo fica
    leve pro Wi-Fi e pro Core 2 Duo."""
    agora = time.time()
    with _TELA_TRAVA:
        if _TELA_CACHE["jpeg"] and agora - _TELA_CACHE["quando"] < 0.8:
            return (_TELA_CACHE["jpeg"], _TELA_CACHE["largura"],
                    _TELA_CACHE["altura"])
        img = None
        if os.environ.get("DISPLAY"):
            try:
                from PIL import ImageGrab
                img = ImageGrab.grab().convert("RGB")
            except Exception:
                img = None
            if img is None and shutil.which("scrot"):
                try:
                    import tempfile
                    from PIL import Image
                    with tempfile.NamedTemporaryFile(
                            suffix=".png", delete=False) as tmp:
                        caminho = tmp.name
                    subprocess.run(["scrot", "-z", "-o", caminho],
                                   capture_output=True, timeout=10)
                    img = Image.open(caminho).convert("RGB")
                    os.unlink(caminho)
                except Exception:
                    img = None
        if img is None:
            return None
        largura, altura = img.size
        if largura > max_largura:
            img = img.resize(
                (max_largura,
                 max(1, round(altura * max_largura / largura))))
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=70)
        _TELA_CACHE.update(quando=agora, jpeg=buf.getvalue(),
                           largura=largura, altura=altura)
        return _TELA_CACHE["jpeg"], largura, altura


def tamanho_tela():
    """Tamanho real da tela (pro toque cair no ponto certo)."""
    if shutil.which("xdotool") and os.environ.get("DISPLAY"):
        try:
            saida = subprocess.run(
                ["xdotool", "getdisplaygeometry"],
                capture_output=True, text=True, timeout=5).stdout
            larg, alt = saida.split()[:2]
            return int(larg), int(alt)
        except Exception:
            pass
    foto = capturar_tela()
    return (foto[1], foto[2]) if foto else (0, 0)


def _xdotool(*args):
    if not shutil.which("xdotool") or not os.environ.get("DISPLAY"):
        return False
    try:
        r = subprocess.run(["xdotool", *args], capture_output=True,
                           timeout=10)
        return r.returncode == 0
    except Exception:
        return False


def executar_controle(dados):
    """Executa uma acao de teclado/mouse vinda do iPhone pareado.
    Devolve (ok, descricao_pra_registrar_ou_None, erro)."""
    acao = str(dados.get("acao") or "")
    if acao == "digitar":
        texto = str(dados.get("texto") or "")[:2000]
        if not texto:
            return False, None, "nada pra digitar"
        # delay 0 derruba acento (remapa o teclado as pressas);
        # 12 ms por caractere digita "acao" com cedilha certinho
        ritmo = "12" if any(ord(c) > 127 for c in texto) else "1"
        if _xdotool("type", "--clearmodifiers", "--delay", ritmo,
                    "--", texto):
            return True, f"digitou {len(texto)} caracteres", ""
        return False, None, "sem xdotool/display neste PC"
    if acao == "tecla":
        tecla = TECLAS_CONTROLE.get(str(dados.get("tecla") or ""))
        if not tecla:
            return False, None, "tecla nao permitida"
        if _xdotool("key", "--clearmodifiers", tecla):
            return True, f"tecla {dados.get('tecla')}", ""
        return False, None, "sem xdotool/display neste PC"
    if acao == "mover":
        try:
            dx = max(-300, min(300, int(dados.get("dx") or 0)))
            dy = max(-300, min(300, int(dados.get("dy") or 0)))
        except Exception:
            return False, None, "movimento invalido"
        if dx or dy:
            _xdotool("mousemove_relative", "--", str(dx), str(dy))
        return True, None, ""      # mover nao vira registro
    if acao == "clicar":
        botao = 3 if str(dados.get("botao")) == "3" else 1
        vezes = 2 if str(dados.get("vezes")) == "2" else 1
        args = ["click"] + (["--repeat", "2"] if vezes == 2
                            else []) + [str(botao)]
        if _xdotool(*args):
            nome = "direito" if botao == 3 else "esquerdo"
            return True, f"clicou ({nome})", ""
        return False, None, "sem xdotool/display neste PC"
    if acao == "tocar":
        # toque na foto da tela: fracao 0..1 vira ponto real
        try:
            fx = float(dados.get("x"))
            fy = float(dados.get("y"))
        except Exception:
            return False, None, "toque invalido"
        if not (0 <= fx <= 1 and 0 <= fy <= 1):
            return False, None, "toque fora da tela"
        larg, alt = tamanho_tela()
        if not larg or not alt:
            return False, None, "sem display neste PC"
        x = min(larg - 1, int(fx * larg))
        y = min(alt - 1, int(fy * alt))
        if _xdotool("mousemove", str(x), str(y), "click", "1"):
            return True, "tocou na tela do PC", ""
        return False, None, "sem xdotool/display neste PC"
    if acao == "rolar":
        try:
            dy = int(dados.get("dy") or 0)
        except Exception:
            dy = 0
        if dy:
            _xdotool("click", "--repeat",
                     str(max(1, min(10, abs(dy)))),
                     "5" if dy > 0 else "4")
        return True, None, ""
    return False, None, "acao desconhecida"


def arquivos_para_iphone():
    """O que esta esperando o iPhone baixar, mais novo primeiro."""
    itens = []
    try:
        for nome in os.listdir(PARA_IPHONE):
            caminho = os.path.join(PARA_IPHONE, nome)
            if nome.startswith(".") or not os.path.isfile(caminho):
                continue
            st = os.stat(caminho)
            itens.append({"nome": nome,
                          "tamanho": tamanho_bonito(st.st_size),
                          "bytes": st.st_size,
                          "modificado": int(st.st_mtime)})
    except Exception:
        pass
    return sorted(itens, key=lambda i: -i["modificado"])


def _hash_token(token):
    return hashlib.sha256(str(token).encode()).hexdigest()


def nome_aparelho(user_agent):
    """Nome honesto a partir do Safari: o iOS nao expoe o modelo."""
    ua = user_agent or ""
    for marca in ("iPhone", "iPad", "iPod"):
        if marca in ua:
            m = re.search(r"OS (\d+)[_.](\d+)", ua)
            return f"{marca} (iOS {m.group(1)}.{m.group(2)})" if m else marca
    if "Android" in ua:
        return "Android"
    if "Macintosh" in ua:
        return "Mac"
    return "Aparelho pareado"


def ler_aparelhos():
    try:
        with open(APARELHOS_ARQ, encoding="utf-8") as f:
            dados = json.load(f)
        agora = time.time()
        return {h: a for h, a in dados.items()
                if isinstance(a, dict)
                and agora - float(a.get("ultimo") or 0)
                < VALIDADE_LEMBRADO}
    except Exception:
        return {}


def aparelhos_publicos(aparelhos=None):
    aparelhos = ler_aparelhos() if aparelhos is None else aparelhos
    agora = time.time()
    itens = []
    for h, a in aparelhos.items():
        ultimo = float(a.get("ultimo") or 0)
        itens.append({
            "id": h[:8], "nome": a.get("nome") or "Aparelho pareado",
            "ultimo": ultimo,
            "ultimo_texto": time.strftime(
                "%d/%m %H:%M", time.localtime(ultimo)) if ultimo else "",
            "conectado": agora - ultimo < 30})
    return sorted(itens, key=lambda i: -i["ultimo"])


class Ponte:
    """O servico em si: codigo, aparelhos pareados e estado."""

    def __init__(self, porta=PORTA):
        self.porta_pedida = porta
        self.porta = porta
        self.codigo = f"{secrets.randbelow(1_000_000):06d}"
        self.admin = secrets.token_hex(16)
        self.tokens = set()
        self.aparelhos = ler_aparelhos()
        self._aparelhos_salvos_em = 0
        self.tentativas = {}          # ip -> [erros, bloqueado_ate]
        self.ultimo_contato = 0
        self.recebidos = []           # [{nome, tamanho, quando}]
        self.link_iphone = ""
        self.texto_iphone = ""      # texto que o PC empurrou
        self.baixados = []          # iPhone baixou: [{nome,...}]
        self.ultimo_link_recebido = ""
        self.ultimo_texto = ""
        self.ultimo_controle = {}   # {descricao, aparelho, quando}
        self.ultima_tela = {}       # {aparelho, quando}
        self.ultimo_lembrete = {}   # {descricao, aparelho, quando}
        self.ultima_nota = {}       # {descricao, aparelho, quando}
        self.ultimo_evento = {}     # {descricao, aparelho, quando}
        self._aviso_controle_em = 0
        self._aviso_tela_em = 0
        # avisos do PC pro iPhone: lista guardada so com o
        # interruptor ligado; desligado, nem le nem guarda
        self.avisos = self._ler_avisos() if avisos_ligado() else []
        self._avisos_antes = avisos_ligado()
        # o aviso que ja estava na Ilha nao e replayado
        self._aviso_ts_visto = float(
            _ler_evento_ilha().get("ts") or 0)
        self._vigia_avisos_parar = False
        self.httpd = None
        self.mdns = None
        self.dono = "servidor"
        self._ultima_gravacao = 0
        self.trava = threading.Lock()

    @property
    def endereco(self):
        return f"http://{ip_da_rede()}:{self.porta}"

    @property
    def url_qr(self):
        return f"{self.endereco}/?c={self.codigo}"

    @property
    def endereco_local(self):
        return f"http://{NOME_LOCAL}:{self.porta}"

    def _salvar_aparelhos(self):
        os.makedirs(DADOS, exist_ok=True)
        tmp = APARELHOS_ARQ + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.aparelhos, f, ensure_ascii=False)
        os.chmod(tmp, 0o600)
        os.replace(tmp, APARELHOS_ARQ)
        self._aparelhos_salvos_em = time.time()

    def novo_codigo(self):
        # troca so o codigo de entrada; quem ja pareou continua
        # lembrado (revogar e o botao Esquecer aparelhos)
        with self.trava:
            self.codigo = f"{secrets.randbelow(1_000_000):06d}"
        self.gravar_estado()
        return self.codigo

    def esquecer(self, id_curto=""):
        with self.trava:
            if id_curto:
                alvos = [h for h in self.aparelhos
                         if h.startswith(str(id_curto))]
            else:
                alvos = list(self.aparelhos)
            for h in alvos:
                del self.aparelhos[h]
            if not id_curto:
                self.tokens.clear()
            if alvos:
                self._salvar_aparelhos()
        self.gravar_estado()
        return len(alvos)

    def parear(self, codigo, ip, user_agent=""):
        agora = time.time()
        with self.trava:
            erros, ate = self.tentativas.get(ip, (0, 0))
            if agora < ate:
                return None, "bloqueado"
            if hmac.compare_digest(str(codigo or ""), self.codigo):
                token = secrets.token_hex(24)
                self.tokens.add(token)
                # lembrado: so o hash fica no PC, por 180 dias
                self.aparelhos[_hash_token(token)] = {
                    "nome": nome_aparelho(user_agent),
                    "criado": agora, "ultimo": agora, "ip": ip}
                while len(self.aparelhos) > MAX_APARELHOS:
                    velho = min(self.aparelhos,
                                key=lambda h: self.aparelhos[h]["ultimo"])
                    del self.aparelhos[velho]
                self._salvar_aparelhos()
                self.tentativas.pop(ip, None)
                self.ultimo_contato = agora
                return token, "ok"
            erros += 1
            if erros >= 10:
                self.tentativas[ip] = (0, agora + 60)
                return None, "bloqueado"
            self.tentativas[ip] = (erros, 0)
            return None, "errado"

    def token_valido(self, token, ip="", user_agent=""):
        if not token:
            return False
        if token in self.tokens:
            return True
        h = _hash_token(token)
        aparelho = self.aparelhos.get(h)
        if not aparelho:
            return False
        agora = time.time()
        if agora - float(aparelho.get("ultimo") or 0) \
                >= VALIDADE_LEMBRADO:
            with self.trava:
                self.aparelhos.pop(h, None)
                self._salvar_aparelhos()
            return False
        self.tokens.add(token)
        aparelho["ultimo"] = agora
        if ip:
            aparelho["ip"] = ip
        if user_agent:
            aparelho["nome"] = nome_aparelho(user_agent)
        # nao grava no disco a cada vigia de 4 s da pagina
        if agora - self._aparelhos_salvos_em > 300:
            self._salvar_aparelhos()
        return True

    def contato(self):
        self.ultimo_contato = time.time()
        # a janela le o estado do arquivo: regrava no maximo a
        # cada 10 s pra pilula "iPhone conectado" ser verdade
        if self.ultimo_contato - self._ultima_gravacao > 10:
            self._ultima_gravacao = self.ultimo_contato
            self.gravar_estado()

    def registrar_recebido(self, nome, tamanho):
        with self.trava:
            self.recebidos.insert(0, {
                "nome": nome, "tamanho": tamanho,
                "quando": time.strftime("%H:%M")})
            self.recebidos = self.recebidos[:8]
        self.gravar_estado()

    def registrar_baixado(self, nome, aparelho):
        # confirmacao de verdade: so depois do arquivo inteiro
        # ter saido pro iPhone (download cortado nao conta)
        with self.trava:
            self.baixados.insert(0, {
                "nome": nome, "aparelho": aparelho,
                "quando": time.strftime("%H:%M")})
            self.baixados = self.baixados[:8]
        self.gravar_estado()

    def registrar_controle(self, descricao, aparelho):
        # so a descricao generica: texto digitado nunca entra aqui
        with self.trava:
            self.ultimo_controle = {
                "descricao": descricao, "aparelho": aparelho,
                "quando": time.strftime("%H:%M")}
        self.gravar_estado()

    def registrar_tela(self, aparelho):
        # so aparelho e hora: a foto da tela nunca fica gravada
        with self.trava:
            self.ultima_tela = {
                "aparelho": aparelho,
                "quando": time.strftime("%H:%M")}
        self.gravar_estado()

    def registrar_lembrete(self, descricao, aparelho):
        with self.trava:
            self.ultimo_lembrete = {
                "descricao": descricao, "aparelho": aparelho,
                "quando": time.strftime("%H:%M")}
        self.gravar_estado()

    def registrar_nota(self, descricao, aparelho):
        with self.trava:
            self.ultima_nota = {
                "descricao": descricao, "aparelho": aparelho,
                "quando": time.strftime("%H:%M")}
        self.gravar_estado()

    def registrar_evento(self, descricao, aparelho):
        with self.trava:
            self.ultimo_evento = {
                "descricao": descricao, "aparelho": aparelho,
                "quando": time.strftime("%H:%M")}
        self.gravar_estado()

    def _ler_avisos(self):
        try:
            with open(AVISOS_ARQ, encoding="utf-8") as f:
                dados = json.load(f)
            return dados[:MAX_AVISOS] if isinstance(dados, list) \
                else []
        except Exception:
            return []

    def _salvar_avisos(self):
        try:
            os.makedirs(DADOS, exist_ok=True)
            tmp = AVISOS_ARQ + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.avisos, f, ensure_ascii=False)
            os.chmod(tmp, 0o600)
            os.replace(tmp, AVISOS_ARQ)
        except Exception:
            pass

    def coletar_aviso(self):
        """Olha o aviso atual da Ilha e, se for novo e valer,
        guarda pra pagina do iPhone. Leve: um arquivo pequeno."""
        ligado = avisos_ligado()
        evento = _ler_evento_ilha()
        ts = float(evento.get("ts") or 0)
        if not ligado:
            if self._avisos_antes:
                # desligou: apaga a lista guardada de verdade
                with self.trava:
                    self.avisos = []
                self._salvar_avisos()
                self.gravar_estado()
            self._avisos_antes = False
            self._aviso_ts_visto = ts
            return
        if not self._avisos_antes:
            # acabou de ligar: so avisos daqui pra frente,
            # o que ja estava na Ilha nao vaza pro iPhone
            self._avisos_antes = True
            self._aviso_ts_visto = ts
            self.gravar_estado()
            return
        if ts <= self._aviso_ts_visto:
            return
        self._aviso_ts_visto = ts
        if not _aviso_vale(evento):
            return
        aviso = {
            "titulo": str(evento.get("titulo") or "")[:120],
            "texto": str(evento.get("texto") or "")[:300],
            "tipo": str(evento.get("tipo") or ""),
            "quando": time.strftime("%H:%M",
                                    time.localtime(ts)),
            "ts": ts}
        with self.trava:
            self.avisos.insert(0, aviso)
            self.avisos = self.avisos[:MAX_AVISOS]
        self._salvar_avisos()
        self.gravar_estado()

    def limpar_avisos(self):
        with self.trava:
            self.avisos = []
        self._salvar_avisos()
        self.gravar_estado()

    def _vigiar_avisos(self):
        # meio segundo, so um arquivo pequeno: leve pro PC fraco
        # e pega o aviso mesmo com a pagina do iPhone fechada
        while not self._vigia_avisos_parar:
            try:
                self.coletar_aviso()
            except Exception:
                pass
            time.sleep(0.5)

    def gravar_estado(self, ligado=True):
        os.makedirs(DADOS, exist_ok=True)
        dados = {
            "ligado": ligado, "pid": os.getpid(), "porta": self.porta,
            "endereco": self.endereco, "url_qr": self.url_qr,
            "endereco_local": self.endereco_local,
            "mdns": bool(self.mdns and self.mdns.ok),
            "codigo": self.codigo, "admin": self.admin,
            "ultimo_contato": self.ultimo_contato,
            "recebidos": self.recebidos,
            "link_iphone": self.link_iphone,
            "baixados": self.baixados,
            "ultimo_link_recebido": self.ultimo_link_recebido,
            "ultimo_texto": self.ultimo_texto[:200],
            "controle": controle_ligado(),
            "ultimo_controle": self.ultimo_controle,
            "tela": tela_ligada(),
            "ultima_tela": self.ultima_tela,
            "avisos_ligado": avisos_ligado(),
            "lembretes_ligado": lembretes_ligado(),
            "ultimo_lembrete": self.ultimo_lembrete,
            "notas_ligado": notas_ligado(),
            "ultima_nota": self.ultima_nota,
            "calendario_ligado": calendario_ligado(),
            "ultimo_evento": self.ultimo_evento,
            "avisos": self.avisos if avisos_ligado() else [],
            "ultimo_aviso": (self.avisos[0]
                             if avisos_ligado() and self.avisos
                             else {}),
            "recebidos_pasta": RECEBIDOS, "para_iphone_pasta": PARA_IPHONE,
            "aparelhos": aparelhos_publicos(self.aparelhos),
        }
        tmp = ESTADO + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False)
        os.chmod(tmp, 0o600)
        os.replace(tmp, ESTADO)
        return dados

    def iniciar(self):
        os.makedirs(RECEBIDOS, exist_ok=True)
        os.makedirs(PARA_IPHONE, exist_ok=True)
        ponte = self

        class Manipulador(_Manipulador):
            pass
        Manipulador.ponte = ponte
        porta = self.porta_pedida
        ultimo_erro = None
        for tentativa in range(10):
            try:
                self.httpd = ThreadingHTTPServer(
                    ("0.0.0.0", porta), Manipulador)
                break
            except OSError as e:
                ultimo_erro = e
                if porta == 0:
                    raise
                porta += 1
        if self.httpd is None:
            raise ultimo_erro
        self.httpd.daemon_threads = True
        self.porta = self.httpd.server_address[1]
        # nome fixo na rede: se nao subir, a ponte segue pelo IP
        self.mdns = AnuncianteLocal().iniciar()
        self.gravar_estado()
        fio = threading.Thread(target=self.httpd.serve_forever,
                               daemon=True)
        fio.start()
        self._vigia_avisos_parar = False
        threading.Thread(target=self._vigiar_avisos,
                         daemon=True).start()
        return self

    def parar(self):
        self._vigia_avisos_parar = True
        if self.mdns is not None:
            self.mdns.parar()
            self.mdns = None
        try:
            self.gravar_estado(ligado=False)
        except Exception:
            pass
        if self.httpd:
            threading.Thread(target=self.httpd.shutdown,
                             daemon=True).start()
            self.httpd = None


def ler_estado():
    try:
        with open(ESTADO, encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, dict) else {}
    except Exception:
        return {}


def servico_vivo():
    """Estado do servico se ele estiver rodando de verdade."""
    estado = ler_estado()
    pid = estado.get("pid")
    if not estado.get("ligado") or not pid:
        return {}
    try:
        os.kill(int(pid), 0)
    except Exception:
        return {}
    return estado


def chamar_admin(estado, caminho, dados=None):
    """Janela/Ajustes falando com o servico (mesmo processo ou nao)."""
    import http.client
    corpo = json.dumps(dados or {}).encode()
    conexao = http.client.HTTPConnection(
        "127.0.0.1", int(estado["porta"]), timeout=10)
    conexao.request("POST", caminho, corpo, {
        "Content-Type": "application/json",
        "X-Ponte-Admin": estado.get("admin", "")})
    resposta = conexao.getresponse()
    bruto = resposta.read()
    conexao.close()
    try:
        return json.loads(bruto.decode())
    except Exception:
        return {"ok": False}


class _Leitor:
    """Le o corpo do pedido em pedacos, sem encher a RAM."""

    def __init__(self, rfile, restante):
        self.rfile = rfile
        self.restante = restante
        self.buf = b""

    def _encher(self):
        if self.restante <= 0:
            return False
        pedaco = self.rfile.read(min(65536, self.restante))
        if not pedaco:
            self.restante = 0
            return False
        self.restante -= len(pedaco)
        self.buf += pedaco
        return True

    def ler_ate(self, marcador, destino=None, limite=None):
        """Consome ate o marcador. Devolve (achou, bytes, total).
        Com destino (arquivo aberto), grava em vez de guardar."""
        guardado = bytearray()
        total = 0
        while True:
            pos = self.buf.find(marcador)
            if pos >= 0:
                dados, self.buf = self.buf[:pos], \
                    self.buf[pos + len(marcador):]
                total += len(dados)
                if destino is not None:
                    destino.write(dados)
                elif limite is None or len(guardado) < limite:
                    guardado += dados[:limite - len(guardado)] \
                        if limite else dados
                return True, bytes(guardado), total
            # guarda so a cauda que pode ser o comeco do marcador
            seguro = len(self.buf) - (len(marcador) - 1)
            if seguro > 0:
                dados, self.buf = self.buf[:seguro], self.buf[seguro:]
                total += len(dados)
                if destino is not None:
                    destino.write(dados)
                elif limite is None or len(guardado) < limite:
                    guardado += dados[:limite - len(guardado)] \
                        if limite else dados
            if not self._encher():
                dados, self.buf = self.buf, b""
                total += len(dados)
                if destino is not None:
                    destino.write(dados)
                elif limite is None or len(guardado) < limite:
                    guardado += dados[:limite - len(guardado)] \
                        if limite else dados
                return False, bytes(guardado), total

    def ler_exato(self, n):
        while len(self.buf) < n and self._encher():
            pass
        dados, self.buf = self.buf[:n], self.buf[n:]
        return dados


def _receber_multipart(handler):
    """Grava os arquivos do formulario direto no disco."""
    tipo = handler.headers.get("Content-Type", "")
    m = re.search(r"boundary=([^;]+)", tipo)
    if not m:
        return None, "sem boundary"
    fronteira = m.group(1).strip().strip('"').encode()
    total = int(handler.headers.get("Content-Length") or 0)
    leitor = _Leitor(handler.rfile, total)
    achou, _x, _t = leitor.ler_ate(b"--" + fronteira, limite=65536)
    if not achou:
        return None, "formulario quebrado"
    recebidos = []
    while True:
        seguinte = leitor.ler_exato(2)
        if seguinte == b"--":
            break
        if seguinte != b"\r\n":
            return recebidos, "formulario quebrado"
        achou, cabecalho, _t = leitor.ler_ate(b"\r\n\r\n", limite=65536)
        if not achou:
            return recebidos, "formulario quebrado"
        texto_cab = cabecalho.decode("utf-8", "replace")
        disp = re.search(r'filename="([^"]*)"', texto_cab)
        nome = nome_seguro(disp.group(1)) if disp and disp.group(1) \
            else None
        if nome:
            os.makedirs(RECEBIDOS, exist_ok=True)
            tmp = os.path.join(
                RECEBIDOS, f".ponte-{secrets.token_hex(6)}.tmp")
            try:
                with open(tmp, "wb") as destino:
                    achou, _x, tamanho = leitor.ler_ate(
                        b"\r\n--" + fronteira, destino=destino)
                if tamanho > MAX_ARQUIVO:
                    os.unlink(tmp)
                    return recebidos, "arquivo maior que 2 GB"
                final = destino_livre(RECEBIDOS, nome)
                os.replace(tmp, final)
                recebidos.append((os.path.basename(final), tamanho))
            except Exception:
                try:
                    os.unlink(tmp)
                except Exception:
                    pass
                raise
        else:
            achou, _x, _t = leitor.ler_ate(
                b"\r\n--" + fronteira, limite=65536)
        if not achou:
            break
    return recebidos, None


class _Manipulador(BaseHTTPRequestHandler):
    ponte = None
    protocol_version = "HTTP/1.1"
    server_version = "ComputadorRetro"

    def log_message(self, *args):
        pass

    # ---- respostas ----
    def _responder(self, codigo, corpo, tipo="application/json",
                   extras=None):
        if isinstance(corpo, (dict, list)):
            corpo = json.dumps(corpo, ensure_ascii=False).encode()
        elif isinstance(corpo, str):
            corpo = corpo.encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo +
                         ("; charset=utf-8"
                          if tipo.startswith(("text/",
                                              "application/json"))
                          else ""))
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        for chave, valor in (extras or {}).items():
            self.send_header(chave, valor)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corpo)

    def _cookie_token(self):
        for parte in self.headers.get("Cookie", "").split(";"):
            if "=" in parte:
                chave, valor = parte.strip().split("=", 1)
                if chave == "ponte":
                    return valor
        return ""

    def _pareado(self):
        return self.ponte.token_valido(
            self._cookie_token(), self.client_address[0],
            self.headers.get("User-Agent", ""))

    def _corpo_json(self):
        tamanho = min(int(self.headers.get("Content-Length") or 0),
                      MAX_TEXTO + 65536)
        bruto = self.rfile.read(tamanho) if tamanho else b""
        try:
            dados = json.loads(bruto.decode() or "{}")
            return dados if isinstance(dados, dict) else {}
        except Exception:
            # formulario comum (pagina de pareamento)
            return {k: v[0] for k, v in
                    urllib.parse.parse_qs(bruto.decode()).items()}

    def _exigir_pareado(self):
        if self._pareado():
            self.ponte.contato()
            return True
        self._responder(401, {"ok": False, "erro": "nao pareado"})
        return False

    # ---- rotas ----
    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        rota, query = url.path, urllib.parse.parse_qs(url.query)
        ponte = self.ponte
        if rota == "/":
            codigo = (query.get("c") or [""])[0]
            if codigo and not self._pareado():
                token, estado = ponte.parear(
                    codigo, self.client_address[0],
                    self.headers.get("User-Agent", ""))
                if token:
                    return self._responder(303, b"", "text/html", {
                        "Location": "/",
                        "Set-Cookie": f"ponte={token}; Path=/; "
                                      "HttpOnly; SameSite=Lax; "
                                      f"Max-Age={VALIDADE_LEMBRADO}"})
                return self._responder(
                    200, _pagina_parear(estado), "text/html")
            if self._pareado():
                ponte.contato()
                return self._responder(
                    200, _pagina_ponte(ponte.porta), "text/html")
            return self._responder(200, _pagina_parear(), "text/html")
        if rota == "/api/estado":
            if not self._exigir_pareado():
                return
            ponte.coletar_aviso()
            return self._responder(200, {
                "ok": True, "controle": controle_ligado(),
                "tela": tela_ligada(),
                "avisos_ligado": avisos_ligado(),
                "avisos": (ponte.avisos if avisos_ligado()
                           else []),
                "lembretes_ligado": lembretes_ligado(),
                "lembretes": (lembretes_publicos()
                              if lembretes_ligado() else []),
                "listas_lembretes": (listas_lembretes()
                                     if lembretes_ligado()
                                     else []),
                "notas_ligado": notas_ligado(),
                "notas": (notas_publicas()
                          if notas_ligado() else []),
                "pastas_notas": (list(PASTAS_NOTAS)
                                 if notas_ligado() else []),
                "calendario_ligado": calendario_ligado(),
                "eventos": (eventos_publicos()
                            if calendario_ligado() else []),
                "calendarios": (calendarios_publicos()
                                if calendario_ligado() else []),
                "link_iphone": ponte.link_iphone,
                "texto_iphone": ponte.texto_iphone,
                "arquivos": arquivos_para_iphone(),
                "nome": "Computador Retrô"})
        if rota == "/tela.jpg":
            if not self._exigir_pareado():
                return
            if not tela_ligada():
                return self._responder(403, {
                    "ok": False,
                    "erro": "ver a tela desligado nos Ajustes "
                            "do PC"})
            foto = capturar_tela()
            if not foto:
                return self._responder(503, {
                    "ok": False,
                    "erro": "nao consegui capturar a tela "
                            "neste PC"})
            jpeg, larg, alt = foto
            # aviso visivel no PC, sem repetir a cada foto
            if time.time() - ponte._aviso_tela_em > 300:
                ponte._aviso_tela_em = time.time()
                avisar_ilha("iPhone vendo a tela do PC",
                            "Pela Ponte, no Wi-Fi de casa")
                ponte.registrar_tela(nome_aparelho(
                    self.headers.get("User-Agent", "")))
            return self._responder(200, jpeg, "image/jpeg", {
                "X-Tela-Largura": str(larg),
                "X-Tela-Altura": str(alt)})
        if rota == "/arquivos":
            if not self._exigir_pareado():
                return
            return self._responder(
                200, {"ok": True,
                      "arquivos": arquivos_para_iphone()})
        if rota == "/baixar":
            if not self._exigir_pareado():
                return
            nome = nome_seguro((query.get("nome") or [""])[0])
            caminho = os.path.join(PARA_IPHONE, nome)
            if not os.path.isfile(caminho):
                return self._responder(404, {"ok": False,
                                             "erro": "nao achei"})
            tamanho = os.path.getsize(caminho)
            tipo = mimetypes.guess_type(nome)[0] or \
                "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(tamanho))
            self.send_header(
                "Content-Disposition",
                "attachment; filename*=UTF-8''" +
                urllib.parse.quote(nome))
            self.end_headers()
            try:
                with open(caminho, "rb") as f:
                    shutil.copyfileobj(f, self.wfile, 65536)
            except (BrokenPipeError, ConnectionResetError):
                return  # cortou no meio: nao confirma nada
            ponte.registrar_baixado(
                nome, nome_aparelho(
                    self.headers.get("User-Agent", "")))
            return
        if rota == "/texto":
            if not self._exigir_pareado():
                return
            return self._responder(200, {"ok": True,
                                         "texto": colar_do_pc()})
        return self._responder(404, {"ok": False, "erro": "rota"})

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        rota = url.path
        ponte = self.ponte
        if rota.startswith("/admin/"):
            if not hmac.compare_digest(
                    self.headers.get("X-Ponte-Admin", ""), ponte.admin):
                return self._responder(403, {"ok": False})
            dados = self._corpo_json()
            if rota == "/admin/novo-codigo":
                return self._responder(
                    200, {"ok": True, "codigo": ponte.novo_codigo()})
            if rota == "/admin/esquecer":
                return self._responder(200, {
                    "ok": True,
                    "esquecidos": ponte.esquecer(dados.get("id") or "")})
            if rota == "/admin/link":
                link = str(dados.get("url") or "").strip()
                if link and not re.match(r"https?://", link):
                    link = "https://" + link
                ponte.link_iphone = link
                ponte.gravar_estado()
                return self._responder(200, {"ok": True, "url": link})
            if rota == "/admin/texto":
                ponte.texto_iphone = str(
                    dados.get("texto") or "")[:MAX_TEXTO]
                ponte.gravar_estado()
                return self._responder(
                    200, {"ok": True,
                          "caracteres": len(ponte.texto_iphone)})
            if rota == "/admin/parar":
                self._responder(200, {"ok": True})
                dono = getattr(ponte, "dono", "servidor")
                ponte.parar()
                if dono == "servidor":
                    threading.Timer(0.3, lambda: os._exit(0)).start()
                return
            return self._responder(404, {"ok": False})
        if rota == "/parear":
            dados = self._corpo_json()
            token, estado = ponte.parear(
                dados.get("codigo"), self.client_address[0],
                self.headers.get("User-Agent", ""))
            if token:
                ponte.gravar_estado()
                return self._responder(303, b"", "text/html", {
                    "Location": "/",
                    "Set-Cookie": f"ponte={token}; Path=/; HttpOnly; "
                                  "SameSite=Lax; "
                                  f"Max-Age={VALIDADE_LEMBRADO}"})
            return self._responder(200, _pagina_parear(estado),
                                   "text/html")
        if rota == "/enviar":
            if not self._exigir_pareado():
                return
            try:
                recebidos, erro = _receber_multipart(self)
            except Exception as e:
                return self._responder(500, {"ok": False,
                                             "erro": str(e)})
            if recebidos is None:
                return self._responder(400, {"ok": False, "erro": erro})
            for nome, tamanho in recebidos:
                ponte.registrar_recebido(nome, tamanho)
            if recebidos:
                nomes = ", ".join(n for n, _t in recebidos[:3])
                avisar_ilha("Do iPhone", nomes)
            return self._responder(200, {
                "ok": True, "erro": erro,
                "recebidos": [{"nome": n, "tamanho": tamanho_bonito(t)}
                              for n, t in recebidos]})
        if rota == "/lembretes":
            if not self._exigir_pareado():
                return
            if not lembretes_ligado():
                return self._responder(403, {
                    "ok": False,
                    "erro": "lembretes desligados nos Ajustes "
                            "do PC"})
            dados = self._corpo_json()
            ok, descricao, erro = executar_lembrete(dados)
            if ok:
                ponte.registrar_lembrete(
                    descricao, nome_aparelho(
                        self.headers.get("User-Agent", "")))
                avisar_ilha("Do iPhone", descricao)
            return self._responder(200 if ok else 400, {
                "ok": ok, "erro": erro,
                "lembretes": lembretes_publicos(),
                "listas_lembretes": listas_lembretes()})
        if rota == "/notas":
            if not self._exigir_pareado():
                return
            if not notas_ligado():
                return self._responder(403, {
                    "ok": False,
                    "erro": "notas desligadas nos Ajustes "
                            "do PC"})
            dados = self._corpo_json()
            ok, descricao, erro, nota = executar_nota(dados)
            if ok and descricao:
                # abrir pra ler nao avisa nem registra
                ponte.registrar_nota(
                    descricao, nome_aparelho(
                        self.headers.get("User-Agent", "")))
                avisar_ilha("Do iPhone", descricao)
            return self._responder(200 if ok else 400, {
                "ok": ok, "erro": erro, "nota": nota,
                "notas": notas_publicas(),
                "pastas_notas": list(PASTAS_NOTAS)})
        if rota == "/calendario":
            if not self._exigir_pareado():
                return
            if not calendario_ligado():
                return self._responder(403, {
                    "ok": False,
                    "erro": "calendário desligado nos Ajustes "
                            "do PC"})
            dados = self._corpo_json()
            ok, descricao, erro = executar_evento(dados)
            if ok and descricao:
                ponte.registrar_evento(
                    descricao, nome_aparelho(
                        self.headers.get("User-Agent", "")))
                avisar_ilha("Do iPhone", descricao)
            return self._responder(200 if ok else 400, {
                "ok": ok, "erro": erro,
                "eventos": eventos_publicos(),
                "calendarios": calendarios_publicos()})
        if rota == "/avisos/limpar":
            if not self._exigir_pareado():
                return
            ponte.limpar_avisos()
            return self._responder(200, {"ok": True})
        if rota == "/controle":
            if not self._exigir_pareado():
                return
            if not controle_ligado():
                return self._responder(403, {
                    "ok": False,
                    "erro": "teclado e mouse desligados nos "
                            "Ajustes do PC"})
            dados = self._corpo_json()
            ok, descricao, erro = executar_controle(dados)
            if ok:
                # aviso visivel no PC, sem repetir a cada toque
                if time.time() - ponte._aviso_controle_em > 300:
                    ponte._aviso_controle_em = time.time()
                    avisar_ilha("iPhone controlando o PC",
                                "Teclado e mouse pela Ponte")
                if descricao:
                    ponte.registrar_controle(
                        descricao, nome_aparelho(
                            self.headers.get("User-Agent", "")))
            return self._responder(200 if ok else 400,
                                   {"ok": ok, "erro": erro})
        if rota in ("/texto", "/link", "/aviso"):
            if not self._exigir_pareado():
                return
            dados = self._corpo_json()
            if rota == "/texto":
                texto = str(dados.get("texto") or "")[:MAX_TEXTO]
                como = copiar_no_pc(texto)
                ponte.ultimo_texto = texto
                ponte.gravar_estado()
                avisar_ilha("Do iPhone", "Texto copiado no PC")
                return self._responder(200, {"ok": True, "como": como})
            if rota == "/link":
                link = str(dados.get("url") or "").strip()
                if not re.match(r"https?://[^\s]+$", link):
                    return self._responder(
                        400, {"ok": False, "erro": "link invalido"})
                ponte.ultimo_link_recebido = link
                ponte.gravar_estado()
                abriu = abrir_link_no_pc(link)
                return self._responder(200, {"ok": True, "abriu": abriu})
            texto = str(dados.get("texto") or "").strip()[:300]
            if not texto:
                return self._responder(400, {"ok": False})
            avisar_ilha("Aviso do iPhone", texto)
            return self._responder(200, {"ok": True})
        return self._responder(404, {"ok": False, "erro": "rota"})


_ESTILO = """
*{box-sizing:border-box}body{margin:0;background:#f2f2f7;color:#1d1d1f;
font-family:-apple-system,'SF Pro Text','Noto Sans',sans-serif;
padding:20px 16px 40px}h1{font-size:28px;margin:6px 2px 2px}
.sub{color:#6e6e73;margin:0 2px 16px;font-size:15px}
.cartao{background:#fff;border-radius:18px;padding:16px;margin:0 0 14px;
box-shadow:0 1px 4px rgba(0,0,0,.05)}h2{font-size:17px;margin:0 0 4px}
p{color:#6e6e73;font-size:14px;margin:4px 0 12px;line-height:1.45}
button,.botao{display:block;width:100%;border:0;border-radius:12px;
background:#0071e3;color:#fff;font-size:16px;font-weight:600;
padding:13px;margin:8px 0;text-align:center;text-decoration:none}
button.secundario{background:#e9e9ee;color:#1d1d1f}
input[type=text],input[type=url],textarea{width:100%;border:1px solid #d9d9e0;
border-radius:12px;padding:12px;font-size:16px;font-family:inherit;
background:#fbfbfd}textarea{min-height:84px;resize:vertical}
#progresso{display:none;height:8px;background:#e9e9ee;border-radius:4px;
overflow:hidden;margin:10px 0}#barra{height:100%;width:0;background:#34c759;
transition:width .2s}.estado{font-size:14px;color:#248a3d;min-height:20px}
.arquivo{display:flex;justify-content:space-between;align-items:center;
padding:10px 0;border-top:1px solid #eee}.arquivo:first-child{border:0}
.arquivo a{color:#0071e3;text-decoration:none;font-weight:600}
.arquivo span{color:#6e6e73;font-size:13px}
#linkpc{display:none;background:#eef6ff;border-radius:12px;padding:12px;
margin:0 0 14px}#linkpc a{color:#0071e3;font-weight:600;
word-break:break-all}input[type=file]{display:none}
#novopc{display:none;background:#e9f9ee;border-radius:12px;padding:12px;
margin:0 0 14px;color:#14532d;font-weight:600}
#textopc{display:none}#textopc textarea{background:#fbfbfd}
.codigo{font-size:34px;letter-spacing:8px;text-align:center}
#tela-pc{width:100%;border-radius:14px;display:block;
background:#000;touch-action:manipulation}
#touchpad{height:190px;border-radius:16px;background:#e9e9ee;
display:flex;align-items:center;justify-content:center;
color:#6e6e73;font-size:15px;touch-action:none;
-webkit-user-select:none;user-select:none;margin:8px 0}
.teclas{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;
margin:8px 0}.teclas button{margin:0;padding:11px 4px;
font-size:14px;background:#e9e9ee;color:#1d1d1f}
.teclas button.principal{background:#0071e3;color:#fff}
.aviso{padding:10px 0;border-top:1px solid #eee}
.aviso:first-child{border:0}
.aviso strong{display:block;font-size:15px}
.aviso span{color:#6e6e73;font-size:13px}
select,input[type=datetime-local]{width:100%;border:1px solid
#d9d9e0;border-radius:12px;padding:12px;font-size:16px;
font-family:inherit;background:#fbfbfd;margin:8px 0;color:#1d1d1f}
.lembrete{display:flex;align-items:center;gap:12px;padding:10px 0;
border-top:1px solid #eee}.lembrete:first-child{border:0}
.lembrete .circulo{width:30px;height:30px;flex:0 0 30px;padding:0;
margin:0;border-radius:50%;background:#fff;
border:2px solid #c7c7cc;color:#fff;font-size:16px;line-height:1}
.lembrete.feito .circulo{background:#ff9500;border-color:#ff9500}
.lembrete .corpo{flex:1;min-width:0}
.lembrete strong{display:block;font-size:16px;font-weight:500;
word-break:break-word}
.lembrete.feito strong{color:#8e8e93;text-decoration:line-through}
.lembrete span{color:#6e6e73;font-size:13px}
.lembrete .apagar{width:auto;margin:0;padding:8px 10px;
background:#fff;color:#d70015;font-size:14px;font-weight:600}
.nota{display:block;width:100%;text-align:left;background:#fff;
color:#1d1d1f;border-top:1px solid #eee;border-radius:0;
padding:11px 2px;margin:0;font-weight:400}
.nota:first-child{border:0}
.nota strong{display:block;font-size:16px;font-weight:600;
word-break:break-word}
.nota span{display:block;color:#6e6e73;font-size:13px;margin-top:2px;
word-break:break-word}
.nota .fixada{color:#b25e00;font-weight:600}
#nota-editor{display:none;border-top:1px solid #eee;
margin-top:10px;padding-top:12px}
#nota-editor textarea{min-height:170px}
select,input[type=date]{width:100%;border:1px solid #d9d9e0;
border-radius:12px;padding:12px;font-size:16px;
font-family:inherit;background:#fbfbfd;margin:8px 0;color:#1d1d1f}
.dia-eventos{font-size:13px;font-weight:700;color:#8e8e93;
text-transform:uppercase;letter-spacing:.4px;margin:14px 0 2px}
.dia-eventos:first-child{margin-top:0}
.evento{display:flex;align-items:center;gap:12px;padding:10px 0;
border-top:1px solid #eee}
.evento .ponto{width:12px;height:12px;flex:0 0 12px;
border-radius:50%}
.evento .corpo{flex:1;min-width:0}
.evento strong{display:block;font-size:16px;font-weight:500;
word-break:break-word}
.evento span{color:#6e6e73;font-size:13px}
.evento .apagar{width:auto;margin:0;padding:8px 10px;
background:#fff;color:#d70015;font-size:14px;font-weight:600}
"""


def _pagina_parear(estado=""):
    aviso = ""
    if estado == "errado":
        aviso = '<p class="estado" style="color:#d70015">' \
                'Código errado. Confira na tela do PC.</p>'
    elif estado == "bloqueado":
        aviso = '<p class="estado" style="color:#d70015">' \
                'Muitas tentativas. Espere um minuto.</p>'
    return f"""<!doctype html><html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport"
content="width=device-width,initial-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Ponte iPhone">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#f2f2f7">
<title>Ponte iPhone</title><style>{_ESTILO}</style></head><body>
<h1>Ponte iPhone</h1>
<p class="sub">Computador Retrô, no mesmo Wi-Fi.</p>
<div class="cartao"><h2>Digite o código do PC</h2>
<p>O código de 6 dígitos está na janela da Ponte iPhone
(ou em Ajustes, AirDrop, Ponte iPhone).</p>{aviso}
<form method="post" action="/parear">
<input class="codigo" name="codigo" inputmode="numeric"
pattern="[0-9]{{6}}" maxlength="6" autocomplete="one-time-code"
placeholder="000000">
<button type="submit">Parear</button></form>
<p>Pareando uma vez, este aparelho fica lembrado por 180 dias:
reiniciar o PC não pede o código de novo. Dá pra revogar no PC
em Ponte iPhone, Esquecer aparelhos.</p></div>
</body></html>"""


def _pagina_ponte(porta=PORTA):
    return f"""<!doctype html><html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport"
content="width=device-width,initial-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Ponte iPhone">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#f2f2f7">
<title>Ponte iPhone</title><style>{_ESTILO}</style></head><body>
<h1>Ponte iPhone</h1>
<p class="sub">Pareado com o Computador Retrô neste Wi-Fi.
Este aparelho está lembrado por 180 dias.</p>
<div class="cartao"><h2>Virar ícone no iPhone</h2>
<p>Pra o ícone não morrer quando o roteador trocar o IP do PC,
abra primeiro pelo endereço fixo, digite o código da tela do
PC uma vez lá, e só então, no Safari, toque em Compartilhar e
depois em Adicionar à Tela de Início. O ícone Ponte iPhone
abre já pareado, sem QR e sem código, enquanto o PC estiver
no mesmo Wi-Fi. Se o endereço fixo não abrir na sua rede,
volte e adicione o ícone desta página mesmo. Sendo sincero:
é um atalho da página local, não um aplicativo da App
Store.</p>
<a class="botao" href="http://{NOME_LOCAL}:{porta}/">
Abrir pelo endereço fixo {NOME_LOCAL}</a></div>
<div id="novopc"></div>
<div id="linkpc"><strong>Link que veio do PC</strong><br>
<a id="linkpc-a" href="#"></a></div>
<div class="cartao" id="textopc"><h2>Texto que veio do PC</h2>
<p>Toque e segure pra copiar, ou use o botão.</p>
<textarea id="textopc-campo" readonly></textarea>
<button onclick="copiarTextoPc()">Copiar</button>
<div class="estado" id="estado-textopc"></div></div>

<div class="cartao"><h2>Avisos do PC</h2>
<p>Timer ou alarme que termina, aviso do guardião de memória,
atualização e AirDrop concluído aparecem aqui sozinhos. Só com
o interruptor “Avisos do PC no iPhone” ligado nos Ajustes do PC
(AirDrop e iPhone). Sendo sincero: com esta página fechada o
Safari não entrega aviso de endereço local — o aviso espera
aqui e aparece ao abrir a página ou o ícone.</p>
<div id="avisos-desligado"><p><strong>Desligado no PC.</strong>
Ligue nos Ajustes do Computador Retrô e os avisos aparecem
sozinhos aqui, sem atualizar a página.</p></div>
<div id="avisos-ligado" style="display:none">
<div id="lista-avisos"><p>Nenhum aviso ainda.</p></div>
<button class="secundario" onclick="limparAvisos()">
Limpar avisos</button>
<div class="estado" id="estado-avisos"></div></div></div>

<div class="cartao"><h2>Notas do PC</h2>
<p>As notas de verdade do Computador Retrô, as mesmas do app
Notas: toque numa nota pra ler e editar, crie nova aqui e ela
cai no PC na hora (e o que você criar no PC aparece aqui
sozinho). Apagar manda pra Apagadas Recentemente por 30 dias,
igual ao app. Só com o interruptor “Notas do PC no iPhone”
ligado nos Ajustes do PC (AirDrop e iPhone).</p>
<div id="notas-desligado"><p><strong>Desligado no PC.</strong>
Ligue nos Ajustes do Computador Retrô e as notas aparecem
sozinhas aqui, sem atualizar a página.</p></div>
<div id="notas-ligado" style="display:none">
<div id="lista-notas"><p>Carregando...</p></div>
<div id="nota-editor">
<textarea id="nota-texto"></textarea>
<select id="nota-pasta"></select>
<button onclick="salvarNota()">Salvar no PC</button>
<button class="secundario" id="nota-fixar"
onclick="fixarNota()">Fixar</button>
<button class="secundario" onclick="apagarNota()">
Apagar nota</button>
<button class="secundario" onclick="fecharNota()">
Fechar</button>
<p>Se editar o texto aqui, a formatação de negrito/itálico
feita no PC sai (as posições não valem pro texto novo); o
texto fica inteiro. Se a nota mudar no PC enquanto você
edita, salvar avisa em vez de passar por cima.</p>
</div>
<textarea id="nota-nova"
placeholder="Nova nota (a primeira linha vira o título)"></textarea>
<select id="nota-nova-pasta"></select>
<button onclick="adicionarNota()">Adicionar no PC</button>
<div class="estado" id="estado-notas"></div></div></div>

<div class="cartao"><h2>Calendário do PC</h2>
<p>Os próximos eventos de verdade do Computador Retrô, os mesmos
do app Calendário (próximos 60 dias; calendário escondido no PC
não vem pra cá): crie um evento aqui e ele cai no PC na hora, e o
que você criar no PC aparece aqui sozinho. Só com o interruptor
“Calendário do PC no iPhone” ligado nos Ajustes do PC (AirDrop e
iPhone).</p>
<div id="calendario-desligado"><p><strong>Desligado no PC.</strong>
Ligue nos Ajustes do Computador Retrô e os eventos aparecem
sozinhos aqui, sem atualizar a página.</p></div>
<div id="calendario-ligado" style="display:none">
<div id="lista-eventos"><p>Carregando...</p></div>
<input id="evento-novo" type="text"
placeholder="Novo evento">
<input id="evento-data" type="date">
<select id="evento-calendario"></select>
<button onclick="adicionarEvento()">Adicionar no PC</button>
<div class="estado" id="estado-calendario"></div></div></div>

<div class="cartao"><h2>Lembretes do PC</h2>
<p>Os lembretes de verdade do Computador Retrô, os mesmos do app
Lembretes: toque no círculo pra concluir ou reabrir, adicione
novo aqui e ele cai no PC na hora (e o que você criar no PC
aparece aqui sozinho). Só com o interruptor “Lembretes do PC no
iPhone” ligado nos Ajustes do PC (AirDrop e iPhone).</p>
<div id="lembretes-desligado"><p><strong>Desligado no PC.</strong>
Ligue nos Ajustes do Computador Retrô e os lembretes aparecem
sozinhos aqui, sem atualizar a página.</p></div>
<div id="lembretes-ligado" style="display:none">
<div id="lista-lembretes"><p>Carregando...</p></div>
<input id="lembrete-novo" type="text"
placeholder="Novo lembrete">
<select id="lembrete-lista"></select>
<input id="lembrete-data" type="datetime-local">
<button onclick="adicionarLembrete()">Adicionar no PC</button>
<div class="estado" id="estado-lembretes"></div></div></div>

<div class="cartao"><h2>Tela do PC</h2>
<p>Veja a tela do Computador Retrô aqui no iPhone, atualizando
a cada 2 segundos. Só com o interruptor “Ver a tela do PC no
iPhone” ligado nos Ajustes do PC (AirDrop e iPhone); o PC avisa
na Ilha quando a tela começa a ser vista. Com o teclado e mouse
também ligados, tocar na foto clica naquele ponto do PC.</p>
<div id="tela-desligada"><p><strong>Desligado no PC.</strong>
Ligue nos Ajustes do Computador Retrô e a tela aparece sozinha
aqui, sem atualizar a página.</p></div>
<div id="tela-ligada" style="display:none">
<img id="tela-pc" alt="Tela do PC">
<button class="secundario" id="tela-pausar"
onclick="pausarTela()">Pausar</button>
<div class="estado" id="estado-tela"></div></div></div>

<div class="cartao"><h2>Teclado e mouse do PC</h2>
<p>Este iPhone vira o teclado e o mouse do Computador Retrô —
bom pro PC sem teclado. Só funciona com o interruptor
“Teclado e mouse do iPhone” ligado nos Ajustes do PC
(AirDrop e iPhone); o que você digitar não fica gravado.</p>
<div id="controle-desligado"><p><strong>Desligado no PC.</strong>
Ligue nos Ajustes do Computador Retrô e esta parte aparece
sozinha aqui, sem atualizar a página.</p></div>
<div id="controle-ligado" style="display:none">
<div id="touchpad">Arraste pra mover o mouse · toque pra clicar</div>
<div class="teclas">
<button onclick="clicar(1)">Clicar</button>
<button onclick="clicar(1,2)">Duplo clique</button>
<button onclick="clicar(3)">Botão direito</button>
<button onclick="rolar(-3)">Rolar pra cima</button>
<button onclick="rolar(3)">Rolar pra baixo</button>
<button onclick="tecla('esc')">Esc</button>
<button onclick="tecla('tab')">Tab</button>
<button onclick="tecla('apagar')">Apagar</button>
</div>
<textarea id="digitar" placeholder="Escreva aqui e mande digitar no PC"></textarea>
<button onclick="digitar()">Digitar no PC</button>
<div class="teclas">
<button class="principal" onclick="tecla('enter')">Enter</button>
<button onclick="tecla('esquerda')">Esquerda</button>
<button onclick="tecla('cima')">Cima</button>
<button onclick="tecla('direita')">Direita</button>
<button onclick="tecla('baixo')">Baixo</button>
<button onclick="tecla('copiar')">Copiar</button>
<button onclick="tecla('colar')">Colar</button>
<button onclick="tecla('desfazer')">Desfazer</button>
<button onclick="tecla('tudo')">Selecionar tudo</button>
<button onclick="tecla('salvar')">Salvar</button>
<button onclick="tecla('inicio')">Início</button>
<button onclick="tecla('fim')">Fim</button>
</div></div>
<div class="estado" id="estado-controle"></div></div>

<div class="cartao"><h2>Enviar pro PC</h2>
<p>Fotos, vídeos e arquivos caem em Downloads/iPhone no PC.</p>
<label class="botao" for="fotos">Enviar fotos e vídeos</label>
<input id="fotos" type="file" accept="image/*,video/*" multiple>
<label class="botao secundario" for="arquivos">Enviar arquivos</label>
<input id="arquivos" type="file" multiple>
<div id="progresso"><div id="barra"></div></div>
<div class="estado" id="estado-envio"></div></div>

<div class="cartao"><h2>Baixar do PC</h2>
<p>Arquivos que o PC deixou em Downloads/Para o iPhone.
O que o PC mandar aparece aqui sozinho, sem atualizar a
página; quando você baixar, o PC fica sabendo.</p>
<div id="lista">Carregando...</div>
<button class="secundario" onclick="listar()">Atualizar lista</button></div>

<div class="cartao"><h2>Área de transferência</h2>
<p>Mande um texto pra colar no PC, ou pegue o que está copiado lá.</p>
<textarea id="texto" placeholder="Texto pra mandar pro PC"></textarea>
<button onclick="mandarTexto()">Copiar no PC</button>
<button class="secundario" onclick="pegarTexto()">Pegar texto do PC</button>
<div class="estado" id="estado-texto"></div></div>

<div class="cartao"><h2>Abrir link no PC</h2>
<input id="link" type="url" inputmode="url"
placeholder="https://exemplo.com">
<button onclick="mandarLink()">Abrir no PC</button>
<div class="estado" id="estado-link"></div></div>

<div class="cartao"><h2>Aviso na Ilha Dinâmica</h2>
<input id="aviso" type="text" placeholder="Ex.: cheguei">
<button onclick="mandarAviso()">Mandar aviso</button>
<div class="estado" id="estado-aviso"></div></div>

<script>
const $=id=>document.getElementById(id);
async function post(rota,dados){{
  const r=await fetch(rota,{{method:'POST',
    headers:{{'Content-Type':'application/json'}},
    body:JSON.stringify(dados)}});
  return r.json();
}}
function enviar(entrada){{
  const arquivos=entrada.files; if(!arquivos.length)return;
  const form=new FormData();
  for(const a of arquivos)form.append('arquivo',a);
  const xhr=new XMLHttpRequest();
  xhr.open('POST','/enviar');
  $('progresso').style.display='block';
  xhr.upload.onprogress=e=>{{if(e.lengthComputable)
    $('barra').style.width=(100*e.loaded/e.total)+'%';}};
  xhr.onload=()=>{{
    $('progresso').style.display='none';$('barra').style.width='0';
    try{{const r=JSON.parse(xhr.responseText);
      $('estado-envio').textContent=r.ok?
        'Chegou no PC: '+r.recebidos.map(a=>a.nome).join(', '):
        'Não foi: '+(r.erro||xhr.status);
    }}catch(e){{$('estado-envio').textContent='Não foi.';}}
    entrada.value='';
  }};
  xhr.onerror=()=>{{$('estado-envio').textContent=
    'Sem contato com o PC. Mesmo Wi-Fi?';}};
  $('estado-envio').textContent='Enviando...';
  xhr.send(form);
}}
$('fotos').onchange=e=>enviar(e.target);
$('arquivos').onchange=e=>enviar(e.target);
async function listar(){{
  const r=await (await fetch('/arquivos')).json();
  $('lista').innerHTML=r.arquivos.length?r.arquivos.map(a=>
    '<div class="arquivo"><a href="/baixar?nome='+
    encodeURIComponent(a.nome)+'">'+a.nome.replace(/</g,'&lt;')+
    '</a><span>'+a.tamanho+'</span></div>').join('')
    :'<p>Nada por aqui ainda.</p>';
}}
async function mandarTexto(){{
  const r=await post('/texto',{{texto:$('texto').value}});
  $('estado-texto').textContent=r.ok?'Copiado no PC.':'Não foi.';
}}
async function pegarTexto(){{
  const r=await (await fetch('/texto')).json();
  $('texto').value=r.texto||'';
  $('estado-texto').textContent=r.texto?
    'Texto do PC aqui em cima. Toque e segure pra copiar.':
    'Nada copiado no PC.';
}}
async function mandarLink(){{
  const r=await post('/link',{{url:$('link').value}});
  $('estado-link').textContent=r.ok?'Abriu no PC.':'Link inválido.';
}}
async function mandarAviso(){{
  const r=await post('/aviso',{{texto:$('aviso').value}});
  $('estado-aviso').textContent=r.ok?'Aviso na Ilha.':'Escreva algo.';
  if(r.ok)$('aviso').value='';
}}
async function controle(dados){{
  const r=await post('/controle',dados);
  $('estado-controle').textContent=r.ok?'Feito no PC.':
    'Não foi: '+(r.erro||'sem contato');
  return r;
}}
function clicar(botao,vezes){{controle({{acao:'clicar',botao:botao,
  vezes:vezes||1}});}}
function rolar(dy){{controle({{acao:'rolar',dy:dy}});}}
function tecla(t){{controle({{acao:'tecla',tecla:t}});}}
async function digitar(){{
  const campo=$('digitar'); if(!campo.value)return;
  const r=await controle({{acao:'digitar',texto:campo.value}});
  if(r.ok)campo.value='';
}}
(function(){{
  const pad=$('touchpad'); let ultimo=null,inicio=0,mexeu=0;
  let acumX=0,acumY=0,enviando=false;
  function mandar(){{
    if(enviando||(!acumX&&!acumY))return;
    enviando=true;
    const dx=Math.round(acumX),dy=Math.round(acumY);
    acumX-=dx;acumY-=dy;
    post('/controle',{{acao:'mover',dx:dx,dy:dy}})
      .catch(()=>{{}}).finally(()=>{{enviando=false;mandar();}});
  }}
  pad.addEventListener('touchstart',e=>{{
    const t=e.touches[0];ultimo={{x:t.clientX,y:t.clientY}};
    inicio=Date.now();mexeu=0;e.preventDefault();}},{{passive:false}});
  pad.addEventListener('touchmove',e=>{{
    const t=e.touches[0]; if(!ultimo)return;
    const dx=(t.clientX-ultimo.x)*2.2,dy=(t.clientY-ultimo.y)*2.2;
    mexeu+=Math.abs(dx)+Math.abs(dy);
    acumX+=dx;acumY+=dy;ultimo={{x:t.clientX,y:t.clientY}};
    mandar();e.preventDefault();}},{{passive:false}});
  pad.addEventListener('touchend',e=>{{
    if(Date.now()-inicio<300&&mexeu<12)clicar(1);
    ultimo=null;e.preventDefault();}},{{passive:false}});
}})();
let telaLigada=false, telaPausada=false, telaTimer=null;
async function atualizarTela(){{
  if(!telaLigada||telaPausada||document.hidden)return;
  try{{
    const r=await fetch('/tela.jpg?t='+Date.now());
    if(!r.ok){{$('estado-tela').textContent=
      'Não foi: a tela está desligada no PC?';return;}}
    const blob=await r.blob();
    const img=$('tela-pc');
    if(img.dataset.url)URL.revokeObjectURL(img.dataset.url);
    img.dataset.url=URL.createObjectURL(blob);
    img.src=img.dataset.url;
    $('estado-tela').textContent=
      'Ao vivo do PC — toque na foto pra clicar lá.';
  }}catch(e){{$('estado-tela').textContent=
    'Sem contato com o PC. Mesmo Wi-Fi?';}}
}}
function pausarTela(){{
  telaPausada=!telaPausada;
  $('tela-pausar').textContent=telaPausada?'Continuar':'Pausar';
  if(!telaPausada)atualizarTela();
}}
$('tela-pc').addEventListener('click',e=>{{
  const r=e.target.getBoundingClientRect();
  const x=(e.clientX-r.left)/r.width;
  const y=(e.clientY-r.top)/r.height;
  controle({{acao:'tocar',x:x,y:y}}).then(()=>atualizarTela());
}});
let assinatura=null, textoVisto=null, avisoVisto=null;
async function limparAvisos(){{
  await post('/avisos/limpar',{{}});
  $('estado-avisos').textContent='Avisos limpos.';
  vigiar();
}}
function mostrarAvisos(r){{
  const ligado=!!r.avisos_ligado;
  $('avisos-ligado').style.display=ligado?'block':'none';
  $('avisos-desligado').style.display=ligado?'none':'block';
  if(!ligado){{avisoVisto=null;return;}}
  const avisos=r.avisos||[];
  const lista=$('lista-avisos');
  lista.textContent='';
  if(!avisos.length){{
    const p=document.createElement('p');
    p.textContent='Nenhum aviso ainda.';
    lista.appendChild(p);
  }}
  avisos.forEach(a=>{{
    const d=document.createElement('div');
    d.className='aviso';
    const t=document.createElement('strong');
    t.textContent=a.titulo;
    const s=document.createElement('span');
    s.textContent=(a.texto?a.texto+' · ':'')+a.quando;
    d.appendChild(t);d.appendChild(s);
    lista.appendChild(d);
  }});
  const ultimo=avisos.length?avisos[0].ts:0;
  if(avisoVisto!==null&&ultimo>avisoVisto){{
    $('novopc').style.display='block';
    $('novopc').textContent='Aviso do PC: '+avisos[0].titulo+
      (avisos[0].texto?' — '+avisos[0].texto:'');
    document.title='(1) Ponte iPhone';
  }}
  avisoVisto=ultimo;
}}
let lembreteVisto=null;
function mostrarLembretes(r){{
  const ligado=!!r.lembretes_ligado;
  $('lembretes-ligado').style.display=ligado?'block':'none';
  $('lembretes-desligado').style.display=ligado?'none':'block';
  if(!ligado){{lembreteVisto=null;return;}}
  const sel=$('lembrete-lista');
  const listas=r.listas_lembretes||[];
  if(sel.dataset.listas!==listas.join('|')){{
    const atual=sel.value;
    sel.textContent='';
    listas.forEach(nome=>{{
      const o=document.createElement('option');
      o.value=nome;o.textContent=nome;sel.appendChild(o);
    }});
    if(listas.includes(atual))sel.value=atual;
    sel.dataset.listas=listas.join('|');
  }}
  const lembretes=r.lembretes||[];
  const assinatura=JSON.stringify(lembretes);
  if(assinatura===lembreteVisto)return;
  lembreteVisto=assinatura;
  const lista=$('lista-lembretes');
  lista.textContent='';
  if(!lembretes.length){{
    const p=document.createElement('p');
    p.textContent='Nenhum lembrete no PC ainda.';
    lista.appendChild(p);
  }}
  lembretes.forEach(l=>{{
    const d=document.createElement('div');
    d.className='lembrete'+(l.feito?' feito':'');
    const circulo=document.createElement('button');
    circulo.className='circulo';
    circulo.textContent=l.feito?'\u2713':'';
    circulo.setAttribute('aria-label',
      l.feito?'Reabrir lembrete':'Concluir lembrete');
    circulo.onclick=()=>mexerLembrete(
      {{acao:'alternar',chave:l.chave}});
    const corpo=document.createElement('div');
    corpo.className='corpo';
    const t=document.createElement('strong');
    t.textContent=(l.prioridade?'!'.repeat(l.prioridade)+' ':'')
      +l.texto;
    const s=document.createElement('span');
    s.textContent=l.lista+(l.quando?' \u00b7 '+l.quando:'')
      +(l.sinalizado?' \u00b7 sinalizado':'');
    corpo.appendChild(t);corpo.appendChild(s);
    const apagar=document.createElement('button');
    apagar.className='apagar';
    apagar.textContent='Apagar';
    apagar.onclick=()=>{{
      if(confirm('Apagar este lembrete do PC?'))
        mexerLembrete({{acao:'apagar',chave:l.chave}});
    }};
    d.appendChild(circulo);d.appendChild(corpo);
    d.appendChild(apagar);
    lista.appendChild(d);
  }});
}}
async function mexerLembrete(dados){{
  const r=await post('/lembretes',dados);
  $('estado-lembretes').textContent=r.ok?'Feito no PC.':
    'Não foi: '+(r.erro||'sem contato');
  if(r.ok)mostrarLembretes({{lembretes_ligado:true,
    lembretes:r.lembretes,listas_lembretes:r.listas_lembretes}});
  return r;
}}
async function adicionarLembrete(){{
  const campo=$('lembrete-novo');
  if(!campo.value.trim()){{
    $('estado-lembretes').textContent='Escreva o lembrete.';
    return;
  }}
  const r=await mexerLembrete({{acao:'adicionar',
    texto:campo.value,lista:$('lembrete-lista').value,
    data:$('lembrete-data').value}});
  if(r.ok){{campo.value='';$('lembrete-data').value='';}}
}}
let notaVisto=null, notaAberta=null;
function encherPastasNota(sel,pastas){{
  if(sel.dataset.pastas===pastas.join('|'))return;
  const atual=sel.value;
  sel.textContent='';
  pastas.forEach(nome=>{{
    const o=document.createElement('option');
    o.value=nome;o.textContent=nome;sel.appendChild(o);
  }});
  if(pastas.includes(atual))sel.value=atual;
  sel.dataset.pastas=pastas.join('|');
}}
function mostrarNotas(r){{
  const ligado=!!r.notas_ligado;
  $('notas-ligado').style.display=ligado?'block':'none';
  $('notas-desligado').style.display=ligado?'none':'block';
  if(!ligado){{notaVisto=null;return;}}
  const pastas=r.pastas_notas||[];
  encherPastasNota($('nota-pasta'),pastas);
  encherPastasNota($('nota-nova-pasta'),pastas);
  const notas=r.notas||[];
  const assinatura=JSON.stringify(notas);
  if(assinatura===notaVisto)return;
  notaVisto=assinatura;
  const lista=$('lista-notas');
  lista.textContent='';
  if(!notas.length){{
    const p=document.createElement('p');
    p.textContent='Nenhuma nota no PC ainda.';
    lista.appendChild(p);
  }}
  notas.forEach(n=>{{
    const b=document.createElement('button');
    b.className='nota';
    const t=document.createElement('strong');
    t.textContent=n.titulo;
    const s=document.createElement('span');
    s.textContent=(n.fixada?'Fixada · ':'')+n.pasta
      +(n.quando?' · '+n.quando:'')
      +(n.previa?' — '+n.previa:'');
    if(n.fixada)s.className='fixada';
    b.appendChild(t);b.appendChild(s);
    b.onclick=()=>abrirNota(n.chave);
    lista.appendChild(b);
  }});
}}
async function mexerNota(dados){{
  const r=await post('/notas',dados);
  $('estado-notas').textContent=r.ok?'Feito no PC.':
    'Não foi: '+(r.erro||'sem contato');
  if(r.ok)mostrarNotas({{notas_ligado:true,notas:r.notas,
    pastas_notas:r.pastas_notas}});
  return r;
}}
async function abrirNota(chave){{
  const r=await post('/notas',{{acao:'abrir',chave:chave}});
  if(!r.ok||!r.nota){{
    $('estado-notas').textContent=
      'Não foi: '+(r.erro||'sem contato');
    vigiar();
    return;
  }}
  notaAberta=r.nota;
  $('nota-texto').value=r.nota.texto;
  $('nota-pasta').value=r.nota.pasta;
  $('nota-fixar').textContent=
    r.nota.fixada?'Desafixar':'Fixar';
  $('nota-editor').style.display='block';
  $('estado-notas').textContent='Editando: '+r.nota.titulo;
  $('nota-editor').scrollIntoView({{behavior:'smooth'}});
}}
function fecharNota(){{
  notaAberta=null;
  $('nota-editor').style.display='none';
}}
async function salvarNota(){{
  if(!notaAberta)return;
  if(!$('nota-texto').value.trim()){{
    $('estado-notas').textContent='A nota ficou vazia.';
    return;
  }}
  const r=await mexerNota({{acao:'editar',
    chave:notaAberta.chave,texto:$('nota-texto').value,
    pasta:$('nota-pasta').value}});
  if(r.ok&&r.nota)notaAberta=r.nota;
}}
async function fixarNota(){{
  if(!notaAberta)return;
  const r=await mexerNota({{acao:'fixar',
    chave:notaAberta.chave}});
  if(r.ok&&r.nota){{
    notaAberta=r.nota;
    $('nota-fixar').textContent=
      r.nota.fixada?'Desafixar':'Fixar';
  }}
}}
async function apagarNota(){{
  if(!notaAberta)return;
  if(!confirm('Apagar esta nota do PC? Ela vai pra '
      +'Apagadas Recentemente por 30 dias.'))return;
  const r=await mexerNota({{acao:'apagar',
    chave:notaAberta.chave}});
  if(r.ok)fecharNota();
}}
async function adicionarNota(){{
  const campo=$('nota-nova');
  if(!campo.value.trim()){{
    $('estado-notas').textContent='Escreva a nota.';
    return;
  }}
  const r=await mexerNota({{acao:'adicionar',
    texto:campo.value,pasta:$('nota-nova-pasta').value}});
  if(r.ok)campo.value='';
}}
let eventoVisto=null;
function mostrarCalendario(r){{
  const ligado=!!r.calendario_ligado;
  $('calendario-ligado').style.display=ligado?'block':'none';
  $('calendario-desligado').style.display=ligado?'none':'block';
  if(!ligado){{eventoVisto=null;return;}}
  const sel=$('evento-calendario');
  const cals=r.calendarios||[];
  const assinaturaCals=cals.map(c=>c.nome).join('|');
  if(sel.dataset.cals!==assinaturaCals){{
    const atual=sel.value;
    sel.textContent='';
    cals.forEach(c=>{{
      const o=document.createElement('option');
      o.value=c.nome;o.textContent=c.nome;sel.appendChild(o);
    }});
    if(cals.some(c=>c.nome===atual))sel.value=atual;
    sel.dataset.cals=assinaturaCals;
  }}
  const eventos=r.eventos||[];
  const assinatura=JSON.stringify(eventos);
  if(assinatura===eventoVisto)return;
  eventoVisto=assinatura;
  const lista=$('lista-eventos');
  lista.textContent='';
  if(!eventos.length){{
    const p=document.createElement('p');
    p.textContent='Nenhum evento nos próximos 60 dias.';
    lista.appendChild(p);
  }}
  let diaAtual=null;
  eventos.forEach(ev=>{{
    if(ev.data!==diaAtual){{
      diaAtual=ev.data;
      const h=document.createElement('div');
      h.className='dia-eventos';
      h.textContent=ev.dia;
      lista.appendChild(h);
    }}
    const d=document.createElement('div');
    d.className='evento';
    const ponto=document.createElement('span');
    ponto.className='ponto';
    ponto.style.background=ev.cor;
    const corpo=document.createElement('div');
    corpo.className='corpo';
    const t=document.createElement('strong');
    t.textContent=ev.titulo;
    const s=document.createElement('span');
    s.textContent=ev.calendario;
    corpo.appendChild(t);corpo.appendChild(s);
    const apagar=document.createElement('button');
    apagar.className='apagar';
    apagar.textContent='Apagar';
    apagar.onclick=()=>{{
      if(confirm('Apagar este evento do PC?'))
        mexerEvento({{acao:'apagar',chave:ev.chave}});
    }};
    d.appendChild(ponto);d.appendChild(corpo);
    d.appendChild(apagar);
    lista.appendChild(d);
  }});
}}
async function mexerEvento(dados){{
  const r=await post('/calendario',dados);
  $('estado-calendario').textContent=r.ok?'Feito no PC.':
    'Não foi: '+(r.erro||'sem contato');
  if(r.ok)mostrarCalendario({{calendario_ligado:true,
    eventos:r.eventos,calendarios:r.calendarios}});
  return r;
}}
async function adicionarEvento(){{
  const campo=$('evento-novo');
  if(!campo.value.trim()){{
    $('estado-calendario').textContent='Escreva o evento.';
    return;
  }}
  if(!$('evento-data').value){{
    $('estado-calendario').textContent=
      'Escolha a data do evento.';
    return;
  }}
  const r=await mexerEvento({{acao:'adicionar',
    titulo:campo.value,data:$('evento-data').value,
    calendario:$('evento-calendario').value}});
  if(r.ok){{campo.value='';$('evento-data').value='';}}
}}
async function copiarTextoPc(){{
  const campo=$('textopc-campo'); campo.select();
  campo.setSelectionRange(0,campo.value.length);
  let foi=false;
  try{{await navigator.clipboard.writeText(campo.value);foi=true;}}
  catch(e){{try{{foi=document.execCommand('copy');}}catch(e2){{}}}}
  $('estado-textopc').textContent=foi?'Copiado.':
    'Selecionado: toque e segure, depois Copiar.';
}}
async function vigiar(){{
  try{{const r=await (await fetch('/api/estado')).json();
    if(r.link_iphone){{$('linkpc').style.display='block';
      $('linkpc-a').href=r.link_iphone;
      $('linkpc-a').textContent=r.link_iphone;}}
    if(r.texto_iphone&&r.texto_iphone!==textoVisto){{
      textoVisto=r.texto_iphone;
      $('textopc').style.display='block';
      $('textopc-campo').value=r.texto_iphone;
      $('novopc').style.display='block';
      $('novopc').textContent='Chegou um texto do PC.';
    }}
    mostrarAvisos(r);
    mostrarNotas(r);
    mostrarCalendario(r);
    mostrarLembretes(r);
    telaLigada=!!r.tela;
    $('tela-ligada').style.display=telaLigada?'block':'none';
    $('tela-desligada').style.display=telaLigada?'none':'block';
    if(telaLigada&&!telaTimer){{
      atualizarTela();
      telaTimer=setInterval(atualizarTela,2000);
    }}
    $('controle-ligado').style.display=r.controle?'block':'none';
    $('controle-desligado').style.display=r.controle?'none':'block';
    const arqs=r.arquivos||[];
    const nova=arqs.map(a=>a.nome+':'+a.bytes+':'+a.modificado)
      .join('|');
    if(assinatura!==null&&nova!==assinatura){{
      const antes=new Set(assinatura.split('|')
        .map(x=>x.split(':')[0]));
      const novos=arqs.filter(a=>!antes.has(a.nome));
      if(novos.length){{
        $('novopc').style.display='block';
        $('novopc').textContent='Chegou do PC: '+
          novos.map(a=>a.nome).join(', ')+
          ' — toque pra baixar aqui embaixo.';
        document.title='('+(novos.length)+') Ponte iPhone';
      }}
      listar();
    }}
    assinatura=nova;
  }}catch(e){{}}
}}
listar();vigiar();setInterval(vigiar,4000);
</script></body></html>"""


def _salvar_config(chave, valor):
    cfg = config()
    cfg[chave] = valor
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    with open(CONF, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)


def janela():
    import tkinter as tk
    from macbook import (abrir_arquivo, salvar_arquivo)
    sys.path.insert(0, AQUI)
    import qr as qr_mod
    from liquid import BotaoPilula, CartaoVidro, SwitchVidro, _rr

    BG, CARD, TXT, SUB = "#f2f2f7", "#ffffff", "#1d1d1f", "#6e6e73"
    r = tk.Tk()
    r.title("Ponte iPhone")
    _alt = max(760, min(1080, r.winfo_screenheight() - 70))
    _x = max(0, (r.winfo_screenwidth() - 920) // 2)
    _y = max(44, (r.winfo_screenheight() - _alt) // 2)
    r.geometry(f"920x{_alt}+{_x}+{_y}")
    r.configure(bg=BG, cursor="arrow")
    for _classe in ("Label", "Frame", "Canvas"):
        r.option_add(f"*{_classe}.cursor", "arrow")
    r.bind("<Escape>", lambda _e: r.destroy())
    r.minsize(760, 560)
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(r, w=920, h=_alt)
    except Exception:
        pass

    estado_local = {"ponte": None, "url_desenhada": ""}

    def ligar():
        if servico_vivo():
            return
        ponte = Ponte()
        ponte.dono = "janela"
        ponte.iniciar()
        estado_local["ponte"] = ponte
        _salvar_config("ponte_iphone", True)

    def desligar():
        estado = servico_vivo()
        if estado:
            try:
                chamar_admin(estado, "/admin/parar")
            except Exception:
                pass
        estado_local["ponte"] = None
        _salvar_config("ponte_iphone", False)

    topo = tk.Frame(r, bg=BG)
    topo.pack(fill="x", padx=(105, 28), pady=(12, 0))
    try:
        from macbook import semaforo as _sem, alternar_zoom
        # semaforo no canto da JANELA (no zoom a coluna centra,
        # mas ele fica no canto, igual MacBook)
        _sem(r, BG, ao_fechar=r.destroy, ao_minimizar=r.iconify,
             ao_maximizar=lambda: alternar_zoom(r)).place(x=28, y=27)
    except Exception:
        pass
    icone = tk.Canvas(topo, width=52, height=52, bg=BG,
                      highlightthickness=0, cursor="arrow")
    icone.pack(side="left", padx=(0, 12))
    _rr(icone, 2, 2, 50, 50, 14, fill="#ffffff", outline="#e4e4ee")
    _rr(icone, 15, 7, 33, 45, 7, fill="#e8f3ff", outline="#0a84ff",
        width=2)
    icone.create_line(21, 40, 27, 40, fill="#0a84ff", width=2)
    for _raio in (6, 11):
        icone.create_arc(36 - _raio, 14 - _raio, 36 + _raio,
                         14 + _raio, start=-55, extent=110,
                         style="arc", outline="#34c759", width=2)
    tk.Label(topo, text="Ponte iPhone", font=("Noto Sans", 26, "bold"),
             bg=BG, fg=TXT).pack(side="left")
    subtitulo = tk.Label(r, text="Aponte a câmera do iPhone pro QR: abre no Safari, "
                     "sem instalar aplicativo. Mesmo Wi-Fi, com código "
                     "de pareamento.",
             font=("Noto Sans", 12), bg=BG, fg=SUB, wraplength=840,
             justify="left")
    subtitulo.pack(anchor="w", padx=28, pady=(4, 0))

    rodape = tk.Frame(r, bg=BG)
    rodape.pack(side="bottom", fill="x", padx=28, pady=(4, 12))
    corpo = tk.Frame(r, bg=BG)
    corpo.pack(fill="both", expand=True, padx=28, pady=(10, 4))


    # ---- esquerda: QR + codigo ----
    c1 = CartaoVidro(corpo, BG, fundo=CARD, borda="#e4e4ee",
                     preencher=True)
    c1.configure(width=340)
    c1.pack(side="left", fill="y", padx=(0, 14))
    caixa = tk.Frame(c1.corpo, bg=CARD)
    caixa.pack(expand=True, padx=14, pady=14)
    tela_qr = tk.Canvas(caixa, width=264, height=264, bg=CARD,
                        highlightthickness=0)
    tela_qr.pack()
    rotulo_codigo = tk.Label(caixa, text="--- ---",
                             font=("Noto Sans", 30, "bold"),
                             bg=CARD, fg=TXT)
    rotulo_codigo.pack(pady=(8, 0))
    rotulo_endereco = tk.Label(caixa, text="", font=("Noto Sans", 11),
                               bg=CARD, fg=SUB)
    rotulo_endereco.pack()
    rotulo_local = tk.Label(caixa, text="", font=("Noto Sans", 11),
                            bg=CARD, fg=SUB, wraplength=292,
                            justify="center")
    rotulo_local.pack()
    pilula = tk.Canvas(caixa, width=300, height=26, bg=CARD,
                       highlightthickness=0)
    pilula.pack(pady=(8, 2))
    tk.Label(caixa, text="1  Aponte a câmera do iPhone pro QR\n"
                         "2  Toque no aviso e abra no Safari\n"
                         "3  Digite o código de 6 números",
             font=("Noto Sans", 11), bg=CARD, fg=SUB,
             justify="left", anchor="w").pack(anchor="w",
                                              padx=6, pady=(14, 0))

    def desenhar_qr(url):
        tela_qr.delete("all")
        if not url:
            tela_qr.create_text(132, 132, text="Ponte desligada",
                                font=("Noto Sans", 13), fill=SUB)
            return
        matriz = qr_mod.gerar(url)
        n = len(matriz)
        escala = 264 // (n + 8)
        lado = escala * (n + 8)
        ini = (264 - lado) // 2 + escala * 4
        _rr(tela_qr, (264 - lado) // 2, (264 - lado) // 2,
            (264 + lado) // 2, (264 + lado) // 2, 18,
            fill="#ffffff", outline="#e4e4ee")
        for y in range(n):
            x = 0
            while x < n:
                if matriz[y][x]:
                    x2 = x
                    while x2 + 1 < n and matriz[y][x2 + 1]:
                        x2 += 1
                    tela_qr.create_rectangle(
                        ini + x * escala, ini + y * escala,
                        ini + (x2 + 1) * escala, ini + (y + 1) * escala,
                        fill="#000000", outline="")
                    x = x2 + 1
                else:
                    x += 1

    def desenhar_pilula(texto, ligado):
        pilula.delete("all")
        from tkinter import font as _fonte
        larg = min(296, _fonte.Font(
            family="Noto Sans", size=10).measure(texto) + 34)
        x1 = (300 - larg) // 2
        _rr(pilula, x1, 2, x1 + larg, 24, 11, fill="#f2f2f7",
            outline="#e4e4ee")
        pilula.create_oval(x1 + 10, 9, x1 + 18, 17,
                           fill="#34c759" if ligado else "#8e8e93",
                           outline="")
        pilula.create_text(x1 + 24, 13, anchor="w", text=texto,
                           font=("Noto Sans", 10), fill=TXT)

    # ---- direita: controles ----
    direita = tk.Frame(corpo, bg=BG)
    direita.pack(side="left", fill="both", expand=True)

    c2 = CartaoVidro(direita, BG, fundo=CARD, borda="#e4e4ee")
    c2.pack(fill="x", pady=(0, 10))
    linha = tk.Frame(c2.corpo, bg=CARD)
    linha.pack(fill="x", padx=16, pady=10)
    textos = tk.Frame(linha, bg=CARD)
    textos.pack(side="left", fill="x", expand=True)
    tk.Label(textos, text="Ponte iPhone", font=("Noto Sans", 15, "bold"),
             bg=CARD, fg=TXT).pack(anchor="w")
    tk.Label(textos, text="Fotos e arquivos do iPhone caem em "
                          "Downloads/iPhone. Pra baixar no iPhone, "
                          "deixe em Downloads/Para o iPhone.",
             font=("Noto Sans", 11), bg=CARD, fg=SUB, wraplength=360,
             justify="left").pack(anchor="w")
    interruptor = SwitchVidro(
        linha, CARD, ligado=False,
        ao_mudar=lambda ligado: ligar() if ligado else desligar())
    interruptor.pack(side="right", padx=(10, 2))

    c3 = CartaoVidro(direita, BG, fundo=CARD, borda="#e4e4ee")
    c3.pack(fill="x", pady=(0, 10))
    caixa3 = tk.Frame(c3.corpo, bg=CARD)
    caixa3.pack(fill="x", padx=16, pady=10)
    tk.Label(caixa3, text="Mandar pro iPhone",
             font=("Noto Sans", 15, "bold"), bg=CARD, fg=TXT).pack(
                 anchor="w")
    botoes = tk.Frame(caixa3, bg=CARD)
    botoes.pack(anchor="w", pady=(8, 0))

    def enviar_arquivo():
        caminho = abrir_arquivo(
            title="Arquivo pra baixar no iPhone")
        if not caminho:
            return
        os.makedirs(PARA_IPHONE, exist_ok=True)
        destino = destino_livre(PARA_IPHONE,
                                nome_seguro(os.path.basename(caminho)))
        shutil.copy2(caminho, destino)
        mostrar_status(f"Pronto pra baixar no iPhone: "
                           f"{os.path.basename(destino)} — aparece "
                           "sozinho na página dele.")

    BotaoPilula(botoes, CARD, "Enviar arquivo…", enviar_arquivo,
                fonte=("Noto Sans", 12, "bold")).pack(
        side="left", padx=(0, 8))
    def mandar_texto_copiado():
        estado = servico_vivo()
        if not estado:
            mostrar_status("Ligue a ponte primeiro.")
            return
        texto = colar_do_pc()
        if not texto.strip():
            mostrar_status("Nada copiado no PC pra mandar.")
            return
        resposta = chamar_admin(estado, "/admin/texto",
                                {"texto": texto})
        mostrar_status(
            "Texto na página do iPhone, é só copiar lá."
            if resposta.get("ok") else "Não foi.")

    BotaoPilula(botoes, CARD, "Texto copiado",
                mandar_texto_copiado, cor="#e9e9ee", fg=TXT,
                fonte=("Noto Sans", 12, "bold")).pack(
        side="left", padx=(0, 8))
    botoes_b = tk.Frame(caixa3, bg=CARD)
    botoes_b.pack(anchor="w", pady=(8, 0))
    BotaoPilula(botoes_b, CARD, "Abrir recebidos",
                lambda: subprocess.Popen(
                    ["xdg-open", RECEBIDOS],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL),
                cor="#e9e9ee", fg=TXT,
                fonte=("Noto Sans", 12, "bold")).pack(side="left")
    baixado_rotulo = tk.Label(caixa3, text="", font=("Noto Sans", 11),
                              bg=CARD, fg="#248a3d", wraplength=375,
                              justify="left", anchor="w")
    baixado_rotulo.pack(anchor="w", pady=(8, 0))
    linha_link = tk.Frame(caixa3, bg=CARD)
    linha_link.pack(fill="x", pady=(12, 0))
    moldura_link = tk.Canvas(linha_link, width=180, height=42,
                             bg=CARD,
                             highlightthickness=0, cursor="xterm")
    moldura_link.pack(side="left", fill="x", expand=True,
                      padx=(0, 8))
    campo_link = tk.Entry(moldura_link, font=("Noto Sans", 12),
                          relief="flat", bd=0, highlightthickness=0,
                          bg="#f2f2f7", fg=TXT,
                          insertbackground=TXT, cursor="xterm")
    _janela_link = moldura_link.create_window(
        14, 21, window=campo_link, anchor="w")
    campo_link.insert(0, "https://")

    def _desenhar_link(foco=False):
        larg = max(80, moldura_link.winfo_width())
        moldura_link.delete("fundo")
        _rr(moldura_link, 1, 1, larg - 1, 41, 20, fill="#f2f2f7",
            outline="#0a84ff" if foco else "#e4e4ee",
            width=2 if foco else 1, tags="fundo")
        moldura_link.tag_lower("fundo")
        moldura_link.itemconfigure(_janela_link, width=larg - 28)

    moldura_link.bind(
        "<Configure>",
        lambda _e: _desenhar_link(r.focus_get() is campo_link))
    def _focar_link(_e=None):
        r.focus_force()
        campo_link.focus_set()
        campo_link.after(10, campo_link.focus_force)
        campo_link.icursor("end")

    moldura_link.bind("<Button-1>", _focar_link)
    campo_link.bind("<Button-1>", _focar_link)
    campo_link.bind("<FocusIn>", lambda _e: _desenhar_link(True))
    campo_link.bind("<FocusOut>", lambda _e: _desenhar_link(False))

    def mandar_link():
        estado = servico_vivo()
        if not estado:
            mostrar_status("Ligue a ponte primeiro.")
            return
        resposta = chamar_admin(estado, "/admin/link",
                                {"url": campo_link.get().strip()})
        mostrar_status("Link na página do iPhone, é só tocar."
                      if resposta.get("ok") else "Não foi.")

    BotaoPilula(linha_link, CARD, "Mandar link", mandar_link,
                fonte=("Noto Sans", 12, "bold")).pack(side="right")
    campo_link.bind("<Return>", lambda _e: mandar_link())

    c4 = CartaoVidro(direita, BG, fundo=CARD, borda="#e4e4ee")
    c4.pack(fill="x")
    caixa4 = tk.Frame(c4.corpo, bg=CARD)
    caixa4.pack(fill="x", padx=16, pady=10)
    tk.Label(caixa4, text="Chegou do iPhone",
             font=("Noto Sans", 15, "bold"), bg=CARD, fg=TXT).pack(
                 anchor="w")
    lista = tk.Label(caixa4, text="Nada ainda nesta sessão.",
                     font=("Noto Sans", 11), bg=CARD, fg=SUB,
                     justify="left", anchor="w")
    lista.pack(anchor="w", pady=(4, 0))
    texto_recebido = tk.Label(caixa4, text="", font=("Noto Sans", 11),
                              bg=CARD, fg=TXT, wraplength=430,
                              justify="left", anchor="w")
    texto_recebido.pack(anchor="w", pady=(6, 0))
    botoes4 = tk.Frame(caixa4, bg=CARD)
    botoes4.pack(anchor="w", pady=(8, 0))

    def copiar_texto_recebido():
        estado = ler_estado()
        texto = estado.get("ultimo_texto") or ""
        if texto:
            r.clipboard_clear()
            r.clipboard_append(texto)
            mostrar_status("Texto do iPhone copiado.")

    BotaoPilula(botoes4, CARD, "Copiar texto recebido",
                copiar_texto_recebido, cor="#e9e9ee", fg=TXT,
                fonte=("Noto Sans", 12, "bold")).pack(
                    side="left", padx=(0, 8))

    def novo_codigo():
        estado = servico_vivo()
        if estado:
            chamar_admin(estado, "/admin/novo-codigo")
            mostrar_status("Código novo pra quem ainda vai "
                               "parear. Quem já pareou continua "
                               "lembrado; pra revogar, Esquecer "
                               "aparelhos.")

    BotaoPilula(botoes4, CARD, "Novo código", novo_codigo,
                cor="#e9e9ee", fg=TXT,
                fonte=("Noto Sans", 12, "bold")).pack(
                    side="left", padx=(0, 8))

    def esquecer_aparelhos():
        estado = servico_vivo()
        if estado:
            r_ = chamar_admin(estado, "/admin/esquecer")
            mostrar_status("Aparelhos esquecidos: o próximo "
                               "acesso pede o código de novo."
                          if r_.get("ok") else "Não foi.")

    botoes4b = tk.Frame(caixa4, bg=CARD)
    botoes4b.pack(anchor="w", pady=(8, 0))
    BotaoPilula(botoes4b, CARD, "Esquecer aparelhos lembrados",
                esquecer_aparelhos, cor="#e9e9ee", fg=TXT,
                fonte=("Noto Sans", 12, "bold")).pack(side="left")
    caixa_estado = tk.Frame(caixa4, bg=CARD)
    caixa_estado.pack(fill="x", pady=(8, 0))
    tk.Label(caixa_estado, text="Nos Ajustes > AirDrop e iPhone",
             font=("Noto Sans", 11, "bold"), bg=CARD,
             fg=SUB).pack(anchor="w", pady=(0, 4))
    linhas_estado = []
    for _ in range(6):
        _linha_e = tk.Frame(caixa_estado, bg=CARD)
        _linha_e.pack(fill="x", pady=0)
        _ponto = tk.Canvas(_linha_e, width=12, height=12, bg=CARD,
                           highlightthickness=0, cursor="arrow")
        _ponto.pack(side="left", pady=3)
        _rot = tk.Label(_linha_e, text="", font=("Noto Sans", 11),
                        bg=CARD, fg=SUB, wraplength=440,
                        justify="left", anchor="w")
        _rot.pack(side="left", fill="x", expand=True, padx=(6, 0))
        linhas_estado.append((_ponto, _rot))

    def _mostrar_estado(i, texto, ligado):
        ponto, rot = linhas_estado[i]
        ponto.delete("all")
        ponto.create_oval(2, 2, 10, 10,
                          fill="#34c759" if ligado else "#c7c7cc",
                          outline="")
        rot.config(text=texto, fg=TXT if ligado else SUB)
    aparelhos_rotulo = tk.Label(
        caixa4, text="", font=("Noto Sans", 11), bg=CARD, fg=SUB,
        justify="left", anchor="w", wraplength=440)
    aparelhos_rotulo.pack(anchor="w", pady=(6, 0))

    status = tk.Label(rodape, text="", font=("Noto Sans", 12), bg=BG,
                      fg="#248a3d", wraplength=840, justify="left",
                      height=2, anchor="nw")
    status.pack(fill="x", pady=(0, 2))
    aviso_rodape = tk.Label(rodape, text="Sendo sincero: não é AirDrop (protocolo fechado "
                     "da Apple) — é uma página local no seu Wi-Fi. "
                     "No UTM SE a rede da máquina virtual em geral não "
                     "deixa o iPhone alcançar; lá use o LocalSend.",
             font=("Noto Sans", 11), bg=BG, fg=SUB, wraplength=840,
             justify="left")
    aviso_rodape.pack(anchor="w", pady=(2, 0))

    def mostrar_status(texto):
        status.config(text=texto)

    def _mostrar_ou_esconder(rotulo, texto, antes_de, pady):
        rotulo.config(text=texto)
        if texto and rotulo.winfo_manager() != "pack":
            rotulo.pack(anchor="w", pady=pady, before=antes_de)
        elif not texto and rotulo.winfo_manager() == "pack":
            rotulo.pack_forget()

    def atualizar():
        estado = servico_vivo()
        ligado = bool(estado)
        if interruptor.ligado != ligado:
            interruptor.ligado = ligado
            interruptor._x = 38 if ligado else 16
            interruptor._desenhar()
        url = estado.get("url_qr", "") if ligado else ""
        if url != estado_local["url_desenhada"]:
            estado_local["url_desenhada"] = url
            desenhar_qr(url)
            _cod = estado.get("codigo", "------") if ligado \
                else "------"
            rotulo_codigo.config(
                text=f"{_cod[:3]} {_cod[3:]}" if len(_cod) == 6
                else _cod)
            rotulo_endereco.config(
                text=estado.get("endereco", "") if ligado else "")
            if ligado and estado.get("mdns"):
                rotulo_local.config(
                    text=f"ou {estado.get('endereco_local', '')} — "
                         "endereço fixo, não muda se o IP mudar")
            elif ligado:
                rotulo_local.config(
                    text="endereço fixo .local indisponível nesta "
                         "rede; o QR pelo IP segue valendo")
            else:
                rotulo_local.config(text="")
        if not ligado:
            desenhar_pilula("Desligada -- ligue no interruptor", False)
        elif time.time() - float(estado.get("ultimo_contato") or 0) < 30 \
                or any(a.get("conectado")
                       for a in (estado.get("aparelhos") or [])):
            desenhar_pilula("iPhone conectado agora", True)
        else:
            desenhar_pilula("Esperando o iPhone apontar pro QR", True)
        recebidos = estado.get("recebidos") or []
        if recebidos:
            lista.config(text="\n".join(
                f"{i['quando']}  {i['nome']}  "
                f"({tamanho_bonito(i['tamanho'])})"
                for i in recebidos[:5]))
        baixados = estado.get("baixados") or []
        _mostrar_ou_esconder(
            baixado_rotulo,
            f"Baixado no iPhone: {baixados[0]['nome']} "
            f"({baixados[0].get('aparelho', '')}, "
            f"{baixados[0].get('quando', '')})" if baixados else "",
            linha_link, (8, 0))
        aparelhos = estado.get("aparelhos") or []
        aparelhos_rotulo.config(text=(
            "Aparelhos lembrados (180 dias): " + "; ".join(
                f"{a['nome']}" + (" conectado agora"
                                  if a.get("conectado")
                                  else f" visto {a['ultimo_texto']}")
                for a in aparelhos)
            if aparelhos else
            "Nenhum aparelho lembrado ainda: pareie uma vez pelo "
            "QR e ele fica lembrado por 180 dias."))
        uc = estado.get("ultimo_controle") or {}
        ut = estado.get("ultima_tela") or {}
        ua = estado.get("ultimo_aviso") or {}
        ul = estado.get("ultimo_lembrete") or {}
        un = estado.get("ultima_nota") or {}
        ue = estado.get("ultimo_evento") or {}
        _estados = [
            ("Teclado e mouse do iPhone", controle_ligado(), uc,
             f"último: {uc.get('descricao', '')} "
             f"({uc.get('aparelho', '')}, {uc.get('quando', '')})"
             if uc else "ainda não usado"),
            ("Ver a tela do PC no iPhone", tela_ligada(), ut,
             f"visto por último ({ut.get('aparelho', '')}, "
             f"{ut.get('quando', '')})" if ut
             else "ainda não visto"),
            ("Avisos do PC no iPhone", avisos_ligado(), ua,
             f"último: {ua.get('titulo', '')} "
             f"({ua.get('quando', '')})" if ua
             else "nenhum ainda"),
            ("Lembretes do PC no iPhone", lembretes_ligado(), ul,
             f"último: {ul.get('descricao', '')} "
             f"({ul.get('aparelho', '')}, {ul.get('quando', '')})"
             if ul else "ainda não mexido pelo iPhone"),
            ("Notas do PC no iPhone", notas_ligado(), un,
             f"última: {un.get('descricao', '')} "
             f"({un.get('aparelho', '')}, {un.get('quando', '')})"
             if un else "ainda não mexido pelo iPhone"),
            ("Calendário do PC no iPhone", calendario_ligado(), ue,
             f"último: {ue.get('descricao', '')} "
             f"({ue.get('aparelho', '')}, {ue.get('quando', '')})"
             if ue else "ainda não mexido pelo iPhone"),
        ]
        for _i, (_nome, _ligado, _ultimo, _detalhe) in \
                enumerate(_estados):
            _mostrar_estado(
                _i,
                f"{_nome}: ligado — {_detalhe}" if _ligado
                else f"{_nome}: desligado nos Ajustes",
                _ligado)
        ultimo_texto = estado.get("ultimo_texto") or ""
        _mostrar_ou_esconder(
            texto_recebido,
            f"Texto: {ultimo_texto}" if ultimo_texto else "",
            botoes4, (6, 0))
        r.after(1200, atualizar)

    if not servico_vivo():
        ligar()
    atualizar()
    r.mainloop()


def _trava_instancia():
    """Uma ponte so: devolve o arquivo da trava ou None."""
    import fcntl
    os.makedirs(DADOS, exist_ok=True)
    arquivo = open(PIDFILE, "a+")
    try:
        fcntl.flock(arquivo, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return None
    arquivo.seek(0)
    arquivo.truncate()
    arquivo.write(str(os.getpid()))
    arquivo.flush()
    return arquivo


def main(argv):
    if "--esquecer" in argv:
        estado = servico_vivo()
        if estado:
            r_ = chamar_admin(estado, "/admin/esquecer")
            print(f"aparelhos esquecidos: {r_.get('esquecidos', 0)}")
        else:
            try:
                os.unlink(APARELHOS_ARQ)
            except Exception:
                pass
            print("aparelhos esquecidos")
        return 0
    if "--estado" in argv:
        estado = servico_vivo() or {"ligado": False}
        estado.setdefault("aparelhos", aparelhos_publicos())
        print(json.dumps(estado, ensure_ascii=False))
        return 0
    if "--parar" in argv:
        estado = servico_vivo()
        if estado:
            try:
                chamar_admin(estado, "/admin/parar")
                print("ponte desligada")
                return 0
            except Exception:
                pass
        print("ponte ja estava desligada")
        return 0
    if "--servidor" in argv:
        if not ligada_no_ajustes() and "--forcar" not in argv:
            print("ponte desligada nos Ajustes; nao subiu")
            return 0
        trava = _trava_instancia()
        if trava is None:
            print("ponte ja esta rodando")
            return 0
        ponte = Ponte()
        ponte.dono = "servidor"
        ponte.iniciar()
        print(f"ponte no ar: {ponte.url_qr}", flush=True)

        def sair(_s, _f):
            ponte.gravar_estado(ligado=False)
            os._exit(0)
        signal.signal(signal.SIGTERM, sair)
        signal.signal(signal.SIGINT, sair)
        while True:
            time.sleep(3600)
    janela()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
