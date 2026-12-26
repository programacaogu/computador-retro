#!/usr/bin/env python3
"""Calculadora estilo macOS atual, original: botoes redondos,
operadores laranja, visor com a expressao, historico ao lado
(clique num resultado pra reusar, da pra limpar) e modo
cientifico completo igual ao do MacBook (botao raiz ou
Ctrl+2, Ctrl+1 volta ao basico): parenteses, memoria
mc/m+/m-/mr, 2nd com as inversas (sin-1, y^x, 2^x, log_y,
log2), potencias e raizes, ln/log, x!, sin/cos/tan,
sinh/cosh/tanh, e, EE (notacao cientifica), Deg/Rad e Rand,
com a ordem das operacoes de verdade (2 + 3 x 4 = 14).
Converter tem Moeda igual ao MacBook (Real, Dolar, Euro,
Libra e mais), com cotacao de verdade buscada na internet
e salva pra usar sem internet, avisando a data na tela.
Teclado funciona, inclusive Ctrl+C/Ctrl+V (copiar o
resultado e colar um numero, como na Calculadora do
MacBook). O Historico tem busca nas contas, agrupa por
dia (Hoje, Ontem, data), apaga uma conta so e copia o
resultado pelo botaozinho na linha. Botao direito no visor,
nos botoes ou numa conta do Historico abre o menu igual ao
MacBook: copiar/colar, limpar, Modo (Basica/Cientifica/
Programador, o atual marcado), Converter, Historico e, numa
conta, usar/copiar/apagar aquela conta."""

import datetime, json, math, os, random, re, sys, time
import tkinter as tk, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from macbook import tema_tk, semaforo
except Exception:
    tema_tk=lambda r: r
    semaforo=None

# Converter igual ao da Calculadora do MacBook: categorias com
# unidades de verdade (fator pra unidade-base; temperatura pela
# formula). Ultimos dois numeros: unidade inicial de/para.
# Moeda: fator = quantos reais vale 1 unidade. Os valores daqui
# sao so a reserva inicial; ao abrir o Converter a cotacao de
# verdade e buscada na internet e salva em cache (sem internet,
# usa a salva e a tela avisa a data). Nada de cotacao inventada
# passando por atual.
MOEDAS = [("Real", "R$", "BRL"), ("Dólar", "US$", "USD"),
          ("Euro", "\u20ac", "EUR"), ("Libra", "\u00a3", "GBP"),
          ("Peso argentino", "ARS", "ARS"),
          ("Iene", "\u00a5", "JPY"), ("Yuan", "CNY", "CNY"),
          ("Dólar canadense", "CA$", "CAD"),
          ("Dólar australiano", "A$", "AUD"),
          ("Franco suíço", "CHF", "CHF")]
_RESERVA = {"BRL": 1.0, "USD": 5.40, "EUR": 6.30, "GBP": 7.20,
            "ARS": 0.0037, "JPY": 0.035, "CNY": 0.76, "CAD": 3.90,
            "AUD": 3.55, "CHF": 6.80}
COTACAO = {"data": None, "buscando": False, "tentou": False}
_COTACAO_ARQ = os.path.expanduser(
    "~/.config/computador-retro/cotacao-moedas.json")


def _aplicar_cotacao(fatores, data):
    unidades = CONVERSOES[0][1]
    for i, (nome, simbolo, codigo) in enumerate(MOEDAS):
        if codigo in fatores and fatores[codigo] > 0:
            unidades[i] = (nome, simbolo, float(fatores[codigo]))
    COTACAO["data"] = data


def carregar_cotacao_salva():
    try:
        with open(_COTACAO_ARQ, encoding="utf-8") as f:
            dados = json.load(f)
        _aplicar_cotacao(dados["fatores"], dados.get("data"))
    except Exception:
        pass


def buscar_cotacao(ao_terminar):
    """Busca a cotacao do dia (base Real) numa fonte gratuita
    sem chave, salva em cache e avisa a janela pra redesenhar.
    Sem internet, mantem a salva/reserva e marca que tentou."""
    import threading, urllib.request

    def trabalho():
        try:
            with urllib.request.urlopen(
                    "https://open.er-api.com/v6/latest/BRL",
                    timeout=8) as resp:
                dados = json.load(resp)
            taxas = dados["rates"]
            fatores = {codigo: 1.0 / taxas[codigo]
                       for _n, _s, codigo in MOEDAS
                       if codigo in taxas and taxas[codigo]}
            fatores["BRL"] = 1.0
            import datetime
            data = datetime.date.today().strftime("%d/%m")
            _aplicar_cotacao(fatores, data)
            try:
                os.makedirs(os.path.dirname(_COTACAO_ARQ),
                            exist_ok=True)
                with open(_COTACAO_ARQ, "w", encoding="utf-8") as f:
                    json.dump({"fatores": fatores, "data": data}, f)
            except Exception:
                pass
        except Exception:
            pass
        COTACAO["buscando"] = False
        COTACAO["tentou"] = True
        try:
            ao_terminar()
        except Exception:
            pass

    COTACAO["buscando"] = True
    threading.Thread(target=trabalho, daemon=True).start()


CONVERSOES = [
    ("Moeda", [(nome, simbolo, _RESERVA[codigo])
               for nome, simbolo, codigo in MOEDAS], 1, 0),
    ("Comprimento", [("Milímetro", "mm", 0.001),
                     ("Centímetro", "cm", 0.01), ("Metro", "m", 1.0),
                     ("Quilômetro", "km", 1000.0),
                     ("Polegada", "pol", 0.0254), ("Pé", "pé", 0.3048),
                     ("Jarda", "jarda", 0.9144),
                     ("Milha", "mi", 1609.344)], 3, 7),
    ("Massa", [("Miligrama", "mg", 1e-6), ("Grama", "g", 0.001),
               ("Quilograma", "kg", 1.0), ("Tonelada", "t", 1000.0),
               ("Onça", "oz", 0.028349523125),
               ("Libra", "lb", 0.45359237)], 2, 5),
    ("Temperatura", [("Celsius", "\u00b0C", None),
                     ("Fahrenheit", "\u00b0F", None),
                     ("Kelvin", "K", None)], 0, 1),
    ("Volume", [("Mililitro", "mL", 0.001), ("Litro", "L", 1.0),
                ("Metro cúbico", "m\u00b3", 1000.0),
                ("Galão (EUA)", "gal", 3.785411784),
                ("Xícara", "xícara", 0.2365882365)], 1, 3),
    ("Tempo", [("Segundo", "s", 1.0), ("Minuto", "min", 60.0),
               ("Hora", "h", 3600.0), ("Dia", "dia", 86400.0),
               ("Semana", "semana", 604800.0),
               ("Ano", "ano", 31557600.0)], 2, 1),
    ("Área", [("Centímetro quadrado", "cm\u00b2", 0.0001),
              ("Metro quadrado", "m\u00b2", 1.0),
              ("Hectare", "ha", 10000.0),
              ("Quilômetro quadrado", "km\u00b2", 1e6),
              ("Acre", "acre", 4046.8564224),
              ("Pé quadrado", "pé\u00b2", 0.09290304)], 1, 2),
    ("Velocidade", [("Quilômetro por hora", "km/h", 1.0),
                    ("Metro por segundo", "m/s", 3.6),
                    ("Milha por hora", "mph", 1.609344),
                    ("Nó", "nó", 1.852)], 0, 2),
    ("Dados", [("Byte", "B", 1.0), ("Kilobyte", "KB", 1e3),
               ("Megabyte", "MB", 1e6), ("Gigabyte", "GB", 1e9),
               ("Terabyte", "TB", 1e12)], 3, 2),
]


def converter_valor(categoria, de, para, valor):
    """Converte de verdade entre as unidades da categoria."""
    unidades = CONVERSOES[categoria][1]
    if CONVERSOES[categoria][0] == "Temperatura":
        celsius = {"\u00b0C": valor,
                   "\u00b0F": (valor - 32) * 5 / 9,
                   "K": valor - 273.15}[unidades[de][1]]
        return {"\u00b0C": celsius,
                "\u00b0F": celsius * 9 / 5 + 32,
                "K": celsius + 273.15}[unidades[para][1]]
    return valor * unidades[de][2] / unidades[para][2]


HISTORICO = os.path.expanduser(
    "~/.config/computador-retro/calculadora-historico.json")


def _normalizar_calc(texto):
    """Minusculas sem acento, pra busca do Historico achar
    "divisao" em "Divisão" e "45" em qualquer conta."""
    return "".join(c for c in unicodedata.normalize(
        "NFKD", str(texto).lower()) if not unicodedata.combining(c))


def _grupo_historico(quando, hoje=None):
    """Rotulo do dia de uma conta do Historico: Hoje, Ontem,
    "sex, 19 de dez" ou Antes (conta antiga, sem data salva)."""
    if not quando:
        return "Antes"
    hoje = hoje or datetime.date.today()
    dia = datetime.date.fromtimestamp(quando)
    if dia == hoje:
        return "Hoje"
    if dia == hoje - datetime.timedelta(days=1):
        return "Ontem"
    semana = ("seg", "ter", "qua", "qui", "sex", "sáb", "dom")
    meses = ("jan", "fev", "mar", "abr", "mai", "jun", "jul",
             "ago", "set", "out", "nov", "dez")
    return "%s, %d de %s" % (semana[dia.weekday()], dia.day,
                             meses[dia.month - 1])

BG = "#1c1c1e"; DISPLAY = "#ffffff"; SUB = "#8e8e93"
NUM = "#333336"; NUM_TXT = "#ffffff"; FUNC = "#a5a5a5"; FUNC_TXT = "#000000"
OP = "#ff9f0a"; OP_TXT = "#ffffff"

_SUPER = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
_SUB = str.maketrans("0123456789-", "₀₁₂₃₄₅₆₇₈₉₋")


def _super_calc(texto):
    """Expoente em sobrescrito (2 elevado a 10 vira 2 com o
    10 pequenininho em cima); None se nao der (decimal etc.)."""
    texto = str(texto)
    if texto and all(c in "0123456789-" for c in texto):
        return texto.translate(_SUPER)
    return None


def _sub_calc(texto):
    texto = str(texto)
    if texto and all(c in "0123456789-" for c in texto):
        return texto.translate(_SUB)
    return None


def _arquivo_fonte_calc(texto, padrao):
    """A Noto Sans nao tem raiz nem o menos de verdade; nesses
    textos usa a DejaVu, que tem, em vez de virar caixinha."""
    if padrao.startswith("Noto") and any(
            c in str(texto) for c in ("√", "−")):
        return "DejaVuSans.ttf"
    return padrao


def _fonte_calc(arquivo, tamanho):
    """Fonte TrueType pra desenhar glifos em imagem 4x (suaves,
    sem a serrilha do texto do canvas)."""
    from PIL import ImageFont
    for fp in ("/usr/share/fonts/truetype/noto/" + arquivo,
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(fp, tamanho)
        except Exception:
            continue
    return ImageFont.load_default()


def _rgb_calc(hexa):
    return tuple(int(hexa[i:i + 2], 16) for i in (1, 3, 5))


def _forma_vidro_calc(largura, altura, topo, base, fundo=BG):
    """Circulo/pilula de vidro escuro em imagem 4x: gradiente
    vertical delicado, sombra desfocada embaixo, fio de luz no
    topo e borda que some, sem contorno duro nem costura.
    Devolve (imagem, desenho, escala)."""
    from PIL import Image, ImageDraw, ImageFilter
    E = 4
    im = Image.new("RGBA", (largura * E, altura * E),
                   _rgb_calc(fundo) + (255,))
    caixa = (2 * E, 2 * E, (largura - 2) * E - 1, (altura - 2) * E - 1)
    raio = (altura - 4) * E // 2
    sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle(
        (caixa[0], caixa[1] + 2 * E, caixa[2], caixa[3] + 2 * E),
        radius=raio, fill=(0, 0, 0, 110))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(1.2 * E)))
    mascara = Image.new("L", im.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle(caixa, radius=raio,
                                               fill=255)
    grad = Image.new("RGBA", im.size)
    gd = ImageDraw.Draw(grad)
    ct, cb = _rgb_calc(topo), _rgb_calc(base)
    for y in range(caixa[1], caixa[3] + 1):
        t = (y - caixa[1]) / max(1, caixa[3] - caixa[1])
        gd.line([(0, y), (im.width, y)], fill=(
            round(ct[0] + (cb[0] - ct[0]) * t),
            round(ct[1] + (cb[1] - ct[1]) * t),
            round(ct[2] + (cb[2] - ct[2]) * t), 255))
    im.paste(grad, (0, 0), mascara)
    d = ImageDraw.Draw(im, "RGBA")
    # Borda clarinha que some + fio de luz so no topo.
    d.rounded_rectangle(caixa, radius=raio,
                        outline=(255, 255, 255, 30), width=E)
    if largura > altura + 8:
        # Pilula: fio de luz so no trecho reto do topo (o arco da
        # elipse inteira cruzava a pilula e virava costura).
        d.line([(caixa[0] + raio, caixa[1] + E),
                (caixa[2] - raio, caixa[1] + E)],
               fill=(255, 255, 255, 52), width=2)
    else:
        d.arc((caixa[0] + E, caixa[1] + E, caixa[2] - E, caixa[3] - E),
              start=185, end=355, fill=(255, 255, 255, 52), width=2)
    return im, d, E



def _desenhar_simbolo_calc(d, E, cx, cy, rotulo, cor, escala=1.0):
    """Menos e raiz desenhados a mao (a Noto Sans nao tem esses
    glifos e eles viravam caixinha): traco com pontas redondas,
    na cor do botao. Devolve True se desenhou."""
    if rotulo not in ("\u2212", "\u221ax"):
        return False
    cor_rgba = _rgb_calc(cor) + (255,)
    w = max(2, round(2.4 * escala * E))

    def traco(pontos):
        d.line([(x * E, y * E) for x, y in pontos], fill=cor_rgba,
               width=w, joint="curve")
        for x, y in (pontos[0], pontos[-1]):
            r = w / 2
            d.ellipse((x * E - r, y * E - r, x * E + r, y * E + r),
                      fill=cor_rgba)

    if rotulo == "\u2212":
        traco([(cx - 10 * escala, cy), (cx + 10 * escala, cy)])
    else:  # raiz com o x ao lado, igual ao simbolo do MacBook
        traco([(cx - 12 * escala, cy + 1 * escala),
               (cx - 9 * escala, cy + 1 * escala),
               (cx - 6 * escala, cy + 7 * escala),
               (cx - 1 * escala, cy - 8 * escala),
               (cx + 3 * escala, cy - 8 * escala)])
        fonte = _fonte_calc("NotoSans-Regular.ttf",
                            round(17 * escala) * E)
        d.text(((cx + 8.5 * escala) * E, (cy + 2 * escala) * E), "x",
               font=fonte, fill=cor_rgba, anchor="mm")
    return True


class BotaoTopoCalc(tk.Canvas):
    """Pilula/circulo do topo da Calculadora (Historico e raiz)
    em imagem 4x: vidro escuro suave sobre o fundo escuro, sem o
    contorno/sombra claros de antes; ativa inverte (branca com
    texto escuro), igual ao operador ativo. Hover clareia."""

    _cache = {}

    def __init__(self, pai, texto, comando, largura):
        super().__init__(pai, width=largura, height=36, bg=BG,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.texto, self.comando, self.largura = texto, comando, largura
        self.ativo = False
        self.bind("<Button-1>", lambda e: self.comando())
        self.bind("<Enter>", lambda e: self._desenhar(True))
        self.bind("<Leave>", lambda e: self._desenhar())
        self._desenhar()

    def definir_ativo(self, ativo):
        self.ativo = bool(ativo)
        self._desenhar()

    def _desenhar(self, hover=False):
        from PIL import Image, ImageTk
        chave = (self.texto, self.largura, self.ativo, hover)
        foto = self._cache.get(chave)
        if foto is None:
            if self.ativo:
                topo, base, cor_txt = "#ffffff", "#ececef", "#1c1c1e"
            elif hover:
                topo, base, cor_txt = "#414146", "#323237", DISPLAY
            else:
                topo, base, cor_txt = "#36363b", "#29292e", DISPLAY
            im, d, E = _forma_vidro_calc(self.largura, 36, topo, base)
            if not _desenhar_simbolo_calc(
                    d, E, self.largura / 2, 18, self.texto, cor_txt,
                    escala=0.78):
                fonte = _fonte_calc(
                    "NotoSans-Medium.ttf",
                    (13 if len(self.texto) > 2 else 15) * E)
                d.text((self.largura * E / 2, 18 * E), self.texto,
                       font=fonte, fill=_rgb_calc(cor_txt) + (255,),
                       anchor="mm")
            foto = ImageTk.PhotoImage(
                im.resize((self.largura, 36), Image.LANCZOS))
            self._cache[chave] = foto
        self._foto = foto
        self.delete("all")
        self.create_image(self.largura / 2, 18, image=self._foto)


class Calculadora(tk.Tk):
    def __init__(self):
        super().__init__(className="liquid-calculadora")
        try: tema_tk(self)
        except Exception: pass
        self.title("Calculadora")
        # Seta no fundo/visor (sem cursor definido virava o X
        # do X11); clicavel continua com a maozinha propria.
        self.configure(bg=BG, cursor="arrow")
        self.geometry("332x600")
        try:
            from macbook import flutuar_arredondado
            flutuar_arredondado(self, raio=36, w=332, h=600)
        except Exception:
            pass
        # redimensionavel para o XFWM mostrar o botao verde do semaforo
        # (e pro historico caber ao lado quando aberto)
        self.resizable(True, True)
        self.minsize(332, 600); self.maxsize(1280, 820)
        self.historico = self._ler_historico()
        self.historico_aberto = False
        self.cientifica_aberta = False
        self.converter_aberto = False
        # Programador igual ao MacBook (botao Prog / Ctrl+4):
        # Hex/Dec/Oct/Bin, AND/OR/XOR/NOT, deslocamentos, bits
        # clicaveis e palavra de 8/16/32/64 bits.
        self.prog_aberto = False
        self.prog_base = 16
        self.prog_bits = 32
        self.prog_valor = 0
        self.prog_texto = None
        self.prog_acum = None
        self.prog_op = None
        self.prog_expr = ""
        self._cache_prog = {}
        self.conv_cat = 0
        self.conv_de = CONVERSOES[0][2]
        self.conv_para = CONVERSOES[0][3]
        self._conv_hover = None
        self._cache_conv = {}
        self.valor = "0"; self.acumulado = None; self.operador = None
        self.esperando = False; self.expressao = ""
        # Última conta fechada com "=", pra repetir ao apertar "="
        # de novo, igual à Calculadora do macOS (5 + 3 = = -> 11).
        self.ultima = None
        # Cientifica completa: expressao em pedacos (numero com
        # rotulo, operador, parenteses) pra ordem das operacoes
        # e parenteses funcionarem de verdade; memoria mc/m+/m-/mr,
        # 2nd, Deg/Rad e EE (notacao cientifica) igual ao MacBook.
        self.tokens = []
        self.rotulo_atual = None
        self.comprometido = False
        self.digitou = False
        self.apos_igual = False
        self.memoria = 0.0
        self.memoria_tem = False
        self.segundo = False
        self.graus = True
        self.ee = None
        self._exato = None
        self.largura_visor = 332
        self._visor_atual = ("0", "")
        corpo = tk.Frame(self, bg=BG); corpo.pack(fill="both", expand=True)
        principal = tk.Frame(corpo, bg=BG)
        principal.pack(side="left", fill="both", expand=True)
        self.esquerda = principal
        topo = tk.Frame(principal, bg=BG)
        topo.pack(fill="x", padx=(15, 15), pady=(16, 0))
        # Semáforo MacBook no topo da janela (fechar/minimizar/zoom),
        # igual ao das outras janelas do sistema.
        self._zoom = False
        if semaforo is not None:
            semaforo(topo, BG, ao_fechar=self.destroy,
                     ao_minimizar=self.iconify,
                     ao_maximizar=self.alternar_zoom).pack(side="left",
                                                           padx=(0, 8))
        self.botao_hist = BotaoTopoCalc(topo, "Histórico",
                                        self.alternar_historico, 72)
        self.botao_hist.pack(side="left")
        # Modo científico igual ao do MacBook (Cmd+2 lá, Ctrl+2
        # aqui): abre a grade científica inteira ao lado da básica.
        self.botao_cient = BotaoTopoCalc(topo, "\u221ax",
                                         self.alternar_cientifica, 32)
        self.botao_cient.pack(side="left", padx=(5, 0))
        # Converter igual ao MacBook (Ctrl+3 aqui): painel de
        # unidades ao lado, usando o valor que esta no visor.
        self.botao_conv = BotaoTopoCalc(topo, "Converter",
                                        self.alternar_converter, 72)
        self.botao_conv.pack(side="left", padx=(5, 0))
        self.botao_prog = BotaoTopoCalc(topo, "Prog",
                                        self.alternar_programador, 42)
        self.botao_prog.pack(side="left", padx=(5, 0))
        # Painel do Historico inteiro desenhado em imagem 4x
        # (antes Labels do Tk: texto serrilhado, fundo chapado,
        # selecao azul quadrada). Conta escolhida pelo teclado
        # (setas/Home/End acendem a linha, Enter reusa), clique
        # reusa, rodinha rola quando enche, Limpar acende no
        # hover; a dica fica presa no rodape do desenho.
        self.painel = tk.Frame(corpo, bg="#232326", width=240)
        self.painel.pack_propagate(False)
        self.hist_sel = None
        self._hist_hover = None
        self._hist_scroll = 0  # rolagem da lista, em pixels
        self._hist_busca = ""
        self._hist_buscando = False
        self._hist_copiado = None
        self._hist_sel_visto = None
        self._cache_hist = {}
        self.canvas_hist = tk.Canvas(self.painel, width=240, height=600,
                                     bg="#232326", highlightthickness=0,
                                     bd=0, cursor="hand2")
        self.canvas_hist.pack(fill="both", expand=True)
        self.canvas_hist.bind("<Button-1>", self._hist_clique)
        self.canvas_hist.bind("<Motion>", self._hist_mover)
        self.canvas_hist.bind("<Leave>", lambda e: self._hist_hover_def(None))
        self.canvas_hist.bind("<MouseWheel>", self._hist_rodinha)
        self.canvas_hist.bind("<Button-4>", self._hist_rodinha)
        self.canvas_hist.bind("<Button-5>", self._hist_rodinha)
        self.canvas_hist.bind("<Configure>",
                              lambda e: self.desenhar_historico())
        self.painel_conv = tk.Frame(corpo, bg="#232326", width=280)
        self.painel_conv.pack_propagate(False)
        self.canvas_conv = tk.Canvas(self.painel_conv, width=280,
                                     height=600, bg="#232326",
                                     highlightthickness=0, bd=0,
                                     cursor="hand2")
        self.canvas_conv.pack(fill="both", expand=True)
        self.canvas_conv.bind("<Button-1>", self._conv_clique)
        self.canvas_conv.bind("<Motion>", self._conv_mover)
        self.canvas_conv.bind("<Leave>",
                              lambda e: self._conv_hover_def(None))
        self.canvas_conv.bind(
            "<Configure>", lambda e: self.desenhar_converter())
        # Visor inteiro em imagem 4x, na largura toda da janela
        # (com a cientifica aberta ele alarga junto, igual ao
        # MacBook): expressao suave em cima e numero em fonte
        # leve antisserrilhado, alinhados a direita da grade; o
        # numero encolhe medido na fonte pra caber sem cortar.
        self._aviso = None
        self._cache_visor = {}
        self.canvas_visor = tk.Canvas(principal, width=332, height=140,
                                      bg=BG, highlightthickness=0, bd=0,
                                      cursor="arrow")
        self.canvas_visor.pack(fill="x", pady=(8, 4))
        self.canvas_visor.bind("<Configure>", self._visor_redimensionou)
        grades = tk.Frame(principal, bg=BG); grades.pack(fill="x")
        centro = tk.Frame(grades, bg=BG); centro.pack()
        self.botoes = {}
        self._cache_botoes = {}
        self._hover = set()
        # Grade científica completa, igual à do MacBook: 6 colunas
        # por 5 linhas, círculos um pouco menores que os básicos,
        # alinhada linha a linha com a grade básica.
        self.painel_cient = tk.Frame(centro, bg=BG)
        grade_cient = tk.Frame(self.painel_cient, bg=BG)
        grade_cient.pack(padx=4, pady=6)
        cientificos = [
            ["(", ")", "mc", "m+", "m\u2212", "mr"],
            ["2nd", "x\u00b2", "x\u00b3", "x\u02b8", "e\u02e3", "10\u02e3"],
            ["1/x", "\u00b2\u221ax", "\u00b3\u221ax", "\u02b8\u221ax",
             "ln", "log\u2081\u2080"],
            ["x!", "sin", "cos", "tan", "e", "EE"],
            ["Rad", "sinh", "cosh", "tanh", "\u03c0", "Rand"],
        ]
        for r, linha in enumerate(cientificos):
            for c, texto in enumerate(linha):
                canvas = tk.Canvas(grade_cient, width=58, height=62,
                                   bg=BG, highlightthickness=0,
                                   cursor="hand2")
                self.botoes[texto] = (canvas, "cient")
                self.desenhar_botao(texto)
                canvas.grid(row=r, column=c, padx=4, pady=5)
                canvas.bind("<Button-1>",
                            lambda e, t=texto: self.pressionar(t))
                canvas.bind("<Enter>", lambda e, t=texto: (
                    self._hover.add(t), self.desenhar_botao(t)))
                canvas.bind("<Leave>", lambda e, t=texto: (
                    self._hover.discard(t), self.desenhar_botao(t)))
        # Painel do Programador, na mesma altura da grade basica:
        # bases, leitura nas 4 bases, teclas A-F e de logica e
        # os 32 bits clicaveis, tudo desenhado em imagem 4x.
        self.painel_prog = tk.Frame(centro, bg=BG)
        linha_bases = tk.Frame(self.painel_prog, bg=BG)
        linha_bases.pack(padx=4, pady=(6, 2))
        self.botoes_base = {}
        for nome, base in (("Hex", 16), ("Dec", 10),
                           ("Oct", 8), ("Bin", 2)):
            botao = BotaoTopoCalc(
                linha_bases, nome,
                lambda b=base: self._prog_base(b), 92)
            botao.pack(side="left", padx=3)
            self.botoes_base[base] = botao
        self.canvas_prog = tk.Canvas(self.painel_prog, width=396,
                                     height=92, bg=BG,
                                     highlightthickness=0, bd=0,
                                     cursor="arrow")
        self.canvas_prog.pack(padx=4, pady=2)
        grade_prog = tk.Frame(self.painel_prog, bg=BG)
        grade_prog.pack(padx=4, pady=2)
        for r, linha in enumerate((["A", "B", "C", "D", "E", "F"],
                                   ["AND", "OR", "XOR", "NOT",
                                    "<<", ">>"])):
            for c, texto in enumerate(linha):
                canvas = tk.Canvas(grade_prog, width=58, height=62,
                                   bg=BG, highlightthickness=0,
                                   cursor="hand2")
                self.botoes[texto] = (canvas, "cient")
                self.desenhar_botao(texto)
                canvas.grid(row=r, column=c, padx=4, pady=4)
                canvas.bind("<Button-1>",
                            lambda e, t=texto: self.pressionar(t))
                canvas.bind("<Enter>", lambda e, t=texto: (
                    self._hover.add(t), self.desenhar_botao(t)))
                canvas.bind("<Leave>", lambda e, t=texto: (
                    self._hover.discard(t), self.desenhar_botao(t)))
        self.canvas_bits = tk.Canvas(self.painel_prog, width=396,
                                     height=82, bg=BG,
                                     highlightthickness=0, bd=0,
                                     cursor="hand2")
        self.canvas_bits.pack(padx=4, pady=(2, 6))
        self.canvas_bits.bind("<Button-1>", self._prog_bits_clique)
        grade = tk.Frame(centro, bg=BG)
        grade.pack(side="left", padx=(18, 18), pady=6)
        self.grade = grade
        botoes = [
            [("AC", "func"), ("\u00b1", "func"), ("%", "func"), ("\u00f7", "op")],
            [("7", "num"), ("8", "num"), ("9", "num"), ("\u00d7", "op")],
            [("4", "num"), ("5", "num"), ("6", "num"), ("\u2212", "op")],
            [("1", "num"), ("2", "num"), ("3", "num"), ("+", "op")],
            [("0", "zero"), (",", "num"), ("=", "op")],
        ]
        for r, linha in enumerate(botoes):
            c = 0
            for texto, tipo in linha:
                # Circulos de verdade (58 px), como no macOS; o zero e
                # uma pilula com a mesma altura dos circulos.
                largura = 134 if tipo == "zero" else 62
                canvas = tk.Canvas(grade, width=largura, height=62, bg=BG,
                                   highlightthickness=0, cursor="hand2")
                self.botoes[texto] = (canvas, tipo)
                self.desenhar_botao(texto)
                canvas.grid(row=r, column=c, columnspan=2 if tipo == "zero" else 1,
                            padx=5, pady=5)
                canvas.bind("<Button-1>",
                            lambda e, t=texto: self.pressionar(t))
                canvas.bind("<Enter>", lambda e, t=texto: (
                    self._hover.add(t), self.desenhar_botao(t)))
                canvas.bind("<Leave>", lambda e, t=texto: (
                    self._hover.discard(t), self.desenhar_botao(t)))
                c += 2 if tipo == "zero" else 1
        self.mostrar()
        # Tamanho/posicao pedidos por ultimo: o winfo atrasa um
        # instante apos o geometry, e trocar de painel direto
        # (cientifica -> programador) somava o delta duas vezes
        # e a janela esticava pra 1124 px.
        self._tam_atual = (332, 600)
        self._pos_atual = None
        self.bind("<Configure>", self._janela_configurou, add="+")
        self.bind("<Key>", self.teclado)
        # Botao direito em qualquer parte da janela abre o menu
        # (no Historico ele sabe em qual conta foi clicado).
        for _w in [self.canvas_visor, self.canvas_conv,
                   corpo, principal, topo, grades, centro, grade] + \
                [c for c, _t in self.botoes.values()]:
            _w.bind("<Button-3>", self._menu_botao_direito)
        self.canvas_hist.bind("<Button-3>",
                              self._menu_historico_direito)

    # O que o 2nd troca, igual ao MacBook: inversas de trig e
    # hiperbolicas, y^x, 2^x, log_y e log2.
    SEGUNDAS = {"e\u02e3": "y\u02e3", "10\u02e3": "2\u02e3",
                "ln": "log\u1d67", "log\u2081\u2080": "log\u2082",
                "sin": "sin\u207b\u00b9", "cos": "cos\u207b\u00b9",
                "tan": "tan\u207b\u00b9", "sinh": "sinh\u207b\u00b9",
                "cosh": "cosh\u207b\u00b9", "tanh": "tanh\u207b\u00b9"}

    def desenhar_botao(self, texto, pressionado=False):
        canvas, tipo = self.botoes[texto]
        largura = 134 if tipo == "zero" else 58 if tipo == "cient" else 62
        rotulo = texto
        if texto == "AC" and self.valor != "0":
            rotulo = "C"  # com entrada no visor, limpa so ela;
            # visor ja em 0, volta a ser AC e limpa a conta toda,
            # igual a Calculadora do MacBook (C, depois AC)
        elif tipo == "cient" and self.segundo and texto in self.SEGUNDAS:
            rotulo = self.SEGUNDAS[texto]
        elif texto == "Rad":
            # Igual ao MacBook: em graus o botao oferece Rad; em
            # radianos ele vira Deg e o selo Rad aparece no visor.
            rotulo = "Rad" if self.graus else "Deg"
        # Operador ativo inverte (fundo branco, simbolo laranja),
        # igual a Calculadora do macOS; o 2nd aceso tambem, e
        # mc/mr apagam quando a memoria esta vazia.
        ativo = (tipo == "op" and self.operador == texto
                 and self.esperando) or (
                     texto == "2nd" and self.segundo) or (
                     tipo == "cient" and self.operador == texto
                     and self.esperando and self.tokens
                     and self.tokens[-1] == ("op", texto)) or (
                     getattr(self, "prog_aberto", False)
                     and self.prog_op == texto
                     and self.prog_texto is None)
        apagado = (texto in ("mc", "mr") and not self.memoria_tem) or (
            getattr(self, "prog_aberto", False) and (
                (texto in "ABCDEF" and len(texto) == 1
                 and self.prog_base < 16)
                or (len(texto) == 1 and texto.isdigit()
                    and int(texto) >= self.prog_base)))
        estado = ("ativo" if ativo else "pressionado" if pressionado
                  else "apagado" if apagado
                  else "hover" if texto in self._hover else "normal")
        chave = (rotulo, tipo, estado)
        foto = self._cache_botoes.get(chave)
        if foto is None:
            from PIL import Image, ImageTk
            paletas = {
                # tipo: estado -> (topo, base, texto)
                "num": {"normal": ("#3d3d41", "#2d2d30", NUM_TXT),
                        "hover": ("#48484d", "#36363a", NUM_TXT),
                        "pressionado": ("#58585e", "#47474c", NUM_TXT),
                        "apagado": ("#2a2a2e", "#232327", "#5c5c60")},
                "zero": {"normal": ("#3d3d41", "#2d2d30", NUM_TXT),
                         "hover": ("#48484d", "#36363a", NUM_TXT),
                         "pressionado": ("#58585e", "#47474c", NUM_TXT)},
                "cient": {"normal": ("#2c2c30", "#232327", NUM_TXT),
                          "hover": ("#35353a", "#2a2a2f", NUM_TXT),
                          "pressionado": ("#414147", "#34343a", NUM_TXT),
                          "ativo": ("#ffffff", "#ececef", "#1c1c1e"),
                          "apagado": ("#26262a", "#202024", "#5c5c60")},
                "func": {"normal": ("#bababa", "#a1a1a1", FUNC_TXT),
                         "hover": ("#c8c8c8", "#afafaf", FUNC_TXT),
                         "pressionado": ("#dadada", "#c4c4c4", FUNC_TXT)},
                "op": {"normal": ("#ffaa26", "#fa9205", OP_TXT),
                       "hover": ("#ffb53d", "#ffa00f", OP_TXT),
                       "pressionado": ("#ffc266", "#ffb340", OP_TXT),
                       "ativo": ("#ffffff", "#ececef", OP)},
            }
            topo, base, cor_txt = paletas[tipo][estado]
            im, d, E = _forma_vidro_calc(largura, 62, topo, base)
            if tipo == "op":
                arquivo, tamanho = "NotoSans-Regular.ttf", 30
            elif tipo == "func":
                arquivo = "NotoSans-Medium.ttf"
                tamanho = 21 if len(rotulo) > 1 else 24
            elif tipo == "cient":
                arquivo = "NotoSans-Regular.ttf"
                tamanho = (24 if rotulo == "\u03c0" else
                           22 if rotulo in ("(", ")") else
                           20 if len(rotulo) <= 2 else
                           17 if len(rotulo) == 3 else
                           15 if len(rotulo) == 4 else 13)
            else:
                arquivo, tamanho = "NotoSans-Regular.ttf", 27
            cx = 31 if tipo == "zero" else largura / 2
            if tipo == "cient" and "\u221a" in rotulo:
                # Raiz desenhada a mao (a Noto nao tem o glifo):
                # indice pequenininho, raiz e o x, igual ao MacBook.
                cor_rgba = _rgb_calc(cor_txt) + (255,)
                fonte = _fonte_calc(arquivo, 16 * E)
                d.text(((cx - 15) * E, 24 * E), rotulo[0], font=fonte,
                       fill=cor_rgba, anchor="mm")
                pontos = [(cx - 9, 31), (cx - 6, 31), (cx - 3, 37),
                          (cx + 2, 24), (cx + 6, 24)]
                d.line([(x * E, y * E) for x, y in pontos],
                       fill=cor_rgba, width=max(2, round(2.2 * E)),
                       joint="curve")
                for x, y in (pontos[0], pontos[-1]):
                    r = 1.1 * E
                    d.ellipse((x * E - r, y * E - r, x * E + r,
                               y * E + r), fill=cor_rgba)
                fonte = _fonte_calc(arquivo, 17 * E)
                d.text(((cx + 12) * E, 32 * E), "x", font=fonte,
                       fill=cor_rgba, anchor="mm")
            elif not _desenhar_simbolo_calc(d, E, cx, 31, rotulo,
                                            cor_txt):
                fonte = _fonte_calc(
                    _arquivo_fonte_calc(rotulo, arquivo),
                    tamanho * E)
                d.text((cx * E, 31 * E), rotulo, font=fonte,
                       fill=_rgb_calc(cor_txt) + (255,), anchor="mm")
            foto = ImageTk.PhotoImage(
                im.resize((largura, 62), Image.LANCZOS))
            self._cache_botoes[chave] = foto
        canvas.delete("all")
        canvas.create_image(largura / 2, 31, image=foto)
        canvas._foto = foto

    def pressionar(self, texto):
        self.desenhar_botao(texto, pressionado=True)
        rotulo = texto
        if texto == "AC" and self.valor != "0":
            rotulo = "C"
        self.tecla(rotulo)
        self.after(120, lambda: self.desenhar_botao(texto))

    # Painel lateral (cientifica/programador) com as margens da
    # grade basica: circulo a 27 da esquerda, 25 da direita e
    # vao de 18 entre as grades (antes 14/27 e vao de 35, a
    # janela parecia torta). A janela cresce 396, nao 404.
    _DELTA_LADO = 396

    def _janela_configurou(self, evento):
        if evento.widget is self and evento.width > 50:
            self._tam_atual = (evento.width, evento.height)
            if evento.x > 0 and evento.y > 0:
                self._pos_atual = (evento.x, evento.y)

    def _mudar_tamanho(self, largura, altura):
        """Redimensiona mantendo o centro da janela no lugar
        (antes ela crescia so pra direita e descentrava da
        tela a cada modo), preso as bordas da tela."""
        larg0, alt0 = self._tam_atual
        x0, y0 = self._pos_atual or (self.winfo_x(), self.winfo_y())
        x = x0 + (larg0 - largura) // 2
        y = y0 + (alt0 - altura) // 2
        x = max(16, min(x, self.winfo_screenwidth() - largura - 16))
        y = max(96, min(y, self.winfo_screenheight() - altura - 20))
        self._tam_atual = (largura, altura)
        self._pos_atual = (x, y)
        self.geometry(f"{largura}x{altura}+{x}+{y}")

    def _ajustar_grade_lado(self):
        """Respiro da grade basica com/sem painel lateral."""
        lado = self.cientifica_aberta or self.prog_aberto
        self.grade.pack_configure(padx=(5, 18) if lado else (18, 18))

    def alternar_cientifica(self, abrir=None):
        """Botão raiz / Ctrl+2: abre a grade científica inteira ao
        lado da básica (Ctrl+1 fecha, igual ao Cmd+1 do MacBook)."""
        abrir = not self.cientifica_aberta if abrir is None else abrir
        if abrir == self.cientifica_aberta:
            return
        if abrir and getattr(self, "prog_aberto", False):
            self.alternar_programador(False)
        self.cientifica_aberta = abrir
        self.botao_cient.definir_ativo(abrir)
        if abrir:
            self.painel_cient.pack(side="left", before=self.grade,
                                   padx=(13, 0))
            self._ajustar_grade_lado()
            self._mudar_tamanho(self._tam_atual[0] + self._DELTA_LADO,
                                self._tam_atual[1])
        else:
            self.painel_cient.pack_forget()
            self._ajustar_grade_lado()
            self._mudar_tamanho(
                max(332, self._tam_atual[0] - self._DELTA_LADO),
                self._tam_atual[1])

    # ---- Programador (Hex/Dec/Oct/Bin, logica e bits) ----
    _PROG_NOMES = {16: "Hex", 10: "Dec", 8: "Oct", 2: "Bin"}

    def alternar_programador(self, abrir=None):
        """Botão Prog / Ctrl+4: abre o programador ao lado da
        grade básica, com o valor do visor já convertido."""
        abrir = not self.prog_aberto if abrir is None else abrir
        if abrir == self.prog_aberto:
            return
        if abrir and self.cientifica_aberta:
            self.alternar_cientifica(False)
        self.prog_aberto = abrir
        self.botao_prog.definir_ativo(abrir)
        if abrir:
            try:
                self.prog_valor = int(self.numero()) & self._prog_mascara()
            except (ValueError, OverflowError):
                self.prog_valor = 0
            self.prog_texto = None
            self.prog_acum = None; self.prog_op = None
            self.prog_expr = ""
            self.tokens = []; self.rotulo_atual = None
            self.painel_prog.pack(side="left", before=self.grade,
                                  padx=(13, 0))
            self._ajustar_grade_lado()
            self._mudar_tamanho(self._tam_atual[0] + self._DELTA_LADO,
                                self._tam_atual[1])
        else:
            self.painel_prog.pack_forget()
            self._ajustar_grade_lado()
            self._mudar_tamanho(
                max(332, self._tam_atual[0] - self._DELTA_LADO),
                self._tam_atual[1])
        self._prog_sincronizar()
        self.mostrar()

    def _prog_mascara(self):
        return (1 << self.prog_bits) - 1

    def _prog_fmt(self, valor, base=None):
        base = base or self.prog_base
        if base == 10:
            return self.agrupar(str(valor))
        texto = {16: format(valor, "X"), 8: format(valor, "o"),
                 2: format(valor, "b")}[base]
        grupo = 3 if base == 8 else 4
        partes = []
        while len(texto) > grupo:
            partes.append(texto[-grupo:]); texto = texto[:-grupo]
        partes.append(texto)
        return " ".join(reversed(partes))

    def _prog_texto_atual(self):
        if self.prog_texto is not None:
            texto = self.prog_texto
            if self.prog_base != 10:
                grupo = 3 if self.prog_base == 8 else 4
                partes = []
                while len(texto) > grupo:
                    partes.append(texto[-grupo:]); texto = texto[:-grupo]
                partes.append(texto)
                return " ".join(reversed(partes))
            return self.agrupar(texto)
        return self._prog_fmt(self.prog_valor)

    def _prog_sincronizar(self):
        self.valor = str(self.prog_valor)
        self._exato = float(self.prog_valor)
        self.expressao = self.prog_expr
        self.esperando = self.prog_texto is None
        for base, botao in getattr(self, "botoes_base", {}).items():
            botao.definir_ativo(base == self.prog_base)

    def _prog_base(self, base):
        self.prog_base = base
        self.prog_texto = None
        self._prog_sincronizar(); self.mostrar()

    def _prog_calcular(self, a, b, op):
        mascara = self._prog_mascara()
        if op == "AND": return a & b
        if op == "OR": return a | b
        if op == "XOR": return a ^ b
        if op == "<<": return (a << min(b, self.prog_bits)) & mascara
        if op == ">>": return a >> min(b, self.prog_bits)
        if op == "+": return (a + b) & mascara
        if op == "\u2212": return (a - b) & mascara
        if op == "\u00d7": return (a * b) & mascara
        if op == "\u00f7": return a // b if b else None
        if op == "%": return a % b if b else None
        return b

    def _tecla_prog(self, t):
        mascara = self._prog_mascara()
        nome = self._PROG_NOMES[self.prog_base]
        if len(t) == 1 and t in "0123456789ABCDEF":
            digito = int(t, 16)
            if digito >= self.prog_base:
                self._aviso = f"Em {nome} não entra o {t}"
                self.mostrar(); return
            if self.prog_texto is None:
                if self.prog_op is None:
                    self.prog_expr = ""
                self.prog_texto = t
            elif self.prog_texto == "0":
                self.prog_texto = t
            else:
                self.prog_texto += t
            valor = int(self.prog_texto, self.prog_base)
            if valor > mascara:
                self.prog_texto = self.prog_texto[:-1] or "0"
                self._aviso = f"Passou de {self.prog_bits} bits"
            else:
                self.prog_valor = valor
        elif t in ("AND", "OR", "XOR", "<<", ">>", "+",
                   "\u2212", "\u00d7", "\u00f7", "%"):
            if (self.prog_acum is not None and self.prog_op
                    and self.prog_texto is not None):
                resultado = self._prog_calcular(
                    self.prog_acum, self.prog_valor, self.prog_op)
                if resultado is None:
                    self._aviso = "Não dá pra dividir por zero"
                    self.mostrar(); return
                self.prog_valor = resultado
            self.prog_acum = self.prog_valor
            self.prog_op = t
            self.prog_texto = None
            self.prog_expr = f"{self._prog_fmt(self.prog_acum)} {t}"
        elif t == "NOT":
            antes = self.prog_valor
            self.prog_valor = (~antes) & mascara
            self.prog_texto = None
            self.prog_expr = f"NOT {self._prog_fmt(antes)} ="
        elif t == "=":
            if self.prog_acum is not None and self.prog_op:
                resultado = self._prog_calcular(
                    self.prog_acum, self.prog_valor, self.prog_op)
                if resultado is None:
                    self._aviso = "Não dá pra dividir por zero"
                    self.mostrar(); return
                expr = (f"{self._prog_fmt(self.prog_acum)} "
                        f"{self.prog_op} "
                        f"{self._prog_fmt(self.prog_valor)} =")
                self.prog_valor = resultado
                self.prog_expr = expr
                self.registrar(expr + f" ({nome})",
                               self._prog_fmt(resultado))
                self.prog_acum = None; self.prog_op = None
            self.prog_texto = None
        elif t == "\u00b1":
            antes = self.prog_valor
            self.prog_valor = (-antes) & mascara
            self.prog_texto = None
            self.prog_expr = f"\u2212{self._prog_fmt(antes)} ="
        elif t == "C":
            self.prog_valor = 0; self.prog_texto = None
        elif t == "AC":
            self.prog_valor = 0; self.prog_texto = None
            self.prog_acum = None; self.prog_op = None
            self.prog_expr = ""
        elif t == ",":
            self._aviso = "Programador só trabalha com inteiros"
            self.mostrar(); return
        else:
            return
        self._prog_sincronizar(); self.mostrar()

    def _prog_bits_clique(self, evento):
        # Cabecalho: tamanho da palavra (8/16/32/64) a direita.
        if evento.y < 20:
            for i, bits in enumerate((8, 16, 32, 64)):
                if 396 - 128 + i * 32 <= evento.x < 396 - 96 + i * 32:
                    self.prog_bits = bits
                    self.prog_valor &= self._prog_mascara()
                    self.prog_texto = None
                    self._prog_sincronizar(); self.mostrar()
                    return
            return
        linha = 0 if evento.y < 44 else 1
        coluna = int((evento.x - 6) // 24)
        if not 0 <= coluna < 16:
            return
        bit = 31 - linha * 16 - coluna
        if bit >= self.prog_bits:
            self._aviso = f"Bit {bit} fora dos {self.prog_bits} bits"
            self.mostrar(); return
        self.prog_valor ^= (1 << bit)
        self.prog_texto = None
        ligado = bool(self.prog_valor >> bit & 1)
        self.prog_expr = f"Bit {bit} {'ligado' if ligado else 'desligado'}"
        self._prog_sincronizar(); self.mostrar()

    def desenhar_programador(self):
        """Leitura nas 4 bases + bits, em imagem 4x suave."""
        from PIL import Image, ImageDraw, ImageTk
        chave = (self.prog_valor, self.prog_base, self.prog_bits)
        fotos = self._cache_prog.get(chave)
        if fotos is None:
            E = 4
            # Leitura: cartao com as 4 bases, a escolhida acesa.
            im = Image.new("RGBA", (396 * E, 92 * E),
                           _rgb_calc(BG) + (255,))
            d = ImageDraw.Draw(im, "RGBA")
            d.rounded_rectangle((2 * E, 2 * E, 394 * E, 90 * E),
                                radius=16 * E, fill=(38, 38, 42, 255),
                                outline=(255, 255, 255, 26), width=E)
            for i, base in enumerate((16, 10, 8, 2)):
                y = 13 + i * 21
                if base == self.prog_base:
                    d.rounded_rectangle(
                        (8 * E, (y - 9) * E, 388 * E, (y + 9) * E),
                        radius=9 * E, fill=(255, 255, 255, 18))
                cor = OP if base == self.prog_base else SUB
                fonte = _fonte_calc("NotoSans-Medium.ttf", 12 * E)
                d.text((20 * E, y * E), self._PROG_NOMES[base].upper(),
                       font=fonte, fill=_rgb_calc(cor) + (255,),
                       anchor="lm")
                valor = self._prog_fmt(self.prog_valor, base)
                tamanho = 15
                while tamanho > 9:
                    fonte = _fonte_calc("DejaVuSansMono.ttf",
                                        tamanho * E)
                    if d.textlength(valor, font=fonte) <= 300 * E:
                        break
                    tamanho -= 1
                d.text((380 * E, y * E), valor, font=fonte,
                       fill=(255, 255, 255, 255), anchor="rm")
            leitura = ImageTk.PhotoImage(
                im.resize((396, 92), Image.LANCZOS))
            # Bits: 32 pilulas clicaveis + tamanho da palavra.
            im = Image.new("RGBA", (396 * E, 82 * E),
                           _rgb_calc(BG) + (255,))
            d = ImageDraw.Draw(im, "RGBA")
            d.rounded_rectangle((2 * E, 2 * E, 394 * E, 80 * E),
                                radius=16 * E, fill=(38, 38, 42, 255),
                                outline=(255, 255, 255, 26), width=E)
            fonte = _fonte_calc("NotoSans-Medium.ttf", 11 * E)
            d.text((16 * E, 11 * E), "Bits · clique pra ligar",
                   font=fonte, fill=_rgb_calc(SUB) + (255,),
                   anchor="lm")
            for i, bits in enumerate((8, 16, 32, 64)):
                x = 396 - 128 + i * 32
                if bits == self.prog_bits:
                    d.rounded_rectangle(
                        ((x + 2) * E, 3 * E, (x + 30) * E, 19 * E),
                        radius=8 * E, fill=_rgb_calc(OP) + (255,))
                    cor = (255, 255, 255, 255)
                else:
                    cor = _rgb_calc(SUB) + (255,)
                d.text(((x + 16) * E, 11 * E), str(bits), font=fonte,
                       fill=cor, anchor="mm")
            fonte_bit = _fonte_calc("DejaVuSansMono.ttf", 12 * E)
            fonte_num = _fonte_calc("NotoSans-Regular.ttf", 8 * E)
            for linha in range(2):
                for coluna in range(16):
                    bit = 31 - linha * 16 - coluna
                    x = 6 + coluna * 24
                    # Fileiras mais altas: o numero do bit (y+24)
                    # cabia cortado na borda de baixo do cartao.
                    y = 20 + linha * 28
                    ligado = bool(self.prog_valor >> bit & 1)
                    fora = bit >= self.prog_bits
                    if ligado:
                        fundo = _rgb_calc(OP) + (255,)
                        cor = (255, 255, 255, 255)
                    elif fora:
                        fundo = (32, 32, 36, 255)
                        cor = (92, 92, 96, 255)
                    else:
                        fundo = (52, 52, 57, 255)
                        cor = (220, 220, 225, 255)
                    d.rounded_rectangle(
                        ((x + 2) * E, y * E, (x + 22) * E,
                         (y + 20) * E), radius=7 * E, fill=fundo)
                    d.text(((x + 12) * E, (y + 10) * E),
                           "1" if ligado else "0", font=fonte_bit,
                           fill=cor, anchor="mm")
                    if bit % 8 == 0 or bit in (31, 15):
                        d.text(((x + 12) * E, (y + 24) * E),
                               str(bit), font=fonte_num,
                               fill=_rgb_calc(SUB) + (255,),
                               anchor="mm")
            bits_foto = ImageTk.PhotoImage(
                im.resize((396, 82), Image.LANCZOS))
            fotos = (leitura, bits_foto)
            self._cache_prog = {chave: fotos}
        self.canvas_prog.delete("all")
        self.canvas_prog.create_image(198, 46, image=fotos[0])
        self.canvas_prog._foto = fotos[0]
        self.canvas_bits.delete("all")
        self.canvas_bits.create_image(198, 41, image=fotos[1])
        self.canvas_bits._foto = fotos[1]

    def alternar_zoom(self):
        """Botão verde do semáforo: alterna tamanho normal/ampliado."""
        self._zoom = not self._zoom
        largura = 332 + (240 if self.historico_aberto else 0) \
            + (self._DELTA_LADO if self.cientifica_aberta else 0) \
            + (280 if self.converter_aberto else 0) \
            + (self._DELTA_LADO
               if getattr(self, "prog_aberto", False) else 0)
        if self._zoom:
            self._mudar_tamanho(largura + 120, 700)
        else:
            self._mudar_tamanho(largura, 600)

    def _ler_historico(self):
        try:
            with open(HISTORICO, encoding="utf-8") as f:
                dados = json.load(f)
            return dados if isinstance(dados, list) else []
        except Exception:
            return []

    def _salvar_historico(self):
        try:
            os.makedirs(os.path.dirname(HISTORICO), exist_ok=True)
            with open(HISTORICO, "w", encoding="utf-8") as f:
                json.dump(self.historico[:50], f, ensure_ascii=False)
        except Exception:
            pass

    # Geometria do painel Converter (desenho e clique iguais).
    _CONV_CAT_Y = 52
    _CONV_DE_Y = 248
    _CONV_PARA_Y = 354
    _CONV_USAR_Y = 446

    def alternar_converter(self):
        self.converter_aberto = not self.converter_aberto
        self.botao_conv.definir_ativo(self.converter_aberto)
        if self.converter_aberto:
            if not COTACAO["tentou"] and not COTACAO["buscando"]:
                carregar_cotacao_salva()
                buscar_cotacao(lambda: None)
                self.after(300, self._esperar_cotacao)
            self.painel_conv.pack(side="left", fill="y")
            self._mudar_tamanho(self._tam_atual[0] + 280,
                                self._tam_atual[1])
            # Desenha ja no tamanho final, um instante depois de
            # abrir (na abertura o canvas ainda esta 1x1; forcar
            # com update_idletasks quebrava a repintura dos cantos
            # arredondados atras da janela).
            self.after(450, self.desenhar_converter)
        else:
            self.painel_conv.pack_forget()
            self._mudar_tamanho(max(332, self._tam_atual[0] - 280),
                                self._tam_atual[1])

    def _esperar_cotacao(self):
        if COTACAO["buscando"]:
            self.after(300, self._esperar_cotacao)
            return
        self._cache_conv.clear()
        self.desenhar_converter()

    def _conv_zona(self, x, y):
        if 18 <= x <= 262:
            pilula = (getattr(self, "_conv_largura", 280) - 44) // 2
            for i in range(len(CONVERSOES)):
                cx = 18 + (i % 2) * (pilula + 8)
                cy = self._CONV_CAT_Y + (i // 2) * 38
                if cx <= x <= cx + pilula and cy <= y <= cy + 30:
                    return ("cat", i)
            if self._CONV_DE_Y <= y <= self._CONV_DE_Y + 78:
                return ("de",)
            if self._CONV_PARA_Y <= y <= self._CONV_PARA_Y + 78:
                return ("para",)
            if self._CONV_USAR_Y <= y <= self._CONV_USAR_Y + 38:
                return ("usar",)
        if (x - 140) ** 2 + (y - 340) ** 2 <= 19 ** 2:
            return ("trocar",)
        return None

    def _conv_hover_def(self, valor):
        if valor != self._conv_hover:
            self._conv_hover = valor
            self.desenhar_converter()

    def _conv_mover(self, e):
        self._conv_hover_def(self._conv_zona(e.x, e.y))

    def _conv_resultado(self):
        return converter_valor(self.conv_cat, self.conv_de,
                               self.conv_para, self.numero())

    def _fmt_conv(self, valor):
        if CONVERSOES[self.conv_cat][0] == "Moeda":
            casas = 2 if valor == 0 or abs(valor) >= 0.01 else 4
            return self.agrupar("%.*f" % (casas, valor))
        if valor == int(valor) and abs(valor) < 1e12:
            texto = str(int(valor))
        elif abs(valor) >= 0.001 or valor == 0:
            texto = "%.6g" % valor
        else:
            texto = "%.4g" % valor
        return self.agrupar(texto)

    def _conv_clique(self, e):
        zona = self._conv_zona(e.x, e.y)
        if zona is None:
            return
        unidades = CONVERSOES[self.conv_cat][1]
        if zona[0] == "cat":
            self.conv_cat = zona[1]
            self.conv_de = CONVERSOES[zona[1]][2]
            self.conv_para = CONVERSOES[zona[1]][3]
        elif zona[0] in ("de", "para"):
            atual = self.conv_de if zona[0] == "de" else self.conv_para
            outra = self.conv_para if zona[0] == "de" else self.conv_de
            novo = (atual + 1) % len(unidades)
            if novo == outra:
                novo = (novo + 1) % len(unidades)
            if zona[0] == "de":
                self.conv_de = novo
            else:
                self.conv_para = novo
        elif zona[0] == "trocar":
            self.conv_de, self.conv_para = self.conv_para, self.conv_de
        elif zona[0] == "usar":
            resultado = self._conv_resultado()
            de = unidades[self.conv_de][1]
            para = unidades[self.conv_para][1]
            expressao = (f"{self._fmt_conv(self.numero())} {de} = "
                         f"{self._fmt_conv(resultado)} {para}")
            if CONVERSOES[self.conv_cat][0] == "Moeda":
                resultado = round(resultado, 2)
            self.valor = self.formatar(resultado)
            self._exato = resultado
            self.acumulado = None; self.operador = None
            self.ultima = None; self.tokens = []
            self.rotulo_atual = None; self.comprometido = False
            self.digitou = False; self.apos_igual = True
            self.ee = None; self.expressao = expressao
            self.esperando = True
            self.registrar(expressao, self.valor)
            self.mostrar()
            return
        self.desenhar_converter()

    def desenhar_converter(self):
        if not hasattr(self, "canvas_conv") or not self.converter_aberto:
            return
        largura = self.canvas_conv.winfo_width()
        largura = largura if largura > 200 else 280
        self._conv_largura = largura
        altura = max(self.canvas_conv.winfo_height(), 200)
        unidades = CONVERSOES[self.conv_cat][1]
        valor = self.numero()
        resultado = self._conv_resultado()
        chave = (largura, altura, self.conv_cat, self.conv_de,
                 self.conv_para, valor, self._conv_hover,
                 COTACAO["data"], COTACAO["buscando"],
                 tuple(u[2] for u in unidades))
        foto = self._cache_conv.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
            E = 4
            im = Image.new("RGBA", (largura * E, altura * E),
                           (35, 35, 38, 255))
            faixa = Image.new("RGBA", (1, altura * E))
            faixa.putdata([
                (round(39 - 6 * y / max(1, altura * E - 1)),
                 round(39 - 6 * y / max(1, altura * E - 1)),
                 round(43 - 6 * y / max(1, altura * E - 1)), 255)
                for y in range(altura * E)])
            im.paste(faixa.resize((largura * E, altura * E)), (0, 0))
            d = ImageDraw.Draw(im, "RGBA")
            d.line([(0, 0), (0, altura * E)], fill=(255, 255, 255, 26),
                   width=E)
            d.line([(E, 0), (E, altura * E)], fill=(0, 0, 0, 70),
                   width=E)

            def texto(x, y, txt, arquivo, tamanho, cor, ancora="la"):
                fonte = _fonte_calc(_arquivo_fonte_calc(txt, arquivo),
                                    tamanho * E)
                d.text((x * E, y * E), txt, font=fonte,
                       fill=_rgb_calc(cor) + (255,), anchor=ancora)
                return fonte

            def larg_txt(txt, arquivo, tamanho):
                fonte = _fonte_calc(_arquivo_fonte_calc(txt, arquivo),
                                    tamanho * E)
                caixa = d.textbbox((0, 0), txt, font=fonte)
                return (caixa[2] - caixa[0]) / E

            def cartao(x0, y0, x1, y1, raio, topo, base, borda=36):
                margem = 8
                sombra = Image.new(
                    "RGBA", ((x1 - x0 + 2 * margem) * E,
                             (y1 - y0 + 2 * margem) * E), (0, 0, 0, 0))
                ImageDraw.Draw(sombra).rounded_rectangle(
                    (margem * E, (margem + 2) * E,
                     (margem + x1 - x0) * E,
                     (margem + 2 + y1 - y0) * E),
                    radius=raio * E, fill=(0, 0, 0, 90))
                im.alpha_composite(
                    sombra.filter(ImageFilter.GaussianBlur(1.4 * E)),
                    ((x0 - margem) * E, (y0 - margem) * E))
                # Mascara e gradiente so no recorte do cartao:
                # na imagem inteira cada redesenho levava 2,5s
                # e o hover do Converter travava o painel.
                larg_c, alt_c = (x1 - x0) * E, (y1 - y0) * E
                mascara = Image.new("L", (larg_c, alt_c), 0)
                ImageDraw.Draw(mascara).rounded_rectangle(
                    (0, 0, larg_c - 1, alt_c - 1),
                    radius=raio * E, fill=255)
                ct, cb = _rgb_calc(topo), _rgb_calc(base)
                faixa = Image.new("RGBA", (1, alt_c))
                faixa.putdata([
                    (round(ct[0] + (cb[0] - ct[0]) * yy
                           / max(1, alt_c - 1)),
                     round(ct[1] + (cb[1] - ct[1]) * yy
                           / max(1, alt_c - 1)),
                     round(ct[2] + (cb[2] - ct[2]) * yy
                           / max(1, alt_c - 1)), 255)
                    for yy in range(alt_c)])
                im.paste(faixa.resize((larg_c, alt_c)),
                         (x0 * E, y0 * E), mascara)
                dd = ImageDraw.Draw(im, "RGBA")
                dd.rounded_rectangle((x0 * E, y0 * E, x1 * E, y1 * E),
                                     radius=raio * E,
                                     outline=(255, 255, 255, borda),
                                     width=E)
                dd.line([((x0 + raio) * E, (y0 + 1) * E),
                         ((x1 - raio) * E, (y0 + 1) * E)],
                        fill=(255, 255, 255, 52), width=E)
                return dd

            texto(18, 27, "Converter", "NotoSans-SemiBold.ttf", 17,
                  DISPLAY, "lm")
            texto(largura - 18, 27, "valor do visor",
                  "NotoSans-Regular.ttf", 11, SUB, "rm")
            # Categorias em pilulas (escolhida laranja, igual ao
            # operador; hover clareia).
            pilula = (largura - 44) // 2
            for i, (nome, _u, _a, _b) in enumerate(CONVERSOES):
                cx = 18 + (i % 2) * (pilula + 8)
                cy = self._CONV_CAT_Y + (i // 2) * 38
                if i == self.conv_cat:
                    topo, base, cor = "#ffa51f", "#f58d00", "#ffffff"
                elif self._conv_hover == ("cat", i):
                    topo, base, cor = "#414146", "#323237", DISPLAY
                else:
                    topo, base, cor = "#36363b", "#29292e", "#d8d8de"
                d = cartao(cx, cy, cx + pilula, cy + 30, 15, topo, base)
                texto(cx + pilula / 2, cy + 15, nome,
                      "NotoSans-Medium.ttf",
                      13, cor, "mm")
            # Cartoes De / Para: valor grande, unidade com setinha
            # desenhada (clique troca a unidade).
            for rotulo, indice, numero, y0, zona in (
                    ("DE", self.conv_de, valor, self._CONV_DE_Y,
                     ("de",)),
                    ("PARA", self.conv_para, resultado,
                     self._CONV_PARA_Y, ("para",))):
                hover = self._conv_hover == zona
                d = cartao(18, y0, largura - 18, y0 + 78, 20,
                           "#3a3a40" if hover else "#333338",
                           "#2b2b30" if hover else "#26262b")
                texto(34, y0 + 19, rotulo, "NotoSans-SemiBold.ttf",
                      11, OP, "lm")
                nome, simbolo, _f = unidades[indice]
                rotulo_unidade = f"{nome} ({simbolo})"
                texto(largura - 52, y0 + 19, rotulo_unidade,
                      "NotoSans-Medium.ttf", 12, "#c9c9cf", "rm")
                sx, sy = largura - 40, y0 + 19
                d.line([(sx - 4) * E, (sy - 2) * E, sx * E,
                        (sy + 3) * E, (sx + 4) * E, (sy - 2) * E],
                       fill=(201, 201, 207, 255), width=2 * E,
                       joint="curve")
                valor_txt = self._fmt_conv(numero)
                tamanho = 34
                while (tamanho > 18 and larg_txt(
                        valor_txt, "NotoSans-Light.ttf", tamanho)
                        > largura - 64):
                    tamanho -= 2
                texto(largura - 34, y0 + 54, valor_txt,
                      "NotoSans-Light.ttf", tamanho, DISPLAY, "rm")
            # Botao de inverter entre os cartoes (setas desenhadas).
            hover = self._conv_hover == ("trocar",)
            d = cartao(largura // 2 - 19, 321, largura // 2 + 19, 359, 19,
                       "#4a4a51" if hover else "#3d3d43",
                       "#38383f" if hover else "#2e2e34", borda=52)
            for dx, sentido in ((-5, 1), (5, -1)):
                cx = largura // 2 + dx
                pontos = [(cx, 340 - 7 * sentido),
                          (cx, 340 + 7 * sentido)]
                d.line([(px * E, py * E) for px, py in pontos],
                       fill=(255, 255, 255, 255), width=2 * E,
                       joint="curve")
                ponta = [(cx - 4, 340 + 3 * sentido),
                         (cx, 340 + 8 * sentido),
                         (cx + 4, 340 + 3 * sentido)]
                d.line([(px * E, py * E) for px, py in ponta],
                       fill=(255, 255, 255, 255), width=2 * E,
                       joint="curve")
            # Usar resultado: volta pro visor e entra no Historico.
            hover = self._conv_hover == ("usar",)
            d = cartao(18, self._CONV_USAR_Y, largura - 18,
                       self._CONV_USAR_Y + 38, 19,
                       "#ffa51f" if hover else "#ff9f0a",
                       "#f58d00" if hover else "#ee8a00")
            texto(largura / 2, self._CONV_USAR_Y + 19,
                  "Usar resultado", "NotoSans-SemiBold.ttf", 14,
                  "#ffffff", "mm")
            # Outras equivalencias da mesma categoria. Em Moeda,
            # a taxa do par e a data da cotacao vao no cabecalho:
            # cotacao velha nunca passa por de hoje.
            if CONVERSOES[self.conv_cat][0] == "Moeda":
                taxa = converter_valor(self.conv_cat, self.conv_de,
                                       self.conv_para, 1.0)
                texto(18, 500,
                      f"1 {unidades[self.conv_de][1]} = "
                      f"{self._fmt_conv(taxa)} "
                      f"{unidades[self.conv_para][1]}",
                      "NotoSans-SemiBold.ttf", 12, SUB, "lm")
                if COTACAO["buscando"]:
                    aviso = "buscando cotação…"
                elif COTACAO["data"]:
                    aviso = f"cotação de {COTACAO['data']}"
                else:
                    aviso = "sem internet · cotação reserva"
                texto(largura - 18, 500, aviso,
                      "NotoSans-Regular.ttf", 11, "#6e6e73", "rm")
            else:
                texto(18, 500, "Também equivale a",
                      "NotoSans-SemiBold.ttf", 12, SUB, "lm")
            outras = [i for i in range(len(unidades))
                      if i not in (self.conv_de, self.conv_para)][:3]
            for pos, i in enumerate(outras):
                y = 522 + pos * 21
                nome, simbolo, _f = unidades[i]
                texto(18, y, nome, "NotoSans-Regular.ttf", 12,
                      "#98989f", "lm")
                convertido = converter_valor(self.conv_cat,
                                             self.conv_de, i, valor)
                texto(largura - 18, y,
                      f"{self._fmt_conv(convertido)} {simbolo}",
                      "NotoSans-Medium.ttf", 12, "#d8d8de", "rm")
            foto = ImageTk.PhotoImage(
                im.resize((largura, altura), Image.LANCZOS))
            if len(self._cache_conv) > 24:
                self._cache_conv.clear()
            self._cache_conv[chave] = foto
        self._foto_conv = foto
        self.canvas_conv.delete("all")
        self.canvas_conv.create_image(0, 0, image=foto, anchor="nw")

    def alternar_historico(self):
        self.historico_aberto = not self.historico_aberto
        self.botao_hist.definir_ativo(self.historico_aberto)
        if self.historico_aberto:
            self.painel.pack(side="left", fill="y")
            self._mudar_tamanho(self._tam_atual[0] + 240,
                                self._tam_atual[1])
            self.desenhar_historico()
        else:
            self._hist_buscando = False
            self.painel.pack_forget()
            self._mudar_tamanho(max(332, self._tam_atual[0] - 240),
                                self._tam_atual[1])

    # Geometria do painel do Historico (desenho e clique iguais):
    # cabecalho, pilula de busca, lista agrupada por dia, rodape.
    _HIST_CAB = 58
    _HIST_BUSCA = 46
    _HIST_LINHA = 64
    _HIST_GRUPO = 30
    _HIST_RODAPE = 38

    def _hist_filtrados(self):
        """Indices das contas que casam com a busca (expressao
        ou resultado, sem acento/maiuscula)."""
        termo = _normalizar_calc(self._hist_busca.strip())
        if not termo:
            return list(range(len(self.historico)))
        return [i for i, item in enumerate(self.historico)
                if termo in _normalizar_calc(
                    item.get("expressao", "") + " "
                    + item.get("resultado", ""))]

    def _hist_layout(self):
        """Itens da lista com y/altura relativos ao topo dela:
        ("grupo", y, altura, rotulo, quantas) e
        ("conta", y, altura, indice)."""
        itens = []
        y = 0
        grupo = None
        contagens = {}
        filtrados = self._hist_filtrados()
        for i in filtrados:
            rotulo = _grupo_historico(
                self.historico[i].get("quando"))
            contagens[rotulo] = contagens.get(rotulo, 0) + 1
        for i in filtrados:
            rotulo = _grupo_historico(
                self.historico[i].get("quando"))
            if rotulo != grupo:
                itens.append(("grupo", y, self._HIST_GRUPO,
                              rotulo, contagens[rotulo]))
                y += self._HIST_GRUPO
                grupo = rotulo
            itens.append(("conta", y, self._HIST_LINHA, i, 0))
            y += self._HIST_LINHA
        return itens, y

    def _hist_zona_em(self, x, y):
        """O que esta sob o mouse no painel: "limpar", "busca",
        "limpar-busca", ("copiar", i), ("apagar", i), i ou None."""
        largura = max(self.canvas_hist.winfo_width(), 240)
        if y < self._HIST_CAB:
            return "limpar" if x > 168 else None
        if y < self._HIST_CAB + self._HIST_BUSCA:
            if self._hist_busca and x > largura - 46:
                return "limpar-busca"
            return "busca"
        altura = max(self.canvas_hist.winfo_height(), 200)
        if y > altura - self._HIST_RODAPE:
            return None
        topo = self._HIST_CAB + self._HIST_BUSCA
        itens, _total = self._hist_layout()
        for tipo, y_rel, alt, dado, _n in itens:
            y0 = topo + y_rel - self._hist_scroll
            if tipo == "conta" and y0 <= y < y0 + alt:
                if x <= 48:
                    return ("copiar", dado)
                if x <= 80:
                    return ("apagar", dado)
                return dado
        return None

    def _hist_hover_def(self, valor):
        if valor != self._hist_hover:
            self._hist_hover = valor
            self.desenhar_historico()

    def _hist_mover(self, e):
        self._hist_hover_def(self._hist_zona_em(e.x, e.y))

    def _hist_clique(self, e):
        zona = self._hist_zona_em(e.x, e.y)
        if zona == "limpar":
            if self.historico:
                self.limpar_historico()
        elif zona == "busca":
            self._hist_buscando = True
            self.focus_set()
            self.desenhar_historico()
        elif zona == "limpar-busca":
            self._hist_busca = ""
            self._hist_buscando = True
            self.hist_sel = None
            self._hist_scroll = 0
            self.focus_set()
            self.desenhar_historico()
        elif isinstance(zona, tuple) and zona[0] == "copiar":
            self._hist_copiar(zona[1])
        elif isinstance(zona, tuple) and zona[0] == "apagar":
            self._hist_apagar(zona[1])
        elif isinstance(zona, int):
            self.hist_sel = zona
            self._hist_buscando = False
            self.reusar(self.historico[zona])
            self.desenhar_historico()

    def _hist_copiar(self, i):
        if not 0 <= i < len(self.historico):
            return
        self.clipboard_clear()
        self.clipboard_append(
            str(self.historico[i].get("resultado", "")))
        self.update_idletasks()
        self._hist_copiado = i
        self.desenhar_historico()
        self.after(3200, lambda: (
            setattr(self, "_hist_copiado", None),
            self.desenhar_historico())
            if self._hist_copiado == i else None)

    def _hist_apagar(self, i):
        if not 0 <= i < len(self.historico):
            return
        del self.historico[i]
        if self.hist_sel == i:
            self.hist_sel = None
        elif self.hist_sel is not None and self.hist_sel > i:
            self.hist_sel -= 1
        self._hist_copiado = None
        self._salvar_historico()
        self.desenhar_historico()

    def _hist_rodinha(self, e):
        altura = max(self.canvas_hist.winfo_height(), 200)
        visivel = altura - self._HIST_CAB - self._HIST_BUSCA \
            - self._HIST_RODAPE
        _itens, total = self._hist_layout()
        maximo = max(0, total - visivel)
        passo = -48 if (getattr(e, "delta", 0) > 0
                        or getattr(e, "num", 0) == 4) else 48
        novo = max(0, min(maximo, self._hist_scroll + passo))
        if novo != self._hist_scroll:
            self._hist_scroll = novo
            self.desenhar_historico()

    def desenhar_historico(self):
        if not hasattr(self, "canvas_hist"):
            return
        largura = max(self.canvas_hist.winfo_width(), 240)
        altura = max(self.canvas_hist.winfo_height(), 200)
        topo_lista = self._HIST_CAB + self._HIST_BUSCA
        visivel = altura - topo_lista - self._HIST_RODAPE
        itens_layout, total = self._hist_layout()
        # Conta escolhida pelo teclado entra na tela uma vez;
        # depois a rodinha manda (nao gruda de volta).
        if self.hist_sel != self._hist_sel_visto:
            self._hist_sel_visto = self.hist_sel
            for tipo, y_rel, alt, dado, _n in itens_layout:
                if tipo == "conta" and dado == self.hist_sel:
                    if y_rel < self._hist_scroll:
                        self._hist_scroll = y_rel
                    elif y_rel + alt > self._hist_scroll + visivel:
                        self._hist_scroll = y_rel + alt - visivel
        self._hist_scroll = max(
            0, min(max(0, total - visivel), self._hist_scroll))
        filtrados = self._hist_filtrados()
        itens = tuple(
            (i, self.historico[i].get("expressao", ""),
             self.historico[i].get("resultado", ""),
             _grupo_historico(self.historico[i].get("quando")))
            for i in filtrados)
        chave = (largura, altura, itens, len(self.historico),
                 self.hist_sel, self._hist_hover,
                 self._hist_scroll, self._hist_busca,
                 self._hist_buscando, self._hist_copiado)
        foto = self._cache_hist.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
            E = 4
            im = Image.new("RGBA", (largura * E, altura * E),
                           (35, 35, 38, 255))
            d = ImageDraw.Draw(im, "RGBA")
            for y in range(altura * E):
                t = y / max(1, altura * E - 1)
                d.line([(0, y), (largura * E, y)], fill=(
                    round(39 - 6 * t), round(39 - 6 * t),
                    round(43 - 6 * t), 255))
            d.line([(0, 0), (0, altura * E)], fill=(255, 255, 255, 26),
                   width=E)
            d.line([(E, 0), (E, altura * E)], fill=(0, 0, 0, 70),
                   width=E)

            def texto(x, y, txt, arquivo, tamanho, cor, ancora="la"):
                fonte = _fonte_calc(_arquivo_fonte_calc(txt, arquivo),
                                    tamanho * E)
                d.text((x * E, y * E), txt, font=fonte,
                       fill=_rgb_calc(cor) + (255,), anchor=ancora)
                return fonte

            def largura_txt(txt, arquivo, tamanho):
                fonte = _fonte_calc(_arquivo_fonte_calc(txt, arquivo),
                                    tamanho * E)
                caixa = d.textbbox((0, 0), txt, font=fonte)
                return (caixa[2] - caixa[0]) / E

            def cortado(txt, arquivo, tamanho, maximo):
                if largura_txt(txt, arquivo, tamanho) <= maximo:
                    return txt
                while txt and largura_txt("…" + txt, arquivo,
                                          tamanho) > maximo:
                    txt = txt[1:]
                return "…" + txt

            def circulo(cx, cy, r, cor, contorno=None):
                d.ellipse(((cx - r) * E, (cy - r) * E,
                           (cx + r) * E, (cy + r) * E),
                          fill=cor,
                          outline=contorno, width=E if contorno else 1)

            # Cabecalho: titulo semibold, Limpar laranja.
            texto(18, 29, "Histórico", "NotoSans-SemiBold.ttf", 17,
                  DISPLAY, "lm")
            if self.historico:
                cor_limpar = "#ffb340" if self._hist_hover == "limpar" \
                    else OP
            else:
                cor_limpar = "#5c5c60"
            texto(largura - 18, 29, "Limpar", "NotoSans-Medium.ttf",
                  13, cor_limpar, "rm")

            # Pilula de busca: lupa desenhada, texto ou dica,
            # x pra limpar, anel azul quando digitando.
            bx0, bx1 = 14, largura - 14
            by0, by1 = self._HIST_CAB + 2, topo_lista - 8
            d.rounded_rectangle(
                (bx0 * E, by0 * E, bx1 * E, by1 * E),
                radius=((by1 - by0) // 2) * E,
                fill=(44, 44, 48, 255),
                outline=(10, 132, 255, 220) if self._hist_buscando
                else (255, 255, 255, 34), width=E)
            lx, ly = bx0 + 19, (by0 + by1) / 2 - 2
            d.ellipse(((lx - 6) * E, (ly - 6) * E, (lx + 6) * E,
                       (ly + 6) * E), outline=(142, 142, 147, 255),
                      width=2 * E)
            d.line([((lx + 4.5) * E, (ly + 4.5) * E),
                    ((lx + 9) * E, (ly + 9) * E)],
                   fill=(142, 142, 147, 255), width=2 * E)
            if self._hist_busca:
                mostrado = cortado(
                    self._hist_busca
                    + ("|" if self._hist_buscando else ""),
                    "NotoSans-Regular.ttf", 13, largura - 96)
                texto(bx0 + 36, (by0 + by1) / 2, mostrado,
                      "NotoSans-Regular.ttf", 13, DISPLAY, "lm")
                cx = largura - 31
                cor_x = (90, 90, 96, 255) \
                    if self._hist_hover == "limpar-busca" \
                    else (62, 62, 67, 255)
                circulo(cx, (by0 + by1) / 2, 9, cor_x)
                cy = (by0 + by1) / 2
                d.line([((cx - 3.5) * E, (cy - 3.5) * E),
                        ((cx + 3.5) * E, (cy + 3.5) * E)],
                       fill=(220, 220, 224, 255), width=2 * E)
                d.line([((cx + 3.5) * E, (cy - 3.5) * E),
                        ((cx - 3.5) * E, (cy + 3.5) * E)],
                       fill=(220, 220, 224, 255), width=2 * E)
            else:
                dica = "Buscar nas contas" \
                    + ("|" if self._hist_buscando else "")
                texto(bx0 + 36, (by0 + by1) / 2, dica,
                      "NotoSans-Regular.ttf", 13, "#7c7c82", "lm")

            if not self.historico or not itens:
                # Estado vazio: relogio (sem conta) ou lupa
                # (busca sem resultado), desenhados.
                cx, cy, r = largura / 2, altura / 2 - 20, 26
                if not self.historico:
                    d.ellipse(((cx - r) * E, (cy - r) * E,
                               (cx + r) * E, (cy + r) * E),
                              outline=(142, 142, 147, 170),
                              width=2 * E)
                    for pontos in (((cx, cy), (cx, cy - 15)),
                                   ((cx, cy), (cx + 11, cy + 6))):
                        d.line([(x * E, y * E) for x, y in pontos],
                               fill=(142, 142, 147, 200), width=3 * E,
                               joint="curve")
                    texto(cx, cy + 48, "Nenhuma conta ainda.",
                          "NotoSans-Regular.ttf", 13, SUB, "ma")
                    texto(cx, cy + 70, "O resultado de cada conta",
                          "NotoSans-Regular.ttf", 12, "#6e6e73", "ma")
                    texto(cx, cy + 88, "aparece aqui pra reusar.",
                          "NotoSans-Regular.ttf", 12, "#6e6e73", "ma")
                else:
                    d.ellipse(((cx - 17) * E, (cy - 17) * E,
                               (cx + 17) * E, (cy + 17) * E),
                              outline=(142, 142, 147, 180),
                              width=3 * E)
                    d.line([((cx + 12) * E, (cy + 12) * E),
                            ((cx + 24) * E, (cy + 24) * E)],
                           fill=(142, 142, 147, 200), width=4 * E)
                    texto(cx, cy + 48,
                          cortado("Nada para \u201c"
                                  + self._hist_busca + "\u201d",
                                  "NotoSans-Regular.ttf", 13,
                                  largura - 40),
                          "NotoSans-Regular.ttf", 13, SUB, "ma")
                    texto(cx, cy + 70, "Tente outro número ou conta.",
                          "NotoSans-Regular.ttf", 12, "#6e6e73", "ma")
            else:
                # Cabecalho+busca guardados: a lista e recortada
                # entre a busca e o rodape, sem a conta parcial
                # invadir nenhum dos dois (antes o rodape
                # escrevia por cima da ultima conta).
                topo_guardado = im.crop(
                    (0, 0, largura * E, topo_lista * E))
                for tipo, y_rel, alt, dado, quantas in itens_layout:
                    y0 = topo_lista + y_rel - self._hist_scroll
                    if y0 + alt < topo_lista \
                            or y0 > altura - self._HIST_RODAPE:
                        continue
                    if tipo == "grupo":
                        texto(18, y0 + alt / 2 + 2, dado.upper(),
                              "NotoSans-SemiBold.ttf", 11,
                              "#8e8e93", "lm")
                        texto(largura - 18, y0 + alt / 2 + 2,
                              str(quantas), "NotoSans-Regular.ttf",
                              11, "#636368", "rm")
                        continue
                    i = dado
                    item = self.historico[i]
                    expressao = item.get("expressao", "")
                    resultado = item.get("resultado", "")
                    escolhida = i == self.hist_sel
                    hover = self._hist_hover == i or (
                        isinstance(self._hist_hover, tuple)
                        and self._hist_hover[1] == i)
                    copiado = i == self._hist_copiado
                    if escolhida or hover:
                        x0, x1 = 10, largura - 10
                        yy0, yy1 = y0 + 3, y0 + alt - 3
                        sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
                        ImageDraw.Draw(sombra).rounded_rectangle(
                            (x0 * E, (yy0 + 2) * E, x1 * E,
                             (yy1 + 2) * E), radius=14 * E,
                            fill=(0, 0, 0, 90))
                        im.alpha_composite(sombra.filter(
                            ImageFilter.GaussianBlur(1.4 * E)))
                        d = ImageDraw.Draw(im, "RGBA")
                        mascara = Image.new("L", im.size, 0)
                        ImageDraw.Draw(mascara).rounded_rectangle(
                            (x0 * E, yy0 * E, x1 * E, yy1 * E),
                            radius=14 * E, fill=255)
                        topo_c, base_c = (
                            ("#1491ff", "#0071e3") if escolhida
                            else ("#34343a", "#2c2c31"))
                        ct, cb = _rgb_calc(topo_c), _rgb_calc(base_c)
                        grad = Image.new("RGBA", im.size)
                        gd = ImageDraw.Draw(grad)
                        for yy in range(yy0 * E, yy1 * E + 1):
                            t = (yy - yy0 * E) / max(
                                1, (yy1 - yy0) * E)
                            gd.line([(0, yy), (im.width, yy)], fill=(
                                round(ct[0] + (cb[0] - ct[0]) * t),
                                round(ct[1] + (cb[1] - ct[1]) * t),
                                round(ct[2] + (cb[2] - ct[2]) * t),
                                255))
                        im.paste(grad, (0, 0), mascara)
                        d = ImageDraw.Draw(im, "RGBA")
                        d.rounded_rectangle(
                            (x0 * E, yy0 * E, x1 * E, yy1 * E),
                            radius=14 * E,
                            outline=(255, 255, 255, 44), width=E)
                    botoes = escolhida or hover or copiado
                    margem = 92 if botoes else 40
                    cor_exp = "#d6ebff" if escolhida else "#98989f"
                    texto(largura - 20, y0 + 19,
                          cortado(expressao, "NotoSans-Regular.ttf",
                                  13, largura - margem),
                          "NotoSans-Regular.ttf", 13, cor_exp, "rm")
                    tamanho = 22
                    while (tamanho > 14 and largura_txt(
                            resultado, "NotoSans-SemiBold.ttf",
                            tamanho) > largura - margem):
                        tamanho -= 1
                    texto(largura - 20, y0 + 44, resultado,
                          "NotoSans-SemiBold.ttf", tamanho,
                          DISPLAY, "rm")
                    if copiado:
                        circulo(32, y0 + 32, 13, (48, 209, 88, 255))
                        pontos = [(26, y0 + 32), (30.5, y0 + 36.5),
                                  (38.5, y0 + 27.5)]
                        d.line([(x * E, y * E) for x, y in pontos],
                               fill=(255, 255, 255, 255), width=3 * E,
                               joint="curve")
                        texto(52, y0 + 32, "Copiado",
                              "NotoSans-SemiBold.ttf", 12,
                              "#30d158", "lm")
                    elif botoes:
                        for cx, acao in ((32, "copiar"),
                                         (64, "apagar")):
                            aceso = self._hist_hover == (acao, i)
                            circulo(
                                cx, y0 + 32, 13,
                                (255, 255, 255, 70) if aceso
                                else (255, 255, 255, 34),
                                (255, 255, 255, 60))
                            cor_icone = (255, 255, 255, 235)
                            if acao == "copiar":
                                d.rounded_rectangle(
                                    ((cx - 2) * E, (y0 + 27) * E,
                                     (cx + 7) * E, (y0 + 38) * E),
                                    radius=2 * E,
                                    outline=cor_icone, width=2 * E)
                                d.line(
                                    [((cx - 7) * E, (y0 + 35) * E),
                                     ((cx - 7) * E, (y0 + 26) * E),
                                     ((cx + 2) * E, (y0 + 26) * E)],
                                    fill=cor_icone, width=2 * E,
                                    joint="curve")
                            else:
                                d.line(
                                    [((cx - 4) * E, (y0 + 28) * E),
                                     ((cx + 4) * E, (y0 + 36) * E)],
                                    fill=cor_icone, width=2 * E)
                                d.line(
                                    [((cx + 4) * E, (y0 + 28) * E),
                                     ((cx - 4) * E, (y0 + 36) * E)],
                                    fill=cor_icone, width=2 * E)
            if self.historico and itens:
                im.paste(topo_guardado, (0, 0))
                d = ImageDraw.Draw(im, "RGBA")
                # Faixa do rodape limpa + fade da lista entrando
                # nela (e saindo sob a busca, quando rolada).
                y_rodape = altura - self._HIST_RODAPE
                for yy in range(y_rodape - 26, altura):
                    if yy < y_rodape:
                        alfa = round(255 * (yy - (y_rodape - 26)) / 26)
                    else:
                        alfa = 255
                    tom = round(39 - 6 * yy / max(1, altura - 1))
                    d.rectangle(
                        (2 * E, yy * E, largura * E, (yy + 1) * E),
                        fill=(tom, tom, tom + 4, alfa))
                if self._hist_scroll > 0:
                    for yy in range(topo_lista, topo_lista + 22):
                        alfa = round(255 * (1 - (yy - topo_lista) / 22))
                        tom = round(39 - 6 * yy / max(1, altura - 1))
                        d.rectangle(
                            (2 * E, yy * E, largura * E, (yy + 1) * E),
                            fill=(tom, tom, tom + 4, alfa))
                d.line([(2 * E, y_rodape * E), (largura * E, y_rodape * E)],
                       fill=(255, 255, 255, 22), width=E)
            # Rodape: contador na busca, dica das setas fora dela.
            base_y = altura - 19
            if self._hist_busca:
                texto(largura / 2, base_y,
                      "%d de %d contas · Enter reusar"
                      % (len(filtrados), len(self.historico)),
                      "NotoSans-Regular.ttf", 11, SUB, "mm")
            else:
                rotulo = "escolher · Enter reusar"
                larg_rotulo = largura_txt(
                    rotulo, "NotoSans-Regular.ttf", 11)
                x = (largura - larg_rotulo - 26) / 2
                for dx, sentido in ((0, 1), (13, -1)):
                    cx = x + dx + 5
                    pontos = [(cx - 4, base_y + 2 * sentido),
                              (cx, base_y - 3 * sentido),
                              (cx + 4, base_y + 2 * sentido)]
                    d.line([(px * E, py * E) for px, py in pontos],
                           fill=(142, 142, 147, 255), width=2 * E,
                           joint="curve")
                texto(x + 26, base_y, rotulo,
                      "NotoSans-Regular.ttf", 11, SUB, "lm")
            foto = ImageTk.PhotoImage(
                im.resize((largura, altura), Image.LANCZOS))
            if len(self._cache_hist) > 24:
                self._cache_hist.clear()
            self._cache_hist[chave] = foto
        self._foto_hist = foto
        self.canvas_hist.delete("all")
        self.canvas_hist.create_image(0, 0, image=foto, anchor="nw")

    def reusar(self, item):
        self.valor = str(item.get("valor", "0"))
        self.acumulado = None; self.operador = None; self.ultima = None
        self.tokens = []; self.rotulo_atual = None
        self.comprometido = False; self.digitou = False
        self.apos_igual = False; self.ee = None
        self.expressao = item.get("expressao", "")
        self.esperando = True; self.mostrar()

    def limpar_historico(self):
        self.historico = []; self.hist_sel = None
        self._hist_busca = ""; self._hist_scroll = 0
        self._hist_copiado = None
        self._salvar_historico()
        self.desenhar_historico()

    def registrar(self, expressao, resultado):
        self.historico.insert(0, {
            "expressao": expressao,
            "resultado": self.agrupar(resultado),
            "valor": resultado, "quando": time.time()})
        self.historico = self.historico[:50]
        self.hist_sel = None
        self._salvar_historico()
        if self.historico_aberto:
            self.desenhar_historico()

    def agrupar(self, texto):
        """Exibição pt-BR igual à Calculadora do macOS: milhares
        agrupados com ponto e decimal com vírgula (1.234.567,89).
        Só muda o que aparece no visor; o valor interno continua
        com ponto decimal para o cálculo."""
        texto = str(texto)
        if texto in ("Erro", "-", ""):
            return texto
        if "e" in texto:  # 1.5e+20 vira 1,5e20, igual ao MacBook
            mantissa, _, expoente = texto.partition("e")
            return (self.agrupar(mantissa) + "e"
                    + str(int(expoente)))
        sinal = ""
        if texto.startswith("-"):
            sinal, texto = "-", texto[1:]
        inteiro, sep, decimal = texto.partition(".")
        if inteiro.isdigit() and len(inteiro) > 3:
            grupos = []
            while inteiro:
                grupos.append(inteiro[-3:])
                inteiro = inteiro[:-3]
            inteiro = ".".join(reversed(grupos))
        return sinal + inteiro + ("," + decimal if sep else "")

    def _visor_redimensionou(self, evento):
        if evento.width > 50 and evento.width != self.largura_visor:
            self.largura_visor = evento.width
            self.desenhar_visor(*self._visor_atual)

    def desenhar_visor(self, texto, sub, selo=""):
        self._visor_atual = (texto, sub, selo)
        largura = self.largura_visor
        chave = (largura, texto, sub, selo)
        foto = self._cache_visor.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageTk
            E, altura = 4, 140
            im = Image.new("RGBA", (largura * E, altura * E),
                           _rgb_calc(BG) + (255,))
            d = ImageDraw.Draw(im, "RGBA")

            def largura_txt(txt, arquivo, tamanho):
                fonte = _fonte_calc(_arquivo_fonte_calc(txt, arquivo),
                                    tamanho * E)
                caixa = d.textbbox((0, 0), txt, font=fonte)
                return (caixa[2] - caixa[0]) / E

            # Margem igual a da grade de botoes (circulo da
            # ponta), pra expressao/numero alinharem com a
            # coluna do operador; com painel lateral a grade
            # inteira e mais larga. Antes era 24 fixo e o
            # numero passava 5 px da coluna.
            lado = (getattr(self, "cientifica_aberta", False)
                    or getattr(self, "prog_aberto", False))
            margem = max(24, (largura - (676 if lado else 274)) // 2)
            direita = largura - margem
            if sub:
                mostrado = sub
                while (mostrado and largura_txt(
                        "\u2026" + mostrado, "NotoSans-Regular.ttf", 15)
                        > direita - margem):
                    mostrado = mostrado[1:]
                if mostrado != sub:
                    mostrado = "\u2026" + mostrado
                fonte = _fonte_calc(
                    _arquivo_fonte_calc(mostrado,
                                        "NotoSans-Regular.ttf"),
                    15 * E)
                d.text((direita * E, 42 * E), mostrado, font=fonte,
                       fill=_rgb_calc("#98989f") + (255,), anchor="rm")
            if selo:
                # Selo no canto de baixo do visor: Rad quando esta em
                # radianos (igual ao MacBook) e a memoria guardada.
                fonte = _fonte_calc("NotoSans-Medium.ttf", 12 * E)
                d.text((margem * E, 118 * E), selo, font=fonte,
                       fill=_rgb_calc("#98989f") + (255,), anchor="lm")
            # Numero em fonte leve; encolhe medido ate caber na
            # largura da grade, sem pular entre tamanhos fixos.
            tamanho = 66
            while (tamanho > 24 and largura_txt(
                    texto, "NotoSans-Light.ttf", tamanho)
                    > direita - margem):
                tamanho -= 2
            fonte = _fonte_calc("NotoSans-Light.ttf", tamanho * E)
            d.text((direita * E, 94 * E), texto, font=fonte,
                   fill=_rgb_calc(DISPLAY) + (255,), anchor="rm")
            foto = ImageTk.PhotoImage(
                im.resize((largura, altura), Image.LANCZOS))
            if len(self._cache_visor) > 40:
                self._cache_visor.clear()
            self._cache_visor[chave] = foto
        self._foto_visor = foto
        self.canvas_visor.delete("all")
        self.canvas_visor.create_image(largura / 2, 70, image=foto)

    def mostrar(self):
        if self.ee is not None:
            mantissa, expoente = self.ee
            texto = (self.agrupar(self.formatar(mantissa))
                     + "\u00d710" + (expoente or "0").translate(_SUPER))
        elif getattr(self, "prog_aberto", False):
            texto = self._prog_texto_atual()
        else:
            texto = self.agrupar(self.valor)
        if self._aviso:
            sub = self._aviso
        elif self.tokens:
            # A expressao inteira em cima, com parenteses e tudo,
            # igual a Calculadora do MacBook.
            pedacos = list(self.tokens)
            if not self.comprometido:
                if self.ee is not None:
                    rotulo = texto
                else:
                    rotulo = (self.rotulo_atual
                              or self._rotulo_numero(self.numero()))
                pedacos.append(("num", self.numero(), rotulo))
            sub = self._expressao_tokens(pedacos)
        elif self.ee is not None:
            sub = texto
        elif self.rotulo_atual and not self.apos_igual:
            sub = self.rotulo_atual
        else:
            sub = self.expressao
        selos = []
        if getattr(self, "prog_aberto", False):
            selos.append(f"{self._PROG_NOMES[self.prog_base]}"
                         f" · {self.prog_bits} bits")
        if not self.graus:
            selos.append("Rad")
        if self.memoria_tem:
            selos.append("M = " + self.agrupar(
                self.formatar(self.memoria)))
        self.desenhar_visor(texto, sub, "  \u00b7  ".join(selos))
        for t in list(self.botoes):
            self.desenhar_botao(t)
        if getattr(self, "converter_aberto", False):
            self.desenhar_converter()
        if getattr(self, "prog_aberto", False):
            self.desenhar_programador()

    def numero(self):
        # Valor exato guardado a parte: pi, e e resultados nao
        # perdem precisao so porque o visor arredonda (ln(e) = 1).
        if self._exato is not None:
            return self._exato
        try: return float(self.valor)
        except ValueError: return 0.0

    def formatar(self, n):
        if n == int(n) and abs(n) < 1e15:
            return str(int(n))
        # %.10g arredonda o ruído de ponto flutuante (1234567.89 nao
        # vira 1234567.8899999999 no visor, igual a Calculadora do
        # macOS mostra so as casas que importam).
        return "%.10g" % n

    def _rotulo_numero(self, valor):
        texto = self.agrupar(self.formatar(valor))
        return "\u2212" + texto[1:] if texto.startswith("-") else texto

    def _expressao_tokens(self, tokens):
        """Texto da expressao a partir dos pedacos: parenteses
        colados, potencia com expoente pequenininho, raiz com
        indice, log com base embaixo, igual ao MacBook."""
        partes = []

        def tirar_grupo():
            if partes and partes[-1] == ")":
                profundidade = 0
                for i in range(len(partes) - 1, -1, -1):
                    if partes[i] == ")":
                        profundidade += 1
                    elif partes[i] == "(":
                        profundidade -= 1
                        if profundidade == 0:
                            grupo = partes[i:]
                            del partes[i:]
                            texto = ""
                            for p in grupo:
                                if not texto or p == ")" or \
                                        texto.endswith("("):
                                    texto += p
                                else:
                                    texto += " " + p
                            return texto, True
            return (partes.pop() if partes else ""), False

        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok[0] == "num":
                partes.append(tok[2]); i += 1
            elif tok[0] in ("(", ")"):
                partes.append(tok[0]); i += 1
            else:
                op = tok[1]
                if (op in ("x\u02b8", "\u02b8\u221ax", "log\u1d67",
                           "y\u02e3") and partes
                        and i + 1 < len(tokens)
                        and tokens[i + 1][0] == "num"):
                    anterior, grupo = tirar_grupo()
                    proximo = tokens[i + 1][2]
                    dentro = anterior[1:-1] if grupo else anterior
                    if op == "x\u02b8":
                        sup = _super_calc(proximo)
                        partes.append(anterior + (sup or "^" + proximo))
                    elif op == "\u02b8\u221ax":
                        sup = _super_calc(proximo)
                        partes.append((sup or proximo)
                                      + "\u221a(" + dentro + ")")
                    elif op == "log\u1d67":
                        subsc = _sub_calc(proximo)
                        partes.append("log" + (subsc or "_" + proximo)
                                      + "(" + dentro + ")")
                    else:  # y^x: o expoente foi digitado primeiro
                        sup = _super_calc(anterior)
                        partes.append(proximo + (sup or "^" + anterior))
                    i += 2
                else:
                    partes.append(op); i += 1
        texto = ""
        for p in partes:
            if not texto or p == ")" or texto.endswith("("):
                texto += p
            else:
                texto += " " + p
        return texto

    def _avaliar(self, tokens):
        """Conta de verdade, com a ordem das operacoes do MacBook:
        parenteses, depois potencia/raiz/log, depois x e divisao,
        depois + e menos. Parenteses abertos fecham sozinhos."""
        toks = list(tokens)
        abertos = sum(1 for t in toks if t[0] == "(")
        fechados = sum(1 for t in toks if t[0] == ")")
        toks += [(")",)] * max(0, abertos - fechados)
        pos = [0]

        def espiar():
            return toks[pos[0]] if pos[0] < len(toks) else None

        def operacao(ops):
            tok = espiar()
            if tok and tok[0] == "op" and tok[1] in ops:
                pos[0] += 1
                return tok[1]
            return None

        def primario():
            tok = espiar()
            if tok is None:
                raise ValueError("Conta incompleta")
            if tok[0] == "num":
                pos[0] += 1
                return tok[1]
            if tok[0] == "(":
                pos[0] += 1
                valor = expressao()
                if espiar() == (")",):
                    pos[0] += 1
                return valor
            raise ValueError("Conta incompleta")

        def potencia():
            valor = primario()
            op = operacao(("x\u02b8", "\u02b8\u221ax",
                           "log\u1d67", "y\u02e3"))
            if op:
                return self.calcular(valor, potencia(), op)
            return valor

        def termo():
            valor = potencia()
            while True:
                op = operacao(("\u00d7", "\u00f7"))
                if not op:
                    return valor
                valor = self.calcular(valor, potencia(), op)

        def expressao():
            valor = termo()
            while True:
                op = operacao(("+", "\u2212"))
                if not op:
                    return valor
                valor = self.calcular(valor, termo(), op)

        return expressao()

    def _potencia(self, base, expoente):
        try:
            resultado = base ** expoente
        except OverflowError:
            raise ValueError("N\u00famero grande demais")
        except ZeroDivisionError:
            raise ValueError("N\u00e3o d\u00e1 para dividir por zero")
        if isinstance(resultado, complex):
            raise ValueError(
                "N\u00e3o d\u00e1 para elevar negativo a fra\u00e7\u00e3o")
        return resultado

    def calcular(self, a, b, op):
        if op == "+": return a + b
        if op == "\u2212": return a - b
        if op == "\u00d7": return a * b
        if op == "\u00f7":
            if b == 0: raise ZeroDivisionError
            return a / b
        if op == "x\u02b8": return self._potencia(a, b)
        if op == "y\u02e3": return self._potencia(b, a)
        if op == "\u02b8\u221ax":
            if b == 0:
                raise ValueError("Raiz de \u00edndice zero n\u00e3o existe")
            if a < 0 and b == int(b) and int(b) % 2:
                return -self._potencia(-a, 1.0 / b)
            return self._potencia(a, 1.0 / b)
        if op == "log\u1d67":
            if a <= 0 or b <= 0 or b == 1:
                raise ValueError(
                    "N\u00e3o d\u00e1 para tirar log disso")
            return math.log(a) / math.log(b)
        return b

    def _erro(self, mensagem):
        self.valor = "Erro"; self.expressao = mensagem
        self.acumulado = None; self.operador = None
        self.tokens = []; self.rotulo_atual = None
        self.comprometido = False; self.digitou = False
        self.apos_igual = False; self.ultima = None
        self.ee = None; self.esperando = True; self._exato = None
        self.mostrar()

    def _comprometer(self):
        if not self.comprometido:
            self.tokens.append(
                ("num", self.numero(),
                 self.rotulo_atual
                 or self._rotulo_numero(self.numero())))
            self.comprometido = True
            self.digitou = False

    def _fechar_ee(self):
        if self.ee is None:
            return
        mantissa, expoente = self.ee
        self.ee = None
        exp = int(expoente) if expoente not in ("", "-") else 0
        self._exato = mantissa * 10.0 ** exp
        self.valor = self.formatar(self._exato)
        self.rotulo_atual = (self.agrupar(self.formatar(mantissa))
                             + "\u00d710" + str(exp).translate(_SUPER))
        self.esperando = True; self.comprometido = False
        self.digitou = False

    def _multiplicacao_implicita(self):
        """2 pi, (2 + 3) 4, sin(30) pi: encostar um numero no
        outro multiplica, igual ao MacBook."""
        if self.tokens and self.tokens[-1][0] == ")":
            self.tokens.append(("op", "\u00d7"))
            self.operador = "\u00d7"; self.comprometido = True
            return True
        if self.digitou and not self.comprometido:
            self._comprometer()
            self.tokens.append(("op", "\u00d7"))
            self.operador = "\u00d7"
            return True
        if (self.esperando and not self.comprometido
                and self.rotulo_atual and self.tokens):
            self._comprometer()
            self.tokens.append(("op", "\u00d7"))
            self.operador = "\u00d7"
            return True
        return False

    def _colapsar_parenteses(self):
        """Funcao em cima de um parenteses fechado: a expressao
        inteira vira o numero que a funcao recebe."""
        if (self.comprometido and self.tokens
                and self.tokens[-1][0] == ")"):
            rotulo = self._expressao_tokens(self.tokens)
            valor = self._avaliar(self.tokens)
            self.tokens = []
            self.valor = self.formatar(valor); self._exato = valor
            self.rotulo_atual = rotulo
            self.comprometido = False; self.esperando = True
            self.digitou = False
            return True
        return False

    BINARIAS = ("+", "\u2212", "\u00d7", "\u00f7", "x\u02b8",
                "\u02b8\u221ax", "log\u1d67", "y\u02e3")
    UNARIAS = ("x\u00b2", "x\u00b3", "\u00b2\u221ax", "\u00b3\u221ax",
               "1/x", "e\u02e3", "10\u02e3", "2\u02e3", "ln",
               "log\u2081\u2080", "log\u2082", "x!",
               "sin", "cos", "tan", "sin\u207b\u00b9",
               "cos\u207b\u00b9", "tan\u207b\u00b9",
               "sinh", "cosh", "tanh", "sinh\u207b\u00b9",
               "cosh\u207b\u00b9", "tanh\u207b\u00b9")

    def tecla(self, t):
        self._aviso = None
        if getattr(self, "prog_aberto", False) and (
                t in ("AND", "OR", "XOR", "NOT", "<<", ">>", "+",
                      "\u2212", "\u00d7", "\u00f7", "%", "=",
                      "\u00b1", ",", "C", "AC")
                or (len(t) == 1 and t in "0123456789ABCDEF")):
            self._tecla_prog(t); return
        # EE: digitando o expoente da notacao cientifica.
        if self.ee is not None:
            if (len(t) == 1 and t.isascii() and t.isdigit()):
                mantissa, expoente = self.ee
                digitos = expoente.lstrip("-")
                if len(digitos) < 3:
                    self.ee = (mantissa, expoente + t)
                self.mostrar(); return
            if t == "\u00b1":
                mantissa, expoente = self.ee
                self.ee = (mantissa, expoente[1:]
                           if expoente.startswith("-")
                           else "-" + expoente)
                self.mostrar(); return
            if t == "EE":
                self.mostrar(); return
            if t not in ("C", "AC"):
                self._fechar_ee()
        # 2nd troca a funcao dos botoes, igual ao MacBook.
        foi_segunda = False
        if self.segundo and t in self.SEGUNDAS:
            t = self.SEGUNDAS[t]
            foi_segunda = True
        if self.valor == "Erro" and ((len(t) == 1 and t.isascii() and t.isdigit()) or t in
                                      (",", "\u03c0", "e", "Rand",
                                       "mr", "(")):
            # Depois de um erro, digitar numero comeca conta nova
            # em vez de grudar o digito no "Erro".
            self.valor = "0"; self.acumulado = None
            self.operador = None; self.expressao = ""
            self.tokens = []; self.rotulo_atual = None
            self.comprometido = False; self.esperando = False
        if self.valor == "-" and not ((len(t) == 1 and t.isascii() and t.isdigit()) or t in
                                      (",", "C", "AC")):
            self.mostrar(); return
        if (len(t) == 1 and t.isascii() and t.isdigit()) or t == ",":
            if self.comprometido and self.tokens \
                    and self.tokens[-1][0] == ")":
                self._multiplicacao_implicita()
            if self.apos_igual and not self.tokens:
                self.expressao = ""
            self.apos_igual = False
            if (len(t) == 1 and t.isascii() and t.isdigit()):
                if self.valor == "-":
                    self.valor = "-" + t; self.esperando = False
                elif self.esperando or self.valor == "0":
                    self.valor = t; self.esperando = False
                elif len(self.valor) < 12:
                    self.valor += t
            else:
                if self.valor == "-":
                    self.valor = "-0."; self.esperando = False
                elif self.esperando:
                    self.valor = "0."; self.esperando = False
                elif "." not in self.valor:
                    self.valor += "."
            self.rotulo_atual = None
            self.comprometido = False
            self.digitou = True; self._exato = None
        elif t == "C":
            self.ee = None
            self.valor = "0"; self.esperando = False
            self.rotulo_atual = None; self.comprometido = False
            self.digitou = True; self._exato = None
        elif t == "AC":
            self.ee = None
            self.valor = "0"; self.acumulado = None
            self.operador = None; self.expressao = ""
            self.esperando = False; self.ultima = None
            self.tokens = []; self.rotulo_atual = None
            self.comprometido = False; self.digitou = False
            self.apos_igual = False; self.segundo = False
            self._exato = None
        elif t == "2nd":
            self.segundo = not self.segundo
        elif t == "Rad":
            self.graus = not self.graus
            self._aviso = "Graus" if self.graus else "Radianos"
        elif t in ("mc", "m+", "m\u2212"):
            if t == "mc":
                self.memoria = 0.0; self.memoria_tem = False
                self._aviso = "Mem\u00f3ria apagada"
            else:
                self.memoria += self.numero() if t == "m+" \
                    else -self.numero()
                self.memoria_tem = True
                self._aviso = ("Mem\u00f3ria: " + self.agrupar(
                    self.formatar(self.memoria)))
            self.esperando = True
        elif t in ("\u03c0", "e", "Rand", "mr"):
            if t == "mr" and not self.memoria_tem:
                self._aviso = "Mem\u00f3ria vazia"
                self.mostrar(); return
            self._multiplicacao_implicita()
            if self.apos_igual and not self.tokens:
                self.expressao = ""
            self.apos_igual = False
            if t == "\u03c0":
                self.valor = self.formatar(math.pi)
                self._exato = math.pi
                self.rotulo_atual = "\u03c0"
            elif t == "e":
                self.valor = self.formatar(math.e)
                self._exato = math.e
                self.rotulo_atual = "e"
            elif t == "Rand":
                self._exato = random.random()
                self.valor = self.formatar(self._exato)
                self.rotulo_atual = None
            else:
                self.valor = self.formatar(self.memoria)
                self._exato = self.memoria
                self.rotulo_atual = None
            self.esperando = True; self.comprometido = False
            self.digitou = False
        elif t == "EE":
            try:
                self._colapsar_parenteses()
            except (ZeroDivisionError, ValueError) as erro:
                self._erro(str(erro) if str(erro) else
                           "N\u00e3o d\u00e1 para dividir por zero")
                return
            if (self.comprometido and self.tokens
                    and self.tokens[-1][0] in ("op", "(")):
                self.mostrar(); return
            self.ee = (self.numero(), "")
            self.esperando = False
        elif t == "(":
            if not self._multiplicacao_implicita() \
                    and self.esperando and not self.comprometido \
                    and self.rotulo_atual and not self.tokens:
                # sin(30) ( ...: encostado multiplica tambem.
                self._comprometer()
                self.tokens.append(("op", "\u00d7"))
                self.operador = "\u00d7"
            if self.apos_igual and not self.tokens:
                self.expressao = ""; self.ultima = None
            self.apos_igual = False
            self.tokens.append(("(",))
            self.valor = "0"; self.rotulo_atual = None
            self.esperando = True; self.comprometido = True
            self.digitou = False
        elif t == ")":
            abertos = sum(1 for x in self.tokens if x[0] == "(")
            fechados = sum(1 for x in self.tokens if x[0] == ")")
            if abertos <= fechados or not self.tokens \
                    or (self.comprometido
                        and self.tokens[-1][0] in ("op", "(")):
                self.mostrar(); return
            self._comprometer()
            self.tokens.append((")",))
            try:
                self._exato = self._avaliar(self.tokens)
                self.valor = self.formatar(self._exato)
            except ZeroDivisionError:
                self._erro("N\u00e3o d\u00e1 para dividir por zero")
                return
            except ValueError as erro:
                self._erro(str(erro)); return
            self.rotulo_atual = None
            self.esperando = True; self.comprometido = True
            self.digitou = False
        elif t == "\u00b1":
            try:
                self._colapsar_parenteses()
            except (ZeroDivisionError, ValueError) as erro:
                self._erro(str(erro) if str(erro) else
                           "N\u00e3o d\u00e1 para dividir por zero")
                return
            self._exato = -self.numero()
            self.valor = self.formatar(self._exato)
            if self.rotulo_atual:
                self.rotulo_atual = (
                    "\u2212" + self.rotulo_atual
                    if len(self.rotulo_atual) <= 2
                    else "\u2212(" + self.rotulo_atual + ")")
            if self.comprometido and self.tokens \
                    and self.tokens[-1][0] == "op":
                self.comprometido = False
            self.esperando = True
        elif t == "%":
            # % igual a Calculadora do macOS: com + ou menos
            # pendente, e porcentagem do valor base (250 + 10%
            # mostra 25 e o "=" fecha 275); sozinho ou com x e
            # divisao, e so dividir por 100.
            try:
                self._colapsar_parenteses()
            except (ZeroDivisionError, ValueError) as erro:
                self._erro(str(erro) if str(erro) else
                           "N\u00e3o d\u00e1 para dividir por zero")
                return
            antes = self.rotulo_atual or self._rotulo_numero(
                self.numero())
            if (self.tokens and self.tokens[-1][0] == "op"
                    and self.tokens[-1][1] in ("+", "\u2212")
                    and not self.comprometido):
                try:
                    base = self._avaliar(self.tokens[:-1])
                except (ZeroDivisionError, ValueError):
                    base = self.numero()
                self._exato = base * self.numero() / 100.0
            else:
                self._exato = self.numero() / 100.0
            self.valor = self.formatar(self._exato)
            self.rotulo_atual = antes + "%"
            self.esperando = True; self.comprometido = False
            self.digitou = False
        elif t in self.UNARIAS:
            if foi_segunda:
                self.segundo = False
            try:
                self._colapsar_parenteses()
            except (ZeroDivisionError, ValueError) as erro:
                self._erro(str(erro) if str(erro) else
                           "N\u00e3o d\u00e1 para dividir por zero")
                return
            antigo = self.numero()
            antes = self.rotulo_atual or self._rotulo_numero(antigo)
            dentro = (antes[1:-1] if antes.startswith("(")
                      and antes.endswith(")") else antes)
            graus = self.graus
            try:
                if t == "x\u00b2":
                    resultado, rotulo = antigo ** 2, antes + "\u00b2"
                elif t == "x\u00b3":
                    resultado, rotulo = antigo ** 3, antes + "\u00b3"
                elif t == "\u00b2\u221ax":
                    if antigo < 0:
                        raise ValueError(
                            "N\u00e3o d\u00e1 para tirar raiz de "
                            "negativo")
                    resultado = math.sqrt(antigo)
                    rotulo = "\u221a(" + dentro + ")"
                elif t == "\u00b3\u221ax":
                    resultado = (math.copysign(
                        abs(antigo) ** (1.0 / 3.0), antigo)
                        if antigo else 0.0)
                    rotulo = "\u00b3\u221a(" + dentro + ")"
                elif t == "1/x":
                    if antigo == 0:
                        raise ValueError(
                            "N\u00e3o d\u00e1 para dividir por zero")
                    resultado = 1.0 / antigo
                    rotulo = "1/(" + dentro + ")"
                elif t in ("e\u02e3", "10\u02e3", "2\u02e3"):
                    base = {"e\u02e3": math.e, "10\u02e3": 10.0,
                            "2\u02e3": 2.0}[t]
                    resultado = self._potencia(base, antigo)
                    nome = t[:-1]
                    sup = _super_calc(antes)
                    rotulo = nome + (sup or "^(" + dentro + ")")
                elif t in ("ln", "log\u2081\u2080", "log\u2082"):
                    if antigo <= 0:
                        raise ValueError(
                            "N\u00e3o d\u00e1 para tirar log de "
                            "zero ou negativo")
                    resultado = {"ln": math.log,
                                 "log\u2081\u2080": math.log10,
                                 "log\u2082": math.log2}[t](antigo)
                    rotulo = t + "(" + dentro + ")"
                elif t == "x!":
                    if antigo < 0 and antigo == int(antigo):
                        raise ValueError(
                            "Fatorial de negativo n\u00e3o existe")
                    resultado = math.gamma(antigo + 1)
                    rotulo = antes + "!"
                elif t in ("sin", "cos", "tan"):
                    angulo = math.radians(antigo) if graus else antigo
                    resultado = {"sin": math.sin, "cos": math.cos,
                                 "tan": math.tan}[t](angulo)
                    rotulo = (t + "(" + dentro
                              + ("\u00b0" if graus else "") + ")")
                elif t in ("sin\u207b\u00b9", "cos\u207b\u00b9",
                           "tan\u207b\u00b9"):
                    if t != "tan\u207b\u00b9" and abs(antigo) > 1:
                        raise ValueError(
                            "Isso s\u00f3 existe entre \u22121 e 1")
                    resultado = {"sin\u207b\u00b9": math.asin,
                                 "cos\u207b\u00b9": math.acos,
                                 "tan\u207b\u00b9": math.atan}[t](antigo)
                    if graus:
                        resultado = math.degrees(resultado)
                    rotulo = t + "(" + dentro + ")"
                elif t in ("sinh", "cosh", "tanh"):
                    resultado = {"sinh": math.sinh,
                                 "cosh": math.cosh,
                                 "tanh": math.tanh}[t](antigo)
                    rotulo = t + "(" + dentro + ")"
                else:  # hiperbolicas inversas
                    if t == "cosh\u207b\u00b9" and antigo < 1:
                        raise ValueError(
                            "Isso s\u00f3 existe de 1 pra cima")
                    if t == "tanh\u207b\u00b9" and abs(antigo) >= 1:
                        raise ValueError(
                            "Isso s\u00f3 existe entre \u22121 e 1")
                    resultado = {"sinh\u207b\u00b9": math.asinh,
                                 "cosh\u207b\u00b9": math.acosh,
                                 "tanh\u207b\u00b9": math.atanh}[t](antigo)
                    rotulo = t + "(" + dentro + ")"
            except (ValueError, OverflowError) as erro:
                self._erro(str(erro) if str(erro)
                           else "N\u00famero grande demais")
                return
            self.valor = self.formatar(resultado)
            self._exato = resultado
            self.rotulo_atual = rotulo
            self.esperando = True; self.comprometido = False
            self.digitou = False; self.apos_igual = False
            if not self.tokens:
                # Funcao sozinha entra no historico na hora, igual
                # as cientificas de antes.
                self.expressao = rotulo + " ="
                self.registrar(self.expressao, self.valor)
        elif t in self.BINARIAS:
            if foi_segunda:
                self.segundo = False
            if (self.tokens and self.tokens[-1][0] == "(" 
                    and self.comprometido):
                if t == "\u2212":
                    # (-5: menos logo depois do parenteses abre
                    # numero negativo.
                    self.valor = "-"; self.rotulo_atual = None
                    self.esperando = False; self.comprometido = False
                    self.digitou = True
                self.mostrar(); return
            if (self.comprometido and self.tokens
                    and self.tokens[-1][0] == "op"):
                # Trocar de ideia: 5 + e depois menos vira 5 menos.
                self.tokens[-1] = ("op", t)
            else:
                self._comprometer()
                self.tokens.append(("op", t))
            self.acumulado = None
            self.operador = t; self.esperando = True
            self.comprometido = True; self.digitou = False
            self.apos_igual = False
        elif t == "=":
            if self.tokens:
                pedacos = list(self.tokens)
                if pedacos[-1][0] == "op" and self.comprometido:
                    # 5 + = repete o ultimo numero: 5 + 5 = 10.
                    ultimo_num = [x for x in pedacos
                                  if x[0] == "num"][-1]
                    pedacos.append(ultimo_num)
                elif not self.comprometido:
                    pedacos.append(
                        ("num", self.numero(),
                         self.rotulo_atual
                         or self._rotulo_numero(self.numero())))
                try:
                    resultado = self._avaliar(pedacos)
                except ZeroDivisionError:
                    self._erro(
                        "N\u00e3o d\u00e1 para dividir por zero")
                    return
                except ValueError as erro:
                    self._erro(str(erro)); return
                self.expressao = self._expressao_tokens(pedacos) + " ="
                # "=" de novo repete a ultima operacao sobre o
                # resultado, igual a Calculadora do macOS.
                self.ultima = None
                for i in range(len(pedacos) - 2, -1, -1):
                    if (pedacos[i][0] == "op"
                            and pedacos[i + 1][0] == "num"):
                        self.ultima = (pedacos[i][1],
                                       pedacos[i + 1][1])
                        break
                self.valor = self.formatar(resultado)
                self._exato = resultado
                self.registrar(self.expressao, self.valor)
                self.tokens = []; self.rotulo_atual = None
                self.acumulado = None; self.operador = None
                self.esperando = True; self.comprometido = False
                self.digitou = False; self.apos_igual = True
            elif (self.rotulo_atual and not self.apos_igual
                    and "\u00d710" in self.rotulo_atual):
                # EE sozinho e "=": fecha e entra no historico.
                self.expressao = self.rotulo_atual + " ="
                self.registrar(self.expressao, self.valor)
                self.esperando = True; self.apos_igual = True
            elif self.ultima is not None:
                op, atual = self.ultima
                base = self.numero()
                try:
                    resultado = self.calcular(base, atual, op)
                except ZeroDivisionError:
                    self._erro(
                        "N\u00e3o d\u00e1 para dividir por zero")
                    return
                except ValueError as erro:
                    self._erro(str(erro)); return
                self.expressao = self._expressao_tokens([
                    ("num", base, self._rotulo_numero(base)),
                    ("op", op),
                    ("num", atual,
                     self._rotulo_numero(atual))]) + " ="
                self.valor = self.formatar(resultado)
                self._exato = resultado
                self.registrar(self.expressao, self.valor)
                self.esperando = True; self.comprometido = False
                self.digitou = False; self.apos_igual = True
        self.mostrar()

    @staticmethod
    def _numero_colado(texto):
        """Numero vindo da area de transferencia, nos formatos que
        a gente cola de verdade: 1.234,56 / 1234,56 / 1234.56 /
        1.234 (milhar) / -42. Devolve float ou None se nao houver
        numero no texto colado."""
        m = re.search(r"-?\d[\d.,]*", str(texto or ""))
        if not m:
            return None
        bruto = m.group(0).rstrip(".,")
        sinal = ""
        if bruto.startswith("-"):
            sinal, bruto = "-", bruto[1:]
        if "," in bruto and "." in bruto:
            # O ultimo separador e o decimal (1.234,56 ou 1,234.56).
            if bruto.rfind(",") > bruto.rfind("."):
                bruto = bruto.replace(".", "").replace(",", ".")
            else:
                bruto = bruto.replace(",", "")
        elif "," in bruto:
            bruto = bruto.replace(",", ".")
        elif re.fullmatch(r"\d{1,3}(\.\d{3})+", bruto):
            bruto = bruto.replace(".", "")  # 1.234 = milhar pt-BR
        try:
            return float(sinal + bruto)
        except ValueError:
            return None

    def copiar_resultado(self):
        # Ctrl+C/Cmd+C copia o que esta no visor (formatado pt-BR,
        # igual ao que se ve), como na Calculadora do MacBook.
        if self.valor == "Erro":
            self._aviso = "Nada para copiar"
            self.mostrar()
            return
        texto = self.agrupar(self.valor)
        self.clipboard_clear()
        self.clipboard_append(texto)
        self.update()  # segura a selecao na area de transferencia
        self._aviso = f"Copiado: {texto}"
        self.mostrar()

    def colar_numero(self):
        # Ctrl+V/Cmd+V cola um numero da area de transferencia
        # direto pro visor, pronto pra continuar a conta.
        try:
            bruto = self.clipboard_get()
        except tk.TclError:
            bruto = ""
        numero = self._numero_colado(bruto)
        if numero is None:
            self._aviso = "Nada para colar"
            self.mostrar()
            return
        self.valor = self.formatar(numero)
        self.acumulado = None; self.operador = None; self.ultima = None
        self.tokens = []; self.rotulo_atual = None
        self.comprometido = False; self.digitou = False
        self.apos_igual = False; self.ee = None
        self.expressao = "Colado"; self.esperando = False
        self._aviso = None
        self.mostrar()

    def _modo_basico(self):
        if getattr(self, "prog_aberto", False):
            self.alternar_programador(False)
        if self.cientifica_aberta:
            self.alternar_cientifica(False)

    def _menu_historico_direito(self, evento):
        zona = self._hist_zona_em(evento.x, evento.y)
        indice = zona[1] if isinstance(zona, tuple) else \
            zona if isinstance(zona, int) else None
        if indice is not None and 0 <= indice < len(self.historico):
            self.hist_sel = indice
            self._hist_buscando = False
            self.desenhar_historico()
            return self._menu_botao_direito(evento, indice)
        return self._menu_botao_direito(evento)

    def _menu_botao_direito(self, evento, indice_hist=None):
        """Botao direito igual ao MacBook: numa conta do
        Historico, usar/copiar/apagar aquela conta; no resto,
        copiar o visor, colar numero, limpar, trocar de Modo
        (o atual marcado e desligado), Converter, Historico e
        limpar o historico. Item sem uso nasce desligado."""
        self.focus_force()
        estilo = dict(tearoff=0, font=("Noto Sans", 13),
                      bg="#fbfbfd", fg="#1d1d1f",
                      activebackground="#0a84ff",
                      activeforeground="white")
        menu = tk.Menu(self, **estilo)
        if indice_hist is not None:
            item = self.historico[indice_hist]
            menu.add_command(
                label="  Usar Resultado",
                command=lambda i=indice_hist: (
                    self.reusar(self.historico[i]),
                    self.desenhar_historico()))
            menu.add_command(
                label="  Copiar Resultado",
                command=lambda i=indice_hist: self._hist_copiar(i))
            menu.add_separator()
            menu.add_command(
                label="  Apagar Conta", foreground="#d70015",
                activeforeground="white",
                command=lambda i=indice_hist: self._hist_apagar(i))
        else:
            try:
                colado = self._numero_colado(self.clipboard_get())
            except Exception:
                colado = None
            menu.add_command(
                label="  Copiar Resultado", accelerator="Ctrl+C",
                state="disabled" if self.valor == "Erro" else "normal",
                command=self.copiar_resultado)
            menu.add_command(
                label="  Colar Número", accelerator="Ctrl+V",
                state="normal" if colado is not None else "disabled",
                command=self.colar_numero)
            menu.add_separator()
            menu.add_command(
                label="  Limpar Entrada" if self.valor != "0"
                else "  Limpar Tudo",
                accelerator="Esc",
                state="normal" if self.valor != "0" or self.expressao
                or self.tokens else "disabled",
                command=lambda: self.pressionar("AC"))
            sub = tk.Menu(menu, **estilo)
            atual = "Programador" if getattr(
                self, "prog_aberto", False) else \
                "Científica" if self.cientifica_aberta else "Básica"
            for nome, atalho, acao in (
                    ("Básica", "Ctrl+1", self._modo_basico),
                    ("Científica", "Ctrl+2",
                     lambda: self.alternar_cientifica(True)),
                    ("Programador", "Ctrl+4",
                     lambda: self.alternar_programador(True))):
                sub.add_command(
                    label="  " + nome + (" (atual)"
                                         if nome == atual else ""),
                    accelerator=atalho,
                    state="disabled" if nome == atual else "normal",
                    command=acao)
            menu.add_cascade(label="  Modo", menu=sub)
            menu.add_command(
                label="  Fechar Converter" if self.converter_aberto
                else "  Converter", accelerator="Ctrl+3",
                command=self.alternar_converter)
            menu.add_command(
                label="  Fechar Histórico" if self.historico_aberto
                else "  Histórico", accelerator="H",
                command=self.alternar_historico)
        menu.add_separator()
        menu.add_command(
            label="  Limpar Histórico", foreground="#d70015",
            activeforeground="white",
            state="normal" if self.historico else "disabled",
            command=self.limpar_historico)
        menu.tk_popup(evento.x_root, evento.y_root)
        return "break"

    def teclado(self, evento):
        mapa = {"Return": "=", "equal": "=", "plus": "+", "minus": "\u2212",
                "asterisk": "\u00d7", "slash": "\u00f7", "Escape": "AC",
                "period": ",", "comma": ",", "percent": "%",
                "parenleft": "(", "parenright": ")",
                "asciicircum": "x\u02b8", "exclam": "x!"}
        # Ctrl (0x4) ou Cmd/Super (0x40) + C/V: copiar/colar, igual
        # ao MacBook. Sem o modificador, c/v nao fazem nada aqui.
        if evento.state & 0x44 and evento.keysym.lower() == "c":
            self.copiar_resultado(); return
        if evento.state & 0x44 and evento.keysym.lower() == "v":
            self.colar_numero(); return
        # Ctrl+2 científica / Ctrl+1 básica, igual ao Cmd+2/Cmd+1
        # da Calculadora do MacBook.
        if evento.state & 0x44 and evento.keysym in ("1", "2"):
            self.alternar_cientifica(abrir=evento.keysym == "2"); return
        if evento.state & 0x44 and evento.keysym == "3":
            self.alternar_converter(); return
        if evento.state & 0x44 and evento.keysym == "4":
            self.alternar_programador(); return
        if evento.state & 0x44:
            return  # outro Ctrl/Cmd+tecla nao vira digito nem "h"
        if getattr(self, "_hist_buscando", False):
            # Digitando na busca do Historico: letra/numero vira
            # busca (nao conta), setas andam, Enter reusa a
            # primeira que casou, Esc limpa/sai.
            if evento.keysym == "Escape":
                if self._hist_busca:
                    self._hist_busca = ""
                else:
                    self._hist_buscando = False
                self.hist_sel = None; self._hist_scroll = 0
                self.desenhar_historico(); return
            if evento.keysym == "BackSpace":
                self._hist_busca = self._hist_busca[:-1]
                self.hist_sel = None; self._hist_scroll = 0
                self.desenhar_historico(); return
            if evento.keysym in ("Return", "KP_Enter"):
                filtrados = self._hist_filtrados()
                alvo = self.hist_sel if self.hist_sel in filtrados \
                    else (filtrados[0] if filtrados else None)
                if alvo is not None:
                    self.hist_sel = alvo
                    self._hist_buscando = False
                    self.reusar(self.historico[alvo])
                    self.desenhar_historico()
                return
            if evento.keysym not in ("Up", "Down", "Home", "End"):
                if evento.char and len(evento.char) == 1 \
                        and evento.char.isprintable():
                    self._hist_busca += evento.char
                    self.hist_sel = None; self._hist_scroll = 0
                    self.desenhar_historico()
                return
        if self.historico_aberto and evento.keysym in (
                "Up", "Down", "Home", "End"):
            filtrados = self._hist_filtrados()
            if not filtrados:
                return
            pos = filtrados.index(self.hist_sel) \
                if self.hist_sel in filtrados else -1
            if evento.keysym == "Down":
                pos = min(pos + 1, len(filtrados) - 1)
            elif evento.keysym == "Up":
                pos = max(pos - 1, 0)
            elif evento.keysym == "Home":
                pos = 0
            else:
                pos = len(filtrados) - 1
            self.hist_sel = filtrados[pos]
            self.desenhar_historico()
        elif (self.historico_aberto and self.hist_sel is not None
              and evento.keysym == "Delete"):
            self._hist_apagar(self.hist_sel)
        elif (self.historico_aberto and self.hist_sel is not None
              and evento.keysym in ("Return", "KP_Enter")):
            # Com uma conta acesa no histórico, Enter reusa o
            # resultado dela no visor (sem seleção, Enter é "=").
            self.reusar(self.historico[self.hist_sel])
        elif getattr(self, "prog_aberto", False) and \
                evento.keysym.lower() in ("a", "b", "c", "d", "e", "f"):
            self.pressionar(evento.keysym.upper())
        elif getattr(self, "prog_aberto", False) and \
                evento.char in ("&", "|", "^", "~", "<", ">"):
            self.pressionar({"&": "AND", "|": "OR", "^": "XOR",
                             "~": "NOT", "<": "<<", ">": ">>"}[evento.char])
        elif evento.keysym in ("h", "H"):
            self.alternar_historico()
        elif evento.char.isdigit():
            # Pelo teclado o botão acende igual ao clique, como na
            # Calculadora do MacBook (antes só o visor mudava).
            self.pressionar(evento.char)
        elif evento.keysym in mapa:
            tecla = mapa[evento.keysym]
            if tecla in self.botoes:
                self.pressionar(tecla)
            else:
                self.tecla(tecla)
        elif evento.char in ("(", ")", "^", "!"):
            tecla = {"(": "(", ")": ")", "^": "x\u02b8",
                     "!": "x!"}[evento.char]
            if tecla in self.botoes:
                self.pressionar(tecla)
            else:
                self.tecla(tecla)
        elif evento.keysym in ("p", "P"):
            self.pressionar("\u03c0")
        elif evento.keysym in ("BackSpace", "Delete"):
            if getattr(self, "prog_aberto", False) \
                    and self.prog_texto:
                self.prog_texto = self.prog_texto[:-1] or None
                self.prog_valor = (int(self.prog_texto, self.prog_base)
                                   if self.prog_texto else 0)
                self._prog_sincronizar(); self.mostrar()
            elif self.ee is not None:
                mantissa, expoente = self.ee
                self.ee = (mantissa, expoente[:-1])
                self.mostrar()
            elif not self.esperando:
                self.valor = self.valor[:-1]
                if self.valor in ("", "-"):
                    self.valor = "0"
                self.mostrar()

if __name__ == "__main__":
    Calculadora().mainloop()
