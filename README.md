# Computador Retro do Gustavo

Um computador Linux leve no GitHub Codespaces, feito para rodar emuladores
com pouca memória RAM, com memória virtual otimizada.

Meta de tamanho: um arquivo so, a imagem inteira do sistema, entre
1 gigabyte e 5 gigabytes de armazenamento. Nao e para ficar leve
demais: se sobrar espaco, entra o maximo de recursos possiveis ate
perto dos 5 GB. Nao e limite de RAM: RAM e a memoria de trabalho,
armazenamento e o espaco que a imagem ocupa. O scaling dos graficos
so liga se sobrar bastante RAM livre na hora de jogar.

Clique num jogo e ele abre no emulador certo: o arquivo `abrir-jogo`
reconhece a extensão e as associações em `associacoes/` ligam cada tipo
de arquivo ao emulador dele na área de trabalho.

## Area de trabalho estilo iPad e Mac (visual Liquid Glass v2)

Visual parecido com o iPad e o Mac, mais alegre e de vidro:

- Papel de parede padrao novo, original em estilo Apple: gradiente
  vibrante azul/turquesa/rosa com bolhas de vidro, gerado pelo
  `gerar-visual-liquid-glass.py` (nenhum arquivo da Apple copiado).
- Dock Liquid Glass translucida e flutuante embaixo no meio, cantos
  redondos, icones grandes de 68px com zoom ao passar o mouse.
- Barra superior fina, de 24px, translucida, com relogio e indicador
  de bateria.
- Icones da area de trabalho grandes, de 64px, tema Papirus e
  Materia claro.
- Navegador: Falkon (e Chromium/Firefox na instalacao completa).
  Safari nao existe no Linux.
- Calculadora, arquivos, editor de texto, terminal e configuracoes.
- Spotlight: busca rapida de aplicativos e arquivos com Ctrl+Espaco,
  pelo rofi arredondado com icones grandes.
- Varios idiomas: portugues do Brasil, ingles e espanhol.
- Bastante recurso, mas leve, para sobrar RAM para os jogos.

## Sistemas que rodam bem aqui

- NES, Super Nintendo, Game Boy, Game Boy Color, Game Boy Advance
- Nintendo 64, Nintendo DS
- PlayStation 1, Mega Drive, Dreamcast
- PSP e GameCube / Wii (depende do jogo)
- Programas de Windows (.exe) pelo Wine: em **Ajustes > Programas de
  Windows (.exe) > Instalar suporte a .exe** (ou `./instalar-exe.sh`);
  depois clique no .exe ou rode `./abrir-exe programa.exe`. Num
  PC/Codespaces x86_64 muitos rodam de verdade (provado com o
  instalador oficial do 7-Zip); no UTM SE do iPad (ARM64) o .exe
  de PC precisa de box64/Hangover, programa simples e mais lento.
  O Canva abre no navegador do sistema (canva.com).
- Android (.apk): pelo Waydroid ou emulador Android num Linux de verdade;
  dentro do Codespaces isso é limitado, porque ele não tem acesso ao
  kernel nem a virtualização completa

## O que não roda jogável no Codespaces

- PS3: fora do projeto, como o Gustavo pediu. Sem placa de vídeo e com
  pouca RAM, não roda jogável.
- Xbox 360: o instalador fica separado em `instalar-pesados.sh`, para um
  PC com placa de vídeo forte. No Codespaces não vai rodar jogável.
- Aplicativos de Mac: não rodam nativos fora do Mac.

## Gráficos e scaling

Se sobrar bastante memória RAM livre, o script `ajustar-graficos.sh`
aumenta a escala dos gráficos (upscaling). Se a RAM estiver apertada,
ele mantém a resolução original, que é o mais leve e rápido.

## Como usar

1. Abra este repositório no GitHub e clique em Code > Codespaces >
   Create codespace.
2. Espere o `setup.sh` instalar os emuladores.
3. Abra a área de trabalho pela porta 6080 (noVNC), ou use o terminal.
4. Coloque seus jogos nas pastas dentro de `jogos/`, cada sistema na sua.
5. Clique duas vezes num jogo na área de trabalho, ou rode:
   `./abrir-jogo jogos/snes/meu-jogo.sfc`

Este repositório não traz jogos nem BIOS. Use apenas cópias dos jogos
que você possui.

## Imagem construida em 2026-12-14 (computador-retro-1gb.zip)

Arquivo unico entre 1 GB e 5 GB de armazenamento, sem enchimento
falso: o tamanho vem do sistema real instalado dentro dele
(`sistema-rootfs.tar.gz`, Ubuntu 24.04 com os programas abaixo),
do projeto e das configuracoes do usuario (`home-gustavo/`).

Rodou de verdade em Xvfb 1280x800 e gerou 5 telas reais:
inicio, multitarefa, RetroArch, Spotlight (rofi) e recursos
(Falkon + calculadora).

Instalado e aberto no teste: XFCE com dock Plank embaixo, barra
em cima com relogio, Thunar, Mousepad, galculator, terminal,
rofi (Spotlight), Falkon (navegador; Safari nao existe no Linux),
RetroArch 1.18 em portugues e ScummVM.

Nucleos de emulador instalados: Nestopia (NES), Snes9x e
bsnes-mercury (SNES), Gambatte (Game Boy/Color), mGBA (GBA),
Genesis Plus GX (Mega Drive), Beetle PSX (PS1), DeSmuME (DS),
Beetle PCE Fast (PC Engine), Beetle VB (Virtual Boy) e
Beetle WonderSwan. Wine64 instalado para .exe (alguns programas
rodam, outros nao). Temas Arc/Materia, icones Papirus/Adwaita,
fontes Noto, idiomas portugues/ingles/espanhol, calendario,
lembretes, ARandR para multi-tela, earlyoom e zram-tools.

Limites honestos: PS3 fora do projeto; Xbox 360, Dolphin
(GameCube/Wii), PSP, N64 e Dreamcast nao tem nucleo neste
repositorio do Ubuntu 24.04 e ficam para a rota pesada em PC com
GPU; aplicativos de Mac nao rodam nativos; APK e limitado sem
virtualizacao completa; o indicador de bateria so aparece em
maquina com bateria (no Xvfb nao ha bateria); o Endeavour
(lembretes) fechou com erro no teste em Xvfb, o aplicativo
proprio em `apps/lembretes.py` continua no projeto.
GitHub/Codespaces: envio pendente da selecao de repositorios.

## v3 (2026-12-14): apps mais Apple, mais liquid, desempenho otimizado

Pedido do Gustavo: visual dos apps mais Apple, mais Liquid Glass e
otimizar o desempenho para aproveitar os cerca de 2 GB ao maximo,
dando a impressao de um sistema de 3 a 4 GB.

Visual v3:
- Icones squircle de vidro originais (gerados pelo
  `gerar-apps-liquid-glass.py`, sem copiar arte da Apple) para
  navegador, arquivos, calculadora, terminal, editor, jogos,
  lembretes, ajustes, calendario, fotos, musica, programas,
  multi-tela, documentos e ajuda, em 48/64/128/256px, tema de
  icones LiquidGlass com Papirus/Adwaita de reserva.
- Dock Liquid Glass translucida com icones de 72px e zoom de 160%,
  Spotlight (rofi) arredondado translucido com icones de 44px,
  barra superior fina de 24px, janelas/menus arredondados com
  sombra suave e transparencia leve do compositor (sem blur pesado).
- Quatro papeis de parede Liquid Glass originais (azul, rosa, verde
  e noite) em `Pictures/papeis-de-parede`, azul como padrao.
- Ajuda em portugues (`AJUDA-Computador-Retro.md`) na home e no projeto.

Desempenho v3 (`otimizar-desempenho.sh` + `aquecer-cache.sh`):
- Memoria virtual com zram (metade da RAM, zstd), swappiness baixa,
  earlyoom ligado: cabe mais app aberto sem travar.
- Servicos desnecessarios desligados (bluetooth, cups, ModemManager,
  avahi, whoopsie, apport), cache/documentos/manuais e idiomas alem
  de portugues/ingles/espanhol removidos para caber mais recurso.
- RetroArch em modo leve e de baixa latencia; scaling de graficos
  continua so se sobrar bastante RAM livre.
- Aquecimento de cache dos apps principais no login.

Medido de verdade em Xvfb 1280x800 nesta maquina (cache quente):
desktop (xfwm4+xfdesktop+painel+plank+xfsettingsd) usando cerca de
316 MiB de RAM residente; Arquivos, Editor e Calculadora abertos
juntos cerca de 101 MiB; abertura ate a janela aparecer: Arquivos
0,26s, Editor 0,43s, Calculadora 0,31s. A sequencia de partida do
teste levou 8,3s incluindo as esperas fixas do roteiro, entao nao e
tempo puro de boot. Nao e um sistema de 3-4 GB de verdade: e o
mesmo tamanho, com menos desperdicio e mais recurso util dentro.

Telas reais v3: inicio com dock de vidro e icones squircle,
multitarefa com Arquivos/Editor/Calculadora e Spotlight liquid.
GitHub/Codespaces continua pendente da selecao de repositorios.

## v4 (2026-12-14): mais Apple por dentro dos apps, menos Linux

Pedido do Gustavo: "mais Apple" era por dentro dos aplicativos, sem
o reflexo antigo; botoes todos dentro da barra de cima; tirar o
aspecto de PNG com fundo preto atras dos icones arredondados; visual
mais macOS e chique; configuracoes iniciais mostrando armazenamento,
escolha de memoria virtual e modo desempenho/visual/game.

- Calculadora nova estilo Apple: botoes redondos, operadores laranja,
  visor limpo, conta completa (`apps/calculadora.py`), padrao na dock,
  no Spotlight e na area de trabalho.
- Ajustes e Configuracao Inicial novos estilo macOS
  (`apps/ajustes.py`): armazenamento usado/livre com barra, RAM e
  memoria virtual atual, escolha de memoria virtual de 0,5/1/2/4 GB
  e modo Mais desempenho / Mais visual / Modo Game. Salva em
  `~/.config/computador-retro/config.json`; o modo aplica na hora
  (compositor e RetroArch, scaling so se sobrar bastante RAM) e a
  memoria virtual nova entra no proximo login. Na primeira vez, a
  Configuracao Inicial abre sozinha.
- Icones flat modernos sem reflexo, cantos 100% transparentes (sem
  fundo preto), gerados pelo `gerar-visual-v4.py`.
- Barra superior unica estilo menu bar do macOS, clara e fina, com
  todos os botoes dentro dela: menu, Spotlight, Ajustes, bateria e
  relogio em uma linha so.
- Pagina inicial do navegador e ajuda no mesmo visual claro e chic.

## v5 (2026-12-14): semaforo do MacBook + FIFA com 2 GB de RAM

- Semaforo classico do MacBook/macOS em todas as janelas: botoes
  redondos vermelho (fechar), amarelo (minimizar) e verde
  (maximizar) no canto superior esquerdo, simbolos no hover e cinza
  na janela inativa. Tema XFWM original LiquidGlass gerado pelo
  `gerar-semaforo-v5.py`, layout `CHM|` (close/hide/maximize a
  esquerda). Calculadora, Ajustes e Lembretes usam a mesma moldura.
- Pagina "FIFA no Modo Game" nos Ajustes (`apps/ajustes.py --fifa`),
  com requisitos verificados: com 2 GB de RAM e 4 GB de VRAM, o
  FIFA mais recente que abre oficialmente e o FIFA 14 (2 GB RAM,
  256 MB de video); a VRAM sobra, o gargalo e a RAM. FIFA 15/16
  pedem 4 GB de RAM (com memoria virtual, so tentativa no baixo,
  com engasgos); FIFA 17-20 e EA FC 24/25 pedem 8 GB de RAM, e o
  FC pede exatamente 4 GB de VRAM (GTX 1050 Ti/RX 570) e 100 GB de
  armazenamento. Nenhum jogo incluido.
- Memoria virtual nos Ajustes agora vai de 0,5 a 16 GB
  (0,5/1/2/4/8/16). Com 2 GB de RAM + 8 GB virtual = 10 GB no
  papel, cabe no requisito de 8 GB do FIFA 17-20 e do FC 24/25 em
  capacidade, mas virtual e bem mais lenta que RAM real: abrir e
  possivel, jogar liso nao e garantido; FIFA 16 no baixo e o alvo
  realista, FIFA 17/18 720p baixo e tentativa, FC pede CPU forte,
  DirectX 12 e 100 GB. Com 16 GB virtual = 18 GB de capacidade,
  ocupando disco; ponto ideal 4-8 GB.

## v6 (2026-12-14): atualizacao automatica pelo GitHub

- Repositorio: `programacaogu/computador-retro` no GitHub. A versao
  atual fica em `version.json` (6.0.0) e as novidades em
  `CHANGELOG.md`.
- Toda vez que o PC liga e o Gustavo entra, o sistema pesquisa o
  repositorio, compara a versao e, se tiver versao mais recente,
  baixa e instala sozinho (`atualizar-sistema.sh --ao-ligar`, via
  autostart e servico systemd do usuario com timer diario).
- Ajustes > Atualizacoes: liga/desliga a atualizacao automatica,
  mostra a versao atual e a ultima verificacao, e tem o botao
  "Verificar agora". Manual: `./atualizar-sistema.sh` ou `--check`.
- A atualizacao troca os arquivos do projeto/apps/configuracoes e
  faz backup da versao anterior; jogos e arquivos do usuario nunca
  sao apagados. Sem internet, desiste em silencio e tenta de novo
  na proxima vez que ligar.
- Repositorio publico funciona sem senha. Se for privado, precisa
  de um token somente leitura em
  `~/.config/computador-retro/github-token` (permissao 600); nenhum
  token vem embutido. O sistema inteiro (rootfs de ~2 GB) nao vai
  para o GitHub: la ficam o codigo e as configuracoes, e uma versao
  nova completa pode ir como asset de release.

## v7 — refinado, leve e Ajustes estilo iPadOS 26

- Ajustes com todas as seções do iPadOS 26 em português, adaptadas
  ao Linux/UTM: o que funciona aplica de verdade (Aparência
  Claro/Escuro, Liquid Glass Transparente/Tingido, Acessibilidade,
  Tela e Brilho, Papel de Parede, Notificações, Sons, Foco,
  Multitarefa e Gestos, Busca/Spotlight, Memória Virtual até
  16 GB, modos Desempenho/Visual/Game, Atualizações pelo GitHub);
  o que não existe aqui (Celular, Apple Pencil, Face ID, iCloud,
  Carteira/Apple Pay, Siri, saúde da bateria) nem aparece no menu
  desde a v9.3 — Ajustes só mostra o que funciona de verdade, com
  sliders/switches/segmentados em Liquid Glass.
- Instalação padrão mais leve: sem navegador/calculadora/tema
  duplicados; pesados ficam no `instalar-pesados.sh`.
- UTM SE: use `computador-retro-utm-se-v7.zip` (máquina
  `ComputadorRetroV7.utm`, tela `ramfb`) e apague a VM antiga
  Computador Retro/ComputadorRetro2 e os zips corrigido/corrigido2.

## v9 — apps padrão estilo MacBook, dock escondida e Muse

Apps padrão na dock, na Biblioteca de Aplicativos e no Spotlight: Notas, Lembretes,
Atalhos, Spotify, Configurações, Arquivos, Calculadora, Calendário,
Câmera, ChatGPT, Galeria, Gmail, Games (RetroArch), Maps, Relógio,
Firefox (oficial, sem snap), Clima, Telefone, Traduzir, YouTube,
Terminal, Unity, Canva e Muse. Nativos do sistema onde faz sentido;
Spotify/ChatGPT/Gmail/Maps/YouTube/Canva como app web oficial em
janela própria, sem login automático. A dock só aparece com o mouse
bem embaixo da tela e o ponteiro é estilo MacBook (MacCursor).

**Muse** é o agente do Spotlight, leve e grátis, configurável ao
ligar: offline (abre apps, calcula, pesquisa, lembretes), nuvem
grátis com a sua chave (Groq/Gemini/OpenRouter) ou modelo local
leve via Ollama. Telefone não tem chip no UTM SE (chamadas pela
internet), a câmera não é passada pra VM e o Unity Hub instala sob
pedido por ser grande.


## v10: Ilha Dinâmica e AirDrop

- **Ilha Dinâmica**: pílula preta no topo da tela que expande para
  notificação, música, timer, atualização, Muse pensando e
  progresso do AirDrop. Para **desativar** ou mudar tamanho/posição:
  **Ajustes > Ilha Dinâmica**.
- **AirDrop**: o AirDrop nativo da Apple é fechado e não conversa
  com Linux/UTM. Aqui ele funciona pelo **LocalSend** (gratuito na
  App Store): mesmo Wi-Fi, abra o app AirDrop aqui e o LocalSend no
  iPhone/iPad, escolha o arquivo e envie — ou receba, os arquivos
  chegam em `Downloads/AirDrop`.

## v10.3 — Tudo MacBook

Sem faixa branca no topo (barra de vidro escuro transparente), Dock Liquid Glass aberta na tela inicial sem reflexo retrô, janelas com semáforo e pontas bem arredondadas, Finder, Notas, Calculadora, Lembretes, Calendário, Relógio, Ajustes, Biblioteca, Launcher de ícones personalizados, Spotlight igual ao original da Apple (cartão de vidro transparente flutuando na lateral, busca em pílula), Ilha Dinâmica menor, só preta e bem redondinha (sem câmera, sem relógio) onde ficava a faixa, tela de bloqueio separada da tela de senha só com números e teclado numérico redondinho — tudo na mesma linguagem MacBook, ícones originais e sem rótulos de sistema antigo.
