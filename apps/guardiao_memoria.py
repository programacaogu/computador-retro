#!/usr/bin/env python3
"""Guardiao de memoria do Computador Retro (PC fraco: 2 GB de RAM).

Pedido do Gustavo (2026-12-24): "faz uma forma de o pc nao travar
de vez por falta de memoria... ele deve ver o que continua sendo
util e o que nao se a memoria bater 95 por cento".

CORRECAO dele no mesmo dia, 13:04: "N e para fechar app, comprime
ele e depois q a ram cair ou abrir de novo descomprime". Entao a
fila abaixo (cache -> Wine ocioso -> aba -> app parado -> suspenso
-> ultimo recurso -> pequeno) virou a ORDEM DE COMPRIMIR, nao de
fechar: comprimir = MADV_PAGEOUT nas paginas privadas do app
(vao pro zram comprimidas, ~1/3 do tamanho) + SIGSTOP pra ele nao
acordar e puxar tudo de volta; o app continua aberto, com estado.
Descomprimir = MADV_WILLNEED + SIGCONT quando a RAM cai abaixo de
80% ou quando a janela dele volta pra tela (ele abriu de novo).
Quem volta pra tela nem sempre e o comprimido: aba/renderizador
comprimido e filho do navegador, e a janela que reabre e a do
pai -- comparar so o pid exato deixava a aba congelada ate a RAM
cair (teste 2026-12-24: reabriu a 89,9% e ficou parada). Entao o
registro guarda os parentes (ancestrais + descendentes) e quem
ja estava visivel ao comprimir (a Dock que lancou o app ja estava
na tela e nao conta como reabrir); parente NOVO na tela =
reabriu. A checagem de reabrir e rapida (0,25 s, so janelas,
sem foto de /proc) pra ele nao clicar num app congelado e
esperar a foto de 2 s.
RAM caiu nao solta todos de uma vez: comprimidos acumulam em
varios picos, e soltar tudo junto faz o uso saltar de volta
pro gatilho e o guardiao recomprime -- loop que trava o PC
(teste 2026-12-24: 3 apps de 84 MB, uso 79% -> soltou os 3 ->
96,6% -> recomprimiu 2). Entao quem volta so porque a RAM
caiu volta aos poucos: o mais recente primeiro (foi o ultimo
a comprimir = o mais util dos guardados), so o que cabe na
folga ate 88% contando o retorno liquido (~70% do peso), e
sem WILLNEED -- pagina so volta se o app tocar nela. Quem
ele reabriu volta na hora, com WILLNEED, fora do orcamento.
Quem espera nao congela: mensageiro/servidor/impressora/VPN/
VM/montagem/trava/terminal/navegador foi rebaixado pro fim da fila
porque o trabalho dele e responder quando algo chega --
comprimir com SIGSTOP congelava ele igual fechar (teste
2026-12-24: servidor comprimido nao respondeu em 3 s).
Esperando comprime so a pagina (pageout sem SIGSTOP): em
accept/epoll ele nao toca nas paginas, e quando o evento
chega o kernel acorda e a pagina volta do zram sozinha.
Se acordou, tocou nas paginas e voltou a esperar com a RAM
ainda apertada (>=90%), recomprime a pagina dele com
intervalo, sem congelar e sem mexer em outro app. App
esquecido comum continua congelando: o timer dele puxaria
tudo de volta.
Sair nao deixa app congelado: comprimido esta SIGSTOP e quem
acorda e o guardiao, entao SIGTERM/desligar solta todos
(SIGCONT, sem WILLNEED) e --descomprimir-todos solta mesmo com
o guardiao ja morto (o sair-computador-retro.sh chama); pid
reaproveitado nao acorda por engano. Morte brusca tambem nao:
OOM/crash/kill -9 nao roda codigo nenhum no guardiao (teste
2026-12-24: app seguiu congelado, contador de estado parado),
entao ele tem um vigia (fork, paginas compartilhadas com ele,
custa 7,3 MB de PSS medidos) que so espera ele morrer -- PDEATHSIG + conferir
o pai a cada 1 s -- e ai acorda todos do registro e sai.
Vigia morto com guardiao vivo: o guardiao levanta outro.
Guardiao novo ja de pe (pidfile): o vigia do velho nao mexe
no registro, quem manda e o novo. Desliga o vigia com
COMPUTADOR_RETRO_GUARDIAO_VIGIA=0 (ai volta o risco).
Mexeram por fora, o registro nao manda mais que a realidade:
mandar fechar o comprimido (SIGTERM do gerenciador de
tarefas/logout/pkill) ficava pendente no congelado e ele nao
fechava nunca (teste 2026-12-24: 10 s e seguiu parado); e
acordar na mao (SIGCONT/fg) deixava ele no registro, fora da
fila e imune no pico seguinte (95,4% e seguiu acordado
ocupando RAM, o guardiao comprimiu outro). Agora o guardiao
confere estado e sinal pendente do congelado: sinal de
fechar pendente acorda a familia pra fechar de verdade;
acordado por fora sai do registro com folga curta pra
fechar/usar e volta pra fila normal (visivel protege, parado
no pico recomprime).
Julgar nao pode custar o PC que ele protege: cada prova
de fd (trabalho aberto, captura, ouvindo, serial, tunel,
VM, montagem, trava, terminal) varria /proc/pid/fd de
novo -- ate 9 varreduras por candidato, a cada foto no
aperto (app com 333 fd: 19,2 ms e 2.664 readlink por
julgamento, medido 2026-12-24). Agora uma varredura so
(_sinais_fd) responde as 9 provas de uma vez, com as
mesmas regras: 4,7 ms no mesmo app, 0,6 ms num servidor
de 85 fd (antes 3,5 ms), provas identicas conferidas.
Instancia unica de verdade: ele sobe por dois caminhos no
login (autostart e abrir-computador-retro.sh) e a checagem
antiga era ler o pidfile e depois escrever -- dois juntos
podiam passar os dois (cada um com seu vigia, brigando pelo
registro), e pidfile velho com pid reaproveitado por um
processo qualquer com "guardiao_memoria" no comando (um
editor aberto neste arquivo) fazia o guardiao de verdade
sair em silencio e o PC ficar sem protecao (teste
2026-12-24: nao subiu). Agora quem manda e uma trava flock
exclusiva segurada a vida toda: quem perde sai em silencio,
o kernel solta a trava sozinho se ele morrer (mesmo
kill -9/OOM, restart imediato sobe), pidfile vira so
informacao pro vigia, e o vigia (fork) fecha a trava pra
nao segurar o restart do guardiao novo.
.exe/jogo parado comprime, mas nunca fecha: ele era protegido
absoluto (progresso nao salvo invisivel pro Linux), entao um
.exe minimizado de 74 MB ficava imortal no aperto e quem
comprimia/fechava era cache e outro app, com o uso preso em
90% (teste 1 GB, pico 95,2%). Comprimir nao perde progresso:
parado de verdade (sem CPU, sem janela, sem captura/IO), ele
entra na fila como app parado "so comprime" -- fora da fase de
fechar mesmo no extremo, fora da marca OOM do kernel, e o
wineserver compartilhado nao congela junto (so a familia do
.exe). Volta quando a RAM cai, quando a janela reaparece ou
quando ele clica no mesmo .exe (abrir-exe acorda o comprimido
em vez de abrir segunda copia pelo Wine). .exe trabalhando,
visivel, recente, com documento/captura/IO continua protegido
como antes; quem espera conexao/serial/etc. comprime sem
congelar, igual aos outros que esperam.
App de documento (Bambu Studio, LibreOffice, GIMP, VS Code...)
tinha o mesmo furo: protegido absoluto, nunca comprimia --
Bambu parado de 74 MB imortal no aperto, uso preso em 90,0%
e outro app pagando a conta (teste 1 GB, pico 95,1%).
Documento parado de verdade agora e "so comprime" igual ao
.exe/jogo: nunca fecha, sem marca OOM, volta quando a RAM
cai ou no clique (abrir-bambu acorda o comprimido em vez de
segunda copia). Com trabalho nao salvo (titulo com marca ou
arquivo aberto pra escrita), visivel ou recente, continua
protegido como antes.
Trabalho nao salvo em si tinha o mesmo furo: editor fora da
lista de documento com o arquivo aberto pra escrita (ou marca
no titulo) era protegido absoluto e nunca comprimia --
parado de 74 MB imortal no aperto, uso preso em 90,0% (teste
1 GB, pico 95,1%). Comprimir nao perde o rascunho: parado de
verdade (sem CPU/janela/IO/captura, nao recente) ele agora e
"so comprime" igual ao documento: nunca fecha, sem marca
OOM, volta quando a RAM cai ou a janela reaparece, do ponto
onde estava. Trabalhando, visivel ou recente continua
protegido; cache/Wine com arquivo aberto nao ganha o escudo.
Captura (camera/microfone abertos) tinha o mesmo furo:
chamada/Camera esquecida parada de 74 MB era protegida
absoluta e nunca comprimia, uso preso em 90,0% (teste 1 GB,
pico 95,1%). Chamada de verdade usa CPU/IO e continua
protegida; parada de verdade, ela comprime SO A PAGINA
(esperando: pageout sem SIGSTOP, igual servidor -- congelar
derrubaria a chamada quando ela voltar, e a pagina volta do
zram sozinha quando o audio/video tocar nela) e nunca
fecha, sem marca OOM. Filho em captura comprime junto sem
tornar a familia imortal. Cache/Wine nao ganha o escudo.
Mensageiro/e-mail/sync esperando era o ultimo recurso
FECHAVEL: marca OOM 400 no kernel e, com a compressao
falhando, o Telegram parado de 74 MB fechava antes do outro
app parado (teste 1 GB, pico 95,0%: cache + Telegram mortos,
contador de estado preso, uso 84,3%) -- fechar mensageiro e
parar de receber, o contrario do trabalho dele. Agora ele e
"so comprime" igual captura: pagina so (esperando, sem
SIGSTOP: a mensagem que chega acorda e a pagina volta do
zram), nunca fecha, sem marca OOM; mensageiro pequeno
(<30 MB) entra em conjunto no fim da fila em vez de sumir
dela. Filho mensageiro comprime junto do pai so-comprime,
sem tornar a familia imortal.
Servidor esperando conexao (dev server, LocalSend,
compartilhamento) era o mesmo ultimo recurso FECHAVEL:
marca OOM 400 e, com a compressao falhando, o servidor
parado de 75 MB fechava antes do outro app parado e
parava de responder (teste 1 GB, pico 95,2%: cache +
servidor mortos, contador preso, uso 84,4%) -- fechar
servidor e derrubar o servico, o contrario do trabalho
dele. Agora ele e "so comprime" igual mensageiro: pagina
so (esperando, sem SIGSTOP: a conexao que chega acorda e
a pagina volta do zram), nunca fecha, sem marca OOM;
servidor pequeno (<30 MB) entra em conjunto no fim da
fila em vez de sumir dela. Filho servidor comprime junto
do pai so-comprime, sem tornar a familia imortal.
Host de impressora 3D/serial aberta era o mesmo ultimo
recurso FECHAVEL: marca OOM 400 e, com a compressao
falhando, o host parado de 74 MB fechava antes do outro
app parado e a peca morria no meio (teste 1 GB, pico
95,0%: cache + impressora mortos, contador preso, uso
84,3%) -- fechar host e matar a encomenda. Agora ele e
"so comprime" igual servidor: pagina so (esperando, sem
SIGSTOP: o comando que chega pela serial acorda e a
pagina volta do zram), nunca fecha, sem marca OOM;
impressora pequena (<30 MB) entra em conjunto no fim da
fila em vez de sumir dela. Filho impressora comprime
junto do pai so-comprime, sem tornar a familia imortal.
VPN/tunel aberto era o mesmo ultimo recurso FECHAVEL:
marca OOM 400 e, com a compressao falhando, a VPN
parada de 74 MB fechava antes do outro app parado e
a rede caia junto (teste 1 GB, pico 95,0%: cache +
VPN mortos, contador preso, uso 84,3%) -- fechar VPN
e derrubar a rede de todo mundo. Agora ela e "so
comprime" igual impressora: pagina so (esperando, sem
SIGSTOP: o pacote que chega pelo tunel acorda e a
pagina volta do zram), nunca fecha, sem marca OOM;
VPN pequena (<30 MB) entra em conjunto no fim da
fila em vez de sumir dela. Filho VPN comprime junto
do pai so-comprime, sem tornar a familia imortal.
Maquina virtual aberta era o mesmo ultimo recurso
FECHAVEL: marca OOM 400 e, com a compressao
falhando, a VM parada de 74 MB fechava antes do
outro app parado e o convidado caia sem desligar
(teste 1 GB, pico 95,0%: cache + VM mortos,
contador do convidado preso, uso 84,2%) -- fechar
VM e derrubar o convidado com o trabalho nao salvo
dentro dele. Agora ela e "so comprime" igual VPN:
pagina so (esperando, sem SIGSTOP: o convidado que
acorda toca na pagina e ela volta do zram), nunca
fecha, sem marca OOM; VM pequena (<30 MB) entra em
conjunto no fim da fila em vez de sumir dela. Filho
VM comprime junto do pai so-comprime, sem tornar a
familia imortal.
Pasta montada (FUSE: sshfs/rclone/AppImage) era o
mesmo ultimo recurso FECHAVEL: marca OOM 400 e, com
a compressao falhando, a montagem parada de 74 MB
fechava antes do outro app parado e a pasta caia
junto, com arquivo aberto nela virando erro (teste
1 GB, pico 95,0%: cache + montagem mortos, contador
preso, uso 84,2%). Agora ela e "so comprime" igual
VM: pagina so (esperando, sem SIGSTOP: o acesso que
chega na pasta acorda e a pagina volta do zram),
nunca fecha, sem marca OOM; montagem pequena
(<30 MB) entra em conjunto no fim da fila em vez
de sumir dela. Filho montagem comprime junto do
pai so-comprime, sem tornar a familia imortal.
Arquivo travado (cofre de senhas, banco local,
planilha compartilhada com flock no arquivo de
trabalho) era o mesmo ultimo recurso FECHAVEL:
marca OOM 400 e, com a compressao falhando, o
cofre parado de 74 MB fechava antes do outro app
parado e o banco caia junto (teste 1 GB, pico
95,0%: cache + cofre mortos, contador preso, uso
84,3%). Agora ele e "so comprime" igual montagem:
pagina so (esperando, sem SIGSTOP: a trava segue
valendo comprimido), nunca fecha, sem marca OOM;
trava pequena (<30 MB) entra em conjunto no fim
da fila em vez de sumir dela. Filho com trava
comprime junto do pai so-comprime, sem tornar a
familia imortal.
Terminal/sessao aberta (terminal minimizado,
servidor tmux/screen com sessao aberta, pty mestre
segurado) era o mesmo ultimo recurso FECHAVEL:
marca OOM 400 e, com a compressao falhando, o
terminal parado de 74 MB fechava antes do outro
app parado e o shell/ssh/jobs caiam junto (teste
1 GB, pico 95,0%: cache + terminal mortos,
contador preso, uso 84,2%). Agora ele e "so
comprime" igual trava: pagina so (esperando, sem
SIGSTOP: a sessao segue aberta comprimida), nunca
fecha, sem marca OOM; terminal pequeno (<30 MB)
entra em conjunto no fim da fila em vez de sumir
dela. Filho terminal comprime junto do pai
so-comprime, sem tornar a familia imortal.
Navegador inteiro (principal/infra minimizado, sem
contar a aba pesada da categoria 3) era o ultimo
recurso FECHAVEL que sobrava: marca OOM 400 e, com
a compressao falhando, o Firefox parado de 74 MB
fechava antes do outro app parado e todas as abas
caiam junto (teste 1 GB, pico 95,0%: cache +
Firefox mortos, contador preso no 32, uso 84,2%);
comprimindo, ele congelava (SIGSTOP no principal
congela aba, notificacao e sincronizacao junto).
Agora ele e "so comprime" igual terminal: pagina
so (esperando, sem SIGSTOP: push/sync/download que
chega acorda e a pagina volta do zram), nunca
fecha, sem marca OOM; navegador pequeno (<30 MB)
entra em conjunto no fim da fila em vez de sumir
dela. Filho navegador principal comprime junto do
pai so-comprime, sem tornar a familia imortal; pai
comum continua segurado por ele.
App parado comum (categoria 4, o app da correcao dele)
era o fechavel central que sobrava: marca OOM 500 e, com
a compressao falhando, o app parado de 74 MB fechava
junto do cache no pico simulado de 95,0% (1 GB) e o
estado se perdia, contador preso no 32, uso 84,3%.
Agora ele e "so comprime" igual documento/.exe:
congela comprimido, nunca fecha, sem marca OOM, volta
do ponto onde estava quando a RAM cai ou a janela
reaparece; app pequeno (<30 MB) entra em conjunto no
fim da fila tambem so-comprime, em vez de fechar em
conjunto. Quem espera (mensageiro/servidor/etc.) segue
descendo pra categoria 6 sem congelar.
Aba pesada parada (categoria 3, renderizador do
navegador) era o fechavel que sobrava com estado do
usuario: marca OOM 550 e, com a compressao falhando,
a aba de 74 MB fechou junto do cache no pico
simulado de 95,0% (1 GB), formulario/scroll se
perdeu, contador preso no 33, uso 84,2%;
comprimindo, ela congelava (SIGSTOP no renderizador
para timer/notificacao da pagina junto). Agora ela e
"so comprime" igual ao navegador inteiro, mantendo a
categoria 3 (comprime cedo, antes do app parado):
pagina so (esperando, sem SIGSTOP: timer que acorda
toca na pagina e ela volta do zram), nunca fecha,
sem marca OOM; aba pequena (9 MB, abaixo do minimo
de 10 MB da categoria) entra em conjunto no fim da
fila tambem so-comprime, em vez de sumir dela. Filho
aba segura o pai comum e comprime junto do pai
so-comprime. Fechar sobrou pra cache/Wine ocioso.
Processo suspenso (categoria 5, Ctrl-Z/kill -STOP do
usuario, RSS >= 80 MB) era o fechavel que sobrava com
estado: marca OOM 450 e, com a compressao falhando, o
suspenso de 79 MB fechou junto do cache no pico
simulado de 95,0% (1 GB), contador de estado preso no
4, uso 83,7%. E comprimindo tinha outro furo: a RAM
cair mandava SIGCONT e DESFAZIA a suspensao dele
(contador 4 -> 8 sem ele dar fg; o suspenso pequeno,
categoria 4, acordava junto). Agora suspenso e "so
comprime" igual ao app parado, mantendo a categoria 5
(depois do app parado, antes do ultimo recurso):
nunca fecha, sem marca OOM, e o registro guarda quem
ja estava suspenso (ja_suspensos, familia inteira) --
descomprimir pela RAM, sair do guardiao, vigia e
--descomprimir-todos limpam o registro sem SIGCONT
nele: continua suspenso do mesmo ponto ate ele dar
fg, e ai volta. Filho suspenso segura o pai comum
(cache/Wine nao derruba ele junto) e comprime junto
do pai so-comprime sem acordar na volta. Rollback de
compressao que falhou tambem nao acorda quem ja
estava suspenso. Mandar fechar de verdade (SIGTERM
pendente) continua acordando pra fechar.
Maior parado (categoria 6, ocioso >= 60 s e RSS
>= 150 MB, ainda nao parado de verdade) era o ultimo
fechavel com estado do usuario: marca OOM 400 e, com a
compressao falhando, fechava junto do cache; comprimindo
no extremo, congelava (SIGSTOP) um app largado ha so
1 min. Agora ele e "so comprime" igual ao app parado,
mantendo a categoria 6: pagina so (esperando, sem
SIGSTOP: se acordar, toca na pagina e ela volta do
zram), nunca fecha, sem marca OOM; leve de peso proprio
entra em conjunto no fim da fila tambem so-comprime.
Filho maior parado segura o pai comum e comprime junto
do pai so-comprime. Fechar sobrou pra cache/Wine
ocioso, que nao tem estado do usuario: cache e indice/
miniatura e Wine ocioso e so a infraestrutura sem .exe
aberto, os dois sobem de novo sozinhos.
Fechar so sobrou como ultimo recurso de verdade: se depois de
comprimir tudo o que nao e util o uso CONTINUAR >=95% (ou PSI
travando), ai fecha o lote seguinte com aviso -- e nunca fecha
quem ja esta comprimido. process_madvise em outro processo exige
CAP_SYS_PTRACE (EPERM sem ela, medido): quem comprime e o helper
apps/comprimir_helper.py rodando na copia do python com
cap_sys_ptrace que o proteger-memoria.sh instala; sem o helper,
a compressao falha com aviso e o fechar-ultimo-recurso segura o
PC. O registro de comprimidos fica em
~/.local/share/computador-retro/comprimidos.json (guardiao que
reinicia nao confunde app comprimido com suspenso descartavel).
Onde o texto abaixo diz "fecha/morre", leia "comprime primeiro;
fecha so no ultimo recurso" -- a ordem e as protecoes sao as
mesmas.

Como funciona (so biblioteca padrao, ~15 MB de RAM, sem
processo filho no caminho normal): a olhada barata no
/proc/meminfo e de 0,25 em 0,25 s (custa ~0,02 ms), pra um
pico repentino (app pesado abrindo: 70% -> 96% de uma vez)
ser pego em menos de meio segundo, nao depois do sono de
3 s da primeira versao. A foto cara de /proc (todos os
processos) so vem com aperto (>=80%, de 2 em 2 s) ou de
15 em 15 s na folga -- e o que mantem o guardiao parado
custando quase nada num Core 2 Duo. Com zram/swap o numero
de % pode mentir: 88% mas ja travando, comprimindo e
relendo swap de HD sem parar. Se a pressao real do kernel
(PSI, /proc/pressure/memory, some avg10) passar de 15% com
uso >=80%, ele age igual -- o gatilho antigo exigia 90% e
no teste (88,4%, PSI 25) nada fechou: o PC ficou travando
com o guardiao so olhando. Travando abaixo do alvo de
90%, fechar "ate 90%" nao libera nada, entao o alvo dessa
rodada e cair 5 pontos (piso de 80%): cache primeiro,
documento e app em uso protegidos do mesmo jeito.

  uso = 1 - MemAvailable/MemTotal     (o numero honesto do kernel)

Abaixo de 95% ele so observa: anota quem usa CPU (pra saber quem
esta parado de verdade) e marca os descartaveis como mais
"mataveis" pro OOM do kernel (oom_score_adj), pra se um dia o
kernel precisar escolher, escolher o certo -- na MESMA ordem
da fila dele (cache primeiro, app parado por ultimo). A
formula antiga somava a categoria (300 + cat*50) e invertia
tudo: cache marcado 350, app parado 500, suspenso 550, e o
kernel mataria o app do usuario antes do cache (teste a 85%,
cinco categorias marcadas: ordem do kernel suspenso > app >
aba > Wine > cache, o contrario da fila). Agora a marca
desce com a categoria (700 - cat*50: cache 650 ... ultimo
recurso 400). "Parado" e taxa,
nao acordada: app pesado em segundo plano que acorda 40 ms a
cada 10 s (timer, 0,4% de um nucleo) zerava o contador de
parado a cada foto e virava imortal -- no teste o uso ficou
preso em 93,4% depois de fechar o cache. Agora ele guarda
amostras de CPU da janela (3 min) e quem usa menos de 0,5%
de um nucleo nela, com idade maior que a janela, esta parado
mesmo acordando; musica tocando (CPU de verdade), app da
frente, documento e arquivo aberto pra escrita continuam
protegidos do mesmo jeito.

O peso de cada candidato e o que VOLTA se fechar, nao o RSS:
pagina compartilhada (biblioteca, cache mapeado, aba do mesmo
navegador) conta no RSS de todo mundo, entao app de RSS 145 MB
com 126 MB compartilhados com o documento da frente libera so
19 MB ao fechar -- pelo RSS ele era o primeiro da fila, o
guardiao fechava ele, continuava acima de 90% e fechava o
proximo tambem: dois apps mortos pelo preco de um (teste:
95,8% -> 83,5% fechando os dois, quando um so bastava). Agora
o peso vem do smaps_rollup (Private_Clean+Private_Dirty, so
nos candidatos, ~0,09 ms cada) e a fila/lote usam ele. De
quebra, SwapPss entra com fator 0,35: app parado que o zram
ja comprimiu tem RSS pequeno e sumia do radar (abaixo do
minimo de 30 MB), mas fechar ele devolve o espaco comprimido
(~1/3 do tamanho, zstd) -- sem isso o guardiao nao enxergava
justo quem o zram escondeu.

Ao bater 95% ele avalia util x nao util e fecha, NESTA ORDEM,
parando assim que o uso cai abaixo de 90% (nao fecha a mais):

  1. cache/indice/miniatura/atualizacao (tumblerd, tracker,
     update-notifier...): nao e trabalho de ninguem;
  2. Wine ocioso: so a infraestrutura de pe (wineserver/services)
     sem nenhum .exe aberto — os 85 MB do servidor persistente
     voltam na hora; o proximo .exe sobe de novo sozinho.
     .exe aberto nao fecha nem derruba a infra: o comando dele
     e so o caminho do programa ("C:\\Jogos\\jogo.exe"), sem a
     palavra "wine" — a deteccao antiga exigia as duas coisas,
     achava o Wine ocioso com o jogo aberto e fechava o
     wineserver junto (teste: pico 95,1%, jogo morto);
  3. aba/renderizador pesado de navegador parado;
  4. app pesado parado em segundo plano (sem CPU ha minutos);
  5. processo parado (estado T) pesado;
  6. ultimo recurso (earlyoom-equivalente): o maior parado
     e o mensageiro/e-mail/sync minimizado esperando
     mensagem/arquivo (Telegram, Discord, WhatsApp,
     Thunderbird, Nextcloud): parado de verdade -- CPU ~0,
     sem janela, IO so de keepalive abaixo do escudo de
     streaming -- mas fechar e parar de receber aviso, entao
     ele vai pro FIM da fila, depois de cache/Wine/aba/app
     esquecido/suspenso. Nao e imortal: se nao sobrar outra
     saida no aperto, fecha igual antes de travar (teste
     1 GB, pico 95,1%: cache + Telegram de 84 MB mortos,
     uso 83,4%, app esquecido vivo). Servidor com porta TCP
     ouvindo (dev server, LocalSend) entra aqui pelo mesmo
     motivo: esperar conexao e o trabalho dele;
  7. app pequeno parado, em conjunto: cada um abaixo do
     minimo de 30 MB nao valia fechar sozinho, mas seis
     esquecidos de 22 MB sao 132 MB -- no teste (1 GB, pico
     95,9%) o guardiao fechou so o cache e ficou preso em
     92,5%, sem candidato nenhum. Agora pequeno parado
     (>=12 MB reais) entra no FIM da fila e o lote fecha so
     quantos faltam pra cair abaixo de 90%: cache + 2
     pequenos, os outros 4 vivos. Mensageiro/navegador
     pequeno nao entra aqui (continua categoria 6).

NUNCA fecha: sistema/sessao (XFCE, xfwm4, dbus, audio, rede),
Dock, Ilha, barra de menus, tela inicial, app com janela
VISIVEL na tela (e a familia dele -- nao so a janela da
frente: leitor de PDF ao lado do app em uso esta parado,
sem CPU e sem arquivo aberto, e era fechado no pico com o
usuario olhando pra ele; teste 1 GB, pico 96,1%, leitor de
89 MB morto e minimizado vivo. Minimizada/oculta nao
protege; leitura via libX11, xdotool encadeado aborta na
primeira janela sem _NET_WM_PID), app de documento (Notas, editor,
LibreOffice, Bambu Studio), emulador/jogo aberto (RetroArch,
PCSX2, Dolphin, PPSSPP...: pausado e minimizado esta parado
de verdade, mas o progresso nao salvo so grava ao sair --
invisivel pro Linux, igual ao .exe; teste 1 GB, pico 95,1%:
cache + RetroArch de 84 MB mortos, uso 83,4%. Launcher
parado sem jogo, tipo Steam, nao tem progresso e fecha
igual; filho emulador segura o pai parado), quem tem arquivo
de trabalho aberto pra escrita, instalacao em andamento
(apt/dpkg) e ele mesmo. Documento nao salvo tambem mora no
TITULO da janela: editor fora da lista conhecida (Kate,
Geany, Xed...) minimizado esta parado, sem arquivo aberto
pra escrita (editor moderno nao segura o fd), mas o titulo
"*documento.txt" diz que tem trabalho nao salvo -- pela
fila antiga ele fechava no pico (teste 1 GB, pico 96,0%:
cache + editor de 94 MB mortos, uso 83,4%, outro parado
vivo). Agora titulo com marca de nao salvo (* no comeco/
fim, bullet, [modificado]) protege igual documento, e
filho com titulo sujo segura o pai; titulo limpo fecha
igual, nao e a janela que protege, e a marca. So o dono
do titulo fica protegido, nao a familia: aba de navegador
com * no titulo nao vira escudo pros renderizadores.
Usado ha pouco nao e esquecido: a fila ordenava so por
peso, entao app pesado que o usuario acabou de usar e
minimizou (parado igual ao esquecido ha horas) fechava
antes do esquecido -- teste 1 GB, pico 96,2%: cache +
recente de 90 MB mortos, esquecido vivo, uso 84,2%
(fechou o errado e a mais). Agora o guardiao anota quem
viu na tela (na foto espacada, libX11) e quem foi visto
ha menos de 10 min vai pro FIM da fila da categoria --
cache continua primeiro, e se ainda faltar memoria o
recente fecha depois dos esquecidos, nao fica imortal.
A familia conta junto: aba/renderizador do navegador
minimizado ha pouco herda o "recente" da janela dele.
Util nao e so CPU: musica/video em streaming minimizado usa
CPU quase zero (decodificacao leve, 0,07% no teste), nao tem
janela na tela nem arquivo aberto pra escrita -- so IO
continuo de rede/disco. Pela CPU so ele era "app parado" e
fechava no pico (teste 1 GB, pico 95,1%: cache + streaming
de 84 MB mortos, uso 83,4%, a musica parava). Agora a taxa
de IO (rchar+wchar do /proc/pid/io: rede, disco, pipe) na
mesma janela tambem julga: >=8 KB/s sustentados (musica de
64 kbps ja da isso; timer lendo config da ~1 KB/s e continua
fechando) e trabalho de verdade -- streaming, download,
sincronizacao, chamada. Cache/indice nao ganha esse escudo
(tracker indexando continua descartavel) e filho com IO de
verdade segura o pai parado igual ao filho com CPU.
Chamada/gravacao minimizada escapa ate do IO: audio de
chamada e ~4 KB/s, abaixo do escudo de streaming, CPU
quase zero, sem janela e sem arquivo pra escrita -- era
"app parado" pesado e fechava no pico, derrubando a
chamada (teste 1 GB, pico 95,1%: cache + chamada de
84 MB mortos, uso 83,4%, app esquecido vivo). Quem conta
e o dispositivo aberto: camera (/dev/video*) ou
microfone em captura (/dev/snd/pcmC*D*c) aberto = em uso,
nao fecha, e filho em chamada segura o pai parado.
Reproducao aberta nao protege: musica pausada segurando
a saida de som (/dev/snd/pcmC*D*p) continua fechando
igual (mesmo teste, fase do player: 83,4%). Cache/Wine
ocioso nao ganham o escudo, igual ao IO.
Servidor esperando conexao e o mensageiro generico: dev
server, LocalSend, compartilhamento, servidor de jogo
minimizado usa CPU ~0 e IO ~0 -- o trabalho dele e
ESPERAR alguem conectar. Pela fila antiga ele era "app
parado" pesado e fechava no pico antes do esquecido leve
(teste 1 GB, pico 95,2%: cache + servidor de 85 MB
mortos, uso 83,4%, esquecido vivo; filho servidor
derrubava o pai parado junto, 81,4%). Quem conta e a
porta TCP em LISTEN aberta no processo (inode de
/proc/net/tcp{,6} estado 0A casando com o fd): ele vai
pro FIM da fila (categoria 6, ultimo recurso, igual
mensageiro), nao vira imortal -- sem outra saida fecha
igual. Socket so conectado (cliente parado segurando a
conexao) nao rebaixa ninguem, e cache/Wine ocioso nao
ganham o rebaixamento. Servidor UDP e o mesmo esperar
sem conexao: jogo (Minecraft Bedrock 19132, CS 27015),
DNS, torrent minimizado usa CPU ~0 e IO ~0 esperando
pacote na porta fixa -- so TCP em LISTEN contava, entao
ele era "app parado" pesado e fechava no pico antes do
esquecido leve (teste 1 GB, pico 95,2%: cache +
servidor UDP de 85 MB mortos, uso 83,4%, esquecido
vivo; filho servidor derrubava o pai parado junto,
81,4%). Quem conta e a porta UDP FIXA abaixo da faixa
efemera e sem destino (st 07, rem 0, inode de
/proc/net/udp{,6} casando com o fd): cliente UDP de
DNS/mDNS usa porta efemera e nao rebaixa ninguem --
era esse o medo de deixar UDP entrar. Fim da fila
(categoria 6, ultimo recurso, igual servidor TCP),
nao imortal -- sem outra saida fecha igual, e pequeno
desce pra categoria 7 em conjunto.
Impressora 3D/serial aberta e o mesmo esperar, com peca
em jogo: host de impressora (Pronterface/OctoPrint)
imprimindo ou esperando a placa usa CPU ~0 e IO de
serial abaixo do escudo de streaming (115200 baud = no
maximo ~11 KB/s) -- era "app parado" pesado e fechava
no pico antes do esquecido leve, matando a impressao de
horas no meio (teste 1 GB, pico 95,1%: cache +
impressora de 84 MB mortos, uso 83,4%, esquecido vivo;
filho impressora derrubava o pai parado junto, 81,4%).
Quem conta e o dispositivo aberto (/dev/ttyUSB*,
/dev/ttyACM*, /dev/ttyS*, /dev/rfcomm*, /dev/usb/lp*,
/dev/lp*): fim da fila (categoria 6, ultimo recurso,
igual servidor), nao imortal -- sem outra saida fecha
igual, e pequena desce pra categoria 7 em conjunto.
Terminal (/dev/pts), /dev/null e cache/Wine ocioso nao
ganham o rebaixamento.
VPN/tunel aberto e o mesmo esperar, com a rede em jogo:
OpenVPN/WireGuard/Tailscale minimizado usa CPU ~0 e IO
so de keepalive, abaixo do escudo de streaming -- era
"app parado" pesado e fechava no pico antes do
esquecido leve, derrubando o tunel e a rede junto (rota
apontando pro tun; teste 1 GB, pico 95,1%: cache + VPN
de 84 MB mortos, uso 83,4%, esquecido vivo; filho VPN
derrubava o pai parado junto, 81,4%). Quem conta e o
dispositivo de tunel aberto (/dev/net/tun, /dev/net/tap):
fim da fila (categoria 6, ultimo recurso, igual
servidor), nao imortal -- sem outra saida fecha igual, e
pequena desce pra categoria 7 em conjunto. /dev/null e
cache/Wine ocioso nao ganham o rebaixamento.
Maquina virtual aberta e o mesmo esperar, com o convidado
em jogo: QEMU/KVM, VirtualBox ou emulador Android com o
convidado parado e minimizado usa CPU ~0 e IO ~0 -- era
"app parado" pesado e fechava no pico antes do esquecido
leve, derrubando o convidado sem desligar, com o trabalho
nao salvo dentro dele (teste 1 GB, pico 95,1%: cache +
VM de 84 MB mortos, uso 83,4%, esquecido vivo; filho VM
derrubava o pai parado junto, 81,4%). Quem conta e o
dispositivo de virtualizacao aberto (/dev/kvm,
/dev/vboxdrv, /dev/vmmon): fim da fila (categoria 6,
ultimo recurso, igual servidor) e SO COMPRIME, nunca
fecha, sem marca OOM -- era fechavel e o convidado
caia sem desligar; pequena desce pra categoria 7 em
conjunto. /dev/null e cache/Wine ocioso nao ganham o
rebaixamento.
Pasta montada aberta e o mesmo esperar, com os arquivos em
jogo: sshfs/rclone (Drive/nuvem como pasta), AppImage
aberto e compartilhamento FUSE parados usam CPU ~0 e IO
~0 -- eram "app parado" pesado e fechavam no pico antes
do esquecido leve, derrubando a montagem: arquivo aberto
por outro app na pasta vira erro, trabalho nao salvo la
dentro se perde (teste 1 GB, pico 95,1%: cache + montagem
de 84 MB mortos, uso 83,4%, esquecido vivo; filho
montagem derrubava o pai parado junto, 81,4%). Quem conta
e o dispositivo aberto (/dev/fuse): fim da fila
(categoria 6, ultimo recurso, igual servidor) e SO
COMPRIME, nunca fecha, sem marca OOM -- era fechavel
e a pasta caia junto; pequena desce pra categoria 7
em conjunto. /dev/null e cache/Wine ocioso nao
ganham o rebaixamento.
Arquivo travado e o mesmo esperar, com o banco em jogo:
cofre de senhas (KeePass), banco de dados local, planilha
compartilhada minimizados usam CPU ~0 e IO ~0 e nem
seguram o arquivo aberto pra escrita -- so a trava
(flock/POSIX lock) no arquivo de trabalho, pra nenhum
outro programa mexer nele ao mesmo tempo. Era "app
parado" pesado e fechava no pico antes do esquecido
leve, com o banco aberto no meio (teste 1 GB, pico
95,1%: cache + cofre de 84 MB mortos, uso 83,4%,
esquecido vivo; filho cofre derrubava o pai parado
junto, 81,4%). Quem conta e a trava em arquivo de
trabalho (/proc/locks casando com o fd do processo;
trava em .cache/.config, lock de instancia unica, nao
conta): fim da fila (categoria 6, ultimo recurso, igual
servidor) e SO COMPRIME, nunca fecha, sem marca OOM --
era fechavel e o banco caia junto; pequena desce pra
categoria 7 em conjunto. Cache/Wine
ocioso nao ganham o rebaixamento. Trava OFD nao traz o
PID do dono em /proc/locks (-1) e fica de fora.
Terminal/sessao aberta e o mesmo esperar, com o shell em
jogo: terminal minimizado ou servidor tmux/screen com
sessao aberta usa CPU ~0 e IO ~0 esperando no prompt --
era "app parado" pesado e fechava no pico antes do
esquecido leve, derrubando o shell, o ssh e os jobs
dentro dele (teste 1 GB, pico 95,1%: cache + terminal
de 84 MB mortos, uso 83,4%, esquecido vivo; filho
terminal derrubava o pai parado junto, 81,4%). Quem
conta e o lado MESTRE do pty aberto (/dev/ptmx, que no
fd aparece como /dev/pts/ptmx): fim da fila (categoria
6, ultimo recurso, igual servidor) e SO COMPRIME, nunca
fecha, sem marca OOM -- era fechavel e a sessao caia
junto; pequeno desce pra categoria 7 em conjunto. O
lado escravo (/dev/pts/N) e so o stdio
de quem roda dentro do terminal e nao rebaixa ninguem;
cache/Wine ocioso tambem nao.
E nunca fecha o PAI de um protegido: fechar manda SIGTERM na
familia inteira, entao app parado que abriu um editor com
documento nao salvo dentro dele derrubava o editor junto (a
protecao olhava so o candidato, nao os filhos dele). Candidato
com filho protegido/documento/trabalho aberto/.exe em uso sai
da fila e o guardiao fecha o proximo da lista. Filho UTIL
tambem segura o pai: app parado que abriu um filho tocando
musica/baixando/renderizando (CPU de verdade na janela,
>=0,5% de um nucleo -- nao a acordada de timer de 0,4%)
nao pode fechar, senao o trabalho ativo morre junto com o
pai parado (teste: pico 95,1%, fechava cache + pai e a
musica de 39 MB morria junto, uso despencando pra 86,7%).
Trabalho aberto nao mora so na pasta pessoal: documento
aberto pra escrita num pendrive (/media) ou outro HD (/mnt)
protege o app igual ao de ~/documento.txt -- a protecao so
olhava dentro do HOME e fechava o app do pendrive junto
(teste 1 GB, pico 95,0%: cache + app do documento externo
mortos, uso 83,3%). Terminal/log/cache do sistema continuam
sem proteger ninguem.
O peso de um candidato e o da familia que morre com ele
(pai parado de 45 MB + filho parado de 69 MB = 114 MB que
voltam), e filho de candidato nao entra como candidato
separado -- senao o lote fechava cache + filho + outro app
e deixava o pai orfao vivo pra liberar o que cache +
familia ja liberava (teste: pico 95,5%, 3 mortos -> 2).
Fecha em lote (quantos MB faltam pra cair abaixo de 90%,
): SIGTERM + SIGCONT em todos de uma vez --
processo parado nao recebe SIGTERM sem acordar, e esperar
2 s de cada teimoso em fila segurava o PC em 95%+ por
7,4 s no teste. Uma graca so (cache/Wine/aba 1 s, app
parado 2 s) e SIGKILL so nos teimosos, se a pressao
continuar; liberou menos que o prometido, fecha o
seguinte na volta seguinte. A marca do OOM e da familia
que morre junto, nao so do pai: filho parado de 69 MB
ficava com adj 0 e, se o kernel matasse cache e pai, o
filho orfao continuava pesando atras do app em uso na
fila dele (teste a 85%: pai 500, cache 650, filho 0);
agora filho recebe a marca do pai, sem rebaixar quem ja
tem marca maior propria (cache dentro de app segue 650),
e a folga desmarca a familia inteira. A marca do OOM nao e pra sempre: app parado marcado (500)
que volta a ser util -- documento aberto, frente, CPU de
verdade -- e DESMARCADO na rodada seguinte, e com o uso
abaixo de 80% todas as marcas voltam a zero. Sem isso a
marca ficava: o usuario voltava pro app, abria documento, e
se o kernel precisasse matar alguem, matava justamente o
app em uso (500) na frente do cache parado (350) -- teste
com uso simulado 85%: app util continuou 500 e as marcas
sobreviveram ao uso caindo pra 50%. Depois avisa na Ilha
Dinamica o que fechou e por que, e grava em
~/.local/share/computador-retro/memoria.log.jsonl. Recupera sem
reiniciar: e so fechar o que nao e util antes de travar tudo.

Rede de seguranca (zram + swap de emergencia + vm tuning):
pc/proteger-memoria.sh. Desliga com COMPUTADOR_RETRO_GUARDIAO=0.
Uso: guardiao_memoria.py [--uma-vez] [--simular] [--status]
     [--descomprimir-todos]
"""
import fcntl, json, os, re, signal, subprocess, sys, time

HOME = os.path.expanduser("~")
BASE = os.path.join(HOME, ".local/share/computador-retro")
LOG = os.path.join(BASE, "memoria.log.jsonl")
EVENTO = os.path.join(BASE, "ilha-evento.json")
MEMINFO = os.environ.get("COMPUTADOR_RETRO_MEMINFO", "/proc/meminfo")
PRESSAO = os.environ.get("COMPUTADOR_RETRO_PRESSAO",
                         "/proc/pressure/memory")
PSI_GATILHO = float(os.environ.get("COMPUTADOR_RETRO_PSI_GATILHO", "15"))
GATILHO = float(os.environ.get("COMPUTADOR_RETRO_MEM_GATILHO", "95"))
ALVO = float(os.environ.get("COMPUTADOR_RETRO_MEM_ALVO", "90"))
OCIOSO = float(os.environ.get("COMPUTADOR_RETRO_MEM_OCIOSO_SEG", "180"))
JANELA = float(os.environ.get("COMPUTADOR_RETRO_MEM_JANELA_SEG", "180"))
CPU_PARADO = float(os.environ.get("COMPUTADOR_RETRO_MEM_CPU_PARADO", "0.5"))
MIN_MB = float(os.environ.get("COMPUTADOR_RETRO_MEM_MIN_MB", "30"))
# Comprimido volta sozinho quando a RAM cai abaixo disto
# (ou quando o usuario abre o app de novo, o que vier antes).
DESCOMPRIMIR_ABAIXO = float(os.environ.get(
    "COMPUTADOR_RETRO_MEM_DESCOMPRIMIR_ABAIXO", "80"))
# Teto do retorno aos poucos: soltando quem estava guardado
# so porque a RAM caiu, o uso projetado nao passa disto --
# senao volta pro gatilho e vira loop comprimir/descomprimir.
DESCOMPRIMIR_TETO = float(os.environ.get(
    "COMPUTADOR_RETRO_MEM_DESCOMPRIMIR_TETO", "88"))
# Intervalo entre solturas por RAM caida: o retorno e
# preguicoso (pagina so volta se tocada), entao o uso medido
# quase nao sobe na hora e o orcamento renasceria a cada foto
# soltando todos em segundos. Espera o uso refletir a soltura.
DESCOMPRIMIR_INTERVALO = float(os.environ.get(
    "COMPUTADOR_RETRO_MEM_DESCOMPRIMIR_INTERVALO_SEG", "30"))
# Intervalo pra recomprimir a pagina de quem espera e acordou:
# pageout repetido em quem esta trabalhando vira thrash.
RECOMPRIMIR_INTERVALO = float(os.environ.get(
    "COMPUTADOR_RETRO_MEM_RECOMPRIMIR_SEG", "30"))
# Folga de quem foi acordado/fechado por fora: sai do
# registro na hora, mas nao volta pra fila neste intervalo
# -- tempo de fechar de verdade ou de ele abrir/usar, sem o
# guardiao recongelar no meio. Depois, fila normal.
ACORDADO_FOLGA = float(os.environ.get(
    "COMPUTADOR_RETRO_MEM_ACORDADO_SEG", "30"))
# Sinais de "fecha" que ficam pendentes num congelado:
# SIGTERM (gerenciador de tarefas/logout/pkill), SIGINT,
# SIGHUP, SIGQUIT. Bit no SigPnd/ShdPnd = 1 << (sinal - 1).
_SINAIS_FECHAR = sum(1 << (s - 1) for s in (15, 2, 1, 3))
# Quanto do peso volta de verdade ao comprimir: a pagina
# vai pro zram comprimida (~1/3), entao ~2/3 do peso vira
# RAM livre. E so o planejamento do lote; quem decide se
# bastou e o meminfo medido depois.
FATOR_COMPRESSAO = 0.7
COMPRIMIDOS_ARQ = os.path.join(BASE, "comprimidos.json")
_HELPER_PY = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "comprimir_helper.py")
_HELPER_BIN = os.environ.get(
    "COMPUTADOR_RETRO_COMPRIMIR_HELPER",
    os.path.join(BASE, "comprimir-helper"))


def _madvise_outro(pid, acao):
    """Comprime (pageout) ou descomprime (willneed) outro
    processo via helper. Devolve (ok, erro). Sem a copia
    com cap_sys_ptrace o helper responde EPERM e quem
    chama decide (aviso + ultimo recurso), nunca finge
    que comprimiu."""
    if os.path.isfile(_HELPER_BIN) and os.access(_HELPER_BIN,
                                                 os.X_OK):
        cmd = [_HELPER_BIN, _HELPER_PY, str(pid), acao]
    else:
        cmd = [sys.executable, _HELPER_PY, str(pid), acao]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=15)
        dados = json.loads(r.stdout.strip().splitlines()[-1])
        return bool(dados.get("ok")), dados.get("erro")
    except (OSError, ValueError, IndexError,
            subprocess.TimeoutExpired) as e:
        return False, str(e)
# Quanto do swap volta pra RAM ao fechar: no zram (zstd) a
# pagina comprimida ocupa ~1/3; no swap de HD, ~0 de RAM mas
# alivia o swap cheio. 0,35 e o meio honesto pros dois.
FATOR_SWAP = float(os.environ.get("COMPUTADOR_RETRO_MEM_FATOR_SWAP",
                                  "0.35"))
# De quanto em quanto tempo revisa as marcas do OOM (marcar
# quem parou, desmarcar quem voltou a ser util).
MARCAR_SEG = float(os.environ.get("COMPUTADOR_RETRO_MEM_MARCAR_SEG",
                                  "10"))
# Janela visivel vista ha menos que isso = usado ha pouco:
# vai pro fim da fila da categoria, nao e imortal.
RECENTE_SEG = float(os.environ.get("COMPUTADOR_RETRO_MEM_RECENTE_SEG",
                                   "600"))
# IO sustentado na janela que conta como trabalho (KB/s):
# musica 64 kbps = 8 KB/s; timer lendo config, ~1 KB/s.
IO_UTIL_KBS = float(os.environ.get("COMPUTADOR_RETRO_MEM_IO_KBS", "8"))
CLK = os.sysconf("SC_CLK_TCK")

# Sistema/sessao e a camada do Computador Retro: nunca fechar.
PROTEGIDOS = {
    "systemd", "init", "dbus-daemon", "dbus-broker", "xfwm4",
    "xfce4-session", "xfce4-panel", "xfdesktop", "xfconfd",
    "xfsettingsd", "lightdm", "gdm3", "sddm", "Xorg", "X", "Xvfb",
    "pipewire", "wireplumber", "pulseaudio", "NetworkManager",
    "wpa_supplicant", "systemd-logind", "systemd-udevd",
    "gnome-keyring-daemon", "ssh-agent", "gpg-agent", "at-spi-bus-launcher",
    "at-spi2-registryd", "gvfsd", "gvfsd-fuse", "dconf-service",
    "plank", "picom", "compton", "mutter", "kwin_x11", "openbox",
    "apt", "apt-get", "dpkg", "unattended-upgr", "packagekitd",
    "sshd", "cron", "rsyslogd", "journald", "systemd-journald",
    "guardiao_memoria.py",
}
CAMADA_RETRO = ("dock_vidro.py", "ilha.py", "barra_menus.py",
                "tela_inicial.py", "dock_vigia.py",
                "guardiao_memoria.py", "bloqueio_automatico.py",
                "janelas_divididas.py", "areas_trabalho.py",
                "ponte_iphone.py", "abrir_app.py")
# App de documento: pode ter trabalho nao salvo na RAM. Nao
# fecha nunca -- mas parado de verdade comprime igual ao
# .exe/jogo (era imortal e segurava a RAM no aperto).
DOCUMENTO = {
    "soffice.bin", "libreoffice", "mousepad", "gedit", "gnome-text-editor",
    "code", "codium", "bambustudio", "bambu-studio", "inkscape", "gimp",
    "blender", "krita", "audacity", "obs", "kdenlive",
    # Loja/gerenciador de aplicativos instalando e trabalho em
    # andamento: nunca fechar (so comprime parado). Antes ficavam
    # no CACHE e eram os primeiros a fechar no aperto de RAM --
    # "algo impede instalar aplicativo" (relato 2026-12-26 18:22,
    # ele tentando instalar suporte a .exe).
    "mintinstall", "mintupdate", "gnome-software", "snap-store",
}


def _documento(p):
    """App de documento pelo nome do programa (comm ou argv0).

    AppImage entra pelo argv0 (BambuStudio.AppImage) e o comm
    do Linux corta em 15 letras; mencao no meio de script nao
    conta, igual ao jogo."""
    if p["comm"].lower() in DOCUMENTO:
        return True
    tokens = p["cmd"].split()
    if not tokens:
        return False
    base = os.path.basename(tokens[0].strip("\"'")).lower()
    if base.endswith(".appimage"):
        base = base[:-len(".appimage")]
    return base in DOCUMENTO
# Cache/indice: descartavel, fecha primeiro.
CACHE = {
    "tumblerd", "tracker-miner-fs-3", "tracker-miner-fs", "tracker-extract-3",
    "tracker-store", "zeitgeist-daemon", "update-notifier",
    "apport-gtk", "whoopsie",
    "mintwelcome", "blueman-applet", "nm-applet",
    "xfce4-power-manager", "xfce4-screensaver", "light-locker",
    "baloo_file", "kactivitymanagerd", "evolution-alarm-notify",
    "evolution-source-registry", "goa-daemon", "gsd-housekeeping",
}
WINE_INFRA = {"wineserver", "wineserver64", "wineserver32", "services.exe",
              "explorer.exe", "plugplay.exe", "rpcss.exe", "winedevice.exe",
              "svchost.exe", "conhost.exe", "start.exe", "wineboot.exe",
              "winemenubuilder.exe", "rundll32.exe"}
NAVEGADORES = {"firefox", "firefox-esr", "chrome", "chromium",
               "chromium-browser", "brave", "vivaldi", "opera"}
# Aba pesada parada comprime cedo (categoria 3, so
# comprime, nunca fecha), mas o processo
# PRINCIPAL do navegador minimizado entrava como "app parado"
# pesado -- peso da familia inteira -- e fechava o navegador
# todo (todas as abas, formulario nao enviado) antes do app
# esquecido leve (teste 1 GB, pico 95,1%: cache + Firefox de
# 84 MB mortos, uso 83,4%, outro parado vivo). Principal e
# infra (GPU/utility/socket: fechar derruba as abas junto)
# vao pro fim da fila, ultimo recurso igual mensageiro, e
# SO COMPRIMEM (esperando, sem congelar: fechar/congelar o
# principal derruba aba, notificacao e sync junto); a aba
# pesada continua na categoria 3, antes dele, tambem so
# comprime (pagina so, sem congelar).
_ABA_MARCAS = ("--type=renderer", "Isolated Web Co",
               "Web Content", "-contentproc")
# Infra do Firefox tambem nasce com -contentproc no comando;
# quem separa e o nome do processo. Fechar socket/GPU/RDD
# derruba as abas igual fechar o principal.
_INFRA_NAVEGADOR = {"socket process", "gpu process",
                    "utility process", "webextensions",
                    "rdd process", "data decoder"}


def _eh_navegador(p):
    if p["comm"].lower() in NAVEGADORES:
        return True
    tokens = p["cmd"].split()
    if not tokens:
        return False
    return (os.path.basename(tokens[0].strip("\"'")).lower()
            in NAVEGADORES)


def _aba_navegador(p):
    if p["comm"].lower() in _INFRA_NAVEGADOR:
        return False
    return _eh_navegador(p) and (
        any(m in p["cmd"] for m in _ABA_MARCAS)
        or "tab" in p["comm"].lower())


def _navegador_sem_aba(p):
    """Principal ou infra do navegador (nao a aba)."""
    return _eh_navegador(p) and not _aba_navegador(p)


def _navegador_principal(p):
    """So o processo principal: infra nao segura ninguem,
    senao o navegador inteiro vira imortal (ele sempre tem
    filho GPU/utility)."""
    cmd = p["cmd"].lower()
    return (_navegador_sem_aba(p)
            and p["comm"].lower() not in _INFRA_NAVEGADOR
            and "--type=" not in cmd and "-contentproc" not in cmd
            and "socket" not in cmd and "gpu process" not in cmd
            and "utility" not in cmd)
# Emulador/jogo aberto: progresso nao salvo invisivel pro
# Linux (save so grava ao sair/fechar), igual ao .exe. Pausado
# e minimizado ele esta parado de verdade -- CPU ~0, sem
# janela, sem arquivo aberto pra escrita -- e era fechado no
# pico como "app parado" pesado (teste 1 GB, pico 95,1%:
# cache + RetroArch de 84 MB mortos, uso 83,4%). So o jogo em
# si: launcher parado (Steam/Lutris sem jogo aberto) nao tem
# progresso nenhum e continua fechando igual.
JOGOS = {"retroarch", "pcsx2", "pcsx2-qt", "dolphin-emu",
         "ppsspp", "ppssppsdl", "duckstation", "duckstation-qt",
         "melonds", "mgba", "mgba-qt", "snes9x", "snes9x-gtk",
         "flycast", "dosbox", "scummvm", "cemu", "xemu",
         "desmume", "mednafen", "ares", "mame", "redream",
         "rpcs3", "yuzu", "ryujinx", "bsnes", "fceux",
         "visualboyadvance", "vbam", "kega-fusion", "gens"}


def _jogo_em_uso(p):
    """Emulador/jogo de verdade aberto (nao o launcher).

    So o nome do programa conta (comm ou argv0): mencao a
    retroarch no meio de um script nao e o jogo aberto."""
    comm = p["comm"].lower()
    if comm in JOGOS:
        return True
    tokens = p["cmd"].split()
    if not tokens:
        return False
    base = os.path.basename(tokens[0].strip("\"'")).lower()
    return base in JOGOS


# App que espera: mensageiro/e-mail/sync minimizado esta
# parado de verdade, mas o trabalho dele e ESPERAR -- fechar
# e parar de receber mensagem/aviso/arquivo. Nao fica
# imortal (num PC de 2 GB, Discord pesado parado travaria o
# resto): vai pro fim da fila (categoria 6) e comprime so a
# pagina, sem congelar nem fechar -- fechar e parar de
# receber. comm do Linux corta em 15 letras, por isso as
# formas cortadas entram tambem.
ESPERA = {"telegram-desktop", "telegram-deskto", "telegram",
          "discord", "signal-desktop", "whatsapp-for-linux",
          "whatsapp-for-li", "whatsapp", "slack",
          "element-desktop", "element-deskto", "thunderbird",
          "nextcloud", "dropbox", "megasync", "insync"}


def _espera_mensagem(p):
    """Mensageiro/e-mail/sync esperando (nao mencao em script).

    So o nome do programa conta (comm ou argv0), igual ao
    jogo: script falando de telegram nao esta esperando
    mensagem nenhuma."""
    if p["comm"].lower() in ESPERA:
        return True
    tokens = p["cmd"].split()
    if not tokens:
        return False
    base = os.path.basename(tokens[0].strip("\"'")).lower()
    return base in ESPERA


def _exe_em_uso(p):
    """Programa .exe de verdade aberto no Wine (nao a infra).

    O comando real dele e tipo "C:\\Jogos\\jogo.exe": tem .exe,
    mas NAO tem a palavra "wine" -- a deteccao antiga exigia
    os dois, entao com o jogo aberto o guardiao achava o Wine
    ocioso, fechava o wineserver e derrubava o jogo junto
    (teste 1 GB, pico 95,1%: cache + wineserver fechados,
    jogo morto, uso 77,9% -- fechou a mais e o errado). E o
    .exe sozinho tambem entrava na fila de app parado: jogo/
    programa Windows pode ter progresso nao salvo que o Linux
    nao enxerga, entao .exe aberto e app em uso, nao fecha;
    so a infra ociosa, sem nenhum .exe, volta pra RAM."""
    comm = p["comm"].lower()
    if comm in WINE_INFRA:
        return False
    if comm.endswith(".exe"):
        return True
    tokens = p["cmd"].replace("\\", "/").split()
    if not tokens:
        return False
    def nome(token):
        return token.strip("\"'").rsplit("/", 1)[-1].lower()
    # argv0 e o proprio .exe (caminho do Windows ou do Unix).
    # Mencao a .exe no meio do comando nao conta: um shell ou
    # script falando de jogo.exe nao e o jogo aberto.
    if nome(tokens[0]).endswith(".exe") \
            and nome(tokens[0]) not in WINE_INFRA:
        return True
    # Lancador ainda de pe (wine/box64 jogo.exe): idem.
    if nome(tokens[0]) in ("wine", "wine64", "wine32",
                           "wine-preloader", "wine64-preloader",
                           "box64", "box86"):
        return any(nome(t).endswith(".exe")
                   and nome(t) not in WINE_INFRA for t in tokens[1:])
    return False
# Pastas onde arquivo aberto pra escrita NAO e trabalho do usuario.
NAO_TRABALHO = ("/.cache/", "/.config/", "/.local/share/",
                "/.mozilla/", "/.wine", "/snap/", "/tmp/")
# Fora do HOME tambem tem trabalho: pendrive em /media, outro
# HD em /mnt, arquivo compartilhado. So o sistema fica de fora
# (terminal, log, cache do sistema nao sao documento de ninguem).
SISTEMA = ("/dev/", "/proc/", "/sys/", "/run/", "/tmp/",
           "/var/tmp/", "/var/log/", "/var/cache/")


def memoria():
    """(total_mb, disponivel_mb, uso_pct) do /proc/meminfo."""
    total = disp = 0
    try:
        with open(MEMINFO) as f:
            for linha in f:
                if linha.startswith("MemTotal:"):
                    total = int(linha.split()[1]) // 1024
                elif linha.startswith("MemAvailable:"):
                    disp = int(linha.split()[1]) // 1024
                if total and disp:
                    break
    except OSError:
        return 0, 0, 0.0
    if not total:
        return 0, 0, 0.0
    return total, disp, 100.0 * (1.0 - disp / total)


def pressao():
    """PSI de memoria: % do tempo (10 s) com tarefa travada
    esperando RAM. 0 se o kernel nao expoe (sem PSI, sem drama)."""
    try:
        with open(PRESSAO) as f:
            for linha in f:
                if linha.startswith("some "):
                    for parte in linha.split():
                        if parte.startswith("avg10="):
                            return float(parte[6:])
    except (OSError, ValueError):
        pass
    return 0.0


def _uptime():
    try:
        with open("/proc/uptime") as f:
            return float(f.read().split()[0])
    except OSError:
        return 0.0


def processos():
    """Foto de /proc: pid -> dict. So do mesmo usuario, sem kernel."""
    eu = os.getuid()
    up = _uptime()
    foto = {}
    for nome in os.listdir("/proc"):
        if not nome.isdigit():
            continue
        pid = int(nome)
        base = f"/proc/{pid}"
        try:
            with open(base + "/stat", "rb") as f:
                stat = f.read().decode("utf-8", "replace")
            # comm pode ter espacos/parenteses: corta no ultimo ')'
            fecha = stat.rfind(")")
            comm = stat[stat.find("(") + 1:fecha]
            resto = stat[fecha + 2:].split()
            estado, ppid = resto[0], int(resto[1])
            cpu_ticks = int(resto[11]) + int(resto[12])   # utime+stime
            inicio = int(resto[19]) / CLK                 # starttime
            rss_mb = int(resto[21]) * os.sysconf("SC_PAGE_SIZE") / 1048576
            with open(base + "/cmdline", "rb") as f:
                cmd = f.read().replace(b"\0", b" ").decode(
                    "utf-8", "replace").strip()
            uid = os.stat(base).st_uid
        except (OSError, ValueError, IndexError):
            continue
        if uid != eu or not cmd:      # outro usuario ou thread do kernel
            continue
        # IO acumulado (rede+disco+pipe): streaming minimizado
        # tem CPU ~0 e so aparece aqui. Sem leitura, None.
        io_bytes = None
        try:
            total_io = 0
            with open(base + "/io") as f:
                for linha in f:
                    if linha.startswith(("rchar:", "wchar:")):
                        total_io += int(linha.split()[1])
            io_bytes = total_io
        except (OSError, ValueError, IndexError):
            pass
        foto[pid] = {"pid": pid, "ppid": ppid, "comm": comm, "cmd": cmd,
                     "estado": estado, "rss": rss_mb, "cpu": cpu_ticks,
                     "io": io_bytes,
                     "nascimento": inicio,
                     "idade": max(0.0, up - inicio)}
    return foto


def janela_da_frente():
    """PID do app em uso agora (xdotool, so no momento do aperto)."""
    try:
        saida = subprocess.run(
            ["xdotool", "getactivewindow", "getwindowpid"],
            capture_output=True, text=True, timeout=2)
        return int(saida.stdout.strip())
    except Exception:
        return None


_x11 = None        # (lib, display, atomos)
_x11_falhou = False


def _pids_janelas_visiveis():
    """PIDs de TODAS as janelas visiveis na tela, via libX11.

    Util nao e so a janela da frente: PDF aberto ao lado do
    app em uso, lendo, esta parado (sem CPU, sem arquivo
    aberto pra escrita) -- a protecao antiga so olhava a
    janela da frente (getactivewindow) e fechava o leitor
    visivel no pico (teste 1 GB, pico 96,1%: cache + leitor
    de 89 MB mortos, app minimizado vivo). Janela na tela =
    o usuario esta olhando; minimizada/oculta nao protege.
    libX11 direto (padrao do dock_vigia): xdotool encadeado
    aborta na primeira janela sem _NET_WM_PID e nao devolve
    nenhuma. None = sem lib/display (quem chama volta pro
    getactivewindow de antes)."""
    global _x11, _x11_falhou
    if _x11_falhou:
        return None
    try:
        import ctypes
        if _x11 is None:
            lib = ctypes.CDLL("libX11.so.6")
            lib.XOpenDisplay.restype = ctypes.c_void_p
            lib.XOpenDisplay.argtypes = [ctypes.c_char_p]
            # Janela que fecha no meio da varredura nao pode
            # derrubar o guardiao (tratador padrao encerra).
            tratador = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p,
                                        ctypes.c_void_p)
            lib._tratador_guardiao = tratador(lambda d, e: 0)
            lib.XSetErrorHandler(lib._tratador_guardiao)
            disp = lib.XOpenDisplay(None)
            if not disp:
                raise OSError("sem display")
            lib.XDefaultRootWindow.restype = ctypes.c_ulong
            lib.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
            lib.XInternAtom.restype = ctypes.c_ulong
            lib.XInternAtom.argtypes = [ctypes.c_void_p,
                                        ctypes.c_char_p, ctypes.c_int]
            lib.XFree.argtypes = [ctypes.c_void_p]
            lib.XQueryTree.restype = ctypes.c_int
            lib.XQueryTree.argtypes = [
                ctypes.c_void_p, ctypes.c_ulong,
                ctypes.POINTER(ctypes.c_ulong),
                ctypes.POINTER(ctypes.c_ulong),
                ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),
                ctypes.POINTER(ctypes.c_uint)]
            lib.XGetWindowProperty.restype = ctypes.c_int
            lib.XGetWindowProperty.argtypes = [
                ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong,
                ctypes.c_long, ctypes.c_long, ctypes.c_int,
                ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong),
                ctypes.POINTER(ctypes.c_int),
                ctypes.POINTER(ctypes.c_ulong),
                ctypes.POINTER(ctypes.c_ulong),
                ctypes.POINTER(ctypes.c_void_p)]
            atomos = {nome: lib.XInternAtom(disp, nome.encode(), 0)
                      for nome in ("_NET_CLIENT_LIST", "_NET_WM_PID",
                                   "_NET_WM_STATE",
                                   "_NET_WM_STATE_HIDDEN")}
            _x11 = (lib, disp, atomos)
        lib, disp, atomos = _x11

        class Atributos(ctypes.Structure):
            _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int),
                        ("width", ctypes.c_int),
                        ("height", ctypes.c_int),
                        ("border_width", ctypes.c_int),
                        ("depth", ctypes.c_int),
                        ("visual", ctypes.c_void_p),
                        ("root", ctypes.c_ulong),
                        ("classe", ctypes.c_int),
                        ("bit_gravity", ctypes.c_int),
                        ("win_gravity", ctypes.c_int),
                        ("backing_store", ctypes.c_int),
                        ("backing_planes", ctypes.c_ulong),
                        ("backing_pixel", ctypes.c_ulong),
                        ("save_under", ctypes.c_int),
                        ("colormap", ctypes.c_ulong),
                        ("map_installed", ctypes.c_int),
                        ("map_state", ctypes.c_int),
                        ("all_event_masks", ctypes.c_long),
                        ("your_event_mask", ctypes.c_long),
                        ("do_not_propagate_mask", ctypes.c_long),
                        ("override_redirect", ctypes.c_int),
                        ("screen", ctypes.c_void_p)]

        lib.XGetWindowAttributes.restype = ctypes.c_int
        lib.XGetWindowAttributes.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong,
            ctypes.POINTER(Atributos)]

        def prop(janela, atomo):
            tipo = ctypes.c_ulong()
            formato = ctypes.c_int()
            n = ctypes.c_ulong()
            resto = ctypes.c_ulong()
            dados = ctypes.c_void_p()
            r = lib.XGetWindowProperty(
                disp, janela, atomo, 0, 4096, 0, 0,
                ctypes.byref(tipo), ctypes.byref(formato),
                ctypes.byref(n), ctypes.byref(resto),
                ctypes.byref(dados))
            if r != 0 or not dados.value:
                return None
            try:
                tamanho = n.value * (formato.value // 8)
                return formato.value, ctypes.string_at(dados.value,
                                                       tamanho)
            finally:
                lib.XFree(dados)

        raiz = lib.XDefaultRootWindow(disp)
        lista = prop(raiz, atomos["_NET_CLIENT_LIST"])
        if lista is None:
            # Sem gerenciador de janelas (Xvfb pelado): raiz.
            filhos = ctypes.POINTER(ctypes.c_ulong)()
            n = ctypes.c_uint()
            pai = ctypes.c_ulong()
            if not lib.XQueryTree(disp, raiz, ctypes.byref(pai),
                                  ctypes.byref(pai),
                                  ctypes.byref(filhos),
                                  ctypes.byref(n)):
                return None
            ids = [filhos[i] for i in range(n.value)]
            if filhos:
                lib.XFree(filhos)
        else:
            bruto = lista[1]
            ids = [int.from_bytes(bruto[i:i + 8], "little")
                   for i in range(0, len(bruto) - 7, 8)]
        pids = set()
        # Desce nos filhos: sem gerenciador, a janela do app
        # mora dentro de uma moldura sem _NET_WM_PID (Tk no
        # Xvfb: raiz -> moldura -> janela com o pid); com
        # gerenciador, _NET_CLIENT_LIST ja da a janela certa
        # e os filhos so repetem o mesmo pid.
        pilha = [(wid, 0) for wid in ids]
        vistos = set()
        while pilha:
            wid, nivel = pilha.pop()
            if wid in vistos or nivel > 4:
                continue
            vistos.add(wid)
            atr = Atributos()
            if not lib.XGetWindowAttributes(disp, wid,
                                            ctypes.byref(atr)):
                continue
            if atr.map_state != 2:      # IsViewable: na tela
                continue
            estados = prop(wid, atomos["_NET_WM_STATE"])
            if estados:
                bruto = estados[1]
                valores = [int.from_bytes(bruto[i:i + 8], "little")
                           for i in range(0, len(bruto) - 7, 8)]
                if atomos["_NET_WM_STATE_HIDDEN"] in valores:
                    continue            # minimizada nao protege
            if atr.width >= 40 and atr.height >= 20:
                pid_prop = prop(wid, atomos["_NET_WM_PID"])
                if pid_prop and len(pid_prop[1]) >= 4:
                    pid = int.from_bytes(pid_prop[1][:4], "little")
                    if pid > 1:
                        pids.add(pid)
            filhos = ctypes.POINTER(ctypes.c_ulong)()
            n = ctypes.c_uint()
            pai = ctypes.c_ulong()
            if lib.XQueryTree(disp, wid, ctypes.byref(pai),
                              ctypes.byref(pai),
                              ctypes.byref(filhos), ctypes.byref(n)):
                pilha.extend((filhos[i], nivel + 1)
                             for i in range(n.value))
                if filhos:
                    lib.XFree(filhos)
        return pids
    except Exception:
        _x11_falhou = True
        _x11 = None
        return None


_MARCAS_NAO_SALVO = (
    re.compile(r"^[*•●]\s*\S"),               # *documento.txt
    re.compile(r"[*•●]\s*$"),                 # documento.txt *
    re.compile(r"\s[*•●]\s*[—–-]\s"),         # documento.txt * — Editor
    re.compile(r"\[(modificado|modified|alterado|não salvo|"
               r"nao salvo|unsaved)\]", re.I),
    re.compile(r"\((modificado|modified|alterado|não salvo|"
               r"nao salvo|unsaved)\)", re.I),
)


def _titulo_nao_salvo(titulo):
    """Titulo de janela com marca de documento nao salvo.

    Editor moderno nao segura o arquivo aberto pra escrita,
    entao _trabalho_aberto nao enxerga o rascunho -- quem
    conta e o titulo: "*documento.txt", "documento.txt •",
    "[modificado]". Conta de calculadora ("2 * 3") e titulo
    limpo nao sao marca nenhuma."""
    if not titulo:
        return False
    titulo = titulo.strip().strip("\x00").strip()
    return any(m.search(titulo) for m in _MARCAS_NAO_SALVO)


def _pids_nao_salvos():
    """PIDs donos de janela com titulo de nao salvo, via libX11.

    Minimizada conta: a janela existe mesmo oculta, e e
    justamente o editor minimizado e esquecido que a fila
    fechava. Reusa a conexao da varredura de visiveis; sem
    lib/display devolve vazio (a protecao antiga continua).
    So o dono do titulo entra, nao a familia dele."""
    if _x11 is None:
        _pids_janelas_visiveis()    # abre a conexao (ou falha)
    if _x11 is None:
        return set()
    try:
        import ctypes
        lib, disp, atomos = _x11
        for nome in ("_NET_WM_NAME", "WM_NAME"):
            if nome not in atomos:
                atomos[nome] = lib.XInternAtom(disp, nome.encode(), 0)

        def prop(janela, atomo):
            tipo = ctypes.c_ulong()
            formato = ctypes.c_int()
            n = ctypes.c_ulong()
            resto = ctypes.c_ulong()
            dados = ctypes.c_void_p()
            r = lib.XGetWindowProperty(
                disp, janela, atomo, 0, 4096, 0, 0,
                ctypes.byref(tipo), ctypes.byref(formato),
                ctypes.byref(n), ctypes.byref(resto),
                ctypes.byref(dados))
            if r != 0 or not dados.value:
                return None
            try:
                tamanho = n.value * (formato.value // 8)
                return ctypes.string_at(dados.value, tamanho)
            finally:
                lib.XFree(dados)

        raiz = lib.XDefaultRootWindow(disp)
        # Titulo e PID nem sempre moram na mesma janela: a
        # moldura do gerenciador (ou do Tk) carrega o titulo
        # e a janela do app, filha dela, o _NET_WM_PID -- e
        # vice-versa. Junta os dois na mesma arvore.
        info = {}       # wid -> (pai, pid, titulo_sujo)
        filhos_de = {}
        pilha = [(raiz, 0, None)]
        while pilha:
            wid, nivel, pai_wid = pilha.pop()
            if wid in info or nivel > 4:
                continue
            pid = None
            sujo = False
            if wid != raiz:
                bruto_pid = prop(wid, atomos["_NET_WM_PID"])
                if bruto_pid and len(bruto_pid) >= 4:
                    pid = int.from_bytes(bruto_pid[:4], "little")
                    if pid <= 1:
                        pid = None
                bruto = (prop(wid, atomos["_NET_WM_NAME"])
                         or prop(wid, atomos["WM_NAME"]))
                if bruto:
                    sujo = _titulo_nao_salvo(
                        bruto.decode("utf-8", "replace"))
            info[wid] = (pai_wid, pid, sujo)
            filhos = ctypes.POINTER(ctypes.c_ulong)()
            n = ctypes.c_uint()
            pai = ctypes.c_ulong()
            if lib.XQueryTree(disp, wid, ctypes.byref(pai),
                              ctypes.byref(pai),
                              ctypes.byref(filhos), ctypes.byref(n)):
                lista = [filhos[i] for i in range(n.value)]
                filhos_de[wid] = lista
                pilha.extend((c, nivel + 1, wid) for c in lista)
                if filhos:
                    lib.XFree(filhos)
        sujos = set()
        for wid, (pai_wid, pid, sujo) in info.items():
            if not sujo:
                continue
            if pid:
                sujos.add(pid)
                continue
            # PID num filho da moldura do titulo...
            pilha = list(filhos_de.get(wid, []))
            achou = None
            while pilha and not achou:
                atual = pilha.pop()
                if atual in info and info[atual][1]:
                    achou = info[atual][1]
                pilha.extend(filhos_de.get(atual, []))
            # ...ou num ancestral dela.
            atual = pai_wid
            while not achou and atual in info:
                achou = info[atual][1]
                atual = info[atual][0]
            if achou:
                sujos.add(achou)
        return sujos
    except Exception:
        return set()


def _familia(foto, raiz):
    """raiz + ancestrais + descendentes."""
    filhos = {}
    for p in foto.values():
        filhos.setdefault(p["ppid"], []).append(p["pid"])
    vistos, pilha = set(), [raiz]
    while pilha:
        atual = pilha.pop()
        if atual in vistos or atual not in foto:
            continue
        vistos.add(atual)
        pilha.extend(filhos.get(atual, []))
    atual = raiz
    while atual in foto and foto[atual]["ppid"] not in vistos:
        atual = foto[atual]["ppid"]
        if atual <= 1:
            break
        vistos.add(atual)
    return vistos


def _descendentes(foto, raiz):
    """raiz + descendentes, NUNCA ancestrais: fechar um cache
    nao pode mandar SIGTERM pra sessao que e mae dele (a
    primeira versao fechava a familia inteira, ancestrais
    junto -- num desktop de verdade isso derruba o login,
    o contrario de nao travar)."""
    filhos = {}
    for p in foto.values():
        filhos.setdefault(p["ppid"], []).append(p["pid"])
    vistos, pilha = set(), [raiz]
    while pilha:
        atual = pilha.pop()
        if atual in vistos or atual not in foto:
            continue
        vistos.add(atual)
        pilha.extend(filhos.get(atual, []))
    return vistos


# Camera ou microfone em captura abertos: chamada/gravacao
# em andamento, mesmo minimizada e com IO abaixo do escudo
# de streaming. Reproducao (pcm...p) nao entra: musica
# pausada segurando a saida nao e trabalho nenhum.
_CAPTURA = re.compile(r"^/dev/(video\d+|snd/pcmC\d+D\d+c)$")
# Impressora 3D/serial: placa de impressora (ttyUSB/ACM),
# serial antiga (ttyS), Bluetooth serial (rfcomm) e
# impressora comum (usb/lp, lp). Terminal (/dev/pts) e
# /dev/null nao entram: todo app segura um dos dois.
_SERIAL = re.compile(
    r"^/dev/(tty(USB|ACM|S)\d+|rfcomm\d+|usb/lp\d+|lp\d+)$")
# VPN/tunel: OpenVPN, WireGuard em espaco de usuario e
# Tailscale seguram /dev/net/tun (ou tap) aberto o tempo
# todo, mesmo parados -- fechar derruba o tunel e a rede.
_TUNEL = re.compile(r"^/dev/net/(tun|tap)$")
# Maquina virtual: QEMU/emulador Android seguram /dev/kvm,
# VirtualBox /dev/vboxdrv, VMware /dev/vmmon abertos com o
# convidado ligado, mesmo parado -- fechar derruba o
# convidado sem desligar.
_VM = re.compile(r"^/dev/(kvm|vboxdrv|vmmon)$")
# Pasta montada: sshfs, rclone mount, AppImage e afins
# seguram /dev/fuse aberto o tempo todo, mesmo parados --
# fechar derruba a montagem e os arquivos abertos nela.
_FUSE = re.compile(r"^/dev/fuse$")
# Terminal/sessao: quem segura sessao aberta (emulador de
# terminal, servidor tmux/screen, pty host de IDE) segura
# o lado mestre do pty; no fd ele aparece como
# /dev/pts/ptmx (o /dev/ptmx e symlink pra ele). O lado
# escravo /dev/pts/N e o stdio de quem roda DENTRO do
# terminal -- todo app lancado dali segura um, nao conta.
_TERMINAL = re.compile(r"^/dev/(ptmx|pts/ptmx)$")


def _sinais_fd(pid, inodes=None, travas=None):
    """Todas as provas de fd numa varredura so de /proc/pid/fd.

    Julgar um candidato perguntava prova a prova (trabalho?
    captura? ouvindo? serial? tunel? VM? montagem? trava?
    terminal?) e cada pergunta listava a pasta e lia todos
    os links de novo: app com 333 fd custava 19,2 ms e
    2.664 readlink por foto (medido 2026-12-24), de 2 em
    2 s no aperto, num Core 2 Duo. Agora e uma listagem e
    um readlink por fd, respondendo tudo de uma vez; as
    tabelas (sockets ouvindo, travas) entram so quando ja
    foram lidas -- sem tabela, "ouvindo"/"trava" voltam
    None (nao sei ainda) e quem chama varre de novo com a
    tabela, uma vez so. As regras de cada prova sao as
    mesmas de antes, so mudou quantas vezes se olha."""
    sinais = {"trabalho": False, "captura": False,
              "ouvindo": None if inodes is None else False,
              "serial": False, "tunel": False, "vm": False,
              "fuse": False,
              "trava": None if travas is None else False,
              "terminal": False}
    chaves = travas.get(pid) if travas else None
    pasta = f"/proc/{pid}/fd"
    try:
        fds = os.listdir(pasta)
    except OSError:
        return sinais
    # Mesmo arquivo aberto em varios fd (navegador/IDE):
    # isfile/inode nao mudam entre eles, so a flag de
    # escrita muda -- conferido uma vez por caminho.
    arquivos = {}
    for fd in fds:
        try:
            alvo = os.readlink(os.path.join(pasta, fd))
        except OSError:
            continue
        # Todas as provas de dispositivo moram em /dev:
        # arquivo comum nao paga os seis regex.
        if alvo.startswith("/dev/"):
            if not sinais["captura"] and _CAPTURA.match(alvo):
                sinais["captura"] = True
            elif not sinais["serial"] and _SERIAL.match(alvo):
                sinais["serial"] = True
            elif not sinais["tunel"] and _TUNEL.match(alvo):
                sinais["tunel"] = True
            elif not sinais["vm"] and _VM.match(alvo):
                sinais["vm"] = True
            elif not sinais["fuse"] and _FUSE.match(alvo):
                sinais["fuse"] = True
            elif not sinais["terminal"] \
                    and _TERMINAL.match(alvo):
                sinais["terminal"] = True
        if (sinais["ouvindo"] is False and inodes
                and alvo.startswith("socket:[")
                and alvo[8:-1] in inodes):
            sinais["ouvindo"] = True
        # Trabalho/trava: arquivo de verdade, fora do
        # sistema e das pastas de cache/config. Trabalho nao
        # mora so no HOME: documento aberto pra escrita num
        # pendrive (/media) ou outro HD (/mnt) e tao
        # nao-salvo quanto o de ~/documento.txt (teste 1 GB,
        # pico 95,0%: cache + app do documento externo
        # mortos). Socket/pipe nao comecam com "/".
        if ((not sinais["trabalho"]
                or (chaves and not sinais["trava"]))
                and alvo.startswith("/")
                and not alvo.endswith(" (deleted)")
                and not alvo.startswith(SISTEMA)
                and not any(t in alvo for t in NAO_TRABALHO)):
            try:
                if alvo not in arquivos:
                    arquivos[alvo] = (
                        os.path.isfile(alvo),
                        os.stat(alvo).st_ino
                        if chaves else None)
                eh_arquivo, inode = arquivos[alvo]
                if eh_arquivo:
                    if chaves and not sinais["trava"] \
                            and inode in chaves:
                        sinais["trava"] = True
                    if not sinais["trabalho"]:
                        # Leitura direta e curta: fdinfo de
                        # cada arquivo aberto, sem montar
                        # objeto de arquivo nem iterar linhas
                        # (app com centenas de fd paga isso
                        # por foto).
                        info = os.open(
                            f"/proc/{pid}/fdinfo/{fd}",
                            os.O_RDONLY)
                        try:
                            dados = os.read(info, 256)
                        finally:
                            os.close(info)
                        for linha in dados.split(b"\n"):
                            if linha.startswith(b"flags:"):
                                # 2 bits baixos: 0=leitura,
                                # 1/2=escrita
                                if int(linha.split()[1],
                                       8) & 0o3:
                                    sinais["trabalho"] = True
                                break
            except (OSError, ValueError, IndexError):
                pass
        if all(v is not False for v in sinais.values()):
            break          # tudo provado: nao varre o resto
    return sinais


def _capturando(pid):
    """Camera/microfone abertos neste processo = em uso."""
    return _sinais_fd(pid)["captura"]


def _imprimindo(pid):
    """Serial/impressora aberta = peca em jogo, ultimo recurso."""
    return _sinais_fd(pid)["serial"]


def _tunel_aberto(pid):
    """Tunel de VPN aberto = rede em jogo, ultimo recurso."""
    return _sinais_fd(pid)["tunel"]


def _vm_aberta(pid):
    """VM ligada aberta = convidado em jogo, ultimo recurso."""
    return _sinais_fd(pid)["vm"]


def _montagem_aberta(pid):
    """Pasta montada (FUSE) aberta = arquivos em jogo,
    ultimo recurso."""
    return _sinais_fd(pid)["fuse"]


def _terminal_aberto(pid):
    """Lado mestre do pty aberto = sessao em jogo,
    ultimo recurso."""
    return _sinais_fd(pid)["terminal"]


def _travas_por_pid():
    """pid -> {inode} das travas dele.

    /proc/locks lista flock/POSIX com o PID do dono;
    trava OFD vem com PID -1 (sem dono visivel) e fica
    de fora. So o inode casa com o fd: o major:minor de
    /proc/locks e o do superbloco e pode diferir do
    st_dev do caminho (overlayfs: trava 00:60, stat
    minor 99, mesmo inode) -- e colisao de inode entre
    sistemas de arquivo so rebaixaria o app pro fim da
    fila, nunca o tornaria imortal. Lido uma vez por
    classificacao, so quando ha candidato rebaixavel."""
    travas = {}
    try:
        with open("/proc/locks") as f:
            linhas = f.readlines()
    except OSError:
        return travas
    for linha in linhas:
        partes = linha.split()
        # 9: FLOCK ADVISORY WRITE 2282 00:5a:10 0 EOF
        if len(partes) < 6:
            continue
        try:
            pid = int(partes[4])
            chave = int(partes[5].split(":")[2])
        except ValueError:
            continue
        if pid > 1:
            travas.setdefault(pid, set()).add(chave)
    return travas


def _arquivo_travado(pid, travas):
    """Trava (flock/POSIX) em arquivo de trabalho = banco
    em jogo, ultimo recurso. Cofre/banco local minimizado
    nao segura fd de escrita, so a trava; trava em
    .cache/.config (lock de instancia unica) e de sistema
    nao conta, igual ao trabalho aberto."""
    if not travas.get(pid):
        return False
    return _sinais_fd(pid, travas=travas)["trava"]

def _inodes_ouvindo():
    """Inodes dos sockets esperando conexao/pacote.

    TCP em LISTEN (estado 0A) e UDP em porta fixa: st 07
    (sem destino), rem 0 e porta local abaixo da faixa
    efemera -- servidor de jogo/DNS/torrent espera pacote
    assim, cliente UDP de DNS usa porta efemera e fica de
    fora. Le os arquivos uma vez por classificacao, so
    quando ha candidato rebaixavel."""
    inodes = set()
    for caminho in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            with open(caminho) as f:
                linhas = f.readlines()[1:]
        except OSError:
            continue
        for linha in linhas:
            partes = linha.split()
            # sl local rem st filas tr:tm retr uid timeout inode
            if len(partes) > 9 and partes[3] == "0A":
                inodes.add(partes[9])
    try:
        with open("/proc/sys/net/ipv4/ip_local_port_range") as f:
            efemera = int(f.read().split()[0])
    except (OSError, ValueError, IndexError):
        efemera = 32768
    for caminho in ("/proc/net/udp", "/proc/net/udp6"):
        try:
            with open(caminho) as f:
                linhas = f.readlines()[1:]
        except OSError:
            continue
        for linha in linhas:
            partes = linha.split()
            if len(partes) <= 9 or partes[3] != "07":
                continue
            try:
                local = int(partes[1].rsplit(":", 1)[1], 16)
                remota = int(partes[2].rsplit(":", 1)[1], 16)
            except ValueError:
                continue
            if 0 < local < efemera and remota == 0:
                inodes.add(partes[9])
    return inodes


def _ouvindo(pid, inodes):
    """Porta ouvindo (TCP LISTEN ou UDP fixa) aberta neste
    processo = esperando conexao/pacote. Socket conectado
    e UDP efemero nao contam: cliente parado continua
    fechando igual."""
    if not inodes:
        return False
    return _sinais_fd(pid, inodes=inodes)["ouvindo"]

def _trabalho_aberto(pid):
    """Arquivo de trabalho aberto pra escrita = nao salvo em risco."""
    return _sinais_fd(pid)["trabalho"]

def _peso_real(pid, rss_mb):
    """MB que voltam se fechar: privado + swap comprimido.

    RSS conta pagina compartilhada em cada processo que a
    mapeia; fechar um deles nao libera o que o outro ainda
    usa. smaps_rollup separa privado de compartilhado e da
    o SwapPss (parte do swap que e dele). Sem leitura
    (permissao/kernel velho), volta o RSS de antes."""
    try:
        valores = {}
        with open(f"/proc/{pid}/smaps_rollup") as f:
            for linha in f:
                if ":" in linha:
                    chave, resto = linha.split(":", 1)
                    partes = resto.split()
                    if partes and partes[0].isdigit():
                        valores[chave] = int(partes[0]) / 1024
        privado = (valores.get("Private_Clean", 0)
                   + valores.get("Private_Dirty", 0))
        if not privado and not valores.get("SwapPss"):
            return rss_mb
        return privado + valores.get("SwapPss", 0) * FATOR_SWAP
    except OSError:
        return rss_mb


def _vivo(pid):
    """Zumbi ja liberou a RAM: conta como morto."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            stat = f.read().decode("utf-8", "replace")
        return stat[stat.rfind(")") + 2] != "Z"
    except (OSError, IndexError):
        return False


def _nascimento(pid):
    """Starttime do processo (mesma conta da foto), ou None
    se ele ja era. Pra checagem rapida de reabrir nao
    confundir pid reaproveitado com o app comprimido."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            stat = f.read().decode("utf-8", "replace")
        resto = stat[stat.rfind(")") + 2:].split()
        if resto[0] == "Z":
            return None
        return int(resto[19]) / CLK
    except (OSError, ValueError, IndexError):
        return None


def _estado_proc(pid):
    """Estado de uma letra do /proc (R/S/D/T/Z...), ou None."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            stat = f.read().decode("utf-8", "replace")
        return stat[stat.rfind(")") + 2]
    except (OSError, IndexError):
        return None


def _quer_fechar(pid):
    """Sinal de fechar pendente no processo?

    Num congelado (SIGSTOP) o SIGTERM nao e entregue: fica
    pendente ate um SIGCONT que ninguem manda. SigPnd e o
    pendente da thread, ShdPnd o do processo inteiro (sinal
    mandado pro pid cai nele) -- confere os dois."""
    pendentes = 0
    try:
        with open(f"/proc/{pid}/status") as f:
            for linha in f:
                if linha.startswith(("SigPnd:", "ShdPnd:")):
                    pendentes |= int(linha.split()[1], 16)
    except (OSError, ValueError, IndexError):
        return False
    return bool(pendentes & _SINAIS_FECHAR)


def _guardiao_vivo(pid, nascimento):
    atual = _nascimento(pid)
    return (atual is not None and nascimento is not None
            and abs(atual - nascimento) <= 0.01)


def _vigia_esperar(guardiao_pid, nascimento):
    """Filho vigia: so espera o guardiao morrer.

    Morte brusca (OOM no PC de 2 GB, crash, kill -9) nao
    roda o soltar_comprimidos da saida limpa: sem vigia, o
    app comprimido ficava SIGSTOP pra sempre. PDEATHSIG
    acorda na hora; a conferencia de 1 s cobre prctl
    indisponivel e pid reaproveitado (nascimento diferente
    = guardiao ja era). SIGTERM no vigia com o guardiao
    vivo nao solta nada: ele so confere e segue esperando.
    Guardiao novo ja de pe no pidfile: o registro e dele,
    o vigia do velho sai sem mexer."""
    try:
        import ctypes
        # PR_SET_PDEATHSIG=1: kernel manda SIGTERM quando o
        # pai (thread que fez o fork) morre.
        ctypes.CDLL(None, use_errno=True).prctl(
            1, signal.SIGTERM, 0, 0, 0)
    except Exception:
        pass
    try:
        with open("/proc/self/oom_score_adj", "w") as f:
            f.write("-500")
    except OSError:
        pass
    class _Acordou(Exception):
        pass

    def _sinal(_s, _q):
        # Levanta pra quebrar o sleep na hora (senao o
        # Python retoma o sleep e a soltura espera o tique
        # de 1 s); quem decide e a conferencia do pai.
        raise _Acordou
    signal.signal(signal.SIGTERM, _sinal)
    signal.signal(signal.SIGINT, _sinal)
    # Pai ja tinha morrido antes do prctl: a conferencia
    # abaixo pega igual, sem depender do sinal.
    while _guardiao_vivo(guardiao_pid, nascimento):
        try:
            time.sleep(1.0)
        except _Acordou:
            pass
    # Soltando: sinal nao interrompe no meio.
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    # Um guardiao novo pode ter subido no lugar (restart):
    # o registro de comprimidos passa a ser dele.
    try:
        with open(os.path.join(BASE, "guardiao-memoria.pid")) as f:
            novo = int(f.read().strip())
        if novo != guardiao_pid and _vivo(novo):
            with open(f"/proc/{novo}/cmdline", "rb") as f:
                if b"guardiao_memoria" in f.read():
                    return
    except (OSError, ValueError):
        pass
    Guardiao().soltar_comprimidos("guardiao morreu (vigia soltou)")


class Guardiao:
    def __init__(self):
        self.hist = {}       # pid -> (cpu_ticks, ultimo_ativo, inicio_id)
        self.ultimo_aviso = 0.0
        self.ultima_acao = 0.0
        self.marcados = {}   # pid -> (oom_score_adj, nascimento)
        self.ultimo_visto = {}  # pid -> (quando, nascimento) na tela
        # pid -> {nascimento, nome, quando, peso_mb, familia}
        self.comprimidos = self._carregar_comprimidos()
        self.acordados = {}  # pid -> quando acordou por fora
        self.ultima_soltura_ram = 0.0
        self.parar = False      # SIGTERM/SIGINT: solta e sai
        self.trava_fd = None    # flock de instancia unica
        self.vigia_pid = None   # filho que solta se ele morrer
        self.vigia_nascimento = None
        self.ultimo_vigia = 0.0

    def _carregar_comprimidos(self):
        try:
            with open(COMPRIMIDOS_ARQ, encoding="utf-8") as f:
                dados = json.load(f)
            return {int(pid): info for pid, info in dados.items()}
        except (OSError, ValueError, AttributeError):
            return {}

    def _salvar_comprimidos(self):
        try:
            os.makedirs(BASE, exist_ok=True)
            with open(COMPRIMIDOS_ARQ + ".tmp", "w",
                      encoding="utf-8") as f:
                json.dump(self.comprimidos, f, ensure_ascii=False)
            os.replace(COMPRIMIDOS_ARQ + ".tmp", COMPRIMIDOS_ARQ)
        except OSError:
            pass

    def observar(self, foto, agora):
        """Atualiza quem esta parado de verdade.

        Duas medidas: ocioso (tempo desde a ultima CPU) e a
        TAXA de CPU na janela. A taxa e a que pega o app que
        acorda a toa: 40 ms de timer a cada 10 s zerava o
        ocioso a cada foto (delta >= 3 ticks) e o app pesado
        nunca era candidato, mesmo usando 0,4% de um nucleo.
        Amostras (quando, cpu) da janela custam nada: foto na
        folga e de 15 em 15 s, ~13 amostras por processo."""
        vivos = set()
        for pid, p in foto.items():
            vivos.add(pid)
            antes = self.hist.get(pid)
            nascimento = agora - p["idade"]
            if antes is None or abs(antes[2] - nascimento) > 2:
                # Novo (ou PID reaproveitado): ainda nao sei se para.
                amostras = [(agora, p["cpu"], p.get("io"))]
                self.hist[pid] = (p["cpu"], agora, nascimento, amostras)
                p["ocioso"] = 0.0
            else:
                cpu_antes, ultimo_ativo, _, amostras = antes
                if p["cpu"] - cpu_antes >= 3:   # >=30 ms de CPU
                    ultimo_ativo = agora
                amostras.append((agora, p["cpu"], p.get("io")))
                corte = agora - JANELA - 30
                while len(amostras) > 2 and amostras[0][0] < corte:
                    amostras.pop(0)
                self.hist[pid] = (p["cpu"], ultimo_ativo, nascimento,
                                  amostras)
                p["ocioso"] = agora - ultimo_ativo
            # Taxa na janela: da amostra mais antiga que ainda
            # esta dentro dela ate agora. Sem span de pelo
            # menos 2/3 da janela, nao julga (None).
            amostras = self.hist[pid][3]
            dentro = [a for a in amostras if a[0] >= agora - JANELA]
            # A amostra logo antes da janela entra tambem: sem
            # ela, foto de 15 em 15 s na folga deixava o span
            # curto demais pra julgar (teste: span 9 s numa
            # janela de 18 s, app imortal de novo).
            antes_janela = [a for a in amostras
                            if a[0] < agora - JANELA]
            if antes_janela and dentro:
                dentro = [antes_janela[-1]] + dentro
            if len(dentro) >= 2 and agora - dentro[0][0] >= JANELA * 2 / 3:
                span = agora - dentro[0][0]
                p["cpu_janela"] = ((p["cpu"] - dentro[0][1]) / CLK
                                   / span * 100)
                p["janela_span"] = span
                # Taxa de IO na mesma janela (KB/s): None se
                # alguma ponta nao leu /proc/pid/io.
                if dentro[0][2] is not None and p.get("io") is not None:
                    p["io_janela"] = max(
                        0.0, (p["io"] - dentro[0][2]) / span / 1024)
                else:
                    p["io_janela"] = None
            else:
                p["cpu_janela"] = None
                p["io_janela"] = None
                p["janela_span"] = 0.0
            # CPU media da vida inteira: parado desde que nasceu
            p["cpu_vida"] = (p["cpu"] / CLK / p["idade"] * 100
                             if p["idade"] > 60 else 99.0)
        for pid in list(self.hist):
            if pid not in vivos:
                del self.hist[pid]

    def anotar_visiveis(self, foto, agora=None):
        """Anota quem esta na tela agora (pra saber quem foi
        usado ha pouco quando minimizar). Devolve
        (visiveis, frente); visiveis None = sem libX11/display,
        frente e o getactivewindow de antes. Chamado na foto
        espacada do daemon: na folga ninguem classifica, e sem
        anotar ali o app usado e minimizado antes do aperto
        pareceria esquecido ha horas."""
        agora = time.time() if agora is None else agora
        visiveis = _pids_janelas_visiveis()
        frente = None
        na_tela = visiveis
        if visiveis is None:
            frente = janela_da_frente()
            na_tela = {frente} if frente else set()
        for pid in na_tela:
            if pid in foto:
                self.ultimo_visto[pid] = (agora,
                                          foto[pid]["nascimento"])
        # Fora da janela de "recente" nao serve mais; PID
        # reaproveitado nao herda (nascimento conferido no uso).
        for pid, (quando, _nasc) in list(self.ultimo_visto.items()):
            if agora - quando > RECENTE_SEG:
                del self.ultimo_visto[pid]
        return visiveis, frente

    def classificar(self, foto):
        """Separa protegidos de candidatos, na ordem de fechar."""
        # Janela visivel na tela e util, nao so a da frente:
        # leitor de PDF ao lado do app em uso esta parado e
        # era fechado no pico. Minimizada nao protege -- mas
        # minimizada ha pouco vai pro fim da fila (abaixo).
        agora = time.time()
        visiveis, frente = self.anotar_visiveis(foto, agora)
        protegidos = _familia(foto, os.getpid())
        if visiveis is None:
            if frente:
                protegidos |= _familia(foto, frente)
        else:
            for pid in visiveis:
                if pid in foto:
                    protegidos |= _familia(foto, pid)
        # Familia de quem foi visto na tela ha pouco: o
        # candidato pode ser filho da janela (aba do
        # navegador minimizado), nao a janela em si.
        recentes = set()
        for pid, (quando, nascimento) in self.ultimo_visto.items():
            if (agora - quando <= RECENTE_SEG and pid in foto
                    and foto[pid]["nascimento"] == nascimento):
                recentes |= _familia(foto, pid)
        # Titulo com marca de nao salvo: trabalho na RAM que
        # nem o fd nem a lista de editores enxergam. So o
        # dono do titulo, nao a familia (aba com * no titulo
        # nao escuda renderizador).
        sujos = _pids_nao_salvos()
        # Wine com .exe de verdade aberto: a infra dele e util.
        # O comando do .exe nao traz a palavra "wine" (e so o
        # caminho do programa), entao quem decide e _exe_em_uso.
        wine_app = any(_exe_em_uso(p) for p in foto.values())
        # Mapa de filhos uma vez: candidato com filho protegido
        # nao pode fechar (o SIGTERM vai na familia inteira).
        filhos = {}
        for p in foto.values():
            filhos.setdefault(p["ppid"], []).append(p["pid"])
        # Provas de fd: uma varredura por processo nesta
        # foto, respondendo trabalho/captura/ouvindo/
        # serial/tunel/VM/montagem/trava/terminal de uma
        # vez (antes eram ate 9 varreduras do mesmo
        # /proc/pid/fd). As tabelas de sockets ouvindo e
        # de travas so sao lidas se aparecer candidato
        # rebaixavel, uma vez por foto; varredura feita
        # sem tabela (cache/Wine, so trabalho/captura) e
        # refeita uma vez se a prova com tabela for
        # pedida depois pro mesmo processo.
        sinais_cache = {}
        tabelas = [None]

        def sinal(pid, chave):
            if chave in ("ouvindo", "trava") \
                    and tabelas[0] is None:
                tabelas[0] = (_inodes_ouvindo(),
                              _travas_por_pid())
            sinais = sinais_cache.get(pid)
            if sinais is None or sinais[chave] is None:
                if tabelas[0] is not None:
                    sinais = _sinais_fd(pid, *tabelas[0])
                else:
                    sinais = _sinais_fd(pid)
                sinais_cache[pid] = sinais
            return sinais[chave]

        def trabalho(pid):
            return sinal(pid, "trabalho")

        def captura(pid):
            return sinal(pid, "captura")

        def familia_com(raiz, prova):
            # Filho que espera rebaixa o pai parado: fechar
            # o pai derruba o filho junto. Nao e protecao
            # absoluta (filho_protegido), e ultimo recurso.
            if prova(raiz):
                return True
            pilha = list(filhos.get(raiz, []))
            vistos = set()
            while pilha:
                pid = pilha.pop()
                if pid in vistos or pid not in foto:
                    continue
                vistos.add(pid)
                pilha.extend(filhos.get(pid, []))
                if prova(pid):
                    return True
            return False

        def familia_sinal(raiz, chave):
            return familia_com(
                raiz, lambda pid: sinal(pid, chave))

        def familia_ouvindo(raiz):
            return familia_sinal(raiz, "ouvindo")

        def familia_serial(raiz):
            return familia_sinal(raiz, "serial")

        def familia_tunel(raiz):
            return familia_sinal(raiz, "tunel")

        def familia_vm(raiz):
            return familia_sinal(raiz, "vm")

        def familia_fuse(raiz):
            return familia_sinal(raiz, "fuse")

        def familia_trava(raiz):
            return familia_sinal(raiz, "trava")

        def familia_terminal(raiz):
            return familia_sinal(raiz, "terminal")

        def familia_captura(raiz):
            return familia_sinal(raiz, "captura")

        def filho_protegido(raiz, so_comprime=False):
            pilha = list(filhos.get(raiz, []))
            vistos = set()
            while pilha:
                pid = pilha.pop()
                if pid in vistos or pid not in foto:
                    continue
                vistos.add(pid)
                pilha.extend(filhos.get(pid, []))
                d = foto[pid]
                dbase = (os.path.basename(d["cmd"].split()[0])
                         if d["cmd"].split() else d["comm"])
                # Filho util: CPU de verdade na janela inteira
                # (musica, download, render). Acordada de timer
                # (<0,5%) nao segura ninguem; sem janela medida
                # (recem-nascido), nao julga -- so a prova conta.
                util = (d.get("cpu_janela") is not None
                        and d["cpu_janela"] >= CPU_PARADO
                        and d["idade"] > JANELA)
                # Filho streaming/baixando com CPU baixa tambem
                # e util; filho cache indexando, nao.
                if (d.get("io_janela") is not None
                        and d["io_janela"] >= IO_UTIL_KBS
                        and d["idade"] > JANELA
                        and d["comm"] not in CACHE
                        and dbase not in CACHE):
                    util = True
                if (util
                        # Filho nao salvo segura o pai comum,
                        # mas nao o pai so-comprime: comprime
                        # junto, sem fechar (rascunho na RAM
                        # nao torna a familia imortal).
                        or (not so_comprime and pid in sujos)
                        or pid in protegidos
                        or d["comm"] in PROTEGIDOS
                        or dbase in PROTEGIDOS
                        # Filho documento segura o pai comum,
                        # mas nao o pai so-comprime: comprime
                        # junto, sem fechar (subprocesso do
                        # Bambu/editor nao torna ele imortal).
                        or (not so_comprime and _documento(d))
                        or any(c in d["cmd"] for c in CAMADA_RETRO)
                        # Filho .exe/jogo segura o pai comum
                        # (wineserver nao congela com o jogo),
                        # mas nao segura o proprio .exe parado:
                        # sub-.exe dele comprime junto, sem fechar.
                        or (not so_comprime and _exe_em_uso(d))
                        or (not so_comprime and _jogo_em_uso(d))
                        # Filho mensageiro segura o pai comum;
                        # mas nao o pai so-comprime: comprime
                        # junto, sem fechar.
                        or (not so_comprime and _espera_mensagem(d))
                        # Filho servidor segura o pai comum
                        # (cache/Wine nao derruba quem espera
                        # conexao junto); mas nao o pai
                        # so-comprime: comprime junto, sem
                        # fechar.
                        or (not so_comprime
                            and sinal(pid, "ouvindo"))
                        # Filho impressora/serial segura o
                        # pai comum (cache/Wine nao derruba
                        # a peca junto); mas nao o pai
                        # so-comprime: comprime junto, sem
                        # fechar.
                        or (not so_comprime
                            and sinal(pid, "serial"))
                        # Filho VPN/tunel segura o pai comum
                        # (cache/Wine nao derruba o tunel
                        # junto); mas nao o pai
                        # so-comprime: comprime junto, sem
                        # fechar.
                        or (not so_comprime
                            and sinal(pid, "tunel"))
                        # Filho VM segura o pai comum
                        # (cache/Wine nao derruba o
                        # convidado junto); mas nao o pai
                        # so-comprime: comprime junto, sem
                        # fechar.
                        or (not so_comprime
                            and sinal(pid, "vm"))
                        # Filho montagem/FUSE segura o pai
                        # comum (cache/Wine nao derruba a
                        # pasta montada junto); mas nao o pai
                        # so-comprime: comprime junto, sem
                        # fechar.
                        or (not so_comprime
                            and sinal(pid, "fuse"))
                        # Filho com arquivo travado segura o
                        # pai comum (cache/Wine nao derruba o
                        # cofre/banco junto); mas nao o pai
                        # so-comprime: comprime junto, sem
                        # fechar.
                        or (not so_comprime
                            and sinal(pid, "trava"))
                        # Filho terminal/sessao segura o pai
                        # comum (cache/Wine nao derruba o
                        # shell/ssh junto); mas nao o pai
                        # so-comprime: comprime junto, sem
                        # fechar.
                        or (not so_comprime
                            and sinal(pid, "terminal"))
                        # Filho navegador principal segura o pai
                        # comum; mas nao o pai so-comprime:
                        # comprime junto, sem fechar. E o
                        # proprio navegador nao se segura pelos
                        # filhos de infra dele.
                        or (not so_comprime
                            and _navegador_principal(d)
                            and not _navegador_sem_aba(foto[raiz]))
                        # Filho aba pesada segura o pai comum;
                        # mas nao o pai so-comprime (principal
                        # do navegador): comprime junto, sem
                        # fechar.
                        or (not so_comprime
                            and _aba_navegador(d))
                        # Filho suspenso (Ctrl-Z) segura o pai
                        # comum; mas nao o pai so-comprime:
                        # comprime junto, sem fechar e sem
                        # acordar na volta (ja_suspensos).
                        or (not so_comprime
                            and d["estado"] == "T"
                            and d["rss"] >= 10)
                        # Filho em chamada/gravacao segura o pai
                        # comum; mas nao o pai so-comprime (que
                        # comprime so a pagina, sem congelar):
                        # comprime junto, sem fechar.
                        or (not so_comprime and captura(pid))
                        or (not so_comprime and trabalho(pid))):
                    return True
            return False

        candidatos = []
        for p in foto.values():
            comm, cmd = p["comm"], p["cmd"]
            base = os.path.basename(cmd.split()[0]) if cmd.split() else comm
            # .exe/jogo: progresso nao salvo invisivel pro
            # Linux, entao NUNCA fecha -- mas parado de
            # verdade ele comprime igual app esquecido (era
            # imortal e segurava a RAM no aperto). So
            # comprime: fora da fase de fechar e da marca OOM.
            so_comprime = (_exe_em_uso(p) or _jogo_em_uso(p)
                           or _documento(p))
            if (p["pid"] in protegidos
                    or p["pid"] in self.comprimidos
                    # Acordou/fecharam por fora ha pouco:
                    # folga pra fechar/usar sem recongelar no
                    # meio; depois volta pra fila normal.
                    or (p["pid"] in self.acordados
                        and agora - self.acordados[p["pid"]]
                        < ACORDADO_FOLGA)
                    or p["pid"] <= 2
                    or comm in PROTEGIDOS or base in PROTEGIDOS
                    or any(c in cmd for c in CAMADA_RETRO)
                    or p["rss"] < 10):
                continue
            # Parado de verdade: sem CPU ha OCIOSO, ou taxa
            # quase zero na janela inteira (acorda a toa nao
            # e util), ou parado desde que nasceu. Idade maior
            # que a janela: app recem-aberto nao e julgado.
            taxa_parada = (
                p.get("cpu_janela") is not None
                and p["cpu_janela"] < CPU_PARADO
                and p["idade"] > JANELA)
            parado = p["ocioso"] >= OCIOSO or taxa_parada or (
                p["idade"] > 300 and p["cpu_vida"] < 0.3)
            # .exe/jogo so entra parado de verdade: o atalho
            # "maior parado" (ocioso 60 s, 150 MB) nao vale
            # pra ele -- jogo carregando/trabalhando nao
            # congela no meio. Ja suspenso (T) pode comprimir.
            if so_comprime and not parado \
                    and p["estado"] != "T":
                continue
            if comm in CACHE or base in CACHE:
                cat, motivo = 1, "cache parado"
            elif (comm.lower() in WINE_INFRA or base.lower() in WINE_INFRA) and not wine_app:
                cat, motivo = 2, ".exe/Wine ocioso (nenhum programa aberto)"
            elif _aba_navegador(p):
                if not (parado or p["ocioso"] >= 60):
                    continue
                cat, motivo = 3, "aba pesada parada"
            elif p["estado"] == "T" and p["rss"] >= 80:
                # Suspenso pelo usuario (Ctrl-Z/kill -STOP):
                # era fechavel (marca OOM 450; compressao
                # falhando, suspenso de 79 MB fechou junto
                # do cache e o estado se perdeu). Agora SO
                # COMPRIME igual ao app parado, mantendo a
                # categoria 5: nunca fecha, sem marca OOM,
                # e descomprimir nao desfaz a suspensao
                # dele (ja_suspensos no registro, abaixo).
                cat, motivo = 5, "processo suspenso"
                so_comprime = True
            elif parado:
                cat = 4
                # App parado comum e o app da correcao do
                # Gustavo ("nao e para fechar app, comprime
                # ele"): era fechavel (marca OOM 500;
                # compressao falhando, app de 74 MB fechou
                # junto do cache e o estado se perdeu).
                # Agora SO COMPRIME igual documento/.exe:
                # congela comprimido, nunca fecha, sem
                # marca OOM, volta do ponto onde estava
                # quando a RAM cai ou a janela reaparece.
                # Quem espera (mensageiro/servidor/etc.)
                # ainda desce pra cat 6 sem congelar, abaixo.
                so_comprime = True
                if p.get("cpu_janela") is None:
                    motivo = "app parado em segundo plano"
                else:
                    tempo = (f"{p['janela_span'] / 60:.0f} min"
                             if p["janela_span"] >= 90
                             else f"{p['janela_span']:.0f} s")
                    motivo = ("app parado em segundo plano "
                              f"({p['cpu_janela']:.1f}% de CPU em "
                              f"{tempo})").replace(".", ",")
            elif (p["ocioso"] >= 60 or taxa_parada) and p["rss"] >= 150:
                # Maior parado: ocioso ha 60 s mas ainda nao
                # parado de verdade (senao era cat 4). Era o
                # ultimo fechavel com estado do usuario
                # (marca OOM 400; compressao falhando,
                # fechava junto do cache) e, comprimindo,
                # congelava (SIGSTOP) um app largado ha so
                # 1 min. Agora SO COMPRIME igual ao app
                # parado, mantendo a categoria 6 (ultimo da
                # fila): pagina so (esperando, abaixo), sem
                # congelar -- se ele acordar, toca na pagina
                # e ela volta do zram; nunca fecha, sem
                # marca OOM. Fechar sobrou pra cache/Wine
                # ocioso, que nao tem estado do usuario.
                cat, motivo = 6, "maior parado (ultimo recurso)"
                so_comprime = True
            else:
                continue
            # Quem espera (mensagem/conexao/serial/tunel/VM/
            # montagem/trava/terminal) comprime sem congelar:
            # o trabalho dele e responder quando algo chega.
            esperando = False
            # Aba pesada parada: era fechavel (marca OOM
            # 550; compressao falhando, aba de 74 MB fechou
            # junto do cache e formulario/scroll se perdeu)
            # e, comprimindo, congelava o renderizador.
            # Agora SO COMPRIME igual ao navegador inteiro,
            # mantendo a categoria 3: pagina so (esperando,
            # sem SIGSTOP), nunca fecha, sem marca OOM.
            # Quem espera (servidor/trava/etc.) abaixo pode
            # rebaixar pra categoria 6, tambem sem congelar.
            if cat == 3 and _aba_navegador(p):
                esperando = True
                so_comprime = True
            # Maior parado (cat 6): pagina so, sem congelar
            # (ver ramo acima). Quem espera de verdade
            # (mensageiro/servidor/etc.) abaixo mantem o
            # mesmo esperando e so troca o motivo.
            if cat == 6 and motivo.startswith("maior parado"):
                esperando = True
                so_comprime = True
            # Mensageiro/e-mail/sync esperando mensagem: fim
            # da fila, comprime so a pagina e NUNCA fecha --
            # era fechavel no ultimo recurso (marca OOM 400;
            # compressao falhando, Telegram de 74 MB fechou
            # antes do outro app parado e parou de receber).
            # Suspenso (cat 5) e cache/Wine continuam antes.
            if cat in (3, 4, 6) and _espera_mensagem(p):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("esperando mensagem "
                                  "(ultimo recurso)")
            # Navegador inteiro so no ultimo recurso e SO
            # COMPRIME, igual terminal: aba pesada (cat 3)
            # e app esquecido (cat 4) vem antes de mexer
            # em todas as abas de uma vez. Era fechavel
            # (marca OOM 400; compressao falhando, Firefox
            # de 74 MB fechou antes do outro app parado e
            # as abas cairam junto) e, comprimindo,
            # congelava. Pagina so, sem SIGSTOP:
            # push/sync/download que chega acorda e a
            # pagina volta do zram. Cache/Wine (cat 1/2)
            # nao descem; aba (cat 3) nao e o principal.
            if cat in (4, 6) and _navegador_sem_aba(p):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("navegador inteiro "
                                  "(ultimo recurso)")
            # Servidor esperando conexao: CPU/IO ~0 porque
            # esperar e o trabalho dele (dev server,
            # LocalSend, compartilhamento). Fim da fila e
            # SO COMPRIME, igual mensageiro: era fechavel
            # no ultimo recurso (marca OOM 400; compressao
            # falhando, servidor de 75 MB fechou antes do
            # outro app parado e parou de responder).
            # Pagina so, sem SIGSTOP: a conexao que chega
            # acorda e a pagina volta do zram. Cache/Wine
            # (cat 1/2) nao descem, e socket so
            # conectado/UDP efemero nao conta.
            if (cat in (3, 4, 6) and familia_ouvindo(p["pid"])
                    and not _navegador_sem_aba(p)):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("esperando conexao "
                                  "(ultimo recurso)")
            # Impressora 3D/serial aberta: CPU ~0 e IO de
            # serial abaixo do escudo de streaming, mas
            # fechar mata a peca no meio. Fim da fila e
            # SO COMPRIME, igual servidor: era fechavel
            # no ultimo recurso (marca OOM 400;
            # compressao falhando, host de impressora de
            # 74 MB fechou antes do outro app parado e a
            # peca morreu no meio). Pagina so, sem
            # SIGSTOP: o comando que chega pela serial
            # acorda e a pagina volta do zram. Cache/Wine
            # (cat 1/2) nao descem, terminal//dev/null
            # nao contam.
            if (cat in (3, 4, 6) and familia_serial(p["pid"])
                    and not _navegador_sem_aba(p)):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("impressora/serial aberta "
                                  "(ultimo recurso)")
            # VPN/tunel aberto: CPU ~0 e IO so de
            # keepalive, mas fechar derruba o tunel e a
            # rede junto. Fim da fila e SO COMPRIME,
            # igual impressora: era fechavel no ultimo
            # recurso (marca OOM 400; compressao
            # falhando, VPN de 74 MB fechou antes do
            # outro app parado e a rede caiu junto).
            # Pagina so, sem SIGSTOP: o pacote que chega
            # pelo tunel acorda e a pagina volta do
            # zram. Cache/Wine (cat 1/2) nao descem,
            # /dev/null nao conta.
            if (cat in (3, 4, 6) and familia_tunel(p["pid"])
                    and not _navegador_sem_aba(p)):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("vpn/tunel aberto "
                                  "(ultimo recurso)")
            # Maquina virtual aberta: convidado parado usa
            # CPU/IO ~0, mas fechar derruba o convidado sem
            # desligar. Fim da fila e SO COMPRIME, igual
            # VPN: era fechavel no ultimo recurso (marca
            # OOM 400; compressao falhando, VM de 74 MB
            # fechou antes do outro app parado e o
            # convidado caiu junto). Pagina so, sem
            # SIGSTOP: o convidado que acorda toca na
            # pagina e ela volta do zram. Cache/Wine
            # (cat 1/2) nao descem, /dev/null nao conta.
            if (cat in (3, 4, 6) and familia_vm(p["pid"])
                    and not _navegador_sem_aba(p)):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("maquina virtual aberta "
                                  "(ultimo recurso)")
            # Pasta montada aberta: CPU/IO ~0, mas fechar
            # derruba a montagem e os arquivos abertos
            # nela. Fim da fila e SO COMPRIME, igual VM:
            # era fechavel no ultimo recurso (marca OOM
            # 400; compressao falhando, montagem de 74 MB
            # fechou antes do outro app parado e a pasta
            # caiu junto). Pagina so, sem SIGSTOP: o
            # acesso que chega na pasta acorda e a pagina
            # volta do zram. Cache/Wine (cat 1/2) nao
            # descem, /dev/null nao conta.
            if (cat in (3, 4, 6) and familia_fuse(p["pid"])
                    and not _navegador_sem_aba(p)):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("pasta montada aberta "
                                  "(ultimo recurso)")
            # Arquivo travado: CPU/IO ~0 e sem fd de
            # escrita, mas fechar derruba o cofre/banco
            # aberto no meio. Fim da fila e SO COMPRIME,
            # igual montagem: era fechavel no ultimo
            # recurso (marca OOM 400; compressao falhando,
            # cofre de 74 MB fechou antes do outro app
            # parado e o banco caiu junto). Pagina so, sem
            # SIGSTOP: a trava continua valendo comprimido
            # e quem tenta abrir o arquivo espera igual.
            # Cache/Wine (cat 1/2) nao descem, trava em
            # .cache nao conta.
            if (cat in (3, 4, 6) and familia_trava(p["pid"])
                    and not _navegador_sem_aba(p)):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("arquivo travado "
                                  "(ultimo recurso)")
            # Terminal/sessao aberta: CPU/IO ~0 esperando
            # no prompt, mas fechar derruba shell/ssh/jobs
            # dentro dele. Fim da fila e SO COMPRIME,
            # igual trava: era fechavel no ultimo recurso
            # (marca OOM 400; compressao falhando,
            # terminal de 74 MB fechou antes do outro app
            # parado e a sessao caiu junto). Pagina so,
            # sem SIGSTOP: a sessao segue aberta comprimida
            # e a pagina volta do zram quando o shell
            # acordar. Cache/Wine (cat 1/2) nao descem,
            # escravo /dev/pts/N nao conta.
            if (cat in (3, 4, 6) and familia_terminal(p["pid"])
                    and not _navegador_sem_aba(p)):
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("terminal/sessao aberta "
                                  "(ultimo recurso)")
            # Streaming/download/chamada minimizado: CPU ~0,
            # sem janela, sem arquivo pra escrita -- so IO
            # continuo. Cache (cat 1) e Wine ocioso (cat 2)
            # nao ganham escudo: indexar nao e trabalho do
            # usuario. Leitura fraca de timer (<8 KB/s)
            # continua fechando.
            if (cat >= 3 and p.get("io_janela") is not None
                    and p["io_janela"] >= IO_UTIL_KBS
                    and p["idade"] > JANELA):
                continue
            # Chamada/gravacao minimizada: CPU ~0 e IO de
            # audio abaixo do escudo acima -- quem prova o
            # uso e a camera/microfone abertos. Era protegido
            # absoluto e nunca comprimia (chamada esquecida
            # de 74 MB imortal, uso preso em 90,0%). Chamada
            # de verdade usa CPU/IO (escudo acima) ou foi
            # vista ha pouco: continua protegida. Parada de
            # verdade, comprime SO A PAGINA (esperando, sem
            # SIGSTOP: congelar derrubaria a chamada quando
            # ela voltar; a pagina volta do zram quando o
            # audio/video tocar nela) e nunca fecha, sem
            # marca OOM. Cache (cat 1) e Wine ocioso (cat 2)
            # nao ganham escudo, e reproducao aberta
            # (musica pausada) nao conta: so captura.
            if cat >= 3 and familia_captura(p["pid"]):
                if ((not parado and p["estado"] != "T")
                        or p["pid"] in recentes):
                    continue
                esperando = True
                so_comprime = True
                cat, motivo = 6, ("camera/microfone aberto "
                                  "parado (ultimo recurso)")
            # Trabalho nao salvo (marca no titulo ou arquivo
            # aberto pra escrita): era protegido absoluto e
            # nunca comprimia, segurando a RAM no aperto.
            # Comprimir preserva o rascunho: parado de
            # verdade e nao recente, vira "so comprime"
            # igual documento/.exe (nunca fecha, sem marca
            # OOM). Trabalhando/recente continua protegido,
            # e cache/Wine (cat 1/2) nao ganha o escudo.
            if p["pid"] in sujos or trabalho(p["pid"]):
                if (cat <= 2
                        or (not parado and p["estado"] != "T")
                        or p["pid"] in recentes):
                    continue
                so_comprime = True
                motivo = "trabalho nao salvo parado"
            if any(pid in self.comprimidos
                   for pid in _descendentes(foto, p["pid"])):
                continue      # pai de comprimido: nao mexe
            if filho_protegido(p["pid"], so_comprime):
                # Fechar o pai derruba o filho junto (editor com
                # documento aberto, .exe em uso, camada do
                # sistema, ou filho util tocando/baixando):
                # pula pro proximo da fila.
                continue
            # Peso real so agora (candidato de verdade): ler
            # smaps de todo processo a cada foto custaria o
            # que a foto espacada economiza.
            p["peso_proprio"] = _peso_real(p["pid"], p["rss"])
            p["nome"] = (base if comm.startswith(("python", "node"))
                         and base != comm else comm)
            p["esperando"] = esperando
            p["so_comprime"] = so_comprime
            if so_comprime:
                motivo += " (parado: só comprime, nunca fecha)"
            candidatos.append([cat, p, motivo])
        # O peso que volta e o da FAMILIA que morre junto, nao
        # so o do pai: fechar manda SIGTERM em pai + filhos,
        # entao pai parado de 45 MB com filho parado de 69 MB
        # libera 114 MB -- pelo peso do pai so, o lote nao
        # sabia disso, o filho entrava como candidato separado
        # e o guardiao fechava cache + filho + outro app (pai
        # orfao vivo) pra liberar o que cache + familia ja
        # liberava (teste 2 GB, pico 95,5%: 3 mortos, uso
        # 87,5%, quando 2 bastavam). Filho de candidato sai da
        # fila (ja morre com o pai), a menos que ele seja mais
        # descartavel que o pai (cache dentro de app parado:
        # fechar so o cache continua valendo).
        por_pid = {p["pid"]: (cat, p) for cat, p, _m in candidatos}
        finais = []
        for cat, p, motivo in candidatos:
            ancestral = foto[p["pid"]]["ppid"]
            coberto = False
            while ancestral in foto and ancestral > 1:
                if (ancestral in por_pid
                        and por_pid[ancestral][0] <= cat):
                    coberto = True
                    break
                ancestral = foto[ancestral]["ppid"]
            if coberto:
                continue
            familia = p["peso_proprio"]
            pilha = list(filhos.get(p["pid"], []))
            vistos = set()
            while pilha:
                pid = pilha.pop()
                if pid in vistos or pid not in foto:
                    continue
                vistos.add(pid)
                pilha.extend(filhos.get(pid, []))
                if pid not in protegidos:
                    familia += _peso_real(pid, foto[pid]["rss"])
            p["peso"] = familia
            # Descartavel (cache/Wine) e aba vale comprimir por
            # menos: 15 MB reais de cache sao melhores que
            # fechar um app do usuario por 100. App parado
            # so fecha se liberar de verdade -- contando a
            # familia, que e o que volta.
            if p["peso"] < (10 if cat <= 3 else MIN_MB):
                # .exe/jogo pequeno nao entra no lote de
                # fechar em conjunto: comprimir pouco nao
                # vale congelar o jogo, e fechar nunca.
                # Mensageiro/servidor/impressora/VPN/VM/
                # montagem/trava/terminal/navegador pequeno e
                # diferente: pageout sem congelar nao
                # atrapalha receber/responder/imprimir/
                # manter o tunel/convidado/pasta/trava/
                # sessao/abas, e
                # fora da fila ele era imortal abaixo do
                # minimo -- entra em conjunto no fim dela
                # (cat 7).
                if p.get("so_comprime"):
                    servidor = motivo.startswith(
                        "esperando conexao")
                    impressora = motivo.startswith(
                        "impressora/serial")
                    vpn = motivo.startswith("vpn/tunel")
                    vm = motivo.startswith("maquina virtual")
                    montagem = motivo.startswith(
                        "pasta montada")
                    trava = motivo.startswith(
                        "arquivo travado")
                    terminal = motivo.startswith(
                        "terminal/sessao")
                    navegador = motivo.startswith(
                        "navegador inteiro")
                    # App comum pequeno parado: igual ao
                    # grande, so comprime em conjunto no fim
                    # da fila (era fechavel em conjunto).
                    # Documento/.exe/jogo pequeno continua
                    # fora: comprimir pouco nao vale congelar.
                    app_parado = (
                        motivo.startswith("app parado")
                        and not (_documento(p)
                                 or _exe_em_uso(p)
                                 or _jogo_em_uso(p)))
                    # Aba pequena parada: igual a pesada, so
                    # comprime em conjunto no fim da fila
                    # (sumia dela abaixo dos 10 MB da cat 3).
                    # O piso dela e menor (6 MB): o minimo da
                    # categoria ja e 10, nao 30.
                    aba = motivo.startswith("aba pesada")
                    # Suspenso pesado de RSS mas leve de peso
                    # proprio (pagina compartilhada): igual
                    # ao app pequeno, so comprime em
                    # conjunto no fim da fila em vez de
                    # sumir dela.
                    suspenso = motivo.startswith(
                        "processo suspenso")
                    # Maior parado leve de peso proprio (RSS
                    # >= 150 MB quase todo compartilhado):
                    # igual ao suspenso, so comprime em
                    # conjunto no fim da fila.
                    maior = motivo.startswith("maior parado")
                    if not ((_espera_mensagem(p) or servidor
                             or impressora or vpn or vm
                             or montagem or trava or terminal
                             or navegador or app_parado
                             or suspenso or maior)
                            and p["peso"] >= 12
                            or aba and p["peso"] >= 6):
                        continue
                    cat = 7
                    motivo = (("aba pequena parada "
                               if aba else
                               "suspenso parado "
                               if suspenso else
                               "maior parado leve "
                               if maior else
                               "app pequeno parado "
                               if app_parado else
                               "servidor pequeno esperando "
                               "conexao "
                               if servidor else
                               "impressora pequena aberta "
                               if impressora else
                               "vpn pequena com tunel aberto "
                               if vpn else
                               "vm pequena aberta "
                               if vm else
                               "montagem pequena aberta "
                               if montagem else
                               "trava pequena em arquivo "
                               "aberto "
                               if trava else
                               "terminal pequeno com sessao "
                               "aberta "
                               if terminal else
                               "navegador pequeno aberto "
                               if navegador else
                               "mensageiro pequeno esperando ")
                              + "(ultimo recurso, em conjunto) "
                              "(parado: só comprime, "
                              "nunca fecha)")
                # Pequeno parado sozinho nao valia fechar,
                # mas em conjunto eles sao a memoria que
                # falta: seis esquecidos de 22 MB = 132 MB,
                # e sem eles o guardiao fechava so o cache
                # e ficava preso acima de 90% (teste 1 GB:
                # pico 95,9% -> 92,5%, nenhum candidato).
                # Fim da fila (cat 7): o lote so fecha
                # quantos faltam, e se cache/app grande ja
                # resolveu, nenhum pequeno morre. So app
                # comum (cat 4): navegador ja virou cat 6 e
                # nao desce pra ca.
                elif cat == 4 and p["peso"] >= 12:
                    cat = 7
                    motivo = ("app pequeno parado "
                              "(ultimo recurso, em conjunto)")
                elif (cat == 6 and p["peso"] >= 12
                        and motivo.startswith(
                            ("esperando conexao",
                             "impressora/serial",
                             "vpn/tunel",
                             "maquina virtual",
                             "pasta montada",
                             "arquivo travado",
                             "terminal/sessao",
                             "navegador inteiro"))):
                    # Servidor/impressora/VPN/VM/montagem/trava/terminal/navegador pequeno
                    # nao pode sumir da fila (imortal abaixo
                    # do minimo): em conjunto, no fim dela.
                    cat = 7
                    motivo = ("servidor pequeno esperando "
                              "conexao (ultimo recurso, "
                              "em conjunto)"
                              if motivo.startswith(
                                  "esperando conexao")
                              else "impressora pequena aberta "
                              "(ultimo recurso, em conjunto)"
                              if motivo.startswith(
                                  "impressora/serial")
                              else "vpn pequena com tunel "
                              "aberto (ultimo recurso, "
                              "em conjunto)"
                              if motivo.startswith("vpn/tunel")
                              else "vm pequena aberta "
                              "(ultimo recurso, "
                              "em conjunto)"
                              if motivo.startswith(
                                  "maquina virtual")
                              else "montagem pequena aberta "
                              "(ultimo recurso, "
                              "em conjunto)"
                              if motivo.startswith(
                                  "pasta montada")
                              else "trava pequena em arquivo "
                              "(ultimo recurso, "
                              "em conjunto)"
                              if motivo.startswith(
                                  "arquivo travado")
                              else "terminal pequeno com sessao "
                              "aberta (ultimo recurso, "
                              "em conjunto)"
                              if motivo.startswith(
                                  "terminal/sessao")
                              else "navegador pequeno aberto "
                              "(ultimo recurso, em conjunto)")
                else:
                    continue  # fechar nao libera quase nada
            # Usado ha pouco vai pro fim da categoria: pelo
            # peso so, o recente pesado fechava antes do
            # esquecido leve (teste: 96,2% -> 84,2%, recente
            # morto e esquecido vivo). Nao e protecao: se o
            # lote ainda precisar, ele fecha depois.
            recente = p["pid"] in recentes
            if recente:
                motivo += " (usado ha pouco, fica por ultimo)"
            finais.append((cat, (1 if recente else 0, -p["peso"]),
                           p, motivo))
        finais.sort(key=lambda c: (c[0], c[1]))
        return finais, frente, protegidos

    def marcar_descartaveis(self, foto, limpar=False):
        """oom_score_adj alto nos descartaveis: se o kernel tiver
        que escolher um pra matar, escolhe cache/Wine ocioso,
        nao a Dock. E DESMARCA quem deixou de ser descartavel:
        a marca e so enquanto o app esta parado no aperto.
        Antes ela ficava pra sempre -- app parado marcado com
        500 voltava a ser util (documento aberto, janela da
        frente) e continuava 500, na frente do cache parado
        (350) na fila do kernel; e com o uso caindo pra 50%
        as marcas sobreviviam do mesmo jeito (teste simulado
        85% -> util -> 50%: 500/350 o tempo todo). Voltar a
        zero o dono do processo pode (negativo e que pede
        root). limpar=True (uso abaixo de 80%): nenhuma marca
        fica, o aperto que voltar remarca na hora."""
        novos = {}
        if not limpar:
            try:
                candidatos, _frente, protegidos = self.classificar(foto)
            except Exception:
                return
            for cat, _neg, p, _motivo in candidatos:
                # So-comprime nao ganha marca: kernel matando
                # o .exe/jogo e fechar sem aviso, o que a
                # regra dele proibe. Familia dele idem (a
                # marca desce pros filhos abaixo).
                if p.get("so_comprime"):
                    continue
                # Marca DESCE com a categoria: cache (cat 1) e
                # o primeiro que o guardiao fecharia, entao e
                # o mais "matavel" pro kernel (650); app parado
                # (cat 4) fica em 500 e o ultimo recurso (cat
                # 6) em 400. Somar a categoria invertia a fila
                # no kernel: app 500 na frente do cache 350.
                adj = 700 - cat * 50
                # A marca e da FAMILIA que morre junto, nao so
                # do pai: fechar manda SIGTERM em pai + filhos,
                # mas a marca ia so no pai -- filho parado de
                # 69 MB ficava com adj 0, e se o kernel
                # precisasse matar alguem, matava cache, depois
                # o pai, e o filho orfao continuava pesando
                # atras do documento/app em uso na fila dele
                # (teste a 85%: pai 500, cache 650, filho 0).
                # Filho com marca propria maior (cache dentro
                # de app parado, 650) nao e rebaixado pra do
                # pai; protegido e filho miudo (<10 MB) ficam
                # fora, igual ao piso de candidato.
                for pid in _descendentes(foto, p["pid"]):
                    d = foto.get(pid)
                    if (d is None or pid in protegidos
                            or (pid != p["pid"] and d["rss"] < 10)):
                        continue
                    if novos.get(pid, (0,))[0] < adj:
                        novos[pid] = (adj, d["nascimento"])
        for pid, (_adj, nascimento) in list(self.marcados.items()):
            if pid in novos:
                continue
            del self.marcados[pid]
            # PID reaproveitado nao herda a desmarcacao: so
            # escreve se for o mesmo processo que foi marcado.
            if pid in foto and foto[pid]["nascimento"] == nascimento:
                try:
                    with open(f"/proc/{pid}/oom_score_adj", "w") as f:
                        f.write("0")
                except OSError:
                    pass
        for pid, (adj, nascimento) in novos.items():
            if self.marcados.get(pid, (None,))[0] == adj:
                continue
            try:
                with open(f"/proc/{pid}/oom_score_adj", "w") as f:
                    f.write(str(adj))
                self.marcados[pid] = (adj, nascimento)
            except OSError:
                pass

    def avisar(self, titulo, texto):
        os.makedirs(BASE, exist_ok=True)
        dados = {"tipo": "notificacao", "titulo": titulo, "texto": texto,
                 "duracao": 10, "ts": time.time(), "icone": None,
                 "cor": "#ff9f0a"}
        try:
            with open(EVENTO + ".tmp", "w", encoding="utf-8") as f:
                json.dump(dados, f, ensure_ascii=False)
            os.replace(EVENTO + ".tmp", EVENTO)
        except OSError:
            pass
        try:
            subprocess.Popen(["notify-send", titulo, texto],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        except OSError:
            pass

    def registrar(self, evento):
        os.makedirs(BASE, exist_ok=True)
        evento["ts"] = time.time()
        try:
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(evento, ensure_ascii=False) + "\n")
        except OSError:
            pass

    def reconciliar_comprimidos(self):
        """Registro x realidade do congelado.

        Comprimido comum esta SIGSTOP e quem manda nele e o
        registro -- mas gente de fora tambem mexe: mandar
        fechar (SIGTERM) fica pendente e nao fecha nunca, e
        acordar na mao (SIGCONT/fg) deixava o app no
        registro, fora da fila e imune no pico seguinte.
        Sinal de fechar pendente: acorda a familia pra ele
        fechar de verdade. Acordado por fora (estado R/S/I
        passados 5 s do congelamento, pro SIGSTOP recem
        mandado nao contar): acorda a familia inteira e sai
        do registro. Nos dois casos ganha folga curta fora
        da fila (fechar/usar) e depois volta ao julgamento
        normal. Quem espera nao congela: fechar age sozinho
        e o registro dele segue valendo."""
        agora = time.time()
        self.acordados = {
            pid: quando for pid, quando in self.acordados.items()
            if agora - quando < ACORDADO_FOLGA}
        if not self.comprimidos:
            return []
        sairam = []
        for pid, info in list(self.comprimidos.items()):
            if not info.get("congelado", True):
                continue    # esperando: nao esta congelado
            nascimento = _nascimento(pid)
            if nascimento is None or abs(
                    nascimento - info.get("nascimento", -1)) > 0.01:
                continue    # morreu/reaproveitado: outro limpa
            familia = info.get("familia", [pid])
            quer_fechar = any(_quer_fechar(filho)
                              for filho in familia)
            acordado = (
                _estado_proc(pid) in ("R", "S", "I")
                and agora - info.get("quando", 0) > 5.0)
            if not quer_fechar and not acordado:
                continue
            nasc_familia = info.get("familia_nascimentos") or {}
            ja_suspensos = set(info.get("ja_suspensos") or [])
            for filho in familia:
                # Ele deu fg no pai: filho que ja estava
                # suspenso antes de comprimir continua
                # suspenso. Mandar fechar acorda todos,
                # senao o SIGTERM fica pendente pra sempre.
                if not quer_fechar and filho in ja_suspensos:
                    continue
                esperado = nasc_familia.get(str(filho))
                if esperado is not None:
                    atual = _nascimento(filho)
                    if atual is None or abs(atual - esperado) > 0.01:
                        continue
                try:
                    os.kill(filho, signal.SIGCONT)
                except OSError:
                    pass
            del self.comprimidos[pid]
            self.acordados[pid] = agora
            sairam.append({
                "nome": info.get("nome", "?"), "pid": pid,
                "motivo": ("mandaram fechar" if quer_fechar
                           else "acordou por fora")})
        if sairam:
            self._salvar_comprimidos()
            self.registrar({"acordaram_por_fora": sairam})
        return sairam

    def descomprimir_se_preciso(self, foto, uso, visiveis):
        """App comprimido volta quando a RAM caiu ou quando
        o usuario abriu ele de novo. Reabrir nem sempre e o
        pid comprimido na tela: a aba comprimida e filha do
        navegador e quem reabre e a janela do pai. Por isso
        o registro guarda parentes (ancestrais+descendentes)
        e quem ja estava visivel ao comprimir -- a Dock que
        lancou o app ja estava na tela e nao e reabrir.
        foto=None e a checagem rapida (so janelas): confere
        o nascimento direto no /proc do comprimido."""
        # Fechar/acordar por fora primeiro: responde no
        # ritmo da checagem rapida (0,25 s), sem esperar a
        # foto de 2 s com o app preso na cara dele.
        self.reconciliar_comprimidos()
        if not self.comprimidos:
            return []
        voltaram = []
        candidatos = []
        for pid, info in list(self.comprimidos.items()):
            if foto is not None:
                p = foto.get(pid)
                nascimento = p["nascimento"] if p else None
            else:
                nascimento = _nascimento(pid)
            if nascimento is None or abs(
                    nascimento - info["nascimento"]) > 0.01:
                del self.comprimidos[pid]   # morreu/fechou sozinho
                continue
            familia = set(info.get("familia", [pid])) | {pid}
            antes = info.get("visiveis_antes")
            if antes is None:
                # Registro antigo (ou sem display ao
                # comprimir): so ele/familia na tela conta,
                # ancestral sem referencia poderia ser a
                # Dock sempre visivel e descomprimir em loop.
                reabriu = bool(visiveis) and bool(
                    visiveis & familia)
            else:
                parentes = familia | set(info.get("parentes", []))
                reabriu = bool(visiveis) and bool(
                    (visiveis - set(antes)) & parentes)
            if not reabriu and uso >= DESCOMPRIMIR_ABAIXO:
                continue
            candidatos.append((pid, info, reabriu))
        # Reabriu volta na hora. Quem volta so porque a RAM
        # caiu volta aos poucos, o mais recente primeiro (o
        # ultimo a comprimir e o mais util dos guardados), so
        # o que cabe na folga ate o teto: soltar todos juntos
        # faz o uso saltar pro gatilho e recomprimir em loop.
        candidatos.sort(key=lambda c: (not c[2],
                                       -c[1].get("quando", 0)))
        total_mb = memoria()[0]
        orcamento = max(0.0, (DESCOMPRIMIR_TETO - uso)
                        / 100.0 * total_mb)
        if (time.time() - self.ultima_soltura_ram
                < DESCOMPRIMIR_INTERVALO):
            orcamento = 0.0   # reabrir continua fora disto
        soltou_ram = False
        for pid, info, reabriu in candidatos:
            if pid not in self.comprimidos:
                continue
            if not reabriu:
                retorno = (max(info.get("peso_mb") or 0, MIN_MB)
                           * FATOR_COMPRESSAO)
                if retorno > orcamento:
                    continue   # fica guardado ate caber/reabrir
                orcamento -= retorno
                soltou_ram = True
            if reabriu:
                # Ele abriu: traz as paginas de volta ja.
                # So RAM caiu: sem WILLNEED, pagina volta
                # apenas se o app tocar nela (retorno real
                # bem menor que o orcado acima).
                for filho in info.get("familia", [pid]):
                    _madvise_outro(filho, "willneed")
            ja_suspensos = set(info.get("ja_suspensos") or [])
            for filho in info.get("familia", [pid]):
                # Quem ja estava suspenso (Ctrl-Z) nao
                # acorda: descomprimir limpa o registro e
                # ele continua suspenso do mesmo ponto ate
                # o usuario dar fg.
                if filho in ja_suspensos:
                    continue
                try:
                    os.kill(filho, signal.SIGCONT)
                except OSError:
                    pass
            del self.comprimidos[pid]
            voltaram.append({"nome": info["nome"], "pid": pid,
                             "peso_mb": info.get("peso_mb"),
                             "segue_suspenso": pid in ja_suspensos,
                             "motivo": ("abriu de novo" if reabriu
                                        else "RAM caiu")})
        if soltou_ram:
            self.ultima_soltura_ram = time.time()
        if voltaram:
            self._salvar_comprimidos()
            self.registrar({"descomprimidos": voltaram,
                            "uso": round(uso, 1),
                            "ainda_comprimidos":
                                len(self.comprimidos)})
            nomes = ", ".join(v["nome"] for v in voltaram[:4])
            resto = (f" Outros {len(self.comprimidos)} seguem "
                     "comprimidos e voltam quando couber ou "
                     "voce abrir." if self.comprimidos else "")
            suspenso = (" Quem voce tinha suspendido continua "
                        "suspenso, do mesmo ponto, ate voce "
                        "voltar pra ele."
                        if any(v.get("segue_suspenso")
                               for v in voltaram) else "")
            self.avisar(
                "Descomprimi o que estava guardado",
                f"{nomes} voltou do ponto onde estava, "
                f"sem fechar nem perder nada.{suspenso}{resto}")
        return voltaram

    def soltar_comprimidos(self, motivo):
        """Acorda TODOS os comprimidos e limpa o registro.

        App comprimido esta SIGSTOP: quem acorda e o guardiao.
        Se ele sai (sair da camada, logout, desligar o
        guardiao) ou morre, sem isto o app ficava congelado
        pra sempre, estado preso, mesmo ja no Mint normal
        (teste 2026-12-24: SIGTERM no guardiao, app seguiu
        parado e o registro ficou). So SIGCONT, sem
        WILLNEED: pagina volta se ele tocar no app, trazer
        tudo de uma vez faria o uso saltar pro gatilho.
        PID reaproveitado (nascimento diferente) nao e
        acordado: nao e o app comprimido, e outra coisa.
        Filho da familia com nascimento gravado confere
        igual; registro antigo sem isso confia na familia
        do pai conferido, como o descomprimir normal."""
        soltou = []
        for pid, info in list(self.comprimidos.items()):
            nascimento = _nascimento(pid)
            if nascimento is None or abs(
                    nascimento - info.get("nascimento", -1)) > 0.01:
                continue    # morreu ou pid reaproveitado
            nasc_familia = info.get("familia_nascimentos") or {}
            ja_suspensos = set(info.get("ja_suspensos") or [])
            for filho in info.get("familia", [pid]):
                # Ja estava suspenso antes de comprimir:
                # sair do guardiao nao desfaz o Ctrl-Z dele.
                if filho in ja_suspensos:
                    continue
                esperado = nasc_familia.get(str(filho))
                if esperado is not None:
                    atual = _nascimento(filho)
                    if atual is None or abs(
                            atual - esperado) > 0.01:
                        continue
                try:
                    os.kill(filho, signal.SIGCONT)
                except OSError:
                    pass
            soltou.append({"nome": info.get("nome", "?"),
                           "pid": pid,
                           "segue_suspenso": pid in ja_suspensos,
                           "peso_mb": info.get("peso_mb")})
        if self.comprimidos:
            self.comprimidos = {}
            self._salvar_comprimidos()
            self.registrar({"soltou_comprimidos": soltou,
                            "motivo": motivo})
        return soltou

    def descomprimir_rapido(self, uso):
        """Checagem de reabrir entre fotos: so as janelas
        visiveis (libX11), sem foto cara de /proc. Roda no
        ritmo da olhada barata (0,25 s) enquanto houver
        comprimido -- clicar no app e esperar a foto de
        2 s com ele congelado na tela parece travamento,
        justo o que o guardiao existe pra evitar."""
        if not self.comprimidos:
            return []
        visiveis = _pids_janelas_visiveis()
        if visiveis is None and uso >= DESCOMPRIMIR_ABAIXO:
            return []
        return self.descomprimir_se_preciso(None, uso, visiveis)

    def recomprimir_esperando(self, foto, uso):
        """Quem espera comprimido acordou, respondeu e voltou
        a esperar: as paginas que ele tocou voltaram pra RAM.
        Com a RAM ainda apertada, pageout de novo nele mesmo
        (sem congelar, com intervalo) em vez de comprimir
        outro app no proximo pico. Quem esta trabalhando de
        verdade (CPU na janela) nao e recomprimido: pageout
        em app ativo e thrash, a pagina volta na hora."""
        if uso < ALVO or not self.comprimidos:
            return []
        agora = time.time()
        refeitos = []
        for pid, info in list(self.comprimidos.items()):
            if not info.get("esperando"):
                continue
            if agora - info.get("ultimo_pageout", 0) < RECOMPRIMIR_INTERVALO:
                continue
            p = foto.get(pid)
            if p is None or abs(p["nascimento"]
                                - info["nascimento"]) > 0.01:
                continue
            trabalhando = (
                p.get("cpu_janela") is not None
                and p["cpu_janela"] >= CPU_PARADO)
            if trabalhando or p.get("ocioso", 0) < min(60.0, OCIOSO):
                continue
            ok_algum = False
            for filho in info.get("familia", [pid]):
                ok, _erro = _madvise_outro(filho, "pageout")
                ok_algum = ok_algum or ok
            if ok_algum:
                info["ultimo_pageout"] = agora
                refeitos.append({"nome": info["nome"], "pid": pid,
                                 "peso_mb": info.get("peso_mb")})
        if refeitos:
            self._salvar_comprimidos()
            self.registrar({"recomprimidos_esperando": refeitos,
                            "uso": round(uso, 1)})
        return refeitos

    def agir(self, simular=False, forcar=False):
        """Uma rodada de aperto. Devolve dict com o que fez.
        forcar=True e o caminho do PSI: uso abaixo do gatilho
        mas a maquina ja travando de verdade.
        Ordem do Gustavo: COMPRIME o que nao e util; fechar
        so se, depois de comprimir tudo, ainda estiver no
        limite (>=95% ou PSI travando), com aviso."""
        total, disp, uso = memoria()
        # Travando pelo PSI abaixo do alvo (88% relendo swap):
        # comprimir "ate cair abaixo de 90%" nao faria nada,
        # entao o alvo da rodada e cair 5 pontos, piso 80%.
        alvo = ALVO if uso >= ALVO else max(80.0, uso - 5.0)
        resultado = {"uso_antes": round(uso, 1), "total_mb": total,
                     "comprimidos": [], "fechados": [],
                     "falha_compressao": None,
                     "uso_depois": round(uso, 1),
                     "alvo": round(alvo, 1),
                     "psi": round(pressao(), 1) if forcar else None}
        if uso < GATILHO and not forcar:
            return resultado
        foto = processos()
        self.observar(foto, time.time())
        candidatos, frente, protegidos = self.classificar(foto)
        resultado["candidatos"] = [
            {"nome": p.get("nome", p["comm"]), "rss_mb": round(p["rss"]),
             "peso_mb": round(p.get("peso", p["rss"])),
             "motivo": motivo} for _c, _n, p, motivo in candidatos]
        if simular:
            return resultado

        def familia_de(p):
            return [pid for pid in _descendentes(foto, p["pid"])
                    if pid != os.getpid() and pid not in protegidos]

        # Quem ja esta na tela agora: reabrir e parente NOVO
        # aparecendo, nao a Dock que lancou o app e sempre
        # esteve visivel. None = sem display: o registro
        # guarda None e so ele/familia conta como reabrir.
        visiveis_antes = _pids_janelas_visiveis()
        # --- Fase 1: comprimir, na ordem da fila ---
        restantes = list(candidatos)
        while restantes:
            total, _d, uso_agora = memoria()
            if uso_agora < alvo:
                break
            precisa_mb = max(1.0, (uso_agora - alvo) / 100.0 * total)
            lote, soma, cobertos = [], 0.0, set()
            while restantes and soma < precisa_mb:
                proximo = restantes.pop(0)
                if proximo[2]["pid"] in cobertos:
                    continue   # ja comprime com o pai no lote
                lote.append(proximo)
                cobertos |= _descendentes(foto, proximo[2]["pid"])
                soma += (lote[-1][2].get("peso", lote[-1][2]["rss"])
                         * FATOR_COMPRESSAO)
            falhou = False
            for _cat, _neg, p, motivo in lote:
                familia = familia_de(p)
                # Quem ja estava suspenso (Ctrl-Z) antes de
                # comprimir: o registro guarda pra nenhuma
                # volta (RAM caiu, sair, vigia, rollback)
                # desfazer a suspensao do usuario.
                ja_suspensos = [
                    pid for pid in familia
                    if foto.get(pid, {}).get("estado") == "T"]
                # Congela antes: app acordado puxa a pagina
                # de volta na hora e a compressao nao dura.
                # Quem ESPERA nao congela: mensageiro/servidor/
                # impressora/VPN/VM/montagem/trava/terminal/navegador
                # congelado nao responde -- igual fechar, que
                # e o que ele foi rebaixado pra evitar. Em
                # accept/epoll ele nao toca nas paginas; o
                # evento acorda e a pagina volta do zram.
                congelar = not p.get("esperando")
                if congelar:
                    for pid in familia:
                        try:
                            os.kill(pid, signal.SIGSTOP)
                        except OSError:
                            pass
                ok_algum, erro = False, None
                for pid in familia:
                    ok, erro = _madvise_outro(pid, "pageout")
                    ok_algum = ok_algum or ok
                if ok_algum:
                    self.comprimidos[p["pid"]] = {
                        "nascimento": p["nascimento"],
                        "nome": p.get("nome", p["comm"]),
                        "quando": time.time(),
                        "peso_mb": round(p.get("peso", p["rss"])),
                        "esperando": bool(p.get("esperando")),
                        "congelado": congelar,
                        "ja_suspensos": ja_suspensos,
                        "ultimo_pageout": time.time(),
                        "familia": familia,
                        # Nascimento de cada filho: soltar na
                        # saida confere um a um, pid
                        # reaproveitado nao acorda por engano.
                        "familia_nascimentos": {
                            str(f): foto[f]["nascimento"]
                            for f in familia if f in foto},
                        # Parentes so pra RECONHECER o reabrir
                        # (janela do pai/filho); congelar e
                        # comprimir continua so na familia.
                        "parentes": sorted(
                            pid for pid in _familia(foto, p["pid"])
                            if pid > 2 and pid != os.getpid()),
                        "visiveis_antes": (
                            sorted(visiveis_antes)
                            if visiveis_antes is not None
                            else None)}
                    resultado["comprimidos"].append(
                        {"nome": p.get("nome", p["comm"]),
                         "pid": p["pid"],
                         "peso_mb": round(p.get("peso", p["rss"])),
                         "congelado": congelar,
                         "ja_suspenso": p["pid"] in ja_suspensos,
                         "motivo": motivo})
                else:
                    # Nao comprimiu (sem helper/capability):
                    # descongela na hora, nada fica parado
                    # fingindo compressao -- menos quem ja
                    # estava suspenso antes: rollback nao
                    # desfaz o Ctrl-Z do usuario.
                    for pid in familia:
                        if pid in ja_suspensos:
                            continue
                        try:
                            os.kill(pid, signal.SIGCONT)
                        except OSError:
                            pass
                    resultado["falha_compressao"] = erro
                    falhou = True
                    break
            self._salvar_comprimidos()
            if falhou:
                break
            time.sleep(0.3)   # kernel terminar de paginar
        # --- Fase 2: fechar SO se comprimir nao bastou ---
        _t, _d, uso_agora = memoria()
        travando = uso_agora >= GATILHO or (
            forcar and pressao() >= PSI_GATILHO)
        # So-comprime (.exe/jogo parado) nunca entra na fase
        # de fechar, nem se a compressao falhar/faltar: o
        # progresso dele nao se perde por falta de RAM.
        restantes = [c for c in candidatos
                     if c[2]["pid"] not in self.comprimidos
                     and not c[2].get("so_comprime")] \
            if travando else []
        # Fecha em LOTE, nao um por um: esperar 2 s de cada
        # teimoso em fila segurava o PC em 95%+ por 7,4 s no
        # teste. Uma graca so e SIGKILL nos teimosos.
        while restantes:
            total, _d, uso_agora = memoria()
            if uso_agora < alvo:
                break
            precisa_mb = max(1.0, (uso_agora - alvo) / 100.0 * total)
            lote, soma, cobertos = [], 0.0, set()
            while restantes and soma < precisa_mb:
                proximo = restantes.pop(0)
                if proximo[2]["pid"] in cobertos:
                    continue   # ja morre com o pai no lote
                lote.append(proximo)
                cobertos |= _descendentes(foto, proximo[2]["pid"])
                soma += lote[-1][2].get("peso", lote[-1][2]["rss"])
            familias = {}
            for _cat, _neg, p, _motivo in lote:
                familia = familia_de(p)
                familias[p["pid"]] = familia
                for pid in familia:
                    try:
                        os.kill(pid, signal.SIGTERM)
                        os.kill(pid, signal.SIGCONT)
                    except OSError:
                        pass
            graca = max(1.0 if cat <= 3 else 2.0
                        for cat, _n, _p, _m in lote)
            prazo = time.time() + graca
            while time.time() < prazo:
                if not any(_vivo(p["pid"]) for _c, _n, p, _m in lote):
                    break
                if memoria()[2] < alvo:
                    break
                time.sleep(0.05)
            forcados = set()
            if memoria()[2] >= alvo:
                for _cat, _neg, p, _motivo in lote:
                    if _vivo(p["pid"]):
                        forcados.add(p["pid"])
                        for pid in familias[p["pid"]]:
                            try:
                                os.kill(pid, signal.SIGKILL)
                            except OSError:
                                pass
                prazo = time.time() + 1.0
                while time.time() < prazo and any(
                        _vivo(p["pid"]) for _c, _n, p, _m in lote):
                    time.sleep(0.05)
            for _cat, _neg, p, motivo in lote:
                resultado["fechados"].append(
                    {"nome": p.get("nome", p["comm"]), "pid": p["pid"],
                     "rss_mb": round(p["rss"]),
                     "peso_mb": round(p.get("peso", p["rss"])),
                     "motivo": motivo,
                     "forcado": p["pid"] in forcados})
            if any(_vivo(p["pid"]) for _c, _n, p, _m in lote):
                break
        _t, _d, uso_depois = memoria()
        resultado["uso_depois"] = round(uso_depois, 1)
        resultado["liberado_mb"] = sum(
            f["peso_mb"] for f in resultado["fechados"])
        resultado["comprimido_mb"] = sum(
            c["peso_mb"] for c in resultado["comprimidos"])
        self.ultima_acao = time.time()
        if resultado["comprimidos"] and not resultado["fechados"]:
            lista = ", ".join(
                f"{c['nome']} ({c['peso_mb']} MB)"
                for c in resultado["comprimidos"][:4])
            suspenso = (" Quem estava suspenso continua "
                        "suspenso, do mesmo ponto."
                        if any(c.get("ja_suspenso")
                               for c in resultado["comprimidos"])
                        else "")
            self.avisar(
                "Memória cheia — comprimi o que não estava em uso",
                f"Estava em {resultado['uso_antes']:.0f}%, agora "
                f"{uso_depois:.0f}%. Comprimi sem fechar: {lista}. "
                "Volta sozinho quando a RAM cair ou você abrir "
                f"de novo.{suspenso}")
        elif resultado["fechados"]:
            lista = ", ".join(
                f"{f['nome']} ({f['motivo']}, {f['peso_mb']} MB)"
                for f in resultado["fechados"][:4])
            porque = ("comprimir não bastou"
                      if resultado["comprimidos"] else
                      "não consegui comprimir "
                      f"({resultado['falha_compressao']}; rode "
                      "proteger-memoria.sh pra instalar o helper)")
            self.avisar(
                "Memória no limite — precisei fechar",
                f"Estava em {resultado['uso_antes']:.0f}%, agora "
                f"{uso_depois:.0f}%. {porque.capitalize()}, fechei: "
                f"{lista}. Seu app em uso ficou aberto.")
        elif uso_depois >= 97 and time.time() - self.ultimo_aviso > 300:
            self.ultimo_aviso = time.time()
            self.avisar(
                "Memória quase no limite",
                f"{uso_depois:.0f}% em uso e nada descartável pra "
                "comprimir. Feche um app pesado pra não travar.")
        if resultado["comprimidos"] or resultado["fechados"]:
            self.registrar(resultado)
        return resultado

    def _levantar_vigia(self):
        """Fork do vigia (ver _vigia_esperar). Paginas
        compartilhadas com o guardiao: custa 7,3 MB de PSS medidos, nao um
        python novo. SIGCHLD ignorado = filho morto e
        recolhido pelo kernel, sem zumbi; o laco confere de
        tempos em tempos e levanta outro se ele caiu."""
        if os.environ.get("COMPUTADOR_RETRO_GUARDIAO_VIGIA") == "0":
            return
        self.ultimo_vigia = time.time()
        meu_pid, meu_nascimento = os.getpid(), _nascimento(os.getpid())
        try:
            signal.signal(signal.SIGCHLD, signal.SIG_IGN)
            pid = os.fork()
        except (OSError, ValueError):
            return
        if pid:
            self.vigia_pid = pid
            self.vigia_nascimento = _nascimento(pid)
            return
        # O vigia NAO segura a trava: se segurasse, guardiao
        # morto + restart imediato nao subiria enquanto o
        # vigia nao saisse (ele so sai depois de soltar).
        if self.trava_fd is not None:
            try:
                os.close(self.trava_fd)
            except OSError:
                pass
        try:
            _vigia_esperar(meu_pid, meu_nascimento)
        except Exception:
            pass
        os._exit(0)

    def rodar(self):
        # Ele mesmo nao pode ser a vitima do OOM.
        try:
            with open("/proc/self/oom_score_adj", "w") as f:
                f.write("-500")
        except OSError:
            pass
        # Sair nao pode deixar app congelado: SIGTERM (sair
        # da camada, logout, pkill) so marca a bandeira e o
        # laco solta os comprimidos no contexto normal, sem
        # fazer E/S dentro do tratador de sinal.
        def _pedir_parada(_sinal, _quadro):
            self.parar = True
        signal.signal(signal.SIGTERM, _pedir_parada)
        signal.signal(signal.SIGINT, _pedir_parada)
        # Vigia pra morte brusca nao deixar app congelado.
        self._levantar_vigia()
        ultima_foto = 0.0
        ultimo_marcar = 0.0
        while not self.parar:
            uso = 0.0
            try:
                _total, _disp, uso = memoria()
                agora = time.time()
                psi = pressao() if uso >= 80 else 0.0
                # PSI alto = travando de verdade, mesmo com o
                # % abaixo de 90 (zram/swap escondem o aperto
                # no numero): a partir de 80% ele age igual.
                aperto = uso >= GATILHO or (
                    uso >= 80 and psi >= PSI_GATILHO)
                # Foto cara de /proc: no aperto, de 2 em 2 s
                # acima de 80%, ou de 15 em 15 s na folga (o
                # historico de "parado" continua valendo).
                # Foto de /proc: 2 s so no aperto de verdade
                # (>=90%), com comprimido pra acordar ou marca
                # ativa; 80-90% sem nada disso, 5 s basta pro
                # historico de parado (2026-12-26 17:50: no PC
                # de 4 GB com Firefox o uso mora acima de 80 e
                # a foto completa a cada 2 s era peso fixo).
                intervalo_foto = (
                    2.0 if uso >= 90 or self.marcados
                    or self.comprimidos else
                    5.0 if uso >= 80 else 15.0)
                if aperto or agora - ultima_foto >= intervalo_foto:
                    foto = processos()
                    self.observar(foto, agora)
                    # Quem esta na tela agora, pra fila do
                    # aperto saber quem foi usado ha pouco --
                    # e pra descomprimir quem ele reabriu.
                    visiveis, _frente = self.anotar_visiveis(
                        foto, agora)
                    if self.comprimidos:
                        self.descomprimir_se_preciso(
                            foto, uso, visiveis)
                        # Quem espera acordou e voltou a
                        # esperar com a RAM apertada: recomprime
                        # a pagina dele antes do proximo pico.
                        self.recomprimir_esperando(foto, uso)
                    ultima_foto = agora
                    # Marca no aperto, desmarca quem voltou a
                    # ser util, e limpa tudo na folga. Sem
                    # marca nenhuma na folga, o relogio zera:
                    # o proximo aperto marca na primeira foto.
                    if uso < 80 and not self.marcados:
                        ultimo_marcar = 0.0
                    elif agora - ultimo_marcar >= MARCAR_SEG:
                        self.marcar_descartaveis(
                            foto, limpar=uso < 80)
                        ultimo_marcar = agora
                elif self.comprimidos:
                    # Entre fotos: reabriu, descomprime ja
                    # (0,25 s), sem esperar a foto de 2 s
                    # com o app congelado na cara dele.
                    self.descomprimir_rapido(uso)
                if aperto and agora - self.ultima_acao >= 2:
                    self.agir(forcar=uso < GATILHO)
                    ultima_foto = time.time()
            except Exception:
                # Guardiao nao morre por um ciclo ruim: anota e segue.
                try:
                    import traceback
                    os.makedirs(BASE, exist_ok=True)
                    with open(os.path.join(BASE, "guardiao-erro.log"),
                              "a", encoding="utf-8") as f:
                        f.write(traceback.format_exc() + "\n")
                except OSError:
                    pass
            # Vigia caiu (OOM/kill) com o guardiao vivo:
            # levanta outro, senao a morte brusca volta a
            # deixar app congelado. Conferencia barata a
            # cada 5 s, fork so quando precisa.
            if (self.vigia_pid is not None
                    and time.time() - self.ultimo_vigia >= 5
                    and not _guardiao_vivo(self.vigia_pid,
                                           self.vigia_nascimento)):
                self.vigia_pid = None
                self._levantar_vigia()
            # Olhada barata (meminfo) de 0,25 em 0,25 s no
            # aperto: pico repentino e pego em <0,5 s. Na
            # folga (<70%, sem comprimido), 1 s: acordar 4x/s
            # pra sempre so pra ler o meminfo era peso fixo
            # no Core 2 Duo (2026-12-26 17:50); de <70 ao
            # gatilho nao se chega em 1 s sem passar pelos
            # 80, onde o ritmo cheio volta.
            time.sleep(0.25 if uso >= 70 or self.comprimidos
                       else 1.0)
        # Saindo: nenhum app fica congelado sem guardiao.
        self.soltar_comprimidos("guardiao saiu")


def _pegar_trava(g):
    """Trava flock exclusiva de instancia unica.

    True = este processo e o guardiao. False = ja tem outro
    vivo segurando (quem chama sai em silencio). A trava
    fica aberta a vida toda (g.trava_fd); o kernel solta
    sozinho na morte, mesmo kill -9 -- pidfile velho ou pid
    reaproveitado nao bloqueia ninguem. Se a trava nao puder
    ser criada (disco estranho), segue sem ela: guardiao sem
    trava protege mais que guardiao nenhum."""
    try:
        os.makedirs(BASE, exist_ok=True)
        fd = os.open(os.path.join(BASE, "guardiao-memoria.lock"),
                     os.O_CREAT | os.O_RDWR, 0o644)
    except OSError:
        return True
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return False
    g.trava_fd = fd
    return True


def main():
    g = Guardiao()
    if "--descomprimir-todos" in sys.argv:
        # Saida da camada / guardiao ja morto: acorda quem
        # ficou comprimido, sem subir o daemon. Funciona
        # mesmo com o guardiao desligado.
        soltou = g.soltar_comprimidos("descomprimir-todos")
        if soltou:
            nomes = ", ".join(s["nome"] for s in soltou)
            print(f"Descomprimi: {nomes}.")
            if any(s.get("segue_suspenso") for s in soltou):
                print("Quem estava suspenso continua suspenso, "
                      "do mesmo ponto.")
        else:
            print("Nenhum app comprimido pra acordar.")
        return
    if "--status" in sys.argv:
        total, disp, uso = memoria()
        print(f"Memória: {uso:.1f}% em uso "
              f"({total - disp} MB de {total} MB, {disp} MB livres "
              f"de verdade). Gatilho em {GATILHO:.0f}%: "
              f"comprime o que não é útil até cair abaixo de "
              f"{ALVO:.0f}%, descomprime abaixo de "
              f"{DESCOMPRIMIR_ABAIXO:.0f}% ou ao reabrir; "
              "fechar só se comprimir não bastar.")
        return
    if os.environ.get("COMPUTADOR_RETRO_GUARDIAO") == "0":
        # Desligar o guardiao tambem solta: app comprimido
        # sem guardiao ficaria congelado pra sempre.
        g.soltar_comprimidos("guardiao desligado")
        print("Guardiao de memoria desligado "
              "(COMPUTADOR_RETRO_GUARDIAO=0).")
        return
    if "--uma-vez" in sys.argv and "--simular" not in sys.argv \
            and not _pegar_trava(g):
        print("Guardiao ja esta rodando; --uma-vez nao age "
              "junto com ele (use --simular pra so olhar).")
        return
    if "--uma-vez" in sys.argv or "--simular" in sys.argv:
        # Observa um pouco antes pra saber quem esta parado.
        for _ in range(3):
            g.observar(processos(), time.time())
            time.sleep(0.4)
        print(json.dumps(g.agir(simular="--simular" in sys.argv),
                         ensure_ascii=False, indent=1))
        return
    # Instancia unica pela trava flock (ver _pegar_trava):
    # ja tem guardiao vivo, sai em silencio. O pidfile fica
    # so pro vigia saber se um guardiao novo assumiu.
    if not _pegar_trava(g):
        return
    try:
        with open(os.path.join(BASE, "guardiao-memoria.pid"),
                  "w") as f:
            f.write(str(os.getpid()))
    except OSError:
        pass
    g.rodar()


if __name__ == "__main__":
    main()
