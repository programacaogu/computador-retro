#!/usr/bin/env python3
"""QR Code desenhado em casa (sem biblioteca externa).

O Computador Retro precisa mostrar um QR pra camera do iPhone
apontar e abrir a Ponte iPhone, mas nao da pra depender de
pacote instalado (no PC fraco e no UTM SE pode nao ter nada).
Este modulo gera o QR de verdade: modo byte, correcao de erro
M, versoes 1 a 10 (ate 213 bytes -- o endereco da ponte tem
uns 35), Reed-Solomon em GF(256) e mascara escolhida pela
menor penalidade, igual a especificacao.

Uso:  matriz = gerar("http://192.168.0.10:53318/?c=123456")
      # matriz[y][x] -> True (preto) / False (branco), sem margem
      qr.py "texto"   # imprime no terminal pra conferir
"""
import sys

# (total de codewords, ecc por bloco, ((blocos, dados por bloco), ...))
# nivel M, versoes 1..10
_TABELA_M = {
    1: (26, 10, ((1, 16),)),
    2: (44, 16, ((1, 28),)),
    3: (70, 26, ((1, 44),)),
    4: (100, 18, ((2, 32),)),
    5: (134, 24, ((2, 43),)),
    6: (172, 16, ((4, 27),)),
    7: (196, 18, ((4, 31),)),
    8: (242, 22, ((2, 38), (2, 39))),
    9: (292, 22, ((3, 36), (2, 37))),
    10: (346, 26, ((4, 43), (1, 44))),
}
_ALINHAMENTO = {
    1: (), 2: (6, 18), 3: (6, 22), 4: (6, 26), 5: (6, 30),
    6: (6, 34), 7: (6, 22, 38), 8: (6, 24, 42), 9: (6, 26, 46),
    10: (6, 28, 50),
}
_RESTO = {1: 0, 2: 7, 3: 7, 4: 7, 5: 7, 6: 7, 7: 0, 8: 0, 9: 0, 10: 0}

# ---- GF(256), polinomio primitivo x^8+x^4+x^3+x^2+1 (0x11d) ----
_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _mul(a, b):
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


def _gerador(n):
    """Polinomio gerador de grau n: produto de (x - alfa^i)."""
    poli = [1]
    for i in range(n):
        poli = _mul_poli(poli, [1, _EXP[i]])
    return poli


def _mul_poli(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            r[i + j] ^= _mul(a, b)
    return r


def _ecc(dados, n):
    """Os n codewords de correcao dos dados (resto da divisao)."""
    gen = _gerador(n)
    resto = list(dados) + [0] * n
    for i in range(len(dados)):
        coef = resto[i]
        if coef:
            for j in range(len(gen)):
                resto[i + j] ^= _mul(gen[j], coef)
    return resto[len(dados):]


def _capacidade_dados(versao):
    return sum(q * d for q, d in _TABELA_M[versao][2])


def _codewords(texto):
    """Dados + ecc intercalados, prontos pra desenhar."""
    bruto = texto.encode("utf-8")
    versao = None
    for v in range(1, 11):
        bits_cab = 4 + (16 if v >= 10 else 8)
        if bits_cab + 8 * len(bruto) <= 8 * _capacidade_dados(v):
            versao = v
            break
    if versao is None:
        raise ValueError("texto grande demais pro QR (max 213 bytes)")
    bits = []

    def por(valor, n):
        for i in range(n - 1, -1, -1):
            bits.append((valor >> i) & 1)

    por(0b0100, 4)                       # modo byte
    por(len(bruto), 16 if versao >= 10 else 8)
    for b in bruto:
        por(b, 8)
    capacidade = 8 * _capacidade_dados(versao)
    por(0, min(4, capacidade - len(bits)))   # terminador
    while len(bits) % 8:
        bits.append(0)
    dados = []
    for i in range(0, len(bits), 8):
        byte = 0
        for bit in bits[i:i + 8]:
            byte = (byte << 1) | bit
        dados.append(byte)
    enchimento = (0xEC, 0x11)
    i = 0
    while len(dados) < _capacidade_dados(versao):
        dados.append(enchimento[i % 2])
        i += 1
    # reparte nos blocos, calcula o ecc de cada um e intercala
    _, ecc_por_bloco, grupos = _TABELA_M[versao]
    blocos, pos = [], 0
    for qtd, tamanho in grupos:
        for _ in range(qtd):
            bloco = dados[pos:pos + tamanho]
            pos += tamanho
            blocos.append((bloco, _ecc(bloco, ecc_por_bloco)))
    saida = []
    for i in range(max(len(b[0]) for b in blocos)):
        for bloco, _e in blocos:
            if i < len(bloco):
                saida.append(bloco[i])
    for i in range(ecc_por_bloco):
        for _b, ecc in blocos:
            saida.append(ecc[i])
    return versao, saida


def _bch(valor, gerador, grau):
    """Resto BCH: usado nas informacoes de formato e de versao."""
    resto = valor << grau
    for i in range(resto.bit_length() - 1, grau - 1, -1):
        if (resto >> i) & 1:
            resto ^= gerador << (i - grau)
    return resto


def _formato(mascara):
    # nivel M = 00; 5 bits de dados + 10 de BCH, mascara fixa da norma
    dados = (0b00 << 3) | mascara
    return ((dados << 10) | _bch(dados, 0x537, 10)) ^ 0x5412


def _versao_info(versao):
    return (versao << 12) | _bch(versao, 0x1F25, 12)


_MASCARAS = (
    lambda x, y: (x + y) % 2 == 0,
    lambda x, y: y % 2 == 0,
    lambda x, y: x % 3 == 0,
    lambda x, y: (x + y) % 3 == 0,
    lambda x, y: (y // 2 + x // 3) % 2 == 0,
    lambda x, y: (x * y) % 2 + (x * y) % 3 == 0,
    lambda x, y: ((x * y) % 2 + (x * y) % 3) % 2 == 0,
    lambda x, y: ((x + y) % 2 + (x * y) % 3) % 2 == 0,
)


def _base(versao):
    """Matriz so com os desenhos fixos + mapa do que e fixo."""
    n = 17 + 4 * versao
    m = [[False] * n for _ in range(n)]
    fixo = [[False] * n for _ in range(n)]

    def por(x, y, preto):
        if 0 <= x < n and 0 <= y < n:
            m[y][x] = preto
            fixo[y][x] = True

    # os tres olhos (finder) com a margem branca em volta
    for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                dist = max(abs(dx), abs(dy))
                por(cx + dx, cy + dy, dist != 2 and dist != 4)
    # linhas de tempo
    for i in range(8, n - 8):
        por(i, 6, i % 2 == 0)
        por(6, i, i % 2 == 0)
    # padroes de alinhamento (menos onde cairia num olho)
    centros = _ALINHAMENTO[versao]
    for cy in centros:
        for cx in centros:
            if (cx, cy) in ((centros[0], centros[0]),
                            (centros[0], centros[-1]),
                            (centros[-1], centros[0])):
                continue
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    por(cx + dx, cy + dy, max(abs(dx), abs(dy)) != 1)
    # reserva do formato (preenchido depois, conforme a mascara)
    for i in range(9):
        if not fixo[8][i]:
            por(i, 8, False)
        if not fixo[i][8]:
            por(8, i, False)
    for i in range(8):
        por(n - 1 - i, 8, False)
        por(8, n - 1 - i, False)
    por(8, n - 8, True)      # modulo escuro, sempre preto
    # informacao de versao (versao 7 pra cima), nos dois cantos
    if versao >= 7:
        info = _versao_info(versao)
        for i in range(18):
            bit = bool((info >> i) & 1)
            por(i // 3, n - 11 + i % 3, bit)
            por(n - 11 + i % 3, i // 3, bit)
    return m, fixo


def _desenhar_formato(m, mascara):
    n = len(m)
    info = _formato(mascara)
    bit = [bool((info >> i) & 1) for i in range(15)]
    # copia 1: em volta do olho de cima-esquerda
    pos1 = ([(8, i) for i in range(6)] + [(8, 7), (8, 8), (7, 8)]
            + [(i, 8) for i in range(5, -1, -1)])
    for (x, y), b in zip(pos1, bit):
        m[y][x] = b
    # copia 2: dividida nos outros dois olhos
    for i in range(8):
        m[8][n - 1 - i] = bit[i]
    for i in range(8, 15):
        m[n - 15 + i][8] = bit[i]
    m[n - 8][8] = True       # modulo escuro


def _penalidade(m):
    n = len(m)
    pontos = 0
    linhas = m + [[m[y][x] for y in range(n)] for x in range(n)]
    for linha in linhas:
        # regra 1: sequencias de 5+ da mesma cor
        cor, conta = linha[0], 1
        for celula in linha[1:] + [None]:
            if celula == cor:
                conta += 1
            else:
                if conta >= 5:
                    pontos += 3 + (conta - 5)
                cor, conta = celula, 1
        # regra 3: padrao de olho fingido 1011101 com margem
        texto = "".join("1" if c else "0" for c in linha)
        for padrao in ("10111010000", "00001011101"):
            pos = texto.find(padrao)
            while pos >= 0:
                pontos += 40
                pos = texto.find(padrao, pos + 1)
    # regra 2: blocos 2x2 da mesma cor
    for y in range(n - 1):
        for x in range(n - 1):
            if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                pontos += 3
    # regra 4: proporcao de preto longe de 50%
    pretos = sum(sum(1 for c in linha if c) for linha in m)
    pct = pretos * 100.0 / (n * n)
    pontos += int(abs(pct - 50) / 5) * 10
    return pontos


def gerar(texto):
    """Matriz do QR (lista de linhas de True/False), sem margem."""
    versao, codewords = _codewords(texto)
    base, fixo = _base(versao)
    n = len(base)
    bits = []
    for cw in codewords:
        for i in range(7, -1, -1):
            bits.append(bool((cw >> i) & 1))
    bits += [False] * _RESTO[versao]

    melhor, menor = None, None
    for mascara in range(8):
        m = [linha[:] for linha in base]
        # zigue-zague de baixo pra cima, pares de colunas da direita
        idx = 0
        x = n - 1
        subindo = True
        while x > 0:
            if x == 6:
                x = 5
            ys = range(n - 1, -1, -1) if subindo else range(n)
            for y in ys:
                for xx in (x, x - 1):
                    if not fixo[y][xx]:
                        bit = bits[idx] if idx < len(bits) else False
                        idx += 1
                        if _MASCARAS[mascara](xx, y):
                            bit = not bit
                        m[y][xx] = bit
            x -= 2
            subindo = not subindo
        _desenhar_formato(m, mascara)
        pontos = _penalidade(m)
        if menor is None or pontos < menor:
            melhor, menor = m, pontos
    return melhor


if __name__ == "__main__":
    texto = sys.argv[1] if len(sys.argv) > 1 else \
        "http://192.168.0.10:53318/?c=123456"
    matriz = gerar(texto)
    margem = 2
    print(texto, f"({len(matriz)}x{len(matriz)})")
    for y in range(-margem, len(matriz) + margem):
        linha = ""
        for x in range(-margem, len(matriz) + margem):
            dentro = 0 <= x < len(matriz) and 0 <= y < len(matriz)
            linha += "██" if dentro and matriz[y][x] else "  "
        print(linha)
