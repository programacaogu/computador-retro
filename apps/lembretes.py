#!/usr/bin/env python3
"""Lembretes estilo macOS: sidebar com as listas inteligentes
Hoje, Programados, Todos, Sinalizados e Concluidos e as listas Lembretes,
Compras e Trabalho, circulo pra concluir, contadores, campo de novo
lembrete no rodape, limpar concluidos. Embaixo de cada item vai a
data relativa (hoje/amanhã/ontem ou dd/mm, com a hora), vermelha
quando o lembrete pendente já passou, igual ao macOS; concluído fica
cinza e riscado. Busca em pílula no topo da lateral, sem acento
("reuniao" acha "Reunião"), procurando em todas as listas. As setas ↑/↓ movem a seleção
(destacada em azul clarinho), PageUp/PageDown pulam uma página,
Home/End vão pro primeiro/último lembrete (a lista rola pra manter
o selecionado visível) e Espaço conclui/reabre o selecionado,
igual aos Lembretes do MacBook. Ctrl+F vai pra busca, Ctrl+N pro
campo de novo lembrete e Ctrl+D duplica o selecionado (o
⌘F/⌘N/⌘D do MacBook), com a cópia pendente, datada de agora e já
selecionada; Esc na busca limpa e
volta o placeholder "Buscar" sem fechar nada. A bandeira
desenhada no fim de cada linha (ou Ctrl+Shift+F no selecionado)
sinaliza o lembrete: ele aparece em Sinalizados, de qualquer
lista, e o campo sinalizado fica guardado no lembretes.json;
Concluidos junta os feitos de todas as listas. Programados
junta os lembretes com data de todas as listas, agrupados em
Atrasados, Hoje, Amanha, Proximos 7 dias, Depois e Concluidos,
ordenados pela data, igual aos Lembretes do MacBook. Digitando na busca ou
no campo de novo lembrete, as outras teclas continuam sendo do texto. O
lembretes.json antigo (lista de textos) continua valendo: vira
itens da lista Lembretes. Adicionar Lista no rodape da lateral
cria lista de verdade com nome e cor (listas-lembretes.json),
igual ao MacBook: ela entra na lateral com contador, recebe
lembretes novos, aparece na busca/Todos e o botao direito nela
apaga a lista mandando os lembretes pra lista Lembretes. O circulo
"i" no fim da linha (ou Ctrl+I no selecionado, ou duplo clique)
abre a folha de Detalhes igual a do MacBook: titulo, notas, data e
hora, prioridade (Nenhuma/!/!!/!!!, mostrada em laranja antes do
texto e ordenando os pendentes), lista e sinalizado, tudo salvo no
lembretes.json; a primeira linha das notas aparece embaixo do
lembrete junto da data e a busca tambem procura nas notas. O botão
direito num lembrete seleciona ele e abre o menu igual ao do
MacBook: Concluir/Reabrir, Sinalizar, Adiar para (Amanhã, Próxima
Semana ou Remover Data), Prioridade, Mover para Lista, Duplicar,
Detalhes e Apagar em vermelho (Ctrl+Backspace no selecionado, fora
dos campos de texto, igual ao Cmd+Delete do MacBook); adiar um
concluído reabre ele, e tudo fica salvo no lembretes.json. Com a
janela aberta, ela vigia o arquivo a cada 2 s: lembrete criado,
concluído ou apagado pelo iPhone (Ponte iPhone, com o interruptor
próprio ligado nos Ajustes) aparece aqui sozinho, sem reabrir o
app — só espera se a folha de Detalhes estiver aberta."""
import datetime, json, os, sys, tkinter as tk, unicodedata
from tkinter import font as tkfont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from macbook import tema_tk, semaforo
except Exception:
    tema_tk=lambda r: r
    semaforo=None
from liquid import BotaoIconeVidro, BotaoPilula, LinhaLateral, _rr

ARQUIVO = os.path.expanduser("~/.config/computador-retro/lembretes.json")
ARQUIVO_LISTAS = os.path.expanduser(
    "~/.config/computador-retro/listas-lembretes.json")
CORES_LISTA = ["#ff3b30", "#ff9500", "#ffcc00", "#30d158",
               "#64d2ff", "#0a84ff", "#bf5af2", "#ff6482"]
LISTAS = [("Hoje", "H", "#0a84ff"),
          ("Programados", "P", "#ff3b30"),
          ("Todos", "T", "#5e5ce6"),
          ("Sinalizados", "S", "#ff9500"),
          ("Concluídos", "C", "#8e8e93"),
          ("Lembretes", "L", "#ff9f0a"), ("Compras", "C", "#30d158"),
          ("Trabalho", "T", "#bf5af2")]
INTELIGENTES = ("Hoje", "Programados", "Todos", "Sinalizados",
                "Concluídos")


def secao_programado(item, hoje=None):
    """(ordem, titulo) da secao do item em Programados, igual ao
    MacBook: atrasado pendente primeiro, depois hoje, amanha,
    proximos 7 dias, depois, e concluidos no fim."""
    if item.get("feito"):
        return 5, "Concluídos"
    try:
        quando = datetime.datetime.fromisoformat(
            item.get("data", "")).date()
    except Exception:
        return 4, "Depois"
    dias = (quando - (hoje or datetime.date.today())).days
    if dias < 0:
        return 0, "Atrasados"
    if dias == 0:
        return 1, "Hoje"
    if dias == 1:
        return 2, "Amanhã"
    if dias <= 7:
        return 3, "Próximos 7 dias"
    return 4, "Depois"


def carregar():
    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            dados = json.load(f)
    except Exception:
        return []
    itens = []
    for item in dados if isinstance(dados, list) else []:
        if isinstance(item, str):  # formato antigo
            itens.append({"texto": item, "feito": False,
                          "lista": "Lembretes",
                          "data": datetime.datetime.now().isoformat(
                              timespec="seconds")})
        elif isinstance(item, dict) and item.get("texto"):
            itens.append({"texto": item["texto"],
                          "feito": bool(item.get("feito")),
                          "lista": item.get("lista", "Lembretes"),
                          "data": item.get("data", ""),
                          "sinalizado": bool(item.get("sinalizado")),
                          "notas": str(item.get("notas", "")),
                          "prioridade": max(0, min(3, int(
                              item.get("prioridade") or 0)
                              if str(item.get("prioridade") or 0)
                              .isdigit() else 0))})
    return itens


def formatar_data(item, agora=None):
    """(texto, cor) da linha de data embaixo do lembrete, estilo macOS:
    'hoje às 14:00', 'amanhã às 09:30', 'ontem às 18:00' ou
    '20/12 às 10:00'; vermelha se pendente e já passou, cinza senão.
    Sem data legível, devolve ('', cinza) e a linha nem aparece."""
    try:
        quando = datetime.datetime.fromisoformat(item.get("data", ""))
    except Exception:
        return "", "#8e8e93"
    agora = agora or datetime.datetime.now()
    dias = (quando.date() - agora.date()).days
    if dias == 0:
        rotulo = "hoje"
    elif dias == 1:
        rotulo = "amanhã"
    elif dias == -1:
        rotulo = "ontem"
    else:
        rotulo = quando.strftime("%d/%m")
    texto = f"{rotulo} às {quando:%H:%M}"
    atrasado = not item.get("feito") and quando < agora
    return texto, "#ff3b30" if atrasado else "#8e8e93"


def sem_acento(texto):
    """Minúsculas sem acento, pra busca igual à do macOS:
    'reuniao' acha 'Reunião' e 'cassia' acha 'Cássia'."""
    return "".join(c for c in unicodedata.normalize("NFKD", str(texto))
                   if not unicodedata.combining(c)).lower()


def salvar(itens):
    os.makedirs(os.path.dirname(ARQUIVO), exist_ok=True)
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(itens, f, ensure_ascii=False, indent=2)


def carregar_listas():
    """Listas criadas pelo usuario (nome+cor), sem repetir as de
    fabrica nem as inteligentes."""
    try:
        with open(ARQUIVO_LISTAS, encoding="utf-8") as f:
            dados = json.load(f)
    except Exception:
        return []
    fixas = {n for n, _i, _c in LISTAS}
    vistas, listas = set(), []
    for item in dados if isinstance(dados, list) else []:
        if not isinstance(item, dict):
            continue
        nome = str(item.get("nome", "")).strip()[:40]
        cor = str(item.get("cor", ""))
        if not nome or nome in fixas or sem_acento(nome) in vistas:
            continue
        if cor not in CORES_LISTA:
            cor = "#ff6482"
        vistas.add(sem_acento(nome))
        listas.append({"nome": nome, "cor": cor})
    return listas


def salvar_listas(listas):
    os.makedirs(os.path.dirname(ARQUIVO_LISTAS), exist_ok=True)
    with open(ARQUIVO_LISTAS, "w", encoding="utf-8") as f:
        json.dump(listas, f, ensure_ascii=False, indent=2)

# ---- desenho suave (imagem 4x reduzida), igual ao MacBook ----
_CACHE_IMG = {}


def _rgb(cor):
    if cor == "white":
        return (255, 255, 255)
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))


def _fonte(peso, tam, E=4):
    from PIL import ImageFont
    arq = {"regular": "NotoSans-Regular.ttf",
           "semibold": "NotoSans-SemiBold.ttf",
           "bold": "NotoSans-Bold.ttf"}[peso]
    try:
        return ImageFont.truetype(
            "/usr/share/fonts/truetype/noto/" + arq, round(tam * E))
    except Exception:
        return None


def _gradiente(im, caixa, raio, topo, base, E=4):
    """Retangulo arredondado com gradiente vertical delicado."""
    from PIL import Image, ImageDraw
    masc = Image.new("L", im.size, 0)
    ImageDraw.Draw(masc).rounded_rectangle(
        [c * E for c in caixa], radius=raio * E, fill=255)
    grad = Image.new("RGB", im.size)
    gd = ImageDraw.Draw(grad)
    y0, y1 = caixa[1] * E, caixa[3] * E
    for y in range(im.height):
        t = max(0.0, min(1.0, (y - y0) / max(y1 - y0, 1)))
        gd.line([(0, y), (im.width, y)], fill=tuple(
            round(topo[i] + (base[i] - topo[i]) * t) for i in range(3)))
    im.paste(grad, (0, 0), masc)


def _texto(d, x, y_centro, texto, fonte, cor, E=4, ancora="w"):
    caixa = d.textbbox((0, 0), texto, font=fonte)
    larg = caixa[2] - caixa[0]
    if ancora == "e":
        x = x - larg / E
    d.text((x * E - caixa[0],
            y_centro * E - (caixa[3] - caixa[1]) / 2 - caixa[1]),
           texto, font=fonte, fill=cor)
    return larg / E


def _glifo_lista(d, nome, cx, cy, E=4):
    """Glifo branco desenhado a mao no tile colorido da lateral
    (calendario/lista/sacola/maleta), sem emoji nem inicial."""
    branco = (255, 255, 255, 255)
    def linha(pts, larg=1.7):
        d.line([(x * E, y * E) for x, y in pts], fill=branco,
               width=round(larg * E), joint="curve")
    if nome == "Hoje":  # calendario
        d.rounded_rectangle([(cx - 6.5) * E, (cy - 5.5) * E,
                             (cx + 6.5) * E, (cy + 6.5) * E],
                            radius=2 * E, outline=branco,
                            width=round(1.7 * E))
        linha([(cx - 6.5, cy - 1.5), (cx + 6.5, cy - 1.5)], 1.5)
        linha([(cx - 3.5, cy - 8), (cx - 3.5, cy - 4)], 1.9)
        linha([(cx + 3.5, cy - 8), (cx + 3.5, cy - 4)], 1.9)
        d.ellipse([(cx - 1.4) * E, (cy + 1.2) * E,
                   (cx + 1.4) * E, (cy + 4) * E], fill=branco)
    elif nome == "Programados":  # calendario com relogio
        d.rounded_rectangle([(cx - 7) * E, (cy - 6) * E,
                             (cx + 5) * E, (cy + 6) * E],
                            radius=2 * E, outline=branco,
                            width=round(1.7 * E))
        linha([(cx - 7, cy - 2), (cx + 5, cy - 2)], 1.5)
        linha([(cx - 4, cy - 8.5), (cx - 4, cy - 4.5)], 1.9)
        linha([(cx + 2, cy - 8.5), (cx + 2, cy - 4.5)], 1.9)
        d.ellipse([(cx + 0.5) * E, (cy + 0.5) * E,
                   (cx + 8) * E, (cy + 8) * E], fill=branco)
        vermelho = (255, 59, 48, 255)
        d.line([(cx + 4.25) * E, (cy + 2.2) * E,
                (cx + 4.25) * E, (cy + 4.25) * E],
               fill=vermelho, width=round(1.4 * E))
        d.line([(cx + 4.25) * E, (cy + 4.25) * E,
                (cx + 6) * E, (cy + 5.2) * E],
               fill=vermelho, width=round(1.4 * E))
    elif nome == "Sinalizados":  # bandeira
        linha([(cx - 4.5, cy - 7.5), (cx - 4.5, cy + 7.5)], 1.9)
        d.polygon([(x * E, y * E) for x, y in
                   [(cx - 4.5, cy - 7.5), (cx + 6, cy - 4),
                    (cx - 4.5, cy - 0.5)]], fill=branco)
    elif nome == "Concluídos":  # visto em circulo
        d.ellipse([(cx - 7) * E, (cy - 7) * E, (cx + 7) * E,
                   (cy + 7) * E], outline=branco,
                  width=round(1.8 * E))
        linha([(cx - 3.5, cy + 0.5), (cx - 1, cy + 3),
               (cx + 3.8, cy - 3.2)], 1.9)
    elif nome == "Compras":  # sacola
        linha([(cx - 5.5, cy - 3), (cx + 5.5, cy - 3),
               (cx + 4.5, cy + 7), (cx - 4.5, cy + 7),
               (cx - 5.5, cy - 3)])
        d.arc([(cx - 3) * E, (cy - 7.5) * E, (cx + 3) * E,
               (cy - 1) * E], 180, 360, fill=branco,
              width=round(1.7 * E))
    elif nome == "Trabalho":  # maleta
        d.rounded_rectangle([(cx - 7) * E, (cy - 3.5) * E,
                             (cx + 7) * E, (cy + 6.5) * E],
                            radius=2 * E, outline=branco,
                            width=round(1.7 * E))
        linha([(cx - 3, cy - 3.5), (cx - 3, cy - 6.5),
               (cx + 3, cy - 6.5), (cx + 3, cy - 3.5)], 1.6)
        linha([(cx - 7, cy + 1), (cx + 7, cy + 1)], 1.5)
    else:  # lista com marcadores (Todos/Lembretes)
        for dy in (-5, 0, 5):
            d.ellipse([(cx - 7) * E, (cy + dy - 1.3) * E,
                       (cx - 4.4) * E, (cy + dy + 1.3) * E],
                      fill=branco)
            linha([(cx - 1.5, cy + dy), (cx + 7, cy + dy)], 1.9)


class LinhaLista(tk.Canvas):
    """Linha da lateral em imagem 4x: tile colorido com glifo
    desenhado, selecao em gradiente com fio de luz, hover leve,
    nome semibold so no selecionado e contador suave."""

    def __init__(self, pai, fundo, nome, cor, contador,
                 selecionada, comando, comando_direito=None):
        super().__init__(pai, height=40, bg=fundo,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.nome, self.cor, self.contador = nome, cor, contador
        self.selecionada, self.comando, self.fundo =             selecionada, comando, fundo
        self.bind("<Configure>", lambda e: self._desenhar())
        self.bind("<Button-1>", lambda e: self.comando())
        if comando_direito is not None:
            self.bind("<Button-3>", lambda e: comando_direito())
        self.bind("<Enter>", lambda e: self._desenhar(hover=True))
        self.bind("<Leave>", lambda e: self._desenhar())

    def selecionar(self, valor):
        self.selecionada = bool(valor)
        self._desenhar()

    def _desenhar(self, hover=False):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 90:
            return
        hover = hover and not self.selecionada
        chave = ("lateral", w, self.nome, self.contador,
                 self.selecionada, hover)
        foto = _CACHE_IMG.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            im = Image.new("RGB", (w * E, h * E), _rgb(self.fundo))
            if self.selecionada or hover:
                topo, base = ((233, 233, 241), (220, 220, 231)) \
                    if self.selecionada else \
                    ((239, 239, 246), (233, 233, 241))
                _gradiente(im, (2, 2, w - 2, h - 2), 9, topo, base, E)
                d = ImageDraw.Draw(im, "RGBA")
                d.line([(12 * E, 2.6 * E), ((w - 12) * E, 2.6 * E)],
                       fill=(255, 255, 255, 170), width=E)
            # tile colorido com gradiente e glifo desenhado
            cor = _rgb(self.cor)
            claro = tuple(min(255, round(c + (255 - c) * 0.28))
                          for c in cor)
            _gradiente(im, (12, 7, 38, 33), 7, claro, cor, E)
            d = ImageDraw.Draw(im, "RGBA")
            d.line([(18 * E, 7.6 * E), (32 * E, 7.6 * E)],
                   fill=(255, 255, 255, 120), width=E)
            _glifo_lista(d, self.nome, 25, 20, E)
            fnt_c = _fonte("regular", 13.5, E)
            larg_c = (d.textlength(str(self.contador), font=fnt_c) / E
                      if fnt_c is not None else 10)
            fnt = _fonte("semibold" if self.selecionada
                         else "regular", 15.5, E)
            if fnt is not None:
                nome = self.nome
                limite = w - 48 - larg_c - 24
                if d.textlength(nome, font=fnt) / E > limite:
                    while nome and d.textlength(
                            nome + "\u2026", font=fnt) / E > limite:
                        nome = nome[:-1].rstrip()
                    nome += "\u2026"
                _texto(d, 48, h / 2, nome, fnt, (29, 29, 31), E)
            if fnt_c is not None:
                _texto(d, w - 14, h / 2, str(self.contador), fnt_c,
                       (152, 152, 159), E, ancora="e")
            foto = ImageTk.PhotoImage(im.resize((w, h), Image.LANCZOS))
            _CACHE_IMG[chave] = foto
        self._foto = foto
        self.create_image(0, 0, anchor="nw", image=foto)

class RotuloLembretes(tk.Canvas):
    """Texto de cabecalho/rodape em imagem 4x reduzida (antes Label
    Tk serrilhado), com reticencias medidas e alinhamento."""
    def __init__(self, pai, fundo, texto="", peso="regular", tam=15,
                 cor="#1d1d1f", altura=24, alinhamento="w",
                 espacamento=21):
        super().__init__(pai, height=altura, bg=fundo,
                         highlightthickness=0, bd=0, cursor="arrow")
        self.fundo, self.texto, self.peso = fundo, texto, peso
        self.tam, self.cor, self.alinhamento = tam, cor, alinhamento
        self.espacamento = espacamento
        self.bind("<Configure>", lambda e: self._desenhar())
    def config(self, **kw):
        if "text" in kw: self.texto = kw.pop("text")
        if "fg" in kw: self.cor = kw.pop("fg")
        if kw: super().config(**kw)
        self._desenhar()
    configure = config
    def _desenhar(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 30: return
        chave = ("rotulo", w, h, self.texto, self.peso, self.tam,
                 self.cor, self.fundo, self.alinhamento)
        foto = _CACHE_IMG.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            im = Image.new("RGB", (w*E, h*E), _rgb(self.fundo))
            d = ImageDraw.Draw(im, "RGBA")
            fnt = _fonte(self.peso, self.tam, E)
            if fnt is not None:
                linhas = self.texto.split("\n")
                y = h/2 - self.espacamento*(len(linhas)-1)/2
                for linha in linhas:
                    t = linha
                    while t and d.textlength(t+"\u2026", font=fnt)/E > w-4:
                        t = t[:-1].rstrip()
                    if t != linha: t += "\u2026"
                    if self.alinhamento == "c":
                        larg = d.textlength(t, font=fnt)/E
                        _texto(d, (w-larg)/2, y, t, fnt, _rgb(self.cor), E)
                    else:
                        _texto(d, 0, y, t, fnt, _rgb(self.cor), E)
                    y += self.espacamento
            foto = ImageTk.PhotoImage(im.resize((w,h), Image.LANCZOS))
            _CACHE_IMG[chave] = foto
        self._foto = foto
        self.create_image(0,0,anchor="nw",image=foto)


class BotaoSuave(tk.Canvas):
    """Pilula/circulo em imagem 4x: gradiente, sombra desfocada,
    fio de luz, hover que clareia e glifo + desenhado."""
    def __init__(self, pai, fundo, texto, comando, circulo=False,
                 largura=176, destaque=False):
        super().__init__(pai, width=40 if circulo else largura,
                         height=40 if circulo else 38, bg=fundo,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.fundo, self.texto, self.comando = fundo, texto, comando
        self.circulo = circulo
        # destaque: o botao principal da folha (Salvar/Criar) em
        # azul, igual ao botao padrao do MacBook
        self.destaque = destaque
        self.bind("<Configure>", lambda e: self._desenhar())
        self.bind("<Enter>", lambda e: self._desenhar(True))
        self.bind("<Leave>", lambda e: self._desenhar())
        self.bind("<Button-1>", lambda e: self.comando())
    def _desenhar(self, hover=False):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 30: return
        chave = ("botao-suave", w, h, self.texto, self.circulo, hover,
                 self.destaque)
        foto = _CACHE_IMG.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
            E = 4
            im = Image.new("RGB", (w*E,h*E), _rgb(self.fundo))
            sombra = Image.new("RGBA", im.size, (0,0,0,0))
            sd = ImageDraw.Draw(sombra)
            caixa = (3,3,w-3,h-4) if self.circulo else (2,2,w-2,h-5)
            raio = (h-7)//2 if self.circulo else 17
            sd.rounded_rectangle([c*E for c in
                (caixa[0],caixa[1]+2,caixa[2],caixa[3]+2)],
                radius=raio*E, fill=(0,0,0,52 if self.circulo else 34))
            im.paste(Image.alpha_composite(
                im.convert("RGBA"),
                sombra.filter(ImageFilter.GaussianBlur(2.2*E))
                ).convert("RGB"), (0,0))
            if self.circulo:
                topo, base = ((255,183,77),(255,149,0)) if not hover \
                    else ((255,196,105),(255,163,26))
            elif self.destaque:
                topo, base = ((64,156,255),(10,132,255)) if not hover \
                    else ((92,170,255),(38,145,255))
            else:
                topo, base = ((255,255,255),(240,240,245)) if not hover \
                    else ((255,255,255),(246,246,250))
            _gradiente(im, caixa, raio, topo, base, E)
            d = ImageDraw.Draw(im, "RGBA")
            d.rounded_rectangle([caixa[0]*E,caixa[1]*E,caixa[2]*E-1,
                                 caixa[3]*E-1], radius=raio*E,
                                outline=(0,0,0,20), width=E)
            d.line([((caixa[0]+raio)*E,(caixa[1]+0.7)*E),
                    ((caixa[2]-raio)*E,(caixa[1]+0.7)*E)],
                   fill=(255,255,255,190), width=E)
            if self.circulo:
                cx, cy = w/2, (caixa[1]+caixa[3])/2
                for pts in ([(cx-6,cy),(cx+6,cy)],[(cx,cy-6),(cx,cy+6)]):
                    d.line([(x*E,y*E) for x,y in pts],
                           fill=(255,255,255,255), width=round(2.4*E))
            else:
                fnt = _fonte("semibold", 15, E)
                if fnt is not None:
                    larg = d.textlength(self.texto, font=fnt)/E
                    _texto(d,(w-larg)/2,(caixa[1]+caixa[3])/2,
                           self.texto,fnt,
                           (255,255,255) if self.destaque
                           else (29,29,31),E)
            foto = ImageTk.PhotoImage(im.resize((w,h), Image.LANCZOS))
            _CACHE_IMG[chave] = foto
        self._foto = foto
        self.create_image(0,0,anchor="nw",image=foto)


def _campo_arredondado(pai, fundo, altura=40, fonte=14,
                       multilinha=False):
    """Campo de folha (Detalhes/Nova Lista) com cantos arredondados
    de verdade: fundo em imagem 4x com gradiente delicado, fio de
    luz no topo e anel azul suave com foco, igual ao MacBook —
    antes era um retangulo cinza quadrado. Devolve o Entry/Text;
    quem chama empacota com .moldura (o Canvas de tras)."""
    moldura = tk.Canvas(pai, height=altura, bg=fundo,
                        highlightthickness=0, bd=0, cursor="xterm")
    if multilinha:
        campo = tk.Text(moldura, font=("Noto Sans", fonte),
                        relief="flat", bg="#ededf2", fg="#1d1d1f",
                        insertbackground="#1d1d1f",
                        highlightthickness=0, bd=0, wrap="word",
                        padx=2, pady=2, cursor="xterm")
    else:
        campo = tk.Entry(moldura, font=("Noto Sans", fonte),
                         relief="flat", bg="#ededf2", fg="#1d1d1f",
                         insertbackground="#1d1d1f",
                         highlightthickness=0, bd=0, cursor="xterm")
    jan = moldura.create_window(14, altura / 2, window=campo,
                                anchor="w", height=altura - 14)
    estado = {"foco": False, "erro": False}

    def desenhar(e=None):
        w = moldura.winfo_width()
        if w < 80:
            return
        chave = ("campo-folha", w, altura, fundo, estado["foco"],
                 estado["erro"])
        foto = _CACHE_IMG.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            im = Image.new("RGB", (w * E, altura * E), _rgb(fundo))
            # gradiente bem raso: o retangulo do campo (cor do
            # centro) nao pode marcar costura sobre a moldura
            topo, base = ((255, 255, 255), (252, 252, 255)) \
                if estado["foco"] else \
                ((253, 240, 240), (250, 233, 233)) \
                if estado["erro"] else \
                ((239, 239, 244), (236, 236, 241))
            _gradiente(im, (1, 1, w - 1, altura - 1), 12,
                       topo, base, E)
            d = ImageDraw.Draw(im, "RGBA")
            d.rounded_rectangle(
                [1 * E, 1 * E, (w - 1) * E - 1, (altura - 1) * E - 1],
                radius=12 * E,
                outline=(255, 59, 48, 170) if estado["erro"]
                else (10, 132, 255, 150) if estado["foco"]
                else (0, 0, 0, 16), width=E)
            d.line([(16 * E, 1.7 * E), ((w - 16) * E, 1.7 * E)],
                   fill=(255, 255, 255, 190), width=E)
            foto = ImageTk.PhotoImage(
                im.resize((w, altura), Image.LANCZOS))
            _CACHE_IMG[chave] = foto
        moldura._foto = foto
        moldura.delete("fundo")
        moldura.create_image(0, 0, anchor="nw", image=foto,
                             tags="fundo")
        moldura.tag_lower("fundo")
        moldura.itemconfigure(jan, width=max(10, w - 28))

    def _foco(valor):
        estado["foco"] = valor
        campo.config(bg="#fdfdff" if valor else
                     "#fbf0f0" if estado["erro"] else "#ededf2")
        desenhar()

    def _marcar_erro(valor=True):
        # anel vermelho no campo que errou, igual ao MacBook;
        # some sozinho quando a pessoa volta a digitar nele
        estado["erro"] = bool(valor)
        campo.config(bg="#fdfdff" if estado["foco"] else
                     "#fbf0f0" if estado["erro"] else "#ededf2")
        desenhar()

    def _focar_campo(_e=None):
        try:
            campo.winfo_toplevel().focus_force()
        except Exception:
            pass
        campo.focus_set()
        campo.after(10, campo.focus_force)

    moldura.bind("<Configure>", desenhar)
    # clicar na moldura ou no campo foca de verdade (sem gerenciador
    # de janelas o clique nao dava foco e o texto digitado caia na
    # lista de tras, onde Espaco conclui lembrete)
    moldura.bind("<Button-1>", _focar_campo)
    campo.bind("<Button-1>", _focar_campo, add="+")
    campo.focar = _focar_campo
    campo.marcar_erro = _marcar_erro
    campo.bind("<KeyRelease>",
               lambda e: estado["erro"] and e.keysym not in
               ("Return", "KP_Enter", "Escape")
               and _marcar_erro(False),
               add="+")
    campo.bind("<FocusIn>", lambda e: _foco(True), add="+")
    campo.bind("<FocusOut>", lambda e: _foco(False), add="+")
    campo.moldura = moldura
    return campo


def _cabecalho_secao(pai, titulo, contagem):
    """Cabecalho de secao dos Programados em imagem 4x: titulo
    semibold (vermelho nos Atrasados, cinza nos Concluidos) e
    contagem suave a direita, igual aos Lembretes do MacBook."""
    tela = tk.Canvas(pai, height=36, bg="white",
                     highlightthickness=0, bd=0, cursor="arrow")
    tela.pack(fill="x", padx=10, pady=(6, 0))
    def desenhar(e=None):
        w = tela.winfo_width()
        if w < 200:
            return
        chave = ("secao", w, titulo, contagem)
        foto = _CACHE_IMG.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageTk
            E, h = 4, 36
            im = Image.new("RGB", (w * E, h * E), (255, 255, 255))
            d = ImageDraw.Draw(im, "RGBA")
            cor = ((255, 59, 48) if titulo == "Atrasados" else
                   (142, 142, 147) if titulo == "Concluídos" else
                   (29, 29, 31))
            fnt = _fonte("semibold", 16.5, E)
            if fnt is not None:
                _texto(d, 16, h / 2, titulo, fnt, cor, E)
            fnt_c = _fonte("regular", 13.5, E)
            if fnt_c is not None:
                _texto(d, w - 16, h / 2, str(contagem), fnt_c,
                       (174, 174, 178), E, ancora="e")
            foto = ImageTk.PhotoImage(im.resize((w, h), Image.LANCZOS))
            _CACHE_IMG[chave] = foto
        tela._foto = foto
        tela.delete("all")
        tela.create_image(0, 0, anchor="nw", image=foto)
    tela.bind("<Configure>", desenhar)
    return tela


def _vazio_lembretes(pai, buscando, termo):
    """Estado vazio desenhado: cartao com circulo/visto e linhas."""
    tela = tk.Canvas(pai, height=240, bg="white",
                     highlightthickness=0, bd=0, cursor="arrow")
    tela.pack(fill="x", padx=10, pady=18)
    def desenhar(e=None):
        w = tela.winfo_width()
        if w < 240: return
        titulo = "Nenhum lembrete encontrado" if buscando else "Nada por aqui"
        sub = (f"Nenhum resultado para \u201c{termo}\u201d."
               if buscando else
               "Escreva em Novo lembrete pra adicionar o primeiro.")
        chave = ("vazio", w, titulo, sub)
        foto = _CACHE_IMG.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageFilter, ImageTk
            E, h = 4, 240
            im = Image.new("RGB",(w*E,h*E),(255,255,255))
            cx = w/2
            sombra = Image.new("RGBA",im.size,(0,0,0,0))
            ImageDraw.Draw(sombra).rounded_rectangle(
                [(cx-52)*E,34*E,(cx+52)*E,140*E],radius=24*E,
                fill=(0,0,0,30))
            im.paste(Image.alpha_composite(im.convert("RGBA"),
                sombra.filter(ImageFilter.GaussianBlur(3*E))
                ).convert("RGB"),(0,0))
            _gradiente(im,(cx-52,30,cx+52,136),24,
                       (255,251,244),(255,243,224),E)
            d = ImageDraw.Draw(im,"RGBA")
            d.rounded_rectangle([(cx-52)*E,30*E,(cx+52)*E-1,136*E-1],
                radius=24*E,outline=(255,149,0,55),width=E)
            d.line([(cx-28)*E,30.7*E,(cx+28)*E,30.7*E],
                   fill=(255,255,255,210),width=E)
            # circulo laranja com visto e linhas de lista
            masc = Image.new("L",im.size,0)
            ImageDraw.Draw(masc).ellipse(
                [(cx-38)*E,52*E,(cx-6)*E,84*E],fill=255)
            grad = Image.new("RGB",im.size); gd=ImageDraw.Draw(grad)
            for y in range(im.height):
                t=max(0.0,min(1.0,(y/E-52)/32))
                gd.line([(0,y),(im.width,y)],fill=tuple(round(
                    (255,183,77)[i]+((255,149,0)[i]-(255,183,77)[i])*t)
                    for i in range(3)))
            im.paste(grad,(0,0),masc); d=ImageDraw.Draw(im,"RGBA")
            d.line([(x*E,y*E) for x,y in
                    [(cx-29,68.5),(cx-23,74.5),(cx-14,61.5)]],
                   fill=(255,255,255,255),width=round(3.2*E),
                   joint="curve")
            for yy,larg in ((58,34),(72,26)):
                d.line([(cx+6)*E,yy*E,(cx+6+larg)*E,yy*E],
                       fill=(214,178,128,255),width=round(5*E))
            for yy,larg in ((102,64),(118,46)):
                d.line([(cx-38)*E,yy*E,(cx-38+larg)*E,yy*E],
                       fill=(232,205,168,255),width=round(5*E))
            for texto,peso,tam,cor,y in (
                    (titulo,"semibold",19,(99,99,104),168),
                    (sub,"regular",14.5,(154,154,160),196)):
                fnt=_fonte(peso,tam,E)
                if fnt is not None:
                    t=texto
                    while t and d.textlength(t+"\u2026",font=fnt)/E>w-60:
                        t=t[:-1].rstrip()
                    if t!=texto: t+="\u2026"
                    larg=d.textlength(t,font=fnt)/E
                    _texto(d,(w-larg)/2,y,t,fnt,cor,E)
            foto=ImageTk.PhotoImage(im.resize((w,h),Image.LANCZOS))
            _CACHE_IMG[chave]=foto
        tela._foto=foto; tela.delete("all")
        tela.create_image(0,0,anchor="nw",image=foto)
    tela.bind("<Configure>", desenhar)
    return tela


def _separador(pai):
    """Fio entre lembretes com fade nas pontas, alinhado ao texto."""
    tela = tk.Canvas(pai, height=3, bg="white",
                     highlightthickness=0, bd=0, cursor="arrow")
    tela.pack(fill="x", padx=(64,18))
    def desenhar(e=None):
        w=tela.winfo_width()
        if w<80: return
        chave=("separador",w); foto=_CACHE_IMG.get(chave)
        if foto is None:
            from PIL import Image, ImageTk
            E=4; im=Image.new("RGB",(w*E,3*E),(255,255,255))
            px=im.load()
            for x in range(w*E):
                t=x/(w*E); alfa=min(1.0,t/0.06,(1-t)/0.06)
                cor=tuple(round(255+(241-255)*alfa) for _ in range(3))
                for y in range(E,2*E): px[x,y]=cor
            foto=ImageTk.PhotoImage(im.resize((w,3),Image.LANCZOS))
            _CACHE_IMG[chave]=foto
        tela._foto=foto; tela.delete("all")
        tela.create_image(0,0,anchor="nw",image=foto)
    tela.bind("<Configure>",desenhar)
    return tela



def main():
    itens = carregar()
    listas_extra = carregar_listas()
    estado = {"lista": "Hoje", "busca": "", "sel": 0}

    def todas_listas():
        return LISTAS + [(l["nome"], "", l["cor"])
                         for l in listas_extra]

    def cor_de(nome):
        return dict((n, c) for n, _i, c in todas_listas()).get(
            nome, "#ff9f0a")
    janela = tema_tk(tk.Tk(className="liquid-lembretes"))
    janela.title("Lembretes")
    # abre centralizada, abaixo da barra de menus, igual a app de MacBook
    x = max(0, (janela.winfo_screenwidth() - 860) // 2)
    y = max(40, (janela.winfo_screenheight() - 670) // 2)
    janela.geometry(f"860x670+{x}+{y}")
    janela.minsize(640, 460)
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(janela, w=860, h=670)
    except Exception:
        pass
    janela.resizable(True, True)  # semaforo: verde de maximizar ativo
    # seta no fundo (sem cursor definido virava o X do X11 sobre a
    # janela toda); maozinha so no clicavel, texto nos campos
    janela.configure(bg="#f2f2f7", cursor="arrow")
    LADO, FUNDO = "#f1f1f6", "#f2f2f7"
    corpo = tk.Frame(janela, bg=FUNDO, cursor="arrow")
    corpo.pack(fill="both", expand=True)

    lado = tk.Frame(corpo, bg=LADO, width=228, cursor="arrow")
    lado.pack(side="left", fill="y"); lado.pack_propagate(False)
    # semaforo MacBook no topo da lateral (fechar/minimizar/zoom),
    # igual ao dos Ajustes e das outras janelas do sistema
    if semaforo is not None:
        def _zoom():
            from macbook import alternar_zoom
            alternar_zoom(janela)
        semaforo(lado, LADO, ao_fechar=janela.destroy,
                 ao_minimizar=janela.iconify,
                 ao_maximizar=_zoom).pack(anchor="w", padx=14,
                                          pady=(14, 2))
    RotuloLembretes(lado, LADO, "Lembretes", "bold", 27,
                    "#1d1d1f", altura=38).pack(
                        fill="x", padx=18, pady=(6, 10))
    # Busca em pílula no topo da lateral, igual aos Lembretes do
    # macOS: filtra ao digitar, sem acento, em todas as listas.
    # Pilula desenhada de verdade (campo_busca), nao retangulo cinza.
    from liquid import campo_busca as _campo_busca
    _caixa_busca, busca = _campo_busca(lado, LADO, "Buscar")
    _caixa_busca.pack(fill="x", padx=14, pady=(0, 12))
    area_listas = tk.Frame(lado, bg=LADO, cursor="arrow")
    area_listas.pack(fill="both", expand=True)
    tela_lado = tk.Canvas(area_listas, bg=LADO,
                          highlightthickness=0, bd=0, cursor="arrow")
    tela_lado.pack(fill="both", expand=True)
    caixa_listas = tk.Frame(tela_lado, bg=LADO, cursor="arrow")
    _jan_lado = tela_lado.create_window(0, 0, window=caixa_listas,
                                        anchor="nw", width=228)
    # thumb discreto por cima da area (item desenhado no Canvas
    # ficaria atras da janela embutida das listas)
    _thumb_lado = tk.Canvas(area_listas, width=5, bg=LADO,
                            highlightthickness=0, bd=0,
                            cursor="arrow")

    def _atualizar_thumb_lado(_e=None):
        tela_lado.update_idletasks()
        total = max(1, caixa_listas.winfo_reqheight())
        visivel = max(1, tela_lado.winfo_height())
        if total <= visivel or visivel < 60:
            _thumb_lado.place_forget()
            return
        topo, base = tela_lado.yview()
        y0 = 4 + topo * (visivel - 8)
        altura_thumb = max(28, (base - topo) * (visivel - 8))
        _thumb_lado.place(x=220, y=y0, width=5, height=altura_thumb)
        _thumb_lado.delete("all")
        _thumb_lado.create_rectangle(
            0, 2, 4, altura_thumb - 2, fill="#c7c7cc", outline="")
        _thumb_lado.create_oval(0, 0, 4, 5, fill="#c7c7cc",
                                outline="")
        _thumb_lado.create_oval(0, altura_thumb - 5, 4,
                                altura_thumb, fill="#c7c7cc",
                                outline="")
        tk.Misc.lift(_thumb_lado)

    def _rolar_lado(unidades):
        tela_lado.yview_scroll(unidades, "units")
        _atualizar_thumb_lado()

    caixa_listas.bind("<Configure>", lambda e: (
        tela_lado.configure(
            scrollregion=(0, 0, 228, caixa_listas.winfo_reqheight())),
        _atualizar_thumb_lado()))
    tela_lado.bind("<Configure>", _atualizar_thumb_lado)
    for _alvo in (tela_lado, caixa_listas):
        _alvo.bind("<Button-4>", lambda e: _rolar_lado(-1))
        _alvo.bind("<Button-5>", lambda e: _rolar_lado(1))

    def _busca_mudou(_e=None):
        texto = busca.get().strip()
        estado["busca"] = "" if texto == "Buscar" else texto
        desenhar()

    busca.bind("<FocusIn>", lambda e: busca.get() == "Buscar"
               and (busca.delete(0, "end"), busca.config(fg="#1d1d1f")))
    busca.bind("<FocusOut>", lambda e: not busca.get().strip()
               and (busca.insert(0, "Buscar"), busca.config(fg="#8e8e93"),
                    _busca_mudou()))
    busca.bind("<KeyRelease>", _busca_mudou)
    def _limpar_busca(_e=None):
        # Esc limpa a busca e o placeholder "Buscar" volta na hora,
        # cinza, igual ao campo de busca do macOS (antes ficava
        # vazio e escuro ate tirar o foco).
        busca.delete(0, "end")
        busca.insert(0, "Buscar"); busca.config(fg="#8e8e93")
        _busca_mudou()
        janela.focus_set()
        return "break"
    busca.bind("<Escape>", _limpar_busca)
    # clicar na busca foca de verdade e o placeholder sai ja no
    # clique (sem gerenciador de janelas o clique nao dava foco e
    # digitar caia na lista, onde Espaco conclui lembrete)
    def _clicar_busca(_e=None):
        if busca.get() == "Buscar":
            busca.delete(0, "end"); busca.config(fg="#1d1d1f")
        janela.focus_force(); busca.focus_set()
        busca.after(10, busca.focus_force)
    busca.config(cursor="xterm")
    busca.bind("<Button-1>", _clicar_busca, add="+")
    for _w in (_caixa_busca,) + tuple(_caixa_busca.winfo_children()):
        _w.bind("<Button-1>", _clicar_busca, add="+")
    linhas = {}

    def pendentes(lista):
        hoje = datetime.date.today().isoformat()
        if lista == "Hoje":
            return sum(1 for i in itens if not i["feito"]
                       and i["data"][:10] == hoje)
        if lista == "Programados":
            return sum(1 for i in itens if not i["feito"]
                       and i["data"][:10])
        if lista == "Todos":
            return sum(1 for i in itens if not i["feito"])
        if lista == "Sinalizados":
            return sum(1 for i in itens if not i["feito"]
                       and i.get("sinalizado"))
        if lista == "Concluídos":
            return sum(1 for i in itens if i["feito"])
        return sum(1 for i in itens if not i["feito"] and i["lista"] == lista)

    def visiveis():
        if estado["busca"]:
            termo = sem_acento(estado["busca"])
            sel = [i for i in itens
                   if termo in sem_acento(
                       i["texto"] + " " + i["lista"] + " "
                       + str(i.get("notas", ""))
                       + (" sinalizado" if i.get("sinalizado") else "")
                       + (" prioridade" if i.get("prioridade")
                          else ""))]
            return sorted(sel, key=lambda i: (
                i["feito"], -int(i.get("prioridade") or 0)))
        hoje = datetime.date.today().isoformat()
        lista = estado["lista"]
        if lista == "Hoje":
            sel = [i for i in itens if i["data"][:10] == hoje]
        elif lista == "Programados":
            sel = [i for i in itens if i["data"][:10]]
            return sorted(sel, key=lambda i: (
                secao_programado(i)[0], i["data"]))
        elif lista == "Todos":
            sel = list(itens)
        elif lista == "Sinalizados":
            sel = [i for i in itens if i.get("sinalizado")]
        elif lista == "Concluídos":
            sel = [i for i in itens if i["feito"]]
        else:
            sel = [i for i in itens if i["lista"] == lista]
        # pendentes primeiro, prioridade maior na frente, igual
        # aos Lembretes do MacBook
        return sorted(sel, key=lambda i: (
            i["feito"], -int(i.get("prioridade") or 0)))

    direita = tk.Frame(corpo, bg="white", cursor="arrow")
    direita.pack(side="left", fill="both", expand=True)
    titulo = RotuloLembretes(direita, "white", "Hoje", "bold", 36,
                             "#0a84ff", altura=46)
    titulo.pack(fill="x", padx=26, pady=(20, 2))
    subtitulo = RotuloLembretes(direita, "white", "", "regular",
                                16, "#8e8e93", altura=24)
    subtitulo.pack(fill="x", padx=26)
    tela = tk.Canvas(direita, bg="white", highlightthickness=0,
                     cursor="arrow")
    tela.pack(fill="both", expand=True, padx=10, pady=8)
    lista_frame = tk.Frame(tela, bg="white", cursor="arrow")
    jan = tela.create_window(0, 0, window=lista_frame, anchor="nw")
    lista_frame.bind("<Configure>", lambda e: (
        tela.configure(scrollregion=tela.bbox("all")),
        tela.itemconfigure(jan, width=tela.winfo_width())))
    tela.bind("<Configure>", lambda e: tela.itemconfigure(jan, width=e.width))
    for alvo in (tela, lista_frame):
        alvo.bind("<Button-4>", lambda e: tela.yview_scroll(-1, "units"))
        alvo.bind("<Button-5>", lambda e: tela.yview_scroll(1, "units"))

    rodape = tk.Frame(direita, bg="white", cursor="arrow")
    rodape.pack(fill="x", padx=18, pady=12)
    # Campo em pilula arredondada de verdade (antes retangulo
    # cinza quadrado): fundo em imagem 4x com gradiente delicado,
    # fio de luz no topo e o Entry por cima casando com o centro.
    pilula = tk.Canvas(rodape, height=40, bg="white",
                       highlightthickness=0, bd=0, cursor="xterm")
    pilula.pack(side="left", fill="x", expand=True, padx=(0, 10))
    entrada = tk.Entry(pilula, font=("Noto Sans", 13), relief="flat",
                       bg="#f4f4f8", fg="#1d1d1f",
                       insertbackground="#1d1d1f",
                       highlightthickness=0, bd=0, cursor="xterm")
    _jan_entrada = pilula.create_window(18, 20, window=entrada,
                                        anchor="w", height=26)

    _pilula_foco = {"ligado": False}

    def _desenhar_pilula(e=None):
        w = pilula.winfo_width()
        if w < 80:
            return
        focada = _pilula_foco["ligado"]
        chave = ("pilula", w, focada)
        foto = _CACHE_IMG.get(chave)
        if foto is None:
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            im = Image.new("RGB", (w * E, 40 * E), (255, 255, 255))
            # com foco a pilula clareia e ganha anel azul suave,
            # igual ao campo de busca e ao MacBook
            _gradiente(im, (1, 1, w - 1, 39), 19,
                       (255, 255, 255) if focada else (246, 246, 249),
                       (250, 250, 253) if focada else (238, 238, 243),
                       E)
            d = ImageDraw.Draw(im, "RGBA")
            d.rounded_rectangle([1 * E, 1 * E, (w - 1) * E - 1,
                                 39 * E - 1], radius=19 * E,
                                outline=(10, 132, 255, 150) if focada
                                else (0, 0, 0, 18), width=E)
            d.line([(22 * E, 1.7 * E), ((w - 22) * E, 1.7 * E)],
                   fill=(255, 255, 255, 200), width=E)
            foto = ImageTk.PhotoImage(
                im.resize((w, 40), Image.LANCZOS))
            _CACHE_IMG[chave] = foto
        pilula._foto = foto
        pilula.delete("fundo")
        pilula.create_image(0, 0, anchor="nw", image=foto,
                            tags="fundo")
        pilula.tag_lower("fundo")
        pilula.itemconfigure(_jan_entrada, width=max(10, w - 36))
    pilula.bind("<Configure>", _desenhar_pilula)
    entrada.insert(0, "Novo lembrete")
    entrada.config(fg="#8e8e93")

    def desenhar():
        buscando = bool(estado["busca"])
        try:
            if not buscando and estado["lista"] == "Concluídos" \
                    and any(i["feito"] for i in itens):
                botao_limpar.place(relx=1.0, x=-202, y=24)
                tk.Misc.lift(botao_limpar)
            else:
                botao_limpar.place_forget()
        except NameError:
            pass
        for nome, linha in linhas.items():
            linha.contador = pendentes(nome)
            linha.selecionar(not buscando and estado["lista"] == nome)
        cor = cor_de(estado["lista"])
        if buscando:
            titulo.config(text="Busca", fg="#1d1d1f")
            total = len(visiveis())
            subtitulo.config(
                text=f"{total} resultado" + ("" if total == 1 else "s")
                + f" para “{estado['busca']}”")
        else:
            titulo.config(text=estado["lista"], fg=cor)
            feitos = sum(1 for i in visiveis() if i["feito"])
            n = pendentes(estado['lista'])
            if estado["lista"] == "Programados":
                atrasados = sum(
                    1 for i in visiveis()
                    if secao_programado(i)[1] == "Atrasados")
                subtitulo.config(
                    text=f"{n} programado" + ("" if n == 1 else "s")
                    + (f" · {atrasados} atrasado"
                       + ("" if atrasados == 1 else "s")
                       if atrasados else ""))
                feitos = -1  # nao repetir no texto de baixo
            if estado["lista"] == "Concluídos":
                subtitulo.config(
                    text=f"{feitos} concluído"
                    + ("" if feitos == 1 else "s")
                    + " de todas as listas")
                feitos = -1  # nao repetir no texto de baixo
            # singular/plural certo, igual ao macOS: "1 pendente ·
            # 1 concluído", nunca "1 pendentes"
            if feitos >= 0:
                subtitulo.config(
                    text=f"{n} pendente" + ("" if n == 1 else "s")
                    + (f" · {feitos} concluído"
                       + ("" if feitos == 1 else "s")
                       if feitos else ""))
        for w in lista_frame.winfo_children():
            w.destroy()
        if not visiveis():
            _vazio_lembretes(lista_frame, buscando, estado["busca"])
        lista_vis = visiveis()
        if lista_vis:
            estado["sel"] = max(0, min(estado["sel"], len(lista_vis) - 1))
        secoes = [secao_programado(i)[1] for i in lista_vis] \
            if not buscando and estado["lista"] == "Programados" \
            else [None] * len(lista_vis)
        for indice, item in enumerate(lista_vis):
            if secoes[indice] and (indice == 0 or
                                   secoes[indice] != secoes[indice - 1]):
                _cabecalho_secao(
                    lista_frame, secoes[indice],
                    secoes.count(secoes[indice]))
            selecionado = indice == estado["sel"]
            mostrar_lista = buscando or \
                estado["lista"] in INTELIGENTES
            texto_data, cor_data = formatar_data(item)
            tela_linha = tk.Canvas(lista_frame, height=58, bg="white",
                                   highlightthickness=0, bd=0,
                                   cursor="hand2")
            tela_linha.pack(fill="x", padx=10, pady=2)
            zonas = {}

            def _desenhar_linha(e=None, t=tela_linha, item=item,
                                sel=selecionado, indice=indice,
                                mostrar_lista=mostrar_lista,
                                texto_data=texto_data,
                                cor_data=cor_data, zonas=zonas,
                                hover=False):
                w = t.winfo_width()
                if w < 200:
                    return
                chave = ("linha", w, item["texto"], item["feito"],
                         item["lista"] if mostrar_lista else "",
                         texto_data, cor_data, sel, hover, cor,
                         bool(item.get("sinalizado")),
                         int(item.get("prioridade") or 0),
                         str(item.get("notas", ""))[:80])
                # posicoes da direita e zonas de clique calculadas
                # sempre, mesmo com a foto vindo do cache (antes as
                # zonas so nasciam ao gerar a imagem e, depois de
                # redesenhar a lista, "i"/bandeira/Apagar paravam
                # de responder ao clique)
                mostrar_acoes = hover or sel
                _fnt_med = _fonte("regular", 13, 4)
                def _med(texto):
                    return (_fnt_med.getlength(texto) / 4
                            if _fnt_med is not None else 44)
                nome_lista = item["lista"]
                if mostrar_lista and _med(nome_lista) > 132:
                    while nome_lista and _med(
                            nome_lista + "\u2026") > 132:
                        nome_lista = nome_lista[:-1].rstrip()
                    nome_lista += "\u2026"
                x_dir = w - 18
                if mostrar_lista:
                    x_dir -= _med(nome_lista) + 16
                x_sem_acoes = x_dir
                larg_apagar = _med("Apagar")
                if mostrar_acoes:
                    zonas["apagar"] = (x_dir - larg_apagar - 8,
                                       x_dir + 8)
                else:
                    zonas.pop("apagar", None)
                ix = x_dir - larg_apagar - 22 - 6
                if mostrar_acoes:
                    zonas["info"] = (ix - 13, ix + 13)
                else:
                    zonas.pop("info", None)
                # bandeira cheia encosta no nome da lista quando as
                # acoes estao escondidas; no hover/selecao ela vai
                # pra esquerda do "i", junto das outras acoes
                bx = (ix - 24 if mostrar_acoes
                      else x_sem_acoes - 6)
                if mostrar_acoes or item.get("sinalizado"):
                    zonas["bandeira"] = (bx - 12, bx + 12)
                else:
                    zonas.pop("bandeira", None)
                foto = _CACHE_IMG.get(chave)
                if foto is None:
                    from PIL import Image, ImageDraw, ImageTk
                    E = 4
                    im = Image.new("RGB", (w * E, 58 * E),
                                   (255, 255, 255))
                    if sel:
                        _gradiente(im, (1, 1, w - 1, 57), 15,
                                   (232, 240, 254), (219, 232, 252), E)
                    elif hover:
                        _gradiente(im, (1, 1, w - 1, 57), 15,
                                   (248, 248, 251), (243, 243, 247), E)
                    d = ImageDraw.Draw(im, "RGBA")
                    if sel:
                        d.line([(18 * E, 1.7 * E),
                                ((w - 18) * E, 1.7 * E)],
                               fill=(255, 255, 255, 190), width=E)
                    # circulo: anel antisserrilhado ou cheio com
                    # gradiente e visto desenhado a mao
                    cx, cy, r = 30, 29, 11
                    if item["feito"]:
                        masc = Image.new("L", im.size, 0)
                        ImageDraw.Draw(masc).ellipse(
                            [(cx - r) * E, (cy - r) * E,
                             (cx + r) * E, (cy + r) * E], fill=255)
                        base = _rgb(cor)
                        claro = tuple(min(255, round(
                            c + (255 - c) * 0.30)) for c in base)
                        grad = Image.new("RGB", im.size)
                        gd = ImageDraw.Draw(grad)
                        for y in range(im.height):
                            tt = max(0.0, min(1.0, (y / E - cy + r)
                                              / (2 * r)))
                            gd.line([(0, y), (im.width, y)], fill=tuple(
                                round(claro[i] + (base[i] - claro[i])
                                      * tt) for i in range(3)))
                        im.paste(grad, (0, 0), masc)
                        d = ImageDraw.Draw(im, "RGBA")
                        d.line([(x * E, y * E) for x, y in
                                [(cx - 5, cy + 0.5), (cx - 1.5, cy + 4),
                                 (cx + 5.5, cy - 4)]],
                               fill=(255, 255, 255, 255),
                               width=round(2.2 * E), joint="curve")
                    else:
                        d.ellipse([(cx - r) * E, (cy - r) * E,
                                   (cx + r) * E, (cy + r) * E],
                                  outline=(199, 199, 204, 255),
                                  width=round(1.8 * E))
                    # direita: nome da lista sempre; Apagar, "i" e
                    # bandeira vazia so aparecem no hover/selecao,
                    # igual ao MacBook (antes "Apagar" cinza em toda
                    # linha poluía e cortava o titulo a toa). A
                    # bandeira cheia de sinalizado fica sempre.
                    # Posicoes calculadas antes pra zona de clique
                    # e limite do titulo baterem com o desenho.
                    fnt_p = _fonte("regular", 13, E)
                    if mostrar_lista and fnt_p is not None:
                        _texto(d, w - 18, 29, nome_lista,
                               fnt_p, (174, 174, 178), E, ancora="e")
                    if mostrar_acoes and fnt_p is not None:
                        _texto(d, x_sem_acoes, 29, "Apagar", fnt_p,
                               (255, 59, 48) if hover
                               else (142, 142, 147), E, ancora="e")
                    # circulo "i" de Detalhes, igual ao MacBook
                    if mostrar_acoes:
                        cor_i = (99, 99, 104, 255)
                        d.ellipse([(ix - 9) * E, 20 * E, (ix + 9) * E,
                                   38 * E], outline=cor_i,
                                  width=round(1.6 * E))
                        d.ellipse([(ix - 1.3) * E, 24.2 * E,
                                   (ix + 1.3) * E, 26.8 * E],
                                  fill=cor_i)
                        d.line([ix * E, 28.6 * E, ix * E, 34 * E],
                               fill=cor_i, width=round(1.9 * E))
                    # bandeira: laranja cheia se sinalizado (sempre
                    # visivel), contorno cinza no hover/selecao
                    if item.get("sinalizado"):
                        d.line([(bx - 5) * E, 19 * E, (bx - 5) * E,
                                39 * E], fill=(255, 149, 0, 255),
                               width=round(1.9 * E))
                        d.polygon([(x * E, y * E) for x, y in
                                   [(bx - 5, 19.5), (bx + 6, 23.5),
                                    (bx - 5, 27.5)]],
                                  fill=(255, 149, 0, 255))
                    elif mostrar_acoes:
                        cor_b = (174, 174, 178, 255) if hover \
                            else (199, 199, 204, 255)
                        d.line([(bx - 5) * E, 19 * E, (bx - 5) * E,
                                39 * E], fill=cor_b,
                               width=round(1.7 * E))
                        d.line([(x * E, y * E) for x, y in
                                [(bx - 5, 19.5), (bx + 6, 23.5),
                                 (bx - 5, 27.5)]],
                               fill=cor_b, width=round(1.5 * E),
                               joint="curve")
                    # texto + data, com reticencias medidas na
                    # fonte; sem as acoes na tela o titulo usa o
                    # espaco ate o nome da lista
                    limite = (bx - 12 - 66 if (mostrar_acoes or
                              item.get("sinalizado"))
                              else x_sem_acoes - 68)
                    fnt = _fonte("regular", 16, E)
                    x_texto = 54
                    prio = int(item.get("prioridade") or 0)
                    if prio and not item["feito"] and fnt is not None:
                        fnt_prio = _fonte("bold", 16, E)
                        if fnt_prio is not None:
                            larg_p = _texto(
                                d, x_texto, 22 if texto_data else 29,
                                "!" * prio, fnt_prio, (255, 149, 0), E)
                            x_texto += larg_p + 7
                            limite -= larg_p + 7
                    if fnt is not None:
                        texto = item["texto"]
                        while texto and d.textlength(
                                texto + "\u2026", font=fnt) / E > limite:
                            texto = texto[:-1].rstrip()
                        if texto != item["texto"]:
                            texto += "\u2026"
                        cor_texto = (174, 174, 178) if item["feito"] \
                            else (29, 29, 31)
                        y_texto = 22 if (texto_data or str(
                            item.get("notas", "")).strip()) else 29
                        larg = _texto(d, x_texto, y_texto, texto, fnt,
                                      cor_texto, E)
                        if item["feito"]:
                            d.line([(x_texto * E, y_texto * E),
                                    ((x_texto + larg) * E, y_texto * E)],
                                   fill=(174, 174, 178, 255),
                                   width=round(1.2 * E))
                    fnt_d = _fonte("regular", 12.5, E)
                    nota = str(item.get("notas", "")).strip() \
                        .splitlines()
                    sub = texto_data
                    if nota and nota[0].strip():
                        sub = (sub + "  \u00b7  " if sub else "") \
                            + nota[0].strip()
                    if sub and fnt_d is not None:
                        sub_inteiro = sub
                        while sub and d.textlength(
                                sub + "\u2026", font=fnt_d) / E \
                                > limite:
                            sub = sub[:-1].rstrip()
                        if sub != sub_inteiro and sub:
                            sub += "\u2026"
                        _texto(d, 54, 42, sub, fnt_d,
                               (174, 174, 178) if item["feito"]
                               else _rgb(cor_data), E)
                    foto = ImageTk.PhotoImage(
                        im.resize((w, 58), Image.LANCZOS))
                    _CACHE_IMG[chave] = foto
                t._foto = foto
                t.delete("all")
                t.create_image(0, 0, anchor="nw", image=foto)

            def _clique(e, item=item, indice=indice, zonas=zonas):
                if e.x < 52:
                    alternar(item)
                elif "info" in zonas and \
                        zonas["info"][0] <= e.x <= zonas["info"][1]:
                    estado.update(sel=indice)
                    _detalhes(item)
                elif "bandeira" in zonas and \
                        zonas["bandeira"][0] <= e.x <= zonas["bandeira"][1]:
                    sinalizar(item)
                elif "apagar" in zonas and \
                        zonas["apagar"][0] <= e.x <= zonas["apagar"][1]:
                    remover(item)
                else:
                    estado.update(sel=indice)
                    desenhar()

            tela_linha.bind("<Configure>", _desenhar_linha)
            tela_linha.bind("<Button-1>", _clique)
            tela_linha.bind(
                "<Button-3>",
                lambda e, item=item, indice=indice:
                _menu_lembrete(e, item, indice))
            tela_linha.bind(
                "<Double-Button-1>",
                lambda e, item=item: _detalhes(item))
            tela_linha.bind("<Enter>",
                            lambda e, f=_desenhar_linha: f(hover=True))
            tela_linha.bind("<Leave>",
                            lambda e, f=_desenhar_linha: f())
            _separador(lista_frame)

    def alternar(item):
        item["feito"] = not item["feito"]
        salvar(itens); desenhar()

    def sinalizar(item):
        item["sinalizado"] = not item.get("sinalizado")
        salvar(itens); desenhar()

    def remover(item):
        itens.remove(item); salvar(itens); desenhar()

    def _reselect(item):
        # Depois de mexer (adiar/prioridade/lista), o lembrete pode
        # mudar de lugar na ordenação ou sair da vista: seleciona
        # onde ele caiu, se ainda estiver visível.
        if item in visiveis():
            estado["sel"] = visiveis().index(item)
            desenhar()

    def _duplicar(item):
        copia = {"texto": item["texto"], "feito": False,
                 "lista": item["lista"],
                 "data": datetime.datetime.now().isoformat(
                     timespec="seconds"),
                 "sinalizado": bool(item.get("sinalizado")),
                 "notas": str(item.get("notas", "")),
                 "prioridade": int(item.get("prioridade") or 0)}
        itens.insert(itens.index(item) + 1, copia)
        salvar(itens); desenhar(); _reselect(copia)
        return copia

    def _adiar(item, dias):
        # Amanhã / Próxima Semana, igual ao menu do MacBook:
        # mantém a hora marcada; sem data (ou já vencida), cai
        # às 09:00 do dia alvo. Adiar reabre o concluído.
        agora = datetime.datetime.now()
        try:
            quando = datetime.datetime.fromisoformat(
                item.get("data", ""))
        except Exception:
            quando = None
        if quando is None or quando < agora:
            alvo = (agora + datetime.timedelta(days=dias)).replace(
                hour=9, minute=0, second=0, microsecond=0)
        else:
            alvo = quando + datetime.timedelta(days=dias)
        item["data"] = alvo.isoformat(timespec="seconds")
        item["feito"] = False
        salvar(itens); desenhar(); _reselect(item)

    def _sem_data(item):
        item["data"] = ""
        salvar(itens); desenhar(); _reselect(item)

    def _definir_prioridade(item, nivel):
        item["prioridade"] = nivel
        salvar(itens); desenhar(); _reselect(item)

    def _mover_para_lista(item, nome):
        if item["lista"] == nome:
            return
        item["lista"] = nome
        salvar(itens); desenhar(); _reselect(item)

    def _menu_lembrete(evento, item, indice):
        """Botão direito num lembrete, igual aos Lembretes do
        macOS: o clicado fica selecionado e o menu traz
        Concluir/Reabrir, Sinalizar, Adiar para, Prioridade,
        Mover para Lista, Duplicar, Detalhes e Apagar."""
        estado.update(sel=indice)
        desenhar()
        fonte = ("Noto Sans", 13)
        estilo = dict(tearoff=0, font=fonte, bg="#fbfbfd",
                      fg="#1d1d1f", activebackground="#0a84ff",
                      activeforeground="white", bd=0,
                      relief="flat")
        menu = tk.Menu(janela, **estilo)
        menu.add_command(
            label="Reabrir Lembrete" if item["feito"]
            else "Concluir Lembrete",
            command=lambda: alternar(item))
        menu.add_command(
            label="Remover Sinalização" if item.get("sinalizado")
            else "Sinalizar",
            command=lambda: sinalizar(item))
        menu.add_separator()
        sub_adiar = tk.Menu(menu, **estilo)
        sub_adiar.add_command(label="Amanhã",
                              command=lambda: _adiar(item, 1))
        sub_adiar.add_command(label="Próxima Semana",
                              command=lambda: _adiar(item, 7))
        sub_adiar.add_separator()
        sub_adiar.add_command(
            label="Remover Data",
            state="normal" if item.get("data") else "disabled",
            command=lambda: _sem_data(item))
        menu.add_cascade(label="Adiar para", menu=sub_adiar)
        sub_prio = tk.Menu(menu, **estilo)
        atual = int(item.get("prioridade") or 0)
        for nivel, rotulo in ((0, "Nenhuma"), (1, "Baixa (!)"),
                              (2, "Média (!!)"), (3, "Alta (!!!)")):
            sub_prio.add_command(
                label=rotulo + (" (atual)" if nivel == atual else ""),
                state="disabled" if nivel == atual else "normal",
                command=lambda n=nivel: _definir_prioridade(item, n))
        menu.add_cascade(label="Prioridade", menu=sub_prio)
        sub_lista = tk.Menu(menu, **estilo)
        for nome, _i, _c in todas_listas():
            if nome in INTELIGENTES:
                continue
            sub_lista.add_command(
                label=nome + (" (atual)"
                              if item["lista"] == nome else ""),
                state="disabled" if item["lista"] == nome
                else "normal",
                command=lambda n=nome: _mover_para_lista(item, n))
        menu.add_cascade(label="Mover para Lista", menu=sub_lista)
        menu.add_separator()
        menu.add_command(label="Duplicar", accelerator="Ctrl+D",
                         command=lambda: _duplicar(item))
        menu.add_command(label="Detalhes\u2026",
                         accelerator="Ctrl+I",
                         command=lambda: _detalhes(item))
        menu.add_separator()
        menu.add_command(label="Apagar Lembrete",
                         accelerator="Ctrl+Backspace",
                         foreground="#d70015",
                         activeforeground="white",
                         command=lambda: remover(item))
        menu.tk_popup(evento.x_root, evento.y_root)
        return "break"


    def _detalhes(item):
        # Folha de Detalhes igual a dos Lembretes do MacBook:
        # titulo, notas, data e hora, prioridade, lista e
        # sinalizado, salvando tudo no lembretes.json.
        d = tk.Toplevel(janela); d.title("Detalhes")
        d.resizable(False, False)
        d.configure(bg="#f5f5f7", cursor="arrow")
        tema_tk(d); d.transient(janela)
        listas_reais = [(n, c) for n, _i, c in todas_listas()
                        if n not in INTELIGENTES]
        escolha = {"prioridade": int(item.get("prioridade") or 0),
                   "lista": item["lista"]
                   if item["lista"] in dict(listas_reais)
                   else "Lembretes",
                   "sinalizado": bool(item.get("sinalizado"))}
        topo = tk.Frame(d, bg="#f5f5f7", cursor="arrow")
        topo.pack(fill="x", padx=16, pady=(12, 0))
        if semaforo is not None:
            semaforo(topo, "#f5f5f7",
                     ao_fechar=d.destroy).pack(side="left")
        RotuloLembretes(d, "#f5f5f7", "Detalhes", "bold", 24,
                        "#1d1d1f", altura=34).pack(
                            fill="x", padx=28, pady=(4, 8))

        def rotulo(texto):
            RotuloLembretes(d, "#f5f5f7", texto, "semibold", 13,
                            "#8e8e93", altura=20).pack(
                                fill="x", padx=28, pady=(8, 3))

        def campo(valor=""):
            e = _campo_arredondado(d, "#f5f5f7", altura=40)
            e.moldura.pack(fill="x", padx=28)
            if valor:
                e.insert(0, valor)
            return e

        rotulo("T\u00edtulo")
        campo_titulo = campo(item["texto"])
        rotulo("Notas")
        campo_notas = _campo_arredondado(
            d, "#f5f5f7", altura=76, fonte=13, multilinha=True)
        campo_notas.moldura.pack(fill="x", padx=28)
        if item.get("notas"):
            campo_notas.insert("1.0", item["notas"])
        rotulo("Data e hora")
        try:
            quando = datetime.datetime.fromisoformat(
                item.get("data", ""))
            texto_data = quando.strftime("%d/%m/%Y %H:%M")
        except Exception:
            texto_data = ""
        campo_data = campo(texto_data)
        RotuloLembretes(
            d, "#f5f5f7",
            "Ex.: 25/12/2026 09:30 \u00b7 vazio tira a data.",
            "regular", 12.5, "#aeaeb2", altura=18).pack(
                fill="x", padx=28, pady=(3, 0))
        rotulo("Prioridade")
        seg = tk.Canvas(d, height=38, bg="#f5f5f7",
                        highlightthickness=0, bd=0, cursor="hand2")
        seg.pack(fill="x", padx=28)
        opcoes = ["Nenhuma", "!", "!!", "!!!"]

        def desenhar_seg(e=None):
            w = seg.winfo_width()
            if w < 200:
                return
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            im = Image.new("RGB", (w * E, 38 * E), (245, 245, 247))
            _gradiente(im, (1, 1, w - 1, 37), 11,
                       (233, 233, 238), (226, 226, 232), E)
            dr = ImageDraw.Draw(im, "RGBA")
            passo = (w - 8) / 4
            for i in range(1, 4):
                xs = 4 + passo * i - 1
                dr.line([xs * E, 9 * E, xs * E, 29 * E],
                        fill=(0, 0, 0, 22), width=E)
            for i, nome in enumerate(opcoes):
                x0 = 4 + passo * i
                if i == escolha["prioridade"]:
                    _gradiente(im, (x0, 4, x0 + passo - 2, 34), 9,
                               (255, 183, 77) if i else (255, 255, 255),
                               (255, 149, 0) if i else (240, 240, 245),
                               E)
                    dr = ImageDraw.Draw(im, "RGBA")
                    dr.line([((x0 + 12) * E, 4.7 * E),
                             ((x0 + passo - 14) * E, 4.7 * E)],
                            fill=(255, 255, 255, 190), width=E)
                fnt = _fonte("semibold", 14.5, E)
                if fnt is not None:
                    cor_t = ((255, 255, 255)
                             if i == escolha["prioridade"] and i
                             else (29, 29, 31)
                             if i == escolha["prioridade"]
                             else (99, 99, 104))
                    larg = dr.textlength(nome, font=fnt) / E
                    _texto(dr, x0 + (passo - 2 - larg) / 2, 19,
                           nome, fnt, cor_t, E)
            foto = ImageTk.PhotoImage(
                im.resize((w, 38), Image.LANCZOS))
            seg._foto = foto
            seg.delete("all")
            seg.create_image(0, 0, anchor="nw", image=foto)

        def clicar_seg(e):
            w = seg.winfo_width()
            escolha["prioridade"] = max(
                0, min(3, int((e.x - 4) / ((w - 8) / 4))))
            desenhar_seg()

        seg.bind("<Configure>", desenhar_seg)
        seg.bind("<Button-1>", clicar_seg)
        rotulo("Lista")
        # pilulas quebram em quantas fileiras precisarem (antes o
        # teto fixo de 2 fileiras escondia as listas seguintes e
        # elas ficavam inalcancaveis nos Detalhes)
        def _larg_pilula(nome, fnt=None, dr=None):
            if fnt is not None and dr is not None:
                larg_t = dr.textlength(nome, font=fnt) / 4
            else:
                from PIL import Image, ImageDraw
                _f = _fonte("semibold", 13.5, 4)
                larg_t = (ImageDraw.Draw(Image.new("RGB", (8, 8)))
                          .textlength(nome, font=_f) / 4
                          if _f is not None else 60)
            return min(larg_t + 38, 384)
        _x, fileiras = 1, 1
        for _nome, _cor in listas_reais:
            _larg = _larg_pilula(_nome)
            if _x + _larg > 384:
                _x, fileiras = 1, fileiras + 1
            _x += _larg + 8
        pilulas = tk.Canvas(d, height=38 * fileiras, bg="#f5f5f7",
                            highlightthickness=0, bd=0,
                            cursor="hand2")
        pilulas.pack(fill="x", padx=28)
        zonas_lista = []
        hover_pilula = {"nome": None}

        def desenhar_pilulas(e=None):
            w = pilulas.winfo_width()
            if w < 200:
                return
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            im = Image.new("RGB", (w * E, 38 * fileiras * E),
                           (245, 245, 247))
            dr = ImageDraw.Draw(im, "RGBA")
            fnt = _fonte("semibold", 13.5, E)
            zonas_lista.clear()
            x, yb = 1, 0
            for nome, cor_l in listas_reais:
                larg = _larg_pilula(nome, fnt, dr)
                if x + larg > w:
                    x, yb = 1, yb + 38
                sel_l = nome == escolha["lista"]
                hover_l = nome == hover_pilula["nome"] and not sel_l
                _gradiente(im, (x, yb + 3, x + larg, yb + 35), 16,
                           (255, 255, 255) if sel_l or hover_l
                           else (238, 238, 243),
                           (242, 242, 247) if sel_l
                           else (238, 238, 244) if hover_l
                           else (232, 232, 238), E)
                dr = ImageDraw.Draw(im, "RGBA")
                dr.rounded_rectangle(
                    [x * E, (yb + 3) * E, (x + larg) * E - 1,
                     (yb + 35) * E - 1],
                    radius=16 * E,
                    outline=(0, 0, 0, 46 if sel_l else 16), width=E)
                base = _rgb(cor_l)
                dr.ellipse([(x + 11) * E, (yb + 13) * E,
                            (x + 23) * E, (yb + 25) * E],
                           fill=base + (255,))
                if fnt is not None:
                    nome_vis = nome
                    if dr.textlength(nome_vis, font=fnt) / E \
                            > larg - 36:
                        while nome_vis and dr.textlength(
                                nome_vis + "\u2026", font=fnt) / E \
                                > larg - 36:
                            nome_vis = nome_vis[:-1].rstrip()
                        nome_vis += "\u2026"
                    _texto(dr, x + 28, yb + 19, nome_vis, fnt,
                           (29, 29, 31) if sel_l else (99, 99, 104),
                           E)
                zonas_lista.append((x, x + larg, yb, yb + 38, nome))
                x += larg + 8
            foto = ImageTk.PhotoImage(
                im.resize((w, 38 * fileiras), Image.LANCZOS))
            pilulas._foto = foto
            pilulas.delete("all")
            pilulas.create_image(0, 0, anchor="nw", image=foto)

        def clicar_pilula(e):
            for x0, x1, y0, y1, nome in zonas_lista:
                if x0 <= e.x <= x1 and y0 <= e.y <= y1:
                    escolha["lista"] = nome
                    desenhar_pilulas()
                    return

        def _hover_pilula(e):
            novo = None
            for x0, x1, y0, y1, nome in zonas_lista:
                if x0 <= e.x <= x1 and y0 <= e.y <= y1:
                    novo = nome
                    break
            if novo != hover_pilula["nome"]:
                hover_pilula["nome"] = novo
                desenhar_pilulas()
        pilulas.bind("<Configure>", desenhar_pilulas)
        pilulas.bind("<Button-1>", clicar_pilula)
        pilulas.bind("<Motion>", _hover_pilula)
        pilulas.bind("<Leave>", lambda e: (
            hover_pilula.update(nome=None), desenhar_pilulas()))
        sinal = tk.Canvas(d, height=44, bg="#f5f5f7",
                          highlightthickness=0, bd=0, cursor="hand2")
        sinal.pack(fill="x", padx=28, pady=(12, 0))

        def desenhar_sinal(e=None):
            w = sinal.winfo_width()
            if w < 200:
                return
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            im = Image.new("RGB", (w * E, 44 * E), (245, 245, 247))
            _gradiente(im, (1, 1, w - 1, 43), 13,
                       (255, 255, 255), (244, 244, 248), E)
            dr = ImageDraw.Draw(im, "RGBA")
            dr.rounded_rectangle(
                [1 * E, 1 * E, (w - 1) * E - 1, 43 * E - 1],
                radius=13 * E, outline=(0, 0, 0, 18), width=E)
            ligado = escolha["sinalizado"]
            cor_b = (255, 149, 0, 255) if ligado \
                else (199, 199, 204, 255)
            dr.line([21 * E, 12 * E, 21 * E, 32 * E], fill=cor_b,
                    width=round(2 * E))
            if ligado:
                dr.polygon([(x * E, y * E) for x, y in
                            [(21, 12.5), (33, 17), (21, 21.5)]],
                           fill=cor_b)
            else:
                dr.line([(x * E, y * E) for x, y in
                         [(21, 12.5), (33, 17), (21, 21.5)]],
                        fill=cor_b, width=round(1.7 * E),
                        joint="curve")
            fnt = _fonte("regular", 15, E)
            if fnt is not None:
                _texto(dr, 44, 22, "Sinalizado", fnt,
                       (29, 29, 31), E)
            # interruptor desenhado, verde quando ligado
            sx = w - 66
            _gradiente(im, (sx, 10, sx + 52, 34), 12,
                       (72, 209, 88) if ligado else (220, 220, 226),
                       (48, 209, 88) if ligado else (205, 205, 212),
                       E)
            dr = ImageDraw.Draw(im, "RGBA")
            cx = sx + 38 if ligado else sx + 14
            dr.ellipse([(cx - 10) * E, 12 * E, (cx + 10) * E,
                        32 * E], fill=(255, 255, 255, 255))
            foto = ImageTk.PhotoImage(
                im.resize((w, 44), Image.LANCZOS))
            sinal._foto = foto
            sinal.delete("all")
            sinal.create_image(0, 0, anchor="nw", image=foto)

        def clicar_sinal(e=None):
            escolha["sinalizado"] = not escolha["sinalizado"]
            desenhar_sinal()

        sinal.bind("<Configure>", desenhar_sinal)
        sinal.bind("<Button-1>", clicar_sinal)
        aviso = RotuloLembretes(d, "#f5f5f7", "", "regular", 13,
                                "#ff3b30", altura=20)
        aviso.pack(fill="x", padx=28, pady=(6, 0))

        def salvar_detalhes(_e=None):
            titulo_novo = campo_titulo.get().strip()
            if not titulo_novo:
                aviso.config(
                    text="Escreva um t\u00edtulo pro lembrete.")
                campo_titulo.marcar_erro()
                campo_titulo.focar()
                return "break"
            texto_d = campo_data.get().strip()
            if texto_d:
                nova_data = None
                for fmt in ("%d/%m/%Y %H:%M", "%d/%m/%Y"):
                    try:
                        nova_data = datetime.datetime.strptime(
                            texto_d, fmt)
                        break
                    except ValueError:
                        pass
                if nova_data is None:
                    aviso.config(
                        text="Data inv\u00e1lida: use "
                             "25/12/2026 09:30.")
                    campo_data.marcar_erro()
                    campo_data.focar()
                    return "break"
                item["data"] = nova_data.isoformat(
                    timespec="seconds")
            else:
                item["data"] = ""
            item["texto"] = titulo_novo
            item["notas"] = campo_notas.get(
                "1.0", "end").strip()
            item["prioridade"] = escolha["prioridade"]
            item["lista"] = escolha["lista"]
            item["sinalizado"] = escolha["sinalizado"]
            salvar(itens)
            d.destroy()
            desenhar()
            return "break"

        botoes = tk.Frame(d, bg="#f5f5f7", cursor="arrow")
        botoes.pack(pady=(8, 20))
        BotaoSuave(botoes, "#f5f5f7", "Cancelar", d.destroy,
                   largura=150).pack(side="left", padx=6)
        BotaoSuave(botoes, "#f5f5f7", "Salvar", salvar_detalhes,
                   largura=150, destaque=True).pack(side="left",
                                                     padx=6)
        d.bind("<Escape>", lambda e: d.destroy())
        d.update_idletasks()
        altura = d.winfo_reqheight()
        x = janela.winfo_rootx() + (janela.winfo_width() - 440) // 2
        y = janela.winfo_rooty() + max(
            0, (janela.winfo_height() - altura) // 2)
        y = min(y, max(44, janela.winfo_screenheight() - altura - 16))
        d.geometry(f"440x{altura}+{max(x, 16)}+{max(y, 44)}")
        try:
            from macbook import flutuar_arredondado as _flutuar
            _flutuar(d, raio=26, posicao="manter", w=440, h=altura)
        except Exception:
            pass
        d.lift(); d.grab_set(); campo_titulo.focar()
        campo_titulo.icursor("end")

    def adicionar(_e=None):
        texto = entrada.get().strip()
        if not texto or texto == "Novo lembrete":
            return
        lista = estado["lista"] if estado["lista"] not in INTELIGENTES \
            else "Lembretes"
        itens.append({"texto": texto, "feito": False, "lista": lista,
                      "data": datetime.datetime.now().isoformat(
                          timespec="seconds"),
                      # criado em Sinalizados ja nasce sinalizado,
                      # igual ao MacBook; em Concluidos volta pra
                      # lista Lembretes pra ser visto
                      "sinalizado": estado["lista"] == "Sinalizados"})
        if estado["lista"] == "Concluídos":
            estado["lista"] = "Lembretes"
        salvar(itens)
        entrada.delete(0, "end"); desenhar()

    def limpar_concluidos():
        itens[:] = [i for i in itens if not i["feito"]]
        salvar(itens); desenhar()

    def _escolher_lista(nome):
        estado.update(lista=nome, busca="", sel=0)
        busca.delete(0, "end"); busca.insert(0, "Buscar")
        busca.config(fg="#8e8e93")
        desenhar()

    def _apagar_lista(nome):
        # Botao direito numa lista criada: confirma no dialogo do
        # sistema e os lembretes dela voltam pra lista Lembretes,
        # nenhum lembrete some junto.
        try:
            from macbook import dialogo
            escolha = dialogo(
                janela, f"Excluir a lista \u201c{nome}\u201d?",
                "Os lembretes dela v\u00e3o para a lista Lembretes.",
                botoes=("Cancelar", "Excluir"))
        except Exception:
            escolha = "Cancelar"  # dialogo falhou: nao exclui
        if escolha != "Excluir":
            return
        listas_extra[:] = [l for l in listas_extra
                           if l["nome"] != nome]
        for item in itens:
            if item["lista"] == nome:
                item["lista"] = "Lembretes"
        salvar_listas(listas_extra); salvar(itens)
        if estado["lista"] == nome:
            estado["lista"] = "Hoje"
        montar_lateral(); desenhar()

    def montar_lateral():
        _fracao_lado = tela_lado.yview()[0]
        for w in caixa_listas.winfo_children():
            w.destroy()
        linhas.clear()
        for nome, _icone, cor_lista in todas_listas():
            if nome == "Lembretes":
                # separacao igual a dos Lembretes do MacBook: as
                # inteligentes em cima, as listas dele embaixo
                RotuloLembretes(caixa_listas, LADO, "Minhas Listas",
                                "semibold", 13, "#8e8e93",
                                altura=24).pack(
                                    fill="x", padx=20, pady=(14, 2))
            criada = nome not in {n for n, _i, _c in LISTAS}
            linha = LinhaLista(
                caixa_listas, LADO, nome, cor_lista, pendentes(nome),
                selecionada=(nome == estado["lista"]),
                comando=lambda n=nome: _escolher_lista(n),
                comando_direito=(lambda n=nome: _apagar_lista(n))
                if criada else None)
            linha.pack(fill="x", padx=8, pady=1)
            linha.bind("<Button-4>", lambda e: _rolar_lado(-1))
            linha.bind("<Button-5>", lambda e: _rolar_lado(1))
            linhas[nome] = linha
        tela_lado.after_idle(lambda: (
            tela_lado.yview_moveto(_fracao_lado),
            _atualizar_thumb_lado()))

    def _nova_lista():
        # Folha Nova Lista igual a do MacBook: nome, cor escolhida
        # nos circulos e Criar; nome repetido nao entra.
        d = tk.Toplevel(janela); d.title("Nova Lista")
        d.resizable(False, False)
        d.configure(bg="#f5f5f7", cursor="arrow")
        tema_tk(d); d.transient(janela)
        escolha = {"cor": CORES_LISTA[-1]}
        topo = tk.Frame(d, bg="#f5f5f7", cursor="arrow")
        topo.pack(fill="x", padx=16, pady=(12, 0))
        if semaforo is not None:
            semaforo(topo, "#f5f5f7",
                     ao_fechar=d.destroy).pack(side="left")
        RotuloLembretes(d, "#f5f5f7", "Nova Lista", "bold", 24,
                        "#1d1d1f", altura=34).pack(
                            fill="x", padx=28, pady=(6, 2))
        RotuloLembretes(d, "#f5f5f7",
                        "D\u00ea um nome e escolha a cor da lista.",
                        "regular", 14, "#8e8e93", altura=22).pack(
                            fill="x", padx=28)
        campo = _campo_arredondado(d, "#f5f5f7", altura=42)
        campo.moldura.pack(fill="x", padx=28, pady=(14, 4))
        campo.config(fg="#8e8e93")
        campo.insert(0, "Nome da lista")
        campo.bind("<FocusIn>", lambda e: campo.get() == "Nome da lista"
                   and (campo.delete(0, "end"),
                        campo.config(fg="#1d1d1f")), add="+")
        campo.bind("<FocusOut>",
                   lambda e: not campo.get().strip() and (
                       campo.delete(0, "end"),
                       campo.insert(0, "Nome da lista"),
                       campo.config(fg="#8e8e93")), add="+")
        campo.bind("<Button-1>",
                   lambda e: campo.get() == "Nome da lista" and (
                       campo.delete(0, "end"),
                       campo.config(fg="#1d1d1f")), add="+")
        aviso = RotuloLembretes(d, "#f5f5f7", "", "regular", 13,
                                "#ff3b30", altura=20)
        aviso.pack(fill="x", padx=28)
        amostras = tk.Canvas(d, height=46, bg="#f5f5f7",
                             highlightthickness=0, bd=0,
                             cursor="hand2")
        amostras.pack(fill="x", padx=28, pady=(4, 6))

        def desenhar_amostras(e=None):
            w = amostras.winfo_width()
            if w < 200:
                return
            from PIL import Image, ImageDraw, ImageTk
            E = 4
            im = Image.new("RGB", (w * E, 46 * E), (245, 245, 247))
            dr = ImageDraw.Draw(im, "RGBA")
            passo = w / len(CORES_LISTA)
            for i, cor in enumerate(CORES_LISTA):
                cx = passo * i + passo / 2
                if cor == escolha["cor"]:
                    dr.ellipse([(cx - 17) * E, 6 * E, (cx + 17) * E,
                                40 * E], outline=(174, 174, 178, 255),
                               width=round(2 * E))
                masc = Image.new("L", im.size, 0)
                ImageDraw.Draw(masc).ellipse(
                    [(cx - 13) * E, 10 * E, (cx + 13) * E, 36 * E],
                    fill=255)
                base = _rgb(cor)
                claro = tuple(min(255, round(c + (255 - c) * 0.30))
                              for c in base)
                grad = Image.new("RGB", im.size)
                gd = ImageDraw.Draw(grad)
                for y in range(im.height):
                    t = max(0.0, min(1.0, (y / E - 10) / 26))
                    gd.line([(0, y), (im.width, y)], fill=tuple(
                        round(claro[k] + (base[k] - claro[k]) * t)
                        for k in range(3)))
                im.paste(grad, (0, 0), masc)
                dr = ImageDraw.Draw(im, "RGBA")
                dr.line([(cx - 6) * E, 11 * E, (cx + 6) * E, 11 * E],
                        fill=(255, 255, 255, 150), width=E)
            foto = ImageTk.PhotoImage(im.resize((w, 46), Image.LANCZOS))
            amostras._foto = foto
            amostras.delete("all")
            amostras.create_image(0, 0, anchor="nw", image=foto)

        def clicar_amostra(e):
            w = amostras.winfo_width()
            i = max(0, min(len(CORES_LISTA) - 1,
                           int(e.x / (w / len(CORES_LISTA)))))
            escolha["cor"] = CORES_LISTA[i]
            desenhar_amostras()

        amostras.bind("<Configure>", desenhar_amostras)
        amostras.bind("<Button-1>", clicar_amostra)

        def criar(_e=None):
            nome = campo.get().strip()[:40]
            if nome == "Nome da lista":
                nome = ""
            if not nome:
                aviso.config(text="Escreva um nome pra lista.")
                campo.marcar_erro()
                campo.focar()
                return "break"
            if sem_acento(nome) in {sem_acento(n)
                                    for n, _i, _c in todas_listas()}:
                aviso.config(text="J\u00e1 existe uma lista com esse nome.")
                campo.marcar_erro()
                campo.focar()
                return "break"
            listas_extra.append({"nome": nome, "cor": escolha["cor"]})
            salvar_listas(listas_extra)
            d.destroy()
            montar_lateral(); _escolher_lista(nome)
            tela_lado.after_idle(lambda: (
                tela_lado.yview_moveto(1.0), _atualizar_thumb_lado()))
            entrada.focus_set()
            return "break"

        botoes = tk.Frame(d, bg="#f5f5f7", cursor="arrow")
        botoes.pack(pady=(8, 22))
        BotaoSuave(botoes, "#f5f5f7", "Cancelar", d.destroy,
                   largura=150).pack(side="left", padx=6)
        BotaoSuave(botoes, "#f5f5f7", "Criar", criar,
                   largura=150, destaque=True).pack(side="left",
                                                     padx=6)
        campo.bind("<Return>", criar)
        d.bind("<Escape>", lambda e: d.destroy())
        d.update_idletasks()
        x = janela.winfo_rootx() + (janela.winfo_width() - 400) // 2
        y = janela.winfo_rooty() + (janela.winfo_height() - 306) // 3
        d.geometry(f"400x306+{max(x, 16)}+{max(y, 44)}")
        try:
            from macbook import flutuar_arredondado as _flutuar
            _flutuar(d, raio=26, posicao="manter", w=400, h=306)
        except Exception:
            pass
        # foco depois de arredondar (o withdraw/deiconify do
        # flutuar soltava o teclado do campo)
        d.lift(); d.grab_set(); campo.focar()

    montar_lateral()
    # Adicionar Lista no rodape da lateral, igual ao MacBook:
    # circulo cinza com + desenhado e o texto ao lado.
    adicionar_lista = tk.Canvas(lado, height=44, bg=LADO,
                                highlightthickness=0, bd=0,
                                cursor="hand2")
    adicionar_lista.pack(side="bottom", fill="x", padx=8, pady=10)

    def _desenhar_adicionar(e=None, hover=False):
        w = adicionar_lista.winfo_width()
        if w < 120:
            return
        from PIL import Image, ImageDraw, ImageTk
        E = 4
        im = Image.new("RGB", (w * E, 44 * E), _rgb(LADO))
        if hover:
            _gradiente(im, (2, 2, w - 2, 42), 10,
                       (239, 239, 246), (233, 233, 241), E)
        dr = ImageDraw.Draw(im, "RGBA")
        dr.ellipse([12 * E, 9 * E, 38 * E, 35 * E],
                   fill=(174, 174, 178, 255))
        for pts in ([(19, 22), (31, 22)], [(25, 16), (25, 28)]):
            dr.line([(x * E, y * E) for x, y in pts],
                    fill=(255, 255, 255, 255), width=round(2.2 * E))
        fnt = _fonte("semibold", 15, E)
        if fnt is not None:
            _texto(dr, 48, 22, "Adicionar Lista", fnt,
                   (99, 99, 104), E)
        foto = ImageTk.PhotoImage(im.resize((w, 44), Image.LANCZOS))
        adicionar_lista._foto = foto
        adicionar_lista.delete("all")
        adicionar_lista.create_image(0, 0, anchor="nw", image=foto)

    adicionar_lista.bind("<Configure>", _desenhar_adicionar)
    adicionar_lista.bind("<Enter>",
                         lambda e: _desenhar_adicionar(hover=True))
    adicionar_lista.bind("<Leave>", lambda e: _desenhar_adicionar())
    adicionar_lista.bind("<Button-1>", lambda e: _nova_lista())
    botao_limpar = BotaoSuave(direita, "white", "Limpar concluídos",
                              limpar_concluidos)
    def _entrada_foco(_e=None):
        _pilula_foco["ligado"] = True
        entrada.config(bg="#fdfdff")
        if entrada.get() == "Novo lembrete":
            entrada.delete(0, "end"); entrada.config(fg="#1d1d1f")
        _desenhar_pilula()

    def _entrada_sem_foco(_e=None):
        _pilula_foco["ligado"] = False
        entrada.config(bg="#f4f4f8")
        if not entrada.get().strip():
            entrada.delete(0, "end")
            entrada.insert(0, "Novo lembrete")
            entrada.config(fg="#8e8e93")
        _desenhar_pilula()

    entrada.bind("<FocusIn>", _entrada_foco)
    entrada.bind("<FocusOut>", _entrada_sem_foco)
    # clicar na pilula ou no campo foca de verdade e o placeholder
    # sai ja no clique (sem gerenciador de janelas o clique nao
    # dava foco e digitar caia na lista, onde Espaco conclui)
    def _clicar_entrada(_e=None):
        if entrada.get() == "Novo lembrete":
            entrada.delete(0, "end"); entrada.config(fg="#1d1d1f")
        janela.focus_force(); entrada.focus_set()
        entrada.after(10, entrada.focus_force)
    entrada.bind("<Button-1>", _clicar_entrada, add="+")
    pilula.bind("<Button-1>", _clicar_entrada, add="+")
    entrada.bind("<Return>", adicionar)
    BotaoSuave(rodape, "white", "", adicionar,
               circulo=True).pack(side="right")

    def _digitando():
        foco = janela.focus_get()
        return foco is not None and foco.winfo_class() in (
            "Entry", "Text", "Button")

    def _rolar_para_selecionado():
        # Mantém o lembrete selecionado visível ao navegar pelo
        # teclado numa lista longa, igual aos Lembretes do MacBook.
        janela.update_idletasks()
        caixa = tela.bbox("all")
        if not caixa:
            return
        altura_total = max(1, caixa[3] - caixa[1])
        altura_visivel = max(1, tela.winfo_height())
        if altura_total <= altura_visivel:
            return
        topo_visivel, base_visivel = tela.yview()
        topo = topo_visivel * altura_total
        base = base_visivel * altura_total
        # Cada linha tem 58 px + respiro e o separador: ~63 px.
        # Em Programados cada secao ate o selecionado soma o
        # cabecalho de 42 px.
        cabecalhos = 0
        if estado["lista"] == "Programados" and not estado["busca"]:
            vistas = []
            for i in visiveis()[:estado["sel"] + 1]:
                titulo_secao = secao_programado(i)[1]
                if titulo_secao not in vistas:
                    vistas.append(titulo_secao)
            cabecalhos = len(vistas) * 42
        sel_topo = estado["sel"] * 63 + cabecalhos
        sel_base = sel_topo + 62
        if sel_base > base:
            # Rola o minimo pra base do selecionado aparecer
            # inteira, igual a lista dos Lembretes do MacBook.
            tela.yview_moveto(max(0.0, (sel_base - altura_visivel)
                                      / altura_total))
        elif sel_topo < topo:
            tela.yview_moveto(max(0.0, sel_topo / altura_total))

    def _mover(delta):
        if _digitando() or not visiveis():
            return
        estado["sel"] = max(0, min(estado["sel"] + delta,
                                   len(visiveis()) - 1))
        desenhar()
        _rolar_para_selecionado()

    def _ir_extremo(ultimo):
        if _digitando() or not visiveis():
            return
        estado["sel"] = len(visiveis()) - 1 if ultimo else 0
        desenhar()
        _rolar_para_selecionado()

    def _alternar_selecionado(_e=None):
        if _digitando() or not visiveis():
            return
        alternar(visiveis()[estado["sel"]])

    janela.bind("<Down>", lambda e: _mover(1))
    janela.bind("<Up>", lambda e: _mover(-1))
    # PageUp/PageDown pulam uma página da lista e Home/End vão
    # pro primeiro/último lembrete, igual aos Lembretes do MacBook.
    janela.bind("<Prior>", lambda e: _mover(-6))
    janela.bind("<Next>", lambda e: _mover(6))
    janela.bind("<Home>", lambda e: _ir_extremo(False))
    janela.bind("<End>", lambda e: _ir_extremo(True))
    janela.bind("<space>", _alternar_selecionado)
    # Ctrl+F / Ctrl+N: o Command+F / Command+N dos Lembretes do
    # MacBook — busca e novo lembrete sem tirar a mao do teclado.
    def _focar_busca(_e=None):
        janela.focus_force(); busca.focus_set()
        busca.after(10, busca.focus_force)
        if busca.get() != "Buscar":
            busca.select_range(0, "end")
        return "break"
    def _focar_novo(_e=None):
        janela.focus_force(); entrada.focus_set()
        entrada.after(10, entrada.focus_force)
        if entrada.get() != "Novo lembrete":
            entrada.select_range(0, "end")
        return "break"
    janela.bind("<Control-f>", _focar_busca)
    janela.bind("<Control-F>", _focar_busca)
    janela.bind("<Control-n>", _focar_novo)
    janela.bind("<Control-N>", _focar_novo)
    # Ctrl+D: o Command+D dos Lembretes do MacBook — duplica o
    # selecionado logo abaixo do original, pendente de novo (mesmo
    # se o original estava concluído) e com a data de agora, já
    # selecionado pra concluir/editar sem tirar a mão do teclado.
    def _duplicar_selecionado(_e=None):
        lista_vis = visiveis()
        if not lista_vis:
            return "break"
        _duplicar(lista_vis[estado["sel"]])
        _rolar_para_selecionado()
        return "break"
    janela.bind("<Control-d>", _duplicar_selecionado)
    janela.bind("<Control-D>", _duplicar_selecionado)
    # Ctrl+Shift+F: o Command+Shift+F dos Lembretes do MacBook —
    # sinaliza/dessinaliza o selecionado sem tirar a mao do teclado.
    def _sinalizar_selecionado(_e=None):
        if _digitando() or not visiveis():
            return "break"
        sinalizar(visiveis()[estado["sel"]])
        return "break"
    janela.bind("<Control-Shift-f>", _sinalizar_selecionado)
    janela.bind("<Control-Shift-F>", _sinalizar_selecionado)
    # Ctrl+I: o Command+I dos Lembretes do MacBook — Detalhes do
    # selecionado sem tirar a mao do teclado.
    def _detalhes_selecionado(_e=None):
        if not visiveis():
            return "break"
        _detalhes(visiveis()[estado["sel"]])
        return "break"
    janela.bind("<Control-i>", _detalhes_selecionado)
    janela.bind("<Control-I>", _detalhes_selecionado)
    # Ctrl+Backspace: o Cmd+Delete dos Lembretes do MacBook —
    # apaga o selecionado, fora dos campos de texto.
    def _apagar_selecionado(_e=None):
        foco = janela.focus_get()
        if foco is not None and foco.winfo_class() in (
                "Entry", "Text", "Button"):
            return None
        if not visiveis():
            return "break"
        remover(visiveis()[estado["sel"]])
        return "break"
    janela.bind("<Control-BackSpace>", _apagar_selecionado)
    janela.bind("<Command-BackSpace>", _apagar_selecionado)
    def _normalizados(lista):
        saida = []
        for i in lista:
            prio = i.get("prioridade") or 0
            saida.append({
                "texto": i.get("texto", ""),
                "feito": bool(i.get("feito")),
                "lista": i.get("lista", "Lembretes"),
                "data": i.get("data", ""),
                "sinalizado": bool(i.get("sinalizado")),
                "notas": str(i.get("notas", "")),
                "prioridade": max(0, min(3, int(prio)))
                if str(prio).isdigit() else 0})
        return saida

    _assinatura_arquivo = [None]

    def _vigiar_arquivo():
        # o iPhone (Ponte) mexe no mesmo lembretes.json: com a
        # janela aberta, recarrega sozinho em ate 2 s. Salvamento
        # proprio nao recarrega (conteudo igual), e com a folha
        # de Detalhes aberta espera ela fechar pra nao perder a
        # edicao em curso.
        try:
            st = os.stat(ARQUIVO)
            assinatura = (st.st_mtime_ns, st.st_size)
        except Exception:
            assinatura = None
        if assinatura != _assinatura_arquivo[0]:
            if janela.grab_current() is not None:
                janela.after(1000, _vigiar_arquivo)
                return
            _assinatura_arquivo[0] = assinatura
            if assinatura is not None:
                novos = carregar()
                if _normalizados(novos) != _normalizados(itens):
                    itens[:] = novos
                    novas_listas = carregar_listas()
                    if novas_listas != listas_extra:
                        listas_extra[:] = novas_listas
                        montar_lateral()
                    desenhar()
        janela.after(2000, _vigiar_arquivo)

    desenhar()
    janela.after(2000, _vigiar_arquivo)
    janela.mainloop()


if __name__ == "__main__":
    main()
