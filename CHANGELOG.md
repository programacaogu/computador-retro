# Novidades do Computador Retrô

## v10.8 — 2026-12-16

Pedidos do Gustavo: ferramenta no GitHub pra trocar de IA quando o
crédito acabar (foco em IA na nuvem), e Skydive por voz ("eu só
falo e ele responde"):

- **Fila de IAs na nuvem** (`apps/ias_nuvem.py`, padrão do
  **LiteLLM** — github.com/BerriAI/litellm, núcleo MIT — sem usar o
  pacote: ele é pesado pra UTM e teve incidentes de supply-chain no
  PyPI em 2026; aqui são ~150 linhas só com biblioteca padrão).
  Configurar Muse virou a tela **IAs na nuvem do Muse**: Groq,
  Gemini, OpenRouter (:free), SambaNova, Mistral e Cerebras, cada
  um com selo "nuvem gratuita", nota do plano grátis, botão
  **Pegar chave grátis** (link oficial) e Subir/Descer pra ordem de
  prioridade. Chaves só neste computador, nunca exportadas. Se uma
  retorna sem crédito/quota (429/402), chave recusada ou erro, troca
  pra próxima sozinho e avisa: "Crédito do Groq acabou, troquei pra
  Gemini." Mesmo motor no **Spotlight e no Skydive**; local/offline
  só como último recurso. Só chaves próprias dele, nada de conta de
  terceiro.
- **Skydive por voz de verdade** (`apps/voz.py`): botão **Voz** liga
  a conversa mãos-livres — ouve, transcreve (Whisper via Groq ou
  Gemini na nuvem com a mesma troca de IA, ou **Vosk local** em
  português, offline), entende número falado ("duzentos e cinquenta
  mais dez por cento" vira 250 + 10%), executa e **responde
  falando** (**Piper local pt-BR**), em loop até apertar **Parar**.
  `instalar-voz.sh` baixa os modelos locais (~52 MB + ~63 MB).
- **Limite honesto do microfone**: no UTM SE, o microfone do iPad
  pode não passar pra máquina virtual (não confirmado no aparelho
  dele; UTM SE nem suporta USB). Se não passar, o Skydive avisa na
  tela e aceita texto — ou ele manda áudio no WhatsApp pro Muse.

## v10.7 — 2026-12-16

Pedido do Gustavo: "otimiza e abre o chat do Macbook para usar o
skydive" (o Skydive oficial é o modo novo do app ChatGPT para
macOS — vê a tela, ouve a voz e clica/digita nos apps; só Mac,
planos Pro/Business Premium, macOS 26+ — e não roda aqui, porque
este sistema não é macOS; nada de fingir que roda nem burlar
login/plano):

- **Modo Skydive próprio** (`apps/skydive.py`, na Dock, na
  Biblioteca e pedindo "skydive" no Spotlight): pílula flutuante
  de vidro redondinha, sem emoji e sem reflexo retrô, com
  indicador **"Vendo a tela"** e miniatura real da tela
  atualizada, campo de texto, botão de voz (avisa honestamente
  quando não há microfone/reconhecedor e aceita texto) e o Muse
  **executando no desktop de verdade** (`agente.executar_skydive`):
  abre apps, clica, digita e navega entre janelas com xdotool,
  mostrando cada passo ao vivo, com **botão Parar** e
  **confirmação antes de apagar/instalar/enviar**. Ex.: "abre a
  calculadora e calcula 250 + 10%" digita a conta na Calculadora
  e mostra 275.
- **ChatGPT otimizado**: janela leve que abre na hora, com botão
  **Ativar Modo Skydive** e abertura do ChatGPT na web com a
  conta do Gustavo, sem login falso.
- **Otimização do chat/agente**: índice de arquivos em cache no
  Spotlight (filtrar em memória em vez de varrer o disco a cada
  tecla; medido com 2.000 arquivos: 7,8 ms varrendo para
  0,08 ms em cache), config do Muse em cache por mtime, motor
  do agente carregado em thread e passos em streaming sem travar
  a pílula (abertura do chat ~0,1 s medida).
- **Calculadora**: digitar pelo teclado agora acende o botão
  apertado igual ao clique, como no MacBook; ⌫/Delete apagam sem
  deixar "-" solto no visor e o topo não mostra mais "Histórico"
  duplicado.

## v10.6 — 2026-12-16

- **Lembretes**: as setas **↑/↓** movem a seleção pela lista
  (destacada em azul clarinho) e **Espaço** conclui/reabre o
  lembrete selecionado, igual aos Lembretes do MacBook.

Correções pedidas pelo Gustavo depois do vídeo da v10.5
(e, na mesma rodada, "tira todos os emojis dos menus": barra de
menus, menus contextuais, sidebar dos Ajustes, Biblioteca,
Spotlight, Launcher e menus dos apps sem nenhum emoji — só texto
limpo, inicial desenhada ou ícone original)
("a senha so pode numeros, a ilha dinamica tem q ser mais
redondinha, a dock e as janelas tambem, o spotlight n ta parecido
com o original"):

- **Senha só pode números**: a tela de senha (separada da de
  bloqueio) aceita só dígitos 0-9 — letra não entra digitando nem
  colando — mostrada em pontinhos, com **teclado numérico
  redondinho estilo iPhone** para clicar (⌫ apaga, ✓ entra).
  Ajustes > Código de Bloqueio também só números.
- **Ilha Dinâmica mais redondinha**: pílula menor e mais alta em
  relação à largura, pontas em semicírculo perfeito (raio = metade
  da altura, desenhado com arcos de verdade e recorte da janela
  consertado), só preta, sem câmera, sem relógio, no topo onde
  ficava a faixa branca. Expandida também bem arredondada.
- **Dock e janelas mais redondinhas**: raio da Dock corrigido
  (46 estourava a altura e o Plank desenhava quadrado; agora 30,
  quase metade da altura, arredonda de verdade), moldura das
  janelas com cantos recortados em raio 20/18, cartões, menus,
  linhas e notificações com raio maior. Sem reflexo retrô.
- **Spotlight igual ao original da Apple**: cartão de vidro
  transparente Liquid Glass flutuando encostado na lateral (com
  margem, altura acompanhando os resultados), busca em pílula com
  lupa à esquerda e placeholder "Buscar", resultados em lista
  limpa agrupados por categoria (Aplicativos/Arquivos/Ações do
  Muse), ícone à esquerda, seleção azul suave arredondada,
  separadores finos — sem título, sem selo e sem rodapé de
  atalhos. Conta digitada mostra o resultado, Enter copia;
  "calculadora" + Enter abre a Calculadora.

## v10.5 — 2026-12-16

Correções pedidas pelo Gustavo depois do vídeo das 14:00:

- **Arquivos/Finder**: ganhou o botão **avançar (›)** ao lado do
  voltar, igual ao Finder do MacBook — a seta sem destino fica
  **cinza clarinha** e a com destino fica escura e clicável.
  Atalhos **Cmd+[ / Cmd+]** (e Alt+←/→) também voltam e avançam.

- **Sem reflexos retrô**: tirado o gloss/brilho de macOS antigo de
  cartões, switches, sliders, segmentados, botões, Dock (sem glow),
  menus e notificações. Liquid Glass moderno e limpo; ícones de
  terceiros continuam os originais, sem efeito por cima.
- **Pontas mais arredondadas**: Dock, cartões, Biblioteca,
  Spotlight, menus, linhas e notificações com raio maior.
- **Sem a faixa branca do topo**: a barra de menus virou vidro
  escuro transparente sobre a aurora, texto branco.
- **Ilha Dinâmica menor e só preta**: sem ícone/círculo de câmera,
  sem relógio, bem no topo onde ficava a faixa branca. Continua
  desativável em Ajustes > Ilha Dinâmica.
- **Spotlight transparente em Liquid Glass**: a aurora aparece
  através do painel lateral, cantos bem arredondados.
- **Bloqueio separado da senha**: primeiro a tela de bloqueio
  (data/relógio/widgets); clique/Enter desliza para a tela de
  senha separada (avatar, nome, campo). Esc volta.
- **Nova aba Launcher**: ícones personalizados do Gustavo —
  adicionar atalho (nome + comando/arquivo), trocar o ícone por
  uma imagem dele, remover, reordenar, pôr na Dock; os atalhos
  também aparecem na busca do Spotlight. Vem com o exemplo PES27.
- **Google Play Services**: o instalador Android agora usa a
  imagem **GAPPS oficial do Waydroid** (Play Services + Play
  Store), com botão em Ajustes > Apps Android (.apk) e na tela
  Android. Sendo sincero: neste ambiente de teste não há kernel
  binder, então não deu para provar rodando aqui nem no UTM SE;
  o instalador está pronto e avisa o estado real.

## v10.4 — 2026-12-16

- **Lembretes**: ganhou **busca em pílula** no topo da lateral,
  igual aos Lembretes do macOS — filtra enquanto digita, **sem
  acento** ("reuniao" acha "Reunião com a Cássia"), procurando em
  **todas as listas**, com título "Busca", contagem de resultados
  e **Esc** pra limpar.
- **Calculadora**: o **%** agora é igual ao da Calculadora do
  macOS — com **+ ou − pendente**, é porcentagem do valor base
  (**250 + 10 % = 275**; antes dava 250,1). Sozinho ou com ×/÷,
  continua sendo só dividir por 100.
- **Arquivos/Finder**: a coluna **Data de Modificação** agora
  fala igual à do Finder do MacBook — **"Hoje às 12:31"**,
  **"Ontem às 12:31"** e, mais antigo, **"9 de dez de 2026 às
  18:04"** — em vez da data seca "16/12/2026".
- **Calendário**: dia com mais de 2 eventos agora mostra
  **"+N mais"** em cinza embaixo das pílulas, igual ao Calendário
  do MacBook — antes os eventos além do segundo simplesmente
  sumiam da célula, sem nenhum aviso.
- **Spotlight lateral**: digitar uma conta (ex.: **125 + 375**)
  mostra o **resultado direto na busca** ("= 500"), igual ao
  Spotlight do MacBook, e **Enter copia o resultado**.
- **Notas**: o editor ganhou **negrito, itálico e sublinhado**,
  igual às Notas do macOS — botões **B / I / U** na barra de cima
  e atalhos **Ctrl+B / Ctrl+I / Ctrl+U** no trecho selecionado
  (ou na palavra do cursor). Apertar de novo tira a formatação,
  os três combinam e ficam **salvos junto da nota**, então
  continuam lá ao fechar e reabrir.
- **Calculadora**: apertar **"=" de novo repete a última conta**
  sobre o resultado, igual à Calculadora do macOS — 125 + 375 =
  500, "=" de novo vira **875** (500 + 375), e assim por diante.
  O **AC** limpa a repetição.
- **Arquivos/Finder**: os **cabeçalhos das colunas** agora são
  clicáveis, igual ao Finder do macOS — clicar em **Nome, Data de
  Modificação, Tamanho ou Tipo** ordena a lista por aquela coluna
  (pastas sempre primeiro, nome sem acento), a coluna ativa ganha a
  setinha **▲/▼** e clicar de novo inverte a ordem.
- **Lembretes**: o subtítulo agora acerta o **singular/plural**,
  igual ao macOS — "1 pendente · 1 concluído" em vez de
  "1 pendentes · 1 concluídos".
- **Notas**: o editor ganhou **rodapé com contagem ao vivo** no
  canto inferior direito, estilo MacBook — "12 palavras · 80
  caracteres" — que atualiza enquanto você digita, ao abrir outra
  nota e ao apagar.
- **Biblioteca de Aplicativos**: a busca agora é **sem acento**,
  igual à do MacBook — digitar "camera" acha **Câmera**,
  "configuracoes" acha **Configurações** e "utilitarios" lista a
  categoria inteira. O topo dos resultados mostra a contagem
  ("Resultados · 1 aplicativo") e **Enter abre o primeiro
  resultado**.
- **Terminal**: igual ao Terminal do macOS — janela centralizada de
  **vidro escuro** com **semáforo**, título "usuário — -bash — 80×24",
  linha **"Last login:"** com a hora real e prompt no formato do
  MacBook. Os comandos rodam **de verdade** (cd, clear, exit,
  histórico com ↑/↓ e Ctrl+L), sem o terminal cru de antes.
- **AirDrop**: janela centralizada com **semáforo**, **radar**
  desenhado no topo (anéis azuis, como o ícone do AirDrop),
  **pílula de estado real** (verde = visível no Wi-Fi, cinza =
  pausado) e a pausa agora **desliga o servidor de verdade** —
  antes só mudava o rótulo. A lista de aparelhos mostra
  "Procurando…" / "Nenhum aparelho por perto ainda" em vez de
  ficar em branco, e o tamanho do arquivo escolhido aparece em
  KB/MB/GB.
- **Unity**: janela centralizada com **semáforo**, ícone original,
  **pílula de estado real** (instalado ou ainda não, conferido no
  disco) e linhas de informação estilo Ajustes (tamanho do Hub e
  do editor em MB/GB, onde roda melhor, conta grátis).
- **Atalhos**: igual ao app Atalhos do macOS — janela centralizada
  com **semáforo**, **busca em pílula** que filtra de verdade e
  **cartões coloridos arredondados** com ícone e botão ▶; um clique
  no cartão executa e o rodapé confirma "Executando…".
- **Telefone**: janela centralizada com **semáforo**, teclado
  circular estilo iPhone com **letras** (2 ABC, 3 DEF…), número
  **formatado no padrão brasileiro** enquanto digita
  ((11) 98765-4321), apagar ⌫ que acende só com número digitado e
  botão verde de chamada. Sem fingir chip: o aviso explica que no
  UTM SE não há ligação comum e o botão verde chama **pela
  internet** (WhatsApp), com Telegram ao lado.
- **Câmera**: janela escura estilo **Photo Booth/FaceTime** do
  macOS, com **semáforo**, visor grande arredondado com cantos de
  enquadramento, modos **Foto/Vídeo**, botão de captura e atalho
  para a **Galeria**. Sem câmera, ela avisa honestamente que o
  UTM SE não repassa a câmera do iPad, sem fingir prévia ao vivo.
- **Galeria**: igual ao app **Fotos** do macOS — lateral com
  **semáforo** e filtros reais (**Biblioteca / Papéis de parede /
  Recentes**, com contadores), **grade de miniaturas quadradas**
  recortadas no centro sem distorcer, contador de fotos no topo,
  janela centralizada e foto repetida aparecendo uma vez só.
- **Traduzir**: janela centralizada com **semáforo**, pílulas de
  idioma clicáveis com botão **⇄** no meio (troca os idiomas e os
  textos), **dois painéis lado a lado** (original | tradução),
  contador de caracteres, **Limpar/Copiar** e tradução automática
  enquanto digita — igual ao app Tradução do macOS.
- **Relógio Mundial**: cada cidade mostra **"Hoje, +3h"** (ou
  "Ontem/Amanhã") embaixo do nome, igual ao macOS, calculado com os
  **fusos reais** de cada cidade (horário de verão incluso), e a
  janela abre **centralizada com o semáforo** no topo.
- **Arquivos/Finder**: a lista ganhou **cabeçalho de colunas**
  (Nome | Data de Modificação | Tamanho | Tipo), **linhas
  alternadas** clarinhas, **seleção azul cheia** com texto branco
  e rodapé centralizado com itens e espaço livre — igual à lista
  do Finder do macOS. Tamanhos nunca aparecem em bytes (mínimo
  1 KB).
- **Lembretes**: cada item mostra a **data embaixo do texto**
  ("hoje às 14:00", "amanhã às 09:30"), **vermelha quando já
  passou** e o lembrete continua pendente, e o concluído fica
  **cinza e riscado** — igual ao macOS. A janela ganhou o
  **semáforo no topo da lateral** e abre centralizada.
- **Notas**: o topo do editor mostra a **data completa centralizada**
  (ex.: "16 de dezembro de 2026 às 04:52"), igual ao macOS, e ela se
  atualiza sozinha a cada salvamento automático.
- **Revisão fina, sem pressa**: Dock Liquid Glass mais clara, na
  ordem de MacBook (Arquivos primeiro) e com zoom delicado; Ilha
  Dinâmica menor, abaixo da barra de menus, câmera sempre visível
  e **sem relógio**; Spotlight lateral limpo, só "Buscar";
  barra de menus sem linha dupla; tela de bloqueio **sem widget
  placeholder** e senha que não sai com clique.
- **Relógio de demonstração**: para gravar vídeo, o sistema pode
  mostrar um horário fixo (ex.: **14:00**) na barra de menus, na
  tela de bloqueio, no app Relógio e nos Ajustes.

## v10.3 — 2026-12-16

- **Tudo MacBook**: nenhuma superfície ficou de fora. **Barra de
  menus** translúcida no topo igual à do macOS (menus do sistema,
  Finder, Arquivo, Editar, Exibir, Janela, Ajuda; Wi-Fi, bateria,
  busca e data/hora à direita) e o painel antigo escondido.
- **Menus de contexto, diálogos, notificações, barras de rolagem**
  finas, campos de busca, botões, abas, listas e interruptores em
  **vidro arredondado** em todo o sistema (`apps/macbook.py` +
  tema visual completo), com animações suaves de entrada.
- **Finder/Arquivos, Notas, Calculadora, Lembretes, Calendário,
  Relógio, Ajustes, Biblioteca de Aplicativos, Spotlight lateral,
  Ilha Dinâmica** (só o círculo da câmera, sem relógio), **tela de
  bloqueio** e **tela de entrada com senha** — todos na mesma
  linguagem: fonte, espaçamentos, cartões e semáforo de MacBook.
- **Dock Liquid Glass aberta na tela inicial**, janelas
  arredondadas com semáforo 🔴🟡🟢, ícones originais dos apps e
  ponteiro estilo MacBook, como já estava.
- **Sem rótulos com cara de sistema antigo** nas telas: nada de
  nome de gerenciador antigo ou de "versão pra outro sistema" —
  só os nomes que você conhece do MacBook.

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
