#!/usr/bin/env python3
"""Ajustes v10 do Computador Retro, em portugues.

Visual delicado e arredondado, Liquid Glass de verdade (sliders,
switches e segmentados de vidro), menos cara de Linux. A barra
lateral so mostra o que funciona neste sistema: nada de Apple
Pencil, Celular, Acesso Pessoal, iCloud, Carteira/Apple Pay,
App Store, Siri ou saude da bateria (o UTM nao entrega a bateria
do iPad, entao nao ha de onde tirar esse numero).
"""
import hashlib, json, os, platform, shutil, subprocess, sys, threading, time
import unicodedata
import tkinter as tk
try:
    from macbook import agora as _agora_demo, tema_tk, semaforo
except Exception:
    tema_tk=lambda r: r
    semaforo=None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liquid import BotaoPilula, CartaoVidro, SegmentadoVidro, SliderVidro, SwitchVidro
try:
    import usuarios as _usuarios
except Exception:
    _usuarios = None

CONFIG_DIR = os.path.expanduser("~/.config/computador-retro")
CONFIG = os.path.join(CONFIG_DIR, "config.json")
PADRAO = {"memoria_virtual_gb": 4, "modo": "visual", "configurado": False,
          "atualizacoes_automaticas": True, "aparencia": "claro",
          "liquid_glass": "transparente", "tamanho_texto": 12,
          "cor_destaque": "azul",
          "formato_hora": "24", "relogio_segundos": False,
          "relogio_dia_semana": True, "relogio_data": True,
          "ilha_dinamica": True, "ilha_tamanho": "normal",
          "ilha_posicao": "topo", "dock_visivel": True,
          "dock_tela_inicial": True, "janelas_divididas": True,
          "ajustes_favoritos": [],
          "bloqueio_auto": "nunca"}

# Cor de destaque igual a do MacBook (Ajustes > Aparencia):
# pinta a selecao da lateral, botoes, sliders e a barra de
# armazenamento dos Ajustes. Salva em config.json.
CORES_DESTAQUE = [
    ("azul", "Azul", "#0a84ff"),
    ("roxo", "Roxo", "#bf5af2"),
    ("rosa", "Rosa", "#ff375f"),
    ("vermelho", "Vermelho", "#ff453a"),
    ("laranja", "Laranja", "#ff9f0a"),
    ("amarelo", "Amarelo", "#ffd60a"),
    ("verde", "Verde", "#30d158"),
    ("grafite", "Grafite", "#8e8e93"),
]


def cor_destaque(cfg):
    for cid, _nome, hexcor in CORES_DESTAQUE:
        if cfg.get("cor_destaque") == cid:
            return hexcor
    return "#0a84ff"


def ler_config():
    # config cortada/tipo errado recupera da copia boa .bak
    # (ver configuracoes.ler_json_seguro), nunca volta tudo
    # pro padrao nem derruba quem le.
    dados = dict(PADRAO)
    try:
        from configuracoes import ler_json_seguro
        guardado = ler_json_seguro(CONFIG, {})
    except Exception:
        guardado = {}
    if isinstance(guardado, dict):
        dados.update(guardado)
    return dados

def salvar_config(dados):
    # atomico + .bak: queda no meio nao apaga os ajustes
    from configuracoes import salvar_json_atomico
    salvar_json_atomico(CONFIG, dados, indent=2)

def sem_acento(texto):
    """Minusculas sem acento, para a busca achar 'Aparência'
    quando o Gustavo digita 'aparencia' (igual ao Spotlight)."""
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                   if not unicodedata.combining(c))

def gb(n):
    return f"{n / 1e9:.1f}".replace(".", ",") + " GB"

def memoria():
    info = {}
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            for linha in f:
                chave, _, resto = linha.partition(":")
                info[chave] = int(resto.split()[0]) * 1024
    except Exception:
        pass
    return info

def rodar(cmd, timeout=6):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (r.stdout or "").strip()
    except Exception:
        return ""

def xfconf(canal, prop, valor):
    tipo = "bool" if valor in ("true", "false") else "int" if str(valor).isdigit() else "string"
    rodar(["xfconf-query", "-c", canal, "-p", prop, "-n", "-t", tipo, "-s", str(valor)], 4)

def versao_atual():
    for caminho in [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "version.json"),
                    os.path.expanduser("~/computador-retro/version.json")]:
        try:
            with open(caminho, encoding="utf-8") as f:
                return json.load(f)["versao"]
        except Exception:
            continue
    return "7.0.0"

BASE_REDE = "/sys/class/net"
BASE_DMI = "/sys/class/dmi/id"

def _rede_virtual_utm():
    # UTM SE no iPad roda em QEMU: systemd-detect-virt diz
    # qemu/kvm e o DMI costuma trazer QEMU/UTM. Sem essa
    # prova, nao chamamos a maquina de UTM (bug 2026-12-26
    # 16:04: o PC real do Gustavo, no cabo enp2s0, lia texto
    # de iPad/UTM nesta pagina).
    virt = rodar(["systemd-detect-virt"], 3).strip().lower()
    if virt in ("qemu", "kvm"):
        return True
    for nome in ("product_name", "sys_vendor", "board_name",
                 "board_vendor"):
        try:
            with open(os.path.join(BASE_DMI, nome),
                      encoding="utf-8", errors="ignore") as f:
                texto = f.read().strip().lower()
        except Exception:
            continue
        if "qemu" in texto or "utm" in texto:
            return True
    return False

_CACHE_UTM = {}

def _no_utm():
    # Ambiente MEDIDO, nao chutado: True so com prova de
    # virtualizacao QEMU/UTM (a mesma do dados_rede). No PC
    # real nenhuma pagina pode falar de iPad/UTM/Face ID
    # (bug apontado pelo Gustavo em 2026-12-26 16:05).
    if "v" not in _CACHE_UTM:
        _CACHE_UTM["v"] = _rede_virtual_utm()
    return _CACHE_UTM["v"]

def _ssid_wifi(iface):
    # Nome da rede so se alguma ferramenta medir de verdade:
    # nmcli (NetworkManager do Mint) ou iwgetid. Sem os dois,
    # devolve "" e a pagina nao inventa SSID.
    saida = rodar(["nmcli", "-t", "-f", "ACTIVE,SSID",
                   "dev", "wifi"], 5)
    for linha in saida.splitlines():
        if linha.startswith("yes:"):
            return linha[4:].replace("\\:", ":").strip()
    return rodar(["iwgetid", "-r", iface], 4).strip()

def _tipo_interface_nmcli(iface):
    saida = rodar(["nmcli", "-t", "-f", "DEVICE,TYPE",
                   "device", "status"], 5)
    for linha in saida.splitlines():
        disp, _, tipo = linha.partition(":")
        if disp.strip() == iface:
            return tipo.strip().lower()
    return ""

def dados_rede():
    """Conexao real medida, sem chute de ambiente.

    Devolve dict com conectado, interface, tipo
    (cabo/wifi/utm/desconhecido) e ssid (so Wi-Fi medido).
    A rota padrao diz a interface ativa; sysfs/nmcli dizem
    se ela e sem fio; QEMU/UTM so com prova de virtualizacao.
    """
    rota = rodar(["ip", "route", "show", "default"])
    iface = ""
    if rota:
        partes = rota.split()
        if "dev" in partes and partes.index("dev") + 1 < len(partes):
            iface = partes[partes.index("dev") + 1]
    if not iface:
        if _rede_virtual_utm():
            return {"conectado": False, "interface": "",
                    "tipo": "utm", "ssid": ""}
        return {"conectado": False, "interface": "",
                "tipo": "desconhecido", "ssid": ""}
    sem_fio = (os.path.exists(os.path.join(BASE_REDE, iface,
                                           "wireless"))
               or os.path.exists(os.path.join(BASE_REDE, iface,
                                              "phy80211"))
               or iface.startswith(("wl", "wlan")))
    if not sem_fio and not iface.startswith(("en", "eth")):
        sem_fio = _tipo_interface_nmcli(iface) == "wifi"
    if sem_fio:
        return {"conectado": True, "interface": iface,
                "tipo": "wifi", "ssid": _ssid_wifi(iface)}
    if _rede_virtual_utm():
        return {"conectado": True, "interface": iface,
                "tipo": "utm", "ssid": ""}
    if iface.startswith(("en", "eth")):
        return {"conectado": True, "interface": iface,
                "tipo": "cabo", "ssid": ""}
    return {"conectado": True, "interface": iface,
            "tipo": "desconhecido", "ssid": ""}

def resumo_rede(rede):
    # subtitulo da pagina, do mesmo dado medido do corpo
    if rede["tipo"] == "cabo":
        return "Internet pelo cabo de rede"
    if rede["tipo"] == "wifi":
        return rede["ssid"] or "Wi-Fi conectado"
    if rede["tipo"] == "utm":
        return "Rede compartilhada do UTM"
    if rede["conectado"]:
        return "Conexão de rede"
    return "Sem conexão detectada"

def info_rede():
    rede = dados_rede()
    if rede["conectado"]:
        return f"Conectado ({rede['interface']})"
    return "Sem conexão detectada"

BASE_BATERIA = "/sys/class/power_supply"

def dados_bateria():
    # (nivel 0-100 ou None, estado em portugues, carregando).
    # O status cru do sysfs vem em ingles ("Charging") e ia
    # direto pra tela; agora traduz na leitura.
    traducao = {"Charging": "Carregando",
                "Discharging": "Na bateria",
                "Full": "Carregada",
                "Not charging": "Não está carregando",
                "Unknown": "Estado desconhecido"}
    try:
        for nome in sorted(os.listdir(BASE_BATERIA)):
            if nome.startswith("BAT"):
                with open(os.path.join(BASE_BATERIA, nome,
                                       "capacity")) as f:
                    nivel = int(f.read().strip())
                with open(os.path.join(BASE_BATERIA, nome,
                                       "status")) as f:
                    cru = f.read().strip()
                return (max(0, min(100, nivel)),
                        traducao.get(cru, "Estado desconhecido"),
                        cru == "Charging")
    except Exception:
        pass
    return (None, "Sem bateria neste aparelho", False)

def info_bateria():
    nivel, estado, _carregando = dados_bateria()
    if nivel is None:
        return estado
    return f"{nivel}% • {estado}"

def _tem_camera():
    import glob as _glob
    return bool(_glob.glob("/dev/video*"))

def _tem_microfone():
    # fontes de gravacao de verdade (monitor de saida nao conta)
    saida = rodar(["pactl", "list", "short", "sources"], 4)
    if not saida:
        return None
    for linha in saida.splitlines():
        if ".monitor" not in linha:
            return True
    return False

def info_bluetooth():
    saida = rodar(["bluetoothctl", "show"])
    if "Powered: yes" in saida:
        return "Ligado"
    if saida:
        return "Desligado ou sem adaptador"
    return "Sem adaptador detectado"

# id, titulo, cor, descricao curta — SO o que funciona de verdade.
# Fora da lista (removidos na v9.3, nao existem neste sistema):
# Modo Aviao, Celular, Acesso Pessoal, Apple Pencil, Camera (ajustes),
# Siri e Inteligencia, iCloud, Carteira e Apple Pay, App Store,
# Tempo de Uso, Senhas do iCloud e saude da bateria.
def _tem_bateria():
    try:
        return any(n.startswith("BAT")
                   for n in os.listdir(BASE_BATERIA))
    except Exception:
        return False

SECOES = [
    ("conta", "Gustavo", "#8e8e93", "Conta e nome do aparelho"),
    ("usuarios", "Usuários", "#2f7df6", "Quem usa este computador"),
    ("wifi", "Wi-Fi", "#0a84ff", "Conexão de rede deste computador"),
    ("bluetooth", "Bluetooth", "#0a84ff", "Acessórios sem fio"),
]
if _tem_bateria():
    SECOES.append(("bateria", "Bateria", "#30d158", "Nível e carregamento"))
SECOES += [
    ("geral", "Geral", "#8e8e93", "Sobre, armazenamento, idioma e mais"),
    ("datahora", "Data e Hora", "#3a3a3c", "Relógio, fuso e formato da hora"),
    ("acessibilidade", "Acessibilidade", "#0a84ff",
     "Ícones, transparência e texto"),
    ("aparencia", "Aparência", "#bf5af2",
     "Claro ou escuro, cor, vidro e texto"),
    ("controle", "Central de Controle", "#8e8e93",
     "Spotlight, Foco, brilho e volume"),
    ("tela", "Tela e Brilho", "#0a84ff",
     "Brilho, vidro e bloqueio automático"),
    ("inicio", "Tela de Início", "#bf5af2",
     "Ícones, Dock e Biblioteca"),
    ("ilha", "Ilha Dinâmica", "#1d1d1f",
     "Pílula, tamanho, posição e testes"),
    ("airdrop", "AirDrop e iPhone", "#0a84ff", "Ponte iPhone, AirDrop e LocalSend"),
    ("multitarefa", "Multitarefa", "#8e8e93", "Janelas e áreas de trabalho"),
    ("busca", "Busca", "#8e8e93",
     "Spotlight, resultados e histórico"),
    ("papel", "Papel de Parede", "#64d2ff", "Fundo da área de trabalho"),
    ("bloqueio", "Tela de Bloqueio", "#bf5af2", "Personalizar relógio, widgets e foto"),
    ("notificacoes", "Notificações", "#ff453a",
     "Estilo, som, Ilha e avisos por app"),
    ("sons", "Sons", "#ff453a", "Volume, avisos e sons do sistema"),
    ("foco", "Foco", "#bf5af2", "Não Perturbe, Trabalho, Sono e mais"),
    ("codigo", "Código de Bloqueio", "#30d158", "Código numérico deste computador"),
    ("privacidade", "Privacidade e Segurança", "#0a84ff", "O que sai daqui e o que fica aqui"),
    ("game", "Modo Game", "#30d158", "Jogos e emuladores"),
    ("apps", "Apps", "#8e8e93", "Aplicativos instalados"),
    ("memoria", "Memória Virtual", "#bf5af2", "0,5 a 16 GB"),
    ("desempenho", "Desempenho e Modos", "#ff9f0a", "Desempenho, visual ou game"),
    ("exe", "Programas do Windows", "#0a84ff", "Instalar e abrir programas .exe"),
    ("apk", "Apps Android (.apk)", "#34c759", "Android de verdade neste computador"),
    ("ipa", "Apps de iPhone (.ipa)", "#8e8e93", "Informações do arquivo"),
    ("atualizacoes", "Atualizações", "#0a84ff", "Versão nova do sistema"),
    ("exportar", "Exportar Configurações", "#30d158", "Salvar tudo num arquivo só"),
]

if _usuarios is not None:
    try:
        _nome_atual = _usuarios.atual()["nome"]
        SECOES[0] = ("conta", _nome_atual, "#8e8e93",
                     "Conta e nome do aparelho")
    except Exception:
        pass


def _escuro(app):
    return app.cfg.get("aparencia") == "escuro"


_ICONES_LATERAL = {}


def _rgb(hexcor):
    return tuple(int(hexcor[i:i + 2], 16) for i in (1, 3, 5))


def _mistura(rgb, alvo, fracao):
    return tuple(round(a + (b - a) * fracao)
                 for a, b in zip(rgb, alvo))


def _img_icone_secao(sid, cor, fundo_branco=False):
    """Tile 26x26 desenhado em 4x e reduzido: gradiente vertical
    delicado, fio de luz no topo, sombra desfocada e glifo branco
    antisserrilhado, igual aos Ajustes do MacBook (antes era forma
    do canvas, serrilhada e chapada). Devolve imagem 30x30 com a
    margem da sombra; o tile fica em (2, 2)."""
    chave = (sid, cor, fundo_branco)
    if chave in _ICONES_LATERAL:
        return _ICONES_LATERAL[chave]
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
    import math
    E = 4                      # escala do desenho
    M = 2                      # margem (sombra) em px finais
    L = (26 + 2 * M) * E
    img = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    # sombra delicada seguindo o canto arredondado do tile
    sombra = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sombra)
    ds.rounded_rectangle([M * E, (M + 1) * E, (M + 26) * E - 1,
                          (M + 27) * E - 1],
                         radius=7 * E, fill=(20, 20, 40, 70))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(2 * E)))
    # tile com gradiente: claro em cima, cor no meio, leve escuro
    # embaixo, recortado no canto arredondado
    base = _rgb(cor)
    topo = _mistura(base, (255, 255, 255), 0.22)
    fundo = _mistura(base, (0, 0, 0), 0.14)
    grad = Image.new("RGBA", (26 * E, 26 * E))
    dg = ImageDraw.Draw(grad)
    for yy in range(26 * E):
        t = yy / (26 * E - 1)
        c1 = (_mistura(topo, base, t * 2) if t < 0.5
              else _mistura(base, fundo, (t - 0.5) * 2))
        dg.line([(0, yy), (26 * E, yy)], fill=c1 + (255,))
    mascara = Image.new("L", (26 * E, 26 * E), 0)
    ImageDraw.Draw(mascara).rounded_rectangle(
        [0, 0, 26 * E - 1, 26 * E - 1], radius=7 * E, fill=255)
    img.paste(grad, (M * E, M * E), mascara)
    d = ImageDraw.Draw(img)
    # fio de luz no topo do tile (vidro delicado, sem brilho duro)
    d.rounded_rectangle([M * E, M * E, (M + 26) * E - 1,
                         (M + 26) * E - 1], radius=7 * E,
                        outline=(255, 255, 255, 60), width=E)
    cx = cy = 13
    b = (255, 255, 255, 255)

    def P(v):
        return (v + M) * E

    def linha(*pts, w=2, cor_linha=None):
        cor_linha = cor_linha or b
        xy = [(P(pts[i]), P(pts[i + 1]))
              for i in range(0, len(pts), 2)]
        d.line(xy, fill=cor_linha, width=w * E, joint="curve")
        r = w * E / 2
        for (px, py) in (xy[0], xy[-1]):   # pontas redondas
            d.ellipse([px - r, py - r, px + r, py + r],
                      fill=cor_linha)

    def oval(x1, y1, x2, y2, fill=None, outline=None, width=1):
        d.ellipse([P(x1), P(y1), P(x2), P(y2)],
                  fill=fill, outline=outline, width=width * E)

    def arco(x1, y1, x2, y2, start, extent, fill=None,
             outline=None, width=2):
        # angulo do Tk (anti-horario) -> PIL (horario, do leste)
        ini, fim_a = -(start + extent), -start
        caixa = [P(x1), P(y1), P(x2), P(y2)]
        if fill is not None:
            d.pieslice(caixa, ini, fim_a, fill=fill)
        else:
            d.arc(caixa, ini, fim_a, fill=outline, width=width * E)

    def poligono(pts, fill):
        d.polygon([(P(pts[i]), P(pts[i + 1]))
                   for i in range(0, len(pts), 2)], fill=fill)

    def rr(x1, y1, x2, y2, r, fill=None, outline=None, width=1):
        d.rounded_rectangle([P(x1), P(y1), P(x2), P(y2)],
                            radius=r * E, fill=fill,
                            outline=outline, width=width * E)

    cor_rgb = base + (255,)
    if sid == "conta":  # pessoa
        oval(cx - 4, cy - 8, cx + 4, cy, fill=b)
        arco(cx - 8, cy + 1, cx + 8, cy + 15, 0, 180, fill=b)
    elif sid == "usuarios":  # duas pessoas
        oval(cx - 7.5, cy - 7, cx - 1.5, cy - 1, fill=b)
        arco(cx - 10, cy, cx + 1, cy + 12, 0, 180, fill=b)
        oval(cx + 2.5, cy - 7, cx + 8.5, cy - 1, fill=b)
        arco(cx - 1, cy, cx + 10, cy + 12, 0, 180, fill=b)
    elif sid == "wifi":  # arcos + ponto
        for r in (9, 6, 3):
            arco(cx - r, cy + 5 - r, cx + r, cy + 5 + r,
                 40, 100, outline=b, width=2)
        oval(cx - 1.5, cy + 3.5, cx + 1.5, cy + 6.5, fill=b)
    elif sid == "bluetooth":  # runa
        linha(cx - 3, cy - 8, cx + 4, cy - 3, cx - 3, cy + 2,
              cx + 4, cy + 7, cx - 3, cy + 8)
        linha(cx - 3, cy - 8, cx - 3, cy + 8)
    elif sid == "bateria":
        rr(cx - 9, cy - 5, cx + 7, cy + 5, 3, outline=b, width=2)
        rr(cx - 7, cy - 3, cx + 2, cy + 3, 2, fill=b)
        linha(cx + 9, cy - 2, cx + 9, cy + 2, w=3)
    elif sid == "geral":  # engrenagem: aro + dentes + centro
        for i in range(8):
            a = i * math.pi / 4
            linha(cx + 6 * math.cos(a), cy + 6 * math.sin(a),
                  cx + 8.5 * math.cos(a), cy + 8.5 * math.sin(a), w=4)
        oval(cx - 6.5, cy - 6.5, cx + 6.5, cy + 6.5, fill=b)
        oval(cx - 3, cy - 3, cx + 3, cy + 3, fill=cor_rgb)
    elif sid == "datahora":  # relogio: aro + ponteiros
        oval(cx - 8.5, cy - 8.5, cx + 8.5, cy + 8.5,
             outline=b, width=2)
        linha(cx, cy, cx, cy - 5.5, w=2)
        linha(cx, cy, cx + 4, cy + 2.5, w=2)
        oval(cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2, fill=b)
    elif sid == "acessibilidade":  # figura de bracos abertos
        oval(cx - 2.5, cy - 9, cx + 2.5, cy - 4, fill=b)
        linha(cx - 8, cy - 2, cx + 8, cy - 2)
        linha(cx, cy - 2, cx, cy + 3)
        linha(cx, cy + 3, cx - 5, cy + 9)
        linha(cx, cy + 3, cx + 5, cy + 9)
    elif sid == "aparencia":  # metade claro/metade escuro
        oval(cx - 8, cy - 8, cx + 8, cy + 8, outline=b, width=2)
        arco(cx - 8, cy - 8, cx + 8, cy + 8, 90, 180, fill=b)
    elif sid == "controle":  # dois interruptores
        linha(cx - 8, cy - 4, cx + 8, cy - 4)
        oval(cx + 1, cy - 7, cx + 7, cy - 1, fill=b)
        linha(cx - 8, cy + 5, cx + 8, cy + 5)
        oval(cx - 7, cy + 2, cx - 1, cy + 8, fill=b)
    elif sid == "tela":  # sol
        oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=b)
        for i in range(8):
            a = i * math.pi / 4
            linha(cx + 6 * math.cos(a), cy + 6 * math.sin(a),
                  cx + 8.5 * math.cos(a), cy + 8.5 * math.sin(a))
    elif sid == "inicio":  # casa
        poligono([cx, cy - 8, cx + 8, cy - 1, cx + 5.5, cy - 1,
                  cx + 5.5, cy + 8, cx - 5.5, cy + 8, cx - 5.5,
                  cy - 1, cx - 8, cy - 1], b)
    elif sid == "ilha":  # pilula preta com camera
        rr(cx - 9, cy - 4, cx + 9, cy + 4, 4, fill=(0, 0, 0, 255))
        oval(cx + 3, cy - 1.5, cx + 6, cy + 1.5,
             fill=(58, 58, 66, 255))
    elif sid == "airdrop":  # arcos pra cima + triangulo
        for r in (9, 6):
            arco(cx - r, cy + 6 - r, cx + r, cy + 6 + r,
                 40, 100, outline=b, width=2)
        poligono([cx, cy - 1, cx - 4, cy + 7, cx + 4, cy + 7], b)
    elif sid == "multitarefa":  # duas janelas
        rr(cx - 9, cy - 8, cx + 1, cy + 3, 3, outline=b, width=2)
        rr(cx - 1, cy - 3, cx + 9, cy + 8, 3, fill=cor_rgb,
           outline=b, width=2)
    elif sid == "busca":  # lupa
        oval(cx - 7, cy - 7, cx + 3, cy + 3, outline=b, width=2)
        linha(cx + 2, cy + 2, cx + 8, cy + 8, w=3)
    elif sid == "papel":  # montanha + sol
        oval(cx + 2, cy - 8, cx + 7, cy - 3, fill=b)
        poligono([cx - 9, cy + 8, cx - 2, cy - 3, cx + 2, cy + 2,
                  cx + 5, cy - 1, cx + 9, cy + 8], b)
    elif sid == "bloqueio":  # cadeado
        arco(cx - 5, cy - 9, cx + 5, cy + 1, 0, 180,
             outline=b, width=2)
        rr(cx - 7, cy - 2, cx + 7, cy + 9, 3, fill=b)
        oval(cx - 1.5, cy + 1.5, cx + 1.5, cy + 4.5, fill=cor_rgb)
    elif sid == "notificacoes":  # sino
        arco(cx - 6, cy - 8, cx + 6, cy + 6, 0, 180, fill=b)
        rr(cx - 6, cy - 1, cx + 6, cy + 5, 2, fill=b)
        oval(cx - 2, cy + 6, cx + 2, cy + 9, fill=b)
    elif sid == "sons":  # alto-falante + onda
        poligono([cx - 8, cy - 3, cx - 4, cy - 3, cx + 1, cy - 8,
                  cx + 1, cy + 8, cx - 4, cy + 3, cx - 8, cy + 3], b)
        arco(cx + 1, cy - 6, cx + 9, cy + 6, -55, 110,
             outline=b, width=2)
    elif sid == "foco":  # lua
        arco(cx - 8, cy - 8, cx + 8, cy + 8, 60, 240, fill=b)
        oval(cx - 1, cy - 9, cx + 10, cy + 5, fill=cor_rgb)
    elif sid == "codigo":  # chave
        oval(cx - 8, cy - 5, cx + 1, cy + 4, outline=b, width=2)
        linha(cx, cy - 1, cx + 8, cy - 7, w=3)
        linha(cx + 5, cy - 5, cx + 7, cy - 2)
    elif sid == "privacidade":  # escudo
        poligono([cx, cy - 9, cx + 7, cy - 6, cx + 7, cy + 1,
                  cx, cy + 9, cx - 7, cy + 1, cx - 7, cy - 6], b)
    elif sid == "game":  # controle
        rr(cx - 10, cy - 5, cx + 10, cy + 6, 5, fill=b)
        linha(cx - 6, cy, cx - 2, cy, w=2, cor_linha=cor_rgb)
        linha(cx - 4, cy - 2, cx - 4, cy + 2, w=2,
              cor_linha=cor_rgb)
        oval(cx + 3, cy - 2, cx + 6, cy + 1, fill=cor_rgb)
        oval(cx + 6, cy + 1, cx + 9, cy + 4, fill=cor_rgb)
    elif sid == "apps":  # grade 2x2
        for dx in (-8, 1):
            for dy in (-8, 1):
                rr(cx + dx, cy + dy, cx + dx + 7, cy + dy + 7, 2,
                   fill=b)
    elif sid == "memoria":  # chip
        rr(cx - 6, cy - 6, cx + 6, cy + 6, 2, outline=b, width=2)
        rr(cx - 2.5, cy - 2.5, cx + 2.5, cy + 2.5, 1, fill=b)
        for dd in (-4, 0, 4):
            linha(cx + dd, cy - 9, cx + dd, cy - 6)
            linha(cx + dd, cy + 6, cx + dd, cy + 9)
            linha(cx - 9, cy + dd, cx - 6, cy + dd)
            linha(cx + 6, cy + dd, cx + 9, cy + dd)
    elif sid == "desempenho":  # velocimetro
        arco(cx - 9, cy - 7, cx + 9, cy + 11, 0, 180,
             outline=b, width=2)
        linha(cx, cy + 2, cx + 6, cy - 4, w=2)
        oval(cx - 2, cy, cx + 2, cy + 4, fill=b)
    elif sid == "exe":  # janela com divisoria
        rr(cx - 9, cy - 8, cx + 9, cy + 8, 2, outline=b, width=2)
        linha(cx - 9, cy - 3, cx + 9, cy - 3)
        linha(cx - 3, cy - 3, cx - 3, cy + 8)
    elif sid == "apk":  # robozinho
        arco(cx - 7, cy - 6, cx + 7, cy + 8, 0, 180, fill=b)
        linha(cx - 5, cy - 7, cx - 8, cy - 10)
        linha(cx + 5, cy - 7, cx + 8, cy - 10)
        oval(cx - 4.5, cy - 3, cx - 1.5, cy, fill=cor_rgb)
        oval(cx + 1.5, cy - 3, cx + 4.5, cy, fill=cor_rgb)
        rr(cx - 7, cy + 2, cx + 7, cy + 9, 2, fill=b)
    elif sid == "ipa":  # celular
        rr(cx - 5, cy - 9, cx + 5, cy + 9, 3, outline=b, width=2)
        linha(cx - 2, cy + 6, cx + 2, cy + 6)
    elif sid == "atualizacoes":  # seta circular
        arco(cx - 8, cy - 8, cx + 8, cy + 8, 50, 300,
             outline=b, width=2)
        poligono([cx + 8, cy - 9, cx + 3, cy - 8, cx + 7,
                  cy - 3], b)
    elif sid == "exportar":  # caixa + seta pra cima
        linha(cx, cy - 9, cx, cy + 2, w=2)
        linha(cx - 4, cy - 5, cx, cy - 9, cx + 4, cy - 5)
        linha(cx - 8, cy + 1, cx - 8, cy + 8, cx + 8, cy + 8,
              cx + 8, cy + 1)
    elif sid == "lembretes":  # lista com pontinhos
        for dy in (-6, 0, 6):
            oval(cx - 9, cy + dy - 2, cx - 5, cy + dy + 2, fill=b)
            linha(cx - 2, cy + dy, cx + 9, cy + dy, w=2)
    elif sid == "relogio":  # relogio redondo
        oval(cx - 9, cy - 9, cx + 9, cy + 9, outline=b, width=2)
        linha(cx, cy, cx, cy - 6, w=2)
        linha(cx, cy, cx + 4, cy + 2, w=2)
    elif sid == "atalhos":  # losangos empilhados
        poligono([cx, cy - 10, cx + 8, cy - 4, cx, cy + 2,
                  cx - 8, cy - 4], b)
        linha(cx - 8, cy + 1, cx, cy + 7, cx + 8, cy + 1, w=2)
        linha(cx - 8, cy + 5, cx, cy + 11, cx + 8, cy + 5, w=2)
    elif sid == "calendario":  # folhinha com cabecalho
        rr(cx - 9, cy - 8, cx + 9, cy + 9, 3, outline=b, width=2)
        linha(cx - 9, cy - 2, cx + 9, cy - 2, w=2)
        linha(cx - 4, cy - 11, cx - 4, cy - 5, w=2)
        linha(cx + 4, cy - 11, cx + 4, cy - 5, w=2)
        oval(cx - 2, cy + 2, cx + 2, cy + 6, fill=b)
    elif sid == "muse":  # faisca de quatro pontas
        poligono([cx, cy - 10, cx + 2.5, cy - 2.5, cx + 10, cy,
                  cx + 2.5, cy + 2.5, cx, cy + 10, cx - 2.5, cy + 2.5,
                  cx - 10, cy, cx - 2.5, cy - 2.5], b)
    else:  # ponto generico
        oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=b)
    if fundo_branco:
        # app na lista: fundinho branco igual ao do iPad
        # (2026-12-24), tile colorido recuado dentro dele
        branco = Image.new("RGBA", (L, L), (0, 0, 0, 0))
        ImageDraw.Draw(branco).rounded_rectangle(
            [M * E, M * E, (M + 26) * E - 1, (M + 26) * E - 1],
            radius=7 * E, fill=(255, 255, 255, 255),
            outline=(205, 212, 224, 255), width=E)
        recuo = 3 * E
        branco.alpha_composite(
            img.resize((L - 2 * recuo, L - 2 * recuo),
                       Image.LANCZOS), (recuo, recuo))
        img = branco
    foto = ImageTk.PhotoImage(
        img.resize((30, 30), Image.LANCZOS))
    _ICONES_LATERAL[chave] = foto
    if not fundo_branco:
        _ICONES_LATERAL[("pil", sid, cor)] = img
    return foto


def _icone_secao(c, sid, cor, x, y, fundo_branco=False):
    """Icone da lateral igual ao Mac: tile 26x26 arredondado na
    cor da secao com glifo branco desenhado (sem emoji/inicial),
    em imagem suave com gradiente e sombra delicada."""
    try:
        foto = _img_icone_secao(sid, cor, fundo_branco)
    except Exception:
        from liquid import _rr
        _rr(c, x, y, x + 26, y + 26, 7, fill=cor, outline="")
        return
    c.create_image(x - 2, y - 2, anchor="nw", image=foto)


def _img_avatar_conta(cor_seta):
    """Avatar da conta (38x38) + setinha, desenhados em 4x:
    circulo com gradiente cinza, pessoa branca suave recortada
    no circulo e sombra delicada, igual aos Ajustes do MacBook.
    Devolve (avatar 42x42, seta 12x18)."""
    chave = ("avatar", cor_seta)
    if chave in _ICONES_LATERAL:
        return _ICONES_LATERAL[chave]
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
    E = 4
    L = 42 * E
    img = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    sombra = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse(
        [2 * E, 3 * E, 40 * E - 1, 41 * E - 1],
        fill=(20, 20, 40, 55))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(2 * E)))
    grad = Image.new("RGBA", (38 * E, 38 * E))
    dg = ImageDraw.Draw(grad)
    for yy in range(38 * E):
        t = yy / (38 * E - 1)
        dg.line([(0, yy), (38 * E, yy)],
                fill=_mistura((216, 216, 222), (178, 178, 188), t)
                + (255,))
    mascara = Image.new("L", (38 * E, 38 * E), 0)
    ImageDraw.Draw(mascara).ellipse(
        [0, 0, 38 * E - 1, 38 * E - 1], fill=255)
    pessoa = Image.new("RGBA", (38 * E, 38 * E), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pessoa)
    dp.ellipse([13 * E, 7 * E, 25 * E, 19 * E],
               fill=(255, 255, 255, 255))
    dp.pieslice([7 * E, 19 * E, 31 * E, 37 * E], 180, 360,
                fill=(255, 255, 255, 255))
    grad.alpha_composite(pessoa)
    img.paste(grad, (2 * E, 2 * E), mascara)
    d = ImageDraw.Draw(img)
    d.ellipse([2 * E, 2 * E, 40 * E - 1, 40 * E - 1],
              outline=(255, 255, 255, 70), width=E)
    avatar = ImageTk.PhotoImage(img.resize((42, 42), Image.LANCZOS))
    seta_img = Image.new("RGBA", (12 * E, 18 * E), (0, 0, 0, 0))
    ds2 = ImageDraw.Draw(seta_img)
    cor = _rgb(cor_seta) + (255,)
    ds2.line([(3 * E, 3 * E), (9 * E, 9 * E), (3 * E, 15 * E)],
             fill=cor, width=2 * E, joint="curve")
    for (px, py) in ((3 * E, 3 * E), (3 * E, 15 * E)):
        ds2.ellipse([px - E, py - E, px + E, py + E], fill=cor)
    seta = ImageTk.PhotoImage(
        seta_img.resize((12, 18), Image.LANCZOS))
    _ICONES_LATERAL[chave] = (avatar, seta)
    _ICONES_LATERAL[("pil-avatar", cor_seta)] = img
    return avatar, seta


def _linha_suave(d, pontos, cor, largura):
    """Linha com pontas/juncoes redondas (o line do PIL nao tem)."""
    d.line(pontos, fill=cor, width=largura, joint="curve")
    r = largura / 2
    for x, y in pontos:
        d.ellipse([x - r, y - r, x + r, y + r], fill=cor)


def _img_chevron(cor, fundo):
    """Chevron 14x18 desenhado em 4x e reduzido: traco
    antisserrilhado (antes linha do canvas, serrilhada)."""
    from PIL import Image, ImageDraw, ImageTk
    e = 4
    img = Image.new("RGB", (14 * e, 18 * e), _rgb(fundo))
    d = ImageDraw.Draw(img)
    _linha_suave(d, [(5 * e, 3.5 * e), (9.5 * e, 9 * e),
                     (5 * e, 14.5 * e)], _rgb(cor), round(1.8 * e))
    return ImageTk.PhotoImage(img.resize((14, 18), Image.LANCZOS))


def _img_popup(texto, txt, sub, fundo, escuro, fonte):
    """Botao popup 196x27 em imagem 4x reduzida: gradiente
    delicado, fio de luz no topo, sombra desfocada, texto e
    setinhas antisserrilhados (antes _rr do canvas com
    contorno duro de 1px e linhas serrilhadas)."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageTk
    e, larg, alt = 4, 196, 27
    img = Image.new("RGB", (larg * e, alt * e), _rgb(fundo))
    # sombra desfocada sob a pilula
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle(
        [1 * e, 2 * e, (larg - 1) * e - 1, (alt - 1) * e - 1],
        radius=7 * e, fill=(30, 30, 50, 46))
    img.paste(Image.alpha_composite(
        img.convert("RGBA"),
        sombra.filter(ImageFilter.GaussianBlur(1.2 * e))).convert("RGB"),
        (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    topo = (74, 74, 84) if escuro else (242, 242, 246)
    base = (56, 56, 66) if escuro else (229, 229, 236)
    # gradiente vertical recortado pela pilula
    pilula = Image.new("L", img.size, 0)
    ImageDraw.Draw(pilula).rounded_rectangle(
        [1 * e, 1 * e, (larg - 1) * e - 1, (alt - 2) * e - 1],
        radius=7 * e, fill=255)
    grad = Image.new("RGB", img.size)
    gd = ImageDraw.Draw(grad)
    for y in range(img.height):
        gd.line([(0, y), (img.width, y)],
                fill=_mistura(topo, base, y / max(img.height - 1, 1)))
    img.paste(grad, (0, 0), pilula)
    d = ImageDraw.Draw(img, "RGBA")
    # fio de luz no topo, sem contorno duro em volta
    d.rounded_rectangle(
        [1 * e, 1 * e, (larg - 1) * e - 1, (alt - 2) * e - 1],
        radius=7 * e, outline=(255, 255, 255, 90 if escuro else 160),
        width=e)
    # texto no mesmo corpo das linhas (Tk amplia a fonte)
    fonte_pil = None
    for fp in ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            fonte_pil = ImageFont.truetype(
                fp, round(fonte * 1.5) * e)
            break
        except Exception:
            pass
    if fonte_pil is not None:
        caixa = d.textbbox((0, 0), texto, font=fonte_pil)
        d.text((12 * e, (alt * e - (caixa[3] - caixa[1])) / 2
                - caixa[1]), texto, font=fonte_pil, fill=_rgb(txt))
    # setinhas cima/baixo desenhadas, sem glifo de fonte
    cor = _rgb(sub)
    _linha_suave(d, [(176 * e, 10.5 * e), (181 * e, 6 * e),
                     (186 * e, 10.5 * e)], cor, round(1.8 * e))
    _linha_suave(d, [(176 * e, 16.5 * e), (181 * e, 21 * e),
                     (186 * e, 16.5 * e)], cor, round(1.8 * e))
    return ImageTk.PhotoImage(
        img.resize((larg, alt), Image.LANCZOS))



_BUSCA_CACHE = {}


def _img_busca(larg, lado, sub, escuro, foco=False,
               acento="#0a84ff"):
    """Pilula de busca larg x 32 em imagem 4x reduzida, com
    cache (o Configure dispara varias vezes ao redimensionar).
    O centro fica na cor exata do fundo do Entry, pra nao
    aparecer a costura do retangulo do campo sobre a pilula."""
    from PIL import Image, ImageDraw, ImageFilter, ImageTk
    chave = (larg, lado, sub, escuro, foco, acento)
    if chave in _BUSCA_CACHE:
        return _BUSCA_CACHE[chave]
    e, alt = 4, 32
    img = Image.new("RGB", (larg * e, alt * e), _rgb(lado))
    # sombra suave sob a pilula
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle(
        [1 * e, 2 * e, (larg - 1) * e - 1, 31 * e - 1],
        radius=9 * e, fill=(30, 30, 50, 34 if not escuro else 70))
    img.paste(Image.alpha_composite(
        img.convert("RGBA"),
        sombra.filter(ImageFilter.GaussianBlur(1.1 * e))).convert("RGB"),
        (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    centro = (46, 46, 54) if escuro else (232, 232, 238)
    d.rounded_rectangle(
        [1 * e, 1 * e, (larg - 1) * e - 1, 31 * e - 1],
        radius=9 * e, fill=centro)
    # fio de luz no topo e sombra interna embaixo, sem contorno
    # duro em volta toda (so fora da area do Entry: y 4..28)
    d.rounded_rectangle(
        [1 * e, 1 * e, (larg - 1) * e - 1, 31 * e - 1],
        radius=9 * e,
        outline=(255, 255, 255, 70 if escuro else 150), width=e)
    d.line([(10 * e, 30.4 * e), ((larg - 10) * e, 30.4 * e)],
           fill=(0, 0, 0, 60 if escuro else 34), width=e)
    if foco:
        # anel azul de foco igual ao MacBook (antes clicar na
        # busca nao mostrava foco nenhum)
        d.rounded_rectangle(
            [1 * e, 1 * e, (larg - 1) * e - 1, 31 * e - 1],
            radius=9 * e, outline=_rgb(acento) + (255,),
            width=2 * e)
    # lupa desenhada: aro fino + cabo com pontas redondas
    cor = _rgb(sub)
    cx, cy, r = 15.5 * e, 15 * e, 5 * e
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=cor,
              width=round(1.7 * e))
    _linha_suave(d, [(19.3 * e, 18.8 * e), (23 * e, 22.5 * e)],
                 cor, round(1.7 * e))
    foto = ImageTk.PhotoImage(img.resize((larg, alt), Image.LANCZOS))
    _BUSCA_CACHE[chave] = foto
    return foto



_LINHAS_LATERAL_CACHE = {}


def _img_linha_lateral(w, sid, titulo, cor, ativa, hover, txt,
                       sub, lado, escuro, destaque="#0a84ff"):
    """Linha da lateral inteira em imagem 4x reduzida, com cache:
    selecao em gradiente delicado com fio de luz no topo, hover
    mais leve que a selecao, icone/avatar e texto
    antisserrilhados (antes selecao chapada e texto do canvas,
    serrilhados, e nenhum retorno ao passar o mouse), igual aos
    Ajustes do MacBook."""
    from PIL import Image, ImageDraw, ImageFont, ImageTk
    chave = (w, sid, ativa, hover, txt, sub, lado, escuro, destaque)
    if chave in _LINHAS_LATERAL_CACHE:
        return _LINHAS_LATERAL_CACHE[chave]
    e = 4
    conta = sid == "conta"
    h = 62 if conta else 38
    img = Image.new("RGB", (w * e, h * e), _rgb(lado))
    if ativa or hover:
        if escuro:
            # selecao tingida com a cor de destaque, como no
            # MacBook (antes era cinza fixo pra qualquer cor)
            topo, base = ((_mistura(_rgb(destaque), (30, 30, 36), 0.62),
                           _mistura(_rgb(destaque), (30, 30, 36), 0.72))
                          if ativa else ((49, 49, 57), (43, 43, 51)))
        else:
            topo, base = ((_mistura(_rgb(destaque), (255, 255, 255), 0.80),
                           _mistura(_rgb(destaque), (255, 255, 255), 0.68))
                          if ativa
                          else ((238, 238, 244), (232, 232, 239)))
        x1, y1, x2, y2, r = ((4, 3, w - 4, 59, 12) if conta
                             else (6, 3, w - 6, 35, 10))
        mascara = Image.new("L", img.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            [x1 * e, y1 * e, x2 * e - 1, y2 * e - 1],
            radius=r * e, fill=255)
        grad = Image.new("RGB", img.size)
        gd = ImageDraw.Draw(grad)
        for y in range(img.height):
            gd.line([(0, y), (img.width, y)],
                    fill=_mistura(topo, base,
                                  y / max(img.height - 1, 1)))
        img.paste(grad, (0, 0), mascara)
        d = ImageDraw.Draw(img, "RGBA")
        # fio de luz delicado no topo da selecao, sem contorno duro
        d.line([((x1 + r) * e, (y1 + 0.6) * e),
                ((x2 - r) * e, (y1 + 0.6) * e)],
               fill=(255, 255, 255, 90 if escuro else 150), width=e)
    d = ImageDraw.Draw(img, "RGBA")

    def fonte(arquivo, px):
        for fp in ("/usr/share/fonts/truetype/noto/" + arquivo,
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            try:
                return ImageFont.truetype(fp, px * e)
            except Exception:
                pass
        return None

    def texto(x, centro_y, conteudo, fnt, cor_txt):
        if fnt is None:
            return
        caixa = d.textbbox((0, 0), conteudo, font=fnt)
        d.text((x * e, centro_y * e
                - (caixa[3] - caixa[1]) / 2 - caixa[1]),
               conteudo, font=fnt, fill=_rgb(cor_txt))

    if conta:
        _img_avatar_conta(sub)
        avatar = _ICONES_LATERAL.get(("pil-avatar", sub))
        if avatar is not None:
            img.paste(avatar, (10 * e, 10 * e), avatar)
        d = ImageDraw.Draw(img, "RGBA")
        texto(62, 22, titulo,
              fonte("NotoSans-SemiBold.ttf", 18), txt)
        texto(62, 42, "Conta do Retrô",
              fonte("NotoSans-Regular.ttf", 14), sub)
        _linha_suave(d, [((w - 18) * e, 25 * e),
                         ((w - 12) * e, 31 * e),
                         ((w - 18) * e, 37 * e)],
                     _rgb(sub), round(1.8 * e))
    else:
        _img_icone_secao(sid, cor)
        icone = _ICONES_LATERAL.get(("pil", sid, cor))
        if icone is not None:
            img.paste(icone, (12 * e, 4 * e), icone)
        d = ImageDraw.Draw(img, "RGBA")
        px = 15 if len(titulo) > 21 else 17
        texto(52, 19, titulo,
              fonte("NotoSans-SemiBold.ttf" if ativa
                    else "NotoSans-Regular.ttf", px), txt)
    foto = ImageTk.PhotoImage(img.resize((w, h), Image.LANCZOS))
    _LINHAS_LATERAL_CACHE[chave] = foto
    return foto


# --- painel principal em imagem 4x reduzida (2026-12-19) ---
# Titulo, cabecalhos de secao, linhas de informacao/navegacao,
# textos, rotulos de toggle/popup e divisorias eram Labels/
# Frames do Tk: texto serrilhado e divisoria dura de ponta a
# ponta, destoando da lateral ja suave. Agora sao desenhados
# em 4x com cache por largura/estado: texto antisserrilhado
# com pesos do MacBook, reticencias medidas na fonte, hover
# delicado nas linhas clicaveis e divisoria que some nas
# pontas. Alturas e alinhamentos nao mudam.
_PAINEL_CACHE = {}
_FONTES_PAINEL = {}


def _fonte_painel(peso, px):
    chave = (peso, px)
    if chave not in _FONTES_PAINEL:
        from PIL import ImageFont
        fonte = None
        for fp in ("/usr/share/fonts/truetype/noto/NotoSans-"
                   + peso + ".ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            try:
                fonte = ImageFont.truetype(fp, px)
                break
            except Exception:
                pass
        _FONTES_PAINEL[chave] = fonte
    return _FONTES_PAINEL[chave]


def _texto_painel(d, x, centro_y, conteudo, fonte, cor,
                  ancora="l"):
    if fonte is None:
        return 0
    caixa = d.textbbox((0, 0), conteudo, font=fonte)
    larg = caixa[2] - caixa[0]
    if ancora == "r":
        x -= larg
    elif ancora == "c":
        x -= larg / 2
    d.text((x - caixa[0], centro_y - (caixa[3] - caixa[1]) / 2
            - caixa[1]), conteudo, font=fonte, fill=_rgb(cor))
    return larg


def _reticencias(d, conteudo, fonte, maximo):
    if fonte is None or d.textbbox(
            (0, 0), conteudo, font=fonte)[2] <= maximo:
        return conteudo
    while conteudo and d.textbbox(
            (0, 0), conteudo + "…", font=fonte)[2] > maximo:
        conteudo = conteudo[:-1].rstrip()
    return conteudo + "…"


def _quebrar(d, conteudo, fonte, maximo):
    linhas, atual = [], ""
    for palavra in str(conteudo).split():
        teste = (atual + " " + palavra).strip()
        if atual and fonte is not None and d.textbbox(
                (0, 0), teste, font=fonte)[2] > maximo:
            linhas.append(atual)
            atual = palavra
        else:
            atual = teste
    if atual:
        linhas.append(atual)
    return linhas or [""]


def _foto_painel(chave, desenhar):
    # guarda a imagem PIL e cria a foto Tk nova a cada uso:
    # cachear a PhotoImage e limpar o cache apagava linhas
    # ja desenhadas na tela (pagina recarregada ficava em branco)
    if chave not in _PAINEL_CACHE:
        if len(_PAINEL_CACHE) > 500:
            _PAINEL_CACHE.clear()
        _PAINEL_CACHE[chave] = desenhar()
    from PIL import ImageTk
    return ImageTk.PhotoImage(_PAINEL_CACHE[chave])


def _img_cabecalho(w, titulo, subtitulo, txt, sub, bg, fonte):
    alt = 82 if subtitulo else 54
    chave = ("cabecalho", w, titulo, subtitulo, txt, sub, bg,
             fonte)

    def desenhar():
        from PIL import Image, ImageDraw
        e = 4
        img = Image.new("RGB", (w * e, alt * e), _rgb(bg))
        d = ImageDraw.Draw(img, "RGBA")
        _texto_painel(d, 0, 22 * e, titulo,
                      _fonte_painel("SemiBold", 32 * e), txt)
        if subtitulo:
            fnt = _fonte_painel("Regular",
                                round(fonte * 1.5) * e)
            _texto_painel(
                d, 0, 58 * e,
                _reticencias(d, subtitulo, fnt, (w - 8) * e),
                fnt, sub)
        return img.resize((w, alt), Image.LANCZOS)

    return _foto_painel(chave, desenhar), alt


def _img_secao(w, titulo, txt, bg):
    chave = ("secao", w, titulo, txt, bg)

    def desenhar():
        from PIL import Image, ImageDraw
        e = 4
        img = Image.new("RGB", (w * e, 24 * e), _rgb(bg))
        d = ImageDraw.Draw(img, "RGBA")
        _texto_painel(d, 14 * e, 12 * e, titulo,
                      _fonte_painel("SemiBold", 19 * e), txt)
        return img.resize((w, 24), Image.LANCZOS)

    return _foto_painel(chave, desenhar)


def _img_linha(w, nome, valor, txt, cor_valor, card, fonte,
               hover=False, chevron=False, sub=""):
    chave = ("linha", w, nome, valor, txt, cor_valor, card,
             fonte, hover, chevron, sub)

    def desenhar():
        from PIL import Image, ImageDraw
        e = 4
        img = Image.new("RGB", (w * e, 30 * e), _rgb(card))
        d = ImageDraw.Draw(img, "RGBA")
        if hover:
            claro = _rgb(card)[0] > 140
            d.rounded_rectangle(
                [0, 1 * e, w * e - 1, 29 * e - 1], radius=8 * e,
                fill=(245, 245, 248) if claro else (56, 56, 64))
        fnt = _fonte_painel("Regular", round(fonte * 1.5) * e)
        direita = (w - 26) * e if chevron else (w - 6) * e
        larg_valor = 0
        if valor:
            texto_valor = _reticencias(d, str(valor), fnt,
                                       (w - 220) * e)
            larg_valor = _texto_painel(d, direita, 15 * e,
                                       texto_valor, fnt,
                                       cor_valor, "r")
        _texto_painel(
            d, 6 * e, 15 * e,
            _reticencias(d, nome, fnt,
                         direita - larg_valor - 30 * e),
            fnt, txt)
        if chevron:
            _linha_suave(d, [((w - 15) * e, 9 * e),
                             ((w - 10) * e, 15 * e),
                             ((w - 15) * e, 21 * e)],
                         _rgb(sub), round(1.8 * e))
        return img.resize((w, 30), Image.LANCZOS)

    return _foto_painel(chave, desenhar)


def _caminho_icone_app(icone):
    # Icon= do .desktop pode ser caminho ou so o nome do tema;
    # procura nos lugares de sempre, preferindo tamanho grande
    # (a linha e desenhada em 4x). SVG fica de fora: a PIL nao
    # abre, e o desenho generico e melhor que icone quebrado.
    if not icone:
        return ""
    icone = os.path.expanduser(str(icone).strip())
    if "/" in icone:
        return icone if os.path.isfile(icone) else ""
    import glob as _glob
    bases = [os.path.expanduser("~/.local/share/icons"),
             "/usr/local/share/icons", "/usr/share/icons"]
    padroes = []
    for base in bases:
        for tam in ("128x128", "256x256", "64x64", "48x48",
                    "32x32"):
            padroes.append(os.path.join(
                base, "*", tam, "apps", icone + ".png"))
        padroes.append(os.path.join(
            base, "*", "apps", "128", icone + ".png"))
        padroes.append(os.path.join(
            base, "*", "apps", icone + ".png"))
    padroes.append("/usr/share/pixmaps/" + icone + ".png")
    padroes.append("/usr/share/pixmaps/" + icone + ".xpm")
    for padrao in padroes:
        achados = sorted(_glob.glob(padrao))
        if achados:
            return achados[0]
    return ""


def _img_linha_app(w, nome, icone, txt, card, fonte):
    # linha da lista de Apps: icone certo no fundinho branco
    # igual ao do iPad (tile 32, raio 9), nome alinhado depois
    # dele; sem icone resolvivel, grade de pontos desenhada
    # (sem inicial nem emoji)
    chave = ("linha-app", w, nome, icone, txt, card, fonte)

    def desenhar():
        from PIL import Image, ImageDraw
        e = 4
        img = Image.new("RGB", (w * e, 44 * e), _rgb(card))
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle(
            [6 * e, 6 * e, 38 * e - 1, 38 * e - 1],
            radius=9 * e, fill=(255, 255, 255),
            outline=(227, 227, 234), width=e)
        desenhado = False
        if icone:
            try:
                arte = Image.open(icone).convert("RGBA")
                arte.thumbnail((26 * e, 26 * e), Image.LANCZOS)
                img.paste(arte, (22 * e - arte.width // 2,
                                 22 * e - arte.height // 2), arte)
                desenhado = True
            except Exception:
                pass
        if not desenhado:
            d = ImageDraw.Draw(img, "RGBA")
            for dx in (-5, 5):
                for dy in (-5, 5):
                    cx, cy = (22 + dx) * e, (22 + dy) * e
                    d.ellipse([cx - 3 * e, cy - 3 * e,
                               cx + 3 * e, cy + 3 * e],
                              fill=(142, 142, 147))
        fnt = _fonte_painel("Regular", round(fonte * 1.5) * e)
        _texto_painel(d, 50 * e, 22 * e,
                      _reticencias(d, nome, fnt, (w - 62) * e),
                      fnt, txt)
        return img.resize((w, 44), Image.LANCZOS)

    return _foto_painel(chave, desenhar)


def _img_divisoria(w, borda, card):
    chave = ("divisoria", w, borda, card)

    def desenhar():
        from PIL import Image
        e = 4
        img = Image.new("RGB", (w * e, e), _rgb(card))
        cor, fundo = _rgb(borda), _rgb(card)
        px = img.load()
        for x in range(w * e):
            # some nas pontas em vez de encostar dura na borda
            t = min(1.0, x / (26 * e), (w * e - x) / (26 * e))
            mistura = tuple(round(fundo[i] + (cor[i] - fundo[i])
                                  * t) for i in range(3))
            for y in range(e):
                px[x, y] = mistura
        return img.resize((w, 1), Image.LANCZOS)

    return _foto_painel(chave, desenhar)


def _img_texto_longo(w, texto, cor, card, fonte, negrito=False):
    e = 4
    from PIL import Image, ImageDraw
    fnt = _fonte_painel("SemiBold" if negrito else "Regular",
                        round(fonte * 1.5) * e)
    medidor = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    linhas = _quebrar(medidor, texto, fnt, max(w - 4, 40) * e)
    alt = len(linhas) * 24 + 6
    chave = ("texto", w, texto, cor, card, fonte, negrito)

    def desenhar():
        img = Image.new("RGB", (w * e, alt * e), _rgb(card))
        d = ImageDraw.Draw(img, "RGBA")
        for i, linha in enumerate(linhas):
            _texto_painel(d, 0, (15 + i * 24) * e, linha, fnt,
                          cor)
        return img.resize((w, alt), Image.LANCZOS)

    return _foto_painel(chave, desenhar), alt


def _img_status_update(w, texto, cor_ponto, sub, card, fonte):
    # estado da verificacao: ponto colorido + texto quebrando
    # na largura toda do cartao, desenhado em 4x (antes era um
    # Label cru do Tk com wraplength fixo de 590px: no zoom o
    # texto virava uma coluna estreita com um vao a direita)
    e = 4
    from PIL import Image, ImageDraw
    fnt = _fonte_painel("Regular", round(fonte * 1.5) * e)
    medidor = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    linhas = _quebrar(medidor, texto, fnt,
                      max(w - 26, 40) * e)
    alt = len(linhas) * 24 + 6
    chave = ("status-update", w, texto, cor_ponto, sub, card,
             fonte)

    def desenhar():
        img = Image.new("RGB", (w * e, alt * e), _rgb(card))
        d = ImageDraw.Draw(img, "RGBA")
        # halo delicado + ponto, alinhado a primeira linha
        cx, cy = 7 * e, 15 * e
        r, g, b = _rgb(cor_ponto)
        d.ellipse([cx - 8 * e, cy - 8 * e, cx + 8 * e,
                   cy + 8 * e], fill=(r, g, b, 42))
        d.ellipse([cx - 4.5 * e, cy - 4.5 * e, cx + 4.5 * e,
                   cy + 4.5 * e], fill=(r, g, b, 255))
        for i, linha in enumerate(linhas):
            _texto_painel(d, 22 * e, (15 + i * 24) * e, linha,
                          fnt, sub)
        return img.resize((w, alt), Image.LANCZOS)

    return _foto_painel(chave, desenhar), alt


def _img_rotulo_toggle(w, nome, desc, txt, sub, card, fonte):
    e = 4
    from PIL import Image, ImageDraw
    fnt = _fonte_painel("Regular", round(fonte * 1.5) * e)
    fnt_desc = _fonte_painel("Regular", 15 * e)
    medidor = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    linhas = _quebrar(medidor, desc, fnt_desc,
                      max(w - 4, 40) * e) if desc else []
    alt = 32 + len(linhas) * 20 if linhas else 30
    chave = ("toggle", w, nome, desc, txt, sub, card, fonte)

    def desenhar():
        img = Image.new("RGB", (w * e, alt * e), _rgb(card))
        d = ImageDraw.Draw(img, "RGBA")
        _texto_painel(
            d, 0, 15 * e,
            _reticencias(d, nome, fnt, (w - 4) * e), fnt, txt)
        for i, linha in enumerate(linhas):
            _texto_painel(d, 0, (42 + i * 20) * e, linha,
                          fnt_desc, sub)
        return img.resize((w, alt), Image.LANCZOS)

    return _foto_painel(chave, desenhar), alt


class Ajustes(tk.Tk):
    def __init__(self, inicial=False, abrir_fifa=False, abrir_atualizacoes=False, pagina=None):
        super().__init__(className="liquid-ajustes")
        try: tema_tk(self)
        except Exception: pass
        self.cfg = ler_config()
        self.inicial = inicial
        escuro = self.cfg.get("aparencia") == "escuro"
        self.BG = "#16161a" if escuro else "#f2f2f7"
        self.CARD = "#2c2c2e" if escuro else "#ffffff"
        self.LADO = "#1f1f24" if escuro else "#f1f1f6"
        self.TXT = "#f5f5f7" if escuro else "#1d1d1f"
        self.SUB = "#aeaeb2" if escuro else "#6e6e73"
        self.BORDA = "#3a3a42" if escuro else "#e4e4ee"
        self.AZUL = cor_destaque(self.cfg)
        self.fonte = int(self.cfg.get("tamanho_texto", 12))
        self.title("Configuração Inicial" if inicial else "Ajustes")
        self.configure(bg=self.BG, cursor="arrow")
        self.geometry("1240x864")
        self.minsize(1080, 680)
        try:
            from macbook import flutuar_arredondado
            flutuar_arredondado(self, w=1240, h=864)
        except Exception:
            pass
        self.resizable(True, True)  # semaforo: verde de maximizar ativo
        self._montar_lateral()
        tk.Frame(self, bg=self.BORDA, width=1).pack(side="left", fill="y")
        self.container = tk.Frame(self, bg=self.BG, cursor="arrow")
        self.container.pack(side="left", fill="both", expand=True)
        self.paginas = {}
        inicial_pagina = pagina or ("game" if abrir_fifa else
                                    "atualizacoes" if abrir_atualizacoes else "geral")
        self.mostrar(inicial_pagina)
        self.after(1200, self._vigiar_biblioteca)
        self._ponte_assinatura = self._assinatura_ponte()
        self.after(2000, self._vigiar_ponte)

    def _assinatura_ponte(self):
        # leve: so os arquivos de estado da ponte, sem subprocesso
        partes = []
        base = os.path.expanduser(
            "~/.local/share/computador-retro/")
        for nome in ("ponte-estado.json", "ponte-aparelhos.json"):
            try:
                with open(base + nome, encoding="utf-8") as f:
                    dados = json.load(f)
                if nome.startswith("ponte-estado"):
                    baix = (dados.get("baixados") or [{}])[0]
                    aviso = dados.get("ultimo_aviso") or {}
                    lemb = dados.get("ultimo_lembrete") or {}
                    nota = dados.get("ultima_nota") or {}
                    evento = dados.get("ultimo_evento") or {}
                    partes.append((dados.get("ligado"),
                                   dados.get("codigo"),
                                   baix.get("nome"),
                                   baix.get("quando"),
                                   aviso.get("titulo"),
                                   aviso.get("quando"),
                                   lemb.get("descricao"),
                                   lemb.get("quando"),
                                   nota.get("descricao"),
                                   nota.get("quando"),
                                   evento.get("descricao"),
                                   evento.get("quando")))
                else:
                    partes.append(tuple(sorted(dados)))
            except Exception:
                partes.append(None)
        return tuple(partes)

    def _vigiar_ponte(self):
        # pareou/esqueceu fora dos Ajustes: a lista de aparelhos
        # lembrados atualiza sozinha, sem reabrir a janela
        try:
            assinatura = self._assinatura_ponte()
            if assinatura != getattr(self, "_ponte_assinatura", None):
                self._ponte_assinatura = assinatura
                if getattr(self, "_linha_atual", None) == "airdrop":
                    self._recarregar_airdrop()
                else:
                    pagina = self.paginas.pop("airdrop", None)
                    if pagina is not None:
                        pagina.destroy()
        except Exception:
            pass
        self.after(2000, self._vigiar_ponte)

    def _vigiar_biblioteca(self):
        # religar pelo aviso da Biblioteca (fora dos Ajustes) tem
        # que virar o interruptor aqui tambem, sem reabrir a janela
        try:
            fresco = ler_config()
            if (fresco.get("biblioteca_apps", True) is not False) != \
                    (self.cfg.get("biblioteca_apps", True) is not False):
                self.cfg["biblioteca_apps"] = fresco.get(
                    "biblioteca_apps", True)
                pagina = self.paginas.pop("inicio", None)
                if pagina is not None:
                    pagina.destroy()
                    if getattr(self, "_linha_atual", None) == "inicio":
                        self.mostrar("inicio")
        except Exception:
            pass
        self.after(1200, self._vigiar_biblioteca)

    # ---------- lateral ----------
    def _montar_lateral(self):
        lado = tk.Frame(self, bg=self.LADO, width=272,
                        cursor="arrow")
        lado.pack(side="left", fill="y"); lado.pack_propagate(False)
        # semaforo MacBook no topo da lateral (fechar/minimizar/zoom)
        if semaforo is not None:
            def _zoom():
                from macbook import alternar_zoom
                alternar_zoom(self)
            semaforo(lado, self.LADO, ao_fechar=self.destroy,
                     ao_minimizar=self.iconify,
                     ao_maximizar=_zoom).pack(anchor="w", padx=16,
                                              pady=(16, 6))
        # sem titulo grande na lateral: igual aos Ajustes do
        # MacBook, e semaforo, busca, conta e a lista de secoes
        busca_fundo = tk.Canvas(lado, height=32, bg=self.LADO,
                                highlightthickness=0, bd=0,
                                cursor="xterm")
        busca_fundo.pack(fill="x", padx=14, pady=(6, 12))
        self.busca = tk.Entry(
            busca_fundo, font=("Noto Sans", 12), relief="flat",
            bg="#2e2e36" if _escuro(self) else "#e8e8ee", fg=self.SUB,
                              insertbackground=self.TXT, bd=0,
                              highlightthickness=0, cursor="xterm")
        self.busca.insert(0, "Buscar")
        self._busca_focada = False
        def _desenhar_busca(e=None):
            # pilula + lupa + campo, redesenhados juntos (delete apaga tudo)
            larg = busca_fundo.winfo_width()
            if larg < 80:
                return
            busca_fundo.delete("all")
            busca_fundo._foto = _img_busca(
                larg, self.LADO, self.SUB, _escuro(self),
                foco=self._busca_focada, acento=self.AZUL)
            busca_fundo.create_image(0, 0, anchor="nw",
                                     image=busca_fundo._foto)
            busca_fundo.create_window(30, 16, window=self.busca,
                                      anchor="w", width=max(larg - 42, 60),
                                      height=24)
        busca_fundo.bind("<Configure>", _desenhar_busca)
        def _foco_busca(_e=None):
            self._busca_focada = True
            if self.busca.get() == "Buscar":
                self.busca.delete(0, "end")
                self.busca.config(fg=self.TXT)
            _desenhar_busca()
        def _saiu_busca(_e=None):
            self._busca_focada = False
            if not self.busca.get().strip():
                self.busca.delete(0, "end")
                self.busca.insert(0, "Buscar")
                self.busca.config(fg=self.SUB)
                self._filtrar()
            _desenhar_busca()
        self.busca.bind("<FocusIn>", _foco_busca)
        self.busca.bind("<FocusOut>", _saiu_busca)
        # sem gerenciador de janelas o clique sozinho nao entrega
        # o teclado: a janela foca primeiro, o campo depois
        # (antes digitar "papel" nao entrava e o placeholder
        # sumia deixando o campo vazio), igual as Notas
        def _clicou_busca(_e=None):
            self.focus_force()
            self.busca.after(10, self.busca.focus_force)
        self.busca.bind("<Button-1>", _clicou_busca, add="+")
        busca_fundo.bind("<Button-1>", _clicou_busca)
        self.busca.bind("<KeyRelease>", lambda e: self._filtrar())
        # Ctrl+F / Cmd+F vai direto pra busca dos Ajustes (selecionando
        # o texto que ja estiver la), Esc limpa e o placeholder
        # "Buscar" volta na hora, cinza, igual aos Ajustes do MacBook
        # e aos outros apps (Notas/Arquivos/Galeria ja tinham).
        def _focar_busca_ajustes(_e=None):
            self.focus_force()
            self.busca.focus_set()
            self.busca.after(10, self.busca.focus_force)
            if self.busca.get() not in ("", "Buscar"):
                self.busca.selection_range(0, "end")
                self.busca.icursor("end")
            return "break"
        def _esc_busca_ajustes(_e=None):
            self.busca.delete(0, "end")
            self.busca.insert(0, "Buscar")
            self.busca.config(fg=self.SUB)
            self._filtrar()
            self.focus_set()
            return "break"
        self.busca.bind("<Escape>", _esc_busca_ajustes)
        for _seq in ("<Control-f>", "<Command-f>"):
            self.bind(_seq, _focar_busca_ajustes)
        tela = tk.Canvas(lado, bg=self.LADO, highlightthickness=0,
                         width=272, cursor="arrow")
        barra = tk.Scrollbar(lado, orient="vertical", command=tela.yview)
        self.lista = tk.Frame(tela, bg=self.LADO)
        _janela_lista = tela.create_window(
            (0, 0), window=self.lista, anchor="nw", width=272)
        # scrollregion so da lista (o fade abaixo nao entra na conta)
        self.lista.bind(
            "<Configure>",
            lambda e: tela.configure(
                scrollregion=tela.bbox(_janela_lista)))
        # fade no rodape da lateral: a lista dissolve em vez de
        # cortar o ultimo item no meio na borda da janela, igual
        # aos Ajustes do MacBook. O gradiente com alfa e desenhado
        # DENTRO do canvas de cada linha que cruza o rodape (um
        # widget por cima teria fundo opaco e viraria faixa
        # solida; item do canvas da lista fica atras da janela
        # embutida). Some sozinho quando a lista chega ao fim.
        self._fade_grad = None
        self._fade_refs = []
        self._fade_fim = 0.0
        try:
            from PIL import Image
            _rgb = tuple(int(self.LADO[i:i + 2], 16) for i in (1, 3, 5))
            _grad = Image.new("RGBA", (272, 44))
            for _y in range(44):
                _alfa = int(255 * (_y / 43) ** 1.5)
                for _x in range(272):
                    _grad.putpixel((_x, _y), _rgb + (_alfa,))
            self._fade_grad = _grad
        except Exception:
            self._fade_grad = None
        def _aplicar_fade():
            if self._fade_grad is None or not getattr(
                    self, "linhas", None):
                return
            try:
                from PIL import ImageTk
                vh = tela.winfo_height()
                if vh < 120:
                    return
                topo = tela.canvasy(0)
                refs = []
                for linha in self.linhas.values():
                    velho = getattr(linha, "_fade_item", None)
                    if velho is not None:
                        linha.delete(velho)
                        linha._fade_item = None
                    if self._fade_fim >= 0.999:
                        continue
                    if linha.winfo_manager() != "pack":
                        continue
                    y0 = linha.winfo_y() - topo
                    y1 = y0 + linha.winfo_height()
                    if y1 <= vh - 44 or y0 >= vh:
                        continue
                    # canvasy devolve float: int() senao o resize
                    # do gradiente levanta TypeError e o fade some
                    fy = int(max(0, vh - 44 - y0))
                    desloc = int(max(0, y0 - (vh - 44)))
                    alt = int(min(linha.winfo_height() - fy,
                                  44 - desloc))
                    if alt <= 0:
                        continue
                    larg = linha.winfo_width()
                    recorte = self._fade_grad.crop(
                        (10, desloc, 10 + larg, 44)).resize(
                            (larg, alt))
                    img = ImageTk.PhotoImage(recorte)
                    refs.append(img)
                    linha._fade_item = linha.create_image(
                        0, fy, anchor="nw", image=img)
                self._fade_refs = refs
            except Exception:
                pass
        self._aplicar_fade_lateral = _aplicar_fade
        # indicador fino de rolagem recuado dos cantos (antes
        # nao havia sinal nenhum de que a lateral rolava)
        _indicador_lateral = tk.Frame(
            tela, bg="#b9b9c0" if not _escuro(self) else "#55555c",
            width=4, cursor="arrow")
        def _rolou_lateral(inicio, fim):
            barra.set(inicio, fim)
            try:
                ini, f = float(inicio), float(fim)
                vh = tela.winfo_height()
                if vh > 60 and f - ini < 0.999:
                    alt = max(36, (vh - 16) * (f - ini))
                    y0 = 8 + (vh - 16 - alt) * (
                        ini / max(1.0 - (f - ini), 0.001))
                    _indicador_lateral.place(x=263, y=y0, width=4,
                                             height=alt)
                    _indicador_lateral.lift()
                else:
                    _indicador_lateral.place_forget()
            except Exception:
                pass
            try:
                self._fade_fim = float(fim)
            except Exception:
                self._fade_fim = 0.0
            _aplicar_fade()
        tela.configure(yscrollcommand=_rolou_lateral)
        tela.bind("<Configure>", lambda e: _aplicar_fade())
        # sem barra visivel: igual ao Mac, a lateral rola na
        # roda do mouse e nas setas, sem a faixa cinza do Linux
        tela.pack(side="left", fill="both", expand=True)
        self._tela_lateral = tela
        # setas sobem/descem pela lateral, igual aos Ajustes do MacBook;
        # PageUp/PageDown pulam uma pagina de secoes e Home/End vao
        # pra primeira/ultima secao, com a lateral rolando junto
        self.bind("<Up>", lambda e: self._mover_secao(-1))
        self.bind("<Down>", lambda e: self._mover_secao(1))
        self.bind("<Prior>", lambda e: self._mover_secao(-10))
        self.bind("<Next>", lambda e: self._mover_secao(10))
        self.bind("<Home>", lambda e: self._extremo_secao(False))
        self.bind("<End>", lambda e: self._extremo_secao(True))
        def _rolar_lateral(e, passo):
            # so com o mouse sobre a lateral: a rodinha no painel
            # principal nao pode arrastar a lista junto
            try:
                x0 = lado.winfo_rootx()
                if not (x0 <= e.x_root < x0 + lado.winfo_width()):
                    return
            except Exception:
                pass
            # nao despenca alem do topo/fim (rolar pra cima no
            # topo empurrava a lista pra baixo deixando vazio)
            ini, fim = tela.yview()
            if (passo < 0 and ini <= 0.001) or \
                    (passo > 0 and fim >= 0.999):
                return
            tela.yview_scroll(passo, "units")
            if tela.yview()[0] < 0:
                tela.yview_moveto(0)
        tela.bind_all("<Button-4>", lambda e: _rolar_lateral(e, -2))
        tela.bind_all("<Button-5>", lambda e: _rolar_lateral(e, 2))
        tela.bind_all("<MouseWheel>",
                      lambda e: _rolar_lateral(
                          e, int(-e.delta / 120) * 2 or
                          (-2 if e.delta > 0 else 2)))
        self.linhas = {}
        self._linha_atual = None
        # grupos da lateral igual ao Mac: conta sozinha, rede,
        # sistema, avisos/foco/codigo, jogos/apps e o resto --
        # separador fino entre um grupo e outro
        self._separadores = {}
        for sid, titulo, cor, _desc in SECOES:
            if sid in ("wifi", "geral", "notificacoes", "game",
                       "atualizacoes"):
                sep = tk.Frame(self.lista, bg=self.BORDA, height=1)
                sep.pack(fill="x", padx=(24, 16), pady=(8, 8))
                self._separadores[sid] = sep
            linha = tk.Canvas(self.lista,
                              height=62 if sid == "conta" else 38,
                              bg=self.LADO,
                              highlightthickness=0, bd=0, cursor="hand2")
            linha.pack(fill="x", padx=8, pady=0)
            linha._sid, linha._titulo, linha._cor = sid, titulo, cor
            linha.bind("<Button-1>", lambda e, s=sid: self.mostrar(s))
            linha.bind("<Button-3>",
                       lambda e, s=sid: self._menu_secao(e, s))
            linha.bind("<Enter>",
                       lambda e, l=linha: self._desenhar_linha(l, True))
            linha.bind("<Leave>",
                       lambda e, l=linha: self._desenhar_linha(l))
            linha.bind("<Configure>", lambda e, l=linha: self._desenhar_linha(l))
            self.linhas[sid] = linha
            if sid == "conta":
                # Favoritos logo abaixo da conta, igual a lateral
                # do Finder/Ajustes: secao fixada com o botao
                # direito aparece aqui e continua no lugar dela
                # na lista. Sem favorito, o bloco some (altura 0).
                self._fav_bloco = tk.Frame(self.lista, bg=self.LADO)
                self._fav_bloco.pack(fill="x", pady=0)
                self._fav_linhas = {}
                self._montar_favoritos()
        # busca sem nenhum resultado: aviso na lateral (antes ficava
        # um vazio sem explicacao), igual aos Ajustes do MacBook
        self._sem_resultado = tk.Label(
            self.lista, text="Nenhum ajuste encontrado.\n"
                             "Tente outra palavra ou Esc pra limpar.",
            bg=self.LADO, fg=self.SUB, font=("Noto Sans", 11),
            justify="center", wraplength=240)
        # Enter na busca abre a melhor secao encontrada: quem casa
        # no titulo ganha de quem so casa na descricao
        def _enter_busca(_e=None):
            termo = sem_acento(self.busca.get().strip())
            visiveis = [s for s in SECOES
                        if self.linhas[s[0]].winfo_manager() == "pack"]
            if visiveis:
                melhor = next(
                    (s for s in visiveis
                     if termo and termo in sem_acento(s[1])),
                    visiveis[0])
                self.mostrar(melhor[0])
                self.focus_set()
            return "break"
        self.busca.bind("<Return>", _enter_busca)
        self.busca.bind("<KP_Enter>", _enter_busca)
        self.busca.bind("<Button-3>", self._menu_busca)
        # botao direito no painel principal: menu dos Ajustes
        # (nas linhas da lateral e na busca valem os menus
        # proprios, que devolvem "break" antes deste)
        self.bind_all("<Button-3>", self._menu_painel_direito)

    # ---------- favoritos + menu de botao direito ----------
    def _favoritos(self):
        validos = [s[0] for s in SECOES if s[0] != "conta"]
        favs = self.cfg.get("ajustes_favoritos") or []
        return [f for f in favs if f in validos]

    def _montar_favoritos(self):
        for filho in self._fav_bloco.winfo_children():
            filho.destroy()
        self._fav_linhas = {}
        favs = self._favoritos()
        if not favs:
            return
        tk.Label(self._fav_bloco, text="Favoritos", bg=self.LADO,
                 fg=self.SUB, font=("Noto Sans", 11, "bold"),
                 anchor="w").pack(fill="x", padx=20, pady=(10, 2))
        dados = {s[0]: s for s in SECOES}
        for sid in favs:
            _sid, titulo, cor, _desc = dados[sid]
            linha = tk.Canvas(self._fav_bloco, height=38,
                              bg=self.LADO, highlightthickness=0,
                              bd=0, cursor="hand2")
            linha.pack(fill="x", padx=8, pady=0)
            linha._sid, linha._titulo, linha._cor = sid, titulo, cor
            linha.bind("<Button-1>",
                       lambda e, s=sid: self.mostrar(s))
            linha.bind("<Button-3>",
                       lambda e, s=sid: self._menu_secao(e, s))
            linha.bind("<Enter>",
                       lambda e, l=linha: self._desenhar_linha(l, True))
            linha.bind("<Leave>",
                       lambda e, l=linha: self._desenhar_linha(l))
            linha.bind("<Configure>",
                       lambda e, l=linha: self._desenhar_linha(l))
            self._fav_linhas[sid] = linha
        tk.Frame(self._fav_bloco, bg=self.BORDA, height=1).pack(
            fill="x", padx=(24, 16), pady=(8, 2))

    def _alternar_favorito(self, sid):
        favs = self._favoritos()
        if sid in favs:
            favs.remove(sid)
        else:
            favs.append(sid)
        self.cfg["ajustes_favoritos"] = favs
        salvar_config(self.cfg)
        self._montar_favoritos()
        self.update_idletasks()
        for linha in list(self.linhas.values()) + \
                list(self._fav_linhas.values()):
            self._desenhar_linha(linha)

    def _menu_estilo(self):
        escuro = _escuro(self)
        return dict(tearoff=0, font=("Noto Sans", 13),
                    bg="#2c2c2e" if escuro else "#fbfbfd",
                    fg="#f5f5f7" if escuro else "#1d1d1f",
                    activebackground=self.AZUL,
                    activeforeground="white")

    def _copiar_texto(self, texto):
        self.clipboard_clear()
        self.clipboard_append(texto)
        self.update()

    def _focar_busca_menu(self):
        self.focus_force()
        self.busca.focus_set()
        self.busca.after(10, self.busca.focus_force)
        if self.busca.get() not in ("", "Buscar"):
            self.busca.selection_range(0, "end")
            self.busca.icursor("end")

    def _submenu_ir_para(self, menu):
        sub = tk.Menu(menu, **self._menu_estilo())
        dados = {s[0]: s[1] for s in SECOES}
        for sid in ("geral", "aparencia", "papel",
                    "atualizacoes", "exportar"):
            atual = sid == self._linha_atual
            sub.add_command(
                label="  " + dados[sid] + (" (atual)" if atual else ""),
                state="disabled" if atual else "normal",
                command=lambda s=sid: self.mostrar(s))
        return sub

    def _menu_secao(self, evento, sid):
        """Botao direito numa secao da lateral, igual ao
        MacBook: seleciona a secao e abre abrir/favoritar,
        copiar o nome, buscar e ir direto pras secoes mais
        usadas. Item sem uso nasce desligado."""
        if sid != self._linha_atual:
            self.mostrar(sid)
        titulo = {s[0]: s[1] for s in SECOES}[sid]
        menu = tk.Menu(self, **self._menu_estilo())
        menu.add_command(label=f"  {titulo} (atual)",
                         state="disabled")
        if sid != "conta":
            fav = sid in self._favoritos()
            menu.add_command(
                label="  Remover dos Favoritos" if fav
                else "  Adicionar aos Favoritos",
                command=lambda s=sid: self._alternar_favorito(s))
        menu.add_command(
            label="  Copiar Nome da Seção",
            command=lambda t=titulo: self._copiar_texto(t))
        menu.add_separator()
        menu.add_command(label="  Buscar nos Ajustes",
                         accelerator="Ctrl+F",
                         command=self._focar_busca_menu)
        menu.add_cascade(label="  Ir para",
                         menu=self._submenu_ir_para(menu))
        menu.tk_popup(evento.x_root, evento.y_root)
        return "break"

    def _trocar_cor_destaque(self, cid):
        if cid == self.cfg.get("cor_destaque"):
            return
        self.cfg["cor_destaque"] = cid
        salvar_config(self.cfg)
        self.AZUL = cor_destaque(self.cfg)
        for linha in list(self.linhas.values()) + \
                list(getattr(self, "_fav_linhas", {}).values()):
            self._desenhar_linha(linha)
        self.after_idle(self._reconstruir_paginas)

    def _menu_painel_direito(self, evento):
        # so no painel principal; lateral/busca tem menu proprio
        container = getattr(self, "container", None)
        if container is None:
            return
        widget = evento.widget
        while widget is not None and widget is not container:
            widget = getattr(widget, "master", None)
        if widget is not container:
            return
        sid = self._linha_atual
        titulo = {s[0]: s[1] for s in SECOES}.get(sid, "Ajustes")
        menu = tk.Menu(self, **self._menu_estilo())
        menu.add_command(
            label="  Copiar Título da Página",
            command=lambda t=titulo: self._copiar_texto(t))
        menu.add_command(label="  Buscar nos Ajustes",
                         accelerator="Ctrl+F",
                         command=self._focar_busca_menu)
        menu.add_separator()
        if sid and sid != "conta":
            fav = sid in self._favoritos()
            menu.add_command(
                label=(f"  Remover “{titulo}” dos Favoritos" if fav
                       else f"  Adicionar “{titulo}” aos Favoritos"),
                command=lambda s=sid: self._alternar_favorito(s))
        sub = tk.Menu(menu, **self._menu_estilo())
        for cid, nome, _hex in CORES_DESTAQUE:
            atual = cid == self.cfg.get("cor_destaque", "azul")
            sub.add_command(
                label="  " + nome + (" (atual)" if atual else ""),
                state="disabled" if atual else "normal",
                command=lambda c=cid: self._trocar_cor_destaque(c))
        menu.add_cascade(label="  Cor de Destaque", menu=sub)
        menu.add_separator()
        menu.add_cascade(label="  Ir para",
                         menu=self._submenu_ir_para(menu))
        menu.tk_popup(evento.x_root, evento.y_root)
        return "break"

    def _menu_busca(self, evento):
        """Botao direito na busca: colar de verdade (e a busca
        filtra na hora) e limpar, igual ao MacBook."""
        try:
            colado = self.clipboard_get().strip()
        except Exception:
            colado = ""
        texto = self.busca.get().strip()
        menu = tk.Menu(self, **self._menu_estilo())

        def colar():
            self.busca.delete(0, "end")
            self.busca.insert(0, colado)
            self.busca.config(fg=self.TXT)
            self.busca.focus_set()
            self.busca.icursor("end")
            self._filtrar()

        def limpar():
            self.busca.delete(0, "end")
            self.busca.insert(0, "Buscar")
            self.busca.config(fg=self.SUB)
            self._filtrar()
            self.focus_set()

        menu.add_command(label="  Colar", accelerator="Ctrl+V",
                         state="normal" if colado else "disabled",
                         command=colar)
        menu.add_command(
            label="  Limpar Busca", accelerator="Esc",
            state="normal" if texto not in ("", "Buscar")
            else "disabled", command=limpar)
        menu.tk_popup(evento.x_root, evento.y_root)
        return "break"

    def _desenhar_linha(self, linha, hover=False):
        w = linha.winfo_width()
        if w < 60:
            return
        linha.delete("all")
        ativa = linha._sid == self._linha_atual
        try:
            linha._foto = _img_linha_lateral(
                w, linha._sid, linha._titulo, linha._cor, ativa,
                hover and not ativa, self.TXT, self.SUB, self.LADO,
                _escuro(self), self.AZUL)
            linha.create_image(0, 0, anchor="nw", image=linha._foto)
        except Exception:
            linha.create_text(52, 19, text=linha._titulo, anchor="w",
                              fill=self.TXT,
                              font=("Noto Sans", 13))
        # redesenhar a linha apaga o fade do rodape (delete all);
        # reaplica logo depois pra ele nao sumir conforme o tempo
        # dos eventos Configure, igual ao dissolve do MacBook
        if getattr(self, "_aplicar_fade_lateral", None):
            self.after_idle(self._aplicar_fade_lateral)

    def _mover_secao(self, passo):
        # dentro de um campo de texto a seta move o cursor, nao a secao
        # (na busca ela pode mover: e o caminho natural pra lista)
        foco = self.focus_get()
        if (foco is not None and foco is not self.busca
                and foco.winfo_class() in ("Entry", "Text", "Spinbox",
                                           "TEntry", "TSpinbox")):
            return
        visiveis = [sid for sid, _t, _c, _d in SECOES
                    if self.linhas[sid].winfo_manager() == "pack"]
        if not visiveis:
            return
        atual = (visiveis.index(self._linha_atual)
                 if self._linha_atual in visiveis else 0)
        novo = max(0, min(len(visiveis) - 1, atual + passo))
        if novo == atual and self._linha_atual in visiveis:
            return
        self.mostrar(visiveis[novo])
        # rola a lateral pra secao escolhida ficar visivel
        self.update_idletasks()
        linha = self.linhas[visiveis[novo]]
        total = max(self.lista.winfo_height(), 1)
        topo, base = self._tela_lateral.yview()
        y0 = linha.winfo_y() / total
        y1 = (linha.winfo_y() + linha.winfo_height()) / total
        if y0 < topo:
            self._tela_lateral.yview_moveto(y0)
        elif y1 > base:
            self._tela_lateral.yview_moveto(y1 - (base - topo))

    def _extremo_secao(self, ultima):
        # Home/End dentro de campo de texto movem o cursor,
        # nao a secao (igual as setas no _mover_secao)
        foco = self.focus_get()
        if (foco is not None and foco is not self.busca
                and foco.winfo_class() in ("Entry", "Text",
                                           "Spinbox", "TEntry",
                                           "TSpinbox")):
            return
        # Home/End na busca com texto movem o cursor, nao a secao
        if (self.focus_get() is self.busca
                and self.busca.get().strip() not in ("", "Buscar")):
            return
        self._mover_secao(len(SECOES) if ultima else -len(SECOES))

    # palavras que a pessoa digita pra cada secao (buscar "som"
    # nao encontrava Sons: o titulo e a descricao so tinham
    # "sons"/"volume", igual ao Spotlight dos Ajustes do Mac)
    _APELIDOS_BUSCA = {
        "conta": "nome aparelho", "usuarios": "usuario conta",
        "wifi": "rede internet", "bluetooth": "acessorios fone",
        "geral": "sobre armazenamento idioma teclado",
        "datahora": "relogio fuso hora data",
        "acessibilidade": "zoom transparencia negrito texto maior icones",
        "aparencia": "claro escuro liquid glass cor destaque",
        "controle": "atalhos rapidos",
        "tela": "brilho bloqueio automatico",
        "inicio": "dock icones biblioteca",
        "ilha": "pilula dinamica",
        "airdrop": "iphone localsend ponte",
        "multitarefa": "janelas gestos stage manager",
        "busca": "spotlight muse",
        "papel": "fundo wallpaper parede",
        "bloqueio": "tela relogio widgets foto",
        "notificacoes": "avisos alertas",
        "sons": "som audio volume",
        "foco": "nao perturbe trabalho sono",
        "codigo": "senha bloqueio pin",
        "privacidade": "seguranca permissoes",
        "game": "jogos emuladores", "apps": "aplicativos instalados",
        "memoria": "ram swap virtual",
        "desempenho": "modo visual game desempenho",
        "exe": "windows wine programa",
        "apk": "android waydroid",
        "ipa": "iphone ipad aplicativo",
        "atualizacoes": "github update atualizar",
        "exportar": "backup salvar configuracoes arquivo",
    }

    def _filtrar(self):
        termo = sem_acento(self.busca.get().strip())
        achou = 0
        for linha in self.linhas.values():
            linha.pack_forget()
        for sep in getattr(self, "_separadores", {}).values():
            sep.pack_forget()
        bloco = getattr(self, "_fav_bloco", None)
        if bloco is not None:
            bloco.pack_forget()
        for sid, titulo, _c, desc in SECOES:
            sep = getattr(self, "_separadores", {}).get(sid)
            if sep is not None:
                if termo in ("", "buscar"):
                    sep.pack(fill="x", padx=(24, 16), pady=(8, 8))
                else:
                    sep.pack_forget()
            # na descricao so casa no comeco de palavra: buscar
            # "ilha" nao pode trazer o Wi-Fi ("compartilhada")
            apelidos = self._APELIDOS_BUSCA.get(sid, "")
            if (termo in ("", "buscar") or termo in sem_acento(titulo)
                    or any(p.startswith(termo)
                           for p in sem_acento(desc).split())
                    or any(p.startswith(termo)
                           for p in apelidos.split())):
                self.linhas[sid].pack(fill="x", padx=8, pady=0)
                achou += 1
            else:
                self.linhas[sid].pack_forget()
            if sid == "conta":
                # Favoritos logo abaixo da conta; buscando, o
                # bloco some pra nao duplicar secao
                if bloco is not None:
                    if termo in ("", "buscar") and self._favoritos():
                        bloco.pack(fill="x", pady=0)
                    else:
                        bloco.pack_forget()
        aviso = getattr(self, "_sem_resultado", None)
        if aviso is not None:
            if achou == 0:
                aviso.pack(fill="x", padx=16, pady=18)
            else:
                aviso.pack_forget()

    # ---------- pecas ----------
    def _pagina(self, titulo, subtitulo=""):
        p = tk.Frame(self.container, bg=self.BG, cursor="arrow")
        cabecalho = tk.Canvas(p, height=82 if subtitulo else 54,
                              bg=self.BG, highlightthickness=0,
                              bd=0, cursor="arrow")
        cabecalho.pack(fill="x", padx=36, pady=(14, 6))

        def desenhar_cabecalho(_e=None):
            w = cabecalho.winfo_width()
            if w < 80:
                return
            foto, alt = _img_cabecalho(
                w, titulo, subtitulo, self.TXT, self.SUB,
                self.BG, self.fonte)
            if cabecalho.winfo_height() != alt:
                cabecalho.configure(height=alt)
            cabecalho.delete("all")
            cabecalho._foto = foto
            cabecalho.create_image(0, 0, anchor="nw", image=foto)

        cabecalho.bind("<Configure>", desenhar_cabecalho)
        # corpo rolavel: pagina maior que a janela (Usuarios, com
        # lista + criar + editar) nao pode ficar cortada embaixo.
        # Rodinha so rola com o mouse sobre o painel principal; a
        # lateral tem a rolagem dela.
        rolagem = tk.Canvas(p, bg=self.BG, highlightthickness=0,
                            bd=0, cursor="arrow")
        rolagem.pack(fill="both", expand=True)
        corpo = tk.Frame(rolagem, bg=self.BG, cursor="arrow")
        janela_corpo = rolagem.create_window(0, 0, anchor="nw",
                                             window=corpo)
        # indicador fino de rolagem recuado dos cantos, some
        # quando a pagina cabe inteira (antes nao havia sinal)
        indicador = tk.Frame(
            rolagem, bg="#b9b9c0" if not _escuro(self) else "#55555c",
            width=4, cursor="arrow")
        def _rolou_pagina(inicio, fim):
            try:
                ini, f = float(inicio), float(fim)
                vh = rolagem.winfo_height()
                vw = rolagem.winfo_width()
                if vh > 60 and vw > 60 and f - ini < 0.999:
                    alt = max(36, (vh - 16) * (f - ini))
                    y0 = 8 + (vh - 16 - alt) * (
                        ini / max(1.0 - (f - ini), 0.001))
                    indicador.place(x=vw - 11, y=y0, width=4,
                                    height=alt)
                    indicador.lift()
                else:
                    indicador.place_forget()
            except Exception:
                pass
        rolagem.configure(yscrollcommand=_rolou_pagina)
        _repintura = {"id": None}

        def _repintar_visiveis():
            _repintura["id"] = None
            try:
                _ajustar_rolagem()
                topo = rolagem.winfo_rooty()
                base = topo + rolagem.winfo_height()
                pilha = [corpo]
                while pilha:
                    w = pilha.pop()
                    pilha.extend(w.winfo_children())
                    if isinstance(w, tk.Canvas):
                        y = w.winfo_rooty()
                        if y + w.winfo_height() < topo \
                                or y > base:
                            continue
                        # so redesenha quem nasceu estreito/em
                        # branco: imagem ja cobrindo a largura
                        # nao precisa (redesenhar tudo em 4x
                        # deixava a pagina recarregada torta
                        # por segundos)
                        largura = w.winfo_width()
                        pronto = False
                        for item in w.find_all():
                            if w.type(item) == "image":
                                caixa = w.bbox(item)
                                if caixa and caixa[2] - caixa[0] \
                                        >= largura - 2:
                                    pronto = True
                                    break
                        if not pronto:
                            w.event_generate("<Configure>")
            except Exception:
                pass

        def _agendar_repintura():
            if _repintura["id"] is not None:
                rolagem.after_cancel(_repintura["id"])
            _repintura["id"] = rolagem.after(
                70, _repintar_visiveis)
        def _ajustar_rolagem(_e=None):
            # pagina recem-aberta nascia na largura do conteudo
            # (Aparencia cortada a direita, Usuarios estreita) e
            # so assentava depois de rolar/redimensionar: forca a
            # largura da area visivel a cada ajuste
            larg = rolagem.winfo_width()
            if larg < 80:
                return
            if _repintura.get("largura") != larg:
                _repintura["largura"] = larg
                _agendar_repintura()
            rolagem.itemconfigure(janela_corpo, width=larg)
            rolagem.configure(scrollregion=rolagem.bbox("all"))
            ini, fim = rolagem.yview()
            if fim - ini >= 0.999 and ini != 0:
                rolagem.yview_moveto(0)
        corpo.bind("<Configure>", _ajustar_rolagem)
        rolagem.bind("<Configure>", _ajustar_rolagem)
        rolagem.bind("<Map>", _ajustar_rolagem, add="+")
        p._ajustar_rolagem = _ajustar_rolagem
        def _rolar_pagina(e, passo):
            try:
                if not rolagem.winfo_ismapped():
                    return
                x0 = rolagem.winfo_rootx(); y0 = rolagem.winfo_rooty()
                if not (x0 <= e.x_root < x0 + rolagem.winfo_width()
                        and y0 <= e.y_root < y0 + rolagem.winfo_height()):
                    return
            except Exception:
                return
            # rolar pra cima no topo despencava o conteudo pro
            # meio da janela (Acessibilidade com vazio gigante,
            # tambem no zoom): no topo/fim nao rola mais
            ini, fim = rolagem.yview()
            if (passo < 0 and ini <= 0.001) or \
                    (passo > 0 and fim >= 0.999):
                if ini < 0:
                    rolagem.yview_moveto(0)
                return
            rolagem.yview_scroll(passo, "units")
            if rolagem.yview()[0] < 0:
                rolagem.yview_moveto(0)
            _agendar_repintura()
        rolagem.bind_all("<Button-4>",
                         lambda e: _rolar_pagina(e, -2), add="+")
        rolagem.bind_all("<Button-5>",
                         lambda e: _rolar_pagina(e, 2), add="+")
        rolagem.bind_all("<MouseWheel>", lambda e: _rolar_pagina(
            e, int(-e.delta / 120) * 2 or (-2 if e.delta > 0 else 2)),
            add="+")
        p._repintar = _agendar_repintura
        return p, corpo

    def _cartao(self, pai, titulo=""):
        # cabecalho de secao pequeno ACIMA do cartao, igual aos
        # Ajustes do MacBook (antes era titulo grande dentro dele)
        if titulo:
            secao = tk.Canvas(pai, height=24, bg=self.BG,
                              highlightthickness=0, bd=0,
                              cursor="arrow")
            secao.pack(fill="x", padx=36, pady=(13, 4))

            def desenhar_secao(_e=None, canvas=secao, t=titulo):
                w = canvas.winfo_width()
                if w < 80:
                    return
                canvas.delete("all")
                canvas._foto = _img_secao(w, t, self.TXT, self.BG)
                canvas.create_image(0, 0, anchor="nw",
                                    image=canvas._foto)

            secao.bind("<Configure>", desenhar_secao)
        # fundo da pagina: o painel da tela de bloqueio usa BG tambem
        cartao = CartaoVidro(pai, self.BG, fundo=self.CARD, borda=self.BORDA,
                             raio=12,
                             # sombra bem delicada: a antiga
                             # (#d5d5e2) virava linha dura embaixo
                             # do cartao, o Mac quase nao tem sombra
                             sombra="#e4e4ee" if self.CARD == "#ffffff"
                             else "#101014")
        cartao.pack(fill="x", padx=36, pady=(0, 6))
        return cartao.corpo

    def _divisoria(self, pai):
        # divisoria fina recuada dos DOIS lados entre linhas do
        # grupo, alinhada com o rotulo e com o valor, igual ao
        # Mac; some nas pontas em vez de encostar dura
        if getattr(pai, "_tem_linha", False):
            linha = tk.Canvas(pai, height=1, bg=self.CARD,
                              highlightthickness=0, bd=0)
            linha.pack(fill="x", padx=(14, 14))

            def desenhar(_e=None, canvas=linha):
                w = canvas.winfo_width()
                if w < 40:
                    return
                canvas.delete("all")
                canvas._foto = _img_divisoria(w, self.BORDA,
                                              self.CARD)
                canvas.create_image(0, 0, anchor="nw",
                                    image=canvas._foto)

            linha.bind("<Configure>", desenhar)
        pai._tem_linha = True

    def _texto(self, pai, texto, negrito=False, tamanho=None):
        # texto descritivo na largura toda do cartao (antes
        # quebrava em 590px e sobrava um vazio a direita)
        canvas = tk.Canvas(pai, height=30, bg=self.CARD,
                           highlightthickness=0, bd=0,
                           cursor="arrow")
        canvas.pack(fill="x", padx=14, pady=3)
        cor = self.TXT if negrito else self.SUB
        fonte = tamanho or self.fonte

        def desenhar(_e=None):
            w = canvas.winfo_width()
            if w < 80:
                return
            foto, alt = _img_texto_longo(w, texto, cor,
                                         self.CARD, fonte,
                                         negrito)
            if canvas.winfo_height() != alt:
                canvas.configure(height=alt)
            canvas.delete("all")
            canvas._foto = foto
            canvas.create_image(0, 0, anchor="nw", image=foto)

        canvas.bind("<Configure>", desenhar)

    def _linha_painel(self, pai, nome, valor="", chevron=False,
                      ao_clicar=None):
        linha = tk.Canvas(pai, height=30, bg=self.CARD,
                          highlightthickness=0, bd=0,
                          cursor="hand2" if ao_clicar else "arrow")
        linha.pack(fill="x", padx=8, pady=4)
        cor_valor = self.SUB if _escuro(self) else "#55555c"
        estado = {"hover": False}

        def desenhar(_e=None):
            w = linha.winfo_width()
            if w < 80:
                return
            linha.delete("all")
            linha._foto = _img_linha(
                w, nome, valor, self.TXT, cor_valor, self.CARD,
                self.fonte, estado["hover"] and bool(ao_clicar),
                chevron, self.SUB)
            linha.create_image(0, 0, anchor="nw",
                               image=linha._foto)

        linha.bind("<Configure>", desenhar)
        if ao_clicar:
            linha.bind("<Button-1>", lambda e: ao_clicar())
            linha.bind("<Enter>", lambda e: (
                estado.update(hover=True), desenhar()))
            linha.bind("<Leave>", lambda e: (
                estado.update(hover=False), desenhar()))
        return linha

    def _info(self, pai, nome, valor):
        self._divisoria(pai)
        self._linha_painel(pai, nome, str(valor))

    def _navegacao(self, pai, nome, sid, valor=""):
        self._divisoria(pai)
        # chevron desenhado na propria linha (sem glifo/emoji),
        # hover delicado igual as linhas clicaveis do Mac
        self._linha_painel(pai, nome, str(valor), chevron=True,
                           ao_clicar=lambda: self.mostrar(sid))

    def _toggle(self, pai, chave, nome, desc="", padrao=False, ao_mudar=None):
        var = tk.BooleanVar(value=bool(self.cfg.get(chave, padrao)))
        self._divisoria(pai)
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=14, pady=4)
        rotulo = tk.Canvas(linha, height=30, bg=self.CARD,
                           highlightthickness=0, bd=0)
        rotulo.pack(side="left", fill="x", expand=True)

        def desenhar_rotulo(_e=None):
            w = rotulo.winfo_width()
            if w < 80:
                return
            foto, alt = _img_rotulo_toggle(
                w, nome, desc, self.TXT, self.SUB, self.CARD,
                self.fonte)
            if rotulo.winfo_height() != alt:
                rotulo.configure(height=alt)
            rotulo.delete("all")
            rotulo._foto = foto
            rotulo.create_image(0, 0, anchor="nw", image=foto)

        rotulo.bind("<Configure>", desenhar_rotulo)
        def mudou(ligado):
            var.set(ligado)
            self.cfg[chave] = bool(ligado)
            # Dock: marcar a ORIGEM da escolha (2026-12-26
            # 19:09). False herdado sem origem religa uma vez
            # com aviso (dock_vidro.migrar_config_dock_
            # herdada); false escolhido aqui e consciente e
            # tem que ser respeitado pra sempre.
            if chave in ("dock_visivel", "dock_tela_inicial"):
                self.cfg[chave + "_origem"] = "ajustes"
                self.cfg["dock_escolha_em"] = time.strftime(
                    "%Y-%m-%d %H:%M:%S")
            salvar_config(self.cfg)
            if ao_mudar:
                ao_mudar(bool(ligado))
        SwitchVidro(linha, self.CARD, ligado=bool(var.get()),
                    ao_mudar=mudou).pack(side="right", anchor="n",
                                         padx=(10, 2))
        return var

    def _radio(self, pai, chave, opcoes, ao_mudar=None):
        var = tk.StringVar(value=str(self.cfg.get(chave, opcoes[0][0])))
        def mudou(v):
            var.set(v)
            self.cfg[chave] = v; salvar_config(self.cfg)
            if ao_mudar:
                ao_mudar(v)
        seg = SegmentadoVidro(pai, self.CARD, opcoes,
                              escolhido=var.get(), ao_mudar=mudou)
        seg.pack(fill="x", padx=14, pady=7)
        return var

    def _popup(self, pai, chave, nome, opcoes, ao_mudar=None):
        # linha com botao popup a direita, igual aos Ajustes do
        # Mac: pílula cinza clara, valor e setinhas desenhadas
        # pra cima/baixo; clicar abre o menu de verdade
        self._divisoria(pai)
        linha = tk.Frame(pai, bg=self.CARD)
        linha.pack(fill="x", padx=14, pady=4)
        fnt = _fonte_painel("Regular",
                            round(self.fonte * 1.5) * 4)
        larg_rotulo = max(60, round(fnt.getlength(nome) / 4) + 6) \
            if fnt is not None else 160
        rotulo = tk.Canvas(linha, width=larg_rotulo, height=30,
                           bg=self.CARD, highlightthickness=0,
                           bd=0)
        rotulo.pack(side="left")
        rotulo._foto, _alt = _img_rotulo_toggle(
            larg_rotulo, nome, "", self.TXT, self.SUB,
            self.CARD, self.fonte)
        rotulo.create_image(0, 0, anchor="nw", image=rotulo._foto)
        atual = str(self.cfg.get(chave, opcoes[0][0]))
        if atual not in dict(opcoes):
            atual = opcoes[0][0]
        botao = tk.Canvas(linha, width=196, height=27, bg=self.CARD,
                          highlightthickness=0, bd=0, cursor="hand2")
        botao.pack(side="right")
        estado = {"valor": atual}

        def desenhar():
            botao.delete("all")
            botao._foto = _img_popup(
                dict(opcoes)[estado["valor"]], self.TXT, self.SUB,
                self.CARD, _escuro(self), self.fonte)
            botao.create_image(0, 0, anchor="nw", image=botao._foto)

        def escolher(valor):
            estado["valor"] = valor
            self.cfg[chave] = valor
            salvar_config(self.cfg)
            desenhar()
            if ao_mudar:
                ao_mudar(valor)

        def abrir(_e=None):
            # mesmo menu arredondado dos outros (antes era menu
            # cru do Tk, sem marca no valor atual)
            menu = tk.Menu(botao, **self._menu_estilo())
            for valor, rotulo in opcoes:
                marca = "✓  " if valor == estado["valor"] else "    "
                menu.add_command(
                    label=marca + rotulo,
                    command=lambda v=valor: escolher(v))
            menu.update_idletasks()
            menu.tk_popup(
                botao.winfo_rootx() + botao.winfo_width()
                - menu.winfo_reqwidth(),
                botao.winfo_rooty() + 29)

        botao.bind("<Button-1>", abrir)
        desenhar()
        return estado

    def _botao(self, pai, nome, comando):
        # alinhado com o rotulo das linhas (antes 6px a esquerda)
        BotaoPilula(pai, self.CARD, nome, comando,
                    cor=self.AZUL).pack(anchor="w", padx=14, pady=8)

    def _botoes_linha(self, pai, botoes):
        linha = tk.Frame(pai, bg=self.CARD, cursor="arrow")
        linha.pack(fill="x", padx=14, pady=8)
        feitos = []
        for nome, comando, cor, fg in botoes:
            feitos.append(BotaoPilula(linha, self.CARD, nome,
                                      comando, cor=cor, fg=fg))
        total = sum(int(b["width"]) + 10 for b in feitos)
        if total <= 840:
            for b in feitos:
                b.pack(side="left", padx=(0, 10))
        else:
            for i, b in enumerate(feitos):
                b.pack(anchor="w",
                       pady=(0, 8) if i < len(feitos) - 1 else 0)
        return feitos

    def _slider(self, pai, minimo, maximo, valor, ao_mudar):
        slider = SliderVidro(pai, self.CARD, minimo, maximo, valor,
                             ao_mudar=lambda v: ao_mudar(int(round(v))),
                             cor=self.AZUL)
        # trilho comeca 14px dentro do canvas: sem padx ele
        # alinha com o rotulo e com o valor das linhas
        slider.pack(fill="x", padx=0, pady=4)
        return slider

    # ---------- aplicar de verdade ----------
    def _aplicar_acessibilidade(self, _v=None):
        xfconf("xfwm4", "/general/use_compositing",
               "false" if self.cfg.get("reduzir_transparencia") else "true")
        # volta pro tamanho escolhido em Aparencia (config),
        # nao pro tamanho de quando os Ajustes abriram
        base = int(self.cfg.get("tamanho_texto", 12))
        xfconf("xsettings", "/Gtk/FontName",
               f"Noto Sans {14 if self.cfg.get('texto_negrito') else base}")
        xfconf("xfce4-desktop", "/desktop-icons/icon-size",
               "64" if self.cfg.get("zoom") else "48")

    def _aplicar_aparencia(self, _v=None):
        tema = "Materia-dark" if self.cfg.get("aparencia") == "escuro" else "Materia-light"
        xfconf("xsettings", "/Net/ThemeName", tema)
        tintado = self.cfg.get("liquid_glass") == "tingido"
        xfconf("xfwm4", "/general/frame_opacity", "100" if tintado else "92")

    def _aplicar_modo(self, modo):
        self.cfg["modo"] = modo; salvar_config(self.cfg)
        xfconf("xfwm4", "/general/use_compositing",
               "true" if modo == "visual" else "false")
        retro = os.path.expanduser("~/.config/retroarch"); os.makedirs(retro, exist_ok=True)
        with open(os.path.join(retro, "modo.cfg"), "w", encoding="utf-8") as f:
            f.write('video_shader_enable = "false"\nvideo_threaded = "true"\n'
                    'audio_latency = "64"\n')

    # ---------- paginas ----------
    def mostrar(self, sid):
        self._linha_atual = sid
        for linha in list(self.linhas.values()) + \
                list(getattr(self, "_fav_linhas", {}).values()):
            self._desenhar_linha(linha)
        for p in self.paginas.values():
            p.pack_forget()
        if sid not in self.paginas:
            self.paginas[sid] = self._construir(sid)
        self.paginas[sid].pack(fill="both", expand=True)
        # assenta a largura ja na abertura (sem esperar rolagem)
        self.update_idletasks()
        ajustar = getattr(self.paginas[sid], "_ajustar_rolagem",
                          None)
        if ajustar is not None:
            ajustar()
            self.after_idle(ajustar)
        repintar = getattr(self.paginas[sid], "_repintar", None)
        if repintar is not None:
            self.after_idle(repintar)
            self.after(350, repintar)
        if getattr(self, "_aplicar_fade_lateral", None):
            self.after_idle(self._aplicar_fade_lateral)

    def _construir(self, sid):
        titulo = dict((s[0], s[1]) for s in SECOES)[sid]
        desc = dict((s[0], s[3]) for s in SECOES)[sid]
        if sid == "wifi":
            # subtitulo e corpo da mesma medicao: no PC no
            # cabo nao pode nascer "Rede compartilhada do UTM"
            self._rede_atual = dados_rede()
            desc = resumo_rede(self._rede_atual)
        p, corpo = self._pagina(titulo, desc)
        metodo = getattr(self, f"_sec_{sid}", None)
        if metodo:
            metodo(corpo)
        else:
            cartao = self._cartao(corpo)
            self._texto(cartao, desc)
            tk.Frame(cartao, bg=self.CARD, height=8).pack()
        return p

    def _sec_conta(self, corpo):
        # mesmo desenho das paginas polidas: o nome aparecia tres
        # vezes (lateral, titulo da pagina e titulo da secao) e a
        # pagina nao tinha o avatar que a lateral e Usuarios ja
        # mostram; um cartao so, perdido no vazio, com a nota das
        # atualizacoes no tamanho das linhas. Agora cabecalho com
        # avatar desenhado + nome uma vez so, e dois cartoes
        # (Conta / Este aparelho), nota menor. Nada novo: nome e
        # avatar vem de usuarios.atual(), versao de versao_atual().
        usuario = {"nome": "Gustavo", "cor": "#8e8e93"}
        if _usuarios is not None:
            try:
                usuario = _usuarios.atual()
            except Exception:
                pass
        nome_atual = usuario.get("nome", "Gustavo")
        c = self._cartao(corpo, "Conta")
        linha = tk.Frame(c, bg=self.CARD, cursor="arrow")
        linha.pack(fill="x", padx=14, pady=(10, 8))
        self._avatar_usuario(linha, usuario, tamanho=64).pack(
            side="left", padx=(0, 14))
        textos = tk.Canvas(linha, width=180, height=64,
                           bg=self.CARD, highlightthickness=0,
                           bd=0, cursor="arrow")
        textos.pack(side="left", fill="x", expand=True)
        cor_det = "#248a3d" if not _escuro(self) else "#30d158"

        def desenhar_textos(_e=None):
            w = textos.winfo_width()
            if w < 60:
                return
            chave = ("conta-cabecalho", w, nome_atual, self.TXT,
                     cor_det, self.CARD)

            def imagem():
                from PIL import Image, ImageDraw
                e = 4
                img = Image.new("RGB", (w * e, 64 * e),
                                _rgb(self.CARD))
                d = ImageDraw.Draw(img, "RGBA")
                medidor = ImageDraw.Draw(Image.new("RGB", (8, 8)))
                fnt_nome = _fonte_painel("SemiBold", 24 * e)
                fnt_det = _fonte_painel("Regular", 15 * e)
                _texto_painel(
                    d, 0, 22 * e,
                    _reticencias(medidor, nome_atual, fnt_nome,
                                 (w - 6) * e),
                    fnt_nome, self.TXT)
                _texto_painel(
                    d, 0, 47 * e,
                    _reticencias(
                        medidor,
                        "Usuário atual neste computador",
                        fnt_det, (w - 6) * e),
                    fnt_det, cor_det)
                return img.resize((w, 64), Image.LANCZOS)

            textos.delete("all")
            textos._foto = _foto_painel(chave, imagem)
            textos.create_image(0, 0, anchor="nw",
                                image=textos._foto)

        textos.bind("<Configure>", desenhar_textos)
        c._tem_linha = True
        self._navegacao(c, "Usuários", "usuarios",
                        "Trocar, criar e apagar")
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Este aparelho")
        self._info(c2, "Nome do aparelho", "Computador Retrô")
        self._info(c2, "Versão do sistema", versao_atual())
        self._info(c2, "Atualizações",
                   "Procurar ao ligar"
                   if self.cfg.get("atualizacoes_automaticas", True)
                   else "Só quando você pedir")
        self._texto(c2, "As versões novas vêm do GitHub "
                        "(programacaogu/computador-retro); dá pra "
                        "conferir em Atualizações.", tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _recarregar_pagina(self, sid):
        pagina = self.paginas.pop(sid, None)
        if pagina is not None:
            pagina.destroy()
        self.mostrar(sid)

    def _avatar_usuario(self, pai, usuario, tamanho=46):
        # avatar desenhado em imagem 4x reduzida (antes canvas 1x
        # do Tk: circulo e pessoa serrilhados de perto). Pessoa
        # desenhada (cabeca + ombros), sem inicial, como antes.
        canvas = tk.Canvas(pai, width=tamanho, height=tamanho,
                           bg=self.CARD, highlightthickness=0, bd=0,
                           cursor="arrow")
        cor = usuario.get("cor", "#2f7df6")
        foto = _usuarios.foto_caminho(usuario) if _usuarios else ""
        try:
            from PIL import Image, ImageDraw, ImageTk
            e = 4
            t = tamanho * e
            img = Image.new("RGB", (t, t), _rgb(self.CARD))
            d = ImageDraw.Draw(img, "RGBA")
            desenhada = False
            if foto:
                try:
                    retrato = Image.open(foto).convert("RGB")
                    lado = min(retrato.size)
                    retrato = retrato.crop(
                        ((retrato.width - lado) // 2,
                         (retrato.height - lado) // 2,
                         (retrato.width + lado) // 2,
                         (retrato.height + lado) // 2)).resize(
                             (t, t), Image.LANCZOS)
                    mascara = Image.new("L", (t, t), 0)
                    ImageDraw.Draw(mascara).ellipse(
                        [e, e, t - e, t - e], fill=255)
                    img.paste(retrato, (0, 0), mascara)
                    desenhada = True
                except Exception:
                    pass
            if not desenhada:
                # gradiente delicado na cor do usuario, sem gloss
                topo = _mistura(_rgb(cor), (255, 255, 255), 0.16)
                base = _mistura(_rgb(cor), (0, 0, 0), 0.07)
                grad = Image.new("RGB", (1, t))
                for y in range(t):
                    grad.putpixel((0, y), _mistura(
                        topo, base, y / max(t - 1, 1)))
                mascara = Image.new("L", (t, t), 0)
                ImageDraw.Draw(mascara).ellipse(
                    [e, e, t - e, t - e], fill=255)
                img.paste(grad.resize((t, t)), (0, 0), mascara)
                cx = t / 2
                r = tamanho * 0.165 * e
                d.ellipse([cx - r, tamanho * 0.235 * e,
                           cx + r, tamanho * 0.235 * e + 2 * r],
                          fill=(255, 255, 255, 242))
                # ombros: metade de cima de uma elipse larga,
                # recortada pelo circulo do avatar
                ombros = Image.new("RGBA", (t, t), (0, 0, 0, 0))
                ImageDraw.Draw(ombros).pieslice(
                    [cx - tamanho * 0.30 * e, tamanho * 0.565 * e,
                     cx + tamanho * 0.30 * e, tamanho * 1.16 * e],
                    start=180, end=360, fill=(255, 255, 255, 242))
                ombros.putalpha(Image.composite(
                    ombros.getchannel("A"),
                    Image.new("L", (t, t), 0), mascara))
                img.paste(ombros, (0, 0), ombros)
                d = ImageDraw.Draw(img, "RGBA")
            # fio de contorno no tom da propria cor/foto
            anel = _mistura(_rgb(cor), (0, 0, 0), 0.14)
            d.ellipse([e, e, t - e, t - e], outline=anel + (90,),
                      width=e)
            canvas._foto = ImageTk.PhotoImage(
                img.resize((tamanho, tamanho), Image.LANCZOS))
            canvas.create_image(tamanho / 2, tamanho / 2,
                                image=canvas._foto)
        except Exception:
            canvas.create_oval(1, 1, tamanho - 1, tamanho - 1,
                               fill=cor, outline="")
        return canvas

    def _moldura_campo_usuario(self, pai, senha=False, valor="",
                               largura=None, centro=False):
        # campo arredondado desenhado em 4x (antes retangulo
        # cinza quadrado, texto colado na borda, sem anel de
        # foco visivel). Altura 42, raio 12, respiro 14.
        moldura = tk.Canvas(pai, width=largura or 180, height=42,
                            bg=self.CARD, highlightthickness=0,
                            bd=0, cursor="xterm")
        entrada = tk.Entry(
            moldura, font=("Noto Sans", 14), relief="flat", bd=0,
            highlightthickness=0, bg=self.BG, fg=self.TXT,
            insertbackground=self.TXT, cursor="xterm",
            justify="center" if centro else "left",
            selectbackground=self.AZUL, selectforeground="#ffffff",
            show="\u2022" if senha else "")
        if senha:
            from liquid import somente_numeros
            somente_numeros(entrada)
        if valor:
            entrada.insert(0, valor)
        janela = moldura.create_window(14, 21, window=entrada,
                                       anchor="w")

        def desenhar(foco=False):
            w = moldura.winfo_width()
            if w < 60:
                w = largura or 180
            chave = ("campo-usuario", w, foco, self.BG, self.BORDA,
                     self.AZUL, self.CARD)

            def imagem():
                from PIL import Image, ImageDraw
                e = 4
                img = Image.new("RGB", (w * e, 42 * e),
                                _rgb(self.CARD))
                d = ImageDraw.Draw(img, "RGBA")
                d.rounded_rectangle(
                    [e, e, (w - 1) * e, 41 * e], radius=12 * e,
                    fill=_rgb(self.BG),
                    outline=_rgb(self.AZUL if foco else self.BORDA),
                    width=(2 if foco else 1) * e)
                return img.resize((w, 42), Image.LANCZOS)

            moldura.delete("fundo")
            moldura._foto = _foto_painel(chave, imagem)
            moldura.create_image(0, 0, anchor="nw",
                                 image=moldura._foto, tags="fundo")
            moldura.tag_lower("fundo")
            moldura.itemconfigure(janela, width=w - 28)

        def focar(_e=None):
            # clicou no campo, o teclado e dele (sem gerenciador
            # de janelas focando, o clique sozinho nao entrega
            # as teclas)
            entrada.after(10, entrada.focus_force)

        moldura.bind("<Configure>",
                     lambda _e: desenhar(
                         self.focus_get() is entrada))
        moldura.bind("<Button-1>", focar)
        entrada.bind("<Button-1>", focar)
        entrada.bind("<FocusIn>", lambda _e: desenhar(True))
        entrada.bind("<FocusOut>", lambda _e: desenhar(False))
        desenhar(False)
        return moldura, entrada

    def _campo_usuario(self, pai, rotulo, senha=False, valor=""):
        linha = tk.Frame(pai, bg=self.CARD, cursor="arrow")
        linha.pack(fill="x", padx=14, pady=5)
        # coluna do rotulo mais enxuta (antes sobrava um vao
        # entre o rotulo e o campo); botoes e bolinhas alinham
        # com o comeco do campo (14 + 121)
        tk.Label(linha, text=rotulo, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", 13), width=12, cursor="arrow",
                 anchor="w").pack(side="left")
        moldura, entrada = self._moldura_campo_usuario(
            linha, senha=senha, valor=valor)
        moldura.pack(side="left", fill="x", expand=True)
        return entrada

    def _bolinha_cor_usuario(self, pai, cor, selecionada,
                             ao_clicar):
        # bolinha de cor em 4x (antes canvas 1x serrilhado, anel
        # preto duro colado na cor). Selecionada ganha anel com
        # respiro; passar o mouse cresce um fio.
        canvas = tk.Canvas(pai, width=34, height=34, bg=self.CARD,
                           highlightthickness=0, bd=0,
                           cursor="hand2")
        estado = {"hover": False}

        def desenhar():
            chave = ("bolinha-usuario", cor, selecionada,
                     estado["hover"], self.CARD, self.TXT)

            def imagem():
                from PIL import Image, ImageDraw
                e = 4
                img = Image.new("RGB", (34 * e, 34 * e),
                                _rgb(self.CARD))
                d = ImageDraw.Draw(img, "RGBA")
                c = 17 * e
                if selecionada:
                    d.ellipse([c - 15 * e, c - 15 * e,
                               c + 15 * e, c + 15 * e],
                              outline=_rgb(self.TXT) + (255,),
                              width=2 * e)
                r = (12 if estado["hover"] else 11) * e
                d.ellipse([c - r, c - r, c + r, c + r],
                          fill=_rgb(cor) + (255,))
                fio = _mistura(_rgb(cor), (0, 0, 0), 0.16)
                d.ellipse([c - r, c - r, c + r, c + r],
                          outline=fio + (70,), width=e)
                return img.resize((34, 34), Image.LANCZOS)

            canvas.delete("all")
            canvas._foto = _foto_painel(chave, imagem)
            canvas.create_image(0, 0, anchor="nw",
                                image=canvas._foto)

        canvas.bind("<Enter>", lambda _e: (
            estado.update(hover=True), desenhar()))
        canvas.bind("<Leave>", lambda _e: (
            estado.update(hover=False), desenhar()))
        canvas.bind("<Button-1>", lambda _e: ao_clicar())
        desenhar()
        return canvas

    def _assentar_usuarios(self):
        # pagina recarregada (criar/apagar/renomear/cor) nascia
        # estreita e cortada, so assentando depois de clicar ou
        # rolar: forca a largura da rolagem e o ajuste de cada
        # cartao, duas vezes, ate a geometria fechar
        pagina = self.paginas.get("usuarios")
        if pagina is None or not pagina.winfo_ismapped():
            return
        try:
            self.update_idletasks()
            ajustar = getattr(pagina, "_ajustar_rolagem", None)
            if ajustar is not None:
                ajustar()
            self.update_idletasks()
            if ajustar is not None:
                ajustar()
        except Exception:
            pass

    def _sec_usuarios(self, corpo):
        if _usuarios is None:
            c = self._cartao(corpo, "Usuários")
            self._texto(c, "Não consegui abrir os usuários agora.")
            return
        atual = _usuarios.atual()
        c = self._cartao(corpo, "Usuários")
        self._texto(c, "Cada usuário tem nome, avatar, senha só com "
                       "números e suas coisas separadas: configurações, "
                       "áreas de trabalho, notas, lembretes e as pastas "
                       "de arquivos (Documentos, Downloads, Imagens...).")
        # altura reservada: aviso aparecendo nao pode empurrar as
        # linhas (o segundo clique em Apagar erraria o botao).
        # Antes eram 38px de vazio e, quando o aviso vinha, a
        # segunda linha ficava cortada (quebra fixa em 640px).
        # Agora pilula de uma linha so, na largura do cartao,
        # fonte encolhendo um fio se o nome for longo.
        aviso = tk.Canvas(c, height=30, bg=self.CARD,
                          highlightthickness=0, bd=0,
                          cursor="arrow")
        aviso.pack(fill="x", padx=14, pady=(2, 4))
        estado_aviso = {"texto": "", "erro": True}
        escuro = _escuro(self)

        def desenhar_aviso(_e=None):
            w = aviso.winfo_width()
            aviso.delete("all")
            texto = estado_aviso["texto"]
            if w < 80 or not texto:
                return
            erro = estado_aviso["erro"]
            fundo = ("#4a2326" if escuro else "#ffe9e8") if erro \
                else ("#1d3a28" if escuro else "#e6f6ea")
            cor = ("#ff6961" if escuro else "#d70015") if erro \
                else ("#30d158" if escuro else "#248a3d")
            chave = ("aviso-usuario", w, texto, erro, self.CARD)

            def imagem():
                from PIL import Image, ImageDraw
                e = 4
                img = Image.new("RGB", (w * e, 30 * e),
                                _rgb(self.CARD))
                d = ImageDraw.Draw(img, "RGBA")
                d.rounded_rectangle(
                    [0, e, w * e - 1, 29 * e], radius=14 * e,
                    fill=_rgb(fundo))
                d.ellipse([13 * e, 11 * e, 21 * e, 19 * e],
                          fill=_rgb(cor))
                tamanho = 16
                fnt = _fonte_painel("SemiBold", tamanho * e)
                medidor = ImageDraw.Draw(Image.new("RGB", (8, 8)))
                while tamanho > 12 and fnt is not None and \
                        medidor.textbbox(
                            (0, 0), texto, font=fnt)[2] > \
                        (w - 44) * e:
                    tamanho -= 1
                    fnt = _fonte_painel("SemiBold", tamanho * e)
                _texto_painel(
                    d, 30 * e, 15 * e,
                    _reticencias(medidor, texto, fnt, (w - 44) * e),
                    fnt, cor)
                return img.resize((w, 30), Image.LANCZOS)

            aviso._foto = _foto_painel(chave, imagem)
            aviso.create_image(0, 0, anchor="nw", image=aviso._foto)

        aviso.bind("<Configure>", desenhar_aviso)

        def mostrar_aviso(texto, erro=True):
            estado_aviso.update(texto=texto, erro=erro)
            desenhar_aviso()

        cor_secundaria = "#3a3a42" if _escuro(self) else "#e8e8ed"
        for indice, usuario in enumerate(_usuarios.listar()):
            if indice:
                # divisoria recuada ate o nome (antes atravessava
                # embaixo do avatar, desalinhada da linha)
                divisoria = tk.Canvas(c, height=1, bg=self.CARD,
                                      highlightthickness=0, bd=0,
                                      cursor="arrow")
                divisoria.pack(fill="x", padx=(72, 14))

                def desenhar_divisoria(_e=None, canvas=divisoria):
                    w = canvas.winfo_width()
                    if w < 40:
                        return
                    canvas.delete("all")
                    canvas._foto = _img_divisoria(
                        w, self.BORDA, self.CARD)
                    canvas.create_image(0, 0, anchor="nw",
                                        image=canvas._foto)

                divisoria.bind("<Configure>", desenhar_divisoria)
            linha = tk.Frame(c, bg=self.CARD, cursor="arrow")
            linha.pack(fill="x", padx=14, pady=6)
            self._avatar_usuario(linha, usuario).pack(side="left",
                                                      padx=(0, 12))
            detalhe = ("Usuário atual" if usuario["id"] == atual["id"]
                       else "Senha definida" if usuario.get("senha")
                       else "Sem senha")
            # nome + detalhe em imagem 4x com reticencias: nome
            # longo nao empurra os botoes nem vaza do cartao, e o
            # detalhe do usuario atual vem em verde discreto
            textos = tk.Canvas(linha, width=180, height=50,
                               bg=self.CARD,
                               highlightthickness=0, bd=0,
                               cursor="arrow")
            textos.pack(side="left", fill="x", expand=True)
            cor_detalhe = ("#248a3d" if not _escuro(self)
                           else "#30d158") \
                if usuario["id"] == atual["id"] else self.SUB

            def desenhar_textos(_e=None, canvas=textos,
                                nome=usuario["nome"],
                                det=detalhe, cor_det=cor_detalhe):
                w = canvas.winfo_width()
                if w < 60:
                    return
                chave = ("nome-usuario", w, nome, det, self.TXT,
                         cor_det, self.CARD)

                def imagem():
                    from PIL import Image, ImageDraw
                    e = 4
                    img = Image.new("RGB", (w * e, 50 * e),
                                    _rgb(self.CARD))
                    d = ImageDraw.Draw(img, "RGBA")
                    medidor = ImageDraw.Draw(
                        Image.new("RGB", (8, 8)))
                    fnt_nome = _fonte_painel("SemiBold", 20 * e)
                    fnt_det = _fonte_painel("Regular", 15 * e)
                    _texto_painel(
                        d, 0, 16 * e,
                        _reticencias(medidor, nome, fnt_nome,
                                     (w - 6) * e),
                        fnt_nome, self.TXT)
                    _texto_painel(
                        d, 0, 39 * e,
                        _reticencias(medidor, det, fnt_det,
                                     (w - 6) * e),
                        fnt_det, cor_det)
                    return img.resize((w, 50), Image.LANCZOS)

                canvas.delete("all")
                canvas._foto = _foto_painel(chave, imagem)
                canvas.create_image(0, 0, anchor="nw",
                                    image=canvas._foto)

            textos.bind("<Configure>", desenhar_textos)
            if usuario["id"] != atual["id"]:
                senha = None
                if usuario.get("senha"):
                    # antes um retangulo cinza sem borda, sem
                    # dizer que era senha; agora a mesma moldura
                    # dos outros campos, pontinhos no centro
                    moldura_senha, senha = \
                        self._moldura_campo_usuario(
                            linha, senha=True, largura=150,
                            centro=True)
                    moldura_senha.pack(side="left", padx=(0, 8))

                def trocar(uid=usuario["id"], campo=senha):
                    try:
                        entrou = _usuarios.trocar(
                            uid, campo.get() if campo else "")
                    except ValueError as erro:
                        mostrar_aviso(str(erro))
                        return
                    self.cfg = ler_config()
                    self._recarregar_pagina("usuarios")
                    # aviso depois de recarregar: a pagina nova tem o seu
                    pagina = self.paginas.get("usuarios")
                    if pagina is not None:
                        pagina.after(50, lambda: None)
                    print("usuario trocado:", entrou["nome"])

                BotaoPilula(linha, self.CARD, "Trocar", trocar,
                            cor=self.AZUL).pack(side="left")
                estado_apagar = {"confirmou": False}

                def apagar(uid=usuario["id"], estado=estado_apagar,
                           nome=usuario["nome"]):
                    if not estado["confirmou"]:
                        estado["confirmou"] = True
                        mostrar_aviso(
                            f"Apagar {nome} apaga as configurações, "
                            "áreas e arquivos dele. Toque em Apagar de "
                            "novo pra confirmar.")
                        return
                    try:
                        _usuarios.apagar(uid)
                    except ValueError as erro:
                        mostrar_aviso(str(erro))
                        return
                    self._recarregar_pagina("usuarios")

                BotaoPilula(linha, self.CARD, "Apagar", apagar,
                            cor=cor_secundaria,
                            fg="#ff3b30").pack(
                                side="left", padx=(8, 0))
        self._texto(c, "Trocar de usuário guarda as coisas de quem "
                       "estava e traz as do outro. Feche os apps abertos "
                       "antes de trocar, pra nenhum salvar por cima das "
                       "coisas do outro usuário.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()

        # ----- o usuario atual: nome, avatar, foto, senha -----
        c2 = self._cartao(corpo, f"Você: {atual['nome']}")
        nome_campo = self._campo_usuario(c2, "Nome", valor=atual["nome"])
        botoes = tk.Frame(c2, bg=self.CARD, cursor="arrow")
        botoes.pack(fill="x", padx=(135, 14), pady=6)

        def salvar_nome():
            try:
                _usuarios.renomear(atual["id"], nome_campo.get())
            except ValueError as erro:
                mostrar_aviso(str(erro))
                return
            self._recarregar_pagina("usuarios")

        BotaoPilula(botoes, self.CARD, "Salvar nome", salvar_nome,
                    cor=self.AZUL).pack(side="left", padx=(0, 8))

        def escolher_foto():
            from macbook import (abrir_arquivo, salvar_arquivo)
            caminho = abrir_arquivo(
                title="Foto do usuário",
                filetypes=[("Imagens", "*.png *.jpg *.jpeg *.webp")])
            if caminho:
                try:
                    _usuarios.definir_foto(atual["id"], caminho)
                except ValueError as erro:
                    mostrar_aviso(str(erro))
                    return
                self._recarregar_pagina("usuarios")

        BotaoPilula(botoes, self.CARD, "Foto do avatar", escolher_foto,
                    cor=cor_secundaria, fg=self.TXT).pack(
                        side="left", padx=(0, 8))
        if atual.get("foto"):
            BotaoPilula(botoes, self.CARD, "Tirar foto",
                        lambda: (_usuarios.tirar_foto(atual["id"]),
                                 self._recarregar_pagina("usuarios")),
                        cor=cor_secundaria,
                        fg=self.TXT).pack(side="left")
        cores = tk.Frame(c2, bg=self.CARD, cursor="arrow")
        cores.pack(fill="x", padx=14, pady=4)
        tk.Label(cores, text="Cor do avatar", bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", 13), width=12, cursor="arrow",
                 anchor="w").pack(side="left")
        for cor in _usuarios.CORES_AVATAR:
            self._bolinha_cor_usuario(
                cores, cor, cor == atual["cor"],
                lambda cor=cor: (
                    _usuarios.definir_cor(atual["id"], cor),
                    self._recarregar_pagina("usuarios"))).pack(
                        side="left", padx=1)
        nova_senha = self._campo_usuario(c2, "Nova senha", senha=True)
        botoes2 = tk.Frame(c2, bg=self.CARD, cursor="arrow")
        botoes2.pack(fill="x", padx=(135, 14), pady=6)

        def salvar_senha():
            try:
                _usuarios.definir_senha(atual["id"],
                                        nova_senha.get().strip())
            except ValueError as erro:
                mostrar_aviso(str(erro))
                return
            mostrar_aviso("Senha salva. Ela vale na tela de bloqueio "
                          "e pra trocar pra você.", erro=False)
            nova_senha.delete(0, "end")

        BotaoPilula(botoes2, self.CARD, "Salvar senha", salvar_senha,
                    cor=self.AZUL).pack(side="left", padx=(0, 8))
        if atual.get("senha"):
            BotaoPilula(botoes2, self.CARD, "Tirar senha",
                        lambda: (_usuarios.definir_senha(atual["id"], ""),
                                 self._recarregar_pagina("usuarios")),
                        cor=cor_secundaria,
                        fg="#ff3b30").pack(side="left")
        self._texto(c2, "Senha só com números, pelo menos 4. Fica "
                        "guardada de forma segura neste computador "
                        "— nem o sistema sabe qual é.", tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

        # ----- criar outro usuario -----
        c3 = self._cartao(corpo, "Novo usuário")
        novo_nome = self._campo_usuario(c3, "Nome")
        nova = self._campo_usuario(c3, "Senha", senha=True)
        confirma = self._campo_usuario(c3, "Confirmar", senha=True)
        cor_escolhida = {"cor": _usuarios.CORES_AVATAR[
            len(_usuarios.listar()) % len(_usuarios.CORES_AVATAR)]}
        cores3 = tk.Frame(c3, bg=self.CARD, cursor="arrow")
        cores3.pack(fill="x", padx=14, pady=4)
        tk.Label(cores3, text="Cor do avatar", bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", 13), width=12, cursor="arrow",
                 anchor="w").pack(side="left")
        bolinhas = {}

        def desenhar_cores3():
            # redesenha a fileira com a bolinha escolhida anelada
            for bolinha in bolinhas.values():
                bolinha.destroy()
            bolinhas.clear()
            for cor in _usuarios.CORES_AVATAR:
                bolinha = self._bolinha_cor_usuario(
                    cores3, cor, cor == cor_escolhida["cor"],
                    lambda cor=cor: (
                        cor_escolhida.update(cor=cor),
                        desenhar_cores3()))
                bolinha.pack(side="left", padx=1)
                bolinhas[cor] = bolinha

        desenhar_cores3()

        def criar():
            if nova.get() != confirma.get():
                mostrar_aviso("As senhas não são iguais.")
                return
            try:
                _usuarios.criar(novo_nome.get(), nova.get().strip(),
                                cor_escolhida["cor"])
            except ValueError as erro:
                mostrar_aviso(str(erro))
                return
            self._recarregar_pagina("usuarios")

        botoes3 = tk.Frame(c3, bg=self.CARD, cursor="arrow")
        botoes3.pack(fill="x", padx=(135, 14), pady=6)
        BotaoPilula(botoes3, self.CARD, "Criar usuário", criar,
                    cor=self.AZUL).pack(side="left")
        self._texto(c3, "O novo usuário nasce com configurações, áreas "
                        "e pastas próprias, vazias. A senha pode ficar "
                        "vazia, mas aí qualquer um entra nele.", tamanho=11)
        tk.Frame(c3, bg=self.CARD, height=6).pack()

        c4 = self._cartao(corpo, "O nível de separação, sem fingir")
        self._texto(c4, "Dentro do Computador Retrô a separação é de "
                        "verdade: quem entra só vê as configurações, "
                        "áreas, notas, lembretes e arquivos dele, e a "
                        "senha de um não abre o outro. Mas por fora do "
                        "Retrô, quem tiver acesso aos arquivos deste "
                        "aparelho ainda enxerga as pastas dos outros "
                        "usuários. A senha separa o uso; ela não é um "
                        "cofre.")
        tk.Frame(c4, bg=self.CARD, height=6).pack()
        # assenta largura/altura ja na abertura e no recarregar
        # (a pagina nascia estreita/cortada, ver _assentar_usuarios)
        self.after(120, self._assentar_usuarios)
        self.after(500, self._assentar_usuarios)
        self.after(1100, self._assentar_usuarios)
    def _estado_linha(self, pai, texto, ligado):
        # estado com ponto colorido (verde ligado/conectado,
        # cinza sem), mesmo desenho do estado das outras
        # paginas; antes o valor era cinza igual nos dois casos
        canvas = tk.Canvas(pai, height=30, bg=self.CARD,
                           highlightthickness=0, bd=0,
                           cursor="arrow")
        canvas.pack(fill="x", padx=14, pady=(7, 9))
        cor = "#30d158" if ligado else "#8e8e93"

        def desenhar(_e=None):
            w = canvas.winfo_width()
            if w < 80:
                return
            foto, alt = _img_status_update(
                w, texto, cor, self.TXT, self.CARD, self.fonte)
            if canvas.winfo_height() != alt:
                canvas.configure(height=alt)
            canvas.delete("all")
            canvas._foto = foto
            canvas.create_image(0, 0, anchor="nw", image=foto)

        canvas.bind("<Configure>", desenhar)
        pai._tem_linha = True

    def _sec_wifi(self, corpo):
        # mesmo desenho das paginas polidas: uma linha por
        # fato, nota menor, sem lista de redes inventada.
        # O texto segue a conexao MEDIDA (dados_rede): PC no
        # cabo le Ethernet, Wi-Fi real le o SSID medido, UTM
        # SE no iPad mantem o texto de rede compartilhada, e
        # deteccao que falha diz que nao identificou, sem
        # chutar UTM (bug da foto de 2026-12-26 16:04).
        rede = getattr(self, "_rede_atual", None) or dados_rede()
        conectado = rede["conectado"]
        interface = rede["interface"]
        tipo = rede["tipo"]
        c = self._cartao(corpo, "Conexão")
        self._estado_linha(
            c, "Conectado" if conectado
            else "Sem conexão detectada", conectado)
        if tipo == "cabo":
            self._info(c, "Como chega", "Cabo de rede")
            self._texto(c, "Este computador está ligado por cabo "
                           "de rede, não é Wi-Fi.", tamanho=11)
        elif tipo == "wifi":
            if rede["ssid"]:
                self._info(c, "Rede", rede["ssid"])
            self._info(c, "Como chega", "Wi-Fi")
            self._texto(c, "Este aparelho está numa rede Wi-Fi"
                           + (f" chamada {rede['ssid']}."
                              if rede["ssid"] else
                              "; não consegui ler o nome dela."),
                        tamanho=11)
        elif tipo == "utm":
            self._info(c, "Como chega", "Rede compartilhada do UTM")
            self._texto(c, "O Wi-Fi de verdade é o do iPad; o UTM "
                           "entrega a internet pra máquina pela "
                           "rede compartilhada.", tamanho=11)
        else:
            self._info(c, "Como chega", "Não identificado")
            self._texto(c, "Não consegui identificar o tipo "
                           "desta conexão, então não vou chutar "
                           "se é cabo, Wi-Fi ou rede virtual.",
                        tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Trocar de rede")
        if tipo == "utm":
            self._info(c2, "Onde troca", "Ajustes do iPad")
            self._info(c2, "Aqui dentro", "Sem lista de redes")
            self._texto(c2, "Pra trocar de rede, é nos Ajustes "
                            "do iPad.", tamanho=11)
        else:
            self._info(c2, "Onde troca",
                       "Configurações de rede do sistema")
            self._info(c2, "Aqui dentro", "Sem lista de redes")
            self._texto(c2, "Pra trocar de rede ou entrar num "
                            "Wi-Fi, é nas configurações de rede "
                            "deste computador; aqui eu só mostro a "
                            "conexão atual, sem inventar lista.",
                        tamanho=11)
            editor = shutil.which("nm-connection-editor")
            if editor:
                def abrir_rede_sistema():
                    try:
                        subprocess.Popen(
                            [editor], stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            start_new_session=True)
                    except Exception:
                        pass
                self._botao(c2, "Abrir configurações de rede",
                            abrir_rede_sistema)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_bluetooth(self, corpo):
        # estado medido (info_bluetooth); o texto segue o
        # ambiente: no PC real nao existe iPad/UTM pra parear,
        # no UTM SE quem pareia e o iPad de verdade.
        estado = info_bluetooth()
        c = self._cartao(corpo, "Acessórios")
        self._estado_linha(c, estado, estado == "Ligado")
        if _no_utm():
            self._info(c, "Como conecta", "Pelo iPad")
            self._info(c, "Aqui dentro", "Teclado/mouse comuns")
            self._texto(c, "Acessórios Bluetooth se conectam pelo "
                           "iPad; dentro do UTM eles aparecem como "
                           "teclado/mouse comuns.", tamanho=11)
            tk.Frame(c, bg=self.CARD, height=6).pack()
            c2 = self._cartao(corpo, "Parear um acessório")
            self._info(c2, "Onde pareia", "Ajustes do iPad")
            self._info(c2, "Depois de parear",
                       "Aparece aqui como teclado/mouse")
            self._texto(c2, "Não há pareamento aqui dentro: quem "
                            "pareia é o iPad.", tamanho=11)
        elif estado == "Sem adaptador detectado":
            self._info(c, "Adaptador", "Nenhum encontrado")
            self._texto(c, "Não encontrei Bluetooth neste "
                           "computador. Com um adaptador Bluetooth "
                           "ligado nele, o pareamento é nas "
                           "configurações de Bluetooth do sistema.",
                        tamanho=11)
            tk.Frame(c, bg=self.CARD, height=6).pack()
            c2 = self._cartao(corpo, "Parear um acessório")
            self._info(c2, "Aqui dentro", "Sem pareamento")
            self._texto(c2, "Esta página só mostra o estado; ela "
                            "não pareia acessório nenhum.",
                        tamanho=11)
        else:
            self._info(c, "Como conecta", "Neste computador")
            self._texto(c, "Teclado, mouse e fone Bluetooth se "
                           "conectam neste computador; esta página "
                           "só mostra se o Bluetooth está ligado.",
                        tamanho=11)
            tk.Frame(c, bg=self.CARD, height=6).pack()
            c2 = self._cartao(corpo, "Parear um acessório")
            self._info(c2, "Onde pareia",
                       "Configurações de Bluetooth do sistema")
            self._texto(c2, "Pra parear um acessório novo, é nas "
                            "configurações de Bluetooth deste "
                            "computador.", tamanho=11)
            for comando in ("blueman-manager",
                            "gnome-control-center"):
                caminho = shutil.which(comando)
                if caminho:
                    def abrir_bluetooth(caminho=caminho):
                        try:
                            subprocess.Popen(
                                [caminho],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                                start_new_session=True)
                        except Exception:
                            pass
                    self._botao(c2, "Abrir configurações de "
                                    "Bluetooth", abrir_bluetooth)
                    break
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_bateria(self, corpo):
        # polimento visual: o estado vinha cru em ingles
        # ("82% • Charging"), o interruptor de economia era
        # morto (salvava a chave, nenhum codigo lia) e era um
        # cartao so sem cabecalho perdido no vazio. Agora o
        # mesmo desenho das paginas polidas: cartao Agora com
        # o nivel grande e a pilha desenhada na proporcao, e
        # cartao Carregamento com a fonte e a nota menor.
        # Interruptor removido, chave antiga intacta no config.
        nivel, estado, carregando = dados_bateria()
        c = self._cartao(corpo, "Agora")
        tela = tk.Canvas(c, height=108, bg=self.CARD,
                         highlightthickness=0, bd=0)
        tela.pack(fill="x", padx=14, pady=(6, 2))

        def desenhar(_e=None):
            if not tela.winfo_exists():
                return
            w = tela.winfo_width()
            if w < 200:
                tela.after(120, desenhar)
                return
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            img = Image.new("RGB", (w * E, 108 * E),
                            _rgb(self.CARD))
            d = ImageDraw.Draw(img)
            _texto_painel(
                d, 2 * E, 38 * E,
                "—" if nivel is None else f"{nivel}%",
                _fonte_painel("Light", 50 * E), self.TXT)
            _texto_painel(d, 4 * E, 84 * E, estado,
                          _fonte_painel("Regular", 15 * E),
                          self.SUB)
            # pilha desenhada a direita, na proporcao do nivel
            if carregando or estado == "Carregada":
                cor = "#30d158"
            elif nivel is not None and nivel <= 20:
                cor = "#ff9f0a"
            else:
                cor = self.TXT
            x1, y1 = (w - 34 - 150) * E, 23 * E
            x2, y2 = (w - 34) * E, 85 * E
            d.rounded_rectangle(
                [x2, 42 * E, x2 + 7 * E, 66 * E], radius=3 * E,
                fill=_rgb(self.BORDA))
            d.rounded_rectangle(
                [x1, y1, x2, y2], radius=16 * E,
                outline=_rgb(self.BORDA), width=2 * E)
            if nivel:
                larg = (142 * nivel // 100) * E
                d.rounded_rectangle(
                    [x1 + 4 * E, y1 + 4 * E,
                     x1 + 4 * E + larg, y2 - 4 * E],
                    radius=max(2 * E, min(12 * E, larg // 2)),
                    fill=_rgb(cor))
            if carregando:
                # raio desenhado (sem emoji/glifo), branco sobre
                # a carga ou na cor da carga sobre o vazio
                cx, cy = (x1 + x2) // 2, 54 * E
                cor_raio = self.CARD if nivel > 55 else cor
                d.polygon(
                    [(cx + 6 * E, cy - 20 * E),
                     (cx - 9 * E, cy + 3 * E),
                     (cx - 1 * E, cy + 3 * E),
                     (cx - 6 * E, cy + 20 * E),
                     (cx + 9 * E, cy - 3 * E),
                     (cx + 1 * E, cy - 3 * E)],
                    fill=_rgb(cor_raio))
            tela.delete("all")
            tela._foto = ImageTk.PhotoImage(
                img.resize((w, 108), Image.LANCZOS))
            tela.create_image(0, 0, anchor="nw", image=tela._foto)
        tela.bind("<Configure>", lambda _e: desenhar())
        tk.Frame(c, bg=self.CARD, height=6).pack()

        fonte = ("Tomada" if estado in ("Carregando", "Carregada",
                                        "Não está carregando")
                 else "Bateria" if estado == "Na bateria"
                 else "—")
        c2 = self._cartao(corpo, "Carregamento")
        self._info(c2, "Fonte de energia", fonte)
        self._texto(c2, "O nível e o estado vêm da bateria "
                        "deste aparelho, medidos agora.",
                    tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_geral(self, corpo):
        uso = shutil.disk_usage("/")
        mem = memoria()
        c = self._cartao(corpo, "Sobre")
        self._info(c, "Nome", "Computador Retrô")
        self._info(c, "Versão", versao_atual())
        self._info(c, "Memória", gb(mem.get("MemTotal", 0)))
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Armazenamento")
        self._info(c2, "Disco",
                   f"{gb(uso.free)} livre de {gb(uso.total)}")
        barra = tk.Canvas(c2, height=46, bg=self.CARD,
                          highlightthickness=0)
        barra.pack(fill="x", padx=14, pady=(6, 5))
        def _desenhar_barra():
            barra.delete("all")
            w = barra.winfo_width()
            if w < 60:
                return
            # barra e legenda inteiras em imagem 4x reduzida:
            # trilha e segmento em gradiente delicado com fio
            # de luz no topo, bolinhas e texto da legenda
            # antisserrilhados (antes a legenda era canvas 1x,
            # com bolinha facetada e texto serrilhado)
            from PIL import Image, ImageDraw, ImageTk
            e, altura = 4, 46
            escuro = _escuro(self)
            img = Image.new("RGB", (w * e, altura * e),
                            _rgb(self.CARD))
            # trilha em gradiente recortada na pilula
            mascara = Image.new("L", img.size, 0)
            ImageDraw.Draw(mascara).rounded_rectangle(
                [0, 0, w * e - 1, 18 * e - 1], radius=9 * e,
                fill=255)
            grad = Image.new("RGB", img.size)
            gd = ImageDraw.Draw(grad)
            topo = (66, 66, 76) if escuro else (236, 236, 242)
            base = (52, 52, 62) if escuro else (222, 222, 231)
            for y in range(18 * e):
                gd.line([(0, y), (w * e, y)],
                        fill=_mistura(topo, base, y / (18 * e - 1)))
            img.paste(grad, (0, 0), mascara)
            # segmento usado de verdade, com largura minima pra
            # ler como segmento (antes virava um pontinho azul)
            largura = max(26, w * uso.used / max(uso.total, 1))
            fim = w if largura >= w - 14 else largura - 3
            mascara = Image.new("L", img.size, 0)
            md = ImageDraw.Draw(mascara)
            if fim >= w:
                md.rounded_rectangle(
                    [0, 0, w * e - 1, 18 * e - 1], radius=9 * e,
                    fill=255)
            else:
                # ponta esquerda redonda, lado direito reto,
                # com respiro entre usado e livre, igual aos
                # segmentos da barra do Mac
                md.pieslice([0, 0, 18 * e - 1, 18 * e - 1],
                            90, 270, fill=255)
                md.rectangle([9 * e, 0, fim * e, 18 * e - 1],
                             fill=255)
            grad = Image.new("RGB", img.size)
            gd = ImageDraw.Draw(grad)
            azul = _rgb(self.AZUL)
            topo = _mistura(azul, (255, 255, 255), 0.18)
            base = _mistura(azul, (0, 0, 0), 0.05)
            for y in range(18 * e):
                gd.line([(0, y), (w * e, y)],
                        fill=_mistura(topo, base, y / (18 * e - 1)))
            img.paste(grad, (0, 0), mascara)
            d = ImageDraw.Draw(img, "RGBA")
            # fio de luz no topo da barra, sem contorno duro
            d.line([(10 * e, 0.7 * e), ((w - 10) * e, 0.7 * e)],
                   fill=(255, 255, 255, 90), width=3)
            # legenda: bolinha centrada no texto, segundo item
            # logo depois do primeiro (medido na fonte)
            fnt = _fonte_painel("Regular", 16 * e)
            rotulo_usado = f"Usado {gb(uso.used)}"
            d.ellipse([1 * e, 29 * e, 11 * e, 39 * e],
                      fill=azul)
            larg_usado = _texto_painel(d, 16 * e, 34 * e,
                                       rotulo_usado, fnt,
                                       self.SUB)
            x_livre = 16 + larg_usado / e + 20
            # bolinha do livre em tom presente: na cor da
            # trilha ela sumia sobre o cartao branco
            d.ellipse([x_livre * e, 29 * e, (x_livre + 10) * e,
                       39 * e],
                      fill=(85, 85, 95) if escuro
                      else (211, 211, 224),
                      outline=(106, 106, 118) if escuro
                      else (188, 188, 203), width=3)
            _texto_painel(d, (x_livre + 15) * e, 34 * e,
                          f"Livre {gb(uso.free)}", fnt, self.SUB)
            foto = ImageTk.PhotoImage(
                img.resize((w, altura), Image.LANCZOS))
            barra._foto_barra = foto
            barra.create_image(0, 0, anchor="nw", image=foto)
        barra.bind("<Configure>", lambda e: _desenhar_barra())
        c3 = self._cartao(corpo, "Idioma, data e teclado")
        _idiomas = {"pt-BR": "Português (Brasil)", "en": "English",
                    "es": "Español"}
        self._info(c3, "Idioma e região",
                   _idiomas.get(self.cfg.get("idioma"), "Português (Brasil)"))
        from macbook import formatar_hora as _fmt_hora
        self._info(c3, "Data e hora",
                   _agora_demo().strftime("%d/%m/%Y ")
                   + _fmt_hora(_agora_demo(), self.cfg,
                               segundos=False))
        self._popup(c3, "teclado", "Teclado",
                    [("br", "Português (BR)"), ("us", "Inglês (EUA)"),
                     ("es", "Espanhol")],
                    lambda v: rodar(["setxkbmap", v]))
        c4 = self._cartao(corpo, "Atualizações")
        self._navegacao(c4, "Atualização de Software", "atualizacoes",
                        versao_atual())
        self._info(c4, "De onde vem",
                   "GitHub: programacaogu/computador-retro")
        tk.Frame(c4, bg=self.CARD, height=6).pack()
        # Configuração inicial estilo MacBook (2026-12-19): roda
        # sozinha só na primeira vez; aqui dá pra reabrir e testar
        c5 = self._cartao(corpo, "Configuração Inicial")
        self._texto(c5, "O assistente de boas-vindas igual ao do "
                        "MacBook: idioma, Wi-Fi, atualização, conta, "
                        "aparência e papel de parede.")
        def _refazer_setup():
            import subprocess as _sp
            _sp.Popen([sys.executable,
                       os.path.join(os.path.dirname(
                           os.path.abspath(__file__)),
                           "configuracao_inicial.py"), "--reabrir"])
        self._botao(c5, "Refazer configuração inicial", _refazer_setup)
        tk.Frame(c5, bg=self.CARD, height=6).pack()

    def _sec_datahora(self, corpo):
        """Data e Hora igual ao MacBook: relogio ao vivo com
        segundos, formato 24/12h e opcoes do relogio da barra
        de menus valendo de verdade (barra e tela de bloqueio
        leem o mesmo config), fuso real detectado do sistema.
        Nada de ajustar a hora na mao: no UTM quem entrega a
        hora e o iPad, entao aqui so muda como ela aparece."""
        from macbook import formatar_hora as _fmt
        dias = ["segunda-feira", "terça-feira", "quarta-feira",
                "quinta-feira", "sexta-feira", "sábado", "domingo"]
        meses = ["janeiro", "fevereiro", "março", "abril", "maio",
                 "junho", "julho", "agosto", "setembro", "outubro",
                 "novembro", "dezembro"]
        # polimento visual: exemplos dos interruptores eram
        # fixos ("sab." / "19 de dez.") e mentiam no resto do
        # ano -- agora sao o dia/data de hoje de verdade; as
        # notas descem pro tamanho menor das paginas polidas;
        # o titulo "Fuso horario" repetia a primeira linha do
        # cartao; e o cartao Agora era so a hora perdida num
        # vazio a direita, ganhou o relogio analogico desenhado
        # (hora real, redesenha junto no mesmo segundo).
        c = self._cartao(corpo, "Agora")
        tela = tk.Canvas(c, height=108, bg=self.CARD,
                         highlightthickness=0, bd=0)
        tela.pack(fill="x", padx=14, pady=(6, 2))

        def desenhar(_e=None):
            if not tela.winfo_exists():
                return
            w = tela.winfo_width()
            if w < 200:
                tela.after(120, desenhar)
                return
            agora_dt = _agora_demo()
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            img = Image.new("RGB", (w * E, 108 * E),
                            _rgb(self.CARD))
            d = ImageDraw.Draw(img)
            hora = _fmt(agora_dt, self.cfg, segundos=True)
            _texto_painel(d, 2 * E, 38 * E, hora,
                          _fonte_painel("Light", 50 * E),
                          self.TXT)
            data = (f"{dias[agora_dt.weekday()].capitalize()}, "
                    f"{agora_dt.day} de {meses[agora_dt.month - 1]} "
                    f"de {agora_dt.year}")
            _texto_painel(d, 4 * E, 84 * E, data,
                          _fonte_painel("Regular", 15 * E),
                          self.SUB)
            # relogio analogico a direita, desenhado na hora
            import math
            cx, cy, r = (w - 62) * E, 54 * E, 42 * E
            d.ellipse([cx - r, cy - r, cx + r, cy + r],
                      fill=_rgb(self.CARD),
                      outline=_rgb(self.BORDA), width=2 * E)
            for k in range(12):
                ang = k * math.pi / 6
                r1 = r - (9 if k % 3 == 0 else 6) * E
                d.line([cx + r1 * math.sin(ang),
                        cy - r1 * math.cos(ang),
                        cx + (r - 3 * E) * math.sin(ang),
                        cy - (r - 3 * E) * math.cos(ang)],
                       fill=_rgb(self.SUB),
                       width=(3 if k % 3 == 0 else 2) * E)
            def ponteiro(angulo, comp, largura, cor):
                d.line([cx, cy,
                        cx + comp * math.sin(angulo),
                        cy - comp * math.cos(angulo)],
                       fill=_rgb(cor), width=largura * E)
            ponteiro((agora_dt.hour % 12 + agora_dt.minute / 60)
                     * math.pi / 6, r - 16 * E, 5, self.TXT)
            ponteiro((agora_dt.minute + agora_dt.second / 60)
                     * math.pi / 30, r - 9 * E, 4, self.TXT)
            ponteiro(agora_dt.second * math.pi / 30,
                     r - 6 * E, 2, "#ff9f0a")
            d.ellipse([cx - 3 * E, cy - 3 * E,
                       cx + 3 * E, cy + 3 * E],
                      fill=_rgb("#ff9f0a"))
            tela.delete("all")
            tela._foto = ImageTk.PhotoImage(
                img.resize((w, 108), Image.LANCZOS))
            tela.create_image(0, 0, anchor="nw", image=tela._foto)
            tela.after(1000, desenhar)
        tela.bind("<Configure>", lambda _e: desenhar())
        tk.Frame(c, bg=self.CARD, height=6).pack()

        c2 = self._cartao(corpo, "Formato da hora")
        self._radio(c2, "formato_hora",
                    [("24", "24 horas"), ("12", "12 horas")])
        self._toggle(c2, "relogio_segundos",
                     "Mostrar segundos na barra de menus",
                     "O relógio do topo conta os segundos, "
                     "igual ao MacBook.")
        hoje = _agora_demo()
        dias_curtos = ["seg.", "ter.", "qua.", "qui.", "sex.",
                       "sáb.", "dom."]
        meses_curtos = ["jan.", "fev.", "mar.", "abr.", "mai.",
                        "jun.", "jul.", "ago.", "set.", "out.",
                        "nov.", "dez."]
        self._toggle(c2, "relogio_dia_semana",
                     "Mostrar o dia da semana",
                     f"“{dias_curtos[hoje.weekday()]}” antes da "
                     "data, no topo da tela.",
                     padrao=True)
        self._toggle(c2, "relogio_data", "Mostrar a data",
                     f"“{hoje.day} de "
                     f"{meses_curtos[hoje.month - 1]}” antes da "
                     "hora, no topo.",
                     padrao=True)
        self._texto(c2, "O formato vale na hora na barra de "
                        "menus e na tela de bloqueio.",
                    tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

        # fuso real: TZ do ambiente ou /etc/localtime do sistema
        zona = os.environ.get("TZ", "").strip()
        if not zona:
            try:
                destino = os.readlink("/etc/localtime")
                zona = destino.split("zoneinfo/")[-1]
            except Exception:
                zona = ""
        nomes = {"America/Sao_Paulo": "América/São Paulo",
                 "America/Fortaleza": "América/Fortaleza",
                 "America/Manaus": "América/Manaus",
                 "America/Rio_Branco": "América/Rio Branco",
                 "America/Noronha": "América/Noronha",
                 "Etc/UTC": "UTC"}
        nome_zona = nomes.get(
            zona, zona.replace("_", " ").replace("/", " / ")
            or "Fuso do sistema")
        desloc = -time.timezone // 3600
        if time.daylight and time.localtime().tm_isdst:
            desloc += 1
        sinal = "-" if desloc < 0 else "+"
        c3 = self._cartao(corpo, "Fuso")
        self._info(c3, "Fuso horário", nome_zona)
        self._info(c3, "Diferença pro horário mundial",
                   f"GMT{sinal}{abs(desloc)}" if desloc else "GMT")
        self._info(c3, "Horário de verão",
                   "Em vigor agora" if (time.daylight and
                                        time.localtime().tm_isdst)
                   else "Não está em vigor")
        if _no_utm():
            self._texto(c3, "No UTM SE quem entrega a hora é o "
                            "iPad, então ela já vem certa de lá; "
                            "aqui você só muda como ela aparece "
                            "na tela.", tamanho=11)
        else:
            self._texto(c3, "A hora vem do relógio deste "
                            "computador; aqui você só muda como "
                            "ela aparece na tela.", tamanho=11)
        tk.Frame(c3, bg=self.CARD, height=8).pack()

    def _sec_acessibilidade(self, corpo):
        # mesmo desenho das paginas polidas: o subtitulo
        # prometia "Visao e movimento" sem nenhum controle de
        # movimento, era um cartao so perdido no vazio e dois
        # textos prometiam o que o codigo nao faz --
        # "efeitos de vidro" (so o compositor das janelas
        # desliga; o vidro desenhado nos apps continua) e
        # "Texto em Negrito / fonte maior e mais forte" (so
        # poe a Noto Sans em 14, peso igual). Agora tres
        # cartoes, uma linha por fato e nota menor, dizendo
        # exatamente o que cada interruptor faz; chaves do
        # config iguais, nenhum controle novo.
        c = self._cartao(corpo, "Área de trabalho")
        self._toggle(c, "zoom", "Ícones Maiores",
                     "Os ícones da área de trabalho passam do "
                     "tamanho 48 para 64.",
                     ao_mudar=self._aplicar_acessibilidade)
        self._texto(c, "Janelas, Dock e apps não aumentam.",
                    tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Janelas")
        self._toggle(c2, "reduzir_transparencia",
                     "Reduzir Transparência",
                     "Desliga o compositor das janelas do sistema.",
                     ao_mudar=self._aplicar_acessibilidade)
        self._texto(c2, "O vidro desenhado dentro dos apps "
                        "(Dock, Ilha e menus) continua igual. "
                        "Ao desligar, o compositor volta a ligar.",
                    tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(corpo, "Texto")
        base = int(self.cfg.get("tamanho_texto", 12))
        desc = ("A fonte do sistema fica no tamanho 14, igual "
                "ao tamanho Grande de Aparência."
                if base >= 14 else
                f"A fonte do sistema passa para o tamanho 14, "
                f"em vez de {base}.")
        self._toggle(c3, "texto_negrito", "Texto Maior", desc,
                     ao_mudar=self._aplicar_acessibilidade)
        self._texto(c3, "Só o tamanho muda: o peso da letra "
                        "continua o mesmo, sem negrito. Ao "
                        "desligar, volta o tamanho escolhido "
                        "em Aparência.", tamanho=11)
        tk.Frame(c3, bg=self.CARD, height=6).pack()

    def _sec_aparencia(self, corpo):
        # mesmo desenho das paginas polidas: o cartao repetia o
        # titulo da pagina, as notas estavam no tamanho das
        # linhas e tres textos prometiam alem do codigo -- o
        # Liquid Glass so mexe na opacidade da moldura das
        # janelas (frame_opacity 92/100, o vidro desenhado nos
        # apps nao muda) e o tamanho do texto so vale pras
        # letras dos Ajustes ao reabrir (self.fonte), sem nota
        # nenhuma dizendo isso. Agora cabecalho que nao repete,
        # nota menor e uma linha por fato. Mesmos controles e
        # mesmas chaves; de quebra o tamanho salva como numero
        # (antes o arquivo guardava texto e a memoria numero).
        c = self._cartao(corpo, "Claro ou escuro")
        self._previa_aparencia(c)
        self._texto(c, "Escolha pela prévia. Esta janela só troca "
                       "de claro ou escuro ao reabrir os Ajustes.",
                    tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        cd = self._cartao(corpo, "Cor de destaque")
        self._cores_destaque(cd)
        self._texto(cd, "Pinta a seleção da lista, os botões, os "
                        "controles deslizantes e a barra de "
                        "armazenamento. Vale na hora nesta janela; "
                        "os menus pegam a cor nova quando abrem "
                        "de novo.", tamanho=11)
        tk.Frame(cd, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Liquid Glass")
        self._radio(c2, "liquid_glass",
                    [("transparente", "Transparente"), ("tingido", "Tingido")],
                    self._aplicar_aparencia)
        self._texto(c2, "Mexeu só na moldura das janelas do "
                        "sistema: Transparente deixa a moldura um "
                        "pouco translúcida, Tingido deixa a moldura "
                        "fechada. O vidro desenhado na Dock, na "
                        "Ilha e nos menus continua igual.",
                    tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(corpo, "Tamanho do texto")
        self._radio(c3, "tamanho_texto", [("11", "Pequeno"), ("12", "Normal"),
                                          ("14", "Grande")],
                    self._aplicar_tamanho_texto)
        self._texto(c3, "Pequeno 11, Normal 12, Grande 14. Vale "
                        "pras letras dos Ajustes ao reabrir; os "
                        "outros apps não mudam.", tamanho=11)
        tk.Frame(c3, bg=self.CARD, height=6).pack()

    def _aplicar_tamanho_texto(self, valor):
        # numero no config, igual ao padrao (antes o _radio
        # salvava texto e o lambda so mudava a memoria)
        self.cfg["tamanho_texto"] = int(valor)
        salvar_config(self.cfg)


    def _previa_aparencia(self, pai):
        # Prévia Claro/Escuro igual à dos Ajustes do MacBook:
        # dois mini desktops desenhados em imagem 4x (papel de
        # parede aurora de verdade, barra de menus, janela com
        # lateral e Dock de vidro), anel na cor de destaque no
        # escolhido e bolinha de rádio embaixo do nome. Clicar
        # salva e aplica de verdade (antes era só um segmentado
        # Claro/Escuro sem mostrar como fica).
        altura = 198
        tela = tk.Canvas(pai, height=altura, bg=self.CARD,
                         highlightthickness=0, bd=0, cursor="hand2")
        tela.pack(fill="x", padx=14, pady=(10, 2))
        estado = {"hover": None}
        opcoes = [("claro", "Claro"), ("escuro", "Escuro")]

        def geometria(w):
            margem, vao = 6, 22
            larg = (w - margem * 2 - vao) / 2
            return [(margem + i * (larg + vao), larg)
                    for i in range(2)]

        def desenhar(_e=None):
            w = tela.winfo_width()
            if w < 460:
                return
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
            e = 4
            img = Image.new("RGB", (w * e, altura * e),
                            _rgb(self.CARD))
            d = ImageDraw.Draw(img, "RGBA")
            atual = self.cfg.get("aparencia", "claro")
            if atual not in ("claro", "escuro"):
                atual = "claro"
            acento = _rgb(self.AZUL)
            # papel de parede de verdade, recortado por cartão
            papel = None
            try:
                caminho = os.path.join(
                    os.path.dirname(os.path.abspath(__file__)),
                    "..", "assets", "papel-de-parede-aurora.jpg")
                papel = Image.open(caminho).convert("RGB")
            except Exception:
                papel = None
            for i, (valor, nome) in enumerate(opcoes):
                x, larg = geometria(w)[i]
                escuro = valor == "escuro"
                escolhido = valor == atual
                topo, alt_previa = 4, 148
                # sombra desfocada do cartão de prévia
                sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
                ImageDraw.Draw(sombra).rounded_rectangle(
                    [(x + 2) * e, (topo + 5) * e,
                     (x + larg - 2) * e, (topo + alt_previa) * e],
                    radius=14 * e, fill=(0, 0, 0, 52))
                img.paste(Image.alpha_composite(
                    img.convert("RGBA"),
                    sombra.filter(ImageFilter.GaussianBlur(5 * e))
                ).convert("RGB"), (0, 0))
                d = ImageDraw.Draw(img, "RGBA")
                # mini desktop: aurora dentro do canto arredondado
                if papel is not None:
                    mini = papel.resize(
                        (round(larg * e), alt_previa * e),
                        Image.LANCZOS)
                    if escuro:
                        mini = Image.blend(
                            mini, Image.new("RGB", mini.size,
                                            (8, 10, 22)), 0.34)
                else:
                    mini = Image.new(
                        "RGB", (round(larg * e), alt_previa * e),
                        (18, 60, 80) if not escuro else (10, 14, 30))
                mascara = Image.new("L", mini.size, 0)
                ImageDraw.Draw(mascara).rounded_rectangle(
                    [0, 0, mini.size[0] - 1, mini.size[1] - 1],
                    radius=14 * e, fill=255)
                img.paste(mini, (round(x * e), topo * e), mascara)
                d = ImageDraw.Draw(img, "RGBA")
                # barra de menus translúcida do mini desktop
                barra = (28, 28, 34, 205) if escuro \
                    else (246, 246, 250, 215)
                d.rounded_rectangle(
                    [x * e, topo * e, (x + larg) * e,
                     (topo + 17) * e], radius=14 * e, fill=barra)
                d.rectangle([x * e, (topo + 10) * e,
                             (x + larg) * e, (topo + 17) * e],
                            fill=barra)
                cor_menu = "#f5f5f7" if escuro else "#1d1d1f"
                fnt_menu = _fonte_painel("SemiBold", 11 * e)
                _texto_painel(d, (x + 12) * e, (topo + 8.5) * e,
                              "Retrô", fnt_menu, cor_menu)
                _texto_painel(d, (x + larg - 12) * e,
                              (topo + 8.5) * e, time.strftime("%H:%M"),
                              _fonte_painel("Regular", 11 * e),
                              cor_menu, ancora="r")
                # Ilha fechada preta no topo, sem câmera/relógio
                d.rounded_rectangle(
                    [(x + larg / 2 - 30) * e, (topo + 3) * e,
                     (x + larg / 2 + 30) * e, (topo + 14) * e],
                    radius=6 * e, fill=(0, 0, 0, 255))
                # janela do mini desktop
                jx, jy = x + larg * 0.16, topo + 30
                jw, jh = larg * 0.68, 82
                d.rounded_rectangle(
                    [(jx + 1) * e, (jy + 4) * e,
                     (jx + jw - 1) * e, (jy + jh + 2) * e],
                    radius=10 * e, fill=(0, 0, 0, 70))
                fundo_j = (30, 30, 34, 242) if escuro \
                    else (248, 248, 251, 246)
                d.rounded_rectangle(
                    [jx * e, jy * e, (jx + jw) * e, (jy + jh) * e],
                    radius=10 * e, fill=fundo_j)
                # lateral da janela + seleção na cor de destaque
                lado_j = (40, 40, 46, 255) if escuro \
                    else (238, 238, 244, 255)
                d.rounded_rectangle(
                    [jx * e, jy * e, (jx + jw * 0.34) * e,
                     (jy + jh) * e], radius=10 * e, fill=lado_j)
                d.rectangle([(jx + jw * 0.24) * e, jy * e,
                             (jx + jw * 0.34) * e, (jy + jh) * e],
                            fill=lado_j)
                for k, cor in enumerate(
                        [(255, 95, 86), (255, 189, 46),
                         (39, 201, 63)]):
                    cx = jx + 13 + k * 13
                    d.ellipse([(cx - 4) * e, (jy + 9) * e,
                               (cx + 4) * e, (jy + 17) * e],
                              fill=cor + (255,))
                linha = (120, 120, 130, 255) if escuro \
                    else (198, 198, 208, 255)
                for k in range(4):
                    ly = jy + 30 + k * 15
                    if k == 1:
                        d.rounded_rectangle(
                            [(jx + 8) * e, (ly - 6) * e,
                             (jx + jw * 0.34 - 8) * e,
                             (ly + 6) * e], radius=6 * e,
                            fill=acento + (70,))
                    d.rounded_rectangle(
                        [(jx + 14) * e, (ly - 2) * e,
                         (jx + jw * 0.34 - 16) * e, (ly + 2) * e],
                        radius=2 * e, fill=linha)
                titulo_j = "#f5f5f7" if escuro else "#1d1d1f"
                _texto_painel(d, (jx + jw * 0.42) * e, (jy + 18) * e,
                              nome, _fonte_painel("SemiBold", 15 * e),
                              titulo_j)
                for k in range(3):
                    ly = jy + 38 + k * 17
                    d.rounded_rectangle(
                        [(jx + jw * 0.42) * e, (ly - 3) * e,
                         (jx + jw - 16 - k * 22) * e, (ly + 3) * e],
                        radius=3 * e, fill=linha)
                # Dock de vidro flutuando no mini desktop
                dw, dh = larg * 0.62, 24
                dx, dy = x + (larg - dw) / 2, topo + alt_previa - 32
                d.rounded_rectangle(
                    [dx * e, dy * e, (dx + dw) * e, (dy + dh) * e],
                    radius=9 * e,
                    fill=(40, 44, 54, 165) if escuro
                    else (235, 240, 248, 150),
                    outline=(255, 255, 255, 110), width=3)
                cores_dock = [(10, 132, 255), (48, 209, 88),
                              (255, 69, 58), (191, 90, 242),
                              (255, 159, 10), (100, 210, 255),
                              (142, 142, 147)]
                passo = dw / (len(cores_dock) + 0.6)
                for k, cor in enumerate(cores_dock):
                    cx = dx + passo * (k + 0.8)
                    d.rounded_rectangle(
                        [(cx - 7) * e, (dy + 5) * e,
                         (cx + 7) * e, (dy + 19) * e],
                        radius=4 * e, fill=cor + (255,))
                # anel do escolhido / contorno delicado dos outros
                if escolhido:
                    d.rounded_rectangle(
                        [(x - 2.5) * e, (topo - 2.5) * e,
                         (x + larg + 2.5) * e,
                         (topo + alt_previa + 2.5) * e],
                        radius=16 * e, outline=acento + (255,),
                        width=round(2.6 * e))
                else:
                    borda = acento + (120,) \
                        if estado["hover"] == valor \
                        else (0, 0, 0, 36)
                    d.rounded_rectangle(
                        [x * e, topo * e, (x + larg) * e,
                         (topo + alt_previa) * e],
                        radius=14 * e, outline=borda, width=4)
                # nome + bolinha de rádio centrados embaixo
                cy = topo + alt_previa + 24
                fnt = _fonte_painel(
                    "SemiBold" if escolhido else "Regular", 17 * e)
                larg_nome = fnt.getlength(nome) / e \
                    if fnt is not None else 50
                cx = x + larg / 2
                rx = cx - (larg_nome + 26) / 2 + 8
                if escolhido:
                    d.ellipse([(rx - 8) * e, (cy - 8) * e,
                               (rx + 8) * e, (cy + 8) * e],
                              fill=acento + (255,))
                    d.ellipse([(rx - 3) * e, (cy - 3) * e,
                               (rx + 3) * e, (cy + 3) * e],
                              fill=(255, 255, 255, 255))
                else:
                    d.ellipse([(rx - 8) * e, (cy - 8) * e,
                               (rx + 8) * e, (cy + 8) * e],
                              outline=_rgb(self.SUB) + (255,),
                              width=round(1.6 * e))
                _texto_painel(d, (rx + 16) * e, cy * e, nome, fnt,
                              self.TXT)
            tela.delete("all")
            tela._foto = ImageTk.PhotoImage(
                img.resize((w, altura), Image.LANCZOS))
            tela.create_image(0, 0, anchor="nw", image=tela._foto)

        def valor_em(evento):
            w = tela.winfo_width()
            for i, (x, larg) in enumerate(geometria(w)):
                if x - 4 <= evento.x <= x + larg + 4 \
                        and evento.y <= altura - 8:
                    return opcoes[i][0]
            return None

        def clicar(evento):
            valor = valor_em(evento)
            if valor is None or valor == self.cfg.get("aparencia"):
                return
            self.cfg["aparencia"] = valor
            salvar_config(self.cfg)
            self._aplicar_aparencia(valor)
            desenhar()

        def mover(evento):
            valor = valor_em(evento)
            if valor != estado["hover"]:
                estado["hover"] = valor
                desenhar()

        tela.bind("<Configure>", desenhar)
        tela.bind("<Button-1>", clicar)
        tela.bind("<Motion>", mover)
        tela.bind("<Leave>", lambda _e: (
            estado.update(hover=None), desenhar()))

    def _cores_destaque(self, pai):
        # bolinhas de cor igual as do MacBook: desenhadas em 4x,
        # escolhida com anel e sinal de certo, nome a direita
        linha = tk.Canvas(pai, height=52, bg=self.CARD,
                          highlightthickness=0, bd=0, cursor="hand2")
        linha.pack(fill="x", padx=14, pady=(8, 2))
        passo, raio, cy = 46, 15, 26

        def desenhar(_e=None):
            w = linha.winfo_width()
            if w < 200:
                return
            from PIL import Image, ImageDraw, ImageTk
            e = 4
            img = Image.new("RGB", (w * e, 52 * e), _rgb(self.CARD))
            d = ImageDraw.Draw(img, "RGBA")
            atual = self.cfg.get("cor_destaque", "azul")
            nome_atual = "Azul"
            for i, (cid, nome, hexcor) in enumerate(CORES_DESTAQUE):
                cx = 21 + i * passo
                cor = _rgb(hexcor)
                # sombra delicada embaixo da bolinha
                d.ellipse([(cx - raio) * e, (cy - raio + 2) * e,
                           (cx + raio) * e, (cy + raio + 2) * e],
                          fill=(0, 0, 0, 26))
                d.ellipse([(cx - raio) * e, (cy - raio) * e,
                           (cx + raio) * e, (cy + raio) * e],
                          fill=cor)
                # luz suave no topo, sem virar bolha de vidro
                d.ellipse([(cx - raio + 3) * e, (cy - raio + 2) * e,
                           (cx + raio - 3) * e, (cy - 2) * e],
                          fill=(255, 255, 255, 34))
                if cid == atual:
                    nome_atual = nome
                    d.ellipse([(cx - raio - 4) * e, (cy - raio - 4) * e,
                               (cx + raio + 4) * e, (cy + raio + 4) * e],
                              outline=cor, width=round(2.4 * e))
                    certo = (29, 29, 31) if cid == "amarelo" \
                        else (255, 255, 255)
                    _linha_suave(d, [((cx - 6) * e, cy * e),
                                     ((cx - 2) * e, (cy + 5) * e),
                                     ((cx + 7) * e, (cy - 6) * e)],
                                 certo, round(2.6 * e))
            fnt = _fonte_painel("SemiBold", 17 * e)
            _texto_painel(d, (21 + len(CORES_DESTAQUE) * passo + 8) * e,
                          cy * e, nome_atual, fnt, self.TXT)
            linha.delete("all")
            linha._foto = ImageTk.PhotoImage(
                img.resize((w, 52), Image.LANCZOS))
            linha.create_image(0, 0, anchor="nw", image=linha._foto)

        def clicar(evento):
            i = round((evento.x - 21) / passo)
            if not (0 <= i < len(CORES_DESTAQUE)):
                return
            if abs(evento.x - (21 + i * passo)) > raio + 6:
                return
            # vale na hora: lateral (e Favoritos) redesenha
            # tingida e as paginas renascem na cor nova
            self._trocar_cor_destaque(CORES_DESTAQUE[i][0])

        linha.bind("<Configure>", desenhar)
        linha.bind("<Button-1>", clicar)
        desenhar()

    def _reconstruir_paginas(self):
        atual = self._linha_atual
        for p in self.paginas.values():
            p.destroy()
        self.paginas = {}
        self.mostrar(atual)

    def _sec_controle(self, corpo):
        # mesmo desenho das paginas polidas: antes era um
        # cartao so no vazio, dois botoes empilhados os dois
        # azuis com larguras diferentes, o botao "Foco" sem
        # dizer que abre o painel (parecia ligar um modo
        # direto), nada sobre o que o Spotlight abre e as
        # notas no tamanho das linhas misturando modos,
        # barra de menus, brilho e volume. Agora botoes
        # lado a lado (primario azul, secundario cinza),
        # nota menor e uma linha por fato, e brilho/volume
        # no cartao deles. Mesmos botoes e mesmas acoes,
        # nenhuma chave nova.
        c = self._cartao(corpo, "Atalhos rápidos")
        self._botoes_linha(c, [
            ("Abrir Spotlight", self._abrir_spotlight,
             self.AZUL, "#ffffff"),
            ("Abrir painel do Foco", lambda: subprocess.Popen(
                ["python3", os.path.join(self._proj(), "apps",
                                         "foco.py"),
                 "painel"], start_new_session=True),
             "#e9e9ee" if not _escuro(self) else "#3a3a3c",
             self.TXT)])
        self._texto(c, "O Spotlight abre o painel de busca no "
                       "canto da tela: aplicativos, arquivos e "
                       "o Muse.", tamanho=11)
        self._texto(c, "O painel do Foco liga e desliga Não "
                       "Perturbe, Trabalho, Pessoal, Sono, "
                       "Estudo e Jogo.", tamanho=11)
        self._texto(c, "Com um modo ligado, as notificações "
                       "ficam seguradas e o resumo chega ao "
                       "desligar.", tamanho=11)
        self._texto(c, "O mesmo painel abre pela lua na barra "
                       "de menus, no topo da tela.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Brilho e volume")
        self._info(c2, "Brilho", "Tela e Brilho")
        self._info(c2, "Volume", "Sons")
        self._texto(c2, "Não ficam aqui: cada um mora na página "
                        "dele, na barra lateral.", tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_tela(self, corpo):
        # mesmo desenho das paginas polidas: antes era um
        # slider sem nota nenhuma e um cartao misturado
        # misturado de vidro+bloqueio, com o radio do vidro
        # duplicado de Aparencia sem dizer o que ele faz de
        # verdade (so a opacidade da moldura das janelas,
        # frame_opacity 92/100) e a nota do bloqueio no
        # tamanho das linhas. Agora tres cartoes, nota menor
        # e uma linha por fato. Mesmos controles e chaves.
        c = self._cartao(corpo, "Brilho")
        def mudou(v):
            self.cfg["brilho"] = v; salvar_config(self.cfg)
            saida = rodar(["xrandr", "--query"])
            for linha in saida.splitlines():
                if " connected" in linha:
                    rodar(["xrandr", "--output", linha.split()[0],
                           "--brightness", str(max(v, 20) / 100)])
                    break
            self._ilha_hud("brilho", v)
        self._slider(c, 20, 100, int(self.cfg.get("brilho", 90)), mudou)
        self._texto(c, "De 20% a 100%: o mínimo não apaga a tela, "
                       "e arrastar mostra a porcentagem na Ilha "
                       "Dinâmica. Mexe no brilho da tela do "
                       "sistema; o brilho físico "
                       + ("do iPad" if _no_utm() else "do monitor")
                       + " continua nos botões dele.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Liquid Glass")
        self._radio(c2, "liquid_glass",
                    [("transparente", "Transparente"), ("tingido", "Tingido")],
                    self._aplicar_aparencia)
        self._texto(c2, "É o mesmo ajuste de Aparência: mexe só "
                        "na moldura das janelas do sistema "
                        "(Transparente um pouco translúcida, "
                        "Tingido fechada). O vidro desenhado na "
                        "Dock, na Ilha e nos menus continua igual.",
                    tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(corpo, "Bloqueio automático")
        self._radio(c3, "bloqueio_auto", [("nunca", "Nunca"),
                                          ("2", "2 minutos"), ("5", "5 minutos"),
                                          ("15", "15 minutos")],
                    self._aplicar_bloqueio_auto)
        self._texto(c3, "Sem mexer no mouse nem no teclado pelo "
                        "tempo escolhido, a tela de bloqueio abre "
                        "sozinha (a mesma do menu, com a sua "
                        "senha). Mexeu, o contador zera.",
                    tamanho=11)
        self._botao(c3, "Bloquear agora", self._bloquear_agora)
        tk.Frame(c3, bg=self.CARD, height=6).pack()

    def _aplicar_bloqueio_auto(self, valor):
        # o vigia le o config.json sozinho; aqui so garantimos que
        # ele esta rodando (instancia unica por flock nele mesmo)
        if valor == "nunca":
            return
        vigia = os.path.join(self._proj(), "apps",
                             "bloqueio_automatico.py")
        try:
            vivo = subprocess.run(
                ["pgrep", "-f", "apps/bloqueio_automatico.py"],
                capture_output=True).returncode == 0
            if not vivo:
                subprocess.Popen(["python3", vigia],
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL,
                                 start_new_session=True)
        except Exception:
            pass

    def _bloquear_agora(self):
        subprocess.Popen(
            ["python3", os.path.join(self._proj(), "apps",
                                     "abrir_app.py"),
             os.path.join(self._proj(), "apps", "tela-bloqueio.py")],
            start_new_session=True)

    def _sec_inicio(self, corpo):
        # mesmo desenho das paginas polidas: antes era um
        # cartao so no vazio e a nota dos icones dizia
        # "Dock e area de trabalho", mas o interruptor so
        # muda o tamanho dos icones da area de trabalho
        # (xfce4-desktop); os da Dock nao mudam. "Mostrar
        # Dock" nao dizia que desligado ela some de vez.
        # Agora Icones / Dock / Biblioteca em cartoes
        # separados, nota menor e uma linha por fato;
        # mesmos controles vivos e mesmas chaves
        # (dock_vidro.py le dock_visivel, dock_tela_inicial
        # e biblioteca_apps).
        c = self._cartao(corpo, "Ícones")
        self._toggle(c, "icones_grandes", "Ícones grandes",
                     "Ícones da área de trabalho maiores. "
                     "Os da Dock não mudam.",
                     True, lambda v: xfconf("xfce4-desktop",
                                           "/desktop-icons/icon-size",
                                           "64" if v else "48"))
        self._texto(c, "Desligado, voltam ao tamanho normal.",
                    tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Dock")
        self._toggle(c2, "dock_visivel", "Mostrar Dock",
                     "Dock Liquid Glass embaixo da tela.",
                     True, self._aplicar_dock)
        self._toggle(c2, "dock_tela_inicial",
                     "Manter a Dock visível na tela inicial",
                     "Aberta na tela inicial; esconde quando "
                     "um app abre e volta ao fechar.",
                     True, self._aplicar_dock)
        self._texto(c2, "Com \"Mostrar Dock\" desligado, ela "
                        "some de vez — nem com o mouse "
                        "embaixo ela volta.", tamanho=11)
        self._texto(c2, "Com \"Manter visível\" desligado, "
                        "só aparece com o mouse bem embaixo "
                        "da tela.", tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(corpo, "Biblioteca")
        self._toggle(c3, "biblioteca_apps", "Biblioteca de Apps",
                     "Apps organizados por categoria, "
                     "estilo App Library.",
                     True, self._aplicar_dock)
        self._texto(c3, "Desligado, o ícone sai da Dock e ela "
                        "não abre (dá pra religar no aviso).",
                    tamanho=11)
        tk.Frame(c3, bg=self.CARD, height=6).pack()


    def _aplicar_dock(self, _ligado=None):
        # o vigia le o config.json a cada 0,6s; aqui so garantimos que
        # ele esta rodando (se tiver morrido, sobe de novo) e forcamos
        # uma passada imediata pra Dock reagir na hora ao toggle.
        # a Dock de vidro le o config.json sozinha a cada 0,7s;
        # aqui so garantimos que ela esta rodando (se morreu, sobe)
        vigia = os.path.join(self._proj(), "apps", "dock_vidro.py")
        try:
            vivo = subprocess.run(["pgrep", "-f", "apps/dock_vidro.py$"],
                                  capture_output=True).returncode == 0
            if not vivo:
                subprocess.Popen(["python3", vigia],
                                 stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL,
                                 start_new_session=True)
        except Exception:
            pass

    def _sec_ilha(self, corpo):
        # mesmo desenho das paginas polidas: antes o titulo
        # da pagina repetia no cartao e no interruptor, a
        # nota longa misturava tudo no tamanho das linhas,
        # os dois radios nao diziam o que eram, os tres
        # botoes de teste ficavam empilhados todos azuis e
        # nada dizia que com a Ilha desligada eles nao
        # mostram nada (_ilha_evento confere ilha_dinamica).
        # Agora Pilula / Tamanho / Posicao / Testar em
        # cartoes separados, nota menor e uma linha por
        # fato; mesmos controles vivos e mesmas chaves
        # (ilha.py le ilha_dinamica, ilha_tamanho e
        # ilha_posicao; _aplicar_ilha mata e relanca).
        c = self._cartao(corpo, "Pílula")
        self._toggle(c, "ilha_dinamica", "Mostrar Ilha Dinâmica",
                     "Pílula preta, sem câmera e sem relógio.",
                     True, ao_mudar=self._aplicar_ilha)
        self._texto(c, "Expande para notificações, música, "
                       "timer, Muse e progresso do AirDrop.",
                    tamanho=11)
        self._texto(c, "Desligado, ela some da tela.",
                    tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Tamanho")
        self._radio(c2, "ilha_tamanho",
                    [("pequena", "Pequena"), ("normal", "Normal"),
                     ("grande", "Grande")],
                    lambda _v: self._aplicar_ilha(True))
        self._texto(c2, "Vale pra pílula fechada e pra "
                        "expandida.", tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(corpo, "Posição")
        self._radio(c3, "ilha_posicao",
                    [("topo", "No topo"), ("baixo", "Embaixo")],
                    lambda _v: self._aplicar_ilha(True))
        self._texto(c3, "No topo fica centrada na barra de "
                        "menus; embaixo, logo acima da Dock.",
                    tamanho=11)
        self._texto(c3, "Botão direito na pílula também muda "
                        "tamanho e posição.", tamanho=11)
        tk.Frame(c3, bg=self.CARD, height=6).pack()
        c4 = self._cartao(corpo, "Testar")
        cinza = "#e9e9ee" if not _escuro(self) else "#3a3a3c"
        self._botoes_linha(c4, [
            ("Testar notificação",
             lambda: self._ilha_evento(
                 "notificar", "Lembrete",
                 "Hora de testar a Ilha Dinâmica"),
             self.AZUL, "#ffffff"),
            ("Testar música",
             lambda: self._ilha_evento(
                 "musica", "Tocando agora",
                 "Sua música favorita"),
             cinza, self.TXT),
            ("Testar AirDrop",
             lambda: self._ilha_evento(
                 "airdrop", "65", "foto.jpg"),
             cinza, self.TXT)])
        self._texto(c4, "Notificação e AirDrop expandem a "
                        "pílula; música fica na pílula "
                        "fechada.", tamanho=11)
        self._texto(c4, "Com a Ilha desligada, os testes não "
                        "mostram nada.", tamanho=11)
        tk.Frame(c4, bg=self.CARD, height=6).pack()

    def _aplicar_ilha(self, ligado):
        # reinicia a ilha com a nova configuracao (ou desliga de vez)
        subprocess.run(["pkill", "-f", "apps/ilha.py"], capture_output=True)
        if ligado and self.cfg.get("ilha_dinamica", True):
            subprocess.Popen(["python3", os.path.join(
                self._proj(), "apps", "ilha.py")],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True)

    def _ilha_hud(self, tipo, valor):
        # HUD de volume/brilho na Ilha ao arrastar o slider,
        # com freio pra nao disparar um processo por pixel.
        agora = time.time()
        if agora - getattr(self, "_hud_ultimo", 0) < 0.25:
            return
        self._hud_ultimo = agora
        self._ilha_evento(tipo, str(int(valor)))

    def _ilha_evento(self, *args):
        if self.cfg.get("ilha_dinamica", True):
            subprocess.Popen(["python3", os.path.join(
                self._proj(), "apps", "ilha.py")] + list(args))

    def _airdrop_real(self, *args):
        # pc/airdrop_real.py: detector + ligar/desligar/aceitar do
        # AirDrop de verdade (AWDL via Owly). Só existe no pacote PC;
        # no UTM do iPad a VM não alcança a placa Wi-Fi.
        caminho = os.path.join(self._proj(), "pc", "airdrop_real.py")
        return ["python3", caminho] + list(args)

    def _recarregar_airdrop(self):
        # a página é guardada em cache; destrói pra reler o estado
        # real (ligado/desligado, pedidos pendentes) do airdrop_real
        pagina = self.paginas.pop("airdrop", None)
        if pagina is not None:
            pagina.destroy()
        self.mostrar("airdrop")
        # linhas sao imagens desenhadas no <Configure>: depois de
        # remontar a pagina, manda repintar (sem isso o recarregar
        # automatico deixava linhas em branco)
        def repintar():
            pilha = [self.paginas.get("airdrop")]
            while pilha:
                w = pilha.pop()
                if w is None:
                    continue
                if isinstance(w, tk.Canvas):
                    w.event_generate("<Configure>")
                pilha.extend(w.winfo_children())
        self.after(250, repintar)
        self.after(900, repintar)


    def _ponte(self, *args):
        # apps/ponte_iphone.py: interacao PC <-> iPhone sem app
        # (pagina no Safari do iPhone, QR + codigo de pareamento)
        caminho = os.path.join(self._proj(), "apps", "ponte_iphone.py")
        return ["python3", caminho] + list(args)

    def _ponte_estado(self):
        try:
            saida = subprocess.run(self._ponte("--estado"),
                                   capture_output=True, text=True,
                                   timeout=10)
            return json.loads(saida.stdout or "{}")
        except Exception:
            return {}

    def _alternar_ponte(self, ligado):
        # o interruptor vale na hora: ligado sobe o servico,
        # desligado desliga de verdade (nao so o rotulo)
        if ligado:
            subprocess.Popen(self._ponte("--servidor"),
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        else:
            subprocess.run(self._ponte("--parar"),
                           capture_output=True, text=True, timeout=15)
        self.after(900, self._recarregar_airdrop)

    def _sec_airdrop(self, corpo):
        # --- Ponte iPhone: sem aplicativo no iPhone ---
        # O PC mostra um QR com código de pareamento; o iPhone
        # abre no Safari (mesmo Wi-Fi) e troca fotos, arquivos,
        # texto da area de transferencia, links e avisos.
        cp = self._cartao(corpo, "Ponte iPhone (sem aplicativo)")
        estado_ponte = self._ponte_estado()
        ponte_ligada = bool(estado_ponte.get("ligado"))
        self.cfg["ponte_iphone"] = ponte_ligada
        self._toggle(cp, "ponte_iphone", "Ponte iPhone",
                     "Aponte a câmera do iPhone pro QR da janela da "
                     "ponte: abre no Safari, sem instalar nada, e "
                     "troca fotos, arquivos, texto copiado, links "
                     "e avisos na Ilha. Mesma rede, com código de "
                     "pareamento.",
                     False, ao_mudar=self._alternar_ponte)
        self._toggle(cp, "ponte_controle",
                     "Teclado e mouse do iPhone",
                     "O iPhone pareado vira teclado e mouse "
                     "deste PC pela página da ponte (touchpad, "
                     "digitar e teclas) — bom pro PC sem "
                     "teclado. Desligado por padrão; o texto "
                     "digitado não fica gravado, e o PC avisa "
                     "na Ilha quando o controle começa.",
                     False)
        self._toggle(cp, "ponte_tela",
                     "Ver a tela do PC no iPhone",
                     "O iPhone pareado vê a tela deste PC na "
                     "página da ponte, atualizando a cada 2 "
                     "segundos — e, com o teclado e mouse "
                     "também ligados, tocar na foto clica "
                     "naquele ponto. Desligado por padrão; a "
                     "foto da tela nunca fica gravada, e o PC "
                     "avisa na Ilha quando a tela começa a "
                     "ser vista.",
                     False)
        self._toggle(cp, "ponte_avisos",
                     "Avisos do PC no iPhone",
                     "Timer/alarme que termina, avisos do sistema, "
                     "atualização e AirDrop concluído "
                     "também caem na página da ponte no iPhone. "
                     "Desligado por padrão; com a página fechada "
                     "o Safari não entrega aviso local — ele "
                     "espera na lista ao abrir.",
                     False)
        self._toggle(cp, "ponte_lembretes",
                     "Lembretes do PC no iPhone",
                     "O iPhone pareado vê os lembretes de "
                     "verdade deste PC na página da ponte, "
                     "adiciona novo, conclui e apaga — o "
                     "mesmo arquivo do app Lembretes. "
                     "Desligado por padrão; o PC avisa na "
                     "Ilha quando o iPhone mexe num lembrete.",
                     False)
        self._toggle(cp, "ponte_notas",
                     "Notas do PC no iPhone",
                     "O iPhone pareado vê as notas de "
                     "verdade deste PC na página da ponte, "
                     "lê, edita, cria, fixa e apaga pra "
                     "Apagadas Recentemente — o mesmo "
                     "arquivo do app Notas. Desligado por "
                     "padrão; o PC avisa na Ilha quando o "
                     "iPhone mexe numa nota.",
                     False)
        self._toggle(cp, "ponte_calendario",
                     "Calendário do PC no iPhone",
                     "O iPhone pareado vê os próximos "
                     "eventos de verdade deste PC na página "
                     "da ponte, cria evento novo e apaga — "
                     "os mesmos arquivos do app Calendário; "
                     "calendário escondido não vai. "
                     "Desligado por padrão; o PC avisa na "
                     "Ilha quando o iPhone cria ou apaga "
                     "um evento.",
                     False)
        ul = estado_ponte.get("ultimo_lembrete") or {}
        if ul:
            self._info(cp, "Último lembrete pelo iPhone",
                       f"{ul.get('descricao', '')} "
                       f"({ul.get('aparelho', '')}, "
                       f"{ul.get('quando', '')})")
        un = estado_ponte.get("ultima_nota") or {}
        if un:
            self._info(cp, "Última nota pelo iPhone",
                       f"{un.get('descricao', '')} "
                       f"({un.get('aparelho', '')}, "
                       f"{un.get('quando', '')})")
        ue = estado_ponte.get("ultimo_evento") or {}
        if ue:
            self._info(cp, "Último evento pelo iPhone",
                       f"{ue.get('descricao', '')} "
                       f"({ue.get('aparelho', '')}, "
                       f"{ue.get('quando', '')})")
        ua = estado_ponte.get("ultimo_aviso") or {}
        if ua:
            self._info(cp, "Último aviso pro iPhone",
                       f"{ua.get('titulo', '')} "
                       f"({ua.get('quando', '')})")
        ut = estado_ponte.get("ultima_tela") or {}
        if ut:
            self._info(cp, "Tela vista pelo iPhone",
                       f"{ut.get('aparelho', '')}, "
                       f"{ut.get('quando', '')}")
        uc = estado_ponte.get("ultimo_controle") or {}
        if uc:
            self._info(cp, "Último controle pelo iPhone",
                       f"{uc.get('descricao', '')} "
                       f"({uc.get('aparelho', '')}, "
                       f"{uc.get('quando', '')})")
        if ponte_ligada:
            self._info(cp, "Endereço no Wi-Fi",
                       estado_ponte.get("endereco", ""))
            self._info(cp, "Endereço fixo",
                       estado_ponte.get("endereco_local", "")
                       if estado_ponte.get("mdns") else
                       "indisponível nesta rede (vale o endereço "
                       "do Wi-Fi acima)")
            self._info(cp, "Código de pareamento",
                       estado_ponte.get("codigo", ""))
        self._info(cp, "Recebidos em", "Downloads/iPhone")
        self._info(cp, "Pra baixar no iPhone",
                   "Downloads/Para o iPhone")
        baixados = estado_ponte.get("baixados") or []
        if baixados:
            b = baixados[0]
            self._info(cp, "Último download no iPhone",
                       f"{b.get('nome', '')} "
                       f"({b.get('aparelho', '')}, "
                       f"{b.get('quando', '')})")
        if _no_utm():
            self._texto(cp, "Sendo sincero: não é AirDrop — é uma "
                            "página na sua rede, protegida pelo "
                            "código. Dentro do UTM SE, em geral o "
                            "iPhone não alcança esta página; aqui "
                            "o caminho é o LocalSend abaixo.",
                        tamanho=11)
        else:
            self._texto(cp, "Sendo sincero: não é AirDrop — é uma "
                            "página na sua rede, protegida pelo "
                            "código. Neste computador ela funciona "
                            "direto, com o iPhone na mesma rede.",
                        tamanho=11)
        aparelhos = estado_ponte.get("aparelhos") or []
        self._info(cp, "Aparelhos lembrados",
                   "; ".join(a.get("nome", "") for a in aparelhos)
                   if aparelhos else
                   "nenhum ainda (pareie uma vez pelo QR)")
        self._texto(cp, "Quem pareia uma vez fica lembrado por "
                        "180 dias: reiniciar o PC não pede o "
                        "código de novo, e no Safari dá pra "
                        "adicionar a ponte à Tela de Início do "
                        "iPhone pra abrir pelo ícone. Abrindo "
                        "pelo endereço fixo ponte-retro.local, o "
                        "ícone continua funcionando mesmo se o "
                        "roteador trocar o endereço do PC. Esquecer "
                        "desfaz na hora e o próximo acesso pede "
                        "o código.", tamanho=11)
        def esquecer_aparelhos():
            subprocess.run(self._ponte("--esquecer"),
                           capture_output=True, text=True, timeout=15)
            self._recarregar_airdrop()
        botoes_ponte = [
            ("Abrir a Ponte iPhone (QR e código)",
             lambda: subprocess.Popen(self._ponte()),
             self.AZUL, "#ffffff")]
        if aparelhos:
            # esquecer e destrutivo: cinza, nao o azul principal
            botoes_ponte.append(
                ("Esquecer aparelhos lembrados",
                 esquecer_aparelhos,
                 "#e9e9ee" if not _escuro(self) else "#3a3a3c",
                 self.TXT))
        self._botoes_linha(cp, botoes_ponte)
        tk.Frame(cp, bg=self.CARD, height=6).pack()

        # --- AirDrop de verdade (opcional, só no PC com Mint) ---
        c = self._cartao(corpo, "AirDrop de verdade")
        estado = {}
        try:
            saida = subprocess.run(self._airdrop_real("estado", "--json"),
                                   capture_output=True, text=True,
                                   timeout=10)
            estado = json.loads(saida.stdout or "{}")
        except Exception:
            estado = {}
        instalado = bool(estado.get("owly_instalado"))
        self.cfg["airdrop_real"] = bool(estado.get("ligado"))

        def alternar(ligado):
            def trabalho():
                subprocess.run(self._airdrop_real(
                    "ligar" if ligado else "desligar"),
                    capture_output=True, text=True, timeout=90)
                self.after(0, self._recarregar_airdrop)
            threading.Thread(target=trabalho, daemon=True).start()
        self._toggle(c, "airdrop_real", "AirDrop de verdade",
                     ("Aqui dentro não funciona: o UTM não "
                      "entrega a placa Wi-Fi do iPad pro "
                      "sistema. Use o LocalSend abaixo."
                      if _no_utm() else
                      "Este computador aparece na tela de "
                      "compartilhar do iPhone, igual a um Mac. "
                      "Depende da placa Wi-Fi; enquanto estiver "
                      "ligado, o Wi-Fi comum pode cair."),
                     False, ao_mudar=alternar)
        self._info(c, "Pronto pra usar",
                   "Sim" if instalado else "Ainda não instalado")
        self._info(c, "Recebidos em", "Downloads/AirDrop")
        # nome deste aparelho
        self._divisoria(c)
        linha = tk.Frame(c, bg=self.CARD, cursor="arrow")
        linha.pack(fill="x", padx=14, pady=5)
        tk.Label(linha, text="Nome deste aparelho", bg=self.CARD,
                 fg=self.TXT, font=("Noto Sans", 13),
                 cursor="arrow").pack(side="left")
        moldura, nome = self._moldura_campo_usuario(
            linha, valor=estado.get("nome", "Computador Retrô"),
            largura=280)
        moldura.pack(side="right")

        def salvar_nome(_e=None):
            subprocess.run(self._airdrop_real("nome", nome.get()),
                           capture_output=True, text=True, timeout=10)
        nome.bind("<FocusOut>", salvar_nome)
        nome.bind("<Return>", salvar_nome)
        self.cfg["airdrop_confirmar"] = bool(estado.get("confirmar", True))

        def alternar_confirmar(ligado):
            subprocess.run(self._airdrop_real(
                "confirmar", "sim" if ligado else "nao"),
                capture_output=True, text=True, timeout=10)
        self._toggle(c, "airdrop_confirmar", "Perguntar antes de aceitar",
                     "Cada arquivo que chegar pede Aceitar ou Recusar "
                     "aqui (o pedido expira em cerca de 15 segundos).",
                     True, ao_mudar=alternar_confirmar)
        for pedido in estado.get("pedidos", []):
            itens = ", ".join(map(str, pedido.get("itens", []))) or "arquivo"
            self._divisoria(c)
            self._texto(c, f"{pedido.get('de', 'Aparelho')} quer enviar: "
                           f"{itens}", negrito=True, tamanho=12)

            def responder(acao, ident=pedido.get("id")):
                subprocess.run(self._airdrop_real(acao, str(ident)),
                               capture_output=True, text=True, timeout=10)
                self._recarregar_airdrop()
            self._botoes_linha(c, [
                ("Aceitar", lambda: responder("aceitar"),
                 self.AZUL, "#ffffff"),
                ("Recusar", lambda: responder("recusar"),
                 "#e9e9ee" if not _escuro(self) else "#3a3a3c",
                 self.TXT)])
        if _no_utm():
            self._texto(c, "Funciona com o iPhone em \u201cTodos\u201d ou "
                           "\u201cTodos por 10 minutos\u201d. Dentro do UTM "
                           "não funciona, porque o sistema não "
                           "alcança a placa Wi-Fi do iPad; aqui o "
                           "caminho é o LocalSend abaixo.",
                        tamanho=11)
        else:
            self._texto(c, "Funciona com o iPhone em \u201cTodos\u201d ou "
                           "\u201cTodos por 10 minutos\u201d; \u201csomente "
                           "contatos\u201d não funciona neste caminho. "
                           "Se a placa Wi-Fi deste computador não "
                           "servir, use o LocalSend abaixo.",
                        tamanho=11)
        botoes_airdrop = []
        if not instalado:
            botoes_airdrop.append(
                ("Instalar o AirDrop de verdade…",
                 lambda: subprocess.Popen(
                     ["xfce4-terminal", "--hold", "-e",
                      os.path.join(self._proj(), "pc",
                                   "instalar-airdrop.sh")]),
                 self.AZUL, "#ffffff"))
        botoes_airdrop.append(
            ("Testar minha placa Wi-Fi",
             lambda: subprocess.Popen(
                 ["xfce4-terminal", "--hold", "-e",
                  " ".join(self._airdrop_real("detectar"))]),
             self.AZUL if instalado else
             ("#e9e9ee" if not _escuro(self) else "#3a3a3c"),
             "#ffffff" if instalado else self.TXT))
        self._botoes_linha(c, botoes_airdrop)
        tk.Frame(c, bg=self.CARD, height=6).pack()

        # --- Plano B: LocalSend (não é AirDrop, e diz isso) ---
        c2 = self._cartao(corpo, "Plano B: LocalSend")
        self._info(c2, "Como funciona", "LocalSend (gratuito, código aberto)")
        self._info(c2, "Recebidos em", "Downloads/AirDrop")
        self._texto(c2, "Se o AirDrop de verdade não funcionar "
                        "aqui, o LocalSend transfere pela mesma "
                        "rede com o app gratuito no iPhone, com o "
                        "progresso na Ilha Dinâmica. Funciona em "
                        "qualquer rede — mas não é AirDrop, é o "
                        "plano B.",
                    tamanho=11)
        self._botao(c2, "Abrir o LocalSend", lambda: subprocess.Popen(
            ["python3", os.path.join(self._proj(), "apps", "airdrop.py")]))
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_multitarefa(self, corpo):
        # mesmo desenho das paginas polidas: o titulo da secao
        # repetia o da pagina, era um cartao so perdido no vazio
        # com o segmentado sem rotulo, parede de texto no tamanho
        # das linhas e um interruptor morto -- "Gestos" salvava a
        # chave gestos no config, mas nenhum codigo a lia. Agora
        # tres cartoes (Modo das janelas / Janelas divididas /
        # Areas de Trabalho), uma linha por fato e nota menor;
        # interruptor morto removido, chave antiga intacta.
        c = self._cartao(corpo, "Modo das janelas")
        self._radio(c, "multitarefa",
                    [("janelas", "Apps em Janelas"), ("tela_cheia", "Tela Cheia"),
                     ("stage", "Stage Manager")],
                    lambda v: xfconf("xfwm4", "/general/workspace_count",
                                     "4" if v == "stage" else "2"))
        self._texto(c, "O Stage Manager aqui usa áreas de "
                        "trabalho extras para agrupar as janelas "
                        "de cada assunto.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Janelas divididas")
        self._toggle(c2, "janelas_divididas", "Janelas divididas ao abrir",
                     "Abriu um app novo, as janelas se dividem na tela "
                     "naquele momento. Depois nada se mexe sozinho: "
                     "fechar, trocar de janela ou ajustar na mão não "
                     "redivide.", True)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(corpo, "Áreas de Trabalho")
        self._info(c3, "Abrir", "Ctrl+T ou o botão abaixo")
        self._info(c3, "Cada área guarda",
                   "Apps, janelas, papel e configuração")
        self._info(c3, "Na lateral esquerda",
                   "Criar, renomear e apagar área")
        self._texto(c3, "Clicar numa área troca restaurando tudo, "
                         "sem fechar nada.", tamanho=11)
        self._botao(c3, "Abrir Áreas de Trabalho",
                    lambda: subprocess.Popen(
                        ["python3", os.path.join(
                            self._proj(), "apps",
                            "areas_trabalho.py"), "--mostrar"]))
        tk.Frame(c3, bg=self.CARD, height=6).pack()

    def _sec_busca(self, corpo):
        # mesmo desenho das paginas polidas: antes era um
        # cartao so no vazio, o botao de abrir perdido no
        # fim da lista e o interruptor "Spotlight" morto
        # (a chave era salva e nenhum codigo lia, entao
        # desligar nao impedia o Spotlight de abrir).
        # Agora Spotlight / O que aparece / Historico em
        # cartoes separados, nota menor e uma linha por
        # fato; os interruptores que ficam sao os de
        # verdade (busca_ajustes.py, spotlight_buscas.py e
        # area_transferencia.py leem as chaves). Mesmos
        # controles vivos e mesmas chaves.
        c = self._cartao(corpo, "Spotlight")
        self._botao(c, "Abrir Spotlight agora",
                    self._abrir_spotlight)
        self._texto(c, "Painel de busca escorado na lateral, "
                       "com o Muse agente.", tamanho=11)
        self._texto(c, "Também abre pela lupa na barra de "
                       "menus, no topo da tela.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "O que aparece")
        self._toggle(c2, "busca_apps", "Mostrar Apps na Busca",
                     "Desligado, aplicativo nenhum aparece no "
                     "Spotlight (nem na grade inicial).", True)
        self._toggle(c2, "busca_arquivos",
                     "Mostrar Arquivos na Busca",
                     "Desligado, arquivo nenhum aparece — e nem "
                     "é procurado no disco.", True)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(corpo, "Histórico")
        self._toggle(c3, "historico_buscas",
                     "Buscas Recentes",
                     "O que você busca no Spotlight aparece ao "
                     "abrir ele de novo.", True)
        self._toggle(c3, "historico_copiados",
                     "Histórico da Área de Transferência",
                     "O que você copia aparece no Spotlight "
                     "pra copiar de novo.", True)
        self._texto(c3, "Desligado, nada novo é anotado. "
                        "O histórico fica só neste aparelho.",
                    tamanho=11)
        tk.Frame(c3, bg=self.CARD, height=6).pack()

    def _sec_papel(self, corpo):
        """Papel de Parede igual ao MacBook (2026-12-21): prévia
        do atual como mini área de trabalho, grade de miniaturas
        com anel no escolhido e clique aplicando na hora (área
        de trabalho + tela de bloqueio). Antes era uma lista de
        botões com nome de arquivo. Os papéis do sistema são os
        mesmos da Configuração Inicial (aurora do Gustavo +
        degradês gerados em ~/Pictures); fotos do usuário em
        ~/Pictures entram na grade embaixo, rolando na rodinha."""
        import configuracao_inicial as _ci
        modulo = self._modulo_config()
        estado = {"atual": modulo.papel_parede_atual(
                      self.cfg, modulo.ler_bloqueio()) or "",
                  "hover": None}
        opcoes = list(_ci.papeis_disponiveis())
        conhecidos = {os.path.realpath(p) for _n, p in opcoes}
        suas = []
        from configuracoes import pastas_usuario as _pastas_img
        for pasta in ([p for p in _pastas_img("imagens")]
                      + [os.path.join(p, "papeis-de-parede")
                         for p in _pastas_img("imagens")]):
            try:
                nomes = os.listdir(pasta)
            except Exception:
                continue
            for nome in nomes:
                caminho = os.path.join(pasta, nome)
                if (not nome.lower().endswith(
                        (".jpg", ".jpeg", ".png", ".webp"))
                        or not os.path.isfile(caminho)
                        or os.path.realpath(caminho) in conhecidos
                        or nome.startswith(("papel-de-parede-aurora",
                                            "foto-usuario"))):
                    continue
                bonito = os.path.splitext(nome)[0].replace(
                    "-", " ").replace("_", " ").strip()
                suas.append((bonito[:1].upper() + bonito[1:], caminho))
        suas.sort(key=lambda item: -os.path.getmtime(item[1]))
        suas = suas[:20]

        def mesmo_papel(a, b):
            if not a or not b:
                return False
            if os.path.realpath(a) == os.path.realpath(b):
                return True
            return ("aurora" in os.path.basename(a)
                    and "aurora" in os.path.basename(b))

        def nome_atual():
            for nome, caminho in opcoes + suas:
                if mesmo_papel(caminho, estado["atual"]):
                    return nome
            base = os.path.splitext(
                os.path.basename(estado["atual"]))[0]
            return base.replace("-", " ").replace("_", " ") or "Aurora"

        def miniatura(caminho, larg, alt):
            from PIL import Image
            img = Image.open(caminho).convert("RGB")
            escala = max(larg / img.width, alt / img.height)
            img = img.resize((round(img.width * escala) + 1,
                              round(img.height * escala) + 1),
                             Image.LANCZOS)
            x = (img.width - larg) // 2
            y = (img.height - alt) // 2
            return img.crop((x, y, x + larg, y + alt))

        # ---- prévia do atual ----
        c = self._cartao(corpo, "Atual")
        previa = tk.Canvas(c, height=240, bg=self.CARD,
                           highlightthickness=0, bd=0, cursor="hand2")
        previa.pack(fill="x", padx=14, pady=(10, 10))
        regioes_previa = []

        def desenhar_previa(_e=None):
            w = previa.winfo_width()
            if w < 400:
                return
            from PIL import Image, ImageDraw, ImageTk
            e, alt = 2, 240
            img = Image.new("RGB", (w * e, alt * e), _rgb(self.CARD))
            d = ImageDraw.Draw(img, "RGBA")
            larg_previa, alt_previa = 344, 228
            try:
                mini = miniatura(estado["atual"], larg_previa * e,
                                 alt_previa * e)
            except Exception:
                mini = Image.new("RGB", (larg_previa * e,
                                         alt_previa * e), (8, 24, 48))
            mascara = Image.new("L", mini.size, 0)
            ImageDraw.Draw(mascara).rounded_rectangle(
                [0, 0, mini.size[0] - 1, mini.size[1] - 1],
                radius=14 * e, fill=255)
            img.paste(mini, (0, 6 * e), mascara)
            d = ImageDraw.Draw(img, "RGBA")
            # barra de menus translúcida + Ilha fechada preta
            d.rounded_rectangle(
                [0, 6 * e, larg_previa * e, 28 * e], radius=14 * e,
                fill=(246, 246, 250, 205))
            d.rectangle([0, 18 * e, larg_previa * e, 28 * e],
                        fill=(246, 246, 250, 205))
            _texto_painel(d, 14 * e, 17 * e, "Retrô",
                          _fonte_painel("SemiBold", 12 * e), "#1d1d1f")
            _texto_painel(d, (larg_previa - 14) * e, 17 * e,
                          time.strftime("%H:%M"),
                          _fonte_painel("Regular", 12 * e), "#1d1d1f",
                          ancora="r")
            d.rounded_rectangle(
                [(larg_previa / 2 - 34) * e, 10 * e,
                 (larg_previa / 2 + 34) * e, 23 * e],
                radius=7 * e, fill=(0, 0, 0, 255))
            # Dock de vidro flutuando na mini área de trabalho
            dw, dh = 220, 30
            dx, dy = (larg_previa - dw) / 2, 6 + alt_previa - 42
            d.rounded_rectangle(
                [dx * e, dy * e, (dx + dw) * e, (dy + dh) * e],
                radius=11 * e, fill=(235, 240, 248, 150),
                outline=(255, 255, 255, 120), width=2)
            cores = [(10, 132, 255), (48, 209, 88), (255, 69, 58),
                     (191, 90, 242), (255, 159, 10), (100, 210, 255),
                     (142, 142, 147)]
            passo = dw / (len(cores) + 0.6)
            for k, cor in enumerate(cores):
                cx = dx + passo * (k + 0.8)
                d.rounded_rectangle(
                    [(cx - 9) * e, (dy + 6) * e, (cx + 9) * e,
                     (dy + 24) * e], radius=5 * e, fill=cor + (255,))
            # nome e explicação ao lado
            x = larg_previa + 30
            _texto_painel(d, x * e, 54 * e, nome_atual(),
                          _fonte_painel("SemiBold", 26 * e), self.TXT)
            acento = _rgb(self.AZUL)
            d.ellipse([x * e, 78 * e, (x + 9) * e, 87 * e],
                      fill=acento + (255,))
            _texto_painel(d, (x + 16) * e, 82 * e, "Em uso agora",
                          _fonte_painel("SemiBold", 14 * e), self.AZUL)
            for i, linha in enumerate((
                    "Vale pra área de trabalho e pra tela",
                    "de bloqueio. Clique num papel abaixo",
                    "pra trocar na hora.")):
                _texto_painel(d, x * e, (116 + i * 22) * e, linha,
                              _fonte_painel("Regular", 14 * e), self.SUB)
            # botão Adicionar foto desenhado (pílula na cor de destaque)
            rotulo = "Adicionar foto…"
            fnt = _fonte_painel("SemiBold", 14 * e)
            larg_botao = round(fnt.getlength(rotulo) / e) + 36
            bx, by = x, 194
            d.rounded_rectangle(
                [bx * e, by * e, (bx + larg_botao) * e,
                 (by + 34) * e], radius=17 * e, fill=acento + (255,))
            _texto_painel(d, (bx + larg_botao / 2) * e,
                          (by + 17) * e, rotulo, fnt, "#ffffff",
                          ancora="c")
            regioes_previa.clear()
            regioes_previa.append((bx, by, bx + larg_botao, by + 34))
            previa.delete("all")
            previa._foto = ImageTk.PhotoImage(
                img.resize((w, alt), Image.LANCZOS))
            previa.create_image(0, 0, anchor="nw", image=previa._foto)

        previa.bind("<Configure>", desenhar_previa)

        def _tick_previa():
            # reloginho da mini área de trabalho sempre certo
            if not previa.winfo_exists():
                return
            if previa.winfo_ismapped():
                desenhar_previa()
            previa.after(15000, _tick_previa)
        previa.after(15000, _tick_previa)

        def aplicar(caminho):
            _ci.aplicar_papel(caminho)
            self.cfg["papel_parede"] = caminho
            estado["atual"] = caminho
            desenhar_previa()
            desenhar_grade()

        def adicionar(_e=None):
            from macbook import (abrir_arquivo, salvar_arquivo)
            from configuracoes import (pasta_usuario as _pasta_img,
                                       pastas_usuario as _pastas_img)
            caminho = abrir_arquivo(
                title="Papel de parede",
                initialdir=_pasta_img("imagens"),
                filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp")])
            if not caminho:
                return
            pasta = _pasta_img("imagens", "papeis-de-parede")
            if os.path.dirname(os.path.abspath(caminho)) not in (
                    tuple(_pastas_img("imagens")) + (pasta,)):
                # copia pra dentro: assim ela fica na grade
                os.makedirs(pasta, exist_ok=True)
                destino = os.path.join(pasta, os.path.basename(caminho))
                base, ext = os.path.splitext(destino)
                n = 2
                while os.path.exists(destino):
                    destino = f"{base}-{n}{ext}"; n += 1
                shutil.copyfile(caminho, destino)
                caminho = destino
            aplicar(caminho)
            # reconstrói a página pra foto nova entrar na grade
            def reconstruir():
                pagina = self.paginas.pop("papel", None)
                if pagina is not None:
                    pagina.destroy()
                self.mostrar("papel")
            self.after_idle(reconstruir)

        def clique_previa(e):
            for x0, y0, x1, y1 in regioes_previa:
                if x0 <= e.x <= x1 and y0 <= e.y <= y1:
                    adicionar()
                    return
        previa.bind("<Button-1>", clique_previa)

        # ---- grade de papéis ----
        c2 = self._cartao(corpo, "Papéis de parede")
        grade = tk.Canvas(c2, height=340, bg=self.CARD,
                          highlightthickness=0, bd=0, cursor="hand2",
                          yscrollincrement=24)
        grade.pack(fill="x", padx=14, pady=(8, 8))
        regioes = []
        cache_mini = {}

        def desenhar_grade(_e=None):
            w = grade.winfo_width()
            if w < 400:
                return
            from PIL import Image, ImageDraw, ImageTk
            e = 2
            cols, vao, margem = 4, 16, 2
            larg = (w - margem * 2 - vao * (cols - 1)) / cols
            alt_mini = round(larg * 0.625)
            linha_alt = alt_mini + 36
            itens = [("papel", nome, caminho)
                     for nome, caminho in opcoes]
            if suas:
                itens.append(("rotulo", "Suas fotos", ""))
                itens += [("papel", nome, caminho)
                          for nome, caminho in suas]
            # altura total (rótulo ocupa a largura toda)
            y, col = 4, 0
            posicoes = []
            for tipo, nome, caminho in itens:
                if tipo == "rotulo":
                    if col:
                        y += linha_alt; col = 0
                    posicoes.append((tipo, nome, caminho, margem, y))
                    y += 34
                else:
                    posicoes.append((tipo, nome, caminho,
                                     margem + col * (larg + vao), y))
                    col += 1
                    if col == cols:
                        col = 0; y += linha_alt
            if col:
                y += linha_alt
            total = max(y + 2, 340)
            img = Image.new("RGB", (w * e, total * e), _rgb(self.CARD))
            d = ImageDraw.Draw(img, "RGBA")
            acento = _rgb(self.AZUL)
            regioes.clear()
            for tipo, nome, caminho, x, yy in posicoes:
                if tipo == "rotulo":
                    _texto_painel(d, x * e, (yy + 14) * e, nome,
                                  _fonte_painel("SemiBold", 15 * e),
                                  self.TXT)
                    continue
                escolhido = mesmo_papel(caminho, estado["atual"])
                chave = (caminho, round(larg * e), alt_mini * e)
                if chave not in cache_mini:
                    try:
                        cache_mini[chave] = miniatura(
                            caminho, round(larg * e), alt_mini * e)
                    except Exception:
                        cache_mini[chave] = Image.new(
                            "RGB", (round(larg * e), alt_mini * e),
                            (40, 44, 54))
                mini = cache_mini[chave]
                mascara = Image.new("L", mini.size, 0)
                ImageDraw.Draw(mascara).rounded_rectangle(
                    [0, 0, mini.size[0] - 1, mini.size[1] - 1],
                    radius=10 * e, fill=255)
                img.paste(mini, (round(x * e), yy * e), mascara)
                d = ImageDraw.Draw(img, "RGBA")
                if escolhido:
                    d.rounded_rectangle(
                        [(x - 2.5) * e, (yy - 2.5) * e,
                         (x + larg + 2.5) * e,
                         (yy + alt_mini + 2.5) * e],
                        radius=12 * e, outline=acento + (255,),
                        width=round(2.6 * e))
                    # selo de escolhido no canto da miniatura
                    cx, cy = x + larg - 16, yy + 16
                    d.ellipse([(cx - 11) * e, (cy - 11) * e,
                               (cx + 11) * e, (cy + 11) * e],
                              fill=acento + (255,),
                              outline=(255, 255, 255, 255), width=2)
                    d.line([(cx - 5) * e, cy * e, (cx - 1.5) * e,
                            (cy + 4) * e], fill=(255, 255, 255, 255),
                           width=round(2.2 * e))
                    d.line([(cx - 1.5) * e, (cy + 4) * e,
                            (cx + 5.5) * e, (cy - 4) * e],
                           fill=(255, 255, 255, 255),
                           width=round(2.2 * e))
                elif estado["hover"] == caminho:
                    d.rounded_rectangle(
                        [x * e, yy * e, (x + larg) * e,
                         (yy + alt_mini) * e], radius=10 * e,
                        outline=acento + (130,), width=round(1.6 * e))
                else:
                    d.rounded_rectangle(
                        [x * e, yy * e, (x + larg) * e,
                         (yy + alt_mini) * e], radius=10 * e,
                        outline=(0, 0, 0, 28), width=2)
                fnt = _fonte_painel(
                    "SemiBold" if escolhido else "Regular", 13 * e)
                _texto_painel(
                    d, (x + larg / 2) * e, (yy + alt_mini + 15) * e,
                    _reticencias(d, nome, fnt, (larg - 6) * e), fnt,
                    self.TXT if escolhido else self.SUB, ancora="c")
                regioes.append((x, yy, x + larg, yy + alt_mini, caminho))
            grade.delete("all")
            grade._foto = ImageTk.PhotoImage(
                img.resize((w, total), Image.LANCZOS))
            grade.create_image(0, 0, anchor="nw", image=grade._foto)
            grade.configure(scrollregion=(0, 0, w, total))

        grade.bind("<Configure>", desenhar_grade)

        def papel_em(e):
            yy = grade.canvasy(e.y)
            for x0, y0, x1, y1, caminho in regioes:
                if x0 <= e.x <= x1 and y0 <= yy <= y1:
                    return caminho
            return None

        def mover(e):
            caminho = papel_em(e)
            if caminho != estado["hover"]:
                estado["hover"] = caminho
                desenhar_grade()
        grade.bind("<Motion>", mover)
        grade.bind("<Leave>", lambda e: (
            estado.update(hover=None), desenhar_grade()))
        grade.bind("<Button-1>", lambda e: (
            aplicar(papel_em(e)) if papel_em(e) else None))
        # rodinha rola a grade (fotos do usuário além da 2ª linha)
        grade.bind("<Button-4>",
                   lambda e: grade.yview_scroll(-2, "units"))
        grade.bind("<Button-5>",
                   lambda e: grade.yview_scroll(2, "units"))
        grade.bind("<MouseWheel>", lambda e: grade.yview_scroll(
            -2 if e.delta > 0 else 2, "units"))

    def _sec_notificacoes(self, corpo):
        """Notificacoes igual ao MacBook: estilo geral, som, Ilha,
        por app (permitir + estilo proprio) e Recentes de verdade,
        tudo ligado na porta unica foco.notificar()."""
        # mesmo desenho das paginas polidas: antes o segmento
        # abria em "Nenhum" sem chave salva (o sistema age como
        # Banners, foco.prefs_notificacoes), a nota dizia
        # "Alertas ficam ate clicar" (somem em 30 s), Som e
        # Ilha nao tinham nota nenhuma e Por app nao explicava
        # interruptor nem estilo. Agora Avisos / Som e Ilha /
        # Por app / Recentes, nota menor e uma linha por fato;
        # mesmos controles vivos e mesmas chaves.
        import datetime as _dt
        import foco as _foco
        if self.cfg.get("notif_estilo") not in (
                "nenhum", "banners", "alertas"):
            self.cfg["notif_estilo"] = "banners"
        c = self._cartao(corpo, "Avisos")
        self._toggle(c, "notificacoes", "Permitir Notificações",
                     "Desligado, aviso nenhum aparece na tela — "
                     "só fica guardado nos Recentes.",
                     padrao=True,
                     ao_mudar=lambda v: xfconf(
                         "xfce4-notifyd", "/do-not-disturb",
                         "false" if v else "true"))
        self._radio(c, "notif_estilo",
                    [("nenhum", "Nenhum"), ("banners", "Banners"),
                     ("alertas", "Alertas")])
        self._texto(c, "Banners somem sozinhos em poucos "
                       "segundos.", tamanho=11)
        self._texto(c, "Alertas ficam até 30 segundos, ou até "
                       "clicar neles.", tamanho=11)
        self._texto(c, "Nenhum não mostra na tela — só guarda "
                       "nos Recentes.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c1 = self._cartao(corpo, "Som e Ilha")
        self._toggle(c1, "notif_som", "Som dos Avisos",
                     "Pra tocar, \"Sons do Sistema\" em Sons "
                     "também precisa estar ligado.", padrao=True)
        self._toggle(c1, "notif_ilha", "Mostrar na Ilha Dinâmica",
                     "O aviso também aparece na pílula preta no "
                     "topo da tela.", padrao=True)
        self._texto(c1, "Com um modo de Foco ligado, os avisos "
                        "ficam segurados e o resumo chega ao "
                        "desligar o modo.", tamanho=11)
        tk.Frame(c1, bg=self.CARD, height=6).pack()

        c2 = self._cartao(corpo, "Por app")
        self._texto(c2, "Desligado, o app não mostra aviso na "
                        "tela — só guarda nos Recentes.",
                    tamanho=11)
        self._texto(c2, "O estilo do app vale mais que o estilo "
                        "geral; \"Igual ao geral\" segue o de "
                        "cima.", tamanho=11)
        icones = {"lembretes": ("lembretes", "#ff9f0a"),
                  "relogio": ("relogio", "#1d1d1f"),
                  "atalhos": ("atalhos", "#bf5af2"),
                  "calendario": ("calendario", "#ff453a"),
                  "atualizacoes": ("atualizacoes", "#0a84ff"),
                  "muse": ("muse", "#5e5ce6")}
        opcoes = [("geral", "Igual ao geral"), ("banners", "Banners"),
                  ("alertas", "Alertas"), ("nenhum", "Nenhum")]
        por_app = self.cfg.get("notif_apps")
        if not isinstance(por_app, dict):
            por_app = {}
            self.cfg["notif_apps"] = por_app
        for app_id, nome in _foco.APPS_NOTIF:
            self._divisoria(c2)
            pref = por_app.setdefault(app_id, {})
            linha = tk.Frame(c2, bg=self.CARD)
            linha.pack(fill="x", padx=14, pady=1)
            tile = tk.Canvas(linha, width=32, height=32, bg=self.CARD,
                             highlightthickness=0, bd=0)
            tile.pack(side="left")
            sid_icone, cor_icone = icones[app_id]
            _icone_secao(tile, sid_icone, cor_icone, 3, 3,
                         fundo_branco=True)
            tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                     font=("Noto Sans", self.fonte + 1)).pack(
                         side="left", padx=(8, 0))

            def mudou_switch(ligado, aid=app_id):
                por_app.setdefault(aid, {})["permitir"] = bool(ligado)
                salvar_config(self.cfg)

            SwitchVidro(linha, self.CARD,
                        ligado=pref.get("permitir") is not False,
                        ao_mudar=mudou_switch).pack(side="right",
                                                    padx=(10, 2))
            estado = {"valor": pref.get("estilo")
                      if pref.get("estilo") in dict(opcoes) else "geral"}
            botao = tk.Canvas(linha, width=196, height=27, bg=self.CARD,
                              highlightthickness=0, bd=0, cursor="hand2")
            botao.pack(side="right")

            def desenhar(botao=botao, estado=estado):
                botao.delete("all")
                botao._foto = _img_popup(dict(opcoes)[estado["valor"]],
                                         self.TXT, self.SUB, self.CARD,
                                         _escuro(self), self.fonte)
                botao.create_image(0, 0, anchor="nw", image=botao._foto)

            def escolher(valor, aid=app_id, estado=estado,
                         desenhar=desenhar):
                estado["valor"] = valor
                por_app.setdefault(aid, {})["estilo"] = valor
                salvar_config(self.cfg)
                desenhar()

            def abrir(_e=None, botao=botao, escolher=escolher):
                menu = tk.Menu(botao, tearoff=0,
                               font=("Noto Sans", self.fonte))
                for valor, rotulo in opcoes:
                    menu.add_command(
                        label=rotulo,
                        command=lambda v=valor: escolher(v))
                menu.tk_popup(botao.winfo_rootx(),
                              botao.winfo_rooty() + 29)

            botao.bind("<Button-1>", abrir)
            desenhar()
        tk.Frame(c2, bg=self.CARD, height=6).pack()

        recentes = _foco.historico()
        c3 = self._cartao(corpo, f"Recentes ({len(recentes)})")
        nomes = dict(_foco.APPS_NOTIF)
        if recentes:
            for item in reversed(recentes[-2:]):
                quando = ""
                try:
                    quando = _dt.datetime.fromisoformat(
                        item["quando"]).strftime("%d/%m %H:%M")
                except Exception:
                    pass
                self._info(c3, f"{nomes.get(item.get('app'), 'Sistema')}"
                               f" · {item.get('titulo', '')}",
                           quando)
        else:
            self._texto(c3, "Nenhum aviso ainda. Os avisos que "
                            "chegarem ficam guardados aqui.",
                        tamanho=11)
        self._texto(c3, "Mostra os 2 avisos mais novos; guarda "
                        "até 30, só neste aparelho.", tamanho=11)

        def _refazer():
            pagina = self.paginas.pop("notificacoes", None)
            if pagina is not None:
                pagina.destroy()
            self.mostrar("notificacoes")

        def _teste():
            _foco.notificar("Lembrete",
                            "Hora de entregar a encomenda",
                            app="lembretes")
            self.after(600, _refazer)

        botoes = tk.Frame(c3, bg=self.CARD)
        botoes.pack(anchor="w", padx=8, pady=(2, 6))
        BotaoPilula(botoes, self.CARD, "Enviar aviso de teste",
                    _teste, cor=self.AZUL).pack(side="left", padx=6)
        if recentes:
            BotaoPilula(botoes, self.CARD, "Limpar recentes",
                        lambda: (_foco.limpar_historico(), _refazer()),
                        cor="#e8e8ed", fg="#ff3b30").pack(
                            side="left", padx=6)

    def _sec_sons(self, corpo):
        # mesmo desenho das paginas polidas: antes era um
        # cartao so no vazio, slider sem nota nenhuma e o
        # interruptor "Som do Teclado" morto (a chave era
        # salva e nenhum codigo lia, entao ligar nao fazia
        # som nenhum). Agora Volume e Sons em cartoes
        # separados, nota menor e uma linha por fato; o
        # interruptor que fica e o de verdade (foco.py le
        # sons_sistema junto do Som dos Avisos). Mesmos
        # controles vivos e mesmas chaves.
        c = self._cartao(corpo, "Volume")
        def mudou(v):
            self.cfg["volume"] = v; salvar_config(self.cfg)
            rodar(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{v}%"])
            rodar(["amixer", "sset", "Master", f"{v}%"])
            self._ilha_hud("volume", v)
        self._slider(c, 0, 100, int(self.cfg.get("volume", 70)), mudou)
        self._texto(c, "De 0% a 100%: arrastar mostra a "
                       "porcentagem na Ilha Dinâmica e já muda "
                       "o som de saída deste computador. "
                       "Em 0% fica mudo.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Sons")
        self._toggle(c2, "sons_sistema", "Sons do Sistema",
                     desc="Som ao chegar uma notificação",
                     padrao=True)
        self._texto(c2, "Desligado, os avisos continuam "
                        "chegando na tela, só sem som.",
                    tamanho=11)
        self._texto(c2, "Pra tocar, este interruptor e o "
                        "\"Som dos Avisos\" de Notificações "
                        "precisam estar ligados.", tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_foco(self, corpo):
        """Foco igual ao da Apple (v10.9): modos com icone desenhado
        e cor, ligar/desligar na hora, horario automatico por modo,
        criar/editar modo e notificacoes seguradas com resumo."""
        import foco as _foco
        c = self._cartao(corpo, "Modos de Foco")
        self._texto(c, "Com um Foco ligado, as notificações ficam "
                       "seguradas e não aparecem na tela. Ao desligar, "
                       "chega o resumo do que ficou segurado.")
        estado = tk.Label(c, text="", bg=self.CARD, fg=self.AZUL,
                          font=("Noto Sans", 12, "bold"),
                          wraplength=590, justify="left")
        estado.pack(anchor="w", padx=8, pady=4)
        lista = tk.Frame(c, bg=self.CARD); lista.pack(fill="x")

        def redesenhar():
            for w in lista.winfo_children():
                w.destroy()
            dados = _foco.ler()
            ativo = dados.get("ativo")
            segur = len(_foco.seguradas())
            estado.config(text=(
                f"Foco { _foco.modo_ativo(dados)['nome'] } ligado · "
                f"{segur} notificação(ões) segurada(s)" if ativo
                else "Nenhum Foco ligado agora."))
            for modo in dados["modos"]:
                linha = tk.Frame(lista, bg=self.CARD)
                linha.pack(fill="x", padx=14, pady=4)
                icone = tk.Canvas(linha, width=44, height=44, bg=self.CARD,
                                  highlightthickness=0, bd=0)
                icone.pack(side="left")
                icone.create_oval(3, 3, 41, 41, fill=modo["cor"],
                                  outline="")
                _foco.desenhar_icone(icone, 22, 22, modo["icone"], tam=21)
                caixa = tk.Frame(linha, bg=self.CARD)
                caixa.pack(side="left", fill="x", expand=True, padx=8)
                tk.Label(caixa, text=modo["nome"], bg=self.CARD,
                         fg=self.TXT, font=("Noto Sans", 14, "bold"),
                         anchor="w").pack(anchor="w")
                horario = modo.get("horario") or {}
                detalhe = ("Horário automático "
                           f"{horario.get('inicio')}–{horario.get('fim')}"
                           if horario.get("ativo")
                           else "Sem horário automático")
                if modo["id"] == ativo:
                    detalhe = "Ligado agora · " + detalhe
                tk.Label(caixa, text=detalhe, bg=self.CARD, fg=self.SUB,
                         font=("Noto Sans", 11), anchor="w").pack(anchor="w")
                BotaoPilula(linha, self.CARD, "Editar",
                            lambda m=modo: editar(m), cor="#e8e8ed",
                            fg=self.TXT).pack(side="right", padx=(8, 0))
                def alternar(ligado, mid=modo["id"]):
                    if ligado:
                        _foco.ativar(mid)
                    else:
                        _foco.desativar()
                    self.after(150, redesenhar)
                SwitchVidro(linha, self.CARD, ligado=modo["id"] == ativo,
                            ao_mudar=alternar).pack(side="right")
            BotaoPilula(lista, self.CARD, "+ Novo modo de Foco",
                        lambda: editar(None), cor=self.AZUL).pack(
                            anchor="w", padx=8, pady=10)

        def editar(modo):
            """Editor do modo: nome, icone desenhado, cor e horario."""
            janela_ed = tk.Toplevel(self)
            janela_ed.title("Modo de Foco")
            janela_ed.configure(bg=self.BG)
            janela_ed.geometry("520x560")
            janela_ed.transient(self)
            esc = {"icone": (modo or {}).get("icone", "lua"),
                   "cor": (modo or {}).get("cor", _foco.CORES[0])}
            tk.Label(janela_ed, text="Nome", bg=self.BG, fg=self.SUB,
                     font=("Noto Sans", 12, "bold")).pack(
                         anchor="w", padx=24, pady=(18, 2))
            nome = tk.Entry(janela_ed, font=("Noto Sans", 16, "bold"),
                            relief="flat", bg=self.CARD, fg=self.TXT)
            nome.insert(0, (modo or {}).get("nome", ""))
            nome.pack(fill="x", padx=24, ipady=8, ipadx=10)
            tk.Label(janela_ed, text="Ícone", bg=self.BG, fg=self.SUB,
                     font=("Noto Sans", 12, "bold")).pack(
                         anchor="w", padx=24, pady=(16, 2))
            grade = tk.Canvas(janela_ed, height=104, bg=self.BG,
                              highlightthickness=0, bd=0)
            grade.pack(fill="x", padx=24)
            def desenhar_icones():
                grade.delete("all")
                for i, ic in enumerate(_foco.ICONES):
                    cx = 30 + (i % 5) * 92
                    cy = 28 + (i // 5) * 56
                    if ic == esc["icone"]:
                        grade.create_oval(cx - 25, cy - 25, cx + 25,
                                          cy + 25, outline=self.AZUL,
                                          width=3)
                    grade.create_oval(cx - 21, cy - 21, cx + 21, cy + 21,
                                      fill=esc["cor"], outline="")
                    _foco.desenhar_icone(grade, cx, cy, ic, tam=21)
            def clicar_icone(e):
                i = int(e.x // 92) + 5 * int(e.y // 56)
                if 0 <= i < len(_foco.ICONES):
                    esc["icone"] = _foco.ICONES[i]; desenhar_icones()
            grade.bind("<Button-1>", clicar_icone)
            tk.Label(janela_ed, text="Cor", bg=self.BG, fg=self.SUB,
                     font=("Noto Sans", 12, "bold")).pack(
                         anchor="w", padx=24, pady=(10, 2))
            cores = tk.Canvas(janela_ed, height=44, bg=self.BG,
                              highlightthickness=0, bd=0)
            cores.pack(fill="x", padx=24)
            def desenhar_cores():
                cores.delete("all")
                for i, cor in enumerate(_foco.CORES):
                    cx = 24 + i * 56
                    if cor == esc["cor"]:
                        cores.create_oval(cx - 20, 2, cx + 20, 42,
                                          outline=self.AZUL, width=3)
                    cores.create_oval(cx - 16, 6, cx + 16, 38, fill=cor,
                                      outline="")
                desenhar_icones()
            def clicar_cor(e):
                i = int((e.x - 24 + 28) // 56)
                if 0 <= i < len(_foco.CORES):
                    esc["cor"] = _foco.CORES[i]; desenhar_cores()
            cores.bind("<Button-1>", clicar_cor)
            horario = (modo or {}).get("horario") or {}
            auto = tk.BooleanVar(value=bool(horario.get("ativo")))
            tk.Checkbutton(janela_ed, text="Horário automático",
                           variable=auto, bg=self.BG, fg=self.TXT,
                           font=("Noto Sans", 13),
                           activebackground=self.BG).pack(
                               anchor="w", padx=24, pady=(14, 4))
            linha_h = tk.Frame(janela_ed, bg=self.BG)
            linha_h.pack(fill="x", padx=24)
            tk.Label(linha_h, text="Das", bg=self.BG, fg=self.TXT,
                     font=("Noto Sans", 13)).pack(side="left")
            inicio = tk.Entry(linha_h, width=7, font=("Noto Sans", 14),
                              relief="flat", bg=self.CARD, fg=self.TXT)
            inicio.insert(0, horario.get("inicio", "09:00"))
            inicio.pack(side="left", ipady=6, ipadx=8, padx=8)
            tk.Label(linha_h, text="às", bg=self.BG, fg=self.TXT,
                     font=("Noto Sans", 13)).pack(side="left")
            fim = tk.Entry(linha_h, width=7, font=("Noto Sans", 14),
                           relief="flat", bg=self.CARD, fg=self.TXT)
            fim.insert(0, horario.get("fim", "18:00"))
            fim.pack(side="left", ipady=6, ipadx=8, padx=8)
            botoes = tk.Frame(janela_ed, bg=self.BG)
            botoes.pack(fill="x", padx=24, pady=22)
            def gravar():
                dados_h = {"ativo": bool(auto.get()),
                           "inicio": inicio.get().strip() or "09:00",
                           "fim": fim.get().strip() or "18:00"}
                if modo:
                    _foco.editar_modo(modo["id"], nome=nome.get(),
                                      icone=esc["icone"], cor=esc["cor"],
                                      horario=dados_h)
                else:
                    _foco.criar_modo(nome.get() or "Meu Foco",
                                     esc["icone"], esc["cor"], dados_h)
                janela_ed.destroy(); redesenhar()
            BotaoPilula(botoes, self.BG, "Salvar", gravar,
                        cor=self.AZUL).pack(side="left", padx=(0, 8))
            if modo:
                def excluir():
                    _foco.apagar_modo(modo["id"])
                    janela_ed.destroy(); redesenhar()
                BotaoPilula(botoes, self.BG, "Apagar modo", excluir,
                            cor="#e8e8ed", fg="#ff3b30").pack(side="left")
            BotaoPilula(botoes, self.BG, "Cancelar", janela_ed.destroy,
                        cor="#e8e8ed", fg=self.TXT).pack(side="right")
            desenhar_cores()

        redesenhar()
        c2 = self._cartao(corpo, "Testar")
        self._botao(c2, "Enviar notificação de teste",
                    lambda: (_foco.notificar(
                        "Lembrete", "Hora de testar o Foco"),
                        self.after(300, redesenhar)))
        self._texto(c2, "Com um Foco ligado, essa notificação fica "
                        "segurada e só aparece no resumo ao desligar.")
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_codigo(self, corpo):
        # titulo da secao nao repete o da pagina; o campo era um
        # retangulo cinza quadrado sem rotulo, sem anel de foco e
        # clicar nele nao entregava o teclado sem gerenciador de
        # janelas (digitar nao entrava) — agora usa a mesma
        # moldura arredondada dos campos de Usuarios, com foco
        # forcado no clique. Estado/erro/sucesso viram pilula de
        # uma linha com altura reservada (antes texto solto que
        # empurrava o botao). Sem cartao de biometria: nao
        # existe Face ID funcionando aqui, nem no PC nem no
        # UTM, entao a pagina nao menciona (2026-12-26).
        c = self._cartao(corpo, "Código deste computador")
        self._texto(c, "O código fica guardado de forma segura "
                       "neste computador — nem o sistema sabe "
                       "qual é. Vale na tela de bloqueio.")
        entrada = self._campo_usuario(c, "Novo código", senha=True)
        self._texto(c, "Só números (0 a 9), pelo menos 4.",
                    tamanho=11)
        tem_codigo = bool(_usuarios and
                          _usuarios.tem_senha(_usuarios.atual()["id"]))
        estado = tk.Canvas(c, height=30, bg=self.CARD,
                           highlightthickness=0, bd=0,
                           cursor="arrow")
        estado.pack(fill="x", padx=(135, 14), pady=(2, 4))
        estado_atual = {
            "texto": "Código já definido." if tem_codigo
                     else "Nenhum código definido.",
            "tipo": "ok" if tem_codigo else "neutro"}
        escuro = _escuro(self)

        def desenhar_estado(_e=None):
            w = estado.winfo_width()
            estado.delete("all")
            if w < 80:
                return
            texto = estado_atual["texto"]
            tipo = estado_atual["tipo"]
            fundo, cor = {
                "erro": ("#4a2326" if escuro else "#ffe9e8",
                         "#ff6961" if escuro else "#d70015"),
                "ok": ("#1d3a28" if escuro else "#e6f6ea",
                       "#30d158" if escuro else "#248a3d"),
                "neutro": ("#3a3a42" if escuro else "#f0f0f5",
                           self.SUB),
            }[tipo]
            chave = ("estado-codigo", w, texto, tipo, self.CARD)

            def imagem():
                from PIL import Image, ImageDraw
                e = 4
                img = Image.new("RGB", (w * e, 30 * e),
                                _rgb(self.CARD))
                d = ImageDraw.Draw(img, "RGBA")
                d.rounded_rectangle(
                    [0, e, w * e - 1, 29 * e], radius=14 * e,
                    fill=_rgb(fundo))
                d.ellipse([13 * e, 11 * e, 21 * e, 19 * e],
                          fill=_rgb(cor))
                fnt = _fonte_painel("SemiBold", 16 * e)
                medidor = ImageDraw.Draw(Image.new("RGB", (8, 8)))
                _texto_painel(
                    d, 30 * e, 15 * e,
                    _reticencias(medidor, texto, fnt, (w - 44) * e),
                    fnt, cor)
                return img.resize((w, 30), Image.LANCZOS)

            estado._foto = _foto_painel(chave, imagem)
            estado.create_image(0, 0, anchor="nw",
                                image=estado._foto)

        def mostrar_estado(texto, tipo):
            estado_atual.update(texto=texto, tipo=tipo)
            desenhar_estado()

        estado.bind("<Configure>", desenhar_estado)

        def definir():
            codigo = entrada.get().strip()
            if not codigo.isdigit() or len(codigo) < 4:
                mostrar_estado(
                    "Use pelo menos 4 números, só números.", "erro")
                entrada.focus_force()
                entrada.selection_range(0, "end")
                return
            if _usuarios is not None:
                _usuarios.definir_senha(_usuarios.atual()["id"], codigo)
            self.cfg.pop("codigo_hash", None)
            salvar_config(self.cfg); entrada.delete(0, "end")
            mostrar_estado("Código salvo.", "ok")

        entrada.bind("<Return>", lambda _e: definir())
        botoes = tk.Frame(c, bg=self.CARD, cursor="arrow")
        botoes.pack(fill="x", padx=(135, 14), pady=6)
        BotaoPilula(botoes, self.CARD, "Definir código", definir,
                    cor=self.AZUL).pack(side="left")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_privacidade(self, corpo):
        # sem promessa falsa: ponte/airdrop/atualizacao saem
        # pela rede quando o Gustavo usa; camera/microfone so
        # aparecem medidos no PC, e no UTM sao do iPad mesmo.
        c = self._cartao(corpo, "O que sai deste computador")
        self._texto(c, "Suas configurações ficam neste "
                       "computador. Ele só usa a rede quando "
                       "você usa algo que precisa dela: procurar "
                       "atualização, Ponte iPhone, AirDrop, "
                       "LocalSend e os apps que você abrir.")
        self._info(c, "Atualizações",
                   "GitHub (programacaogu/computador-retro)")
        self._info(c, "Suas configurações", "Ficam neste computador")
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Câmera, microfone e localização")
        if _no_utm():
            self._texto(c2, "São do iPad e não entram no UTM — "
                            "por isso não há interruptores falsos "
                            "aqui.")
            self._info(c2, "Câmera", "Do iPad, não entra no UTM")
            self._info(c2, "Microfone", "Do iPad, não entra no UTM")
            self._info(c2, "Localização", "Do iPad, não entra no UTM")
        else:
            self._texto(c2, "Medido neste computador agora. Não "
                            "há interruptores de permissão nesta "
                            "página, então nenhum é fingido aqui.")
            self._info(c2, "Câmera",
                       "Encontrada neste computador"
                       if _tem_camera() else
                       "Nenhuma encontrada neste computador")
            mic = _tem_microfone()
            self._info(c2, "Microfone",
                       "Encontrado neste computador" if mic
                       else "Nenhum encontrado neste computador"
                       if mic is False else
                       "Não consegui medir agora")
            self._info(c2, "Localização",
                       "Sem interruptor nesta página")
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_game(self, corpo):
        # título da seção não repete o da página; cada modo
        # ganha uma linha dizendo o que faz (mesmos fatos da
        # página Desempenho, que antes só existiam lá)
        c = self._cartao(corpo, "Modo de uso")
        self._radio(c, "modo", [("desempenho", "Desempenho"), ("visual", "Visual"),
                                ("game", "Modo Game")], self._aplicar_modo)
        self._info(c, "Desempenho", "Menos efeito, mais RAM livre")
        self._info(c, "Visual", "Liquid Glass completo")
        self._info(c, "Modo Game", "Emulador em primeiro lugar")
        self._texto(c, "No Modo Game, a ampliação de gráficos só entra se "
                       "sobrar bastante RAM.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_apps(self, corpo):
        # Antes a lista lia so /usr/share/applications e mostrava
        # o nome cru do arquivo (libreoffice-startcenter, vim),
        # incluindo app oculto (NoDisplay) e nenhum app do
        # Computador Retro, que mora em ~/.local; cada linha
        # repetia "instalado" e a lista cortava em 10 sem dizer.
        # Agora: nome de verdade do .desktop (pt_BR quando tem),
        # icone no fundinho branco, ocultos fora, duplicado pelo
        # nome uma vez so, total no resumo. So leitura, nada salva.
        vistos_id, por_nome = set(), {}
        pastas = [os.path.expanduser("~/.local/share/applications"),
                  "/usr/local/share/applications",
                  "/usr/share/applications"]
        for pasta in pastas:
            try:
                arquivos = sorted(os.listdir(pasta))
            except Exception:
                continue
            for arquivo in arquivos:
                if not arquivo.endswith(".desktop"):
                    continue
                if arquivo in vistos_id:
                    continue
                vistos_id.add(arquivo)
                dados, dentro = {}, False
                try:
                    with open(os.path.join(pasta, arquivo),
                              encoding="utf-8",
                              errors="ignore") as f:
                        for linha in f:
                            linha = linha.strip()
                            if linha.startswith("["):
                                dentro = linha == "[Desktop Entry]"
                            elif dentro and "=" in linha:
                                chave, valor = linha.split("=", 1)
                                dados.setdefault(chave.strip(),
                                                 valor.strip())
                except Exception:
                    continue
                if dados.get("Type", "Application") != "Application":
                    continue
                if dados.get("NoDisplay", "").lower() == "true":
                    continue
                if dados.get("Hidden", "").lower() == "true":
                    continue
                nome = (dados.get("Name[pt_BR]")
                        or dados.get("Name[pt]")
                        or dados.get("Name") or "")
                if not nome:
                    continue
                icone = _caminho_icone_app(dados.get("Icon", ""))
                chave_nome = sem_acento(nome)
                atual = por_nome.get(chave_nome)
                if atual is None or (icone and not atual[1]):
                    por_nome[chave_nome] = (nome, icone)
        apps = sorted(por_nome.values(),
                      key=lambda item: sem_acento(item[0]))
        c = self._cartao(corpo, "Resumo")
        total = len(apps)
        self._info(c, "Total",
                   f"{total} aplicativo" + ("" if total == 1 else "s"))
        self._texto(c, "Pra abrir com ícone grande, use a Biblioteca "
                       "de Aplicativos na Dock.")
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Todos os aplicativos")
        if not apps:
            self._texto(c2, "Nenhum aplicativo encontrado neste "
                            "computador.")
        for nome, icone in apps:
            self._divisoria(c2)
            linha = tk.Canvas(c2, height=44, bg=self.CARD,
                              highlightthickness=0, bd=0,
                              cursor="arrow")
            linha.pack(fill="x", padx=8, pady=2)

            def desenhar(_e=None, canvas=linha, n=nome, i=icone):
                w = canvas.winfo_width()
                if w < 80:
                    return
                canvas.delete("all")
                canvas._foto = _img_linha_app(
                    w, n, i, self.TXT, self.CARD, self.fonte)
                canvas.create_image(0, 0, anchor="nw",
                                    image=canvas._foto)

            linha.bind("<Configure>", desenhar)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_memoria(self, corpo):
        # titulo da secao nao repete o da pagina e o segmentado
        # ganha rotulo (tamanho escolhido, diferente do atual).
        # Bug real da foto antes: escolhido "4.0" nao casava com
        # as opcoes "4"/"8" — a pilula marcava 0,5 GB com a
        # config em 4 GB e clicar levantava ValueError sem
        # salvar nada. O texto tambem presumia 2 GB de RAM,
        # contradizendo a RAM real logo acima; agora a
        # capacidade usa o valor real ja lido. Mesmos fatos,
        # mesmo salvar (config + memoria-virtual.conf).
        mem = memoria()
        ram = mem.get("MemTotal", 0)
        c = self._cartao(corpo, "Neste computador")
        self._info(c, "RAM", gb(ram))
        self._info(c, "Memória virtual atual", gb(mem.get("SwapTotal", 0)))
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Tamanho escolhido")
        self._texto(c2, "Memória extra no disco pra quando a RAM enche. "
                        "É bem mais lenta que RAM de verdade e ocupa disco.")
        def mudou(v):
            v = float(v)
            self.cfg["memoria_virtual_gb"] = v; salvar_config(self.cfg)
            with open(os.path.join(CONFIG_DIR, "memoria-virtual.conf"),
                      "w", encoding="utf-8") as f:
                f.write(f"ZRAM_GB={v}\nSWAP_GB={v}\n")
        opcoes = [(str(v), f"{str(v).replace('.', ',')} GB")
                  for v in (0.5, 1, 2, 4, 8, 16)]
        escolhido = "%g" % float(self.cfg.get("memoria_virtual_gb", 4))
        if escolhido not in [v for v, _ in opcoes]:
            escolhido = "4"
        SegmentadoVidro(
            c2, self.CARD, opcoes,
            escolhido=escolhido,
            ao_mudar=mudou).pack(fill="x", padx=14, pady=7)
        # arma a divisoria da primeira linha abaixo do segmentado
        self._divisoria(c2)
        self._info(c2, "Ponto ideal", "4 a 8 GB")
        if ram:
            self._info(c2, "Capacidade com 16 GB",
                       f"{gb(ram)} de RAM + 16 GB = {gb(ram + 16e9)}")
        self._texto(c2, "Vale no próximo login.", tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_desempenho(self, corpo):
        # mesmos nomes do mesmo controle na pagina Game (antes
        # aqui era "Mais desempenho/Mais visual" e la
        # "Desempenho/Visual"), cada modo com sua linha em vez
        # da parede de texto; o cartao "Leveza v7" saiu: os
        # interruptores servicos_leves/cache_apps nao eram
        # lidos por codigo nenhum (interruptor falso)
        c = self._cartao(corpo, "Modo de uso")
        self._radio(c, "modo", [("desempenho", "Desempenho"),
                                ("visual", "Visual"), ("game", "Modo Game")],
                    self._aplicar_modo)
        self._info(c, "Desempenho", "Menos efeito, mais RAM livre")
        self._info(c, "Visual", "Liquid Glass completo")
        self._info(c, "Modo Game", "Emulador em primeiro lugar")
        self._texto(c, "No Modo Game, a ampliação de gráficos só entra se "
                       "sobrar bastante RAM.", tamanho=11)
        tk.Frame(c, bg=self.CARD, height=6).pack()

    # estado desenhado (ponto + texto na largura toda do
    # cartao, igual Exportar/Atualizacoes), escondido ate a
    # primeira acao: antes o .exe tinha um Label cru vazio com
    # quebra fixa em 590px deixando um vao entre o texto e os
    # botoes, e o .apk nao mostrava nada ao clicar
    def _estado_oculto(self, pai, chave):
        if not hasattr(self, "_estados"):
            self._estados = {}
        area = tk.Frame(pai, bg=self.CARD, cursor="arrow")
        area._tem_linha = True
        self._divisoria(area)
        canvas = tk.Canvas(area, height=30, bg=self.CARD,
                           highlightthickness=0, bd=0,
                           cursor="arrow")
        canvas.pack(fill="x", padx=14, pady=(7, 9))
        self._estados[chave] = {"area": area, "canvas": canvas,
                                "texto": "", "cor": "#30d158"}
        canvas.bind("<Configure>",
                    lambda _e, k=chave: self._desenhar_estado(k))
        return area

    def _desenhar_estado(self, chave):
        estado = getattr(self, "_estados", {}).get(chave)
        if not estado or not estado["texto"]:
            return
        canvas = estado["canvas"]
        if not canvas.winfo_exists():
            return
        w = canvas.winfo_width()
        if w < 80:
            return
        foto, alt = _img_status_update(
            w, estado["texto"], estado["cor"], self.SUB,
            self.CARD, self.fonte)
        if canvas.winfo_height() != alt:
            canvas.configure(height=alt)
        canvas.delete("all")
        canvas._foto = foto
        canvas.create_image(0, 0, anchor="nw", image=foto)

    def _definir_estado(self, chave, texto, cor="#30d158"):
        estado = self._estados[chave]
        estado["texto"] = texto
        estado["cor"] = cor
        if not estado["area"].winfo_ismapped():
            estado["area"].pack(fill="x")
        self._desenhar_estado(chave)
        self.after_idle(lambda: self._desenhar_estado(chave))

    def _sec_apk(self, corpo):
        # titulo da secao nao repete mais o da pagina, uma
        # linha por fato em vez da parede de texto, botoes
        # lado a lado (abrir azul, instalar cinza) igual as
        # outras paginas; acoes e textos de fundo iguais
        c = self._cartao(corpo, "Suporte")
        tem = shutil.which("waydroid")
        self._info(c, "Suporte a .apk",
                   "Instalado" if tem else "Ainda não instalado")
        try:
            import android as _android
            self._info(c, "Google Play Services",
                       _android.estado_play_services())
        except Exception:
            self._info(c, "Google Play Services", "instalador pronto")
        self._info(c, "Como abre",
                   "Clicar num .apk instala e abre o app")
        self._texto(c, "É um Android de verdade, rodando num "
                       "espaço separado só pra ele dentro deste "
                       "sistema.", tamanho=11)
        def _abrir_apk():
            try:
                subprocess.Popen(
                    ["python3", os.path.join(self._proj(), "apps",
                                             "android.py"), "apk"])
                self._definir_estado(
                    "apk", "Abrindo Apps Android (.apk)…")
            except Exception as erro:
                self._definir_estado(
                    "apk", f"Não consegui abrir agora: {erro}",
                    "#ff453a")
        def _play():
            script = os.path.join(self._proj(), "instalar-android.sh")
            try:
                if shutil.which("xfce4-terminal"):
                    subprocess.Popen(
                        ["xfce4-terminal", "--hold", "-e",
                         f"bash {script} --play-services"])
                    self._definir_estado(
                        "apk", "A instalação do Google Play Services "
                               "abriu numa janela. O instalador "
                               "mostra o código de registro.")
                else:
                    subprocess.Popen(["bash", script, "--play-services"])
                    self._definir_estado(
                        "apk", "Instalando o Google Play Services em "
                               "segundo plano. O instalador mostra o "
                               "código de registro.")
            except Exception as erro:
                self._definir_estado(
                    "apk", f"Não consegui instalar agora: {erro}",
                    "#ff453a")
        self._botoes_linha(c, [
            ("Abrir Apps Android (.apk)", _abrir_apk,
             self.AZUL, "#ffffff"),
            ("Instalar Google Play Services", _play,
             "#e9e9ee" if not _escuro(self) else "#3a3a3c",
             self.TXT)])
        self._estado_oculto(c, "apk")
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Google Play Services")
        self._info(c2, "De onde vem",
                   "Serviços do Google, do próprio Google")
        self._info(c2, "Play Store", "Vem junto")
        if _no_utm():
            self._texto(c2, "Depois de instalar, o Google pede "
                            "para registrar o aparelho em "
                            "google.com/android/uncertified — o "
                            "instalador mostra o código. No UTM "
                            "SE do iPad pode não rodar: falta uma "
                            "peça que o Android precisa e que o "
                            "UTM não entrega.", tamanho=11)
        else:
            self._texto(c2, "Depois de instalar, o Google pede "
                            "para registrar o aparelho em "
                            "google.com/android/uncertified — o "
                            "instalador mostra o código. Num "
                            "computador comum costuma funcionar.",
                        tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _sec_ipa(self, corpo):
        c = self._cartao(corpo, "Suporte")
        self._info(c, "Suporte a .ipa", "Só informações do arquivo")
        self._info(c, "O que dá pra ver", "Nome, versão e ícone")
        self._info(c, "Pra usar no aparelho Apple",
                   "AltStore ou SideStore, grátis")
        if _no_utm():
            self._texto(c, "App de iPhone/iPad não roda aqui "
                           "dentro: o sistema da Apple é fechado "
                           "e não existe um jeito de rodar ele "
                           "no UTM. Aqui só dá pra ver as "
                           "informações do arquivo.", tamanho=11)
        else:
            self._texto(c, "App de iPhone não roda neste "
                           "computador: o sistema da Apple é "
                           "fechado e não existe um jeito de "
                           "rodar ele aqui. Neste computador só "
                           "dá pra ver as informações do "
                           "arquivo.", tamanho=11)
        def _abrir_ipa():
            try:
                subprocess.Popen(
                    ["python3", os.path.join(self._proj(), "apps",
                                             "android.py"), "ipa"])
                self._definir_estado(
                    "ipa", "Abrindo Apps de iPhone (.ipa)…")
            except Exception as erro:
                self._definir_estado(
                    "ipa", f"Não consegui abrir agora: {erro}",
                    "#ff453a")
        self._botao(c, "Abrir Apps de iPhone (.ipa)", _abrir_ipa)
        self._estado_oculto(c, "ipa")
        tk.Frame(c, bg=self.CARD, height=6).pack()

    def _sec_exe(self, corpo):
        c = self._cartao(corpo, "Suporte")
        wine = shutil.which("wine") or shutil.which("wine64") or (
            "/usr/lib/wine/wine64" if os.path.exists("/usr/lib/wine/wine64")
            else None)
        versao = ""
        for candidato in ("/usr/lib/wine/wine64", "wine64", "wine"):
            versao = rodar([candidato, "--version"], 10)
            if versao:
                break
        self._info(c, "Suporte a .exe",
                   "Instalado" if wine else "Ainda não instalado")
        self._info(c, "Como abre",
                   "Clicar num .exe abre o programa")
        self._texto(c, "Um tradutor faz o programa do Windows "
                       "entender este sistema. Ele precisa das "
                       "partes antiga e nova juntas, porque "
                       "muito instalador ainda é da antiga.",
                    tamanho=11)
        botoes = self._botoes_linha(c, [
            ("Instalar suporte a .exe", self._instalar_exe,
             self.AZUL, "#ffffff"),
            ("Abrir o Canva (app)", self._abrir_canva,
             "#e9e9ee" if not _escuro(self) else "#3a3a3c",
             self.TXT)])
        self.botao_instalar_exe = botoes[0]
        self._instalando_exe = False
        self._estado_oculto(c, "exe")
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "Onde funciona")
        if _no_utm():
            self._info(c2, "Aqui no UTM SE do iPad",
                       "Só programa simples, mais lento")
            self._texto(c2, "No iPad o .exe de PC ainda precisa "
                            "de uma tradução a mais, porque o "
                            "processador é de outro tipo. Jogo "
                            "pesado não vem incluído e continua "
                            "improvável no iPad.", tamanho=11)
        else:
            self._info(c2, "Neste computador",
                       "Muitos .exe rodam de verdade")
            self._texto(c2, "Programa simples costuma rodar bem. "
                            "Jogo pesado pode não rodar, ou "
                            "rodar devagar — depende do jogo.",
                        tamanho=11)
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _instalar_exe(self):
        # Janela nativa de instalacao (apps/exe_nativo.py): senha
        # do Mint + progresso visivel + erro na tela. Antes abria
        # xfce4-terminal (caminho sem aspas) ou, sem terminal,
        # rodava o sudo sincrono sem tty -- a senha nao tinha
        # onde ser digitada e a instalacao morria em silencio
        # (relato 2026-12-26 18:22). Mesma janela do clique no
        # .exe sem Wine.
        janela = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "exe_nativo.py")
        if not os.path.isfile(janela):
            janela = os.path.expanduser(
                "~/computador-retro/apps/exe_nativo.py")
        try:
            subprocess.Popen([sys.executable, janela, "--instalar"],
                             start_new_session=True)
            self._definir_estado(
                "exe", "Abri a janela de instalação: digite a "
                "senha do Mint e toque em Instalar. Quando "
                "terminar, clique num .exe pra abrir.",
                "#30d158")
        except Exception as erro:
            self._definir_estado(
                "exe", f"Não consegui abrir a instalação: {erro}",
                "#ff453a")

    def _abrir_canva(self):
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "..", "abrir-canva")
        if not os.path.isfile(script):
            script = os.path.expanduser("~/computador-retro/abrir-canva")
        if os.path.isfile(script):
            subprocess.Popen(["bash", script])
            self._definir_estado(
                "exe", "Abrindo o Canva como app, em janela própria. "
                       "Entre com sua conta para ver seus designs.")
            return
        for navegador in ("falkon", "chromium", "chromium-browser",
                          "google-chrome", "firefox"):
            if shutil.which(navegador):
                subprocess.Popen([navegador, "https://www.canva.com/pt_br/"])
                self._definir_estado(
                    "exe", "Abrindo o Canva no navegador. Entre com "
                           "sua conta para ver seus designs.")
                return
        self._definir_estado("exe", "Nenhum navegador encontrado.",
                             "#ff453a")


    def _proj(self):
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def _abrir_spotlight(self):
        subprocess.Popen(["python3", os.path.join(
            self._proj(), "apps", "apps_v9.py"), "spotlight"])

    # ---------- Exportar / Importar configuracoes ----------
    def _sec_exportar(self, corpo):
        c = self._cartao(corpo, "Exportar todas as configurações")
        self._texto(c, "Configure o sistema do seu jeito e exporte tudo "
                       "num arquivo só: papel de parede (a imagem vai "
                       "dentro), dock, ícones, tela de bloqueio, "
                       "aparência, memória virtual, modos e o Muse. "
                       "Senhas e chaves secretas NUNCA entram no arquivo. "
                       "Depois é só mandar esse arquivo aqui no chat "
                       "pra ele virar o padrão do sistema.", tamanho=11)
        # Exportar e o primario (azul), Importar o secundario
        # (cinza), lado a lado igual as outras paginas; antes
        # ficavam empilhados, os dois azuis, larguras diferentes
        self._botoes_linha(c, [
            ("Exportar configurações…", self._exportar,
             self.AZUL, "#ffffff"),
            ("Importar configurações…", self._importar,
             "#e9e9ee" if not _escuro(self) else "#3a3a3c",
             self.TXT)])
        # estado desenhado (ponto + texto na largura toda do
        # cartao, igual Atualizacoes), escondido ate a primeira
        # acao: antes era um Label cru vazio com quebra fixa em
        # 590px, que deixava um vao enorme entre o texto e os
        # botoes e, depois de exportar, virava uma coluna
        # estreita com sobra a direita (pior no zoom)
        self._estado_export_texto = ""
        self._estado_export_cor = "#30d158"
        self._area_estado_export = tk.Frame(c, bg=self.CARD,
                                            cursor="arrow")
        # divisoria de verdade antes do estado (a primeira de
        # um grupo e pulada de proposito, aqui ela separa)
        self._area_estado_export._tem_linha = True
        self._divisoria(self._area_estado_export)
        self.estado_export = tk.Canvas(
            self._area_estado_export, height=30, bg=self.CARD,
            highlightthickness=0, bd=0, cursor="arrow")
        self.estado_export.pack(fill="x", padx=14, pady=(7, 9))
        self.estado_export.bind(
            "<Configure>",
            lambda _e: self._desenhar_estado_export())
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(corpo, "O que vai dentro do arquivo")
        for item in ["Aparência — claro ou escuro, cor, vidro e texto",
                     "Memória virtual e modos — os tamanhos escolhidos",
                     "Dock e apps — posição e ícones personalizados",
                     "Tela de bloqueio — relógio, widgets, nome e foto",
                     "Foco — os modos que você criou",
                     "Atalhos — os atalhos criados por você",
                     "Muse — o modo do agente, sem a chave secreta",
                     "Papel de parede — a imagem do fundo",
                     "Sua foto — se você tiver uma"]:
            self._info(c2, item.split(" — ")[0], item.split(" — ")[1])
        tk.Frame(c2, bg=self.CARD, height=6).pack()

    def _desenhar_estado_export(self):
        canvas = getattr(self, "estado_export", None)
        if canvas is None or not canvas.winfo_exists():
            return
        if not self._estado_export_texto:
            return
        w = canvas.winfo_width()
        if w < 80:
            return
        foto, alt = _img_status_update(
            w, self._estado_export_texto,
            self._estado_export_cor, self.SUB, self.CARD,
            self.fonte)
        if canvas.winfo_height() != alt:
            canvas.configure(height=alt)
        canvas.delete("all")
        canvas._foto = foto
        canvas.create_image(0, 0, anchor="nw", image=foto)

    def _definir_estado_export(self, texto, cor="#30d158"):
        self._estado_export_texto = texto
        self._estado_export_cor = cor
        if not self._area_estado_export.winfo_ismapped():
            self._area_estado_export.pack(fill="x")
        self._desenhar_estado_export()
        self.after_idle(self._desenhar_estado_export)

    @staticmethod
    def _tamanho_mb(nbytes):
        # tamanho sempre em MB/GB, nunca em bytes
        mb = nbytes / (1024 * 1024)
        if mb >= 1024:
            return f"{mb / 1024:.2f} GB".replace(".", ",")
        return f"{mb:.2f} MB".replace(".", ",")

    def _modulo_config(self):
        import importlib.util
        caminho = os.path.join(self._proj(), "apps", "configuracoes.py")
        spec = importlib.util.spec_from_file_location("configuracoes", caminho)
        modulo = importlib.util.module_from_spec(spec); spec.loader.exec_module(modulo)
        return modulo

    def _exportar(self):
        from macbook import (abrir_arquivo, salvar_arquivo)
        destino = salvar_arquivo(
            title="Exportar configurações", defaultextension=".zip",
            initialfile="computador-retro-configuracoes.zip",
            initialdir=os.path.expanduser("~/Downloads"),
            filetypes=[("Configurações do Computador Retrô", "*.zip")])
        if not destino:
            return
        try:
            r = self._modulo_config().exportar(destino)
            self._definir_estado_export(
                f"Exportado! {os.path.basename(destino)} "
                f"({self._tamanho_mb(r['tamanho'])}) com: "
                f"{', '.join(r['conteudo'])}. "
                "Manda esse arquivo aqui no chat pra virar o padrão.")
        except Exception as erro:
            self._definir_estado_export(
                f"Não consegui exportar: {erro}", "#ff453a")

    def _importar(self):
        from macbook import (abrir_arquivo, salvar_arquivo)
        origem = abrir_arquivo(
            title="Importar configurações",
            initialdir=os.path.expanduser("~/Downloads"),
            filetypes=[("Configurações do Computador Retrô", "*.zip")])
        if not origem:
            return
        try:
            self._modulo_config().importar(origem)
            self.cfg = ler_config()
            self._definir_estado_export(
                "Configurações importadas e aplicadas! Papel de "
                "parede, dock, tela de bloqueio e o resto já estão "
                "do jeito do arquivo.")
        except Exception as erro:
            self._definir_estado_export(
                f"Não consegui importar: {erro}", "#ff453a")

    # ---------- Personalizar tela de bloqueio ----------
    def _sec_bloqueio(self, corpo):
        modulo = self._modulo_config()
        self.bloq = modulo.ler_bloqueio()
        # previa estilo Mac/iPhone
        previa = tk.Canvas(corpo, width=300, height=430, bg="#06121f",
                           highlightthickness=1, highlightbackground=self.BORDA)
        previa.pack(side="left", padx=(32, 10), pady=8, anchor="n")
        self.previa_bloq = previa
        painel = tk.Frame(corpo, bg=self.BG)
        painel.pack(side="left", fill="both", expand=True)
        c = self._cartao(painel, "Relógio")
        self._radio_bloq(c, "relogio_estilo",
                         [("classico", "Clássico"), ("fino", "Fino"),
                          ("negrito", "Negrito"), ("arredondado", "Arredondado")])
        self._radio_bloq(c, "relogio_cor",
                         [("#ffffff", "Branco"), ("#ffe9a8", "Dourado"),
                          ("#a8e6ff", "Azul gelo"), ("#ffb3d9", "Rosa")])
        self._escala_bloq(c, "relogio_tamanho", "Tamanho do relógio", 56, 130)
        self._radio_bloq(c, "data_formato",
                         [("completa", "Data completa"), ("curta", "Data curta"),
                          ("sem_data", "Sem data")])
        tk.Frame(c, bg=self.CARD, height=6).pack()
        c2 = self._cartao(painel, "Widgets e usuário")
        widgets_bloq = []
        if _tem_bateria():
            widgets_bloq.append(("widget_bateria", "Bateria"))
        widgets_bloq.append(("widget_calendario", "Calendário"))
        for chave, nome in widgets_bloq:
            self._toggle_bloq(c2, chave, nome)
        self._texto(c2, "O Calendário só aparece na tela de "
                        "bloqueio quando há evento hoje.",
                    tamanho=11)
        linha = tk.Frame(c2, bg=self.CARD); linha.pack(fill="x", padx=8, pady=6)
        tk.Label(linha, text="Seu nome", bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(side="left")
        nome = tk.Entry(linha, font=("Noto Sans", self.fonte), relief="flat",
                        bg=self.BG, fg=self.TXT, width=18)
        nome.pack(side="right", ipady=5); nome.insert(0, self.bloq.get("nome", "Gustavo"))
        nome.bind("<KeyRelease>", lambda e: self._bloq_mudou("nome", nome.get()))
        self._botao(c2, "Escolher minha foto…", self._foto_bloqueio)
        self._botao(c2, "Escolher papel de parede…", self._papel_bloqueio)
        tk.Frame(c2, bg=self.CARD, height=6).pack()
        c3 = self._cartao(painel, "Fundo")
        self._escala_bloq(c3, "desfoque", "Desfoque do fundo", 0, 30)
        self._escala_bloq(c3, "escurecer", "Escurecer o fundo (%)", 0, 80)
        self._botao(c3, "Aplicar e ver a tela de bloqueio", self._aplicar_bloqueio)
        tk.Frame(c3, bg=self.CARD, height=6).pack()
        self._desenhar_previa()

    def _bloq_mudou(self, chave, valor):
        self.bloq[chave] = valor
        self._modulo_config().salvar_bloqueio(self.bloq)
        self._desenhar_previa()

    def _radio_bloq(self, pai, chave, opcoes):
        SegmentadoVidro(pai, self.CARD, opcoes,
                        escolhido=str(self.bloq.get(chave, opcoes[0][0])),
                        ao_mudar=lambda v: self._bloq_mudou(chave, v),
                        fonte=("Noto Sans", 11)).pack(fill="x", padx=8, pady=5)

    def _toggle_bloq(self, pai, chave, nome):
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=8, pady=5)
        tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(side="left")
        SwitchVidro(linha, self.CARD,
                    ligado=bool(self.bloq.get(chave, True)),
                    ao_mudar=lambda v: self._bloq_mudou(chave, v)
                    ).pack(side="right")

    def _escala_bloq(self, pai, chave, nome, minimo, maximo):
        linha = tk.Frame(pai, bg=self.CARD); linha.pack(fill="x", padx=14, pady=4)
        tk.Label(linha, text=nome, bg=self.CARD, fg=self.TXT,
                 font=("Noto Sans", self.fonte)).pack(anchor="w")
        SliderVidro(linha, self.CARD, minimo, maximo,
                    int(self.bloq.get(chave, minimo)),
                    ao_mudar=lambda v: self._bloq_mudou(
                        chave, int(round(v)))).pack(fill="x")

    def _foto_bloqueio(self):
        from macbook import (abrir_arquivo, salvar_arquivo)
        from configuracoes import pasta_usuario as _pasta_img
        caminho = abrir_arquivo(
            title="Sua foto", initialdir=_pasta_img("imagens"),
            filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp")])
        if caminho:
            self._bloq_mudou("foto", caminho)

    def _papel_bloqueio(self):
        from macbook import (abrir_arquivo, salvar_arquivo)
        from configuracoes import pasta_usuario as _pasta_img
        caminho = abrir_arquivo(
            title="Papel de parede", initialdir=_pasta_img("imagens"),
            filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp")])
        if caminho:
            self.cfg["papel_parede"] = caminho; salvar_config(self.cfg)
            self._bloq_mudou("papel_parede", caminho)

    def _aplicar_bloqueio(self):
        self._modulo_config().salvar_bloqueio(self.bloq)
        subprocess.Popen(["python3", os.path.join(
            self._proj(), "apps", "tela-bloqueio.py"), "--demo", "6"])

    def _desenhar_previa(self):
        try:
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
        except Exception:
            return
        modulo = self._modulo_config()
        w, h = 300, 430
        papel = modulo.papel_parede_atual(self.cfg, self.bloq)
        if papel:
            img = Image.open(papel).convert("RGB")
            escala = max(w / img.width, h / img.height)
            img = img.resize((int(img.width * escala), int(img.height * escala)))
            x = (img.width - w) // 2; y = (img.height - h) // 2
            img = img.crop((x, y, x + w, y + h))
        else:
            img = Image.new("RGB", (w, h), (6, 18, 31))
        if self.bloq.get("desfoque"):
            img = img.filter(ImageFilter.GaussianBlur(
                int(self.bloq["desfoque"]) / 3))
        if self.bloq.get("escurecer"):
            preto = Image.new("RGB", (w, h), (0, 0, 0))
            img = Image.blend(img, preto, int(self.bloq["escurecer"]) / 100)
        nome = self.bloq.get("nome") or "Gustavo"
        cor = self.bloq.get("relogio_cor", "#ffffff")
        tamanho = max(28, int(self.bloq.get("relogio_tamanho", 96)) // 2)
        fonte_relogio = ("Noto Sans", tamanho,
                         "bold" if self.bloq.get("relogio_estilo") != "fino"
                         else "normal")
        self._previa_img = ImageTk.PhotoImage(img)
        self.previa_bloq.delete("all")
        self.previa_bloq.create_image(0, 0, anchor="nw", image=self._previa_img)
        dias = ["segunda-feira", "terça-feira", "quarta-feira",
                "quinta-feira", "sexta-feira", "sábado", "domingo"]
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
                 "julho", "agosto", "setembro", "outubro", "novembro",
                 "dezembro"]
        agora = time.localtime()
        if self.bloq.get("data_formato") == "completa":
            data = (f"{dias[agora.tm_wday]}, {agora.tm_mday} de "
                    f"{meses[agora.tm_mon-1]}")
        elif self.bloq.get("data_formato") == "curta":
            data = time.strftime("%d/%m/%Y")
        else:
            data = ""
        if data:
            self.previa_bloq.create_text(w/2, 52, text=data, fill=cor,
                                         font=("Noto Sans", 11, "bold"))
        self.previa_bloq.create_text(w/2, 105, text=_agora_demo().strftime("%H:%M"),
                                     fill=cor, font=fonte_relogio)
        widgets = []
        if _tem_bateria() and self.bloq.get("widget_bateria"):
            widgets.append("Bateria")
        if self.bloq.get("widget_calendario"): widgets.append("Calendário")
        if widgets:
            self.previa_bloq.create_rectangle(
                30, 150, w-30, 150+26*len(widgets)+14,
                fill="#142030", outline="#3a4a63")
            for i, texto in enumerate(widgets):
                self.previa_bloq.create_text(48, 168+i*26, text=texto,
                                             fill="white", anchor="w",
                                             font=("Noto Sans", 11))
        self.previa_bloq.create_oval(w/2-26, h-118, w/2+26, h-66,
                                     fill="#2f7df6", outline="white", width=2)
        self.previa_bloq.create_oval(w/2-8, h-108, w/2+8, h-92,
                                     fill="white", outline="")
        self.previa_bloq.create_arc(w/2-17, h-92, w/2+17, h-58,
                                    start=0, extent=180,
                                    fill="white", outline="")
        self.previa_bloq.create_text(w/2, h-48, text=nome, fill="white",
                                     font=("Noto Sans", 12, "bold"))
        self.previa_bloq.create_text(w/2, h-24,
                                     text="Clique ou pressione Enter",
                                     fill="#dbeafe", font=("Noto Sans", 9))

    def _sec_atualizacoes(self, corpo):
        c = self._cartao(corpo, "Atualização de Software")
        self._info(c, "Versão atual", versao_atual())
        self._info(c, "De onde vem",
                   "GitHub: programacaogu/computador-retro")
        self._toggle(c, "atualizacoes_automaticas",
                     "Atualizações automáticas ao ligar",
                     "Procura no GitHub e instala a versão mais recente.", True)
        # divisoria antes do estado, igual as outras linhas do
        # grupo (antes o texto flutuava colado na descricao do
        # interruptor, sem fio separando)
        self._divisoria(c)
        self._status_texto = self._status_update()
        self._status_cor = "#30d158"
        self.estado_update = tk.Canvas(
            c, height=30, bg=self.CARD, highlightthickness=0,
            bd=0, cursor="arrow")
        self.estado_update.pack(fill="x", padx=14, pady=(7, 2))
        self.estado_update.bind(
            "<Configure>",
            lambda _e: self._desenhar_status_update())
        self._verificando = False
        # Erro de apt registrado (relato 2026-12-26 20:08: ele
        # saiu da tela e o erro sumiu): o botão vira Tentar de
        # novo e o erro continua visível aqui ao reabrir.
        rotulo_botao = ("Tentar de novo" if self._erro_instalacao()
                        else "Verificar agora")
        self.botao_verificar = BotaoPilula(
            c, self.CARD, rotulo_botao, self._verificar,
            cor=self.AZUL)
        self.botao_verificar.pack(anchor="w", padx=14,
                                  pady=(6, 12))

    def _desenhar_status_update(self):
        canvas = getattr(self, "estado_update", None)
        if canvas is None or not canvas.winfo_exists():
            return
        w = canvas.winfo_width()
        if w < 80:
            return
        foto, alt = _img_status_update(
            w, self._status_texto, self._status_cor, self.SUB,
            self.CARD, self.fonte)
        if canvas.winfo_height() != alt:
            canvas.configure(height=alt)
        canvas.delete("all")
        canvas._foto = foto
        canvas.create_image(0, 0, anchor="nw", image=foto)

    def _definir_status_update(self, texto, cor="#30d158"):
        self._status_texto = texto
        self._status_cor = cor
        self._desenhar_status_update()

    def _erro_instalacao(self):
        """Erro permanente do apt (erro-instalacao.json, gravado
        por pc/dependencias.sh e pelo instalador do Bambu):
        fechar a tela não apaga mais o erro (relato 20:08)."""
        try:
            with open(os.path.join(CONFIG_DIR,
                                   "erro-instalacao.json"),
                      encoding="utf-8") as f:
                e = json.load(f)
            return e if e.get("causa") else None
        except Exception:
            return None

    @staticmethod
    def _simples(texto):
        """Linguagem simples na tela (relato 2026-12-26 20:20:
        'eu não sou expert não mano'): aviso/erro gravado por
        versão antiga pode trazer jargão; traduz na exibição.
        O detalhe técnico fica no registro, pra diagnóstico."""
        trocas = [
            ("Faltam dependências do sistema (Bambu, .exe, "
             ".apk, App Store). Você não precisa fazer nada "
             "agora: na próxima vez que clicar em Verificar "
             "agora, peço a senha uma vez e instalo tudo "
             "durante a própria atualização.",
             "Faltam algumas peças pro Bambu, EXE, APK e App "
             "Store funcionarem. Clica em Verificar agora, "
             "digita tua senha uma vez e eu instalo tudo "
             "sozinho, durante a própria atualização."),
            ("dependências", "peças que faltam"),
            ("dependência", "peça que falta"),
            ("bibliotecas", "peças"), ("biblioteca", "peça"),
            ("instalador de pacotes (apt)", "instalador"),
            ("instalador de pacotes", "instalador"),
            ("pacotes quebrados", "coisa quebrada"),
            ("repositório de pacotes", "lugar de onde eu baixo"),
            ("Detalhe do apt:", "Detalhe guardado no registro."),
        ]
        for velho, novo in trocas:
            texto = texto.replace(velho, novo)
        return texto

    def _status_update(self):
        erro = self._erro_instalacao()
        try:
            with open(os.path.join(CONFIG_DIR, "atualizacao-status.json"),
                      encoding="utf-8") as f:
                s = json.load(f)
            feito = s.get("resultado", "")
            remota = s.get("versao_remota", "")
            amigavel = {
                "atualizado-agora":
                    f"Atualizado para a versão {remota}.",
                "atualizado": "Você já está na versão mais recente.",
                "atualizado-com-aviso":
                    "Atualizado, com um aviso abaixo.",
                "conferencia": "Conferência feita.",
                "versao-nova-disponivel":
                    f"Tem versão nova disponível: {remota}. "
                    "Clique em Verificar agora pra baixar e instalar.",
                "sem-conexao-ou-repositorio":
                    "Não consegui pesquisar o GitHub da última vez.",
            }.get(feito, feito or "—")
            texto = (f"Última verificação: "
                     f"{s.get('ultima_verificacao', '—')} • "
                     f"{amigavel}")
            aviso = (s.get("aviso") or "").strip()
            if aviso and aviso not in texto:
                texto += " " + self._simples(aviso)
            if erro:
                texto += (f" Último erro de instalação "
                          f"({erro.get('quando', '')}): "
                          f"{self._simples(erro.get('causa', ''))}")
                detalhe = (erro.get("detalhe_apt") or "").strip()
                if detalhe:
                    # detalhe técnico só no registro, pra foto
                    # de diagnóstico; na tela, linguagem simples
                    pass
                texto += " Clique em Tentar de novo."
            return texto
        except Exception:
            if erro:
                return (f"Último erro de instalação "
                        f"({erro.get('quando', '')}): "
                        f"{self._simples(erro.get('causa', ''))} "
                        "Clique em Tentar de novo.")
            return "Ainda não houve verificação nesta instalação."

    def _pedir_senha_atualizacao(self, resultado):
        """Senha uma vez só, na própria janela de atualização:
        as dependências (Bambu, .exe, .apk) instalam durante a
        atualização, não numa janela separada depois (relato
        2026-12-26 19:55). A senha fica só na memória."""
        dialogo = tk.Toplevel(self)
        dialogo.title("Senha para instalar tudo")
        dialogo.configure(bg=self.CARD)
        dialogo.attributes("-topmost", True)
        dialogo.transient(self)
        tk.Label(dialogo,
                 text="Instalar tudo durante a atualização",
                 font=("Noto Sans", 14, "bold"), bg=self.CARD,
                 fg=self.TXT).pack(anchor="w", padx=20,
                                     pady=(16, 4))
        tk.Label(dialogo,
                 text="Faltam algumas peças pro Bambu, EXE e "
                      "APK funcionarem. Digita tua senha uma "
                      "vez e eu instalo tudo sozinho, agora, "
                      "durante esta mesma atualização. Pode "
                      "demorar e baixar bastante na primeira "
                      "vez.",
                 font=("Noto Sans", 11), wraplength=460,
                 justify="left", bg=self.CARD,
                 fg=self.TXT).pack(anchor="w", padx=20, pady=4)
        tk.Label(dialogo, text="Sua senha do PC (fica só na "
                               "memória):",
                 font=("Noto Sans", 11), bg=self.CARD,
                 fg=self.TXT).pack(anchor="w", padx=20,
                                     pady=(10, 2))
        campo = tk.Entry(dialogo, show="\u2022",
                         font=("Noto Sans", 12), width=32)
        campo.pack(anchor="w", padx=20)
        campo.focus_set()
        botoes = tk.Frame(dialogo, bg=self.CARD)
        botoes.pack(anchor="e", padx=20, pady=(14, 16))

        def responder(valor):
            resultado["senha"] = valor
            dialogo.destroy()

        tk.Button(botoes, text="Agora não",
                  command=lambda: responder("")).pack(
                      side="left", padx=4)
        tk.Button(botoes, text="Instalar tudo",
                  command=lambda: responder(campo.get()),
                  bg=self.AZUL, fg="white",
                  font=("Noto Sans", 11, "bold")).pack(
                      side="left", padx=4)
        campo.bind("<Return>",
                   lambda _e: responder(campo.get()))
        dialogo.protocol("WM_DELETE_WINDOW",
                         lambda: responder(""))
        dialogo.update_idletasks()
        x = max(0, (dialogo.winfo_screenwidth()
                    - dialogo.winfo_reqwidth()) // 2)
        y = max(0, (dialogo.winfo_screenheight()
                    - dialogo.winfo_reqheight()) // 3)
        dialogo.geometry("+%d+%d" % (x, y))
        # relato 20:22: "nem a senha ele vai perguntar" -- o
        # dialogo podia nascer atras dos Ajustes (janela sem
        # moldura do sistema). Sobe, foca e repete o lift.
        dialogo.deiconify()
        dialogo.lift()
        dialogo.focus_force()
        campo.focus_force()
        dialogo.after(300, lambda: dialogo.winfo_exists()
                      and (dialogo.lift(), campo.focus_force()))
        dialogo.grab_set()

    def _verificar(self):
        # Bug real 2026-12-26 16:38 (video do Gustavo): o botao
        # so verificava (--check), achava a 10.13.0, e clicar de
        # novo nao instalava nada -- sem botao Instalar, e a
        # automatica so ao ligar. Quem clica quer atualizar:
        # agora o mesmo clique verifica E, achando versao nova,
        # baixa e instala na hora (atualizar-sistema.sh sem
        # --check), mostrando o progresso real linha a linha,
        # sem travar a janela. Ja atualizado nao reinstala
        # (o script confere a versao antes), falha de rede nao
        # anuncia sucesso: o estado final vem do
        # atualizacao-status.json que o script grava.
        if getattr(self, "_verificando", False):
            return
        self._verificando = True
        botao = self.botao_verificar
        botao.cor = "#aeaeb2"
        botao.configure(cursor="arrow")
        botao.definir_texto("Verificando…")
        resultado = {}

        def limpar(linha):
            linha = linha.strip()
            if linha.startswith("[") and "] " in linha:
                linha = linha.split("] ", 1)[1]
            # linha crua do instalador é detalhe de registro,
            # não texto principal (linguagem simples, 20:20)
            baixa = linha.lower()
            if baixa.startswith(("get:", "hit:", "ign:", "err:",
                                 "unpacking", "setting up",
                                 "reading package", "building dep",
                                 "selecting previously",
                                 "preparing to unpack",
                                 "processing triggers",
                                 "the following", "need to get",
                                 "after this operation",
                                 "do you want to continue",
                                 "debconf:", "update-alternatives",
                                 "created symlink")):
                return ""
            return self._simples(linha)

        def pesquisar():
            script = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "..", "atualizar-sistema.sh")
            if not os.path.isfile(script):
                script = os.path.expanduser(
                    "~/computador-retro/atualizar-sistema.sh")
            if not os.path.isfile(script):
                resultado["texto"] = (
                    "Não achei o atualizador nesta instalação. "
                    "Nada foi alterado.")
                resultado["cor"] = "#ff453a"
                return
            linhas = []
            try:
                # Dependencias instalam DURANTE a atualizacao
                # (relato 2026-12-26 19:55): o atualizador pede
                # a senha uma vez so, nesta mesma janela, pelo
                # marcador RETRO_PEDE_SENHA; a senha volta por
                # uma linha no stdin e fica so na memoria.
                ambiente = dict(os.environ)
                ambiente["RETRO_ATUALIZACAO_INTERATIVA"] = "1"
                proc = subprocess.Popen(
                    ["bash", script], stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True, bufsize=1,
                    env=ambiente, start_new_session=True)
                # Relato 20:22: "verificando rodando
                # infinitamente, nem a senha perguntou". Antes
                # o unico teto era 1 hora e etapa silenciosa
                # (rede, conferencia, icones) nao dizia nada.
                # Agora: sem nenhuma linha por X segundos (fora
                # a espera da senha), cancela sozinho, mata o
                # grupo inteiro e diz o motivo + tentar de novo.
                resultado["inicio"] = time.time()
                resultado["ultima_linha"] = time.time()
                sem_sinal = float(os.environ.get(
                    "RETRO_VERIFICAR_SEM_SINAL_SEG", "120"))
                parar_vigia = threading.Event()

                def vigiar():
                    while not parar_vigia.wait(2):
                        if proc.poll() is not None:
                            return
                        if resultado.get("pede_senha"):
                            resultado["ultima_linha"] = time.time()
                            continue
                        if (time.time()
                                - resultado.get("ultima_linha", 0)
                                > sem_sinal):
                            resultado["cancelado"] = (
                                "Parei sozinho: fiquei "
                                f"{int(sem_sinal)} segundos sem "
                                "nenhum sinal da atualização, "
                                "então ela travou. Nada foi "
                                "alterado; clica em Tentar de "
                                "novo. Se repetir, manda foto "
                                "desta tela.")
                            try:
                                os.killpg(proc.pid, 9)
                            except Exception:
                                proc.kill()
                            return

                vigia = threading.Thread(target=vigiar,
                                         daemon=True)
                vigia.start()
                try:
                    for linha in proc.stdout:
                        resultado["ultima_linha"] = time.time()
                        if linha.strip() == "RETRO_PEDE_SENHA":
                            resultado["pede_senha"] = True
                            resultado["progresso"] = (
                                "Preciso da sua senha uma vez só "
                                "pra instalar tudo durante a "
                                "atualização…")
                            espera_senha = float(os.environ.get(
                                "RETRO_SENHA_ESPERA_SEG", "300"))
                            limite_senha = time.time() + espera_senha
                            while "senha" not in resultado:
                                if time.time() > limite_senha:
                                    resultado["senha"] = ""
                                    break
                                time.sleep(0.15)
                            try:
                                proc.stdin.write(
                                    resultado.pop("senha") + "\n")
                                proc.stdin.flush()
                            except Exception:
                                pass
                            resultado.pop("pede_senha", None)
                            continue
                        linha = limpar(linha)
                        if linha:
                            linhas.append(linha)
                            resultado["progresso"] = linha
                    proc.wait()
                finally:
                    parar_vigia.set()
                codigo = proc.returncode
            except Exception as erro:
                resultado["texto"] = (
                    f"Não consegui atualizar agora: {erro}. "
                    "Nada foi alterado.")
                resultado["cor"] = "#ff453a"
                return
            if resultado.get("cancelado"):
                resultado["texto"] = resultado["cancelado"]
                resultado["cor"] = "#ff453a"
                resultado["tentar_de_novo"] = True
                return
            ultima = linhas[-1] if linhas else ""
            estado = {}
            try:
                with open(os.path.join(
                        CONFIG_DIR, "atualizacao-status.json"),
                        encoding="utf-8") as f:
                    estado = json.load(f)
            except Exception:
                pass
            feito = estado.get("resultado", "")
            remota = estado.get("versao_remota", "")
            atual = versao_atual()
            if feito == "atualizado-agora":
                resultado["texto"] = (
                    f"Atualizado para a versão {remota or atual}, "
                    "com tudo instalado durante a "
                    "própria atualização. Não precisa reiniciar.")
                resultado["cor"] = "#30d158"
                resultado["reconstruir"] = True
            elif feito == "atualizado":
                resultado["texto"] = (
                    f"Você já está na versão mais recente "
                    f"({atual}). Nada pra instalar.")
                resultado["cor"] = "#30d158"
            elif feito in ("atualizado-com-aviso", "conferencia"):
                resultado["texto"] = (
                    estado.get("aviso") or ultima
                    or "Atualizado, com um aviso no registro.")
                resultado["cor"] = "#ff9f0a"
                resultado["reconstruir"] = True
            elif feito == "sem-conexao-ou-repositorio":
                resultado["texto"] = (
                    "Não consegui pesquisar o GitHub (sem "
                    "internet ou repositório fora do ar). Nada "
                    "foi alterado; tenta de novo daqui a pouco.")
                resultado["cor"] = "#ff453a"
            elif feito in ("falha-download", "pacote-recusado",
                           "pacote-quebrado", "versao-nao-bate",
                           "falha-backup", "resposta-invalida"):
                resultado["texto"] = (
                    (ultima + " " if ultima else "")
                    + "Nada foi alterado; tenta de novo.")
                resultado["cor"] = "#ff453a"
            elif feito == "falha-ao-aplicar":
                resultado["texto"] = (
                    ultima or "Não consegui terminar a "
                    "atualização; a versão anterior foi "
                    "restaurada.")
                resultado["cor"] = "#ff453a"
            elif codigo != 0:
                resultado["texto"] = (
                    ultima or "Não consegui atualizar agora. "
                    "Nada foi alterado; tenta de novo.")
                resultado["cor"] = "#ff453a"
            else:
                resultado["texto"] = (
                    ultima or self._status_update())
                resultado["cor"] = "#30d158"

        threading.Thread(target=pesquisar, daemon=True).start()
        pontos = [0]
        instalando = [False]

        def acompanhar():
            nonlocal botao
            if not self.estado_update.winfo_exists():
                self._verificando = False
                return
            if "texto" in resultado:
                self._verificando = False
                if (resultado.get("reconstruir")
                        and getattr(self, "_linha_atual", "")
                        == "atualizacoes"):
                    # a linha "Versao atual" nasceu com a versao
                    # velha; reconstroi a pagina pra ela mostrar
                    # a nova, e reaplica o estado de sucesso nos
                    # widgets novos
                    pagina = self.paginas.pop("atualizacoes", None)
                    if pagina is not None:
                        pagina.destroy()
                    self.mostrar("atualizacoes")
                    botao = self.botao_verificar
                if botao.winfo_exists():
                    self._definir_status_update(
                        resultado["texto"], resultado["cor"])
                    botao.cor = self.AZUL
                    botao.configure(cursor="hand2")
                    botao.definir_texto(
                        "Tentar de novo"
                        if resultado.get("tentar_de_novo")
                        else "Verificar agora")
                return
            if (resultado.get("pede_senha")
                    and not resultado.get("dialogo_senha")):
                resultado["dialogo_senha"] = True
                self._pedir_senha_atualizacao(resultado)
            progresso = resultado.get("progresso", "")
            decorrido = int(time.time()
                            - resultado.get("inicio", time.time()))
            if progresso and decorrido >= 5:
                progresso = f"{progresso} ({decorrido}s)"
            if progresso.startswith("Baixando a versão"):
                if not instalando[0] and botao.winfo_exists():
                    instalando[0] = True
                    botao.definir_texto("Baixando e instalando…")
                self._definir_status_update(progresso, "#ff9f0a")
            elif progresso:
                self._definir_status_update(progresso, "#ff9f0a")
            else:
                pontos[0] = pontos[0] % 3 + 1
                self._definir_status_update(
                    "Procurando versão nova no GitHub — se tiver, "
                    "baixo e instalo na hora" + "." * pontos[0],
                    "#ff9f0a")
            self.after(420, acompanhar)

        acompanhar()

if __name__ == "__main__":
    pagina = None
    for arg in sys.argv:
        if arg.startswith("--pagina="):
            pagina = arg.split("=", 1)[1]
    Ajustes(inicial="--inicial" in sys.argv, abrir_fifa="--fifa" in sys.argv,
            abrir_atualizacoes="--atualizacoes" in sys.argv,
            pagina=pagina).mainloop()
