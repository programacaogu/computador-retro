# Novidades do Computador Retrô

## v10.2 — 2026-12-16

- **Dock moderna Liquid Glass**: pílula de vidro translúcida com
  borda brilhante de refração, ícones originais, zoom de 170% ao
  passar o mouse, indicador de app aberto e aberta na tela inicial.
- **Ilha Dinâmica sem relógio**: nada de hora dentro da ilha — só o
  **círculo da câmera** (lente com brilho). Ela continua expandindo
  para notificação, música, timer, AirDrop e Muse, e dá pra
  **desativar em Ajustes > Ilha Dinâmica**.
- **Spotlight escorado na lateral**: Ctrl+Espaço desliza um painel
  de vidro da **borda direita** da tela, com busca, resultados e o
  chat do Muse. Esc fecha.
- **Muse agente de verdade** (`apps/agente.py`): ele **faz coisas
  sozinho**, mostrando o **plano em etapas** com progresso no
  Spotlight lateral. Sozinho ele cria projetos de código (ex.:
  **PES27**, com README, `main.py` jogável e teste rodado),
  organiza Downloads por tipo (sem apagar nada), cria lembretes,
  notas e eventos, troca papel de parede e ajustes, abre apps,
  pesquisa na web e resume. **Apagar, instalar pacote do sistema e
  enviar arquivo só com a sua confirmação** no botão que aparece.

## v10.1 — 2026-12-16

- **Dock aberta na tela inicial**: no desktop ela fica visível;
  com app aberto esconde e volta com o mouse bem embaixo; fechou,
  ela volta. Opção **"Manter a Dock visível na tela inicial"** em
  **Ajustes > Tela de Início** (ligada por padrão).
- **Semáforo em todas as janelas**: vermelho/amarelo/verde no
  topo-esquerdo de Notas, Calculadora, Unity, Canva, Ajustes e
  Biblioteca, símbolos no hover, cinza na janela inativa.
- **Apps mais macOS**: Notas com pastas/busca/toolbar de vidro,
  Calculadora com histórico, Lembretes com listas, Relógio com
  abas Mundial/Cronômetro/Timer e Arquivos estilo Finder.
- **Unity**: instalador corrigido para o repositório oficial da
  Unity (Hub 4, ~50 MB); se já instalado, o app abre o Hub direto.
- **Android (.apk)**: suporte real pelo **Waydroid** — instalar em
  **Ajustes > Apps Android (.apk)** e clicar num .apk instala e
  abre. No UTM SE o kernel pode não ter o módulo do Android.
- **iPhone (.ipa)**: não roda fora da Apple (iOS fechado, sem
  emulador); o sistema mostra nome/versão/ícone reais do arquivo e
  o caminho grátis **AltStore/SideStore** para instalar no iPad.
- **Pacote UTM SE v10** (605 MB): placa `virtio-ramfb` e toggles
  de resolução automática/Retina desligados de fábrica, para a
  tela acender na primeira ligação.

## v10 — 2026-12-16

- **Visual igual ao macOS moderno** (o "macOS 27" que o Gustavo
  pediu): dock de vidro que só aparece com o mouse bem embaixo,
  janelas arredondadas com semáforo, sliders/switches/segmentados
  em Liquid Glass, Biblioteca de Aplicativos, Spotlight igual ao da
  Apple com o Muse, ícones originais, wallpaper aurora e ponteiro
  estilo MacBook. Nada de ajuste falso.
- **Ilha Dinâmica** (`apps/ilha.py`): pílula preta no topo-centro
  que expande suave para **notificação, música tocando, timer,
  atualização, Muse pensando e progresso do AirDrop**, e volta a
  encolher sozinha. **Dá pra desativar** em
  **Ajustes > Ilha Dinâmica**, onde também muda o **tamanho**
  (pequena/normal/grande) e a **posição** (topo/embaixo), com
  botões de teste.
- **AirDrop de verdade** (`apps/airdrop.py`, ícone na dock e na
  Biblioteca, seção em Ajustes): o AirDrop nativo da Apple usa um
  protocolo fechado (AWDL) que **não conversa com Linux nem com
  máquina virtual** — nenhum sistema fora da Apple consegue usar
  ele. O jeito real é o **LocalSend**, app gratuito e de código
  aberto: instale no iPhone/iPad, abra os dois no mesmo Wi-Fi e
  eles se enxergam para **enviar e receber arquivos de verdade**
  (descoberta multicast + transferência pelo protocolo aberto do
  LocalSend v2, progresso na Ilha Dinâmica, recebidos em
  `Downloads/AirDrop`). Testado enviando um arquivo entre duas
  instâncias e conferindo o arquivo recebido byte a byte.
- Quem importar o pacote UTM v9 já recebe a v10 pelo atualizador
  do GitHub na primeira entrada.

## v9.3 — 2026-12-15

- **Menos Linux, mais delicado**: Ajustes todo arredondado, com
  **sliders em Liquid Glass** (trilho de vidro, preenchimento azul
  com brilho, bolinha redonda com sombra que cresce ao arrastar),
  **switches estilo iOS** que deslizam animados, **controles
  segmentados** com a pílula branca deslizando, cartões arredondados
  com sombra suave, sidebar com pílula de seleção e busca em pílula.
- **Fora o que não existe aqui**: **Apple Pencil**, Celular, Acesso
  Pessoal, Modo Avião, Siri e Inteligência, iCloud, Carteira e
  Apple Pay, App Store, Tempo de Uso, Senhas do iCloud e **saúde da
  bateria** sumiram dos Ajustes. O UTM não entrega a bateria do
  iPad pra máquina, então não há de onde tirar esse número — a
  seção Bateria só aparece se o aparelho tiver bateria de verdade.
- Ajustes só com o que funciona: Wi-Fi e Bluetooth mostram o estado
  real (sem botão falso), **Código de Bloqueio** sem Face ID falso,
  Privacidade sem permissões falsas, Central de Controle só com
  atalhos reais.
- Biblioteca de Aplicativos com busca em pílula de vidro, Spotlight
  claro estilo Apple, botões em pílula e cartões de vidro nos apps
  (Notas, Calculadora com brilho nos botões, etc.).
- Ícones originais, dock escondida (mouse bem embaixo), ponteiro
  MacBook e wallpaper aurora continuam.

## v9.2 — 2026-12-15

- **Biblioteca de Aplicativos** no lugar da aba de apps/Launchpad,
  estilo App Library do iOS: busca no topo, **Sugestões** com os
  apps recentes e grupos **Produtividade, Criatividade,
  Entretenimento, Social e Utilitários**, com os ícones originais.
  Abre pelo primeiro ícone da dock.
- **Spotlight igualzinho ao da Apple**: barra flutuante arredondada
  e translúcida no topo-centro, lupa, "Buscar", resultados com
  ícones por categoria (**Aplicativos, Arquivos, Ações do Muse**),
  setas do teclado pra navegar, **Enter abre, Esc fecha**,
  **Ctrl+Espaço** (ou Cmd+Espaço) e a lupa. O Muse responde dentro
  do próprio Spotlight.
- **Ajustes > Exportar Configurações**: exporta **tudo num arquivo
  só** (`computador-retro-configuracoes.zip`): papel de parede com
  a imagem dentro, dock, ícones, tela de bloqueio, aparência,
  memória virtual, modos e o Muse — **senhas e chaves de API nunca
  entram**. Configure do seu jeito, exporte e mande o arquivo aqui
  no chat pra virar o padrão. Tem botão de **Importar** também
  (testado ida e volta).
- **Ajustes > Tela de Bloqueio**: personalizar com prévia ao vivo —
  papel de parede, estilo/cor/tamanho do relógio, formato da data,
  widgets de **clima, bateria e calendário**, seu nome, sua foto,
  desfoque e escurecimento do fundo — aplicado na tela de bloqueio
  de verdade.
- Dock escondida (mouse bem embaixo), ponteiro MacBook, wallpaper
  aurora e ícones originais continuam.

## v9.1 — 2026-12-15

- **Ícones originais dos aplicativos**: Spotify (círculo verde),
  Canva, Google Maps (pin), ChatGPT (nó preto/branco), YouTube,
  Gmail (M colorido), Firefox (raposa) e Unity com o ícone normal
  do app, na dock, no Launchpad, no Spotlight e na área de
  trabalho. Fontes em `assets/icones-originais/FONTES.md`.
- **Tirado o efeito de macOS antigo dos ícones**: sem brilho, sem
  reflexo e sem squircle de vidro por cima do ícone.
- **Apps do sistema com ícone flat limpo e moderno**: Clima (sol e
  nuvem), Notas, Lembretes, Calculadora, Calendário, Câmera,
  Galeria, Games, Relógio, Telefone, Traduzir, Terminal e os demais.
- Dock escondida (só aparece com o mouse bem embaixo), ponteiro
  estilo MacBook, wallpaper aurora e Muse no Spotlight continuam.

## v9 — 2026-12-15

- **Apps padrão estilo MacBook**, na dock, no Launchpad (Apps) e no
  Spotlight: Notas, Lembretes, Atalhos, Spotify, Configurações,
  Arquivos, Calculadora, Calendário, Câmera, ChatGPT, Galeria,
  Gmail, Games (emuladores RetroArch), Maps, Relógio, Firefox,
  Clima, Telefone, Traduzir, YouTube, Terminal, Unity, Canva e Muse.
- **Nativos do sistema**: Notas, Lembretes, Atalhos, Configurações,
  Arquivos, Calculadora, Calendário, Câmera, Galeria, Games,
  Relógio, Clima (Open-Meteo, grátis), Traduzir, Terminal e Firefox
  oficial da Mozilla (instalado pelo `instalar-firefox.sh`, sem snap).
- **Versão Mac/Windows quando possível, senão app web oficial em
  janela própria** (sem barra de navegador): Spotify, ChatGPT, Gmail,
  Maps (Apple Maps web), YouTube e Canva. Sem login automático.
- **Dock escondida**: só aparece com o mouse bem embaixo da tela,
  sobe suave e com zoom estilo Mac; some quando o mouse sai.
  **Ponteiro estilo MacBook**: seta preta com contorno branco, mão e
  cursor de texto (tema MacCursor).
- **Muse no Spotlight** (o lugar da Siri): agente leve e grátis,
  configurável ao ligar em **Configurar Muse**: **offline** (já
  funciona: abre apps, calcula, pesquisa, lembretes, hora/data,
  memória), **nuvem grátis** (Groq/Gemini/OpenRouter com a sua chave,
  salva só neste computador) ou **local** (Ollama + modelo leve
  llama3.2:1b, baixa sob pedido com `instalar-muse-local.sh`).
- **Limites honestos**: Telefone não tem chip (no UTM SE do iPad não
  faz ligação comum; usa WhatsApp/Telegram pela internet). Câmera não
  é passada pro UTM SE. Unity Hub instala sob pedido (é grande; no
  iPad fica lento, e o Hub oficial Linux é x86_64). Logins são seus.

## v8.2 — 2026-12-15

- **Canva como app**: ícone próprio do Canva na dock (gradiente
  verde-água/roxo, estilo Liquid Glass) e o abridor `abrir-canva`,
  que abre o Canva em janela própria: primeiro o app oficial do
  Canva para Windows pelo Wine, se ele estiver instalado; senão o
  Canva como app web em janela própria do Chrome/Chromium; senão
  no navegador do sistema. Sem login automático: quem entra é o
  Gustavo, com a conta dele (ou como visitante, se o Canva deixar).
- **Ajustes > Programas de Windows (.exe) > Abrir o Canva (app)**
  agora usa o mesmo abridor.
- **Limite honesto**: baixamos o instalador oficial do Canva para
  Windows (canva.com) e instalamos o app pelo Wine no teste, mas
  ele fechou sozinho antes de mostrar a janela neste ambiente;
  o que rodou foi o Canva como app web em janela própria. No
  teste o Canva bloqueou o endereço de servidor do Muse
  ("We'll have you designing again soon"), então a tela de login
  não apareceu aqui; na internet de casa o esperado é abrir a
  tela de entrada normal. No UTM SE do iPad (ARM64) o caminho é
  o app web/navegador; o .exe do Canva precisaria de tradução de
  processador (box64/Hangover) e seria lento.

## v8.1 — 2026-12-15

- **Programas de Windows (.exe) de verdade**: nova seção
  **Ajustes > Programas de Windows (.exe)** com o botão
  **Instalar suporte a .exe** (`instalar-exe.sh`) e o abridor
  `abrir-exe`. O detalhe: o Wine precisa do `wine64` (o programa)
  junto do `wine32:i386` (o instalador, quase sempre 32-bit);
  sem os dois o .exe nem abre a primeira janela.
- **Provado em vídeo**: instalador oficial do **7-Zip**
  (baixado do GitHub oficial do projeto, checksum conferido)
  instalado pelo Wine e aberto na área de trabalho, e o **Canva**
  aberto no navegador do sistema.
- **Limite honesto**: num PC/Codespaces x86_64 muitos .exe rodam;
  no UTM SE do iPad (ARM64) o .exe de PC ainda precisa de tradução
  de processador (box64/box86 ou Hangover), então é programa simples
  e mais lento. FIFA 14 não vem incluído (não temos o arquivo) e
  jogo pesado continua improvável no iPad.

## v8 — 2026-12-15

- **Cara de MacBook, não de experiência nerd**: desktop limpa, sem
  terminal na dock, nomes amigáveis, tudo suave e bem arredondado,
  semáforo nas janelas, barra superior e dock Liquid Glass com zoom.
- **Papel de parede aurora** (a foto que o Gustavo mandou) como
  padrão na área de trabalho e na tela de bloqueio, com relógio e
  usuário estilo Mac.
- Transições suaves de janela e Spotlight, mantendo o sistema leve.
- Pacote UTM SE novo: `computador-retro-utm-se-v8.zip`, máquina
  `ComputadorRetroV8.utm`, tela `ramfb`.

## v7 — 2026-12-15

- **Tudo mais refinado e leve**: instalação padrão sem duplicados
  (um navegador, a calculadora própria estilo Apple, um tema),
  serviços leves e visual Liquid Glass mais limpo, menos "Linux".
- **Ajustes com todas as seções do iPadOS 26**, em português:
  conta, Modo Avião, Wi-Fi, Bluetooth, Celular, Acesso Pessoal,
  Bateria, Geral, Acessibilidade, Aparência, Apple Pencil, Câmera,
  Central de Controle, Tela e Brilho, Tela de Início e Biblioteca,
  Multitarefa e Gestos, Busca, Siri e Inteligência, Papel de
  Parede, Notificações, Sons, Foco, Tempo de Uso, Face ID e Código,
  Privacidade e Segurança, Game Center e Modo Game, iCloud,
  Carteira e Apple Pay, App Store, Senhas, Apps, Memória Virtual,
  Desempenho e Modos e Atualizações.
- Funciona de verdade onde dá: Aparência Claro/Escuro, Liquid Glass
  Transparente/Tingido, Acessibilidade, brilho, papel de parede,
  notificações, foco, sons, multitarefa, memória virtual até 16 GB,
  modos Desempenho/Visual/Game e atualização pelo GitHub.
- O que não existe no Linux/UTM (Celular, Apple Pencil, Face ID,
  iCloud, Carteira/Apple Pay, Siri) aparece marcado como
  indisponível, sem fingir que funciona.
- Pacote UTM SE novo: `computador-retro-utm-se-v7.zip`, máquina
  `ComputadorRetroV7.utm`, tela `ramfb`.

## v6 — 2026-12-14

- **Atualização automática ao ligar**: toda vez que o PC liga e você
  entra, o sistema pesquisa o repositório `programacaogu/computador-retro`
  no GitHub, compara a versão e, se tiver versão mais recente, baixa e
  instala sozinho. Seus jogos e arquivos nunca são apagados.
- **Tela de Atualizações nos Ajustes**: liga/desliga a atualização
  automática, mostra a versão atual e a última verificação, e tem o
  botão "Verificar agora".
- Comando manual: `./atualizar-sistema.sh` (ou `--check` só para ver
  se tem versão nova).
- Semáforo clássico do MacBook nas janelas, página FIFA / Modo Game e
  memória virtual até 16 GB, vindos da v5.

## v5 — 2026-12-14

- Semáforo vermelho/amarelo/verde no canto das janelas, igual ao macOS.
- Página "FIFA / Modo Game" nos Ajustes e memória virtual até 16 GB.

## v4 — 2026-12-14

- Calculadora estilo Apple por dentro, ícones sem fundo preto, barra
  superior única com todos os botões dentro dela.
- Configuração Inicial: armazenamento, memória virtual e modos
  Mais desempenho / Mais visual / Modo Game.

## v3 — 2026-12-14

- Apps mais Apple, mais Liquid Glass, desempenho otimizado.

## v2 — 2026-12-14

- Papel de parede estilo Apple, dock Liquid Glass, ícones maiores e
  barra superior fina.

## v1 — 2026-12-14

- Sistema real com área de trabalho estilo iPad/Mac, Spotlight,
  emuladores, navegador, calculadora, lembretes e multi-tela.
