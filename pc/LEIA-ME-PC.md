# Computador Retrô para PC — passo a passo seguro

Este pacote instala o Computador Retrô **de verdade no PC** (nativo,
sem emulação): a tela estilo MacBook com Dock de vidro, Ilha
Dinâmica, barra de menus, tela inicial e Spotlight, rodando como
camada sobre o **Linux Mint XFCE** (que é base Ubuntu — a mesma base
que o Bambu Studio para Linux espera, então os dois convivem no
mesmo sistema).

Ele **não** substitui a sessão do Mint e **não** apaga o desktop
normal: se algo der errado, o Mint continua lá embaixo como saída de
emergência, e tem desinstalador que restaura tudo.

## Requisitos, sem enrolação

- PC x86_64 (o seu Core i3 serve; sem placa de vídeo dedicada tudo
  bem, o vídeo integrado aguenta a tela).
- **Alvo: 8 GB de RAM + SSD.** Com os 2 GB atuais vai ficar pesado e
  pode travar, principalmente junto com o Bambu Studio. Dá pra
  instalar antes do upgrade só pra conhecer, mas a experiência de
  verdade é depois dos 8 GB.
- Linux Mint XFCE instalado (passo 2) e internet na instalação, pra
  baixar as dependências.

## Passo 1 — Testar o Mint pelo pendrive, SEM instalar

1. Num pendrive de 8 GB ou mais, grave o Linux Mint XFCE pelo seu
   notebook, com o Rufus ou o Ventoy, usando a imagem oficial do
   site do Linux Mint (linuxmint.com, edição XFCE).
2. Espete o pendrive no PC parado e ligue apertando a tecla de boot
   (geralmente F12, F8 ou Esc — depende do modelo).
3. Escolha o pendrive e a opção de **testar sem instalar**
   ("Start Linux Mint" no menu do pendrive já entra no modo teste).
4. Confira: abriu a área de trabalho? Tem rede (cabo ou Wi-Fi)?
   Som? A resolução da tela ficou certa?
5. Se travar ou não reconhecer algo importante, desligue, tire o
   pendrive e o PC volta **exatamente** como estava — o modo teste
   não mexe no disco. Não compre RAM/SSD antes desse teste passar.

Com 2 GB o modo teste roda devagar; isso é esperado. O teste é só
pra confirmar que o PC liga bem no Linux.

## Passo 2 — Depois do upgrade (8 GB + SSD), instalar o Mint

1. Com a RAM e o SSD já colocados, ligue pelo pendrive de novo.
2. Na área de trabalho do modo teste, clique em **Instalar o Linux
   Mint** e siga o instalador.
3. **Atenção na tela de disco:** se você quer manter o Windows 7,
   escolha instalar **ao lado** dele (dual boot). Se o SSD é novo e
   vazio, pode usar o disco inteiro do SSD. Nunca escolha apagar um
   disco que tenha arquivos que você quer guardar sem ter cópia.
4. Termine, reinicie sem o pendrive e entre na sua conta nova.
5. Abra o Gerenciador de Atualizações do Mint e instale as
   atualizações que ele oferecer. Reinicie se ele pedir.

## Passo 3 — Instalar o Computador Retrô

1. Copie o arquivo `computador-retro-pc-v3.zip` para o PC (pendrive,
   rede, do jeito que der) e descompacte na sua pasta pessoal.
2. Abra um terminal dentro da pasta descompactada
   `computador-retro-pc-v3` (botão direito → Abrir terminal aqui).
3. Se quiser ver antes o que ele faria, sem mexer em nada:

   ```
   ./instalar-pc.sh --dry-run
   ```

4. Pra instalar de verdade (vai pedir sua senha uma vez, pras
   dependências):

   ```
   ./instalar-pc.sh
   ```

5. Saia e entre de novo na sua conta, ou reinicie. A tela do
   Computador Retrô abre sozinha sobre o Mint. Pra abrir sem
   reiniciar: `~/computador-retro/pc/abrir-computador-retro.sh`
   (também fica um ícone "Computador Retrô" no menu).

O instalador é idempotente: rodar de novo só atualiza os arquivos,
não duplica nada e não apaga seus jogos nem suas configurações.
Ele faz backup das configurações alteradas em
`~/.config/computador-retro/backup-pc-v1/` antes de mexer.

## Passo 4 — Bambu Studio oficial junto

O Bambu Studio para Linux pede Ubuntu 20.04 ou mais novo, mínimo
4 GB e 8 GB recomendado, e OpenGL 2.0 — o Mint XFCE atende e seu
i3 também, mesmo sem placa de vídeo dedicada.

Este pacote instala o Bambu de verdade, da fonte oficial: a wiki
da Bambu Lab manda baixar a versão Linux do GitHub oficial da
Bambu Lab, e é de lá que o instalador baixa (o programa não vem
dentro do zip; são cerca de 189 MB baixados na instalação, na
variante certa pra base do seu Mint, 22.04 ou 24.04).

Três jeitos de instalar, escolha um:

1. No passo 3, o instalador pergunta se quer o Bambu junto — é só
   responder **s**. Ou rode direto:
   `./instalar-pc.sh --com-bambu`
2. Depois, a qualquer hora, na pasta descompactada:
   `./instalar-bambu.sh`
3. Clicando em **Bambu Studio** na Biblioteca de Aplicativos
   (categoria Criatividade) — se ainda não estiver instalado, ele
   abre o instalador num terminal.

Ele cria atalho no menu e na área de trabalho do Mint, põe o Bambu
na Dock do Computador Retrô e usa o ícone original extraído do
próprio programa. Rodar de novo atualiza pra versão mais nova sem
baixar à toa se já for a mesma, e **nunca apaga suas configurações
do Bambu** (perfis, impressoras e filamentos ficam intactos).
Na primeira abertura aparece o assistente de configuração
(região, impressora, filamentos); login é opcional.

Pra tirar só os atalhos e o item da Dock, sem mexer no programa
nem nas configurações:

```
./instalar-bambu.sh --remover-atalho
```

Os dois rodam juntos: fatiar no Bambu com a Dock e a Ilha na tela.

## Passo 5 — AirDrop de verdade (opcional, depende da placa Wi-Fi)

Sim, existe ferramenta de código aberto pra falar o AirDrop de
verdade no Linux: o **Owly** (projeto t4t5/owly, licença MIT), que
implementa o enlace AWDL da Apple. Antes dele havia o OWL +
OpenDrop (2019), que exigia placa com modo monitor ativo, tipo a
Atheros AR9280. O Owly é o caminho atual: pacote .deb oficial pra
Ubuntu/Mint, envia e recebe.

Mas tem requisito de hardware, sem enrolação:

- A **placa Wi-Fi manda em tudo**. Ela precisa aceitar modo monitor
  com injeção de quadros. Modelos testados pelo projeto incluem
  MediaTek MT7925, vários Realtek rtw89, Atheros ath9k e Intel
  AX200/AX201/AX210/AX211/BE200. Intel antiga (7265, 3168, 8260,
  8265), Realtek RTL8821CE/8821AU e Qualcomm ath11k/ath12k são
  conhecidos por **não** funcionar.
- Em muitas placas (todas as Intel testadas, por exemplo) só
  funciona no **modo exclusivo**: o Wi-Fi comum cai enquanto o
  AirDrop está ligado e volta ao desligar. Nas que aceitam o modo
  compartilhado, o Wi-Fi continua conectado, mas o **roteador
  precisa estar no canal 6, 44 ou 149**.
- No iPhone/iPad, o AirDrop precisa estar em **"Todos"** ou
  **"Todos por 10 minutos"**. O modo "somente contatos" exige
  certificados assinados pela Apple, que nenhuma ferramenta aberta
  tem.
- Velocidade esperada: cerca de **1,3 MB/s recebendo** e menos
  enviando (medido pelo projeto). Foto vai rápido; vídeo grande
  demora. Não é o AirDrop de um Mac, é o que a placa aguenta.
- **No UTM SE do iPad não funciona**, nem vai: a máquina virtual
  não tem acesso direto à placa Wi-Fi. Isto aqui é só pro PC com
  Linux Mint instalado no hardware de verdade.

Pra descobrir se a sua placa tem chance, sem instalar nada:

```
./instalar-airdrop.sh --so-detectar
```

O detector identifica a placa, o driver e o canal atual e diz a
chance com honestidade — diagnóstico não é promessa; a prova é o
iPhone enxergando o PC. Se o diagnóstico for bom, instale:

```
./instalar-airdrop.sh
```

Ele baixa o .deb oficial direto do GitHub do projeto (o código do
Owly não vem dentro deste zip), instala pelo apt e libera a porta
do receptor no firewall só na interface do AirDrop. Também dá pra
pedir junto na instalação principal: `./instalar-pc.sh --com-airdrop`.

Depois é em **Ajustes > AirDrop**: interruptor pra ligar/desligar,
nome deste aparelho, "perguntar antes de aceitar" com botões
Aceitar/Recusar quando alguém mandar arquivo (o pedido expira em
cerca de 15 segundos, então a Ilha Dinâmica avisa na hora), e os
recebidos vão para `Downloads/AirDrop`. Se esta versão do Owly não
tiver opção de nome, o iPhone mostra o nome do computador — a tela
avisa, sem fingir.

Se a placa não servir, o **plano B continua sendo o LocalSend**
(app gratuito no iPhone/iPad, mesmo Wi-Fi, progresso na Ilha). Ele
transfere de verdade em qualquer rede, mas não é AirDrop — e a
tela diz isso.

Pra remover só o Owly, mantendo seus ajustes:
`./instalar-airdrop.sh --desinstalar`

## Como voltar atrás

- **Só fechar a camada agora** (desktop normal do Mint na hora):
  ícone "Sair do Computador Retrô (voltar ao Mint)" no menu, ou
  `~/computador-retro/pc/sair-computador-retro.sh`. No próximo login
  ela volta; pra não voltar, desative os itens do Computador Retrô
  em **Aplicativos de inicialização** do Mint.
- **Desinstalar e restaurar tudo** como estava antes:
  `~/computador-retro/pc/desinstalar-pc.sh` — restaura o backup das
  configurações, apaga autostarts e ícones criados, e mantém a
  pasta `~/computador-retro` com seus jogos/arquivos. Pra apagar a
  pasta também: `desinstalar-pc.sh --apagar-pasta`.
- **Se a tela ficar estranha num login:** aperte Ctrl+Alt+T, rode o
  `sair-computador-retro.sh` acima e você está no Mint normal.

## O que este pacote contém

- `instalar-pc.sh`, `instalar-bambu.sh`, `instalar-airdrop.sh`,
  `desinstalar-pc.sh` e
  este LEIA-ME na raiz.
- `computador-retro/` com os apps (versão local 10.11.0), papel de
  parede aurora e ícones. Sem ROM, BIOS, FIFA, segredos nem
  arquivos de preenchimento — o pacote é pequeno porque os apps são
  Python; o sistema pesado (Mint, Bambu) vem dos sites oficiais.

A atualização automática continua valendo: ao entrar, o sistema
pesquisa o repositório no GitHub e só instala se houver versão
**mais nova** que a instalada. Nunca rebaixa, nunca apaga jogos ou
arquivos seus. Dá pra desligar em Ajustes > Atualizações.
