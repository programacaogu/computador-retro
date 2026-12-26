#!/usr/bin/env python3
"""Atalhos do Computador Retrô — igual ao app Atalhos do iPhone (v10.10).

Pedido do Gustavo (2026-12-16, por voz): "O app de atalhos tá
horroroso, faz o app de atalhos mais parecido com o do iPhone, mais
puxado do iPhone e deixa o agente criar atalhos também."

  - Meus Atalhos: grade de cartões coloridos arredondados (cor viva,
    ícone desenhado branco sem emoji, nome, play no canto), busca em
    pílula no topo e botão + pra criar — igual ao iPhone.
  - Galeria: sugestões prontas pra adicionar com um toque.
  - Automação: rodar um atalho todo dia num horário.
  - Editor igual ao iPhone: ações como blocos empilhados
    arredondados coloridos por categoria, adicionar ação pela
    busca/lista, arrastar pela alça (ou Subir/Descer), tocar no
    bloco edita, play roda mostrando os passos executando.
  - O agente (Spotlight e Skydive) cria atalhos também:
    "cria um atalho chamado Estudar que liga o Foco Estudo e abre
    as Notas" cria de verdade aqui, no mesmo arquivo, e o atalho
    aparece na grade (o app percebe a mudança e atualiza sozinho).

Tudo fica em ~/.config/computador-retro/atalhos-usuario.json
(exportável nas configurações, sem segredos).

Uso:
  atalhos_usuario.py                 # app Atalhos (estilo iPhone)
  atalhos_usuario.py listar
  atalhos_usuario.py executar <id-ou-nome> [--confirmar]
  atalhos_usuario.py agente "cria um atalho chamado Estudar que..."
  atalhos_usuario.py automacoes [verificar]
  atalhos_usuario.py duplicar <id-ou-nome>
  atalhos_usuario.py exportar <id-ou-nome>   # salva .atalho em Downloads
  atalhos_usuario.py importar <arquivo.atalho>
  atalhos_usuario.py recentes   # usados recentemente, com contagem
  atalhos_usuario.py --teste
"""
import datetime, json, os, re, subprocess, sys, time, unicodedata

HOME = os.path.expanduser("~")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from configuracoes import pasta_usuario as _pasta
CONF = os.path.join(HOME, ".config/computador-retro/atalhos-usuario.json")
DATA = os.path.join(HOME, ".local/share/computador-retro")
sys.path.insert(0, os.path.join(PROJ, "apps"))

# cores vivas estilo Atalhos do iPhone
CORES = ["#ff375f", "#ff9500", "#ffcc00", "#34c759", "#30b0c7",
         "#007aff", "#5856d6", "#af52de", "#ff2d55", "#1d1d1f"]
ICONES = ["raio", "livro", "lua", "musica", "camera", "controle",
          "coracao", "estrela", "casa", "maleta", "lapis", "relogio",
          "sol", "sino", "pasta", "globo", "check", "play"]

# tipo -> (rótulo, dica do parâmetro, categoria, cor do bloco)
# Mais de 500 ações reais (2026-12-19 17:18, pedido do Gustavo:
# "o Atalhos deve ter mais de 500 atalhos"): as operações genéricas
# abaixo executam de verdade, e o catálogo gerado mais adiante
# combina operação x app/site/modelo/valor — cada entrada vira um
# bloco com parâmetro pronto e editável, nada decorativo.
TIPOS_ACAO = {
    "abrir_app": ("Abrir aplicativo", "nome do app (ex.: notas, spotify)",
                  "Apps", "#007aff"),
    "abrir_pasta": ("Abrir pasta", "início, documentos, downloads…",
                    "Apps", "#0a84ff"),
    "abrir_arquivo": ("Abrir arquivo", "caminho (ex.: ~/encomendas.txt)",
                      "Apps", "#409cff"),
    "abrir_site": ("Abrir site", "endereço (ex.: youtube.com)",
                   "Web", "#32ade6"),
    "pesquisar_web": ("Pesquisar na web", "o que pesquisar",
                      "Web", "#30b0c7"),
    "resumir_web": ("Pesquisar e resumir", "tema pra resumir",
                    "Web", "#64d2ff"),
    "nota": ("Criar nota", "título da nota", "Produtividade", "#ffcc00"),
    "lembrete": ("Criar lembrete", "texto do lembrete",
                 "Produtividade", "#ff9500"),
    "evento": ("Marcar no Calendário", "texto do evento de hoje",
               "Produtividade", "#ff3b30"),
    "copiar_texto": ("Copiar texto", "texto pra área de transferência",
                     "Produtividade", "#bf5af2"),
    "criar_pasta": ("Criar pasta", "nome da pasta nova no Início",
                    "Arquivos", "#30b0c7"),
    "criar_texto": ("Criar arquivo de texto", "nome do arquivo",
                    "Arquivos", "#64d2ff"),
    "organizar_downloads": ("Organizar Downloads",
                            "separa por tipo, sem apagar nada",
                            "Arquivos", "#34c759"),
    "papel_parede": ("Mudar papel de parede", "aurora ou caminho da imagem",
                     "Sistema", "#af52de"),
    "aparencia": ("Aparência clara ou escura", "claro ou escuro",
                  "Sistema", "#1d1d1f"),
    "volume": ("Ajustar volume", "0 a 100", "Sistema", "#ff453a"),
    "brilho": ("Ajustar brilho", "20 a 100", "Sistema", "#ffd60a"),
    "captura": ("Capturar a tela", "salva em Imagens",
                "Sistema", "#8e8e93"),
    "bloquear": ("Bloquear a tela", "volta pedindo o código",
                 "Sistema", "#48484a"),
    "foco": ("Ligar/desligar Foco", "trabalho, sono, pessoal… ou desligar",
             "Foco", "#bf5af2"),
    "esperar": ("Esperar", "segundos (ex.: 2)", "Tempo", "#8e8e93"),
    "timer": ("Iniciar timer", "minutos (ex.: 5)", "Tempo", "#ff9f0a"),
    "mostrar_hora": ("Mostrar a hora", "aviso com a hora de agora",
                     "Tempo", "#ff9500"),
    "falar": ("Falar texto", "texto pra falar em voz alta",
              "Voz e Avisos", "#34c759"),
    "notificar": ("Mostrar notificação", "texto do aviso",
                  "Voz e Avisos", "#ff375f"),
    "agente": ("Comando pro agente Muse", "ex.: cria um projeto PES27",
               "Muse", "#5856d6"),
    "calcular": ("Calcular", "conta (ex.: 15% de 200 ou 48 x 7)",
                 "Cálculos e Conversões", "#ff9500"),
    "converter": ("Converter unidade", "ex.: 10 km para milhas",
                  "Cálculos e Conversões", "#ff9f0a"),
    "texto": ("Transformar texto", "maiusculas|texto, contar|texto…",
              "Texto", "#64d2ff"),
    "info": ("Mostrar informação", "hora, data, armazenamento…",
             "Sistema", "#8e8e93"),
    "contar_arquivos": ("Contar arquivos da pasta",
                        "downloads, documentos, imagens…",
                        "Arquivos", "#30b0c7"),
    "sequencia": ("Rotina em sequência",
                  "ações ligadas (ex.: foco:estudo;abrir_app:notas)",
                  "Rotinas prontas", "#ff375f"),
}
ICONE_ACAO = {
    "abrir_app": "globo", "abrir_pasta": "pasta",
    "abrir_arquivo": "lapis", "abrir_site": "globo",
    "pesquisar_web": "estrela", "resumir_web": "livro",
    "nota": "lapis", "lembrete": "sino", "evento": "relogio",
    "copiar_texto": "check", "criar_pasta": "pasta",
    "criar_texto": "lapis", "organizar_downloads": "maleta",
    "papel_parede": "sol", "aparencia": "lua", "volume": "musica",
    "brilho": "sol", "captura": "camera", "bloquear": "casa",
    "foco": "lua", "esperar": "relogio", "timer": "relogio",
    "mostrar_hora": "relogio", "falar": "musica",
    "notificar": "sino", "agente": "raio", "calcular": "estrela",
    "converter": "check", "texto": "lapis", "info": "estrela",
    "contar_arquivos": "pasta", "sequencia": "raio",
}
# ---------------- catálogo gerado: mais de 500 ações ----------------
# Cada entrada combina uma operação real com um app, site, busca,
# modelo ou valor pronto. Ao tocar, vira um bloco comum do atalho
# (tipo próprio, parâmetro já preenchido e editável no bloco) e
# _executar_acao delega pra operação de verdade. Nada de nome
# repetido nem item decorativo: o teste confere rótulos únicos e
# executa amostras de cada operação.
CATALOGO = {}       # tipo gerado -> (operação real, parâmetro pronto)
PADRAO_ACAO = {}    # tipo -> parâmetro que já vem no bloco novo


def _tipo_slug(texto):
    s = "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "acao"


def _cat(base, rotulo, dica, categoria, cor, icone, preset):
    tipo = base + "__" + _tipo_slug(rotulo)
    n = 2
    while tipo in TIPOS_ACAO:
        tipo = base + "__" + _tipo_slug(rotulo) + "-" + str(n)
        n += 1
    TIPOS_ACAO[tipo] = (rotulo, dica, categoria, cor)
    ICONE_ACAO[tipo] = icone
    CATALOGO[tipo] = (base, preset)
    PADRAO_ACAO[tipo] = preset


def _url_busca(modelo, termo):
    import urllib.parse
    return modelo.replace("{q}", urllib.parse.quote(termo))


# Rotinas prontas: sequências reais de ações ligadas
_ROTINAS = [
    ("Bom dia", "desliga o Foco, mostra a hora e abre o Calendário",
     "foco:desligar;mostrar_hora:;abrir_app:calendario", "sol"),
    ("Boa noite", "Foco Sono, brilho baixo e aviso pra descansar",
     "foco:sono;brilho:30;notificar:Boa noite, Gustavo", "lua"),
    ("Estudar pra valer", "Foco Estudo, Notas e timer de 25 minutos",
     "foco:estudo;abrir_app:notas;timer:25", "livro"),
    ("Revisão rápida", "Foco Estudo, timer de 10 e Lembretes",
     "foco:estudo;timer:10;abrir_app:lembretes", "livro"),
    ("Trabalho focado", "Foco Trabalho, Notas e Lembretes",
     "foco:trabalho;abrir_app:notas;abrir_app:lembretes", "maleta"),
    ("Modo jogo", "Foco Jogo, volume 70% e Games aberto",
     "foco:jogo;volume:70;abrir_app:jogos", "controle"),
    ("Cinema em casa", "Não Perturbe, volume e YouTube",
     "foco:não perturbe;volume:80;abrir_app:youtube", "play"),
    ("Noite de filme", "Não Perturbe, brilho baixo e Netflix",
     "foco:não perturbe;brilho:60;abrir_site:netflix.com", "play"),
    ("Imprimir encomenda", "Downloads, lembrete e timer de 30",
     "abrir_pasta:downloads;lembrete:Conferir a impressão da "
     "encomenda;timer:30", "pasta"),
    ("Atender cliente", "Gmail e nota de atendimento",
     "abrir_app:gmail;nota:Atendimento ao cliente", "sino"),
    ("Criar design", "Canva aberto e pasta Imagens",
     "abrir_app:canva;abrir_pasta:imagens", "lapis"),
    ("Programar", "Foco Trabalho, Terminal e ChatGPT",
     "foco:trabalho;abrir_app:terminal;abrir_app:chatgpt", "raio"),
    ("Projeto no Muft", "Muft Playground e nota de ideias",
     "abrir_app:muft;nota:Ideias do projeto", "estrela"),
    ("Arrumar os Downloads", "separa por tipo e conta o que sobrou",
     "organizar_downloads:;contar_arquivos:downloads;"
     "notificar:Downloads organizados", "pasta"),
    ("Pausa pra água", "aviso e voz lembrando de beber água",
     "notificar:Beba água e alongue um pouco;"
     "falar:Hora de beber água", "coracao"),
    ("Treino em casa", "Foco Pessoal, timer e treino no YouTube",
     "foco:pessoal;timer:30;abrir_site:youtube.com/results?"
     "search_query=treino+em+casa", "coracao"),
    ("Culto e leitura", "Não Perturbe, nota e Bíblia Online",
     "foco:não perturbe;nota:Leitura de hoje;"
     "abrir_site:bibliaonline.com.br", "livro"),
    ("Revisar pedidos", "Notas, Lembretes e pasta Documentos",
     "abrir_app:notas;abrir_app:lembretes;contar_arquivos:documentos",
     "maleta"),
    ("Postar produto", "Imagens, Canva e Instagram",
     "abrir_pasta:imagens;abrir_app:canva;abrir_site:instagram.com",
     "camera"),
    ("Backup rápido", "cria a pasta Backup e conta o Início",
     "criar_pasta:Backup;contar_arquivos:inicio;"
     "notificar:Pasta Backup pronta", "pasta"),
    ("Encerrar o dia", "desliga o Foco e anota o resumo",
     "foco:desligar;nota:Resumo do dia;brilho:50", "check"),
    ("Aulão de programação", "pesquisa, Notas e timer de 45",
     "pesquisar_web:curso de programação para iniciantes;"
     "abrir_app:notas;timer:45", "livro"),
    ("Pesquisa de filamento", "preços no Mercado Livre e nota",
     "abrir_site:lista.mercadolivre.com.br/filamento-pla-1kg;"
     "nota:Comparar filamentos", "estrela"),
    ("Entrega de encomenda", "lembrete, Maps e aviso",
     "lembrete:Separar a encomenda pra entrega;abrir_app:maps;"
     "notificar:Hora de entregar a encomenda", "casa"),
    ("Limpeza da Ender", "lembrete, timer e nota de manutenção",
     "lembrete:Limpar a mesa e conferir o bico;timer:15;"
     "nota:Manutenção da Ender", "check"),
    ("Fotos do produto", "Câmera e pasta Imagens",
     "abrir_app:camera;abrir_pasta:imagens", "camera"),
    ("Música pra trabalhar", "Foco Trabalho e instrumental no Spotify",
     "foco:trabalho;volume:50;abrir_site:open.spotify.com/search/"
     "instrumental%20foco", "musica"),
    ("Silêncio total", "Não Perturbe e volume no zero",
     "foco:não perturbe;volume:0", "lua"),
    ("Voltar ao normal", "Foco desligado, volume e brilho de volta",
     "foco:desligar;volume:70;brilho:90;aparencia:claro", "sol"),
    ("Estudar inglês", "Duolingo, nota de vocabulário e timer",
     "abrir_site:duolingo.com;nota:Vocabulário de inglês;timer:15",
     "globo"),
    ("Planejar a semana", "Calendário, Lembretes e metas",
     "abrir_app:calendario;abrir_app:lembretes;"
     "nota:Metas da semana", "relogio"),
    ("Começar o dia de trabalho", "Foco Trabalho e pedidos abertos",
     "foco:trabalho;abrir_app:gmail;abrir_app:lembretes", "maleta"),
]
for _nome, _dica, _seq, _icone in _ROTINAS:
    _cat("sequencia", _nome, _dica, "Rotinas prontas", "#ff375f",
         _icone, _seq)

# Apps e pastas: abrir cada um direto
_APPS_CATALOGO = [
    ("Notas", "notas", "lapis"), ("Lembretes", "lembretes", "sino"),
    ("Atalhos", "atalhos", "raio"), ("Spotify", "spotify", "musica"),
    ("Configurações", "ajustes", "check"),
    ("Arquivos", "arquivos", "pasta"),
    ("Calculadora", "calculadora", "estrela"),
    ("Calendário", "calendario", "relogio"),
    ("Câmera", "camera", "camera"), ("ChatGPT", "chatgpt", "estrela"),
    ("Galeria", "galeria", "camera"), ("Gmail", "gmail", "sino"),
    ("Games", "jogos", "controle"), ("Maps", "maps", "casa"),
    ("Relógio", "relogio", "relogio"), ("Firefox", "firefox", "globo"),
    ("Clima", "clima", "sol"), ("Telefone", "telefone", "sino"),
    ("Traduzir", "traduzir", "globo"), ("YouTube", "youtube", "play"),
    ("Terminal", "terminal", "raio"), ("Unity", "unity", "controle"),
    ("Canva", "canva", "lapis"), ("AirDrop", "airdrop", "globo"),
    ("Android (.apk)", "android", "controle"),
    ("iPhone (.ipa)", "ipa", "controle"),
    ("Launcher", "launcher", "estrela"), ("Muse", "muse", "raio"),
    ("Skydive", "skydive", "raio"),
    ("Muft Playground", "muft", "livro"),
    ("Biblioteca de Aplicativos", "biblioteca", "pasta"),
]
for _nome, _chave, _icone in _APPS_CATALOGO:
    _cat("abrir_app", "Abrir " + _nome, "abre o app " + _nome,
         "Apps", "#007aff", _icone, _chave)
for _nome, _chave in [("Início", "inicio"),
                      ("Documentos", "documentos"),
                      ("Downloads", "downloads"),
                      ("Imagens", "imagens"),
                      ("Área de Trabalho", "desktop"),
                      ("Lixeira", "lixeira")]:
    _cat("abrir_pasta", "Abrir pasta " + _nome,
         "abre " + _nome + " nos Arquivos", "Apps", "#0a84ff",
         "pasta", _chave)

# Web: sites diretos
_SITES = [
    ("YouTube", "youtube.com"), ("Spotify", "open.spotify.com"),
    ("Gmail", "mail.google.com"), ("Google", "google.com"),
    ("DuckDuckGo", "duckduckgo.com"),
    ("Wikipédia", "pt.wikipedia.org"), ("GitHub", "github.com"),
    ("Canva", "canva.com"), ("ChatGPT", "chatgpt.com"),
    ("WhatsApp Web", "web.whatsapp.com"),
    ("Instagram", "instagram.com"), ("Facebook", "facebook.com"),
    ("TikTok", "tiktok.com"), ("X", "x.com"),
    ("Netflix", "netflix.com"), ("Prime Video", "primevideo.com"),
    ("Disney+", "disneyplus.com"), ("Max", "max.com"),
    ("Globo", "globo.com"), ("G1", "g1.globo.com"),
    ("UOL", "uol.com.br"), ("Mercado Livre", "mercadolivre.com.br"),
    ("Amazon", "amazon.com.br"), ("Shopee", "shopee.com.br"),
    ("AliExpress", "aliexpress.com"), ("Bambu Lab", "bambulab.com"),
    ("Creality", "creality.com"), ("Printables", "printables.com"),
    ("Thingiverse", "thingiverse.com"), ("Tinkercad", "tinkercad.com"),
    ("OrcaSlicer no GitHub", "github.com/SoftFever/OrcaSlicer"),
    ("Google Drive", "drive.google.com"),
    ("Google Docs", "docs.google.com"),
    ("Google Planilhas", "sheets.google.com"),
    ("Google Maps", "maps.google.com"),
    ("Google Tradutor", "translate.google.com"),
    ("Duolingo", "duolingo.com"),
    ("Khan Academy", "pt.khanacademy.org"),
    ("Scratch", "scratch.mit.edu"),
    ("Brasil Escola", "brasilescola.uol.com.br"),
    ("Só Matemática", "somatematica.com.br"),
    ("Bíblia Online", "bibliaonline.com.br"),
    ("YouVersion", "bible.com/pt"), ("Cifra Club", "cifraclub.com.br"),
    ("Letras", "letras.mus.br"), ("Poki", "poki.com"),
    ("CrazyGames", "crazygames.com"), ("Chess.com", "chess.com"),
    ("Lichess", "lichess.org"),
    ("Stack Overflow", "stackoverflow.com"),
    ("MDN Web Docs", "developer.mozilla.org/pt-BR"),
    ("Python", "python.org"), ("W3Schools", "w3schools.com"),
]
_NOMES_APPS = {nome for nome, _chave, _icone in _APPS_CATALOGO}
for _nome, _url in _SITES:
    _rotulo = ("Abrir " + _nome + " no navegador"
               if _nome in _NOMES_APPS else "Abrir " + _nome)
    _cat("abrir_site", _rotulo, _url, "Web", "#32ade6",
         "globo", _url)

# Web: buscas prontas por serviço e tema
_BUSCAS = [
    ("YouTube", "https://www.youtube.com/results?search_query={q}",
     ["louvor", "música gospel", "tutorial impressão 3D",
      "Ender 3 V3 KE dicas", "Bambu Studio tutorial",
      "programação Python", "futebol melhores momentos",
      "notícias do Brasil", "treino em casa",
      "inglês para iniciantes", "matemática básica",
      "desenho no Canva", "chaveiro 3D",
      "manutenção impressora 3D"], "play", "#ff3b30"),
    ("Spotify", "https://open.spotify.com/search/{q}",
     ["louvor", "gospel", "instrumental para foco", "lo-fi",
      "música clássica", "jazz", "sertanejo", "pagode", "rock",
      "treino", "dormir", "piano"], "musica", "#34c759"),
    ("Maps", "https://www.google.com/maps/search/{q}",
     ["padaria", "farmácia", "mercado", "igreja", "escola",
      "hospital", "posto de gasolina", "restaurante", "pizzaria",
      "papelaria", "loja de informática", "loja de impressão 3D"],
     "casa", "#ff9500"),
    ("Wikipédia", "https://pt.wikipedia.org/wiki/Special:Search?search={q}",
     ["impressão 3D", "Brasil", "futebol", "computador", "internet",
      "Bíblia", "matemática", "sistema solar", "história do Brasil",
      "inteligência artificial"], "livro", "#48484a"),
    ("Gmail", "https://mail.google.com/mail/u/0/#search/{q}",
     ["encomenda", "cliente", "boleto", "entrega", "orçamento",
      "pedido", "nota fiscal", "promoção"], "sino", "#ff453a"),
    ("GitHub", "https://github.com/search?q={q}&type=repositories",
     ["impressão 3d", "python jogos", "sistema operacional",
      "atalhos", "calculadora", "futebol", "3d printer",
      "retro computer"], "raio", "#1d1d1f"),
    ("Printables", "https://www.printables.com/search/models?q={q}",
     ["chaveiro", "suporte de celular", "organizador de mesa",
      "vaso", "engrenagem", "suporte de fone", "caixa com tampa",
      "brinquedo articulado"], "estrela", "#ff9500"),
    ("Thingiverse", "https://www.thingiverse.com/search?q={q}&type=things",
     ["keychain", "phone stand", "articulated dragon", "vase",
      "gear", "box"], "estrela", "#30b0c7"),
]
for _servico, _modelo, _temas, _icone, _cor in _BUSCAS:
    for _tema in _temas:
        _cat("abrir_site", f"Buscar no {_servico}: {_tema}",
             "busca pronta no " + _servico, "Web", _cor, _icone,
             _url_busca(_modelo, _tema))
for _tema in ["filamento PLA", "filamento PETG", "filamento TPU",
              "bico Ender 3", "mesa magnética Ender",
              "placa de vidro impressora 3D",
              "cola bastão impressão 3D", "alicate de corte",
              "paquímetro digital", "caixa organizadora de filamento"]:
    _cat("abrir_site", "Comprar: " + _tema,
         "busca no Mercado Livre", "Web", "#ffcc00", "maleta",
         _url_busca("https://lista.mercadolivre.com.br/{q}", _tema))
for _idioma, _codigo in [("inglês", "en"), ("espanhol", "es"),
                         ("francês", "fr"), ("alemão", "de"),
                         ("italiano", "it"), ("japonês", "ja"),
                         ("coreano", "ko"), ("chinês", "zh-CN"),
                         ("árabe", "ar"), ("russo", "ru")]:
    _cat("abrir_site", "Traduzir para " + _idioma,
         "abre o Google Tradutor já no idioma", "Web", "#64d2ff",
         "globo",
         "https://translate.google.com/?sl=pt&tl=" + _codigo
         + "&op=translate")
for _cidade in ["São Paulo", "Rio de Janeiro", "Belo Horizonte",
                "Brasília", "Salvador", "Curitiba", "Fortaleza",
                "Recife", "Porto Alegre", "Manaus"]:
    _cat("abrir_site", "Clima em " + _cidade,
         "previsão do tempo da cidade", "Web", "#30b0c7", "sol",
         _url_busca("https://wttr.in/{q}?lang=pt", _cidade))
for _tema in ["como calibrar a Ender 3", "temperatura filamento PLA",
              "temperatura filamento PETG",
              "como precificar impressão 3D",
              "ideias de chaveiros 3D", "como vender no Instagram",
              "cursos gratuitos de programação", "versículo do dia",
              "previsão do tempo hoje", "cotação do dólar hoje",
              "tabela de medidas de parafuso",
              "como limpar o bico da impressora",
              "diferença entre PLA e PETG", "como fazer orçamento",
              "ideias de logo", "atalhos de teclado"]:
    _cat("pesquisar_web", "Pesquisar: " + _tema,
         "pesquisa na web", "Web", "#30b0c7", "estrela", _tema)
for _tema in ["impressão 3D", "Ender 3 V3 KE", "Bambu Studio",
              "Python", "inteligência artificial",
              "história da Bíblia", "futebol brasileiro",
              "economia do Brasil", "sistema solar", "corpo humano",
              "Segunda Guerra Mundial", "tecnologia 5G"]:
    _cat("resumir_web", "Resumir: " + _tema,
         "pesquisa e resume o tema", "Web", "#64d2ff", "livro", _tema)

# Produtividade: modelos prontos de nota, lembrete, evento e texto
_NOTAS_MODELO = [
    ("Lista de compras", "Arroz, feijão, café, leite, ovos, pão"),
    ("Pedidos da Art & Tech", "Cliente, peça, prazo e valor de cada pedido"),
    ("Controle de filamentos", "Cor, material, peso restante e onde comprou"),
    ("Preços dos chaveiros", "Custo do material, tempo de impressão e preço final"),
    ("Ideias de encomendas", "Produtos novos pra oferecer aos clientes"),
    ("Clientes", "Nome, contato e o que cada um costuma pedir"),
    ("Entregas da semana", "Quem recebe, o quê e em que dia"),
    ("Orçamento", "Material, tempo, energia, acabamento e margem"),
    ("Manutenção da Ender", "Data, o que foi feito e próxima revisão"),
    ("Erros da impressora", "Erro, causa provável e como resolveu"),
    ("Roteiro de estudo", "Matéria, capítulo e exercícios do dia"),
    ("Versículos", "Versículos pra reler e decorar"),
    ("Pedidos de oração", "Nomes e motivos pra orar"),
    ("Metas da semana", "Três metas principais e o passo de cada uma"),
    ("Projetos", "Nome do projeto, ideia e próximo passo"),
    ("Ideias de logo", "Referências, cores e fontes pra testar"),
    ("Aula de programação", "O que aprendi e o que falta praticar"),
    ("Vocabulário de inglês", "Palavra, tradução e frase de exemplo"),
    ("Lista de presentes", "Pessoa, ideia de presente e orçamento"),
    ("Treino", "Exercícios, séries e repetições"),
    ("Receitas", "Ingredientes e modo de preparo"),
    ("Diário", "Como foi o dia, em poucas linhas"),
    ("Resumo do dia", "O que foi feito e o que ficou pra amanhã"),
    ("Brainstorm", "Ideias soltas, sem julgar nenhuma"),
]
for _titulo, _conteudo in _NOTAS_MODELO:
    _cat("nota", "Nota: " + _titulo, "cria a nota com modelo pronto",
         "Produtividade", "#ffcc00", "lapis",
         _titulo + "|" + _conteudo)
_LEMBRETES_MODELO = [
    "Beber água", "Alongar e descansar os olhos",
    "Revisar as encomendas", "Trocar o filamento",
    "Limpar a mesa da impressora", "Fazer backup dos arquivos",
    "Estudar programação", "Ler a Bíblia", "Orar",
    "Treinar", "Pagar a conta", "Responder o cliente",
    "Postar no Instagram da Art & Tech", "Conferir o estoque",
    "Calibrar a Ender", "Atualizar o Computador Retrô",
    "Separar a encomenda pra entrega", "Conferir o bico da impressora",
    "Anotar os gastos do dia", "Planejar a semana",
    "Ligar pra família", "Revisar os preços",
    "Fotografar os produtos prontos", "Organizar a bancada",
]
for _texto in _LEMBRETES_MODELO:
    _cat("lembrete", "Lembrete: " + _texto, "cria o lembrete pronto",
         "Produtividade", "#ff9500", "sino", _texto)
for _texto in ["Culto", "Estudo", "Reunião com cliente",
               "Entrega de encomenda", "Manutenção da impressora",
               "Treino", "Aula de programação", "Aniversário",
               "Consulta", "Compra de filamento",
               "Foto dos produtos", "Revisão da semana"]:
    _cat("evento", "Evento: " + _texto,
         "marca no Calendário de hoje", "Produtividade", "#ff3b30",
         "relogio", _texto)
_COPIAR_MODELO = [
    ("Saudação ao cliente",
     "Olá! Obrigado pelo contato com a Art & Tech. Como posso ajudar?"),
    ("Pedido de prazo",
     "Consigo entregar em até 3 dias úteis, pode ser?"),
    ("Orçamento a caminho",
     "Já estou calculando o orçamento e te mando em seguida."),
    ("Encomenda pronta",
     "Sua encomenda ficou pronta! Quando pode retirar?"),
    ("Agradecimento",
     "Muito obrigado pela preferência! Qualquer coisa, é só chamar."),
    ("Confirmação do pedido",
     "Pedido confirmado! Já vou colocar na fila de impressão."),
    ("Escolha de cor",
     "Temos várias cores de filamento. Qual você prefere?"),
    ("Tamanho da peça",
     "Qual tamanho você quer a peça, em centímetros?"),
    ("Foto do resultado",
     "Segue a foto da peça pronta. Ficou do seu gosto?"),
    ("Retorno em breve",
     "Estou em atendimento agora e já te respondo, tá bom?"),
    ("Bom dia", "Bom dia! Tudo bem com você?"),
    ("Boa noite", "Boa noite! Obrigado pelo dia de hoje."),
    ("Deus abençoe", "Deus abençoe você e sua família!"),
    ("Assinatura Art & Tech", "Art & Tech — impressão 3D sob encomenda"),
    ("Chave de contato",
     "Pode me chamar aqui mesmo, respondo o mais rápido que der."),
    ("Pedido de avaliação",
     "Se puder, me conta o que achou da peça. Ajuda muito!"),
]
for _nome, _texto in _COPIAR_MODELO:
    _cat("copiar_texto", "Copiar: " + _nome,
         "copia o texto pronto", "Produtividade", "#bf5af2",
         "check", _texto)

# Arquivos: pastas e arquivos modelo, contagem por pasta
for _nome in ["Encomendas", "Clientes", "STL", "3MF",
              "Fotos de produtos", "Orçamentos", "Projetos",
              "Estudos", "Backup", "Logos", "Chaveiros", "Moldes",
              "Vídeos", "Documentos Art & Tech", "Filamentos",
              "Referências"]:
    _cat("criar_pasta", "Criar pasta " + _nome,
         "cria a pasta no Início", "Arquivos", "#30b0c7", "pasta",
         _nome)
for _nome in ["lista-de-encomendas", "controle-de-filamentos",
              "precos", "clientes", "ideias", "orcamentos",
              "entregas", "estoque", "manutencao-ender",
              "metas", "estudos", "projetos", "compras",
              "gastos", "referencias", "anotacoes"]:
    _cat("criar_texto", "Criar arquivo " + _nome + ".txt",
         "cria o arquivo de texto no Início", "Arquivos", "#64d2ff",
         "lapis", _nome)
for _nome, _chave in [("Início", "inicio"),
                      ("Documentos", "documentos"),
                      ("Downloads", "downloads"),
                      ("Imagens", "imagens"),
                      ("Área de Trabalho", "desktop"),
                      ("Lixeira", "lixeira")]:
    _cat("contar_arquivos", "Contar arquivos: " + _nome,
         "conta arquivos e tamanho da pasta", "Arquivos", "#34c759",
         "pasta", _chave)

# Sistema: valores prontos e informações reais
for _valor in range(0, 101, 10):
    _cat("volume", f"Volume em {_valor}%", "ajusta o volume do som",
         "Sistema", "#ff453a", "musica", str(_valor))
for _valor in range(20, 101, 10):
    _cat("brilho", f"Brilho em {_valor}%", "ajusta o brilho da tela",
         "Sistema", "#ffd60a", "sol", str(_valor))
_cat("aparencia", "Aparência clara", "deixa o sistema claro",
     "Sistema", "#f2f2f7", "sol", "claro")
_cat("aparencia", "Aparência escura", "deixa o sistema escuro",
     "Sistema", "#1d1d1f", "lua", "escuro")
_cat("papel_parede", "Papel de parede Aurora",
     "volta pra aurora do Gustavo", "Sistema", "#af52de", "sol",
     "aurora")
_INFOS = [
    ("Mostrar a data de hoje", "data", "relogio"),
    ("Mostrar o dia da semana", "dia_semana", "relogio"),
    ("Mostrar a semana do ano", "semana_ano", "relogio"),
    ("Mostrar o dia do ano", "dia_ano", "relogio"),
    ("Dias até o fim do ano", "dias_fim_ano", "relogio"),
    ("Armazenamento livre", "armazenamento", "pasta"),
    ("Memória livre", "memoria", "estrela"),
    ("Tempo ligado", "tempo_ligado", "relogio"),
    ("Endereço IP local", "ip_local", "globo"),
    ("Nome do aparelho", "nome_aparelho", "casa"),
    ("Versão do sistema", "versao", "check"),
    ("Quantidade de atalhos", "qtd_atalhos", "raio"),
    ("Quantidade de notas", "qtd_notas", "lapis"),
    ("Quantidade de lembretes", "qtd_lembretes", "sino"),
]
for _nome, _chave, _icone in _INFOS:
    _cat("info", _nome, "mostra a informação de verdade",
         "Sistema", "#8e8e93", _icone, _chave)
for _nome, _chave in [("Copiar a hora", "hora"),
                      ("Copiar a data", "data"),
                      ("Copiar o IP local", "ip_local"),
                      ("Copiar o armazenamento livre", "armazenamento"),
                      ("Copiar o nome do aparelho", "nome_aparelho"),
                      ("Copiar a versão do sistema", "versao")]:
    _cat("info", _nome, "copia a informação pra colar onde quiser",
         "Sistema", "#bf5af2", "check", "copiar:" + _chave)
_cat("agente", "Ativar a Ilha Dinâmica", "liga a Ilha pelo agente",
     "Sistema", "#1d1d1f", "estrela", "ativa a ilha dinâmica")
_cat("agente", "Desativar a Ilha Dinâmica",
     "desliga a Ilha pelo agente", "Sistema", "#48484a", "lua",
     "desativa a ilha dinâmica")

# Foco e Tempo: modos e valores prontos
for _modo in ["Não Perturbe", "Trabalho", "Pessoal", "Sono",
              "Estudo", "Jogo"]:
    _cat("foco", "Ligar Foco " + _modo,
         "silencia as notificações nesse modo", "Foco", "#bf5af2",
         "lua", _modo.lower())
_cat("foco", "Desligar o Foco", "volta a receber notificações",
     "Foco", "#48484a", "check", "desligar")
for _min in [1, 2, 3, 5, 10, 15, 20, 25, 30, 45, 60, 90]:
    _cat("timer", f"Timer de {_min} min",
         "timer rodando na Ilha Dinâmica", "Tempo", "#ff9f0a",
         "relogio", str(_min))
for _seg in [1, 2, 3, 5, 10, 15, 30, 60]:
    _cat("esperar", f"Esperar {_seg} s",
         "pausa a sequência por esse tempo", "Tempo", "#8e8e93",
         "relogio", str(_seg))

# Voz e Avisos: frases prontas
for _frase in ["Bom dia, Gustavo", "Boa noite, Gustavo",
               "Hora de estudar", "Hora de treinar",
               "Encomenda pronta", "Pausa pra água",
               "Vamos trabalhar", "Deus abençoe o seu dia",
               "Foco total agora", "Hora de descansar",
               "Impressão terminada", "Cliente respondido"]:
    _cat("falar", "Falar: " + _frase, "fala a frase em voz alta",
         "Voz e Avisos", "#34c759", "musica", _frase)
for _aviso in ["Hora de estudar", "Hora de treinar",
               "Encomenda pronta pra entregar", "Pausa pra água",
               "Revisar os pedidos", "Cliente aguardando resposta",
               "Impressão terminada", "Backup feito",
               "Planejar amanhã", "Ler a Bíblia",
               "Conferir o estoque", "Descansar os olhos"]:
    _cat("notificar", "Avisar: " + _aviso,
         "mostra a notificação na tela", "Voz e Avisos", "#ff375f",
         "sino", _aviso)

# Muse: comandos prontos pro agente
for _projeto in ["PES27", "jogo de futebol", "site da Art & Tech",
                 "app de lista de compras", "calculadora",
                 "jogo da velha", "relógio", "app de encomendas",
                 "portfólio", "jogo de corrida"]:
    _cat("agente", "Muse: criar projeto " + _projeto,
         "o agente cria o projeto com código inicial", "Muse",
         "#5856d6", "estrela", "cria um projeto " + _projeto)
_cat("agente", "Muse: organizar Downloads",
     "o agente separa os Downloads por tipo", "Muse", "#30b0c7",
     "pasta", "organiza meus downloads")
for _tema in ["impressão 3D", "Ender 3 V3 KE", "Python",
              "inteligência artificial", "Bambu Studio", "futebol"]:
    _cat("agente", "Muse: resumir " + _tema,
         "o agente pesquisa e resume", "Muse", "#64d2ff", "livro",
         "pesquisa " + _tema + " e resume")
for _texto in ["treinar", "revisar as encomendas", "beber água",
               "estudar programação"]:
    _cat("agente", "Muse: lembrar de " + _texto,
         "o agente cria o lembrete", "Muse", "#ff9500", "sino",
         "me lembra de " + _texto)
for _texto in ["ideia nova de chaveiro", "pedido do cliente",
               "preço do filamento", "meta da semana"]:
    _cat("agente", "Muse: anotar " + _texto,
         "o agente cria a nota", "Muse", "#ffcc00", "lapis",
         "anota " + _texto)
for _texto in ["culto de domingo", "entrega da encomenda",
               "reunião com cliente", "manutenção da impressora"]:
    _cat("agente", "Muse: marcar " + _texto,
         "o agente marca no Calendário", "Muse", "#ff3b30",
         "relogio", "marca " + _texto)
_cat("agente", "Muse: papel de parede Aurora",
     "o agente volta pra aurora", "Muse", "#af52de", "sol",
     "troca o papel de parede")

# Cálculos, conversões e texto
_CONVERSOES = [
    ("km", "milhas"), ("milhas", "km"), ("kg", "libras"),
    ("libras", "kg"), ("celsius", "fahrenheit"),
    ("fahrenheit", "celsius"), ("cm", "polegadas"),
    ("polegadas", "cm"), ("metros", "pés"), ("pés", "metros"),
    ("litros", "ml"), ("ml", "litros"), ("GB", "MB"), ("MB", "GB"),
    ("horas", "minutos"), ("minutos", "segundos"),
    ("dias", "horas"), ("semanas", "dias"), ("gramas", "kg"),
    ("kg", "gramas"), ("mm", "cm"), ("cm", "mm"),
    ("km/h", "m/s"), ("m/s", "km/h"),
]
for _de, _para in _CONVERSOES:
    _cat("converter", f"Converter {_de} para {_para}",
         "edite o número no bloco e execute",
         "Cálculos e Conversões", "#ff9f0a", "check",
         f"10 {_de} para {_para}")
for _conta in ["15% de 200", "20% de 150", "50% de 80",
               "10% de 250", "25% de 400", "48 x 7", "125 + 375",
               "1000 / 8", "3,5 x 12", "2 ^ 10", "raiz de 144",
               "(8 + 9 + 7) / 3", "7 x 8 + 5", "100 - 37"]:
    _cat("calcular", "Calcular " + _conta,
         "resolve a conta e mostra o resultado",
         "Cálculos e Conversões", "#ff9500", "estrela", _conta)
_TEXTOS = [
    ("Texto em MAIÚSCULAS", "maiusculas|Art & Tech"),
    ("Texto em minúsculas", "minusculas|ART & TECH"),
    ("Texto Como Título", "titulo|impressão 3d sob encomenda"),
    ("Inverter o texto", "inverter|Art & Tech"),
    ("Contar palavras", "contar_palavras|impressão 3d sob encomenda"),
    ("Contar letras", "contar_letras|Art & Tech"),
    ("Tirar acentos", "sem_acentos|impressão e coração"),
    ("Arrumar espaços", "espacos|texto   com    espaços"),
]
for _nome, _preset in _TEXTOS:
    _cat("texto", _nome, "transforma e copia o resultado", "Texto",
         "#64d2ff", "lapis", _preset)

# ordem das categorias na folha (genéricas e geradas juntas)
_ORDEM_CATEGORIAS = ["Rotinas prontas", "Apps", "Web",
                     "Produtividade", "Arquivos", "Sistema", "Foco",
                     "Tempo", "Voz e Avisos", "Muse",
                     "Cálculos e Conversões", "Texto"]
TIPOS_ACAO = dict(sorted(
    TIPOS_ACAO.items(),
    key=lambda kv: _ORDEM_CATEGORIAS.index(kv[1][2])
    if kv[1][2] in _ORDEM_CATEGORIAS else len(_ORDEM_CATEGORIAS)))
for _tipo, _padrao in [("abrir_app", "notas"),
                       ("abrir_pasta", "downloads"),
                       ("foco", "estudo"), ("esperar", "2"),
                       ("timer", "5"), ("volume", "70"),
                       ("brilho", "90"), ("aparencia", "escuro"),
                       ("papel_parede", "aurora"),
                       ("calcular", "15% de 200"),
                       ("converter", "10 km para milhas"),
                       ("texto", "maiusculas|Art & Tech"),
                       ("info", "hora"),
                       ("contar_arquivos", "downloads"),
                       ("sequencia", "foco:estudo;abrir_app:notas")]:
    PADRAO_ACAO.setdefault(_tipo, _padrao)

PERIGOSO = re.compile(r"\b(apagar|apaga|deletar|excluir|remover|instalar|"
                      r"instala|enviar|envia|mandar|formatar)\b", re.I)

# sugestões prontas da Galeria (igual à Galeria do iPhone)
GALERIA = [
    {"nome": "Hora de Estudar", "cor": "#ff9500", "icone": "livro",
     "descricao": "Liga o Foco Estudo e abre as Notas",
     "acoes": [{"tipo": "foco", "param": "estudo"},
               {"tipo": "abrir_app", "param": "notas"}]},
    {"nome": "Modo Jogo", "cor": "#ff375f", "icone": "controle",
     "descricao": "Foco Jogo ligado e Games aberto",
     "acoes": [{"tipo": "foco", "param": "jogo"},
               {"tipo": "abrir_app", "param": "jogos"}]},
    {"nome": "Boa Noite", "cor": "#5856d6", "icone": "lua",
     "descricao": "Foco Sono e um aviso pra descansar",
     "acoes": [{"tipo": "foco", "param": "sono"},
               {"tipo": "notificar", "param": "Boa noite, Gustavo"}]},
    {"nome": "Trabalho Focado", "cor": "#007aff", "icone": "maleta",
     "descricao": "Foco Trabalho, Notas e Lembretes",
     "acoes": [{"tipo": "foco", "param": "trabalho"},
               {"tipo": "abrir_app", "param": "notas"},
               {"tipo": "abrir_app", "param": "lembretes"}]},
    {"nome": "Ouvir Música", "cor": "#ff2d55", "icone": "musica",
     "descricao": "Abre o Spotify em janela própria",
     "acoes": [{"tipo": "abrir_app", "param": "spotify"}]},
    {"nome": "Ver Vídeos", "cor": "#ff375f", "icone": "play",
     "descricao": "Abre o YouTube em janela própria",
     "acoes": [{"tipo": "abrir_app", "param": "youtube"}]},
    {"nome": "Organizar Downloads", "cor": "#30b0c7", "icone": "pasta",
     "descricao": "O Muse arruma a pasta Downloads por tipo",
     "acoes": [{"tipo": "agente", "param": "organiza meus downloads"}]},
    {"nome": "Novo Projeto PES27", "cor": "#34c759", "icone": "estrela",
     "descricao": "O Muse cria o projeto e roda o teste",
     "acoes": [{"tipo": "agente", "param": "cria um projeto PES27"}]},
    {"nome": "Papel de Parede Aurora", "cor": "#af52de", "icone": "sol",
     "descricao": "Volta pra aurora do Gustavo",
     "acoes": [{"tipo": "papel_parede", "param": "aurora"}]},
    {"nome": "Desligar o Foco", "cor": "#1d1d1f", "icone": "check",
     "descricao": "Desliga qualquer Foco e mostra o resumo",
     "acoes": [{"tipo": "foco", "param": "desligar"}]},
]

APPS_CONHECIDOS = {
    "notas": "notas", "lembretes": "lembretes", "atalhos": "atalhos",
    "spotify": "spotify", "ajustes": "ajustes",
    "configuracoes": "ajustes", "arquivos": "arquivos",
    "calculadora": "calculadora", "calendario": "calendario",
    "camera": "camera", "chatgpt": "chatgpt", "galeria": "galeria",
    "gmail": "gmail", "games": "jogos", "jogos": "jogos",
    "maps": "maps", "mapas": "maps", "relogio": "relogio",
    "firefox": "firefox", "clima": "clima", "telefone": "telefone",
    "traduzir": "traduzir", "youtube": "youtube", "terminal": "terminal",
    "unity": "unity", "canva": "canva", "airdrop": "airdrop",
    "launcher": "launcher", "muse": "muse", "skydive": "skydive",
    "biblioteca": "biblioteca",
}
MODOS_FOCO = ("nao perturbe", "trabalho", "pessoal", "sono", "estudo",
              "jogo")


def _sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "")
                   if unicodedata.category(c) != "Mn").lower()


def _ler_json(caminho, padrao):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return padrao


def _salvar_json(caminho, dados):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    os.replace(tmp, caminho)


def ler():
    dados = _ler_json(CONF, {})
    if not isinstance(dados, dict):
        dados = {}
    lista = dados.get("atalhos")
    autos = dados.get("automacoes")
    pastas = dados.get("pastas")
    return {"atalhos": lista if isinstance(lista, list) else [],
            "automacoes": autos if isinstance(autos, list) else [],
            "pastas": [p for p in pastas
                       if isinstance(p, dict) and p.get("nome")]
            if isinstance(pastas, list) else []}


def salvar(dados):
    dados = {"atalhos": dados.get("atalhos", []),
             "automacoes": dados.get("automacoes", []),
             "pastas": dados.get("pastas", [])}
    _salvar_json(CONF, dados)
    _gerar_desktops(dados)
    _gerar_teclas(dados)
    return dados


def _slug(nome):
    s = "".join(c for c in unicodedata.normalize("NFD", (nome or "").lower())
                if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "atalho"


def atalhos():
    return ler()["atalhos"]


# Pastas/filtros de Meus Atalhos, igual as pastas da lateral do
# Atalhos do MacBook: cada um mostra so os atalhos de verdade
# daquela origem/destino, com contador real na pilula.
FILTROS_ATALHOS = [
    ("todos", "Todos"),
    ("recentes", "Recentes"),
    ("biblioteca", "Na Biblioteca"),
    ("tecla", "Com tecla"),
    ("agente", "Criados pelo Muse"),
    ("galeria", "Da Galeria"),
]


def filtrar_atalhos(lista, filtro):
    if filtro == "recentes":
        # Usados recentemente: so quem ja executou de verdade,
        # do ultimo uso pro mais antigo (igual aos Recentes do
        # MacBook). Quem nunca rodou nao entra inventado.
        usados = [a for a in lista
                  if int(a.get("execucoes") or 0) > 0
                  and a.get("ultima_execucao")]
        return sorted(usados,
                      key=lambda a: a.get("ultima_execucao", ""),
                      reverse=True)
    if filtro == "biblioteca":
        return [a for a in lista if a.get("na_biblioteca", True)]
    if filtro == "tecla":
        return [a for a in lista if (a.get("tecla") or "").strip()]
    if filtro == "agente":
        return [a for a in lista if a.get("origem") == "agente"]
    if filtro == "galeria":
        return [a for a in lista if a.get("origem") == "galeria"]
    if filtro.startswith("pasta:"):
        nome = filtro[6:]
        return [a for a in lista if a.get("pasta") == nome]
    return list(lista)


# Pastas personalizadas, igual as pastas do Atalhos do MacBook:
# criar com nome e cor, mover atalho pra dentro (botao direito no
# cartao ou no editor), excluir a pasta devolve os atalhos pra
# Todos -- nenhum atalho some junto. Fica no mesmo JSON.
def pastas_atalhos():
    return ler()["pastas"]


def criar_pasta(nome, cor=None):
    nome = (nome or "").strip()[:40]
    if not nome:
        return None
    dados = ler()
    if _sem_acento(nome) in {_sem_acento(p["nome"])
                             for p in dados["pastas"]}:
        return None
    pasta = {"nome": nome,
             "cor": cor if cor in CORES else CORES[len(dados["pastas"])
                                                   % len(CORES)]}
    dados["pastas"].append(pasta)
    salvar(dados)
    return pasta


def apagar_pasta(nome):
    dados = ler()
    dados["pastas"] = [p for p in dados["pastas"]
                       if p["nome"] != nome]
    for a in dados["atalhos"]:
        if a.get("pasta") == nome:
            a["pasta"] = ""
    salvar(dados)


def mover_para_pasta(aid, nome):
    return atualizar(aid, pasta=nome or "")


# Recentes de verdade: toda execucao que termina (sem pedir
# confirmacao no meio) anota quantas vezes o atalho ja rodou e
# quando foi a ultima, no mesmo JSON. E isso que alimenta o
# filtro Recentes e o rodape do cartao ("hoje 11:32 - 6 vezes").
def _registrar_execucao(aid):
    dados = ler()
    for a in dados["atalhos"]:
        if a.get("id") == aid:
            a["execucoes"] = int(a.get("execucoes") or 0) + 1
            # microssegundos: dois usos no mesmo segundo ainda
            # ordenam certo nos Recentes
            a["ultima_execucao"] = datetime.datetime.now().isoformat()
            # so o JSON: rodar atalho nao muda icone/tecla, entao
            # nao precisa regerar .desktop nem teclas toda vez.
            _salvar_json(CONF, dados)
            return a
    return None


def limpar_historico(aid):
    """Tira o atalho dos Recentes (zera contagem e ultima vez)."""
    dados = ler()
    for a in dados["atalhos"]:
        if a.get("id") == aid:
            a["execucoes"] = 0
            a["ultima_execucao"] = ""
            _salvar_json(CONF, dados)
            return a
    return None


def texto_ultima_execucao(atalho, agora=None):
    """'hoje 11:32 - 6 vezes' / 'ontem 19:04 - 1 vez' / '' se nunca."""
    bruto = atalho.get("ultima_execucao") or ""
    vezes = int(atalho.get("execucoes") or 0)
    if not bruto or vezes <= 0:
        return ""
    try:
        quando = datetime.datetime.fromisoformat(bruto)
    except Exception:
        return ""
    agora = agora or datetime.datetime.now()
    dias = (agora.date() - quando.date()).days
    if dias <= 0:
        dia = "hoje"
    elif dias == 1:
        dia = "ontem"
    elif quando.year == agora.year:
        dia = quando.strftime("%d/%m")
    else:
        dia = quando.strftime("%d/%m/%Y")
    contagem = "1 vez" if vezes == 1 else f"{vezes} vezes"
    return f"{dia} {quando:%H:%M} · {contagem}"


def por_id(aid):
    for a in atalhos():
        if a.get("id") == aid or _slug(a.get("nome", "")) == _slug(aid):
            return a
    return None


def _icone_padrao(nome, acoes):
    texto = _sem_acento(nome + " " + " ".join(
        a.get("param", "") for a in (acoes or [])))
    regras = [("estud|livro|escola", "livro"), ("jogo|game|pes|fifa",
              "controle"), ("sono|noite|dormir", "lua"),
              ("trabalh", "maleta"), ("music|spotify", "musica"),
              ("foto|camera|galeria", "camera"), ("casa", "casa"),
              ("coracao|amar|igreja|jesus", "coracao"),
              ("relogio|hora|tempo", "relogio"), ("sol|dia|manha", "sol"),
              ("video|youtube", "play"), ("download|arquivo|pasta",
              "pasta"), ("site|web|internet", "globo")]
    for padrao, icone in regras:
        if re.search(padrao, texto):
            return icone
    return "raio"


def _cor_padrao(nome, acoes):
    texto = _sem_acento(nome)
    regras = [("estud", "#ff9500"), ("jogo|game|pes", "#ff375f"),
              ("sono|noite", "#5856d6"), ("trabalh", "#007aff"),
              ("music", "#ff2d55"), ("video|youtube", "#ff375f")]
    for padrao, cor in regras:
        if re.search(padrao, texto):
            return cor
    return CORES[len(atalhos()) % len(CORES)]


def criar(nome, cor=None, acoes=None, tecla="", na_biblioteca=True,
          icone=None, origem="", pasta=""):
    dados = ler()
    aid = _slug(nome)
    base, n = aid, 2
    while any(a.get("id") == aid for a in dados["atalhos"]):
        aid = f"{base}-{n}"; n += 1
    acoes = [a for a in (acoes or []) if a.get("tipo") in TIPOS_ACAO]
    atalho = {"id": aid, "nome": (nome or "").strip() or "Meu atalho",
              "cor": cor if cor in CORES else _cor_padrao(nome, acoes),
              "icone": icone if icone in ICONES
              else _icone_padrao(nome, acoes),
              "origem": origem, "pasta": (pasta or "").strip(),
              "tecla": (tecla or "").strip(),
              "na_biblioteca": bool(na_biblioteca),
              "acoes": acoes}
    dados["atalhos"].append(atalho)
    salvar(dados)
    return atalho


def atualizar(aid, **campos):
    dados = ler()
    for a in dados["atalhos"]:
        if a.get("id") == aid:
            for chave in ("nome", "cor", "icone", "origem", "tecla",
                          "na_biblioteca", "acoes", "pasta"):
                if chave in campos:
                    a[chave] = campos[chave]
            salvar(dados)
            return a
    return None


def apagar(aid):
    dados = ler()
    dados["atalhos"] = [a for a in dados["atalhos"] if a.get("id") != aid]
    dados["automacoes"] = [x for x in dados["automacoes"]
                           if x.get("atalho_id") != aid]
    salvar(dados)


# Compartilhar igual ao Atalhos do MacBook: o atalho vira um
# arquivo .atalho de verdade (JSON legivel com nome, cor, icone,
# pasta e as acoes), salvo em Downloads pra mandar pra quem
# quiser; importar le o arquivo, confere cada acao contra o
# catalogo real e cria o atalho aqui. A tecla de teclado nao
# viaja junto, pra nao roubar a tecla de quem recebe.
FORMATO_ATALHO = "computador-retro-atalho"


def _nome_livre(base, existentes):
    if base not in existentes:
        return base
    n = 2
    while f"{base} {n}" in existentes:
        n += 1
    return f"{base} {n}"


def duplicar(aid):
    dados = ler()
    for i, a in enumerate(dados["atalhos"]):
        if a.get("id") != aid:
            continue
        copia = json.loads(json.dumps(a, ensure_ascii=False))
        copia["nome"] = _nome_livre(
            a["nome"] + " cópia",
            {x.get("nome") for x in dados["atalhos"]})
        novo_id, base, n = _slug(copia["nome"]), _slug(copia["nome"]), 2
        while any(x.get("id") == novo_id for x in dados["atalhos"]):
            novo_id = f"{base}-{n}"; n += 1
        copia["id"] = novo_id
        copia["tecla"] = ""
        # copia nova nunca executou: nao herda os Recentes
        copia["execucoes"] = 0
        copia["ultima_execucao"] = ""
        dados["atalhos"].insert(i + 1, copia)
        salvar(dados)
        return copia
    return None


def exportar(aid, pasta=None):
    a = por_id(aid)
    if a is None:
        return None
    pasta = pasta or os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, _slug(a["nome"]) + ".atalho")
    n = 2
    while os.path.exists(caminho):
        caminho = os.path.join(pasta, f"{_slug(a['nome'])}-{n}.atalho")
        n += 1
    _salvar_json(caminho, {
        "formato": FORMATO_ATALHO, "versao": 1,
        "nome": a["nome"], "cor": a.get("cor", CORES[0]),
        "icone": a.get("icone", "raio"), "pasta": a.get("pasta", ""),
        "acoes": [{"tipo": x["tipo"], "param": x.get("param", "")}
                  for x in a.get("acoes", [])
                  if x.get("tipo") in TIPOS_ACAO]})
    return caminho


def ler_arquivo_atalho(caminho):
    dados = _ler_json(caminho, None)
    if not isinstance(dados, dict):
        return None
    if dados.get("formato") not in (None, FORMATO_ATALHO):
        return None
    nome = str(dados.get("nome") or "").strip()
    acoes = dados.get("acoes")
    if not nome or not isinstance(acoes, list):
        return None
    acoes = [{"tipo": x["tipo"], "param": str(x.get("param") or "")}
             for x in acoes if isinstance(x, dict)
             and x.get("tipo") in TIPOS_ACAO]
    if not acoes:
        return None
    return {"nome": nome[:60],
            "cor": dados.get("cor") if dados.get("cor") in CORES
            else CORES[0],
            "icone": dados.get("icone") if dados.get("icone") in ICONES
            else "raio",
            "pasta": str(dados.get("pasta") or "").strip()[:40],
            "acoes": acoes}


def arquivos_importaveis():
    achados = []
    from configuracoes import pastas_usuario as _pastas
    for base in (_pastas("downloads") + _pastas("documentos")):
        pasta = os.path.basename(base)
        try:
            nomes = os.listdir(base)
        except Exception:
            continue
        for nome in nomes:
            if not nome.lower().endswith(".atalho"):
                continue
            caminho = os.path.join(base, nome)
            info = ler_arquivo_atalho(caminho)
            if info:
                achados.append((os.path.getmtime(caminho), caminho,
                                pasta, info))
    achados.sort(reverse=True)
    return [(caminho, pasta, info)
            for _mtime, caminho, pasta, info in achados]


def importar(caminho):
    info = ler_arquivo_atalho(caminho)
    if info is None:
        return None
    pasta = info["pasta"]
    if pasta and pasta not in {p["nome"] for p in pastas_atalhos()}:
        if criar_pasta(pasta) is None:
            pasta = ""
    nome = _nome_livre(info["nome"],
                       {a.get("nome") for a in atalhos()})
    return criar(nome, info["cor"], info["acoes"], icone=info["icone"],
                 origem="importado", pasta=pasta)


def _gerar_desktops(dados):
    pasta = os.path.join(HOME, ".local/share/applications")
    os.makedirs(pasta, exist_ok=True)
    for a in dados["atalhos"]:
        caminho = os.path.join(pasta, f"atalho-{a['id']}.desktop")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("[Desktop Entry]\nType=Application\n"
                    f"Name={a['nome']}\n"
                    f"Exec=python3 \"{PROJ}/apps/abrir_app.py\" \"{PROJ}/apps/atalhos_usuario.py\" "
                    f"executar {a['id']}\n"
                    "Icon=applications-other\nCategories=Utility;\n"
                    "Terminal=false\n")


def _gerar_teclas(dados):
    """Atalho de teclado via xbindkeys, quando ele existe no sistema.
    Sem xbindkeys, a tecla fica guardada e vale no Spotlight/Dock."""
    linhas = ["# Atalhos do Gustavo (Computador Retrô) — gerado sozinho"]
    for a in dados["atalhos"]:
        tecla = (a.get("tecla") or "").strip()
        if tecla:
            linhas.append(f'"python3 {PROJ}/apps/abrir_app.py {PROJ}/apps/atalhos_usuario.py '
                          f'executar {a["id"]}"')
            linhas.append(f"  {tecla}")
    caminho = os.path.join(HOME, ".xbindkeysrc-computador-retro")
    try:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("\n".join(linhas) + "\n")
    except Exception:
        pass


def por_no_launcher(atalho, na_dock=False):
    """Põe o atalho no Launcher (ícones personalizados) e, se pedir,
    também na Dock — reusando o launcher.py que já existe."""
    import launcher
    comando = (f'python3 "{PROJ}/apps/abrir_app.py" "{PROJ}/apps/atalhos_usuario.py" '
               f'executar {atalho["id"]}')
    item = launcher.adicionar(atalho["nome"], comando, "",
                              atalho.get("cor", "#5856d6"))
    if na_dock:
        launcher.por_na_dock(item)
    return item


# ---------------- automações (aba Automação do iPhone) ----------------
def automacoes():
    return ler()["automacoes"]


def criar_automacao(hora, atalho_id):
    m = re.fullmatch(r"\s*([01]?\d|2[0-3]):([0-5]\d)\s*", hora or "")
    if not m or not por_id(atalho_id):
        return None
    dados = ler()
    auto = {"id": f"auto-{int(time.time())}",
            "hora": f"{int(m.group(1)):02d}:{m.group(2)}",
            "atalho_id": atalho_id, "ativo": True, "ultima": ""}
    dados["automacoes"].append(auto)
    salvar(dados)
    return auto


def apagar_automacao(auto_id):
    dados = ler()
    dados["automacoes"] = [x for x in dados["automacoes"]
                           if x.get("id") != auto_id]
    salvar(dados)


def alternar_automacao(auto_id, ativo=None):
    dados = ler()
    for x in dados["automacoes"]:
        if x.get("id") == auto_id:
            x["ativo"] = (not x.get("ativo", True)) if ativo is None \
                else bool(ativo)
            salvar(dados)
            return x
    return None


def verificar_automacoes(agora=None):
    """Roda as automações da hora (chamado pelo app aberto e pela
    linha de comando). Devolve os nomes executados."""
    agora = agora or datetime.datetime.now()
    dados = ler()
    feitos = []
    for x in dados["automacoes"]:
        if (x.get("ativo", True)
                and x.get("hora") == agora.strftime("%H:%M")
                and x.get("ultima") != agora.strftime("%Y-%m-%d")):
            x["ultima"] = agora.strftime("%Y-%m-%d")
            salvar(dados)
            atalho = por_id(x["atalho_id"])
            if atalho:
                executar(atalho["id"])
                feitos.append(atalho["nome"])
    return feitos


# ---------------- o agente cria atalhos ----------------
def _classificar_segmento(seg):
    """Um pedaço do pedido vira uma ação (ou extra dock/biblioteca)."""
    s = _sem_acento(seg).strip(" .")
    if not s:
        return None
    if re.search(r"\b(poe|coloca|bota|adiciona)\b.*\bdock\b", s):
        return ("extra", "dock")
    if re.search(r"\b(poe|coloca|bota|adiciona)\b.*\bbiblioteca\b", s):
        return ("extra", "biblioteca")
    if re.search(r"\b(poe|coloca|bota|adiciona)\b.*\blauncher\b", s):
        return ("extra", "launcher")
    m = re.search(r"(?:desliga|desativar?|tira)\s+(?:o\s+)?foco", s)
    if m:
        return ("acao", {"tipo": "foco", "param": "desligar"})
    m = re.search(r"(?:liga|ativar?|poe|coloca|inicia)\s+(?:o\s+)?foco\s+"
                  r"(?:de\s+|do\s+)?(.+)", s)
    if m:
        modo = m.group(1).strip()
        for conhecido in MODOS_FOCO:
            if conhecido in modo:
                return ("acao", {"tipo": "foco", "param": conhecido})
        return ("acao", {"tipo": "foco", "param": modo})
    m = re.search(r"(?:abre|abrir|abra)\s+(?:o\s+|a\s+)?(?:site\s+)?(.+)",
                  seg.strip(" ."), re.I)
    if m:
        alvo = m.group(1).strip(" .")
        chave = _sem_acento(alvo)
        for palavra in chave.split():
            if palavra in APPS_CONHECIDOS:
                return ("acao", {"tipo": "abrir_app",
                                 "param": APPS_CONHECIDOS[palavra]})
        if "." in alvo or "site" in s:
            return ("acao", {"tipo": "abrir_site",
                             "param": alvo.replace(" ", "")})
        return ("acao", {"tipo": "agente", "param": seg.strip(" .")})
    m = re.search(r"(?:cria|criar|faz)\s+(?:uma\s+)?nota\s+(.+)",
                  seg.strip(" ."), re.I)
    if m:
        return ("acao", {"tipo": "nota", "param": m.group(1).strip()})
    m = re.search(r"(?:me\s+)?lembra\s+(?:de\s+)?(.+)", seg.strip(" ."), re.I)
    if m and "atalho" not in s:
        return ("acao", {"tipo": "lembrete", "param": m.group(1).strip()})
    m = re.search(r"(?:cria|criar|faz)\s+(?:um\s+)?lembrete\s+(.+)",
                  seg.strip(" ."), re.I)
    if m:
        return ("acao", {"tipo": "lembrete", "param": m.group(1).strip()})
    m = re.search(r"(?:fala|diz|falar)\s+[\"“']?(.+?)[\"”']?$",
                  seg.strip(" ."), re.I)
    if m:
        return ("acao", {"tipo": "falar", "param": m.group(1).strip()})
    m = re.search(r"espera\s+(\d+(?:[.,]\d+)?)\s*(?:segundos?|s)?", s)
    if m:
        return ("acao", {"tipo": "esperar", "param": m.group(1)})
    m = re.search(r"(?:avisa|notifica|mostra\s+(?:uma\s+)?notificacao)"
                  r"\s+(.+)", seg.strip(" ."), re.I)
    if m:
        return ("acao", {"tipo": "notificar", "param": m.group(1).strip()})
    if "papel de parede" in s or "wallpaper" in s:
        return ("acao", {"tipo": "papel_parede", "param": "aurora"})
    return ("acao", {"tipo": "agente", "param": seg.strip(" .")})


def interpretar_pedido(texto):
    """Entende 'cria um atalho chamado X que ...' em português.
    Devolve {nome, cor, icone, acoes, extras} ou None."""
    t = (texto or "").strip()
    s = _sem_acento(t)
    if not re.search(r"\b(cria|crie|criar|monta|monte|montar|faz|faca|"
                     r"fazer|adiciona|novo)\b[^.]{0,24}\batalho\b", s):
        return None
    nome, corpo = "", t
    m = re.search(r"chamado\s+[\"“']?([^\"”',]+?)[\"”']?\s+"
                  r"(?:que|para|pra)\s+(.+)", t, re.I | re.S)
    if m:
        nome, corpo = m.group(1).strip(), m.group(2).strip()
    else:
        m = re.search(r"chamado\s+[\"“']?([^\"”',.]+)", t, re.I)
        if m:
            nome = m.group(1).strip()
            corpo = ""
        else:
            m = re.search(r"atalho\s+(?:que|para|pra)\s+(.+)", t, re.I | re.S)
            if m:
                corpo = m.group(1).strip()
            else:
                m = re.search(r"atalho\s+(?:de\s+|do\s+|da\s+)?"
                              r"([A-Za-zÀ-ÿ][\wÀ-ÿ ]{1,30}?)\s+"
                              r"(?:que|para|pra)\s+(.+)", t, re.I | re.S)
                if m:
                    nome, corpo = m.group(1).strip(), m.group(2).strip()
    # quebra o corpo em ações: "liga o Foco Estudo e abre as Notas"
    segmentos = re.split(
        r"\s*,\s*|\s+e\s+(?=(?:liga|desliga|abre|abrir|cria|fala|diz|"
        r"espera|avisa|notifica|poe|coloca|bota|muda|troca|lembra|"
        r"mostra|adiciona)\b)", corpo, flags=re.I)
    acoes, extras = [], {"dock": False, "biblioteca": True,
                         "launcher": False}
    for seg in segmentos:
        if not seg or not seg.strip():
            continue
        tipo, valor = _classificar_segmento(seg)
        if tipo == "extra":
            extras[valor] = True
        elif valor not in acoes:
            acoes.append(valor)
    if not nome:
        foco = next((a for a in acoes if a["tipo"] == "foco"
                     and a["param"] != "desligar"), None)
        app = next((a for a in acoes if a["tipo"] == "abrir_app"), None)
        if foco:
            nome = foco["param"].title()
        elif app:
            nome = "Abrir " + app["param"].title()
        else:
            nome = "Meu Atalho"
    nome = nome[:40].strip().title() if nome.islower() else nome[:40].strip()
    return {"nome": nome, "cor": _cor_padrao(nome + " " + corpo, acoes),
            "icone": _icone_padrao(nome + " " + corpo, acoes),
            "acoes": acoes, "extras": extras}


def criar_pelo_agente(texto):
    """Cria (ou atualiza) o atalho pedido ao agente, de verdade.
    Devolve (atalho, resumo) ou (None, None)."""
    pedido = interpretar_pedido(texto)
    if not pedido:
        return None, None
    existente = por_id(pedido["nome"])
    if existente:
        atalho = atualizar(existente["id"], nome=pedido["nome"],
                           cor=pedido["cor"], icone=pedido["icone"],
                           origem="agente", acoes=pedido["acoes"],
                           na_biblioteca=pedido["extras"]["biblioteca"])
        verbo = "Atualizei"
    else:
        atalho = criar(pedido["nome"], pedido["cor"], pedido["acoes"],
                       na_biblioteca=pedido["extras"]["biblioteca"],
                       icone=pedido["icone"], origem="agente")
        verbo = "Criei"
    extras_txt = []
    if pedido["extras"]["dock"] or pedido["extras"]["launcher"]:
        try:
            por_no_launcher(atalho, na_dock=pedido["extras"]["dock"])
            extras_txt.append("na Dock" if pedido["extras"]["dock"]
                              else "no Launcher")
        except Exception:
            pass
    descricoes = ", ".join(
        f"{TIPOS_ACAO[a['tipo']][0]}"
        + (f" ({a['param']})" if a.get("param") else "")
        for a in pedido["acoes"]) or "sem ações ainda"
    resumo = (f"{verbo} o atalho “{atalho['nome']}” no app Atalhos: "
              f"{descricoes}. Ele já aparece em Meus Atalhos"
              + (f" e {' e '.join(extras_txt)}" if extras_txt else "")
              + "; toque no play do cartão pra rodar.")
    return atalho, resumo


# ---------------- execução das ações ----------------
def _sh(cmd):
    subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)


def _abrir_externo(alvo):
    """Arquivo no app padrao SEM shell (nome com $/aspas/$(...)
    nao pode virar outro caminho nem executar): alvo literal."""
    for cmd in (["xdg-open", alvo], ["gio", "open", alvo],
                ["exo-open", alvo]):
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL,
                             start_new_session=True)
            return True
        except Exception:
            continue
    return False


def _abrir_site(url):
    """Site do atalho SEM shell: URL com $/aspas/$(...) literal."""
    subprocess.Popen([os.path.join(PROJ, "abrir-webapp"),
                      "atalho", url],
                     stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL,
                     start_new_session=True)


def _copiar(texto):
    for cmd in (["xclip", "-selection", "clipboard"],
                ["xsel", "--clipboard", "--input"], ["wl-copy"]):
        try:
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            p.communicate(texto.encode(), timeout=3)
            if p.returncode == 0:
                return True
        except Exception:
            continue
    caminho = os.path.join(DATA, "copiado.txt")
    os.makedirs(DATA, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(texto)
    return False


def _avisar(titulo, texto):
    try:
        import foco
        foco.notificar(titulo, texto, app="atalhos")
    except Exception:
        pass


def _info_texto(chave):
    agora = datetime.datetime.now()
    dias = ["segunda-feira", "terça-feira", "quarta-feira",
            "quinta-feira", "sexta-feira", "sábado", "domingo"]
    if chave == "hora":
        return "Agora são " + agora.strftime("%H:%M") + "."
    if chave == "data":
        return (f"Hoje é {dias[agora.weekday()]}, "
                + agora.strftime("%d/%m/%Y") + ".")
    if chave == "dia_semana":
        return "Hoje é " + dias[agora.weekday()] + "."
    if chave == "semana_ano":
        return f"Estamos na semana {agora.isocalendar()[1]} do ano."
    if chave == "dia_ano":
        return f"Hoje é o dia {agora.timetuple().tm_yday} do ano."
    if chave == "dias_fim_ano":
        fim = datetime.date(agora.year, 12, 31)
        return f"Faltam {(fim - agora.date()).days} dias pro fim do ano."
    if chave == "armazenamento":
        import shutil
        livre = shutil.disk_usage(HOME).free / 1e9
        return f"Armazenamento livre: {livre:.1f} GB."
    if chave == "memoria":
        try:
            with open("/proc/meminfo", encoding="utf-8") as f:
                for linha in f:
                    if linha.startswith("MemAvailable:"):
                        kb = int(linha.split()[1])
                        return f"Memória livre: {kb / 1048576:.1f} GB."
        except Exception:
            pass
        return "Não consegui ler a memória agora."
    if chave == "tempo_ligado":
        try:
            with open("/proc/uptime", encoding="utf-8") as f:
                seg = int(float(f.read().split()[0]))
            return (f"Ligado há {seg // 3600}h "
                    f"{(seg % 3600) // 60}min.")
        except Exception:
            return "Não consegui ler o tempo ligado agora."
    if chave == "ip_local":
        import socket
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return "IP local: " + ip
        except Exception:
            return "Sem rede local agora."
    if chave == "nome_aparelho":
        import socket
        return "Nome do aparelho: " + socket.gethostname()
    if chave == "versao":
        try:
            with open(os.path.join(PROJ, "VERSION"),
                      encoding="utf-8") as f:
                return "Computador Retrô " + f.read().strip()
        except Exception:
            return "Computador Retrô (versão local)."
    if chave == "qtd_atalhos":
        return f"Você tem {len(ler()['atalhos'])} atalho(s) salvo(s)."
    if chave == "qtd_notas":
        notas = _ler_json(os.path.join(DATA, "notas.json"), [])
        return f"Você tem {len(notas) if isinstance(notas, list) else 0} nota(s)."
    if chave == "qtd_lembretes":
        lembretes = _ler_json(
            os.path.join(DATA, "lembretes-muse.json"), [])
        return (f"Você tem "
                f"{len(lembretes) if isinstance(lembretes, list) else 0} "
                "lembrete(s).")
    return f"Informação '{chave}' não achei."


def _calcular(expr):
    import ast
    texto = expr.strip().lower()
    m = re.fullmatch(r"([\d.,]+)\s*%\s*de\s*([\d.,]+)", texto)
    if m:
        pct = float(m.group(1).replace(",", "."))
        total = float(m.group(2).replace(",", "."))
        return pct * total / 100.0
    m = re.fullmatch(r"raiz de ([\d.,]+)", texto)
    if m:
        return float(m.group(1).replace(",", ".")) ** 0.5
    limpo = (texto.replace(",", ".").replace("x", "*")
             .replace("×", "*").replace("÷", "/").replace("^", "**"))
    if not re.fullmatch(r"[0-9\.\+\-\*/\(\) ]+", limpo):
        raise ValueError(expr)
    ops = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
           ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
           ast.Pow: lambda a, b: a ** b,
           ast.USub: lambda a: -a, ast.UAdd: lambda a: a}

    def avaliar(no):
        if isinstance(no, ast.Expression):
            return avaliar(no.body)
        if isinstance(no, ast.Constant) and isinstance(
                no.value, (int, float)):
            return float(no.value)
        if isinstance(no, ast.BinOp) and type(no.op) in ops:
            return ops[type(no.op)](avaliar(no.left),
                                     avaliar(no.right))
        if isinstance(no, ast.UnaryOp) and type(no.op) in ops:
            return ops[type(no.op)](avaliar(no.operand))
        raise ValueError(expr)
    return avaliar(ast.parse(limpo, mode="eval"))


_CONVERSOES_FATOR = {
    ("km", "milhas"): 0.621371, ("milhas", "km"): 1.60934,
    ("kg", "libras"): 2.20462, ("libras", "kg"): 0.453592,
    ("cm", "polegadas"): 0.393701, ("polegadas", "cm"): 2.54,
    ("metros", "pés"): 3.28084, ("pés", "metros"): 0.3048,
    ("litros", "ml"): 1000.0, ("ml", "litros"): 0.001,
    ("gb", "mb"): 1024.0, ("mb", "gb"): 1 / 1024,
    ("horas", "minutos"): 60.0, ("minutos", "segundos"): 60.0,
    ("dias", "horas"): 24.0, ("semanas", "dias"): 7.0,
    ("gramas", "kg"): 0.001, ("kg", "gramas"): 1000.0,
    ("mm", "cm"): 0.1, ("cm", "mm"): 10.0,
    ("km/h", "m/s"): 1 / 3.6, ("m/s", "km/h"): 3.6,
}


def _fmt_numero(valor):
    texto = f"{valor:.4f}".rstrip("0").rstrip(".")
    return texto.replace(".", ",") if texto else "0"


def _executar_acao(acao, confirmar=False):
    tipo, param = acao.get("tipo"), str(acao.get("param", "")).strip()
    if tipo in CATALOGO:
        base, preset = CATALOGO[tipo]
        return _executar_acao(
            {"tipo": base, "param": param or preset},
            confirmar=confirmar)
    if tipo == "abrir_app":
        import apps_v9
        chave = apps_v9.SINONIMOS.get(param.lower(), param.lower())
        if chave == "biblioteca":
            subprocess.Popen(
                [sys.executable,
                 os.path.join(PROJ, "apps", "apps_v9.py"),
                 "biblioteca"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                start_new_session=True)
            return "Abri Biblioteca de Aplicativos."
        nome = apps_v9.abrir_app(chave)
        return f"Abri {nome}." if nome else f"App '{param}' não achei."
    if tipo == "abrir_site":
        url = param if "://" in param else "https://" + param
        _abrir_site(url)
        return f"Abri {url}."
    if tipo == "nota":
        caminho = os.path.join(DATA, "notas.json")
        notas = _ler_json(caminho, [])
        if not isinstance(notas, list):
            notas = []
        titulo, _sep, conteudo = param.partition("|")
        titulo = titulo.strip() or "Nota do atalho"
        notas.insert(0, {"t": titulo,
                         "x": conteudo.strip() or titulo,
                         "pasta": "Ideias",
                         "data": datetime.datetime.now().isoformat(),
                         "fixada": False})
        _salvar_json(caminho, notas)
        return f"Nota '{titulo}' criada."
    if tipo == "lembrete":
        import agente
        return agente.acao_lembrete(param)
    if tipo == "papel_parede":
        import agente
        if param and param.lower() != "aurora" and os.path.isfile(
                os.path.expanduser(param)):
            destino = os.path.expanduser(param)
            for prop in ("/backdrop/screen0/monitor0/workspace0/last-image",
                         "/backdrop/screen0/monitorVirtual-1/workspace0/last-image"):
                subprocess.run(["xfconf-query", "-c", "xfce4-desktop",
                                "-p", prop, "-s", destino],
                               capture_output=True)
            return "Papel de parede trocado."
        return agente.acao_papel_parede("aurora")
    if tipo == "foco":
        import foco
        if param.lower() in ("desligar", "desliga", "off", ""):
            modo, lista = foco.desativar()
            return (f"Foco {modo['nome']} desligado"
                    + (f"; {len(lista)} notificação(ões) segurada(s)."
                       if lista else ".")) if modo else "Nenhum Foco ativo."
        modo = foco.ativar(_slug(param))
        return (f"Foco {modo['nome']} ligado."
                if modo else f"Modo de Foco '{param}' não achei.")
    if tipo == "falar":
        try:
            import voz
            __import__("threading").Thread(
                target=lambda: voz.falar(param), daemon=True).start()
            return f"Falando: {param}"
        except Exception:
            return "Voz não disponível neste aparelho agora."
    if tipo == "esperar":
        try:
            segundos = max(0.0, min(float(param.replace(",", ".")), 60))
        except Exception:
            segundos = 1.0
        time.sleep(segundos)
        return f"Esperei {segundos:g} segundo(s)."
    if tipo == "notificar":
        import foco
        r = foco.notificar("Atalho", param, app="atalhos")
        return ("Notificação segurada pelo Foco." if r.get("segurada")
                else "Notificação mostrada.")
    if tipo == "abrir_pasta":
        pastas = {"inicio": HOME, "casa": HOME,
                  "documentos": _pasta("documentos"),
                  "downloads": _pasta("downloads"),
                  "imagens": _pasta("imagens"),
                  "fotos": _pasta("imagens"),
                  "desktop": _pasta("area_de_trabalho"),
                  "area de trabalho": _pasta("area_de_trabalho"),
                  "lixeira": "lixeira"}
        destino = pastas.get(_sem_acento(param).strip(),
                             os.path.expanduser(param or "~"))
        subprocess.Popen([sys.executable,
                          os.path.join(PROJ, "apps", "apps_v9.py"),
                          "arquivos", destino],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,
                         start_new_session=True)
        return f"Abri a pasta {param or 'Início'} nos Arquivos."
    if tipo == "abrir_arquivo":
        caminho = os.path.expanduser(param)
        if not os.path.exists(caminho):
            return f"Arquivo '{param}' não achei."
        _abrir_externo(caminho)
        return f"Abri {os.path.basename(caminho)}."
    if tipo == "pesquisar_web":
        import urllib.parse
        url = ("https://duckduckgo.com/?q="
               + urllib.parse.quote(param))
        _abrir_site(url)
        return f"Pesquisando '{param}' na web."
    if tipo == "resumir_web":
        import agente
        return agente.acao_pesquisar_resumir(param)
    if tipo == "evento":
        import agente
        return agente.acao_evento(param or "Evento do atalho")
    if tipo == "copiar_texto":
        for cmd in (["xclip", "-selection", "clipboard"],
                    ["xsel", "--clipboard", "--input"],
                    ["wl-copy"]):
            try:
                p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                p.communicate(param.encode(), timeout=3)
                if p.returncode == 0:
                    return "Texto copiado."
            except Exception:
                continue
        caminho = os.path.join(DATA, "copiado.txt")
        os.makedirs(DATA, exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(param)
        return "Texto guardado em copiado.txt (sem área de transferência aqui)."
    if tipo == "criar_pasta":
        nome = re.sub(r"[/\\]", "-", param).strip() or "Pasta nova"
        destino = os.path.join(HOME, nome)
        os.makedirs(destino, exist_ok=True)
        return f"Pasta '{nome}' pronta no Início."
    if tipo == "criar_texto":
        nome = re.sub(r"[/\\]", "-", param).strip() or "nota"
        if not nome.lower().endswith(".txt"):
            nome += ".txt"
        destino = os.path.join(HOME, nome)
        if not os.path.exists(destino):
            with open(destino, "w", encoding="utf-8") as f:
                f.write("")
        return f"Arquivo {nome} pronto no Início."
    if tipo == "organizar_downloads":
        import agente
        return agente.acao_organizar_downloads()
    if tipo == "aparencia":
        import agente
        escuro = _sem_acento(param).strip() in ("escuro", "dark", "noite")
        return agente.acao_ajuste(
            "aparencia", "escuro" if escuro else "claro",
            "aparência escura" if escuro else "aparência clara")
    if tipo in ("volume", "brilho"):
        try:
            valor = int(float(param.replace(",", ".").replace("%", "")))
        except Exception:
            valor = 70 if tipo == "volume" else 90
        valor = max(0, min(100, valor))
        import agente
        if tipo == "volume":
            for cmd in (["pactl", "set-sink-volume",
                         "@DEFAULT_SINK@", f"{valor}%"],
                        ["amixer", "sset", "Master", f"{valor}%"]):
                try:
                    subprocess.run(cmd, capture_output=True)
                except Exception:
                    pass
            agente.acao_ajuste("volume", valor, f"volume {valor}%")
            subprocess.Popen([sys.executable, os.path.join(
                PROJ, "apps", "ilha.py"), "volume", str(valor)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Volume em {valor}%."
        valor = max(20, valor)
        try:
            saida = subprocess.run(["xrandr", "--query"],
                                   capture_output=True,
                                   text=True).stdout
        except Exception:
            saida = ""
        for linha in saida.splitlines():
            if " connected" in linha:
                try:
                    subprocess.run(["xrandr", "--output",
                                    linha.split()[0], "--brightness",
                                    str(valor / 100)],
                                   capture_output=True)
                except Exception:
                    pass
                break
        agente.acao_ajuste("brilho", valor, f"brilho {valor}%")
        subprocess.Popen([sys.executable, os.path.join(
            PROJ, "apps", "ilha.py"), "brilho", str(valor)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"Brilho em {valor}%."
    if tipo == "captura":
        from configuracoes import pasta_usuario as _pasta
        pasta = _pasta("imagens")
        os.makedirs(pasta, exist_ok=True)
        nome = "captura-" + datetime.datetime.now().strftime(
            "%Y%m%d-%H%M%S") + ".png"
        destino = os.path.join(pasta, nome)
        try:
            r = subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab",
                 "-i", os.environ.get("DISPLAY", ":0"),
                 "-frames:v", "1", destino], capture_output=True)
        except Exception:
            return "Não consegui capturar a tela agora."
        if r.returncode == 0 and os.path.exists(destino):
            return f"Tela capturada em Imagens/{nome}."
        return "Não consegui capturar a tela agora."
    if tipo == "bloquear":
        subprocess.Popen([sys.executable,
                          os.path.join(PROJ, "apps", "tela-bloqueio.py")],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,
                         start_new_session=True)
        return "Tela bloqueada."
    if tipo == "timer":
        try:
            minutos = max(0.1, min(float(param.replace(",", ".")), 720))
        except Exception:
            minutos = 5.0
        total = int(minutos * 60)
        subprocess.Popen(
            [sys.executable, os.path.join(PROJ, "apps", "ilha.py"),
             "timer", f"{total // 60:02d}:{total % 60:02d}", "Timer"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True)
        return f"Timer de {minutos:g} minuto(s) rodando na Ilha."
    if tipo == "mostrar_hora":
        import foco
        agora = datetime.datetime.now().strftime("%H:%M")
        foco.notificar("Hora", f"Agora são {agora}.", app="relogio")
        return f"Agora são {agora}."
    if tipo == "calcular":
        try:
            valor = _calcular(param)
        except Exception:
            return f"Não consegui calcular '{param}'."
        resultado = f"{param} = {_fmt_numero(valor)}"
        _avisar("Calculadora", resultado)
        _copiar(_fmt_numero(valor))
        return resultado + " (resultado copiado)"
    if tipo == "converter":
        m = re.fullmatch(r"([\d.,]+)\s+(.+?)\s+para\s+(.+)",
                         param.strip(), re.I)
        if not m:
            return "Use assim: 10 km para milhas."
        valor = float(m.group(1).replace(",", "."))
        de = m.group(2).strip().lower()
        para = m.group(3).strip().lower()
        if (de, para) == ("celsius", "fahrenheit"):
            convertido = valor * 9 / 5 + 32
        elif (de, para) == ("fahrenheit", "celsius"):
            convertido = (valor - 32) * 5 / 9
        elif (de, para) in _CONVERSOES_FATOR:
            convertido = valor * _CONVERSOES_FATOR[(de, para)]
        else:
            return f"Não sei converter {de} para {para} ainda."
        resultado = (f"{_fmt_numero(valor)} {de} = "
                     f"{_fmt_numero(convertido)} {para}")
        _avisar("Conversão", resultado)
        _copiar(_fmt_numero(convertido))
        return resultado + " (resultado copiado)"
    if tipo == "texto":
        operacao, _sep, texto = param.partition("|")
        operacao = operacao.strip().lower()
        texto = texto.strip()
        if operacao == "maiusculas":
            resultado = texto.upper()
        elif operacao == "minusculas":
            resultado = texto.lower()
        elif operacao == "titulo":
            resultado = texto.title()
        elif operacao == "inverter":
            resultado = texto[::-1]
        elif operacao == "contar_palavras":
            resultado = f"{len(texto.split())} palavra(s)"
        elif operacao == "contar_letras":
            resultado = f"{len(texto)} caractere(s)"
        elif operacao == "sem_acentos":
            resultado = "".join(
                c for c in unicodedata.normalize("NFD", texto)
                if unicodedata.category(c) != "Mn")
        elif operacao == "espacos":
            resultado = re.sub(r"\s+", " ", texto).strip()
        else:
            return f"Transformação '{operacao}' não achei."
        _copiar(resultado)
        _avisar("Texto", resultado)
        return resultado + " (copiado)"
    if tipo == "info":
        copiar = param.lower().startswith("copiar:")
        chave = param.split(":", 1)[1].strip() if copiar else param
        texto = _info_texto(_sem_acento(chave).replace(" ", "_"))
        if copiar:
            _copiar(texto)
            return texto + " (copiado)"
        _avisar("Informação", texto)
        return texto
    if tipo == "contar_arquivos":
        pastas = {"inicio": HOME, "casa": HOME,
                  "documentos": _pasta("documentos"),
                  "downloads": _pasta("downloads"),
                  "imagens": _pasta("imagens"),
                  "desktop": _pasta("area_de_trabalho"),
                  "lixeira": os.path.join(
                      HOME, ".local/share/Trash/files")}
        destino = pastas.get(_sem_acento(param).strip(),
                             os.path.expanduser(param or "~"))
        total, tamanho = 0, 0
        for raiz, _dirs, arquivos in os.walk(destino):
            for nome in arquivos:
                total += 1
                try:
                    tamanho += os.path.getsize(
                        os.path.join(raiz, nome))
                except OSError:
                    pass
        mb = tamanho / 1e6
        texto = (f"{param or 'Início'}: {total} arquivo(s), "
                 f"{mb:.1f} MB.")
        _avisar("Arquivos", texto)
        return texto
    if tipo == "sequencia":
        resultados = []
        for parte in param.split(";"):
            parte = parte.strip()
            if not parte:
                continue
            sub_tipo, _sep, sub_param = parte.partition(":")
            resultados.append(_executar_acao(
                {"tipo": sub_tipo.strip(),
                 "param": sub_param.strip()}, confirmar=confirmar))
        return " ".join(resultados) or "Rotina vazia."
    if tipo == "agente":
        if PERIGOSO.search(param) and not confirmar:
            return ("__CONFIRMAR__ Esse comando pode apagar, instalar ou "
                    f"enviar: “{param}”. Confirme pra executar.")
        import agente
        _etapas, resumo = agente.executar(param, confirmar=confirmar)
        return resumo or "O agente não conseguiu fazer isso."
    return f"Ação '{tipo}' desconhecida."


def executar(aid, confirmar=False, progresso=None):
    """Roda a sequência inteira; devolve (passos, precisa_confirmar).
    progresso(texto, indice) é chamado a cada passo (pra tela)."""
    atalho = por_id(aid)
    if not atalho:
        return [f"Atalho '{aid}' não achei."], False
    passos = []
    for i, acao in enumerate(atalho.get("acoes", [])):
        resultado = _executar_acao(acao, confirmar=confirmar)
        if resultado.startswith("__CONFIRMAR__"):
            passos.append(resultado.replace("__CONFIRMAR__ ", ""))
            if progresso:
                progresso(passos[-1], i)
            return passos, True
        passos.append(resultado)
        if progresso:
            progresso(resultado, i)
    _registrar_execucao(atalho["id"])
    return passos, False


# ---------------- ícones desenhados (sem emoji) ----------------
def desenhar_icone(c, cx, cy, t, icone, cor="white", fundo=None):
    """Glifo vetorial simples centrado em (cx, cy), meia-largura t."""
    wdt = max(2, int(t / 6))
    if icone == "raio":
        c.create_polygon(cx + t * .25, cy - t, cx - t * .55, cy + t * .15,
                         cx - t * .02, cy + t * .15, cx - t * .25, cy + t,
                         cx + t * .55, cy - t * .15, cx + t * .02,
                         cy - t * .15, fill=cor, outline="")
    elif icone == "livro":
        c.create_rectangle(cx - t, cy - t * .8, cx, cy + t * .8,
                           outline=cor, width=wdt)
        c.create_rectangle(cx, cy - t * .8, cx + t, cy + t * .8,
                           outline=cor, width=wdt)
        c.create_line(cx, cy - t * .8, cx, cy + t * .8, fill=cor,
                      width=wdt)
        for dy in (-.38, 0, .38):
            c.create_line(cx - t * .78, cy + t * dy, cx - t * .22,
                          cy + t * dy, fill=cor, width=max(2, wdt - 1))
            c.create_line(cx + t * .22, cy + t * dy, cx + t * .78,
                          cy + t * dy, fill=cor, width=max(2, wdt - 1))
    elif icone == "lua":
        c.create_oval(cx - t, cy - t, cx + t, cy + t, fill=cor, outline="")
        if fundo:
            c.create_oval(cx - t * .25, cy - t * 1.05, cx + t * 1.15,
                          cy + t * .75, fill=fundo, outline="")
    elif icone == "musica":
        c.create_line(cx + t * .45, cy - t, cx + t * .45, cy + t * .55,
                      fill=cor, width=wdt + 1)
        c.create_polygon(cx + t * .45, cy - t, cx + t, cy - t * .7,
                         cx + t, cy - t * .25, cx + t * .45, cy - t * .55,
                         fill=cor, outline="")
        c.create_oval(cx - t * .35, cy + t * .35, cx + t * .5, cy + t,
                      fill=cor, outline="")
    elif icone == "camera":
        c.create_rectangle(cx - t, cy - t * .65, cx + t, cy + t * .75,
                           outline=cor, width=wdt)
        c.create_rectangle(cx - t * .35, cy - t, cx + t * .35,
                           cy - t * .65, outline=cor, width=wdt)
        c.create_oval(cx - t * .42, cy - t * .38, cx + t * .42,
                      cy + t * .48, outline=cor, width=wdt)
    elif icone == "controle":
        try:
            from liquid import _rr as _rr_icone
            _rr_icone(c, cx - t, cy - t * .58, cx + t, cy + t * .62,
                      t * .55, fill="", outline=cor, width=wdt)
        except Exception:
            c.create_rectangle(cx - t, cy - t * .58, cx + t,
                               cy + t * .62, outline=cor, width=wdt)
        c.create_line(cx - t * .55, cy - t * .28, cx - t * .55,
                      cy + t * .32, fill=cor, width=wdt)
        c.create_line(cx - t * .82, cy, cx - t * .28, cy, fill=cor,
                      width=wdt)
        for dx, dy in ((.45, -.22), (.72, .05), (.45, .32)):
            c.create_oval(cx + t * dx - 3, cy + t * dy - 3,
                          cx + t * dx + 3, cy + t * dy + 3,
                          fill=cor, outline="")
    elif icone == "coracao":
        c.create_oval(cx - t, cy - t * .75, cx, cy + t * .25, fill=cor,
                      outline="")
        c.create_oval(cx, cy - t * .75, cx + t, cy + t * .25, fill=cor,
                      outline="")
        c.create_polygon(cx - t * .92, cy - t * .05, cx + t * .92,
                         cy - t * .05, cx, cy + t, fill=cor, outline="")
    elif icone == "estrela":
        import math
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            raio = t if i % 2 == 0 else t * .45
            pts += [cx + raio * math.cos(ang), cy + raio * math.sin(ang)]
        c.create_polygon(*pts, fill=cor, outline="")
    elif icone == "casa":
        c.create_line(cx - t, cy - t * .1, cx, cy - t, cx + t,
                      cy - t * .1, fill=cor, width=wdt + 1)
        c.create_rectangle(cx - t * .65, cy - t * .1, cx + t * .65,
                           cy + t * .85, outline=cor, width=wdt)
    elif icone == "maleta":
        c.create_rectangle(cx - t, cy - t * .45, cx + t, cy + t * .8,
                           outline=cor, width=wdt)
        c.create_rectangle(cx - t * .4, cy - t * .9, cx + t * .4,
                           cy - t * .45, outline=cor, width=wdt)
        c.create_line(cx - t, cy + t * .12, cx + t, cy + t * .12,
                      fill=cor, width=wdt)
    elif icone == "lapis":
        c.create_polygon(cx - t * .7, cy + t * .7, cx - t * .45,
                         cy + t * .15, cx + t * .55, cy - t * .85,
                         cx + t * .85, cy - t * .55, cx - t * .15,
                         cy + t * .45, fill=cor, outline="")
    elif icone == "relogio":
        c.create_oval(cx - t, cy - t, cx + t, cy + t, outline=cor,
                      width=wdt)
        c.create_line(cx, cy, cx, cy - t * .6, fill=cor, width=wdt)
        c.create_line(cx, cy, cx + t * .45, cy + t * .2, fill=cor,
                      width=wdt)
    elif icone == "sol":
        import math
        c.create_oval(cx - t * .5, cy - t * .5, cx + t * .5, cy + t * .5,
                      fill=cor, outline="")
        for i in range(8):
            ang = i * math.pi / 4
            c.create_line(cx + t * .68 * math.cos(ang),
                          cy + t * .68 * math.sin(ang),
                          cx + t * .95 * math.cos(ang),
                          cy + t * .95 * math.sin(ang),
                          fill=cor, width=wdt)
    elif icone == "sino":
        c.create_arc(cx - t * .8, cy - t, cx + t * .8, cy + t * .7,
                     start=0, extent=180, style="pieslice", fill=cor,
                     outline="")
        c.create_rectangle(cx - t * .8, cy - t * .15, cx + t * .8,
                           cy + t * .45, fill=cor, outline="")
        c.create_oval(cx - t * .22, cy + t * .55, cx + t * .22,
                      cy + t * .95, fill=cor, outline="")
    elif icone == "pasta":
        c.create_polygon(cx - t, cy + t * .75, cx - t, cy - t * .55,
                         cx - t * .25, cy - t * .55, cx + t * .05,
                         cy - t * .2, cx + t, cy - t * .2, cx + t,
                         cy + t * .75, outline=cor, width=wdt, fill="")
    elif icone == "globo":
        c.create_oval(cx - t, cy - t, cx + t, cy + t, outline=cor,
                      width=wdt)
        c.create_oval(cx - t * .45, cy - t, cx + t * .45, cy + t,
                      outline=cor, width=wdt)
        c.create_line(cx - t, cy, cx + t, cy, fill=cor, width=wdt)
    elif icone == "check":
        c.create_line(cx - t * .8, cy, cx - t * .25, cy + t * .6,
                      cx + t * .85, cy - t * .7, fill=cor, width=wdt + 2)
    elif icone == "play":
        c.create_polygon(cx - t * .55, cy - t * .8, cx - t * .55,
                         cy + t * .8, cx + t * .8, cy, fill=cor,
                         outline="")
    else:
        c.create_polygon(cx - t * .55, cy - t * .8, cx - t * .55,
                         cy + t * .8, cx + t * .8, cy, fill=cor,
                         outline="")


# ---- desenho suave (imagem 4x reduzida), igual ao MacBook/iPhone ----
_CACHE_IMG = {}


def _rgb(cor):
    if cor == "white":
        return (255, 255, 255)
    if cor == "black":
        return (0, 0, 0)
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))


def _mist(cor, outra, t):
    a, b = _rgb(cor), _rgb(outra)
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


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
    from PIL import Image, ImageDraw
    masc = Image.new("L", im.size, 0)
    ImageDraw.Draw(masc).rounded_rectangle(
        [c * E for c in caixa], radius=raio * E, fill=255)
    # coluna de 1px esticada na largura: mesmo gradiente, sem
    # desenhar centenas de linhas em 4x a cada cartao (a grade
    # de 18 cartoes levava segundos e a janela abria branca)
    coluna = Image.new("RGB", (1, im.height))
    y0, y1 = caixa[1] * E, caixa[3] * E
    coluna.putdata([tuple(
        round(topo[i] + (base[i] - topo[i]) * max(
            0.0, min(1.0, (y - y0) / max(y1 - y0, 1))))
        for i in range(3)) for y in range(im.height)])
    im.paste(coluna.resize(im.size), (0, 0), masc)


def _sombra(im, caixa, raio, alfa=70, dy=3, blur=6, E=4):
    from PIL import Image, ImageDraw, ImageFilter
    camada = Image.new("RGBA", (max(1, im.width // E),
                                max(1, im.height // E)), (0, 0, 0, 0))
    ImageDraw.Draw(camada).rounded_rectangle(
        [caixa[0], caixa[1] + dy, caixa[2], caixa[3] + dy],
        radius=raio, fill=(20, 20, 40, alfa))
    camada = camada.filter(
        ImageFilter.GaussianBlur(max(1, blur / 2))).resize(
            im.size, Image.BICUBIC)
    im.alpha_composite(camada)


def _glifo_img(im, icone, cx, cy, t, cor, E=4):
    """Mesmos glifos desenhados de desenhar_icone, em imagem 4x
    antisserrilhada com pontas redondas (sem emoji)."""
    import math
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(im)
    rgba = cor + (255,) if len(cor) == 3 else cor
    wdt = max(2.2, t / 6)

    def linha(pts, larg=None, fill=None):
        larg = larg or wdt
        d.line([(x * E, y * E) for x, y in pts], fill=fill or rgba,
               width=round(larg * E), joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = larg / 2
            d.ellipse([(x - r) * E, (y - r) * E, (x + r) * E,
                       (y + r) * E], fill=fill or rgba)

    def poli(pts):
        d.polygon([(x * E, y * E) for x, y in pts], fill=rgba)

    def oval(x0, y0, x1, y1, **kw):
        d.ellipse([x0 * E, y0 * E, x1 * E, y1 * E], **kw)

    if icone == "raio":
        poli([(cx + t * .25, cy - t), (cx - t * .55, cy + t * .15),
              (cx - t * .02, cy + t * .15), (cx - t * .25, cy + t),
              (cx + t * .55, cy - t * .15), (cx + t * .02, cy - t * .15)])
    elif icone == "livro":
        for sx in (-1, 1):
            d.rounded_rectangle(
                [(cx + min(0, sx) * t) * E, (cy - t * .8) * E,
                 (cx + max(0, sx) * t) * E, (cy + t * .8) * E],
                radius=2.5 * E, outline=rgba, width=round(wdt * E))
            for dy in (-.38, 0, .38):
                linha([(cx + sx * t * .78, cy + t * dy),
                       (cx + sx * t * .22, cy + t * dy)], wdt - .7)
    elif icone == "lua":
        camada = Image.new("RGBA", im.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(camada)
        dc.ellipse([(cx - t) * E, (cy - t) * E, (cx + t) * E,
                    (cy + t) * E], fill=rgba)
        masc = Image.new("L", im.size, 0)
        ImageDraw.Draw(masc).ellipse(
            [(cx - t * .25) * E, (cy - t * 1.05) * E,
             (cx + t * 1.15) * E, (cy + t * .75) * E], fill=255)
        camada.putalpha(Image.composite(
            Image.new("L", im.size, 0), camada.getchannel("A"), masc))
        im.alpha_composite(camada)
    elif icone == "musica":
        linha([(cx + t * .45, cy - t), (cx + t * .45, cy + t * .55)],
              wdt + 1)
        poli([(cx + t * .45, cy - t), (cx + t, cy - t * .7),
              (cx + t, cy - t * .25), (cx + t * .45, cy - t * .55)])
        oval(cx - t * .35, cy + t * .35, cx + t * .5, cy + t, fill=rgba)
    elif icone == "camera":
        d.rounded_rectangle([(cx - t) * E, (cy - t * .65) * E,
                             (cx + t) * E, (cy + t * .75) * E],
                            radius=3 * E, outline=rgba,
                            width=round(wdt * E))
        d.rounded_rectangle([(cx - t * .35) * E, (cy - t) * E,
                             (cx + t * .35) * E, (cy - t * .65) * E],
                            radius=2 * E, outline=rgba,
                            width=round(wdt * E))
        oval(cx - t * .42, cy - t * .38, cx + t * .42, cy + t * .48,
             outline=rgba, width=round(wdt * E))
    elif icone == "controle":
        d.rounded_rectangle([(cx - t) * E, (cy - t * .58) * E,
                             (cx + t) * E, (cy + t * .62) * E],
                            radius=t * .55 * E, outline=rgba,
                            width=round(wdt * E))
        linha([(cx - t * .55, cy - t * .28), (cx - t * .55, cy + t * .32)])
        linha([(cx - t * .82, cy), (cx - t * .28, cy)])
        for dx, dy in ((.45, -.22), (.72, .05), (.45, .32)):
            oval(cx + t * dx - 3, cy + t * dy - 3, cx + t * dx + 3,
                 cy + t * dy + 3, fill=rgba)
    elif icone == "coracao":
        pts = []
        for i in range(41):
            a = math.pi + i * math.pi / 20
            # curva de coracao suave (lobos + ponta), sem topo achatado
            x = 16 * math.sin(a) ** 3
            y = (13 * math.cos(a) - 5 * math.cos(2 * a)
                 - 2 * math.cos(3 * a) - math.cos(4 * a))
            pts.append((cx + x * t / 17, cy - y * t / 17))
        poli(pts)
    elif icone == "estrela":
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            raio = t if i % 2 == 0 else t * .45
            pts.append((cx + raio * math.cos(ang),
                        cy + raio * math.sin(ang)))
        poli(pts)
    elif icone == "casa":
        linha([(cx - t, cy - t * .1), (cx, cy - t), (cx + t, cy - t * .1)],
              wdt + 1)
        d.rounded_rectangle([(cx - t * .65) * E, (cy - t * .1) * E,
                             (cx + t * .65) * E, (cy + t * .85) * E],
                            radius=2 * E, outline=rgba,
                            width=round(wdt * E))
    elif icone == "maleta":
        d.rounded_rectangle([(cx - t) * E, (cy - t * .45) * E,
                             (cx + t) * E, (cy + t * .8) * E],
                            radius=3 * E, outline=rgba,
                            width=round(wdt * E))
        d.rounded_rectangle([(cx - t * .4) * E, (cy - t * .9) * E,
                             (cx + t * .4) * E, (cy - t * .45) * E],
                            radius=2.5 * E, outline=rgba,
                            width=round(wdt * E))
        linha([(cx - t, cy + t * .12), (cx + t, cy + t * .12)])
    elif icone == "lapis":
        poli([(cx - t * .7, cy + t * .7), (cx - t * .45, cy + t * .15),
              (cx + t * .55, cy - t * .85), (cx + t * .85, cy - t * .55),
              (cx - t * .15, cy + t * .45)])
    elif icone == "relogio":
        oval(cx - t, cy - t, cx + t, cy + t, outline=rgba,
             width=round(wdt * E))
        linha([(cx, cy), (cx, cy - t * .6)])
        linha([(cx, cy), (cx + t * .45, cy + t * .2)])
    elif icone == "sol":
        oval(cx - t * .5, cy - t * .5, cx + t * .5, cy + t * .5, fill=rgba)
        for i in range(8):
            ang = i * math.pi / 4
            linha([(cx + t * .68 * math.cos(ang),
                    cy + t * .68 * math.sin(ang)),
                   (cx + t * .95 * math.cos(ang),
                    cy + t * .95 * math.sin(ang))])
    elif icone == "sino":
        d.pieslice([(cx - t * .8) * E, (cy - t) * E, (cx + t * .8) * E,
                    (cy + t * .7) * E], 180, 360, fill=rgba)
        d.rectangle([(cx - t * .8) * E, (cy - t * .15) * E,
                     (cx + t * .8) * E, (cy + t * .45) * E], fill=rgba)
        oval(cx - t * .22, cy + t * .55, cx + t * .22, cy + t * .95,
             fill=rgba)
    elif icone == "pasta":
        linha([(cx - t, cy + t * .75), (cx - t, cy - t * .55),
               (cx - t * .25, cy - t * .55), (cx + t * .05, cy - t * .2),
               (cx + t, cy - t * .2), (cx + t, cy + t * .75),
               (cx - t, cy + t * .75)])
    elif icone == "globo":
        oval(cx - t, cy - t, cx + t, cy + t, outline=rgba,
             width=round(wdt * E))
        oval(cx - t * .45, cy - t, cx + t * .45, cy + t, outline=rgba,
             width=round(wdt * E))
        linha([(cx - t, cy), (cx + t, cy)])
    elif icone == "check":
        linha([(cx - t * .8, cy), (cx - t * .25, cy + t * .6),
               (cx + t * .85, cy - t * .7)], wdt + 2)
    else:  # play e qualquer outro
        poli([(cx - t * .55, cy - t * .8), (cx - t * .55, cy + t * .8),
              (cx + t * .8, cy)])


def _texto_img(d, x, y, texto, fonte, cor, E=4, ancora="w"):
    caixa = d.textbbox((0, 0), texto, font=fonte)
    larg = (caixa[2] - caixa[0]) / E
    if ancora == "c":
        x = x - larg / 2
    elif ancora == "e":
        x = x - larg
    d.text((x * E - caixa[0], y * E - caixa[1]), texto, font=fonte,
           fill=cor)
    return larg


def _img_cartao(w, h, cor, icone, nome, rodape, sel=False, hover=False):
    """Cartao colorido igual ao Atalhos do iPhone/MacBook: gradiente
    delicado na cor viva, sombra desfocada, fio de luz no topo,
    glifo/play/.../nome antisserrilhados; anel azul suave no
    selecionado e leve clareada no hover."""
    chave = ("cartao", w, h, cor, icone, nome, rodape, sel, hover)
    if chave in _CACHE_IMG:
        return _CACHE_IMG[chave]
    from PIL import Image, ImageDraw
    E = 2  # 2x basta e abre leve
    im = Image.new("RGBA", (w * E, h * E), (255, 255, 255, 255))
    caixa = (6, 5, w - 6, h - 7)
    _sombra(im, caixa, 24, alfa=85 if hover else 60, dy=3, blur=7, E=E)
    base = _mist(cor, "#ffffff", .10) if hover else _rgb(cor)
    topo = tuple(min(255, round(c + (255 - c) * .16)) for c in base)
    fundo = tuple(round(c * .94) for c in base)
    _gradiente(im, caixa, 24, topo, fundo, E=E)
    d = ImageDraw.Draw(im)
    # fio de luz no topo, sumindo nas laterais
    for i in range(28):
        t = i / 27
        alfa = round(90 * (1 - abs(t - .5) * 2) ** 1.5)
        x = caixa[0] + 24 + (caixa[2] - caixa[0] - 48) * t
        d.line([(x * E, (caixa[1] + 1) * E),
                ((x + (caixa[2] - caixa[0] - 48) / 27) * E,
                 (caixa[1] + 1) * E)], fill=(255, 255, 255, alfa),
               width=round(1.2 * E))
    # fio interno delicado seguindo o canto do cartao
    d.rounded_rectangle([(caixa[0] + .75) * E, (caixa[1] + .75) * E,
                         (caixa[2] - .75) * E, (caixa[3] - .75) * E],
                        radius=23 * E, outline=(255, 255, 255, 64),
                        width=round(1.1 * E))
    if sel:
        # anel de foco com respiro branco, sem a linha dura colada
        d.rounded_rectangle([3 * E, 2 * E, (w - 3) * E, (h - 4) * E],
                            radius=26 * E, outline=(255, 255, 255, 255),
                            width=round(2.4 * E))
        d.rounded_rectangle([1.4 * E, .6 * E, (w - 1.4) * E,
                             (h - 2.6) * E], radius=27 * E,
                            outline=(0, 122, 255, 235),
                            width=round(2.6 * E))
    # icone dentro de quadrado fosco arredondado, igual ao MacBook
    _fosco = tuple(round(c + (255 - c) * .30) for c in _rgb(cor))
    _borda = tuple(round(c + (255 - c) * .48) for c in _rgb(cor))
    d.rounded_rectangle([22 * E, 20 * E, 76 * E, 74 * E], radius=16 * E,
                        fill=_fosco + (255,), outline=_borda + (255,),
                        width=round(1.1 * E))
    _glifo_img(im, icone, 49, 47, 20, (255, 255, 255), E=E)
    d = ImageDraw.Draw(im)
    px = w - 47
    _sombra(im, (px - 22, 20, px + 22, 64), 22, alfa=55, dy=2, blur=5, E=E)
    d = ImageDraw.Draw(im)
    d.ellipse([(px - 22) * E, 20 * E, (px + 22) * E, 64 * E],
              fill=(255, 255, 255, 255))
    _glifo_img(im, "play", px + 2, 42, 11.5, _rgb(cor), E=E)
    d = ImageDraw.Draw(im)
    # "..." centrado embaixo do play, longe da borda do cartao
    for i in range(3):
        dx = px - 13 + i * 13
        d.ellipse([(dx - 3.2) * E, 76.8 * E, (dx + 3.2) * E, 83.2 * E],
                  fill=(255, 255, 255, 225))
    fonte_nome = _fonte("bold", 20, E=E)
    texto = nome
    while texto and d.textbbox((0, 0), texto, font=fonte_nome)[2] / E \
            > w - 48:
        texto = texto[:-2].rstrip() + "\u2026"
    _texto_img(d, 24, h - 62, texto, fonte_nome, (255, 255, 255, 255), E=E)
    _texto_img(d, 24, h - 33, rodape, _fonte("regular", 12.5, E=E),
               (255, 255, 255, 222), E=E)
    im = im.resize((w, h), Image.LANCZOS)
    _CACHE_IMG[chave] = im
    return im



# ---------------- app Atalhos estilo iPhone ----------------
def app(inicial=None):
    """App Atalhos igual ao do iPhone: Meus Atalhos em grade de
    cartões coloridos, Galeria, Automação e editor de blocos."""
    import threading
    import tkinter as tk
    sys.path.insert(0, os.path.join(PROJ, "apps"))
    from liquid import _rr, _mistura
    try:
        from macbook import tema_tk, semaforo
    except Exception:
        tema_tk, semaforo = (lambda r: r), None
    BRANCO, FUNDO, TXT, SUB, AZUL = "#ffffff", "#f2f2f7", "#1d1d1f", \
        "#8e8e93", "#007aff"
    r = tk.Tk(); r.title("Atalhos")
    tema_tk(r); r.configure(bg=BRANCO, cursor="arrow")
    W, H = 1220, 850
    x = max(0, (r.winfo_screenwidth() - W) // 2)
    y = max(36, (r.winfo_screenheight() - H) // 2)
    r.geometry(f"{W}x{H}+{x}+{y}"); r.minsize(960, 660)
    try:
        from macbook import flutuar_arredondado
        flutuar_arredondado(r, w=W, h=H)
    except Exception:
        pass

    estado = {"aba": "meus", "busca": "", "filtro": "todos",
              "edit": None, "expandido": None,
              "sheet": False, "sheet_busca": "", "auto_form": False,
              "auto_atalho": None, "mtime": 0.0, "sel": 0}
    widgets = {}
    cartoes_meus = []  # (canvas, atalho, desenhar) da grade atual

    # Foco de verdade (polimento 2026-12-25): sem gerenciador de
    # janelas o clique num campo nao dava foco de teclado --
    # digitar na busca/Nova Pasta/editor sumia e o placeholder
    # nunca saia (foto antes 08:05). Janela foca primeiro, campo
    # depois, igual as Notas/Ajustes. Cursor de texto nos campos,
    # seta nos fundos (antes X do X11).
    def focar_campo(campo):
        try:
            r.focus_force(); campo.focus_set()
            campo.after(10, campo.focus_force)
        except Exception:
            pass

    def campo_texto(campo):
        campo.configure(cursor="xterm", highlightthickness=1,
                        highlightbackground="#d9d9e0",
                        highlightcolor=AZUL)
        campo.bind("<Button-1>", lambda e: focar_campo(campo))
        return campo

    def fechar_x(pai, comando, fundo="#f5f5f7"):
        # X redondo no canto da folha, igual ao da folha de
        # execucao (o semaforo solto na folha lia como defeito).
        c = tk.Canvas(pai, width=36, height=36, bg=fundo,
                      highlightthickness=0, bd=0, cursor="hand2")
        c.place(relx=1.0, x=-16, y=14, anchor="ne")
        c.create_oval(2, 2, 34, 34, fill="#e9e9ee", outline="")
        c.create_line(13, 13, 23, 23, fill=SUB, width=3)
        c.create_line(23, 13, 13, 23, fill=SUB, width=3)
        c.bind("<Button-1>", lambda e: comando())
        tk.Misc.lift(c)  # Canvas.lift e tag_raise no Tk
        return c

    def aviso(texto):
        antigo = widgets.pop("toast", None)
        if antigo:
            try:
                antigo.destroy()
            except Exception:
                pass
        toast = tk.Label(r, text=texto, bg="#1d1d1f", fg="white",
                         font=("Noto Sans", 13, "bold"), padx=22, pady=12,
                         wraplength=760, justify="center")
        toast.place(relx=.5, rely=.92, anchor="center")
        toast.lift(); widgets["toast"] = toast
        r.after(3200, lambda: toast.destroy()
                if toast.winfo_exists() else None)

    def pilula(pai, texto, cor, comando, fg="white", largura=None,
               altura=44, fonte=13, fundo=BRANCO):
        largura = largura or max(110, int(len(texto) * fonte * .72) + 44)
        c = tk.Canvas(pai, width=largura, height=altura, bg=fundo,
                      highlightthickness=0, bd=0, cursor="hand2")
        from PIL import Image, ImageDraw, ImageTk
        chave = ("pilula", largura, altura, texto, cor, fg, fonte,
                 fundo)
        im = _CACHE_IMG.get(chave)
        if im is None:
            E = 4
            im = Image.new("RGBA", (largura * E, altura * E),
                           _rgb(fundo) + (255,))
            caixa = (3, 2, largura - 3, altura - 4)
            _sombra(im, caixa, altura // 2, alfa=50, dy=2, blur=5)
            _gradiente(im, caixa, altura // 2,
                       _mist(cor, "#ffffff", .14), _mist(cor, "#000000", .04))
            d = ImageDraw.Draw(im)
            fnt = _fonte("bold", fonte)
            caixa_t = d.textbbox((0, 0), texto, font=fnt)
            _texto_img(d, largura / 2,
                       altura / 2 - (caixa_t[3] - caixa_t[1]) / E / 2 - 1,
                       texto, fnt, _rgb(fg) + (255,), ancora="c")
            im = im.resize((largura, altura), Image.LANCZOS)
            _CACHE_IMG[chave] = im
        c._foto = ImageTk.PhotoImage(im)
        c.create_image(0, 0, image=c._foto, anchor="nw")
        c.bind("<Button-1>", lambda e: comando())
        return c

    def area_rolavel(pai, fundo=BRANCO, registrar=True):
        # Indicador fino cinza recuado dos cantos numa calha
        # propria de 12px (antes barra crua do Tk colada na
        # borda, aparecendo/sumindo e mudando a largura da
        # grade). A calha fica sempre, entao a grade nao pula;
        # o indicador some quando cabe tudo e da pra arrastar.
        quadro = tk.Frame(pai, bg=fundo)
        quadro.pack(fill="both", expand=True)
        calha = tk.Canvas(quadro, width=12, bg=fundo,
                          highlightthickness=0, bd=0)
        calha.pack(side="right", fill="y")
        canvas = tk.Canvas(quadro, bg=fundo, highlightthickness=0, bd=0)
        canvas.pack(side="left", fill="both", expand=True)
        interno = tk.Frame(canvas, bg=fundo)
        janela_id = canvas.create_window((0, 0), window=interno,
                                         anchor="nw")
        _thumb = {"frac": 1.0}

        def _desenhar_indicador(primeiro=None, ultimo=None):
            if primeiro is None:
                primeiro, ultimo = canvas.yview()
            primeiro, ultimo = float(primeiro), float(ultimo)
            _thumb["frac"] = max(0.0, ultimo - primeiro)
            calha.delete("all")
            h = calha.winfo_height()
            if h < 40 or _thumb["frac"] >= 0.999:
                return
            util = h - 12
            tam = max(36, util * _thumb["frac"])
            y0 = 6 + (util - tam) * (
                primeiro / max(1e-6, 1 - _thumb["frac"]))
            _rr(calha, 4, y0, 9, y0 + tam, 2, fill="#c7c7cc",
                outline="#c7c7cc")
        canvas.configure(yscrollcommand=_desenhar_indicador)

        def _arrastar(e):
            h = max(calha.winfo_height() - 12, 1)
            canvas.yview_moveto(max(0.0, min(
                1.0, (e.y - 6) / h - _thumb["frac"] / 2)))
        calha.bind("<Button-1>", _arrastar)
        calha.bind("<B1-Motion>", _arrastar)

        def _ajustar_barra(e=None):
            if not canvas.winfo_exists():
                return
            if canvas.winfo_width() > 1:
                canvas.itemconfigure(
                    janela_id, width=canvas.winfo_width())
            canvas.configure(scrollregion=canvas.bbox("all"))
            _desenhar_indicador()
        interno.bind("<Configure>", _ajustar_barra)
        canvas.bind("<Configure>", _ajustar_barra)
        calha.bind("<Configure>", lambda e: _desenhar_indicador())
        # assenta ja na abertura: sem isso a grade nascia mais
        # larga que a janela (3a coluna cortada, contador pela
        # metade, foto antes 08:05) e so assentava ao interagir.
        canvas.after_idle(_ajustar_barra)
        canvas.after(90, _ajustar_barra)
        interno._canvas_rolavel = canvas
        if registrar:
            widgets["canvas"] = canvas
            widgets["quadro_rolavel"] = quadro
        return interno

    def busca_pilula(pai, valor_inicial, ao_mudar, atalho_teclado=False):
        linha = tk.Frame(pai, bg=BRANCO)
        linha.pack(fill="x", padx=26, pady=(4, 12))
        fundo = tk.Canvas(linha, height=48, bg=BRANCO,
                          highlightthickness=0, bd=0)
        fundo.pack(fill="x")

        foco = {"on": False}

        def desenhar(e=None):
            fundo.delete("all")
            w = max(fundo.winfo_width(), 300)
            from PIL import Image, ImageDraw, ImageTk
            chave = ("busca-atalhos", w, foco["on"])
            im = _CACHE_IMG.get(chave)
            if im is None:
                E = 4
                im = Image.new("RGBA", (w * E, 48 * E),
                               (255, 255, 255, 255))
                _sombra(im, (2, 1, w - 2, 45), 22, alfa=26, dy=2, blur=4)
                _gradiente(im, (2, 1, w - 2, 45), 22,
                           (240, 240, 244), (233, 233, 238))
                d = ImageDraw.Draw(im, "RGBA")
                if foco["on"]:
                    # anel azul de foco igual ao MacBook
                    d.rounded_rectangle(
                        [2.5 * E, 1.5 * E, (w - 2.5) * E, 44.5 * E],
                        radius=21 * E, outline=_rgb(AZUL) + (200,),
                        width=round(2 * E))
                d.arc([(30 - 8) * E, (23 - 8) * E, (30 + 6) * E,
                       (23 + 6) * E], 0, 360, fill=(142, 142, 147, 255),
                      width=round(2.4 * E))
                d.line([(35 * E, 28 * E), (42 * E, 35 * E)],
                       fill=(142, 142, 147, 255), width=round(2.4 * E))
                for x, y in ((35, 28), (42, 35)):
                    d.ellipse([(x - 1.2) * E, (y - 1.2) * E,
                               (x + 1.2) * E, (y + 1.2) * E],
                              fill=(142, 142, 147, 255))
                im = im.resize((w, 48), Image.LANCZOS)
                _CACHE_IMG[chave] = im
            fundo._foto = ImageTk.PhotoImage(im)
            fundo.create_image(0, 0, image=fundo._foto, anchor="nw")
        fundo.bind("<Configure>", desenhar)
        entrada = tk.Entry(linha, font=("Noto Sans", 15), relief="flat",
                           bg="#ececf0", fg=TXT, insertbackground=TXT,
                           highlightthickness=0, bd=0, cursor="xterm")
        entrada.place(x=52, y=8, relwidth=1, width=-76, height=32)
        entrada.bind("<Button-1>", lambda e: focar_campo(entrada))
        if valor_inicial:
            entrada.insert(0, valor_inicial)
        else:
            entrada.insert(0, "Buscar")
            entrada.config(fg=SUB)

        def foco_in(_e):
            foco["on"] = True; desenhar()
            if entrada.get() == "Buscar":
                entrada.delete(0, "end"); entrada.config(fg=TXT)

        def foco_out(_e):
            foco["on"] = False; desenhar()
            if not entrada.get().strip():
                entrada.insert(0, "Buscar"); entrada.config(fg=SUB)
        entrada.bind("<FocusIn>", foco_in)
        entrada.bind("<FocusOut>", foco_out)
        _pendente = {"id": None}

        def _mudou(_e=None):
            # debounce curto: redesenhar a grade a cada tecla
            # engolia letra digitada rapido ("bom" virava "bo").
            if _pendente["id"]:
                entrada.after_cancel(_pendente["id"])
            _pendente["id"] = entrada.after(110, lambda: ao_mudar(
                "" if entrada.get() == "Buscar" else entrada.get()))
        entrada.bind("<KeyRelease>", _mudou)
        if atalho_teclado:
            # Ctrl+F/Cmd+F vai direto pra busca (selecionando o texto
            # que ja estiver la), Esc limpa e o placeholder "Buscar"
            # volta na hora, cinza, devolvendo o foco pra grade pras
            # setas voltarem a andar pelos cartoes -- igual ao
            # Atalhos do MacBook e ao que Notas/Arquivos/Ajustes ja
            # tinham.
            def _focar_busca_atalhos(_e=None):
                if not entrada.winfo_exists():
                    return "break"
                focar_campo(entrada)
                if entrada.get() not in ("", "Buscar"):
                    entrada.selection_range(0, "end")
                    entrada.icursor("end")
                return "break"

            def _esc_busca_atalhos(_e=None):
                entrada.delete(0, "end")
                entrada.insert(0, "Buscar")
                entrada.config(fg=SUB)
                ao_mudar("")
                r.focus_set()
                return "break"
            entrada.bind("<Escape>", _esc_busca_atalhos)
            for _seq in ("<Control-f>", "<Command-f>"):
                r.bind(_seq, _focar_busca_atalhos)
        return entrada

    # ---------- rodar com passos ao vivo ----------
    def rodar(atalho, confirmar=False):
        for chave in ("sheet_run",):
            antigo = widgets.pop(chave, None)
            if antigo:
                antigo.destroy()
        altura_f = min(560, 292 + 46 * len(atalho.get("acoes", [])))
        sombra_r = tk.Frame(r, bg="#c7c7d1")
        sombra_r.place(relx=.5, rely=.54, anchor="center", width=680,
                       height=altura_f, x=0, y=7)
        folha = tk.Frame(r, bg=BRANCO, highlightbackground="#d9d9e0",
                         highlightthickness=1)
        folha.place(relx=.5, rely=.54, anchor="center", width=680,
                    height=altura_f)
        _destruir_folha = folha.destroy
        folha.destroy = lambda: (sombra_r.destroy(),
                                  _destruir_folha())
        folha.lift(); widgets["sheet_run"] = folha
        topo = tk.Canvas(folha, height=104, bg=BRANCO,
                         highlightthickness=0, bd=0, cursor="arrow")
        topo.pack(fill="x", padx=22, pady=(18, 4))

        def desenhar_topo(e=None):
            topo.delete("all")
            cor = atalho.get("cor", CORES[0])
            _rr(topo, 2, 8, 86, 92, 22, fill=cor, outline=cor)
            desenhar_icone(topo, 44, 50, 22, atalho.get("icone", "raio"),
                           "white", fundo=cor)
            topo.create_text(106, 34, anchor="w", text=atalho["nome"],
                             fill=TXT, font=("Noto Sans", 21, "bold"))
            widgets["run_subtitulo"] = topo.create_text(
                106, 64, anchor="w", fill=SUB,
                font=("Noto Sans", 13),
                text="Executando passo a passo…")
            cx = max(topo.winfo_width(), 400) - 34
            topo.create_oval(cx - 20, 12, cx + 20, 52, fill="#e9e9ee",
                             outline="")
            topo.create_line(cx - 7, 25, cx + 7, 39, fill=SUB, width=3)
            topo.create_line(cx + 7, 25, cx - 7, 39, fill=SUB, width=3)
        topo.bind("<Configure>", desenhar_topo)
        topo.bind("<Button-1>", lambda e: folha.destroy()
                  if e.x > topo.winfo_width() - 70 and e.y < 60 else None)
        lista = tk.Frame(folha, bg=BRANCO)
        lista.pack(fill="both", expand=True, padx=26)
        linhas = []
        for acao in atalho.get("acoes", []):
            linha = tk.Frame(lista, bg=BRANCO)
            linha.pack(fill="x", pady=5)
            marca = tk.Canvas(linha, width=34, height=34, bg=BRANCO,
                              highlightthickness=0, bd=0)
            marca.pack(side="left")
            marca.create_oval(5, 5, 29, 29, outline="#d1d1d6", width=2)
            texto = tk.Label(
                linha, bg=BRANCO, fg=SUB, font=("Noto Sans", 14),
                anchor="w", justify="left", wraplength=540,
                text=TIPOS_ACAO[acao["tipo"]][0]
                + (f" · {acao['param']}" if acao.get("param") else ""))
            texto.pack(side="left", fill="x", expand=True, padx=8)
            linhas.append((marca, texto))
        rodape = tk.Frame(folha, bg=BRANCO)
        rodape.pack(fill="x", padx=26, pady=(6, 20))
        resultado = tk.Label(rodape, text="", bg=BRANCO, fg=TXT,
                             font=("Noto Sans", 13), wraplength=600,
                             justify="left", anchor="w")
        resultado.pack(fill="x")
        botoes = tk.Frame(rodape, bg=BRANCO)
        botoes.pack(fill="x", pady=(10, 0))
        pilula(botoes, "Fechar", "#e9e9ee", folha.destroy, fg=TXT
               ).pack(side="right")
        fila = []

        def trabalho():
            passos, precisa = executar(
                atalho["id"], confirmar=confirmar,
                progresso=lambda texto, i: fila.append((i, texto)))
            fila.append(("fim", passos, precisa))

        def drenar():
            if not folha.winfo_exists():
                return
            while fila:
                item = fila.pop(0)
                if item[0] == "fim":
                    _tag, passos, precisa = item
                    resultado.config(text=" ".join(passos))
                    try:
                        topo.itemconfigure(
                            widgets.get("run_subtitulo"),
                            text="Pronto" if not precisa
                            else "Preciso da sua confirmação")
                    except Exception:
                        pass
                    if precisa:
                        pilula(botoes, "Confirmar e fazer", AZUL,
                               lambda: (folha.destroy(),
                                        rodar(atalho, confirmar=True))
                               ).pack(side="left")
                    else:
                        topo.itemconfigure  # noqa - mantém referência
                    continue
                i, texto = item
                if 0 <= i < len(linhas):
                    marca, rotulo = linhas[i]
                    marca.delete("all")
                    marca.create_oval(3, 3, 31, 31, fill="#34c759",
                                      outline="")
                    desenhar_icone(marca, 17, 17, 9, "check", "white")
                    rotulo.config(fg=TXT)
            r.after(120, drenar)
        threading.Thread(target=trabalho, daemon=True).start()
        drenar()

    # ---------- Meus Atalhos ----------
    def cartao_atalho(pai, atalho, indice=0):
        c = tk.Canvas(pai, width=360, height=156, bg=BRANCO,
                      highlightthickness=0, bd=0, cursor="hand2")
        cor = atalho.get("cor", CORES[0])

        def desenhar(hover=False):
            c.delete("all")
            w = max(c.winfo_width(), 240); h = 156
            n = len(atalho.get("acoes", []))
            rodape = f"{n} ação" if n == 1 else f"{n} ações"
            if atalho.get("pasta"):
                rodape += " · " + atalho["pasta"]
            elif atalho.get("origem") == "agente":
                rodape += " · criado pelo Muse"
            _ult = texto_ultima_execucao(atalho)
            if _ult:
                rodape += " · " + _ult
            from PIL import ImageTk
            # Anel azul suave no cartao selecionado pelo teclado,
            # igual ao foco da grade do Atalhos do MacBook.
            im = _img_cartao(w, h, cor, atalho.get("icone", "raio"),
                             atalho["nome"], rodape,
                             sel=indice == estado["sel"], hover=hover)
            c._foto = ImageTk.PhotoImage(im)
            c.create_image(0, 0, image=c._foto, anchor="nw")
        c.bind("<Configure>", lambda e: desenhar())
        c.bind("<Enter>", lambda e: desenhar(True))
        c.bind("<Leave>", lambda e: desenhar())

        def clicar(e):
            estado["sel"] = indice
            _marcar_cartoes()
            w = c.winfo_width()
            if e.x >= w - 78 and e.y <= 96:
                abrir_editor(atalho)
            else:
                rodar(atalho)
        c.bind("<Button-1>", clicar)

        def menu_cartao(e, atalho=atalho):
            estado["sel"] = indice
            _marcar_cartoes()
            try:
                from macbook import menu_contexto
            except Exception:
                return
            def _duplicar(atalho=atalho):
                copia = duplicar(atalho["id"])
                if copia:
                    render_conteudo()
                    aviso(f"“{copia['nome']}” criado logo depois "
                          f"do original, sem a tecla de teclado.")

            def _compartilhar(atalho=atalho):
                caminho = exportar(atalho["id"])
                if caminho:
                    aviso(f"“{atalho['nome']}” salvo em Downloads/"
                          f"{os.path.basename(caminho)} — manda esse "
                          f"arquivo pra quem quiser importar.")
            itens = [("Executar", lambda: rodar(atalho)),
                     ("Editar", lambda: abrir_editor(atalho)), None,
                     ("Duplicar", _duplicar),
                     ("Compartilhar…", _compartilhar)]
            if int(atalho.get("execucoes") or 0) > 0:
                itens.append(("Remover dos Recentes", lambda: (
                    limpar_historico(atalho["id"]),
                    render_conteudo(),
                    aviso(f"“{atalho['nome']}” saiu dos "
                          f"Recentes."))))
            itens.append(None)
            for p in pastas_atalhos():
                if p["nome"] != atalho.get("pasta"):
                    itens.append((
                        "Mover para " + p["nome"],
                        lambda n=p["nome"]: (
                            mover_para_pasta(atalho["id"], n),
                            render_conteudo(),
                            aviso(f"“{atalho['nome']}” foi pra "
                                  f"pasta {n}."))))
            if atalho.get("pasta"):
                itens.append(("Tirar da pasta", lambda: (
                    mover_para_pasta(atalho["id"], ""),
                    render_conteudo())))
            itens.append(("Nova pasta…", lambda: nova_pasta(
                mover_id=atalho["id"])))
            m = menu_contexto(r, itens)
            try:
                m.tk_popup(e.x_root, e.y_root)
            finally:
                m.grab_release()
        c.bind("<Button-3>", menu_cartao)
        cartoes_meus.append((c, atalho, desenhar))
        return c

    def _marcar_cartoes():
        for c, _atalho, desenhar in list(cartoes_meus):
            if c.winfo_exists():
                desenhar()

    def nova_pasta(mover_id=None):
        # Folha Nova Pasta igual a do MacBook: nome, cor nos
        # circulos e Criar; nome repetido nao entra. Criada de um
        # cartao, o atalho ja entra nela; criada da linha de
        # pastas, ela ja abre selecionada.
        # folha DENTRO da janela, igual a folha de acoes: janela
        # separada abria invisivel atras da principal no X sem
        # gerenciador (conferido na foto de teste)
        antiga = widgets.pop("folha_pasta", None)
        if antiga is not None and antiga.winfo_exists():
            antiga.destroy()
        sombra_f = tk.Frame(r, bg="#c7c7d1")
        sombra_f.place(relx=.5, rely=.46, anchor="center",
                       width=420, height=364, x=0, y=7)
        d = tk.Frame(r, bg="#f5f5f7", highlightbackground="#d9d9e0",
                     highlightthickness=1)
        d.place(relx=.5, rely=.46, anchor="center",
                width=420, height=364)
        widgets["folha_pasta"] = d

        def fechar_folha():
            sombra_f.destroy(); d.destroy()
            widgets.pop("folha_pasta", None)
        d.fechar = fechar_folha
        fechar_x(d, fechar_folha)
        escolha = {"cor": CORES[5]}
        tk.Label(d, text="Nova Pasta", bg="#f5f5f7", fg=TXT,
                 font=("Noto Sans", 24, "bold")).pack(
                     anchor="w", padx=28, pady=(26, 2))
        tk.Label(d, text="Dê um nome e escolha a cor da pasta.",
                 bg="#f5f5f7", fg=SUB,
                 font=("Noto Sans", 14)).pack(anchor="w", padx=28)
        campo = tk.Entry(d, font=("Noto Sans", 15), relief="flat",
                         bg="#e8e8ee", fg=SUB, insertbackground=TXT,
                         highlightthickness=0, bd=0)
        campo_texto(campo)
        campo.pack(fill="x", padx=28, pady=(14, 4), ipady=10, ipadx=12)
        campo.insert(0, "Nome da pasta")
        campo.bind("<FocusIn>", lambda e: campo.get() == "Nome da pasta"
                   and (campo.delete(0, "end"),
                        campo.config(fg=TXT)))
        aviso_folha = tk.Label(d, text="", bg="#f5f5f7", fg="#ff3b30",
                               font=("Noto Sans", 13))
        aviso_folha.pack(anchor="w", padx=28)
        amostras = tk.Canvas(d, height=50, bg="#f5f5f7",
                             highlightthickness=0, bd=0,
                             cursor="hand2")
        amostras.pack(fill="x", padx=28, pady=(4, 6))

        def desenhar_amostras(e=None):
            w = amostras.winfo_width()
            if w < 200:
                return
            amostras.delete("all")
            passo = w / len(CORES)
            for i, cor in enumerate(CORES):
                cx = passo * i + passo / 2
                if cor == escolha["cor"]:
                    amostras.create_oval(cx - 18, 6, cx + 18, 42,
                                         outline="#aeaeb2", width=2)
                amostras.create_oval(cx - 14, 10, cx + 14, 38,
                                     fill=cor, outline="")
        amostras.bind("<Configure>", desenhar_amostras)
        amostras.bind("<Button-1>", lambda e: (
            escolha.update(cor=CORES[max(0, min(
                len(CORES) - 1,
                int(e.x / (amostras.winfo_width() / len(CORES)))))]),
            desenhar_amostras()))

        def criar_p(_e=None):
            nome = campo.get().strip()
            if nome == "Nome da pasta":
                nome = ""
            if not nome:
                aviso_folha.config(text="Escreva um nome pra pasta.")
                return "break"
            pasta = criar_pasta(nome, escolha["cor"])
            if pasta is None:
                aviso_folha.config(
                    text="Já existe uma pasta com esse nome.")
                return "break"
            fechar_folha()
            if mover_id:
                mover_para_pasta(mover_id, pasta["nome"])
            estado.update(filtro="pasta:" + pasta["nome"], sel=0)
            render_conteudo()
            aviso(f"Pasta “{pasta['nome']}” criada.")
            return "break"

        botoes = tk.Frame(d, bg="#f5f5f7")
        botoes.pack(pady=(8, 22))
        pilula(botoes, "Cancelar", "#e9e9ee", fechar_folha, fg=TXT,
               largura=150).pack(side="left", padx=6)
        pilula(botoes, "Criar", AZUL, criar_p,
               largura=150).pack(side="left", padx=6)
        campo.bind("<Return>", criar_p)
        campo.bind("<Escape>", lambda e: fechar_folha())
        d.lift(); d.after(60, lambda: focar_campo(campo))

    def folha_importar():
        # Importar igual ao MacBook: lista os arquivos .atalho de
        # verdade que estao em Downloads/Documentos (os que o
        # Compartilhar salva), com nome, cor, icone e quantas
        # acoes cada um tem; tocar importa na hora. Procurar
        # arquivo abre o seletor pra um .atalho de outro lugar.
        antiga = widgets.pop("folha_importar", None)
        if antiga is not None and antiga.winfo_exists():
            antiga.destroy()
        arquivos = arquivos_importaveis()[:5]
        altura = 252 + (len(arquivos) * 76 if arquivos else 96)
        sombra_f = tk.Frame(r, bg="#c7c7d1")
        sombra_f.place(relx=.5, rely=.5, anchor="center",
                       width=580, height=altura, x=0, y=7)
        d = tk.Frame(r, bg="#f5f5f7", highlightbackground="#d9d9e0",
                     highlightthickness=1)
        d.place(relx=.5, rely=.5, anchor="center",
                width=580, height=altura)
        widgets["folha_importar"] = d

        def fechar_folha():
            sombra_f.destroy(); d.destroy()
            widgets.pop("folha_importar", None)
        d.fechar = fechar_folha
        fechar_x(d, fechar_folha)
        tk.Label(d, text="Importar Atalho", bg="#f5f5f7", fg=TXT,
                 font=("Noto Sans", 24, "bold")).pack(
                     anchor="w", padx=28, pady=(26, 2))
        tk.Label(d, text="Arquivos .atalho em Downloads e Documentos. "
                          "Compartilhar um atalho salva ele em Downloads.",
                 bg="#f5f5f7", fg=SUB, font=("Noto Sans", 13),
                 wraplength=520, justify="left").pack(
                     anchor="w", padx=28)
        aviso_folha = tk.Label(d, text="", bg="#f5f5f7", fg="#ff3b30",
                               font=("Noto Sans", 13))
        aviso_folha.pack(anchor="w", padx=28, pady=(4, 0))

        def fazer_importar(caminho):
            novo = importar(caminho)
            if novo is None:
                aviso_folha.config(
                    text="Esse arquivo não é um atalho válido.")
                return
            fechar_folha()
            estado.update(aba="meus", filtro="todos", busca="", sel=0)
            render()
            n = len(novo.get("acoes", []))
            aviso(f"“{novo['nome']}” importado com "
                  f"{n} {'ação' if n == 1 else 'ações'}.")

        if not arquivos:
            tk.Label(d, text="Nenhum arquivo .atalho por aqui ainda.\n"
                              "Botão direito num cartão, Compartilhar, "
                              "e ele aparece nesta lista.",
                     bg="#f5f5f7", fg=SUB, font=("Noto Sans", 14),
                     justify="center").pack(pady=(18, 6))
        for caminho, pasta, info in arquivos:
            linha = tk.Canvas(d, height=64, bg="#ffffff",
                              highlightthickness=0, bd=0,
                              cursor="hand2")
            linha.pack(fill="x", padx=28, pady=6)
            n = len(info["acoes"])
            sub = (f"{n} {'ação' if n == 1 else 'ações'} · "
                   f"{'Documentos' if pasta in ('Documents', 'Documentos') else pasta}"
                   f" · {os.path.basename(caminho)}")
            if len(sub) > 38:
                sub = sub[:37].rstrip() + "…"

            def desenhar_linha(e=None, linha=linha, info=info, sub=sub,
                               hover=False):
                linha.delete("all")
                w = max(linha.winfo_width(), 420)
                _rr(linha, 1, 1, w - 1, 63, 16,
                    fill="#eef5ff" if hover else "#ffffff",
                    outline="#dfe3ea")
                _rr(linha, 12, 10, 56, 54, 13, fill=info["cor"],
                    outline=info["cor"])
                desenhar_icone(linha, 34, 32, 12, info["icone"],
                               "white", fundo=info["cor"])
                linha.create_text(70, 22, anchor="w", text=info["nome"],
                                  fill=TXT,
                                  font=("Noto Sans", 15, "bold"))
                linha.create_text(70, 44, anchor="w", text=sub,
                                  fill=SUB, font=("Noto Sans", 12))
                _rr(linha, w - 118, 16, w - 16, 48, 16, fill=AZUL,
                    outline=AZUL)
                linha.create_text(w - 67, 32, anchor="c",
                                  text="Importar", fill="white",
                                  font=("Noto Sans", 13, "bold"))
            linha.bind("<Configure>", desenhar_linha)
            linha.bind("<Enter>", lambda e, dl=desenhar_linha:
                       dl(hover=True))
            linha.bind("<Leave>", lambda e, dl=desenhar_linha: dl())
            linha.bind("<Button-1>", lambda e, c=caminho:
                       fazer_importar(c))
        botoes = tk.Frame(d, bg="#f5f5f7")
        botoes.pack(pady=(10, 20))

        def procurar():
            from macbook import (abrir_arquivo, salvar_arquivo)
            caminho = abrir_arquivo(
                parent=r, title="Importar Atalho",
                filetypes=[("Atalho do Computador Retrô", "*.atalho"),
                           ("Todos os arquivos", "*.*")])
            if caminho:
                fazer_importar(caminho)
        pilula(botoes, "Cancelar", "#e9e9ee", fechar_folha, fg=TXT,
               largura=150).pack(side="left", padx=6)
        pilula(botoes, "Procurar arquivo…", AZUL, procurar,
               largura=210).pack(side="left", padx=6)
        d.lift()

    def excluir_pasta(nome):
        try:
            from macbook import dialogo
            escolha = dialogo(
                r, f"Excluir a pasta “{nome}”?",
                "Os atalhos dela voltam pra Todos os atalhos.",
                botoes=("Cancelar", "Excluir"))
        except Exception:
            escolha = "Cancelar"  # dialogo falhou: nao exclui
        if escolha != "Excluir":
            return
        apagar_pasta(nome)
        if estado.get("filtro") == "pasta:" + nome:
            estado.update(filtro="todos", sel=0)
        render_conteudo()
        aviso(f"Pasta “{nome}” excluída.")

    def conteudo_meus(interno):
        cartoes_meus.clear()
        termo = _sem_acento(estado["busca"])
        todos = atalhos()
        filtro = estado.get("filtro", "todos")
        meus = [a for a in filtrar_atalhos(todos, filtro)
                if termo in _sem_acento(a["nome"])]
        if meus:
            estado["sel"] = max(0, min(estado["sel"], len(meus) - 1))
        # pilulas de filtro/pasta desenhadas em imagem 4x, com o
        # contador real de cada uma; a escolhida fica escura,
        # igual a pasta selecionada no Atalhos do MacBook.
        linha_f = tk.Frame(interno, bg=BRANCO)
        linha_f.pack(fill="x", padx=28, pady=(0, 14))
        for chave_f, rotulo_f in FILTROS_ATALHOS:
            n_f = len(filtrar_atalhos(todos, chave_f))
            texto_f = f"{rotulo_f}  ·  {n_f}"
            larg_f = int(len(texto_f) * 8.4) + 40
            sel_f = chave_f == filtro
            chip = tk.Canvas(linha_f, width=larg_f, height=42,
                             bg=BRANCO, highlightthickness=0, bd=0,
                             cursor="hand2")
            chip.pack(side="left", padx=(0, 10))
            from PIL import Image as _ImF, ImageDraw as _IdF, \
                ImageTk as _ItF
            _chave_img = ("filtro-atalhos", texto_f, sel_f)
            _im_f = _CACHE_IMG.get(_chave_img)
            if _im_f is None:
                _E = 4
                _im_f = _ImF.new("RGBA", (larg_f * _E, 42 * _E),
                                 (255, 255, 255, 255))
                if sel_f:
                    _sombra(_im_f, (2, 2, larg_f - 2, 39), 19,
                            alfa=64, dy=2, blur=5)
                    _gradiente(_im_f, (2, 2, larg_f - 2, 39), 19,
                               (58, 58, 62), (29, 29, 31))
                    _cor_t = (255, 255, 255, 255)
                else:
                    _gradiente(_im_f, (2, 2, larg_f - 2, 39), 19,
                               (246, 246, 248), (238, 238, 242))
                    _cor_t = (99, 99, 104, 255)
                _d_f = _IdF.Draw(_im_f)
                if not sel_f:
                    _d_f.rounded_rectangle(
                        [2.75 * _E, 2.75 * _E, (larg_f - 2.75) * _E,
                         38.25 * _E], radius=18 * _E,
                        outline=(0, 0, 0, 16), width=round(1.1 * _E))
                _fnt_f = _fonte("semibold" if sel_f else "regular", 13.5)
                _bb = _d_f.textbbox((0, 0), texto_f, font=_fnt_f)
                _texto_img(_d_f, larg_f / 2,
                           21 - (_bb[3] - _bb[1]) / _E / 2 - 1,
                           texto_f, _fnt_f, _cor_t, ancora="c")
                _im_f = _im_f.resize((larg_f, 42), _ImF.LANCZOS)
                _CACHE_IMG[_chave_img] = _im_f
            chip._foto = _ItF.PhotoImage(_im_f)
            chip.create_image(0, 0, image=chip._foto, anchor="nw")
            chip.bind("<Button-1>", lambda e, c=chave_f: (
                estado.update(filtro=c, sel=0), render_conteudo()))
        # linha de pastas personalizadas: pilula com a cor da
        # pasta e o contador real; botao direito exclui a pasta.
        linha_p = tk.Frame(interno, bg=BRANCO)
        linha_p.pack(fill="x", padx=28, pady=(0, 14))
        tk.Label(linha_p, text="PASTAS", bg=BRANCO, fg=SUB,
                 font=("Noto Sans", 11, "bold")).pack(
                     side="left", padx=(2, 12))
        for p in pastas_atalhos():
            chave_p = "pasta:" + p["nome"]
            n_p = len(filtrar_atalhos(todos, chave_p))
            texto_p = f"{p['nome']}  ·  {n_p}"
            larg_p = int(len(texto_p) * 8.4) + 62
            sel_p = chave_p == filtro
            chip = tk.Canvas(linha_p, width=larg_p, height=38,
                             bg=BRANCO, highlightthickness=0, bd=0,
                             cursor="hand2")
            chip.pack(side="left", padx=(0, 10))
            from PIL import Image as _ImP, ImageDraw as _IdP, \
                ImageTk as _ItP
            _chave_p = ("pasta-atalhos", texto_p, p["cor"], sel_p)
            _im_p = _CACHE_IMG.get(_chave_p)
            if _im_p is None:
                _E = 4
                _im_p = _ImP.new("RGBA", (larg_p * _E, 38 * _E),
                                 (255, 255, 255, 255))
                if sel_p:
                    _sombra(_im_p, (2, 2, larg_p - 2, 35), 17,
                            alfa=64, dy=2, blur=5)
                    _gradiente(_im_p, (2, 2, larg_p - 2, 35), 17,
                               _mist(p["cor"], "#ffffff", .10),
                               _mist(p["cor"], "#000000", .06))
                    _cor_tp = (255, 255, 255, 255)
                else:
                    _gradiente(_im_p, (2, 2, larg_p - 2, 35), 17,
                               (246, 246, 248), (238, 238, 242))
                    _cor_tp = (99, 99, 104, 255)
                _d_p = _IdP.Draw(_im_p, "RGBA")
                if not sel_p:
                    _d_p.rounded_rectangle(
                        [2.75 * _E, 2.75 * _E, (larg_p - 2.75) * _E,
                         34.25 * _E], radius=16 * _E,
                        outline=(0, 0, 0, 16), width=round(1.1 * _E))
                # pasta desenhada na cor dela
                _cor_pasta = (255, 255, 255, 255) if sel_p \
                    else _rgb(p["cor"]) + (255,)
                _d_p.rounded_rectangle(
                    [16 * _E, 12 * _E, 36 * _E, 27 * _E],
                    radius=3 * _E, fill=_cor_pasta)
                _d_p.rounded_rectangle(
                    [16 * _E, 9 * _E, 26 * _E, 14 * _E],
                    radius=2 * _E, fill=_cor_pasta)
                _fnt_p = _fonte("semibold" if sel_p else "regular",
                                13.5)
                _bb_p = _d_p.textbbox((0, 0), texto_p, font=_fnt_p)
                _texto_img(_d_p, 44 + (larg_p - 44) / 2,
                           19 - (_bb_p[3] - _bb_p[1]) / _E / 2 - 1,
                           texto_p, _fnt_p, _cor_tp, ancora="c")
                _im_p = _im_p.resize((larg_p, 38), _ImP.LANCZOS)
                _CACHE_IMG[_chave_p] = _im_p
            chip._foto = _ItP.PhotoImage(_im_p)
            chip.create_image(0, 0, image=chip._foto, anchor="nw")
            chip.bind("<Button-1>", lambda e, c=chave_p: (
                estado.update(filtro=c, sel=0), render_conteudo()))
            chip.bind("<Button-3>",
                      lambda e, n=p["nome"]: excluir_pasta(n))
        nova = tk.Canvas(linha_p, width=132, height=38, bg=BRANCO,
                         highlightthickness=0, bd=0, cursor="hand2")
        nova.pack(side="left")
        from PIL import Image as _ImN, ImageDraw as _IdN, \
            ImageTk as _ItN
        _im_n = _CACHE_IMG.get("nova-pasta-atalhos")
        if _im_n is None:
            _E = 4
            _im_n = _ImN.new("RGBA", (132 * _E, 38 * _E),
                             (255, 255, 255, 255))
            _d_n = _IdN.Draw(_im_n, "RGBA")
            _d_n.rounded_rectangle(
                [2.75 * _E, 2.75 * _E, 129.25 * _E, 34.25 * _E],
                radius=16 * _E, outline=_rgb(AZUL) + (140,),
                width=round(1.3 * _E))
            _d_n.ellipse([14 * _E, 10 * _E, 32 * _E, 28 * _E],
                         fill=_rgb(AZUL) + (255,))
            for _pts in (((18.5, 19), (27.5, 19)),
                         ((23, 14.5), (23, 23.5))):
                _d_n.line([(x * _E, y * _E) for x, y in _pts],
                          fill=(255, 255, 255, 255),
                          width=round(2.2 * _E))
            _fnt_n = _fonte("semibold", 13.5)
            _bb_n = _d_n.textbbox((0, 0), "Nova pasta", font=_fnt_n)
            _texto_img(_d_n, 40 + (132 - 40) / 2,
                       19 - (_bb_n[3] - _bb_n[1]) / _E / 2 - 1,
                       "Nova pasta", _fnt_n, _rgb(AZUL) + (255,),
                       ancora="c")
            _im_n = _im_n.resize((132, 38), _ImN.LANCZOS)
            _CACHE_IMG["nova-pasta-atalhos"] = _im_n
        nova._foto = _ItN.PhotoImage(_im_n)
        nova.create_image(0, 0, image=nova._foto, anchor="nw")
        nova.bind("<Button-1>", lambda e: nova_pasta())
        cab = tk.Frame(interno, bg=BRANCO)
        cab.pack(fill="x", padx=28, pady=(2, 10))
        _cab = tk.Canvas(cab, height=26, bg=BRANCO,
                         highlightthickness=0, bd=0)
        _cab.pack(fill="x")
        def _desenhar_cab(e=None, _cab=_cab, _n=len(meus)):
            _cab.delete("all")
            _w = max(_cab.winfo_width(), 320)
            from PIL import Image as _Im, ImageDraw as _Id, ImageTk as _It
            _chave = ("todos-atalhos", _w, _n, filtro)
            _im = _CACHE_IMG.get(_chave)
            if _im is None:
                _im = _Im.new("RGBA", (_w * 4, 26 * 4),
                              (255, 255, 255, 255))
                _d = _Id.Draw(_im)
                _tit_f = {"todos": "Todos os atalhos",
                          "recentes": "Usados recentemente",
                          "biblioteca": "Na Biblioteca de Aplicativos",
                          "tecla": "Com tecla de teclado",
                          "agente": "Criados pelo Muse",
                          "galeria": "Da Galeria"}.get(
                              filtro, filtro[6:] if filtro.startswith(
                                  "pasta:") else "Todos os atalhos")
                _texto_img(_d, 0, 3, _tit_f,
                           _fonte("semibold", 14), (99, 99, 104, 255))
                _cont = "1 atalho" if _n == 1 else f"{_n} atalhos"
                _texto_img(_d, _w, 4, _cont, _fonte("regular", 13),
                           (142, 142, 147, 255), ancora="e")
                _im = _im.resize((_w, 26), _Im.LANCZOS)
                _CACHE_IMG[_chave] = _im
            _cab._foto = _It.PhotoImage(_im)
            _cab.create_image(0, 0, image=_cab._foto, anchor="nw")
        _cab.bind("<Configure>", _desenhar_cab)
        if not meus:
            vazio = tk.Frame(interno, bg=BRANCO)
            vazio.pack(fill="x", padx=28, pady=10)
            _vc = tk.Canvas(vazio, height=252, bg=BRANCO,
                            highlightthickness=0, bd=0)
            _vc.pack(fill="x")
            _titulo = ("Nada com esse nome" if termo else
                       "Nada executado ainda" if filtro == "recentes"
                       else "Nenhum atalho ainda" if filtro == "todos"
                       else "Pasta vazia ainda"
                       if filtro.startswith("pasta:")
                       else "Nada neste filtro ainda")
            def _desenhar_vazio(e=None, _vc=_vc, _titulo=_titulo):
                _vc.delete("all")
                _w = max(_vc.winfo_width(), 420)
                from PIL import Image as _Im, ImageDraw as _Id, \
                    ImageTk as _It
                _chave = ("vazio-atalhos", _w, _titulo)
                _im = _CACHE_IMG.get(_chave)
                if _im is None:
                    _E = 4
                    _im = _Im.new("RGBA", (_w * _E, 252 * _E),
                                  (255, 255, 255, 255))
                    _sombra(_im, (8, 6, _w - 8, 244), 28, alfa=34,
                            dy=3, blur=8)
                    _gradiente(_im, (8, 6, _w - 8, 244), 28,
                               (250, 250, 252), (242, 242, 247))
                    _d = _Id.Draw(_im)
                    _d.rounded_rectangle(
                        [8.75 * _E, 6.75 * _E, (_w - 8.75) * _E,
                         243.25 * _E], radius=27 * _E,
                        outline=(0, 0, 0, 18), width=round(1.1 * _E))
                    # grade 2x2 de cartoes coloridos desenhada
                    _cx = _w / 2
                    for _i, _cor in enumerate(
                            ("#ff9500", "#007aff", "#34c759", "#af52de")):
                        _x = _cx - 52 + (_i % 2) * 56
                        _y = 34 + (_i // 2) * 46
                        _d.rounded_rectangle(
                            [_x * _E, _y * _E, (_x + 48) * _E,
                             (_y + 38) * _E], radius=11 * _E,
                            fill=_rgb(_cor) + (255,))
                        _d.ellipse([(_x + 9) * _E, (_y + 9) * _E,
                                    (_x + 19) * _E, (_y + 19) * _E],
                                   fill=(255, 255, 255, 235))
                        _d.rounded_rectangle(
                            [(_x + 9) * _E, (_y + 26) * _E,
                             (_x + 34) * _E, (_y + 30) * _E],
                            radius=2 * _E, fill=(255, 255, 255, 215))
                    _d = _Id.Draw(_im)
                    _texto_img(_d, _cx, 140, _titulo,
                               _fonte("semibold", 20),
                               (29, 29, 31, 255), ancora="c")
                    _linhas_vazio = (
                        ("Quando você executar um atalho, ele aparece",
                         "aqui, do mais recente pro mais antigo.")
                        if filtro == "recentes" and not termo else
                        ("Toque no + pra criar o seu, pegue um pronto",
                         "na Galeria, ou peça pro Muse no Spotlight."))
                    for _j, _linha in enumerate(_linhas_vazio):
                        _texto_img(_d, _cx, 174 + _j * 23, _linha,
                                   _fonte("regular", 14),
                                   (110, 110, 115, 255), ancora="c")
                    _im = _im.resize((_w, 252), _Im.LANCZOS)
                    _CACHE_IMG[_chave] = _im
                _vc._foto = _It.PhotoImage(_im)
                _vc.create_image(0, 0, image=_vc._foto, anchor="nw")
            _vc.bind("<Configure>", _desenhar_vazio)
            pilula(vazio, "Ver a Galeria", AZUL,
                   lambda: trocar_aba("galeria")).pack(pady=(14, 6))
            return
        grade = tk.Frame(interno, bg=BRANCO)
        grade.pack(fill="both", expand=True, padx=20)
        for col in range(3):
            grade.columnconfigure(col, weight=1, uniform="atalhos")
        for i, atalho in enumerate(meus):
            cartao_atalho(grade, atalho, i).grid(
                row=i // 3, column=i % 3, sticky="ew", padx=7, pady=7)

    # ---------- Galeria ----------
    def conteudo_galeria(interno):
        termo = _sem_acento(estado["busca"])
        itens = [g for g in GALERIA
                 if termo in _sem_acento(g["nome"] + g["descricao"])]
        tk.Label(interno, text="Sugestões pra você", bg=BRANCO, fg=SUB,
                 font=("Noto Sans", 13, "bold")).pack(
                     anchor="w", padx=28, pady=(2, 10))
        if not itens:
            tk.Label(interno, text="Nenhuma sugestão com esse nome.",
                     bg=BRANCO, fg=SUB, font=("Noto Sans", 15)).pack(
                         pady=50)
            return
        destaque = itens[0]
        c = tk.Canvas(interno, height=196, bg=BRANCO,
                      highlightthickness=0, bd=0, cursor="hand2")
        c.pack(fill="x", padx=26, pady=(0, 16))

        def desenhar_destaque(e=None):
            c.delete("all")
            w = max(c.winfo_width(), 400)
            cor = destaque["cor"]
            from PIL import Image, ImageDraw, ImageTk
            chave = ("destaque-galeria", w, destaque["nome"])
            im = _CACHE_IMG.get(chave)
            if im is None:
                E = 4
                im = Image.new("RGBA", (w * E, 196 * E),
                               (255, 255, 255, 255))
                _sombra(im, (3, 2, w - 3, 190), 28, alfa=70, dy=3,
                        blur=7)
                _gradiente(im, (3, 2, w - 3, 190), 28,
                           _mist(cor, "#ffffff", .16),
                           _mist(cor, "#000000", .07))
                d = ImageDraw.Draw(im, "RGBA")
                # fundinho branco translucido atras do glifo
                d.rounded_rectangle(
                    [26 * E, 24 * E, 92 * E, 90 * E], radius=20 * E,
                    fill=_mist(cor, "#ffffff", .38) + (255,))
                _glifo_img(im, destaque["icone"], 59, 57, 24,
                           (255, 255, 255))
                d = ImageDraw.Draw(im, "RGBA")
                _texto_img(d, 28, 104, destaque["nome"],
                           _fonte("bold", 26), (255, 255, 255, 255))
                _texto_img(d, 28, 144, destaque["descricao"],
                           _fonte("regular", 15),
                           (255, 255, 255, 235))
                d.rounded_rectangle(
                    [(w - 196) * E, 130 * E, (w - 28) * E, 174 * E],
                    radius=22 * E, fill=(255, 255, 255, 255))
                _texto_img(d, w - 112, 143, "Adicionar",
                           _fonte("bold", 15), _rgb(cor) + (255,),
                           ancora="c")
                im = im.resize((w, 196), Image.LANCZOS)
                _CACHE_IMG[chave] = im
            c._foto = ImageTk.PhotoImage(im)
            c.create_image(0, 0, image=c._foto, anchor="nw")
        c.bind("<Configure>", desenhar_destaque)
        c.bind("<Button-1>", lambda e: adicionar_galeria(destaque))
        grade = tk.Frame(interno, bg=BRANCO)
        grade.pack(fill="both", expand=True, padx=20)
        for col in range(2):
            grade.columnconfigure(col, weight=1, uniform="galeria")
        for i, item in enumerate(itens[1:]):
            cartao = tk.Canvas(grade, height=118, bg=BRANCO,
                               highlightthickness=0, bd=0, cursor="hand2")
            cartao.grid(row=i // 2, column=i % 2, sticky="ew",
                        padx=7, pady=7)

            def desenhar(e=None, c=cartao, item=item, hover=False):
                c.delete("all")
                w = max(c.winfo_width(), 300)
                _rr(c, 2, 2, w - 2, 116, 24,
                    fill="#eef5ff" if hover else FUNDO,
                    outline="#dfe3ea")
                _rr(c, 18, 24, 88, 94, 20, fill=item["cor"],
                    outline=item["cor"])
                desenhar_icone(c, 53, 59, 20, item["icone"], "white",
                               fundo=item["cor"])
                # uma linha com reticencias: a descricao que
                # quebrava em 2 linhas era cortada no pe do cartao
                from tkinter import font as _tkfont

                def _corta(texto, tam, peso="normal"):
                    f = _tkfont.Font(family="Noto Sans", size=tam,
                                     weight=peso)
                    limite = w - 266
                    if f.measure(texto) <= limite:
                        return texto
                    while texto and f.measure(texto + "…") > limite:
                        texto = texto[:-1]
                    return texto.rstrip() + "…"
                c.create_text(106, 34, anchor="nw",
                              text=_corta(item["nome"], 17, "bold"),
                              fill=TXT,
                              font=("Noto Sans", 17, "bold"))
                c.create_text(106, 66, anchor="nw",
                              text=_corta(item["descricao"], 13),
                              fill=SUB, font=("Noto Sans", 13))
                _rr(c, w - 142, 38, w - 18, 80, 21, fill=AZUL,
                    outline=AZUL)
                c.create_text(w - 80, 59, text="Adicionar", fill="white",
                              font=("Noto Sans", 13, "bold"))
            cartao.bind("<Configure>", desenhar)
            cartao.bind("<Enter>", lambda e, d=desenhar: d(hover=True))
            cartao.bind("<Leave>", lambda e, d=desenhar: d())
            cartao.bind("<Button-1>",
                        lambda e, item=item: adicionar_galeria(item))

    def adicionar_galeria(item):
        atalho = criar(item["nome"], item["cor"],
                       [dict(a) for a in item["acoes"]],
                       icone=item["icone"], origem="galeria")
        estado["aba"] = "meus"; estado["busca"] = ""
        render()
        aviso(f"“{atalho['nome']}” entrou em Meus Atalhos.")

    # ---------- Automação ----------
    def conteudo_automacao(interno):
        tk.Label(interno, bg=BRANCO, fg=SUB, font=("Noto Sans", 14),
                 wraplength=1000, justify="left",
                 text="Automação roda um atalho todo dia no horário, "
                      "igual ao iPhone. Vale com o app Atalhos aberto; "
                      "pela linha de comando: atalhos_usuario.py "
                      "automacoes verificar.").pack(
                          anchor="w", padx=28, pady=(2, 14))
        autos = automacoes()
        if not autos and not estado["auto_form"]:
            tk.Label(interno, text="Nenhuma automação ainda. Toque no + "
                     "pra criar a primeira.", bg=BRANCO, fg=SUB,
                     font=("Noto Sans", 15)).pack(pady=36)
        for auto in autos:
            atalho = por_id(auto["atalho_id"])
            if not atalho:
                continue
            c = tk.Canvas(interno, height=104, bg=BRANCO,
                          highlightthickness=0, bd=0, cursor="hand2")
            c.pack(fill="x", padx=26, pady=6)

            def desenhar(e=None, c=c, auto=auto, atalho=atalho):
                c.delete("all")
                w = max(c.winfo_width(), 400)
                _rr(c, 2, 2, w - 2, 102, 24, fill=FUNDO, outline=FUNDO)
                c.create_oval(20, 22, 80, 82, fill=AZUL, outline="")
                desenhar_icone(c, 50, 52, 17, "relogio", "white")
                c.create_text(100, 30, anchor="nw",
                              text=f"Às {auto['hora']}", fill=TXT,
                              font=("Noto Sans", 19, "bold"))
                c.create_text(100, 62, anchor="nw",
                              text=f"Executar “{atalho['nome']}”",
                              fill=SUB, font=("Noto Sans", 14))
                # switch estilo iOS, com respiro do Rodar e do X
                ligado = auto.get("ativo", True)
                sx = w - 238
                _rr(c, sx, 34, sx + 66, 70, 18,
                    fill="#34c759" if ligado else "#d1d1d6",
                    outline="#34c759" if ligado else "#d1d1d6")
                kx = sx + 48 if ligado else sx + 18
                c.create_oval(kx - 15, 37, kx + 15, 67, fill="white",
                              outline="")
                c.create_text(w - 122, 52, text="Rodar", fill=AZUL,
                              font=("Noto Sans", 14, "bold"))
                c.create_oval(w - 52, 36, w - 20, 68, fill="#e9e9ee",
                              outline="")
                c.create_line(w - 42, 46, w - 30, 58, fill="#ff3b30",
                              width=3)
                c.create_line(w - 30, 46, w - 42, 58, fill="#ff3b30",
                              width=3)
            c.bind("<Configure>", desenhar)

            def clicar(e, c=c, auto=auto, atalho=atalho):
                w = c.winfo_width()
                if e.x >= w - 64:
                    apagar_automacao(auto["id"]); render_conteudo()
                    aviso("Automação apagada.")
                elif e.x >= w - 162:
                    rodar(atalho)
                elif e.x >= w - 250:
                    alternar_automacao(auto["id"]); render_conteudo()
            c.bind("<Button-1>", clicar)
        if estado["auto_form"]:
            form = tk.Frame(interno, bg=FUNDO,
                            highlightbackground="#e3e3e8",
                            highlightthickness=1)
            form.pack(fill="x", padx=26, pady=14)
            tk.Label(form, text="Nova automação", bg=FUNDO, fg=TXT,
                     font=("Noto Sans", 18, "bold")).pack(
                         anchor="w", padx=22, pady=(18, 8))
            linha = tk.Frame(form, bg=FUNDO)
            linha.pack(fill="x", padx=22)
            tk.Label(linha, text="Horário (HH:MM)", bg=FUNDO, fg=SUB,
                     font=("Noto Sans", 13, "bold")).pack(side="left")
            hora = tk.Entry(linha, font=("Noto Sans", 16), relief="flat",
                            bg=BRANCO, fg=TXT, width=9,
                            insertbackground=TXT)
            hora.insert(0, "07:00")
            campo_texto(hora)
            hora.pack(side="left", ipady=8, ipadx=10, padx=12)
            widgets["auto_hora"] = hora
            tk.Label(form, text="Executar qual atalho?", bg=FUNDO, fg=SUB,
                     font=("Noto Sans", 13, "bold")).pack(
                         anchor="w", padx=22, pady=(16, 6))
            escolha = tk.Frame(form, bg=FUNDO)
            escolha.pack(fill="x", padx=22)
            # pilulas quebram em fileiras: numa fileira so, os
            # atalhos alem da largura sumiam cortados a direita
            fileira = tk.Frame(escolha, bg=FUNDO)
            fileira.pack(fill="x")
            usado = 0
            for atalho in atalhos():
                escolhido = estado["auto_atalho"] == atalho["id"]
                larg = max(110, int(len(atalho["nome"]) * 12 * .72)
                           + 44)
                if usado and usado + larg + 8 > 1060:
                    fileira = tk.Frame(escolha, bg=FUNDO)
                    fileira.pack(fill="x")
                    usado = 0
                p = pilula(fileira, atalho["nome"],
                           AZUL if escolhido else "#e9e9ee",
                           lambda aid=atalho["id"]: (
                               estado.update(auto_atalho=aid),
                               render_conteudo()),
                           fg="white" if escolhido else TXT,
                           altura=40, fonte=12, fundo=FUNDO)
                p.pack(side="left", padx=4, pady=4)
                usado += larg + 8
            botoes = tk.Frame(form, bg=FUNDO)
            botoes.pack(fill="x", padx=22, pady=(16, 20))

            def salvar_auto():
                if not estado["auto_atalho"]:
                    aviso("Escolha um atalho pra automação."); return
                auto = criar_automacao(hora.get().strip(),
                                       estado["auto_atalho"])
                if not auto:
                    aviso("Horário inválido, use HH:MM (ex.: 07:30).")
                    return
                estado["auto_form"] = False
                render_conteudo()
                aviso(f"Automação criada: todo dia às {auto['hora']}.")
            pilula(botoes, "Salvar automação", AZUL, salvar_auto).pack(
                side="left")
            pilula(botoes, "Cancelar", "#e9e9ee",
                   lambda: (estado.update(auto_form=False),
                            render_conteudo()), fg=TXT).pack(
                                side="left", padx=10)

    # ---------- editor de blocos ----------
    def abrir_editor(atalho=None):
        if atalho:
            estado["edit"] = {
                "id": atalho["id"], "nome": atalho["nome"],
                "cor": atalho.get("cor", CORES[0]),
                "icone": atalho.get("icone", "raio"),
                "tecla": atalho.get("tecla", ""),
                "pasta": atalho.get("pasta", ""),
                "na_biblioteca": bool(atalho.get("na_biblioteca", True)),
                "acoes": [dict(a) for a in atalho.get("acoes", [])]}
        else:
            _f = estado.get("filtro", "")
            estado["edit"] = {"id": None, "nome": "", "cor": CORES[5],
                              "icone": "raio", "tecla": "",
                              "pasta": _f[6:] if _f.startswith(
                                  "pasta:") else "",
                              "na_biblioteca": True, "acoes": []}
        estado["expandido"] = None
        estado["sheet"] = False
        render()

    def sincronizar_editor():
        ed = estado["edit"]
        if not ed:
            return
        nome = widgets.get("ed_nome")
        if nome is not None and nome.winfo_exists():
            _n = nome.get().strip()
            ed["nome"] = "" if _n == "Nome do atalho" else _n
        tecla = widgets.get("ed_tecla")
        if tecla is not None and tecla.winfo_exists():
            ed["tecla"] = tecla.get().strip()

    def salvar_editor():
        sincronizar_editor()
        ed = estado["edit"]
        if not ed["nome"]:
            aviso("Dê um nome pro atalho antes de salvar.")
            return None
        if ed["id"]:
            atalho = atualizar(ed["id"], nome=ed["nome"], cor=ed["cor"],
                               icone=ed["icone"], tecla=ed["tecla"],
                               pasta=ed.get("pasta", ""),
                               na_biblioteca=ed["na_biblioteca"],
                               acoes=ed["acoes"])
        else:
            atalho = criar(ed["nome"], ed["cor"], ed["acoes"],
                           tecla=ed["tecla"], pasta=ed.get("pasta", ""),
                           na_biblioteca=ed["na_biblioteca"],
                           icone=ed["icone"])
            ed["id"] = atalho["id"]
        return atalho

    def bloco_acao(interno, i, acao):
        ed = estado["edit"]
        rotulo, dica, _cat, cor = TIPOS_ACAO[acao["tipo"]]
        # fio ligando os blocos, igual ao iPhone
        fio = tk.Canvas(interno, height=20, bg=BRANCO,
                        highlightthickness=0, bd=0)
        fio.pack(fill="x", padx=60)
        fio.bind("<Configure>", lambda e: fio.create_line(
            34, 0, 34, 20, fill="#d1d1d6", width=3))
        quadro = tk.Frame(interno, bg=BRANCO)
        quadro.pack(fill="x", padx=26)
        cab = tk.Canvas(quadro, height=78, bg=BRANCO,
                        highlightthickness=0, bd=0, cursor="hand2")
        cab.pack(fill="x")

        def desenhar(e=None):
            cab.delete("all")
            w = max(cab.winfo_width(), 420)
            _rr(cab, 1, 1, w - 1, 77, 18, fill="#fbfbfd",
                outline="#e3e3e8")
            _rr(cab, 16, 13, 68, 65, 14, fill=cor, outline=cor)
            desenhar_icone(cab, 42, 39, 15,
                           ICONE_ACAO
                           [acao["tipo"]], "white", fundo=cor)
            cab.create_text(84, 39, anchor="w", text=rotulo, fill=TXT,
                            font=("Noto Sans", 16, "bold"))
            px = 84 + int(len(rotulo) * 10.5) + 18
            param = acao.get("param", "") or dica
            pw = min(max(150, int(len(param) * 8.6) + 36), w - px - 92)
            if pw > 90:
                _rr(cab, px, 21, px + pw, 57, 18, fill="#e9e9ee",
                    outline="#e9e9ee")
                cab.create_text(px + 16, 39, anchor="w",
                                text=param[:44],
                                fill=TXT if acao.get("param") else SUB,
                                font=("Noto Sans", 13, "bold"))
            # alça de arrastar
            for k in range(3):
                yy = 30 + k * 9
                cab.create_line(w - 52, yy, w - 28, yy, fill="#c7c7cc",
                                width=3)
        cab.bind("<Configure>", desenhar)
        arrasto = {}

        def press(e):
            arrasto["y"] = e.y_root
            arrasto["alca"] = e.x > cab.winfo_width() - 72

        def soltar(e):
            if arrasto.get("alca"):
                delta = e.y_root - arrasto.get("y", e.y_root)
                passos = int(round(delta / 104))
                if passos:
                    j = max(0, min(len(ed["acoes"]) - 1, i + passos))
                    ed["acoes"].insert(j, ed["acoes"].pop(i))
                    estado["expandido"] = j
                    render_conteudo()
                    return
            estado["expandido"] = None if estado["expandido"] == i else i
            render_conteudo()
        cab.bind("<ButtonPress-1>", press)
        cab.bind("<ButtonRelease-1>", soltar)
        if estado["expandido"] == i:
            detalhe = tk.Frame(quadro, bg=BRANCO)
            detalhe.pack(fill="x", padx=20, pady=(2, 16))
            entrada = tk.Entry(detalhe, font=("Noto Sans", 15),
                               relief="flat", bg=FUNDO, fg=TXT,
                               insertbackground=TXT)
            entrada.insert(0, acao.get("param", ""))
            campo_texto(entrada)
            entrada.pack(fill="x", ipady=10, ipadx=14)
            entrada.after(60, lambda: focar_campo(entrada))
            entrada.bind("<KeyRelease>", lambda e: (
                acao.update(param=entrada.get().strip()), desenhar()))
            tk.Label(detalhe, text="Dica: " + dica, bg=BRANCO, fg=SUB,
                     font=("Noto Sans", 12)).pack(anchor="w", pady=(6, 10))
            linha = tk.Frame(detalhe, bg=BRANCO)
            linha.pack(fill="x")

            def mover(delta):
                j = i + delta
                if 0 <= j < len(ed["acoes"]):
                    ed["acoes"][i], ed["acoes"][j] = \
                        ed["acoes"][j], ed["acoes"][i]
                    estado["expandido"] = j
                    render_conteudo()
            pilula(linha, "Subir", "#e9e9ee", lambda: mover(-1), fg=TXT,
                   altura=40, fonte=12).pack(side="left", padx=(0, 8))
            pilula(linha, "Descer", "#e9e9ee", lambda: mover(1), fg=TXT,
                   altura=40, fonte=12).pack(side="left", padx=(0, 8))
            pilula(linha, "Apagar ação", "#ffe5e8",
                   lambda: (ed["acoes"].pop(i),
                            estado.update(expandido=None),
                            render_conteudo()),
                   fg="#ff3b30", altura=40, fonte=12).pack(side="right")

    def folha_acoes():
        sincronizar_editor()
        estado["sheet_busca"] = ""
        estado["sheet_limite"] = 90
        antiga = widgets.pop("sheet", None)
        if antiga:
            antiga.destroy()
        folha = tk.Frame(r, bg=BRANCO, highlightbackground="#d9d9e0",
                         highlightthickness=1)
        folha.place(relx=.985, rely=.095, anchor="ne", width=560,
                    relheight=.87)
        folha.lift(); widgets["sheet"] = folha
        topo = tk.Frame(folha, bg=BRANCO)
        topo.pack(fill="x", padx=20, pady=(16, 0))
        tk.Label(topo, text="Adicionar ação", bg=BRANCO, fg=TXT,
                 font=("Noto Sans", 19, "bold")).pack(side="left")
        fechar = tk.Label(topo, text="Fechar", bg=BRANCO, fg=AZUL,
                          font=("Noto Sans", 15, "bold"), cursor="hand2")
        fechar.pack(side="right")

        def fechar_folha_acoes():
            folha.destroy()
            widgets.pop("sheet", None)
            # devolve a rodinha pro conteudo principal
            r.bind_all("<Button-4>", rolar)
            r.bind_all("<Button-5>", rolar)
        folha.fechar = fechar_folha_acoes
        fechar.bind("<Button-1>", lambda e: fechar_folha_acoes())
        n_cat = len({v[2] for v in TIPOS_ACAO.values()})
        tk.Label(folha, bg=BRANCO, fg=SUB, font=("Noto Sans", 12),
                 text=f"{len(TIPOS_ACAO)} ações em {n_cat} categorias — "
                      "toque pra pôr no atalho").pack(
                          anchor="w", padx=20, pady=(2, 0))
        busca_pilula(folha, estado["sheet_busca"],
                     lambda termo: (estado.update(sheet_busca=termo,
                                                  sheet_limite=90),
                                    desenhar_lista_acoes()))
        # lista rolavel com o mesmo indicador fino do resto
        margem = tk.Frame(folha, bg=BRANCO)
        margem.pack(fill="both", expand=True, padx=(14, 6))
        lista = area_rolavel(margem, registrar=False)
        canvas = lista._canvas_rolavel
        widgets["sheet_lista"] = lista
        widgets["sheet_canvas"] = canvas

        def rolar_folha(e):
            if not folha.winfo_exists():
                return
            fx, fy = folha.winfo_rootx(), folha.winfo_rooty()
            dentro = (fx <= e.x_root <= fx + folha.winfo_width()
                      and fy <= e.y_root <= fy + folha.winfo_height())
            passo = -1 if getattr(e, "num", 0) == 4 else 1
            if dentro:
                canvas.yview_scroll(passo * 3, "units")
            else:
                principal = widgets.get("canvas")
                if principal is not None and principal.winfo_exists():
                    principal.yview_scroll(passo * 3, "units")
        r.bind_all("<Button-4>", rolar_folha)
        r.bind_all("<Button-5>", rolar_folha)
        desenhar_lista_acoes()

    def desenhar_lista_acoes():
        lista = widgets.get("sheet_lista")
        if not lista or not lista.winfo_exists():
            return
        for w in lista.winfo_children():
            w.destroy()
        termo = _sem_acento(estado["sheet_busca"])
        padroes = PADRAO_ACAO
        # catálogo com mais de 500 ações: desenha em lotes de 90
        # pra folha abrir e buscar sem travar; "Mostrar mais" no
        # fim da lista traz o próximo lote, rolando por categoria.
        filtradas = [
            (tipo, dados) for tipo, dados in TIPOS_ACAO.items()
            if not termo or termo in _sem_acento(
                dados[0] + " " + dados[2] + " " + dados[1])]
        limite = estado.get("sheet_limite", 90)
        categoria_atual = None
        achou = bool(filtradas)
        for tipo, (rotulo, dica, categoria, cor) in filtradas[:limite]:
            if categoria != categoria_atual:
                categoria_atual = categoria
                tk.Label(lista, text=categoria.upper(), bg=BRANCO,
                         fg=SUB, font=("Noto Sans", 11, "bold")).pack(
                             anchor="w", padx=8, pady=(14, 4))
            c = tk.Canvas(lista, height=58, bg=BRANCO,
                          highlightthickness=0, bd=0, cursor="hand2")
            c.pack(fill="x", pady=2)

            def desenhar(e=None, c=c, tipo=tipo, rotulo=rotulo,
                         dica=dica, cor=cor):
                c.delete("all")
                w = max(c.winfo_width(), 320)
                _rr(c, 2, 1, w - 2, 57, 16, fill=FUNDO, outline=FUNDO)
                _rr(c, 12, 9, 52, 49, 12, fill=cor, outline=cor)
                desenhar_icone(c, 32, 29, 12, ICONE_ACAO[tipo],
                               "white", fundo=cor)
                c.create_text(66, 20, anchor="w",
                              text=rotulo if len(rotulo) <= 44
                              else rotulo[:43] + "…",
                              fill=TXT, font=("Noto Sans", 14, "bold"))
                c.create_text(66, 41, anchor="w",
                              text=dica if len(dica) <= 54
                              else dica[:53] + "…",
                              fill=SUB, font=("Noto Sans", 11))
                cx = w - 32
                c.create_oval(cx - 14, 15, cx + 14, 43, fill=AZUL,
                              outline="")
                c.create_line(cx - 6, 29, cx + 6, 29, fill="white",
                              width=3)
                c.create_line(cx, 23, cx, 35, fill="white", width=3)
            c.bind("<Configure>", desenhar)

            def adicionar(e=None, tipo=tipo):
                ed = estado["edit"]
                ed["acoes"].append({"tipo": tipo,
                                    "param": padroes.get(tipo, "")})
                estado["expandido"] = len(ed["acoes"]) - 1
                folha = widgets.pop("sheet", None)
                if folha:
                    fechar = getattr(folha, "fechar", None)
                    if fechar:
                        fechar()
                    else:
                        folha.destroy()
                render_conteudo()
            c.bind("<Button-1>", adicionar)
        if len(filtradas) > limite:
            restantes = len(filtradas) - limite
            mais = tk.Label(
                lista, bg=FUNDO, fg=AZUL,
                font=("Noto Sans", 14, "bold"), cursor="hand2",
                text=f"Mostrar mais ações ({restantes} restantes)")
            mais.pack(fill="x", padx=8, pady=(12, 18), ipady=14)
            mais.bind("<Button-1>", lambda e: (
                estado.update(sheet_limite=limite + 90),
                desenhar_lista_acoes()))
        if not achou:
            tk.Label(lista, bg=BRANCO, fg=SUB, font=("Noto Sans", 13),
                     text="Nenhuma ação com esse nome.").pack(
                         anchor="w", padx=8, pady=16)
        canvas = widgets.get("sheet_canvas")
        if canvas is not None and canvas.winfo_exists():
            lista.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
            if limite <= 90:
                canvas.yview_moveto(0)

    def conteudo_editor(interno):
        ed = estado["edit"]
        # nome + prévia do ícone, igual ao iPhone
        topo = tk.Frame(interno, bg=BRANCO)
        topo.pack(fill="x", padx=26, pady=(6, 4))
        previa = tk.Canvas(topo, width=96, height=96, bg=BRANCO,
                           highlightthickness=0, bd=0)
        previa.pack(side="left")

        def desenhar_previa():
            previa.delete("all")
            _rr(previa, 4, 4, 92, 92, 24, fill=ed["cor"],
                outline=ed["cor"])
            desenhar_icone(previa, 48, 48, 26, ed["icone"], "white",
                           fundo=ed["cor"])
        desenhar_previa(); widgets["ed_previa"] = previa
        nome = tk.Entry(topo, font=("Noto Sans", 24, "bold"),
                        relief="flat", bg=FUNDO, fg=TXT,
                        insertbackground=TXT)
        nome.insert(0, ed["nome"] or "Nome do atalho")
        if not ed["nome"]:
            nome.config(fg=SUB)
        campo_texto(nome)
        nome.pack(side="left", fill="x", expand=True, ipady=16,
                  ipadx=18, padx=(16, 0))

        def _nome_foco(_e=None):
            if nome.get() == "Nome do atalho" and not ed["nome"]:
                nome.delete(0, "end"); nome.config(fg=TXT)

        def _nome_fora(_e=None):
            if not nome.get().strip():
                ed["nome"] = ""
                nome.delete(0, "end")
                nome.insert(0, "Nome do atalho"); nome.config(fg=SUB)
        nome.bind("<FocusIn>", _nome_foco)
        nome.bind("<FocusOut>", _nome_fora)
        nome.bind("<KeyRelease>", lambda e: ed.update(
            nome="" if nome.get().strip() == "Nome do atalho"
            else nome.get().strip()))
        widgets["ed_nome"] = nome
        if not ed["nome"]:
            nome.after(60, lambda: focar_campo(nome))
        # cor
        tk.Label(interno, text="Cor", bg=BRANCO, fg=SUB,
                 font=("Noto Sans", 13, "bold")).pack(
                     anchor="w", padx=28, pady=(14, 2))
        cores = tk.Canvas(interno, height=56, bg=BRANCO,
                          highlightthickness=0, bd=0, cursor="hand2")
        cores.pack(fill="x", padx=22)

        def desenhar_cores(e=None):
            cores.delete("all")
            for i, cor in enumerate(CORES):
                cx = 30 + i * 58
                if cor == ed["cor"]:
                    cores.create_oval(cx - 25, 3, cx + 25, 53,
                                      outline=AZUL, width=3)
                cores.create_oval(cx - 20, 8, cx + 20, 48, fill=cor,
                                  outline="")
        cores.bind("<Configure>", desenhar_cores)

        def clicar_cor(e):
            i = int((e.x - 30 + 29) // 58)
            if 0 <= i < len(CORES):
                sincronizar_editor(); ed["cor"] = CORES[i]
                desenhar_cores(); desenhar_previa()
        cores.bind("<Button-1>", clicar_cor)
        # ícone
        tk.Label(interno, text="Ícone", bg=BRANCO, fg=SUB,
                 font=("Noto Sans", 13, "bold")).pack(
                     anchor="w", padx=28, pady=(10, 2))
        icones = tk.Canvas(interno, height=62, bg=BRANCO,
                           highlightthickness=0, bd=0, cursor="hand2")
        icones.pack(fill="x", padx=22)

        def desenhar_icones(e=None):
            icones.delete("all")
            for i, icone in enumerate(ICONES):
                cx = 30 + i * 58
                escolhido = icone == ed["icone"]
                icones.create_oval(
                    cx - 24, 7, cx + 24, 55,
                    fill=ed["cor"] if escolhido else "#e9e9ee",
                    outline="")
                desenhar_icone(icones, cx, 31, 13, icone,
                               "white" if escolhido else "#48484a",
                               fundo=ed["cor"] if escolhido else "#e9e9ee")
        icones.bind("<Configure>", desenhar_icones)

        def clicar_icone(e):
            i = int((e.x - 30 + 29) // 58)
            if 0 <= i < len(ICONES):
                sincronizar_editor(); ed["icone"] = ICONES[i]
                desenhar_icones(); desenhar_previa()
        icones.bind("<Button-1>", clicar_icone)
        # blocos
        tk.Label(interno, text="Ações", bg=BRANCO, fg=SUB,
                 font=("Noto Sans", 13, "bold")).pack(
                     anchor="w", padx=28, pady=(16, 0))
        if not ed["acoes"]:
            tk.Label(interno, bg=BRANCO, fg=SUB,
                     font=("Noto Sans", 14), wraplength=760,
                     justify="left",
                     text="Nenhuma ação ainda. Toque em Adicionar ação "
                          "e monte a sequência, igual no iPhone.").pack(
                              anchor="w", padx=28, pady=12)
        for i, acao in enumerate(ed["acoes"]):
            bloco_acao(interno, i, acao)
        adicionar = tk.Canvas(interno, height=72, bg=BRANCO,
                              highlightthickness=0, bd=0, cursor="hand2")
        adicionar.pack(fill="x", padx=26, pady=(18, 6))

        def desenhar_adicionar(e=None):
            adicionar.delete("all")
            w = max(adicionar.winfo_width(), 400)
            _rr(adicionar, 2, 2, w - 2, 70, 22, fill="#e9e9ee",
                outline="#e9e9ee")
            cx = w // 2 - 118
            adicionar.create_oval(cx - 17, 19, cx + 17, 53, fill=AZUL,
                                  outline="")
            adicionar.create_line(cx - 8, 36, cx + 8, 36, fill="white",
                                  width=3)
            adicionar.create_line(cx, 28, cx, 44, fill="white", width=3)
            adicionar.create_text(cx + 30, 36, anchor="w",
                                  text="Adicionar ação", fill=AZUL,
                                  font=("Noto Sans", 17, "bold"))
        adicionar.bind("<Configure>", desenhar_adicionar)
        adicionar.bind("<Button-1>", lambda e: folha_acoes())
        # extras
        extras = tk.Frame(interno, bg=FUNDO,
                          highlightbackground="#e3e3e8",
                          highlightthickness=1)
        extras.pack(fill="x", padx=26, pady=(16, 26))
        linha = tk.Frame(extras, bg=FUNDO)
        linha.pack(fill="x", padx=20, pady=(16, 6))
        tk.Label(linha, text="Mostrar na Biblioteca", bg=FUNDO, fg=TXT,
                 font=("Noto Sans", 14)).pack(side="left")
        switch = tk.Canvas(linha, width=70, height=42, bg=FUNDO,
                           highlightthickness=0, bd=0, cursor="hand2")
        switch.pack(side="right")

        def desenhar_switch():
            switch.delete("all")
            ligado = ed["na_biblioteca"]
            _rr(switch, 2, 4, 68, 38, 17,
                fill="#34c759" if ligado else "#d1d1d6",
                outline="#34c759" if ligado else "#d1d1d6")
            kx = 50 if ligado else 20
            switch.create_oval(kx - 14, 7, kx + 14, 35, fill="white",
                               outline="")
        desenhar_switch()
        switch.bind("<Button-1>", lambda e: (
            ed.update(na_biblioteca=not ed["na_biblioteca"]),
            desenhar_switch()))
        linha2 = tk.Frame(extras, bg=FUNDO)
        linha2.pack(fill="x", padx=20, pady=6)
        tk.Label(linha2, text="Tecla (opcional, ex.: control+alt+t)",
                 bg=FUNDO, fg=TXT, font=("Noto Sans", 14)).pack(
                     side="left")
        tecla = tk.Entry(linha2, font=("Noto Sans", 13), relief="flat",
                         bg=BRANCO, fg=TXT, width=24,
                         insertbackground=TXT)
        tecla.insert(0, ed["tecla"])
        campo_texto(tecla)
        tecla.pack(side="right", ipady=7, ipadx=10)
        tecla.bind("<KeyRelease>", lambda e: ed.update(
            tecla=tecla.get().strip()))
        widgets["ed_tecla"] = tecla
        # pasta do atalho: pilulas Nenhuma + pastas criadas
        linha_pasta = tk.Frame(extras, bg=FUNDO)
        linha_pasta.pack(fill="x", padx=20, pady=(10, 2))
        tk.Label(linha_pasta, text="Pasta", bg=FUNDO, fg=TXT,
                 font=("Noto Sans", 14)).pack(side="left", padx=(0, 14))
        for _nome_p in [""] + [p["nome"] for p in pastas_atalhos()]:
            _rot = _nome_p or "Nenhuma"
            _sel = ed.get("pasta", "") == _nome_p
            _b = pilula(linha_pasta, _rot,
                        "#1d1d1f" if _sel else "#e9e9ee",
                        lambda n=_nome_p: (
                            sincronizar_editor(),
                            ed.update(pasta=n), render_conteudo()),
                        fg="white" if _sel else TXT,
                        altura=38, fonte=12, fundo=FUNDO)
            _b.pack(side="left", padx=(0, 8))
        botoes = tk.Frame(extras, bg=FUNDO)
        botoes.pack(fill="x", padx=20, pady=(12, 18))

        def por_destino(na_dock):
            atalho = salvar_editor()
            if atalho:
                por_no_launcher(atalho, na_dock=na_dock)
                aviso(f"“{atalho['nome']}” foi pro "
                      + ("Launcher e pra Dock." if na_dock
                         else "Launcher."))
        pilula(botoes, "Pôr no Launcher", "#e9e9ee",
               lambda: por_destino(False), fg=TXT, altura=42,
               fonte=12).pack(side="left", padx=(0, 10))
        pilula(botoes, "Pôr na Dock", "#e9e9ee",
               lambda: por_destino(True), fg=TXT, altura=42,
               fonte=12).pack(side="left", padx=(0, 10))
        if ed["id"]:
            def excluir():
                apagar(ed["id"])
                estado["edit"] = None
                render(); aviso("Atalho apagado.")
            pilula(botoes, "Apagar atalho", "#ffe5e8", excluir,
                   fg="#ff3b30", altura=42, fonte=12).pack(side="right")

    # ---------- estrutura geral ----------
    def trocar_aba(aba):
        estado["aba"] = aba
        estado["busca"] = ""
        estado["sel"] = 0
        render()

    def render_conteudo():
        interno = widgets.get("interno")
        if not interno or not interno.winfo_exists():
            render(); return
        for w in interno.winfo_children():
            w.destroy()
        if estado["edit"] is not None:
            conteudo_editor(interno)
        elif estado["aba"] == "meus":
            conteudo_meus(interno)
        elif estado["aba"] == "galeria":
            conteudo_galeria(interno)
        else:
            conteudo_automacao(interno)
        interno.update_idletasks()
        canvas = widgets.get("canvas")
        if canvas and canvas.winfo_exists():
            canvas.configure(scrollregion=canvas.bbox("all"))

    def render():
        for w in r.winfo_children():
            w.destroy()
        widgets.pop("quadro_rolavel", None)
        widgets.clear()
        editando = estado["edit"] is not None
        # cabeçalho estilo iPhone
        topo = tk.Frame(r, bg=BRANCO)
        topo.pack(fill="x", padx=26, pady=(16, 2))
        if semaforo is not None:
            def _zoom_atalhos():
                from macbook import alternar_zoom
                alternar_zoom(r)
            semaforo(topo, BRANCO, ao_fechar=r.destroy,
                     ao_minimizar=r.iconify,
                     ao_maximizar=_zoom_atalhos
                     ).pack(side="left", padx=(0, 18), pady=(10, 0))
        if editando:
            voltar = tk.Label(topo, text="‹ Atalhos", bg=BRANCO, fg=AZUL,
                              font=("Noto Sans", 17), cursor="hand2")
            voltar.pack(side="left", pady=(8, 0))

            def voltar_acao(_e=None):
                if estado["edit"]["nome"] or widgets.get("ed_nome"):
                    salvar_editor()
                estado["edit"] = None
                render()
            voltar.bind("<Button-1>", voltar_acao)
            tk.Label(topo, text="Editar Atalho" if estado["edit"]["id"]
                     else "Novo Atalho", bg=BRANCO, fg=TXT,
                     font=("Noto Sans", 19, "bold")).pack(
                         side="left", padx=26, pady=(8, 0))
            pronto = tk.Label(topo, text="Pronto", bg=BRANCO, fg=AZUL,
                              font=("Noto Sans", 17, "bold"),
                              cursor="hand2")
            pronto.pack(side="right", pady=(8, 0))
            pronto.bind("<Button-1>", lambda e: voltar_acao())
            play = tk.Canvas(topo, width=52, height=52, bg=BRANCO,
                             highlightthickness=0, bd=0, cursor="hand2")
            play.pack(side="right", padx=14)
            play.create_oval(3, 3, 49, 49, fill=AZUL, outline="")
            desenhar_icone(play, 28, 26, 13, "play", "white")
            play.bind("<Button-1>", lambda e: (
                lambda a: rodar(a) if a else None)(salvar_editor()))
        else:
            titulos = {"meus": "Atalhos", "galeria": "Galeria",
                       "automacao": "Automação"}
            _sub = {"meus": "Meus Atalhos", "galeria": "Sugestões prontas",
                    "automacao": "Todo dia, no horário"}[estado["aba"]]
            _tit = tk.Canvas(topo, width=520, height=56, bg=BRANCO,
                             highlightthickness=0, bd=0)
            _tit.pack(side="left")
            from PIL import Image as _Im3, ImageDraw as _Id3, \
                ImageTk as _It3
            _chave = ("titulo-atalhos", titulos[estado["aba"]], _sub)
            _im = _CACHE_IMG.get(_chave)
            if _im is None:
                _im = _Im3.new("RGBA", (520 * 4, 56 * 4),
                               (255, 255, 255, 255))
                _d = _Id3.Draw(_im)
                _larg = _texto_img(_d, 0, 4, titulos[estado["aba"]],
                                   _fonte("bold", 34), (29, 29, 31, 255))
                _texto_img(_d, _larg + 16, 22, _sub,
                           _fonte("regular", 16), (142, 142, 147, 255))
                _im = _im.resize((520, 56), _Im3.LANCZOS)
                _CACHE_IMG[_chave] = _im
            _tit._foto = _It3.PhotoImage(_im)
            _tit.create_image(0, 0, image=_tit._foto, anchor="nw")
            mais = tk.Canvas(topo, width=54, height=54, bg=BRANCO,
                             highlightthickness=0, bd=0, cursor="hand2")
            mais.pack(side="right", pady=(6, 0))
            from PIL import Image as _Im2, ImageDraw as _Id2, \
                ImageTk as _It2
            _im = _CACHE_IMG.get("mais-atalhos")
            if _im is None:
                _E = 4
                _im = _Im2.new("RGBA", (54 * _E, 54 * _E),
                               (255, 255, 255, 255))
                _sombra(_im, (4, 3, 50, 49), 23, alfa=80, dy=2, blur=5)
                _gradiente(_im, (4, 3, 50, 49), 23,
                           _mist(AZUL, "#ffffff", .18),
                           _mist(AZUL, "#000000", .05))
                _d = _Id2.Draw(_im)
                for _pts in (((18, 26), (36, 26)), ((27, 17), (27, 35))):
                    _d.line([(x * _E, y * _E) for x, y in _pts],
                            fill=(255, 255, 255, 255),
                            width=round(3.6 * _E))
                    for x, y in _pts:
                        _d.ellipse([(x - 1.8) * _E, (y - 1.8) * _E,
                                    (x + 1.8) * _E, (y + 1.8) * _E],
                                   fill=(255, 255, 255, 255))
                _im = _im.resize((54, 54), _Im2.LANCZOS)
                _CACHE_IMG["mais-atalhos"] = _im
            mais._foto = _It2.PhotoImage(_im)
            mais.create_image(0, 0, image=mais._foto, anchor="nw")

            def ao_mais(_e=None):
                if estado["aba"] == "automacao":
                    estado["auto_form"] = True
                    render_conteudo()
                else:
                    abrir_editor()
            mais.bind("<Button-1>", ao_mais)
            if estado["aba"] == "meus":
                imp = tk.Canvas(topo, width=142, height=54, bg=BRANCO,
                                highlightthickness=0, bd=0,
                                cursor="hand2")
                imp.pack(side="right", padx=(0, 14), pady=(6, 0))
                from PIL import Image as _ImI, ImageDraw as _IdI, \
                    ImageTk as _ItI
                _im_i = _CACHE_IMG.get("importar-atalhos")
                if _im_i is None:
                    _E = 4
                    _im_i = _ImI.new("RGBA", (142 * _E, 54 * _E),
                                     (255, 255, 255, 255))
                    _sombra(_im_i, (4, 3, 138, 49), 23, alfa=42,
                            dy=2, blur=5)
                    _gradiente(_im_i, (4, 3, 138, 49), 23,
                               (246, 246, 248), (236, 236, 241))
                    _d_i = _IdI.Draw(_im_i, "RGBA")
                    _d_i.rounded_rectangle(
                        [4.75 * _E, 3.75 * _E, 137.25 * _E, 48.25 * _E],
                        radius=22 * _E, outline=(0, 0, 0, 18),
                        width=round(1.1 * _E))
                    # bandeja com seta pra baixo desenhada, azul
                    _az = _rgb(AZUL) + (255,)
                    _d_i.line([(30 * _E, 14 * _E), (30 * _E, 30 * _E)],
                              fill=_az, width=round(3.2 * _E))
                    _d_i.line([(22 * _E, 23 * _E), (30 * _E, 31 * _E),
                               (38 * _E, 23 * _E)], fill=_az,
                              width=round(3.2 * _E), joint="curve")
                    _d_i.arc([19 * _E, 24 * _E, 41 * _E, 42 * _E],
                             0, 180, fill=_az, width=round(3.2 * _E))
                    _d_i.line([(19 * _E, 33 * _E), (19 * _E, 38 * _E)],
                              fill=_az, width=round(3.2 * _E))
                    _d_i.line([(41 * _E, 33 * _E), (41 * _E, 38 * _E)],
                              fill=_az, width=round(3.2 * _E))
                    _fnt_i = _fonte("semibold", 14)
                    _bb_i = _d_i.textbbox((0, 0), "Importar",
                                          font=_fnt_i)
                    _texto_img(_d_i, 52 + (138 - 52) / 2,
                               26 - (_bb_i[3] - _bb_i[1]) / _E / 2 - 1,
                               "Importar", _fnt_i, _az, ancora="c")
                    _im_i = _im_i.resize((142, 54), _ImI.LANCZOS)
                    _CACHE_IMG["importar-atalhos"] = _im_i
                imp._foto = _ItI.PhotoImage(_im_i)
                imp.create_image(0, 0, image=imp._foto, anchor="nw")
                imp.bind("<Button-1>", lambda e: folha_importar())
        if not editando and estado["aba"] in ("meus", "galeria"):
            busca_pilula(r, estado["busca"],
                         lambda termo: (estado.update(busca=termo, sel=0),
                                        render_conteudo()),
                         atalho_teclado=True)
        interno = area_rolavel(r)
        widgets["interno"] = interno
        render_conteudo()
        if not editando:
            # barra de abas estilo iOS
            abas = tk.Frame(r, bg="#fbfbfd")
            _quadro = widgets.get("quadro_rolavel")
            if _quadro is not None and _quadro.winfo_exists():
                abas.pack(side="bottom", fill="x", before=_quadro)
            else:
                abas.pack(side="bottom", fill="x")
            for chave, rotulo, icone in (
                    ("meus", "Meus Atalhos", "grade"),
                    ("galeria", "Galeria", "estrela"),
                    ("automacao", "Automação", "relogio")):
                c = tk.Canvas(abas, height=76, bg="#fbfbfd",
                              highlightthickness=0, bd=0, cursor="hand2")
                c.pack(side="left", fill="x", expand=True)
                ativo = estado["aba"] == chave
                cor = AZUL if ativo else SUB

                def desenhar_aba(e=None, c=c, rotulo=rotulo, icone=icone,
                                 cor=cor):
                    c.delete("all")
                    w = max(c.winfo_width(), 160)
                    from PIL import Image, ImageDraw, ImageTk
                    chave = ("aba-atalhos", w, rotulo, cor)
                    im = _CACHE_IMG.get(chave)
                    if im is None:
                        E = 4
                        im = Image.new("RGBA", (w * E, 76 * E),
                                       (251, 251, 253, 255))
                        cx = w // 2
                        d = ImageDraw.Draw(im)
                        # fio superior sumindo nas pontas
                        for i in range(24):
                            tt = i / 23
                            alfa = round(52 * (1 - abs(tt - .5) * 2))
                            x0 = w * tt
                            d.line([(x0 * E, .75 * E),
                                    ((x0 + w / 24) * E, .75 * E)],
                                   fill=(60, 60, 67, alfa),
                                   width=round(1.1 * E))
                        if cor == AZUL:
                            # pilula clara atras da aba ativa
                            _gradiente(im, (cx - 86, 8, cx + 86, 68), 20,
                                       (232, 243, 255), (220, 238, 255))
                        if icone == "grade":
                            d = ImageDraw.Draw(im)
                            for dx in (-15, 3):
                                for dy in (-15, 3):
                                    d.rounded_rectangle(
                                        [(cx + dx) * E, (31 + dy) * E,
                                         (cx + dx + 13) * E,
                                         (44 + dy) * E], radius=4 * E,
                                        fill=_rgb(cor) + (255,))
                        else:
                            _glifo_img(im, icone, cx, 27, 14, _rgb(cor))
                        d = ImageDraw.Draw(im)
                        _texto_img(
                            d, cx, 48, rotulo,
                            _fonte("semibold" if cor == AZUL else "regular",
                                   12.5), _rgb(cor) + (255,), ancora="c")
                        im = im.resize((w, 76), Image.LANCZOS)
                        _CACHE_IMG[chave] = im
                    c._foto = ImageTk.PhotoImage(im)
                    c.create_image(0, 0, image=c._foto, anchor="nw")
                c.bind("<Configure>", desenhar_aba)
                c.bind("<Button-1>",
                       lambda e, chave=chave: trocar_aba(chave))
        # assenta a pagina recem-aberta no topo e na largura
        # certa (antes nascia rolada/cortada e sem barra de
        # abas ate a primeira interacao, foto 08:05/08:11)
        _canvas_novo = widgets.get("canvas")

        def _assentar():
            if _canvas_novo is None or not _canvas_novo.winfo_exists():
                return
            if widgets.get("canvas") is not _canvas_novo:
                return
            r.update_idletasks()
            _interno = widgets.get("interno")
            if _interno is not None and _interno.winfo_exists():
                _canvas_novo.configure(
                    scrollregion=_canvas_novo.bbox("all"))
            _canvas_novo.yview_moveto(0)
        r.after_idle(_assentar)
        r.after(220, _assentar)

    def rolar(e):
        canvas = widgets.get("canvas")
        if canvas and canvas.winfo_exists():
            passo = -1 if getattr(e, "num", 0) == 4 or \
                getattr(e, "delta", 0) > 0 else 1
            canvas.yview_scroll(passo * 3, "units")
    r.bind_all("<Button-4>", rolar)
    r.bind_all("<Button-5>", rolar)
    r.bind_all("<MouseWheel>", rolar)

    # Teclado igual ao Atalhos do MacBook: as setas andam pela
    # grade de cartoes (esquerda/direita um cartao, cima/baixo uma
    # fileira de 3), PageUp/PageDown pulam tres fileiras, Home/End
    # vao pro primeiro/ultimo, Enter roda o selecionado e Espaco
    # abre o editor dele (o "..." do cartao). Digitando na busca,
    # as teclas continuam sendo do campo de texto.
    def _grade_ativa():
        if estado["aba"] != "meus" or estado["edit"] is not None:
            return False
        if isinstance(r.focus_get(), tk.Entry):
            return False
        folha = widgets.get("sheet_run")
        if folha is not None and folha.winfo_exists():
            return False
        return bool(cartoes_meus) and cartoes_meus[0][0].winfo_exists()

    def _mover_cartao(delta):
        if not _grade_ativa():
            return None
        estado["sel"] = max(0, min(len(cartoes_meus) - 1,
                                   estado["sel"] + delta))
        _marcar_cartoes()
        try:
            r.update_idletasks()
            canvas = widgets.get("canvas")
            interno = widgets.get("interno")
            c = cartoes_meus[estado["sel"]][0]
            if canvas and interno and canvas.winfo_exists():
                total = max(interno.winfo_height(), 1)
                y = c.winfo_rooty() - interno.winfo_rooty()
                topo = canvas.canvasy(0)
                if y < topo or y + 186 > topo + canvas.winfo_height():
                    canvas.yview_moveto(max(0.0, (y - 16) / total))
        except Exception:
            pass
        return "break"

    def _rodar_selecionado(_e=None):
        if not _grade_ativa():
            return None
        rodar(cartoes_meus[estado["sel"]][1])
        return "break"

    def _editar_selecionado(_e=None):
        if not _grade_ativa():
            return None
        abrir_editor(cartoes_meus[estado["sel"]][1])
        return "break"

    for tecla, delta in (("<Left>", -1), ("<Right>", 1),
                         ("<Up>", -3), ("<Down>", 3),
                         ("<Prior>", -9), ("<Next>", 9)):
        r.bind(tecla, lambda e, d=delta: _mover_cartao(d))
    r.bind("<Home>", lambda e: _mover_cartao(-len(cartoes_meus)))
    r.bind("<End>", lambda e: _mover_cartao(len(cartoes_meus)))
    def _trocar_filtro(chave_f):
        if estado["aba"] != "meus" or estado["edit"] is not None:
            return None
        estado.update(filtro=chave_f, sel=0)
        render_conteudo()
        return "break"
    for _i_f, (_chave_f, _rot_f) in enumerate(FILTROS_ATALHOS, 1):
        r.bind(f"<Control-Key-{_i_f}>",
               lambda e, c=_chave_f: _trocar_filtro(c))
    r.bind("<Return>", _rodar_selecionado)
    r.bind("<KP_Enter>", _rodar_selecionado)
    r.bind("<space>", _editar_selecionado)

    def vigiar():
        """Se o agente criar um atalho com o app aberto, a grade
        atualiza sozinha. Automações da hora rodam também."""
        try:
            mtime = os.path.getmtime(CONF)
        except Exception:
            mtime = 0.0
        if mtime != estado["mtime"]:
            primeira = estado["mtime"] == 0.0
            estado["mtime"] = mtime
            if not primeira and estado["edit"] is None:
                render_conteudo()
        try:
            verificar_automacoes()
        except Exception:
            pass
        r.after(2500, vigiar)

    if inicial and por_id(inicial):
        abrir_editor(por_id(inicial))
    else:
        render()
    vigiar()
    r.mainloop()


def editor(inicial=None):
    """Compatibilidade: o editor agora é o app Atalhos inteiro."""
    app(inicial)


def _teste():
    import tempfile
    global CONF, DATA
    pasta = tempfile.mkdtemp(prefix="atalhos-teste-")
    CONF = os.path.join(pasta, "atalhos.json")
    DATA = os.path.join(pasta, "dados")
    import foco as _foco
    _foco.CONF = os.path.join(pasta, "foco.json")
    _foco.SEGURADAS = os.path.join(pasta, "seguradas.json")
    a = criar("Estudar", "#ff9500", [
        {"tipo": "foco", "param": "estudo"},
        {"tipo": "nota", "param": "Revisar matemática"},
        {"tipo": "esperar", "param": "0"},
        {"tipo": "foco", "param": "desligar"},
    ], tecla="control+alt+e", icone="livro")
    assert por_id("estudar")["icone"] == "livro"
    passos, confirmar = executar(a["id"])
    assert not confirmar and len(passos) == 4, passos
    assert "Estudo" in passos[0] and "desligado" in passos[3], passos
    # agente cria atalho pelo pedido em português
    atalho, resumo = criar_pelo_agente(
        "cria um atalho chamado Treinar que liga o Foco Jogo e "
        "abre os Games")
    assert atalho and atalho["nome"] == "Treinar", resumo
    assert atalho["origem"] == "agente"
    assert [x["tipo"] for x in atalho["acoes"]] == ["foco", "abrir_app"]
    assert por_id("treinar") is not None
    # pedir de novo atualiza, não duplica
    atalho2, _ = criar_pelo_agente(
        "cria um atalho chamado Treinar que desliga o foco")
    assert atalho2["id"] == atalho["id"]
    assert len([x for x in atalhos() if x["nome"] == "Treinar"]) == 1
    assert interpretar_pedido("cria um projeto PES27") is None
    assert interpretar_pedido("abre as notas") is None
    # galeria + automação
    modelo = GALERIA[0]
    da_galeria = criar(modelo["nome"], modelo["cor"], modelo["acoes"],
                       icone=modelo["icone"], origem="galeria")
    auto = criar_automacao("07:30", da_galeria["id"])
    assert auto and automacoes()[0]["hora"] == "07:30"
    assert criar_automacao("25:99", da_galeria["id"]) is None
    alternar_automacao(auto["id"], ativo=False)
    assert automacoes()[0]["ativo"] is False
    perigoso = criar("Limpar", "#ff375f",
                     [{"tipo": "agente", "param": "apagar os downloads"}])
    passos, confirmar = executar(perigoso["id"])
    assert confirmar and "Confirme" in passos[0], passos
    atualizar(a["id"], nome="Estudar forte")
    assert por_id(a["id"])["nome"] == "Estudar forte"
    apagar(perigoso["id"])
    assert por_id(perigoso["id"]) is None
    # duplicar/compartilhar/importar igual ao MacBook
    copia = duplicar(a["id"])
    assert copia["nome"] == "Estudar forte cópia", copia
    assert copia["tecla"] == "" and copia["acoes"] == a["acoes"]
    assert [x["id"] for x in atalhos()].index(copia["id"]) == \
        [x["id"] for x in atalhos()].index(a["id"]) + 1
    apagar(copia["id"])
    assert duplicar("nao-existe") is None
    pasta_dl = os.path.join(pasta, "Downloads")
    caminho = exportar(a["id"], pasta_dl)
    assert caminho.endswith("estudar-forte.atalho"), caminho
    assert exportar(a["id"], pasta_dl).endswith("estudar-forte-2.atalho")
    info = ler_arquivo_atalho(caminho)
    assert info["nome"] == "Estudar forte" and len(info["acoes"]) == 4
    importado = importar(caminho)
    assert importado["nome"] == "Estudar forte 2", importado
    assert importado["acoes"] == a["acoes"] and importado["tecla"] == ""
    assert importado["origem"] == "importado"
    apagar(importado["id"])
    ruim = os.path.join(pasta_dl, "ruim.atalho")
    with open(ruim, "w", encoding="utf-8") as f:
        f.write("{isso nao e json")
    assert importar(ruim) is None
    _home_velho = os.environ.get("HOME")
    os.environ["HOME"] = pasta
    try:
        achados = arquivos_importaveis()
        assert [os.path.basename(c) for c, _p, _i in achados] == \
            ["estudar-forte-2.atalho", "estudar-forte.atalho"], achados
    finally:
        if _home_velho is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = _home_velho
    # pastas personalizadas: criar, mover, filtrar, excluir
    assert criar_pasta("Encomendas", "#ff375f")["nome"] == "Encomendas"
    assert criar_pasta("encomendas") is None
    assert criar_pasta("  ") is None
    mover_para_pasta(a["id"], "Encomendas")
    assert por_id(a["id"])["pasta"] == "Encomendas"
    assert [x["id"] for x in filtrar_atalhos(
        atalhos(), "pasta:Encomendas")] == [a["id"]]
    apagar_pasta("Encomendas")
    assert pastas_atalhos() == []
    assert por_id(a["id"])["pasta"] == ""
    # recentes: executar anota, confirmar nao anota, ordem e limpar
    assert por_id(a["id"])["execucoes"] == 1
    assert por_id(a["id"])["ultima_execucao"]
    assert texto_ultima_execucao(por_id(a["id"])).startswith("hoje ")
    assert texto_ultima_execucao(por_id(a["id"])).endswith("1 vez")
    assert texto_ultima_execucao({"execucoes": 0}) == ""
    _ontem = (datetime.datetime.now()
              - datetime.timedelta(days=1)).isoformat(timespec="seconds")
    assert texto_ultima_execucao(
        {"execucoes": 3, "ultima_execucao": _ontem}).startswith("ontem ")
    _perigoso2 = criar("Apagar tudo", "#ff375f",
                       [{"tipo": "agente",
                         "param": "apagar os downloads"}])
    _passos, _conf = executar(_perigoso2["id"])
    assert _conf and not por_id(_perigoso2["id"]).get("execucoes")
    apagar(_perigoso2["id"])
    _outro = criar("Recente dois", "#34c759",
                   [{"tipo": "esperar", "param": "0"}])
    executar(_outro["id"]); executar(_outro["id"])
    _rec = filtrar_atalhos(atalhos(), "recentes")
    assert _rec[0]["id"] == _outro["id"] and _rec[0]["execucoes"] == 2
    assert a["id"] in [x["id"] for x in _rec]
    _copia_rec = duplicar(_outro["id"])
    assert _copia_rec["execucoes"] == 0
    assert _copia_rec["id"] not in [
        x["id"] for x in filtrar_atalhos(atalhos(), "recentes")]
    apagar(_copia_rec["id"])
    limpar_historico(_outro["id"])
    assert _outro["id"] not in [
        x["id"] for x in filtrar_atalhos(atalhos(), "recentes")]
    apagar(_outro["id"])
    print("atalhos_usuario --teste OK: grade iPhone (dados), agente "
          "cria atalho, galeria, automação, foco, confirmação, "
          "editar, apagar, pastas, duplicar/compartilhar/importar, "
          "recentes")


def main():
    args = sys.argv[1:]
    if not args:
        app(); return
    if args[0] == "--teste":
        _teste()
    elif args[0] == "listar":
        for a in atalhos():
            print(f"{a['id']}: {a['nome']} ({len(a.get('acoes', []))} ações)")
    elif args[0] == "executar" and len(args) > 1:
        passos, confirmar = executar(args[1],
                                     confirmar="--confirmar" in args)
        print("\n".join(passos))
        if confirmar:
            print("(rode de novo com --confirmar pra executar)")
    elif args[0] == "agente" and len(args) > 1:
        _atalho, resumo = criar_pelo_agente(" ".join(args[1:]))
        print(resumo or "Não entendi como criação de atalho. Tente: "
              "cria um atalho chamado Estudar que liga o Foco Estudo "
              "e abre as Notas")
    elif args[0] == "automacoes":
        if len(args) > 1 and args[1] == "verificar":
            feitos = verificar_automacoes()
            print("Automações executadas: " + (", ".join(feitos)
                                               or "nenhuma agora"))
        else:
            for x in automacoes():
                atalho = por_id(x["atalho_id"])
                print(f"{x['hora']} -> {atalho['nome'] if atalho else '?'}"
                      f" ({'ligada' if x.get('ativo', True) else 'desligada'})")
    elif args[0] == "recentes":
        usados = filtrar_atalhos(atalhos(), "recentes")
        if not usados:
            print("Nenhum atalho executado ainda.")
        for a in usados:
            print(f"{a['nome']} — {texto_ultima_execucao(a)}")
    elif args[0] == "duplicar" and len(args) > 1:
        copia = duplicar(por_id(args[1])["id"]) if por_id(args[1]) \
            else None
        print(f"Duplicado: {copia['nome']}" if copia
              else "Atalho não encontrado.")
    elif args[0] == "exportar" and len(args) > 1:
        caminho = exportar(args[1])
        print(f"Compartilhado em {caminho}" if caminho
              else "Atalho não encontrado.")
    elif args[0] == "importar" and len(args) > 1:
        novo = importar(os.path.expanduser(args[1]))
        print(f"Importado: {novo['nome']} "
              f"({len(novo['acoes'])} ações)" if novo
              else "Esse arquivo não é um atalho válido.")
    elif args[0] == "editar":
        app(args[1] if len(args) > 1 else None)
    else:
        print(__doc__); sys.exit(1)


if __name__ == "__main__":
    main()
