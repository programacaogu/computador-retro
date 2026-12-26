#!/usr/bin/env python3
"""Muft — a linguagem de programação própria do Computador Retrô.

Pedido do Gustavo (2026-12-16): "Cria um playground q ensina a
programar uma linguagem própria de programação para criar os
próprios apps, o muft".

Muft é português simples, feita pra criar apps de verdade:

    app "Contador"
    cor "#34c759"
    variavel pontos = 0

    tela "Contador" {
      texto "Pontos: {pontos}" grande
      botao "+1 ponto" ao clicar {
        pontos = pontos + 1
        se pontos == 10 entao {
          mostrar "Você chegou a 10 pontos!"
        }
      }
      botao "Zerar" ao clicar { pontos = 0 }
    }

Este arquivo é o interpretador de verdade: analisador (lexer +
parser) e motor de execução, com erros amigáveis em português
apontando a linha. Segurança: a linguagem NÃO tem comando de
arquivo, rede, terminal, apagar, instalar ou enviar — um app Muft
só desenha a própria tela e mexe nas próprias variáveis. Laços têm
teto de repetições pra nenhum app travar o computador.

Uso:
  muft.py --teste            testes do interpretador
  muft.py arquivo.muft       roda sem tela e mostra as mensagens
"""
import json, math, os, random, re, sys, unicodedata

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HOME, ".local/share/computador-retro")
PASTA_PROJETOS = os.path.join(DATA, "muft-projetos")
PASTA_APPS = os.path.join(DATA, "muft-apps")
REGISTRO = os.path.join(DATA, "muft-apps.json")
MAX_REPETICOES = 10000
MAX_PROFUNDIDADE = 60


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t).lower())
                   if not unicodedata.combining(c))


class ErroMuft(Exception):
    """Erro amigável, em português, com a linha do problema."""

    def __init__(self, mensagem, linha=None):
        self.linha = linha
        if linha:
            mensagem = f"Linha {linha}: {mensagem}"
        super().__init__(mensagem)


# ------------------------------------------------------------------
# Analisador léxico
# ------------------------------------------------------------------
PALAVRAS = {
    "app", "tela", "texto", "botao", "campo", "interruptor",
    "variavel", "se", "entao", "senao", "repita", "vezes", "para",
    "cada", "em", "mostrar", "funcao", "retorna", "cor", "fundo",
    "ir", "ao", "clicar", "grande", "pequeno", "medio", "verdadeiro",
    "falso", "e", "ou", "nao", "espacador", "circulo", "esperar",
    "adicionar", "remover", "titulo",
}


class Token:
    __slots__ = ("tipo", "valor", "linha")

    def __init__(self, tipo, valor, linha):
        self.tipo, self.valor, self.linha = tipo, valor, linha

    def __repr__(self):
        return f"<{self.tipo} {self.valor!r} L{self.linha}>"


def analisar_lexico(codigo):
    tokens, i, linha, n = [], 0, 1, len(codigo)
    while i < n:
        c = codigo[i]
        if c == "\n":
            linha += 1; i += 1; continue
        if c in " \t\r":
            i += 1; continue
        if c == "#" or codigo.startswith("//", i):
            while i < n and codigo[i] != "\n":
                i += 1
            continue
        if c == '"':
            j, texto = i + 1, ""
            while j < n and codigo[j] != '"':
                if codigo[j] == "\n":
                    raise ErroMuft(
                        'faltou fechar as aspas do texto. '
                        'Exemplo: texto "Olá"', linha)
                if codigo[j] == "\\" and j + 1 < n:
                    texto += {"n": "\n", '"': '"', "\\": "\\"}.get(
                        codigo[j + 1], codigo[j + 1])
                    j += 2
                else:
                    texto += codigo[j]; j += 1
            if j >= n:
                raise ErroMuft('faltou fechar as aspas do texto. '
                               'Exemplo: texto "Olá"', linha)
            tokens.append(Token("texto", texto, linha)); i = j + 1; continue
        if c.isdigit():
            m = re.match(r"\d+(?:[.,]\d+)?", codigo[i:])
            bruto = m.group(0)
            valor = float(bruto.replace(",", ".")) \
                if ("," in bruto or "." in bruto) else int(bruto)
            tokens.append(Token("numero", valor, linha))
            i += len(bruto); continue
        if c.isalpha() or c == "_":
            m = re.match(r"[^\W\d_][\w]*", codigo[i:], re.UNICODE)
            palavra = m.group(0)
            chave = sem_acento(palavra)
            if chave in PALAVRAS:
                tokens.append(Token("palavra", chave, linha))
            else:
                tokens.append(Token("nome", palavra, linha))
            i += len(palavra); continue
        dois = codigo[i:i + 2]
        if dois in ("==", "!=", "<=", ">=", "+=", "-="):
            tokens.append(Token("simbolo", dois, linha)); i += 2; continue
        if c in "{}()[],=<>+-*/%":
            tokens.append(Token("simbolo", c, linha)); i += 1; continue
        raise ErroMuft(f'não entendi o símbolo "{c}" aqui.', linha)
    tokens.append(Token("fim", "", linha))
    return tokens


# ------------------------------------------------------------------
# Parser (AST em tuplas: (tipo, linha, ...))
# ------------------------------------------------------------------
class Parser:
    def __init__(self, tokens):
        self.tokens, self.pos = tokens, 0

    def atual(self):
        return self.tokens[self.pos]

    def avancar(self):
        t = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return t

    def eh(self, tipo, valor=None):
        t = self.atual()
        return t.tipo == tipo and (valor is None or t.valor == valor)

    def palavra(self, *valores):
        return self.eh("palavra") and self.atual().valor in valores

    def esperar_simbolo(self, simbolo, dica=""):
        t = self.atual()
        if not self.eh("simbolo", simbolo):
            raise ErroMuft(
                f'esperava "{simbolo}" aqui'
                + (f". {dica}" if dica else
                   f', mas achei "{t.valor or "o fim do código"}".'),
                t.linha)
        return self.avancar()

    def esperar_palavra(self, palavra, dica=""):
        t = self.atual()
        if not self.palavra(palavra):
            raise ErroMuft(f'esperava a palavra "{palavra}" aqui'
                           + (f". {dica}" if dica else "."), t.linha)
        return self.avancar()

    def nome(self, o_que="um nome"):
        t = self.atual()
        if t.tipo != "nome":
            raise ErroMuft(f"esperava {o_que} aqui, mas achei "
                           f'"{t.valor or "o fim do código"}".', t.linha)
        return self.avancar()

    # ---- programa / blocos ----
    def programa(self):
        comandos = []
        while not self.eh("fim"):
            comandos.append(self.comando(topo=True))
        return comandos

    def bloco(self):
        self.esperar_simbolo("{", 'Abra o bloco com { e feche com }.')
        comandos = []
        while not self.eh("simbolo", "}"):
            if self.eh("fim"):
                raise ErroMuft("faltou fechar o bloco com }.",
                               self.atual().linha)
            comandos.append(self.comando())
        self.avancar()
        return comandos

    def comando(self, topo=False):
        t = self.atual()
        if t.tipo == "palavra":
            p = t.valor
            if p == "app":
                self.avancar()
                nome = self.expressao()
                return ("app", t.linha, nome)
            if p in ("cor", "fundo"):
                self.avancar()
                return (p, t.linha, self.expressao())
            if p == "tela":
                self.avancar()
                nome = self.expressao()
                return ("tela", t.linha, nome, self.bloco())
            if p == "variavel":
                self.avancar()
                nome = self.nome("o nome da variável")
                self.esperar_simbolo(
                    "=", 'Exemplo: variavel pontos = 0')
                return ("variavel", t.linha, nome.valor,
                        self.expressao())
            if p == "se":
                self.avancar()
                cond = self.expressao()
                self.esperar_palavra(
                    "entao", 'Exemplo: se pontos > 5 entao { ... }')
                entao = self.bloco()
                senao = []
                if self.palavra("senao"):
                    self.avancar()
                    senao = self.bloco()
                return ("se", t.linha, cond, entao, senao)
            if p == "repita":
                self.avancar()
                vezes = self.expressao()
                self.esperar_palavra(
                    "vezes", "Exemplo: repita 3 vezes { ... }")
                return ("repita", t.linha, vezes, self.bloco())
            if p == "para":
                self.avancar()
                self.esperar_palavra("cada", "Exemplo: para cada "
                                      "item em lista { ... }")
                item = self.nome("o nome de cada item")
                self.esperar_palavra("em")
                lista = self.expressao()
                return ("para_cada", t.linha, item.valor, lista,
                        self.bloco())
            if p == "mostrar":
                self.avancar()
                return ("mostrar", t.linha, self.expressao())
            if p == "funcao":
                self.avancar()
                nome = self.nome("o nome da função")
                self.esperar_simbolo("(")
                params = []
                while not self.eh("simbolo", ")"):
                    params.append(self.nome("o nome do parâmetro").valor)
                    if self.eh("simbolo", ","):
                        self.avancar()
                    else:
                        break
                self.esperar_simbolo(")")
                return ("funcao", t.linha, nome.valor, params,
                        self.bloco())
            if p == "retorna":
                self.avancar()
                return ("retorna", t.linha, self.expressao())
            if p == "ir":
                self.avancar()
                self.esperar_palavra("para", 'Exemplo: ir para "Quiz"')
                return ("ir", t.linha, self.expressao())
            if p == "esperar":
                self.avancar()
                return ("esperar", t.linha, self.expressao())
            if p in ("adicionar", "remover"):
                self.avancar()
                valor = self.expressao()
                self.esperar_palavra(
                    "em" if p == "adicionar" else "de"
                    if False else "em",
                    f"Exemplo: {p} \"maçã\" em compras")
                lista = self.nome("o nome da lista")
                return (p, t.linha, valor, lista.valor)
            if p in ("texto", "titulo", "botao", "campo",
                     "interruptor", "espacador", "circulo"):
                return self.elemento()
            raise ErroMuft(
                f'a palavra "{p}" não começa um comando aqui. '
                "Comandos: texto, botao, variavel, se, repita, "
                "mostrar, tela...", t.linha)
        if t.tipo == "nome":
            nome = self.avancar()
            if self.eh("simbolo", "=") or self.eh("simbolo", "+=") \
                    or self.eh("simbolo", "-="):
                op = self.avancar().valor
                return ("atribuir", t.linha, nome.valor, op,
                        self.expressao())
            # chamada de função sozinha: saudar()
            self.pos -= 1
            return ("expressao", t.linha, self.expressao())
        raise ErroMuft(
            f'não entendi "{t.valor}" aqui. Um comando começa com '
            "texto, botao, variavel, se, repita, mostrar...", t.linha)

    def elemento(self):
        t = self.avancar()
        p = t.valor
        if p == "espacador":
            return ("espacador", t.linha)
        if p == "circulo":
            cor = self.expressao() if self.atual().tipo == "texto" \
                else None
            return ("circulo", t.linha, cor)
        if p in ("texto", "titulo"):
            valor = self.expressao()
            tamanho = "grande" if p == "titulo" else "medio"
            cor = None
            while True:
                if self.palavra("grande", "medio", "pequeno"):
                    tamanho = self.avancar().valor
                elif self.palavra("cor"):
                    self.avancar(); cor = self.expressao()
                else:
                    break
            return ("texto", t.linha, valor, tamanho, cor)
        if p == "botao":
            rotulo = self.expressao()
            cor = None
            if self.palavra("cor"):
                self.avancar(); cor = self.expressao()
            self.esperar_palavra(
                "ao", 'Exemplo: botao "Clicar" ao clicar { ... }')
            self.esperar_palavra("clicar")
            return ("botao", t.linha, rotulo, cor, self.bloco())
        if p == "campo":
            nome = self.nome("o nome da variável do campo")
            dica = self.expressao() if self.atual().tipo == "texto" \
                else None
            return ("campo", t.linha, nome.valor, dica)
        if p == "interruptor":
            nome = self.nome("o nome da variável do interruptor")
            rotulo = self.expressao() \
                if self.atual().tipo == "texto" else None
            return ("interruptor", t.linha, nome.valor, rotulo)
        raise ErroMuft(f'elemento "{p}" desconhecido.', t.linha)

    # ---- expressões ----
    def expressao(self):
        return self.ou()

    def ou(self):
        esq = self.e()
        while self.palavra("ou"):
            t = self.avancar()
            esq = ("ou", t.linha, esq, self.e())
        return esq

    def e(self):
        esq = self.comparacao()
        while self.palavra("e"):
            t = self.avancar()
            esq = ("e", t.linha, esq, self.comparacao())
        return esq

    def comparacao(self):
        esq = self.soma()
        while self.atual().tipo == "simbolo" and \
                self.atual().valor in ("==", "!=", "<", ">", "<=", ">="):
            t = self.avancar()
            esq = ("comparar", t.linha, t.valor, esq, self.soma())
        return esq

    def soma(self):
        esq = self.produto()
        while self.atual().tipo == "simbolo" and \
                self.atual().valor in ("+", "-"):
            t = self.avancar()
            esq = ("conta", t.linha, t.valor, esq, self.produto())
        return esq

    def produto(self):
        esq = self.unario()
        while self.atual().tipo == "simbolo" and \
                self.atual().valor in ("*", "/", "%"):
            t = self.avancar()
            esq = ("conta", t.linha, t.valor, esq, self.unario())
        return esq

    def unario(self):
        t = self.atual()
        if self.palavra("nao"):
            self.avancar()
            return ("nao", t.linha, self.unario())
        if self.eh("simbolo", "-"):
            self.avancar()
            return ("negativo", t.linha, self.unario())
        return self.primario()

    def primario(self):
        t = self.atual()
        if t.tipo == "numero":
            self.avancar(); return ("numero", t.linha, t.valor)
        if t.tipo == "texto":
            self.avancar(); return ("texto_literal", t.linha, t.valor)
        if self.palavra("verdadeiro", "falso"):
            self.avancar()
            return ("logico", t.linha, t.valor == "verdadeiro")
        if t.tipo == "nome":
            self.avancar()
            if self.eh("simbolo", "("):
                self.avancar()
                args = []
                while not self.eh("simbolo", ")"):
                    args.append(self.expressao())
                    if self.eh("simbolo", ","):
                        self.avancar()
                    else:
                        break
                self.esperar_simbolo(")")
                return ("chamada", t.linha, t.valor, args)
            if self.eh("simbolo", "["):
                self.avancar()
                indice = self.expressao()
                self.esperar_simbolo("]")
                return ("indice", t.linha, t.valor, indice)
            return ("variavel_ref", t.linha, t.valor)
        if self.eh("simbolo", "("):
            self.avancar()
            dentro = self.expressao()
            self.esperar_simbolo(")")
            return dentro
        if self.eh("simbolo", "["):
            self.avancar()
            itens = []
            while not self.eh("simbolo", "]"):
                itens.append(self.expressao())
                if self.eh("simbolo", ","):
                    self.avancar()
                else:
                    break
            self.esperar_simbolo("]")
            return ("lista", t.linha, itens)
        raise ErroMuft(
            f'esperava um valor (número, "texto" ou variável), '
            f'mas achei "{t.valor or "o fim do código"}".', t.linha)


def analisar(codigo):
    return Parser(analisar_lexico(codigo)).programa()


# ------------------------------------------------------------------
# Motor de execução
# ------------------------------------------------------------------
class Retorno(Exception):
    def __init__(self, valor):
        self.valor = valor


def para_texto(valor):
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "verdadeiro" if valor else "falso"
    if isinstance(valor, float):
        if valor == int(valor) and abs(valor) < 1e15:
            return f"{int(valor):,}".replace(",", ".")
        return ("%f" % valor).rstrip("0").rstrip(".").replace(".", ",")
    if isinstance(valor, int):
        return f"{valor:,}".replace(",", ".")
    if isinstance(valor, list):
        return ", ".join(para_texto(v) for v in valor)
    return str(valor)


def _numero(valor, linha):
    if isinstance(valor, bool):
        return 1 if valor else 0
    if isinstance(valor, (int, float)):
        return valor
    try:
        return float(str(valor).replace(".", "").replace(",", ".")
                     if re.fullmatch(r"-?[\d.]+,\d+", str(valor))
                     else str(valor).replace(",", "."))
    except (TypeError, ValueError):
        raise ErroMuft(f'"{para_texto(valor)}" não é um número pra '
                       "fazer conta.", linha)


class MuftApp:
    """Um app Muft carregado: variáveis, telas e elementos da tela
    atual. A prévia do Playground e o app exportado usam o mesmo
    motor; nos testes roda sem tela (clicar pelo nome do botão)."""

    def __init__(self, codigo, ao_mostrar=None):
        self.codigo = codigo
        self.programa = analisar(codigo)
        self.nome = "Meu App"
        self.cor = "#0071e3"
        self.fundo = "#ffffff"
        self.variaveis = {}
        self.funcoes = {}
        self.telas = {}          # nome -> comandos
        self.ordem_telas = []
        self.tela_atual = None
        self.elementos = []      # elementos da tela atual (dicts)
        self.mensagens = []
        self.ao_mostrar = ao_mostrar
        self._repeticoes = 0
        self._profundidade = 0
        self._preparar()

    # ---- preparação: app/cor/fundo/variáveis/funções/telas ----
    def _preparar(self):
        soltos = []
        for cmd in self.programa:
            tipo = cmd[0]
            if tipo == "app":
                self.nome = para_texto(self._valor(cmd[2], {}))
            elif tipo == "cor":
                self.cor = para_texto(self._valor(cmd[2], {}))
            elif tipo == "fundo":
                self.fundo = para_texto(self._valor(cmd[2], {}))
            elif tipo == "tela":
                nome = para_texto(self._valor(cmd[2], {}))
                if nome not in self.telas:
                    self.ordem_telas.append(nome)
                self.telas[nome] = cmd[3]
            elif tipo == "funcao":
                self.funcoes[cmd[2]] = (cmd[3], cmd[4])
            elif tipo in ("variavel", "atribuir"):
                self._executar([cmd], {})
            else:
                soltos.append(cmd)
        if not self.telas:
            self.telas = {self.nome: soltos}
            self.ordem_telas = [self.nome]
        elif soltos:
            # comandos soltos fora de tela entram na primeira tela
            primeira = self.ordem_telas[0]
            self.telas[primeira] = soltos + self.telas[primeira]
        self.tela_atual = self.ordem_telas[0]
        self.renderizar()

    # ---- valores ----
    def _interpolar(self, texto, locais):
        # "Pontos: {pontos}" e ate "Total: {pontos + 1}" / {tamanho(x)}
        def trocar(m):
            dentro = m.group(1).strip()
            try:
                parser = Parser(analisar_lexico(dentro))
                expr = parser.expressao()
                if not parser.eh("fim"):
                    return m.group(0)
                return para_texto(self._valor(expr, locais))
            except ErroMuft:
                return m.group(0)
        return re.sub(r"\{([^{}]+)\}", trocar, texto)

    def _valor(self, expr, locais):
        tipo, linha = expr[0], expr[1]
        if tipo == "numero" or tipo == "logico":
            return expr[2]
        if tipo == "texto_literal":
            return self._interpolar(expr[2], locais)
        if tipo == "lista":
            return [self._valor(e, locais) for e in expr[2]]
        if tipo == "variavel_ref":
            nome = expr[2]
            if nome in locais:
                return locais[nome]
            if nome in self.variaveis:
                return self.variaveis[nome]
            raise ErroMuft(
                f'a variável "{nome}" ainda não existe. Crie ela '
                f"antes: variavel {nome} = 0", linha)
        if tipo == "indice":
            lista = self._valor(("variavel_ref", linha, expr[2]), locais)
            indice = int(_numero(self._valor(expr[3], locais), linha))
            if not isinstance(lista, list):
                raise ErroMuft(f'"{expr[2]}" não é uma lista.', linha)
            if indice < 1 or indice > len(lista):
                raise ErroMuft(
                    f"a lista {expr[2]} tem {len(lista)} item(ns); "
                    f"não existe o item {indice}. "
                    "(No Muft a contagem começa no 1.)", linha)
            return lista[indice - 1]
        if tipo == "negativo":
            return -_numero(self._valor(expr[2], locais), linha)
        if tipo == "nao":
            return not self._verdade(self._valor(expr[2], locais))
        if tipo == "e":
            return self._verdade(self._valor(expr[2], locais)) and \
                self._verdade(self._valor(expr[3], locais))
        if tipo == "ou":
            return self._verdade(self._valor(expr[2], locais)) or \
                self._verdade(self._valor(expr[3], locais))
        if tipo == "comparar":
            op = expr[2]
            a = self._valor(expr[3], locais)
            b = self._valor(expr[4], locais)
            if op in ("==", "!="):
                igual = para_texto(a) == para_texto(b) \
                    if isinstance(a, str) or isinstance(b, str) \
                    else a == b
                return igual if op == "==" else not igual
            na, nb = _numero(a, linha), _numero(b, linha)
            return {"<": na < nb, ">": na > nb,
                    "<=": na <= nb, ">=": na >= nb}[op]
        if tipo == "conta":
            op = expr[2]
            a = self._valor(expr[3], locais)
            b = self._valor(expr[4], locais)
            if op == "+" and (isinstance(a, str) or isinstance(b, str)):
                return para_texto(a) + para_texto(b)
            na, nb = _numero(a, linha), _numero(b, linha)
            if op == "+":
                r = na + nb
            elif op == "-":
                r = na - nb
            elif op == "*":
                r = na * nb
            elif op == "/":
                if nb == 0:
                    raise ErroMuft("não dá pra dividir por zero.",
                                   linha)
                r = na / nb
            else:
                if nb == 0:
                    raise ErroMuft("não dá pra dividir por zero.",
                                   linha)
                r = na % nb
            return int(r) if float(r) == int(r) and \
                isinstance(na, int) and isinstance(nb, int) else r
        if tipo == "chamada":
            return self._chamar(expr[2],
                                [self._valor(a, locais)
                                 for a in expr[3]], linha)
        raise ErroMuft("expressão que eu não entendi.", linha)

    def _verdade(self, valor):
        if isinstance(valor, bool):
            return valor
        if isinstance(valor, (int, float)):
            return valor != 0
        if isinstance(valor, str):
            return sem_acento(valor) not in ("", "falso", "nao")
        return bool(valor)

    def _chamar(self, nome, args, linha):
        chave = sem_acento(nome)
        embutidas = {
            "tamanho": lambda a: len(a[0]) if a else 0,
            "maiusculas": lambda a: para_texto(a[0]).upper(),
            "minusculas": lambda a: para_texto(a[0]).lower(),
            "numero": lambda a: _numero(a[0], linha),
            "texto": lambda a: para_texto(a[0]),
            "arredondar": lambda a: round(_numero(a[0], linha)),
            "aleatorio": lambda a: random.randint(
                int(_numero(a[0], linha)), int(_numero(a[1], linha))),
            "somar": lambda a: sum(_numero(v, linha) for v in a[0])
            if a and isinstance(a[0], list)
            else sum(_numero(v, linha) for v in a),
        }
        if chave in embutidas:
            try:
                return embutidas[chave](args)
            except ErroMuft:
                raise
            except Exception:
                raise ErroMuft(f'a função "{nome}" recebeu algo '
                               "que ela não entende.", linha)
        if nome in self.funcoes:
            params, corpo = self.funcoes[nome]
            if len(args) != len(params):
                raise ErroMuft(
                    f'a função "{nome}" espera {len(params)} '
                    f"valor(es), mas recebeu {len(args)}.", linha)
            if self._profundidade >= MAX_PROFUNDIDADE:
                raise ErroMuft("função chamando função sem parar; "
                               "parei pra não travar.", linha)
            self._profundidade += 1
            try:
                self._executar(corpo, dict(zip(params, args)))
            except Retorno as r:
                return r.valor
            finally:
                self._profundidade -= 1
            return None
        raise ErroMuft(
            f'não conheço a função "{nome}". Funções prontas: '
            "tamanho, maiusculas, minusculas, numero, texto, "
            "arredondar, aleatorio, somar. Ou crie a sua com "
            f"funcao {nome}() {{ ... }}", linha)

    # ---- execução ----
    def _executar(self, comandos, locais, coletar=None):
        for cmd in comandos:
            tipo, linha = cmd[0], cmd[1]
            if tipo == "variavel":
                self.variaveis[cmd[2]] = self._valor(cmd[3], locais)
            elif tipo == "atribuir":
                nome, op = cmd[2], cmd[3]
                valor = self._valor(cmd[4], locais)
                if op == "=":
                    if nome in locais:
                        locais[nome] = valor
                    else:
                        self.variaveis[nome] = valor
                else:
                    atual = locais.get(nome, self.variaveis.get(nome, 0))
                    novo = _numero(atual, linha) + \
                        (_numero(valor, linha) if op == "+="
                         else -_numero(valor, linha))
                    if nome in locais:
                        locais[nome] = novo
                    else:
                        self.variaveis[nome] = novo
            elif tipo == "mostrar":
                mensagem = para_texto(self._valor(cmd[2], locais))
                self.mensagens.append(mensagem)
                if self.ao_mostrar:
                    self.ao_mostrar(mensagem)
            elif tipo == "se":
                ramo = cmd[3] if self._verdade(
                    self._valor(cmd[2], locais)) else cmd[4]
                self._executar(ramo, locais, coletar)
            elif tipo == "repita":
                vezes = int(_numero(self._valor(cmd[2], locais), linha))
                for _ in range(max(0, vezes)):
                    self._contar_repeticao(linha)
                    self._executar(cmd[3], locais, coletar)
            elif tipo == "para_cada":
                lista = self._valor(cmd[3], locais)
                if not isinstance(lista, list):
                    raise ErroMuft("para cada precisa de uma lista, "
                                   'exemplo: variavel frutas = '
                                   '["maçã", "banana"]', linha)
                for item in list(lista):
                    self._contar_repeticao(linha)
                    filho = dict(locais); filho[cmd[2]] = item
                    self._executar(cmd[4], filho, coletar)
            elif tipo == "adicionar":
                lista = self.variaveis.get(cmd[3])
                if not isinstance(lista, list):
                    raise ErroMuft(f'"{cmd[3]}" não é uma lista. '
                                   f"Crie: variavel {cmd[3]} = []",
                                   linha)
                lista.append(self._valor(cmd[2], locais))
            elif tipo == "remover":
                lista = self.variaveis.get(cmd[3])
                if not isinstance(lista, list):
                    raise ErroMuft(f'"{cmd[3]}" não é uma lista.',
                                   linha)
                valor = self._valor(cmd[2], locais)
                if valor in lista:
                    lista.remove(valor)
            elif tipo == "funcao":
                self.funcoes[cmd[2]] = (cmd[3], cmd[4])
            elif tipo == "retorna":
                raise Retorno(self._valor(cmd[2], locais))
            elif tipo == "ir":
                destino = para_texto(self._valor(cmd[2], locais))
                if destino not in self.telas:
                    raise ErroMuft(
                        f'não existe a tela "{destino}". Telas: '
                        + ", ".join(self.ordem_telas), linha)
                self.tela_atual = destino
            elif tipo == "esperar":
                # na tela, quem espera é a interface; sem tela, ignora
                segundos = _numero(self._valor(cmd[2], locais), linha)
                if coletar is not None:
                    coletar.append({"tipo": "esperar",
                                    "segundos": min(segundos, 10)})
            elif tipo == "expressao":
                self._valor(cmd[2], locais)
            elif tipo in ("app", "cor", "fundo"):
                pass
            elif tipo == "tela":
                nome = para_texto(self._valor(cmd[2], locais))
                self.telas[nome] = cmd[3]
                if nome not in self.ordem_telas:
                    self.ordem_telas.append(nome)
            elif tipo in ("texto", "botao", "campo", "interruptor",
                          "espacador", "circulo"):
                if coletar is not None:
                    coletar.append(self._elemento(cmd, locais))
            else:
                raise ErroMuft(f'comando "{tipo}" desconhecido.', linha)

    def _contar_repeticao(self, linha):
        self._repeticoes += 1
        if self._repeticoes > MAX_REPETICOES:
            raise ErroMuft("repetiu demais e parei pra não travar "
                           "o computador. Confira o repita/para cada.",
                           linha)

    def _elemento(self, cmd, locais):
        tipo, linha = cmd[0], cmd[1]
        if tipo == "texto":
            return {"tipo": "texto",
                    "valor": para_texto(self._valor(cmd[2], locais)),
                    "tamanho": cmd[3],
                    "cor": para_texto(self._valor(cmd[4], locais))
                    if cmd[4] else None}
        if tipo == "botao":
            captura = dict(locais)
            return {"tipo": "botao",
                    "rotulo": para_texto(self._valor(cmd[2], locais)),
                    "cor": para_texto(self._valor(cmd[3], locais))
                    if cmd[3] else None,
                    "acao": lambda c=cmd[4], l=captura:
                        self._executar(c, dict(l))}
        if tipo == "campo":
            nome = cmd[2]
            self.variaveis.setdefault(nome, "")
            return {"tipo": "campo", "nome": nome,
                    "dica": para_texto(self._valor(cmd[3], locais))
                    if cmd[3] else "Digite aqui",
                    "valor": para_texto(self.variaveis.get(nome, ""))}
        if tipo == "interruptor":
            nome = cmd[2]
            self.variaveis.setdefault(nome, False)
            return {"tipo": "interruptor", "nome": nome,
                    "rotulo": para_texto(self._valor(cmd[3], locais))
                    if cmd[3] else nome,
                    "ligado": self._verdade(self.variaveis.get(nome))}
        if tipo == "circulo":
            return {"tipo": "circulo",
                    "cor": para_texto(self._valor(cmd[2], locais))
                    if cmd[2] else self.cor}
        return {"tipo": "espacador"}

    # ---- API pra interface e testes ----
    def renderizar(self):
        self._repeticoes = 0
        elementos = []
        self._executar(self.telas[self.tela_atual], {}, elementos)
        self.elementos = elementos
        return elementos

    def clicar(self, rotulo):
        """Clica num botão pelo nome (testes e interface)."""
        for el in self.elementos:
            if el["tipo"] == "botao" and el["rotulo"] == rotulo:
                self._repeticoes = 0
                el["acao"]()
                self.renderizar()
                return True
        raise ErroMuft(f'não achei o botão "{rotulo}" nesta tela. '
                       "Botões: " + ", ".join(
                           e["rotulo"] for e in self.elementos
                           if e["tipo"] == "botao"))

    def definir_campo(self, nome, valor):
        self.variaveis[nome] = valor
        self.renderizar()

    def alternar(self, nome, ligado):
        self.variaveis[nome] = bool(ligado)
        self.renderizar()

    def textos(self):
        return [e["valor"] for e in self.elementos
                if e["tipo"] == "texto"]


def carregar(codigo, ao_mostrar=None):
    return MuftApp(codigo, ao_mostrar=ao_mostrar)


# ------------------------------------------------------------------
# Registro de apps criados (Biblioteca / Launcher / Spotlight / Dock)
# ------------------------------------------------------------------
def slug(nome):
    s = re.sub(r"[^a-z0-9]+", "-", sem_acento(nome)).strip("-")
    return s or "meu-app"


def apps_registrados():
    try:
        with open(REGISTRO, encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, list) else []
    except Exception:
        return []


def registrar_app(nome, codigo, cor="#0071e3"):
    """Salva o app Muft como app de verdade: arquivo .muft próprio +
    entrada no registro que Biblioteca/Spotlight leem. Devolve o
    registro {id, nome, arquivo, cor}."""
    os.makedirs(PASTA_APPS, exist_ok=True)
    app_id = slug(nome)
    arquivo = os.path.join(PASTA_APPS, app_id + ".muft")
    with open(arquivo, "w", encoding="utf-8") as f:
        f.write(codigo)
    registro = {"id": app_id, "nome": nome, "arquivo": arquivo,
                "cor": cor}
    lista = [a for a in apps_registrados() if a.get("id") != app_id]
    lista.append(registro)
    os.makedirs(DATA, exist_ok=True)
    with open(REGISTRO, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=1)
    return registro


def comando_abrir(registro):
    return (f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/muft_playground.py" rodar '
            f'"{registro["arquivo"]}"')


# ------------------------------------------------------------------
def _teste():
    contador = '''
app "Contador"
cor "#34c759"
variavel pontos = 0
tela "Contador" {
  texto "Pontos: {pontos}" grande
  botao "+1 ponto" ao clicar {
    pontos = pontos + 1
    se pontos == 3 entao { mostrar "Chegou a 3!" }
  }
  botao "Zerar" ao clicar { pontos = 0 }
}
'''
    app = carregar(contador)
    assert app.nome == "Contador" and app.cor == "#34c759"
    assert app.textos() == ["Pontos: 0"], app.textos()
    for _ in range(3):
        app.clicar("+1 ponto")
    assert app.variaveis["pontos"] == 3
    assert app.mensagens == ["Chegou a 3!"], app.mensagens
    assert app.textos() == ["Pontos: 3"]
    app.clicar("Zerar")
    assert app.variaveis["pontos"] == 0

    logica = '''
variavel frutas = ["maçã", "banana"]
variavel total = 0
funcao dobro(n) { retorna n * 2 }
tela "Teste" {
  repita 3 vezes { total = total + dobro(2) }
  para cada fruta em frutas { texto fruta }
  texto "Total: {total} de {tamanho(frutas)} frutas"
  se total > 10 e nao falso entao { texto "passou" } senao { texto "não" }
}
'''
    app = carregar(logica)
    assert app.textos() == ["maçã", "banana",
                            "Total: 12 de 2 frutas", "passou"], \
        app.textos()

    campo = '''
variavel nome = ""
tela "Oi" {
  campo nome "Seu nome"
  botao "Saudar" ao clicar { mostrar "Olá, {nome}!" }
}
'''
    app = carregar(campo)
    app.definir_campo("nome", "Gustavo")
    app.clicar("Saudar")
    assert app.mensagens == ["Olá, Gustavo!"]

    telas = '''
tela "Início" { botao "Ir" ao clicar { ir para "Fim" } }
tela "Fim" { texto "chegou" }
'''
    app = carregar(telas)
    app.clicar("Ir")
    assert app.tela_atual == "Fim" and app.textos() == ["chegou"]

    for codigo_ruim, trecho in (
            ('texto "sem fechar', "aspas"),
            ("variavel x = y + 1\ntela \"A\" { texto x }", "não existe"),
            ('tela "A" { botao "Oi" { } }', "ao"),
            ("repita 999999 vezes { mostrar 1 }\n"
             'tela "A" { texto "oi" }', "repetiu demais")):
        try:
            carregar(codigo_ruim)
            raise AssertionError("devia dar erro: " + codigo_ruim)
        except ErroMuft as e:
            assert trecho in str(e), (trecho, str(e))
    print("muft.py: interpretador OK (contador, lógica, campo, "
          "telas, erros amigáveis, teto de repetições)")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--teste" in args:
        sys.exit(_teste())
    if args and os.path.isfile(args[0]):
        with open(args[0], encoding="utf-8") as f:
            app = carregar(f.read(), ao_mostrar=print)
        print(f'App "{app.nome}" — tela {app.tela_atual}')
        for el in app.elementos:
            if el["tipo"] == "texto":
                print(" ", el["valor"])
            elif el["tipo"] == "botao":
                print(f'  [botão {el["rotulo"]}]')
    else:
        print(__doc__)
