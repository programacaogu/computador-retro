# Ajuda do Computador Retrô

Um sistema completo, visual estilo iPad/Mac com Liquid Glass, feito para
aproveitar ao máximo cerca de 2 GB e parecer um sistema de 3 a 4 GB.

## O que tem

- **Dock de vidro** embaixo, com ícones grandes: navegador, arquivos,
  calculadora, editor, jogos, lembretes, calendário e ajustes.
- **Spotlight**: aperte Ctrl+Espaço — painel escorado na lateral da tela, busca apps e arquivos, e o Muse agente faz tarefas sozinho com plano em etapas. Esc fecha.
- **Exportar configurações**: Ajustes > Exportar Configurações salva tudo num arquivo só (sem senhas nem chaves). Configure do seu jeito, exporte e mande aqui pra virar o padrão.
- **Tela de bloqueio**: Ajustes > Tela de Bloqueio personaliza relógio, widgets, nome, foto e fundo, com prévia.
- **Barra de cima fina**, com relógio e indicador de bateria.
- **Emuladores**: NES, SNES, Game Boy, Game Boy Color, GBA, Mega Drive,
  PS1, Nintendo DS, PC Engine, Virtual Boy e WonderSwan, pelo RetroArch.
  Coloque seus jogos nas pastas de `jogos/` e clique neles: eles abrem
  direto no emulador certo. Nenhum jogo ou BIOS vem incluído.
- **Programas do dia a dia**: navegador, arquivos, calculadora, editor de
  texto, fotos, calendário, lembretes, documentos e terminal.
- **Programas de Windows (.exe)**: em **Ajustes > Programas de
  Windows (.exe)** toque em **Instalar suporte a .exe** (instala o
  Wine; precisa de internet e leva alguns minutos). Depois clique
  num `.exe` ou rode `./abrir-exe programa.exe`. Num PC/Codespaces
  x86_64 muitos programas rodam de verdade — foi provado instalando
  e abrindo o 7-Zip oficial. No UTM SE do iPad (ARM64) o `.exe`
  de PC ainda precisa de tradução de processador (box64/Hangover):
  programa simples, mais lento; jogo pesado tipo FIFA não vem
  incluído e continua improvável no iPad.
- **Canva**: abre no navegador do sistema, em canva.com (botão em
  Ajustes > Programas de Windows (.exe)). Entre com sua conta para
  ver seus designs.
- **Multi-tela**: ligue uma segunda tela ou tela externa e arrume pelo
  aplicativo Multi-tela, estendida ou espelhada.
- **Papeis de parede**: quatro opções Liquid Glass em `Pictures/papeis-de-parede`.
- **Idiomas**: português do Brasil, inglês e espanhol.

## Desempenho

- Memória virtual otimizada com zram: cabe mais aplicativo aberto sem travar.
- Serviços que não precisa ficar ligados ficam desligados.
- O scaling dos gráficos dos jogos só liga se sobrar bastante RAM livre.
- `otimizar-desempenho.sh` reaplica os ajustes; `aquecer-cache.sh` deixa a
  primeira abertura dos aplicativos mais rápida.

## Limites honestos

- **Semáforo do MacBook**: todas as janelas têm os botões redondos
  vermelho (fechar), amarelo (minimizar) e verde (maximizar) no canto
  superior esquerdo; ao passar o mouse aparecem os símbolos, e na
  janela inativa eles ficam cinza, igual ao macOS.

- Safari não existe no Linux: o navegador é o Falkon.
- PS3 não roda aqui. Xbox 360, Dolphin e emuladores pesados pedem um PC
  com placa de vídeo forte.
- Aplicativos de Mac não rodam nativos fora do Mac.
- APK de Android é limitado sem virtualização completa.

## FIFA com 2 GB de RAM e 4 GB de VRAM

O mais recente que abre oficialmente é o **FIFA 14** (mínimo: 2 GB de
RAM e 256 MB de vídeo). Os 4 GB de VRAM sobram; o gargalo é a RAM.
FIFA 15/16 pedem 4 GB de RAM: com 2 GB + 4 GB de memória virtual,
talvez abram no baixo, com engasgos, sem garantia. FIFA 17 a 20 e
EA Sports FC 24/25 pedem 8 GB de RAM (o FC pede exatamente 4 GB de
VRAM, GTX 1050 Ti / RX 570, e 100 GB de armazenamento). Com 4 GB de
RAM, FIFA 16; com 8 GB de RAM e placa de 4 GB nesse nível, até o
FC 24/25 no mínimo. Nenhum jogo vem incluído. Detalhes em
Ajustes > FIFA no Modo Game.

Memória virtual nos Ajustes: 0,5 / 1 / 2 / 4 / 8 / 16 GB. Com
2 GB de RAM + 8 GB virtual são 10 GB no papel, o que cabe no
requisito de 8 GB do FIFA 17 a 20 e do FC 24/25 em capacidade, mas
memória virtual é bem mais lenta que RAM de verdade: abrir é
possível, jogar liso não é garantido. Alvo realista com 2 GB de
RAM: FIFA 16 no baixo; FIFA 17/18 no baixo em 720p é tentativa;
FC 24/25 ainda pede processador forte, DirectX 12 e 100 GB.
Com 16 GB virtual são 18 GB de capacidade total, ocupando espaço
em disco; o ponto ideal é 4 a 8 GB.

## Atualização automática

Toda vez que você ligar o PC e entrar, o sistema pesquisa o
repositório `programacaogu/computador-retro` no GitHub e, se tiver
versão mais recente, baixa e instala sozinho. Seus jogos e arquivos
nunca são apagados, e sem internet ele só tenta de novo na próxima
vez que ligar.

Em **Ajustes > Atualizações** você pode desligar a atualização
automática, ver a versão atual e tocar em **Verificar agora**.

## Apps padrão e Muse (v9)

A dock fica escondida: encoste o mouse bem embaixo da tela pra ela
aparecer. O primeiro ícone da dock abre a **Biblioteca de Aplicativos**, com os apps organizados por categoria e busca no topo.
Spotify, ChatGPT, Gmail, Maps, YouTube e Canva abrem em janela
própria, sem barra de navegador; você entra com a sua conta.
Notas, Calendário, Relógio, Clima, Traduzir, Galeria, Atalhos e
Telefone são apps do próprio sistema. O Firefox é o oficial.

**Muse** é o agente do Spotlight: peça "abre o Spotify",
"quanto é 15 x 4", "pesquisa receita de bolo" ou
"me lembra de imprimir o chaveiro". Em **Configurar Muse** você
escolhe offline (já funciona), nuvem grátis com a sua chave
(Groq/Gemini/OpenRouter) ou modelo local leve.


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
