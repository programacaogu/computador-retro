#!/usr/bin/env python3
"""Conteúdo do Muft Playground: lições passo a passo (estilo Swift
Playgrounds) e exemplos prontos, todos escritos em Muft de verdade.

Cada lição tem explicação curta, código inicial pra mexer, missão e
conferência automática (o Playground roda o código e confere).
"""
# conferencia: dict com chaves opcionais
#   textos_min: mínimo de textos na tela
#   texto_contem: trecho que algum texto precisa ter
#   botoes_min: mínimo de botões
#   clicar: [rótulo, vezes] clica antes de conferir
#   variavel: (nome, mínimo) valor numérico mínimo depois dos cliques
#   mensagens_min: mínimo de mensagens do mostrar depois dos cliques
#   telas_min: mínimo de telas
LICOES = [
    {
        "id": "primeiro-texto",
        "capitulo": "1 · Primeiro texto",
        "titulo": "Olá, Muft!",
        "texto": "Todo app começa com uma tela e um texto. "
                 "No Muft, tela abre o app e texto mostra palavras "
                 "na tela. Troque a frase pelo seu nome e aperte "
                 "Executar pra ver a prévia mudar.",
        "missao": "Mostre 2 textos na tela: um grande com seu nome "
                  "e outro menor embaixo.",
        "codigo": '''app "Meu Primeiro App"
cor "#0071e3"

tela "Início" {
  texto "Olá, Gustavo!" grande
}
''',
        "conferencia": {"textos_min": 2},
    },
    {
        "id": "botoes",
        "capitulo": "2 · Botões",
        "titulo": "Botão que responde",
        "texto": "botao cria um botão. Tudo que fica dentro de "
                 "ao clicar { ... } só acontece quando a pessoa "
                 "toca no botão. mostrar faz aparecer uma mensagem.",
        "missao": "Faça o botão mostrar uma mensagem sua quando "
                  "clicar. Depois aperte Verificar: eu clico nele "
                  "pra você conferir.",
        "codigo": '''app "Botão Mágico"
cor "#bf5af2"

tela "Início" {
  texto "Aperta o botão!" grande
  botao "Apertar" ao clicar {
    mostrar "Você apertou!"
  }
}
''',
        "conferencia": {"clicar": ["Apertar", 1], "mensagens_min": 1},
    },
    {
        "id": "variaveis",
        "capitulo": "3 · Variáveis",
        "titulo": "Guardando pontos",
        "texto": "variavel guarda um valor com nome. Dentro do "
                 "texto, {pontos} mostra o valor guardado. Cada "
                 "clique soma 1: pontos = pontos + 1.",
        "missao": "O contador precisa chegar a 3 pontos quando "
                  "eu clicar 3 vezes no botão.",
        "codigo": '''app "Contador"
cor "#34c759"
variavel pontos = 0

tela "Contador" {
  texto "Pontos: {pontos}" grande
  botao "+1 ponto" ao clicar {
    pontos = pontos + 1
  }
}
''',
        "conferencia": {"clicar": ["+1 ponto", 3],
                        "variavel": ("pontos", 3)},
    },
    {
        "id": "condicoes",
        "capitulo": "4 · Condições",
        "titulo": "Se acontecer, então...",
        "texto": "se pergunta uma coisa e só faz o bloco se for "
                 "verdade. senao faz o outro caminho. Aqui, ao "
                 "chegar em 5 pontos o app comemora sozinho.",
        "missao": "Clique até 5: o app precisa mostrar a mensagem "
                  "de comemoração quando chegar lá.",
        "codigo": '''app "Meta de 5"
cor "#ff9500"
variavel pontos = 0

tela "Meta" {
  texto "Pontos: {pontos} de 5" grande
  botao "Marcar ponto" ao clicar {
    pontos = pontos + 1
    se pontos == 5 entao {
      mostrar "Meta batida, campeão!"
    } senao {
      mostrar "Faltam {5 - pontos}..."
    }
  }
}
''',
        "conferencia": {"clicar": ["Marcar ponto", 5],
                        "variavel": ("pontos", 5),
                        "mensagens_min": 5},
    },
    {
        "id": "repeticao-listas",
        "capitulo": "5 · Repetição e listas",
        "titulo": "Listas sem copiar e colar",
        "texto": "Uma lista guarda vários itens: "
                 'variavel frutas = ["maçã", "banana"]. '
                 "para cada passa item por item, e repita faz a "
                 "mesma coisa várias vezes.",
        "missao": "Adicione mais um item na lista pra mostrar "
                  "pelo menos 6 textos na tela.",
        "codigo": '''app "Minha Lista"
cor "#ff375f"
variavel frutas = ["maçã", "banana", "uva"]

tela "Frutas" {
  texto "Minhas frutas" grande
  para cada fruta em frutas {
    texto fruta
  }
  texto "São {tamanho(frutas)} frutas"
}
''',
        "conferencia": {"textos_min": 6},
    },
    {
        "id": "campo-telas",
        "capitulo": "6 · Campo e telas",
        "titulo": "Perguntar e navegar",
        "texto": "campo deixa a pessoa digitar e guarda o que ela "
                 "escreveu na variável. Um app pode ter várias "
                 'telas: ir para "Nome da tela" troca de tela.',
        "missao": "Crie um app com 2 telas: na primeira um botão "
                  "que leva pra segunda.",
        "codigo": '''app "Duas Telas"
cor "#64d2ff"
variavel nome = ""

tela "Início" {
  texto "Qual é o seu nome?" grande
  campo nome "Digite seu nome"
  botao "Continuar" ao clicar {
    ir para "Saudação"
  }
}

tela "Saudação" {
  texto "Olá, {nome}!" grande
  botao "Voltar" ao clicar {
    ir para "Início"
  }
}
''',
        "conferencia": {"telas_min": 2, "botoes_min": 1},
    },
    {
        "id": "seu-app",
        "capitulo": "7 · Crie seu app",
        "titulo": "Seu jogo, suas regras",
        "texto": "Agora junta tudo: variável, botão, se e mostrar. "
                 "Este é um quiz pronto pra você mudar as perguntas "
                 "e deixar do seu jeito. Quando terminar, aperte "
                 "Exportar app e ele vira um app de verdade na "
                 "Biblioteca e na Dock.",
        "missao": "Deixe o quiz com pelo menos 3 botões na tela "
                  "e acerte a resposta clicando no botão certo.",
        "codigo": '''app "Quiz do Gustavo"
cor "#ffd60a"
variavel acertos = 0

tela "Quiz" {
  texto "Quanto é 7 + 8?" grande
  texto "Acertos: {acertos}"
  botao "13" ao clicar {
    mostrar "Quase! Tenta de novo."
  }
  botao "15" ao clicar {
    acertos = acertos + 1
    mostrar "Acertou!"
  }
  botao "17" ao clicar {
    mostrar "Passou do ponto!"
  }
}
''',
        "conferencia": {"botoes_min": 3, "clicar": ["15", 1],
                        "variavel": ("acertos", 1)},
    },
]

EXEMPLOS = [
    {
        "id": "contador",
        "nome": "Contador",
        "descricao": "Pontos, meta e botão de zerar",
        "cor": "#34c759",
        "codigo": '''app "Contador"
cor "#34c759"
variavel pontos = 0

tela "Contador" {
  texto "Pontos: {pontos}" grande
  texto "Chegue a 10 pra comemorar"
  botao "+1 ponto" ao clicar {
    pontos = pontos + 1
    se pontos == 10 entao {
      mostrar "10 pontos! Você é fera!"
    }
  }
  botao "Zerar" ao clicar {
    pontos = 0
  }
}
''',
    },
    {
        "id": "quiz",
        "nome": "Quiz de Futebol",
        "descricao": "Duas telas, perguntas e placar",
        "cor": "#ffd60a",
        "codigo": '''app "Quiz de Futebol"
cor "#ffd60a"
variavel acertos = 0

tela "Pergunta 1" {
  texto "Quantos jogadores de cada time entram em campo?" grande
  texto "Acertos: {acertos}"
  botao "9" ao clicar { mostrar "Quase..." }
  botao "11" ao clicar {
    acertos = acertos + 1
    ir para "Pergunta 2"
  }
  botao "7" ao clicar { mostrar "Isso é futsal!" }
}

tela "Pergunta 2" {
  texto "Quanto tempo dura um jogo oficial?" grande
  texto "Acertos: {acertos}"
  botao "60 minutos" ao clicar { mostrar "Falta um pouco." }
  botao "90 minutos" ao clicar {
    acertos = acertos + 1
    ir para "Fim"
  }
}

tela "Fim" {
  texto "Você acertou {acertos} de 2!" grande
  botao "Jogar de novo" ao clicar {
    acertos = 0
    ir para "Pergunta 1"
  }
}
''',
    },
    {
        "id": "jogo-clicar",
        "nome": "Jogo de Clicar",
        "descricao": "Clique rápido e bata a meta",
        "cor": "#ff375f",
        "codigo": '''app "Jogo de Clicar"
cor "#ff375f"
variavel cliques = 0
variavel meta = 20

tela "Jogo" {
  texto "Cliques: {cliques} de {meta}" grande
  circulo "#ff375f"
  botao "CLICA!" ao clicar {
    cliques = cliques + 1
    se cliques == meta entao {
      mostrar "Você bateu a meta de {meta} cliques!"
    }
  }
  botao "Recomeçar" ao clicar {
    cliques = 0
  }
}
''',
    },
    {
        "id": "notas",
        "nome": "Minhas Notas",
        "descricao": "Digite e guarde numa lista",
        "cor": "#ff9500",
        "codigo": '''app "Minhas Notas"
cor "#ff9500"
variavel notas = ["Comprar filamento", "Treinar o time"]
variavel nova = ""

tela "Notas" {
  texto "Minhas Notas" grande
  campo nova "Escreva uma nota"
  botao "Adicionar nota" ao clicar {
    adicionar nova em notas
    nova = ""
    mostrar "Nota guardada!"
  }
  para cada nota em notas {
    texto nota
  }
  texto "{tamanho(notas)} nota(s)"
}
''',
    },
]

CODIGO_NOVO = '''app "Meu App"
cor "#0071e3"
variavel pontos = 0

tela "Início" {
  texto "Olá, Gustavo!" grande
  texto "Pontos: {pontos}"
  botao "Clicar" ao clicar {
    pontos = pontos + 1
    mostrar "Você tem {pontos} ponto(s)!"
  }
}
'''
