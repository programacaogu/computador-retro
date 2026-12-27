# Novidades do Computador Retrô

## v10.13.10 — publicado no GitHub em 2026-12-26 (relato do Gustavo 20:22)

- **Verificar agora nunca roda infinito**: clicou na 10.13.8,
  ficou "verificando" pra sempre e nem a senha perguntou.
  Causas: etapas silenciosas sem teto (rede, conferência de
  peças, ícones com saída só no log), único teto de 1 hora nos
  Ajustes, diálogo de senha podendo nascer atrás da janela e
  outra verificação (boot) segurando a trava em silêncio.
- Agora: teto em cada etapa (rede 30s, conferência de peças
  90s, ícones 240s, associações/Bambu 60s, instalação 30min),
  progresso em linguagem simples com tempo decorrido, sem
  nenhum sinal por 2 minutos (fora espera da senha) cancela
  sozinho matando o grupo, diz o motivo e o botão vira
  **Tentar de novo**. Senha espera no máximo 5 minutos e o
  diálogo sobe/foca sempre na frente. Outra verificação
  rodando: o clique espera com progresso, teto 2 minutos.
- Teste Xvfb 1920x1080 sem compositor, casa isolada,
  curl/apt/sudo dublês (`teste-verificando-infinito-2022.py`):
  caminho completo clicou → senha na frente (foto
  `verificando-infinito-senha.png`) → instalou → terminou
  10.13.10; rede travada sem sinal cancelou sozinho com
  motivo + Tentar de novo (foto
  `verificando-infinito-cancelado.png`).

## v10.13.9 — publicado no GitHub em 2026-12-26 (relato do Gustavo 20:20)

- **Linguagem simples, sem jargão**: foto da tela Atualizações
  10.13.8 dizia "Faltam dependências do sistema (Bambu, .exe,
  .apk, App Store)..." e ele respondeu "eu não sou expert não
  mano". Todo texto visível com jargão (dependências,
  biblioteca, pacote, distro, apt, kernel, binder, FUSE, Wine,
  Waydroid, backend, Flatpak/PackageKit) virou linguagem
  simples em Atualizações, instalador do Bambu, EXE/APK, App
  Store e erros: "Faltam algumas peças pro Bambu, EXE, APK e
  App Store funcionarem. Clica em Verificar agora, digita tua
  senha uma vez e eu instalo tudo sozinho."
- Aviso/erro antigo já gravado no PC é traduzido na exibição
  (`_simples` nos Ajustes); detalhe técnico (saída do
  instalador, nomes de pacote) fica só no registro/log pra
  foto de diagnóstico, nunca como texto principal. Progresso
  da atualização filtra linha crua do instalador.
- Teste Xvfb 1920x1200 sem compositor, casa isolada com o
  aviso antigo gravado: foto
  `hidden_files/atualizacoes-linguagem-simples-2020.png`
  mostrando o texto novo e o erro sem detalhe técnico
  (teste `teste-linguagem-simples-2020.py`).

## v10.13.8 — publicado no GitHub em 2026-12-26 (relato do Gustavo 20:08)

- **Erro do apt nunca some**: "tinha começado a dar erro no
  apt", ele saiu da tela sem querer, o erro sumiu e o Bambu
  segue sem abrir. Agora o erro real fica gravado em
  `~/.config/computador-retro/erro-instalacao.json` (causa em
  português + últimas linhas do apt + o que faltou) e aparece
  em Ajustes > Atualizações ao reabrir, com o botão virando
  **Tentar de novo**. Fechar a tela não apaga; sucesso apaga.
  O status da atualização carrega o erro junto e o aviso diz a
  causa, não texto genérico.
- **Recuperação automática antes de desistir**, tudo durante a
  atualização, uma senha só (`pc/dependencias.sh`): trava de
  outro apt/mintupdate espera (`DPkg::Lock::Timeout=300` +
  espera e repete, com aviso); dpkg interrompido conserta com
  `dpkg --configure -a` e repete; pacotes quebrados conserta
  com `apt-get -f install` e repete; lista/repositório
  falhando tolera o repo quebrado (`apt-get update
  --fix-missing`) e repete o install com `--fix-missing`;
  disco cheio avisa o espaço livre; sem internet diz que é
  internet. Cada recuperação uma vez por causa, saída ao vivo.
- **Bambu com a mesma recuperação**: o instalador de
  bibliotecas do abridor usa a mesma sequência e o mesmo
  registro permanente; lista velha não é mais beco, e a janela
  mostra quais bibliotecas faltam e instala o conjunto.
- Teste Xvfb 1920x1080 sem compositor, apt/sudo/dpkg dublês
  falhando de seis jeitos: dpkg interrompido, trava, quebrados
  e repositório se recuperam e instalam; disco cheio e sem
  internet gravam o erro permanente com causa em português;
  foto dos Ajustes reabertos mostrando o erro + Tentar de
  novo (`hidden_files/erro-apt-ajustes-2008.png`, teste
  `teste-erro-apt-2008.py`). Erro exato do PC dele desconhecido
  (a tela fechou) — o registro novo é quem vai dizer.

## v10.13.7 — publicado no GitHub em 2026-12-26 (relato do Gustavo 19:55)

- **Dependências DURANTE a atualização**: nada de janela
  separada depois. O atualizador instala o conjunto completo
  (Retrô + Bambu + Wine/.exe + Android/.apk + App Store) dentro
  do mesmo fluxo, antes de aplicar a versão nova, com progresso
  nas mesmas linhas dos Ajustes e senha uma vez só pedida na
  própria janela de atualização (marcador RETRO_PEDE_SENHA;
  senha só na memória). Já estando na versão mais recente, o
  mesmo clique em Verificar agora instala o que falta durante a
  conferência. No boot, sem janela: aviso nos Ajustes e instala
  no próximo clique. A atualização só termina quando tudo
  instalou ou o que faltou foi dito em português.
- **Pacote inexistente nunca é erro**: a causa do "matéria
  hífen GTK hífen... sem pacote nesta distro, e aí, o que eu
  faço?" era o `materia-gtk-theme`, nome único sem alternativa,
  sem candidato no Mint dele; a conferência final contava ele
  como falta e o instalador terminava em ERRO com tudo o resto
  instalado. Agora cada grupo é resolvido por `apt-cache
  policy` ANTES da transação (alternativas Mint 21/22 mapeadas:
  gtk 3-0/3-0t64, webkit 4.0/4.1, soup 2.4/3.0, fuse2/fuse2t64,
  materia/mint-themes, papirus/mint-x-icons...), grupo sem
  candidato é pulado em silêncio (só registro no log) e nem
  conta como falta na conferência — nenhuma atualização pede
  senha de novo por pacote que nem existe. Opcionais (temas,
  ícones, loja, apps de reserva) instalam em transação separada
  depois dos essenciais e nunca bloqueiam o conjunto. Mesmo
  filtro nos extras de `apps/instalar_opcionais.py`.
- **Sem beco sem saída**: se algo essencial realmente não
  instalar (senha recusada, apt falhando), a mensagem diz em
  português o que ele faz — nada: o sistema segue funcionando,
  algum app pode não abrir, a próxima atualização tenta de
  novo. Nunca erro cru de apt como resposta final.
- Teste Xvfb 1920x1080 sem compositor, apt/sudo/curl dublês
  simulando o Mint dele (materia sem candidato, wine faltando):
  clique em Verificar agora, senha no diálogo da própria
  atualização, wine instalado durante, materia nunca pedido ao
  apt, status atualizado-agora, conferência depois limpa.
  Fotos hidden_files/deps-durante-{antes,senha,depois}.png.

## v10.13.6 — publicado no GitHub em 2026-12-26 (relatos do Gustavo 19:40/19:42/19:43)

- **Já vem instalado, tudo de uma vez**: lista única
  `pc/dependencias.sh` com o conjunto completo (Retrô + Bambu
  Studio + Wine completo 64/32-bit + Waydroid/GAPPS + backends da
  App Store + icoutils/aapt). Instalador do PC e autoconserto da
  atualização instalam tudo numa transação só, uma senha só
  (janela nativa "Instalar tudo que falta" quando precisa senha;
  sudo em cache instala em segundo plano). Sem binder no kernel,
  o limite do Android fica escrito na tela/arquivo, sem fingir.
- **Bambu nunca uma por uma**: abridor confere os sonames antes de
  abrir, `ldd` no extraído lista todas as faltantes de uma vez e o
  diagnóstico junta todas as bibliotecas do erro; conserto instala
  as 24 do conjunto numa transação, verifica e abre sozinho.
  Bônus do teste: "not-installed" contém "installed" — conferência
  agora exige "install ok installed".
- **.exe/.apk reconhecido ao instalar**: `apps/registrar_instalados.py`
  varre o prefixo Wine (vigia durante o instalador) e o Waydroid,
  gera .desktop com nome e ícone extraídos do próprio app em
  ~/.local/share/applications — Biblioteca, Spotlight e Tela de
  Início leem daí, fixável na Dock. Associação .apk agora aponta
  pro abrir-apk (antes abrir-jogo) e atalho de app Android chama
  pelo pacote. Testes Xvfb sem compositor com apt/exe/apk falsos:
  53 pacotes numa transação, 24 do Bambu numa transação, registro
  .exe/.apk com ícone conferido.

## v10.13.5 — publicado no GitHub em 2026-12-26 (relato do Gustavo 19:28)

- **Loop da biblioteca do Bambu**: o botão "Instalar a biblioteca
  que falta" abria terminal com `apt-get install -y libfuse2t64
  libfuse2` — os dois nomes são alternativas (um não existe em
  cada Mint), o apt derrubava a transação inteira, a tela piscava
  e voltava o mesmo botão. Agora janela nativa com senha só em
  memória e progresso visível: escolhe o nome que existe nesta
  distro (apt-cache policy; grupos de alternativas também pra
  gtk/curl/ssl), instala, verifica de verdade (dpkg-query e
  libfuse.so.2 no ldconfig) e abre o Bambu sozinho. Falha mostra
  o erro real do apt em português e não relança no mesmo pedido
  sem dizer o que aconteceu. Teste Xvfb sem compositor com
  apt/sudo stub: sucesso instala só libfuse2 e reabre; apt
  falhando mostra o erro; nenhum candidato avisa sem instalar.

## v10.13.4 — publicado no GitHub em 2026-12-26 (relato do Gustavo 19:09)

- **App Store nova com a loja do Linux**: app Retrô cara Apple
  (busca, Descobrir/Instalados/Atualizações, categorias, cartões
  Instalar) sobre backend real detectado: APT/dpkg (padrão),
  Flatpak e PackageKit/pkcon se existirem, botão pra loja do
  Mint. Senha em janela nativa só em memória, progresso real,
  erro em português, estado relido do backend. Ícone estilo
  App Store; registrada em Biblioteca, Tela de Início e Dock.
- **Tela de Início ícones enormes**: grade 6 colunas estilo iPad,
  25 apps, ícone 84px em 1080p/60px em 1366x768 proporcional à
  resolução real; config antiga de 8 migra sozinha.
- **Biblioteca bugada + fundo**: categorias cabem inteiras na
  largura e altura (Entretenimento dentro, segunda fileira acima
  da Dock), fundo aurora borrada de verdade (blur leve, sem
  azul sólido nem flash), busca em grade de cartões.
- **Dock sumiu (as 2)**: painel Mint continua fora; Dock visível
  sempre na Tela de Início, hover 32px, autocura contra a
  decisão registrada com motivo no dock.log. Config herdada
  dock_visivel=false sem marca de escolha religa com aviso em
  pílula (inclusive retratos de área e .bak); desligar depois
  nos Ajustes é escolha consciente e é respeitado.

## v10.13.3 — publicado no GitHub em 2026-12-26 (relatos do Gustavo 18:22/18:23)

- **Skydive sem IA**: sem chave caía em frase enlatada sem dizer
  que faltava chave; erro de rede/quota era engolido. Agora linha
  de estado + botão Configurar IA (1 clique), resposta da nuvem
  assinada, motivo real do erro, Muft com Ajuda IA (código
  gerado só entra se validar) e etapas Muft no Skydive.
- **Bambu Studio não abria**: toda falha era invisível (DEVNULL,
  sem log, FUSE sem reserva). Abridor novo confere arquivo,
  acorda comprimido, cadeia normal → extraído sem FUSE →
  gráfico por software, splash, janela de erro com motivo em
  português e conserto em 1 clique, log permanente. Atualizador
  regenera o abridor (--so-atalhos).
- **.exe nativo**: associação nunca registrada no PC real e sem
  Wine era silêncio. Duplo clique nos Arquivos vai direto ao
  abrir-exe; sem Wine, janela nativa instala suporte em 1 clique
  (senha só em memória) e abre o arquivo; associação registrada
  pelo autoconserto da atualização; lojas saíram da lista
  fechável do guardião.
- **Segunda dock do Mint**: autohide=2 levantava o painel no
  hover. Painel não roda na sessão Retrô (máscara Hidden=true,
  --quit, vigia), emergência restaura; autoconserto confere.
- **Sem botão físico**: atualização aplica com PC ligado e
  relança Dock/barra/Ilha ao terminar; menu Retrô
  Reiniciar/Desligar com confirmação testado com systemctl
  stub (poweroff chamado).

## v10.13.2 — publicado no GitHub em 2026-12-26 (autorização do Gustavo 17:56)

- **Dock invisível no PC real mesmo na 10.13.1** (vídeo 17:44,
  tela inicial sem janela e Dock nenhuma): duas causas reproduzem
  o sintoma exato — captura de fundo travada no `mostrar()` antes
  do `deiconify` (ImageGrab sem timeout, processo vivo e nenhuma
  Dock) e `dock_visivel=false` herdado no config. Correção ataca
  as duas e a trava flock presa: captura+vidro em thread com teto
  de 3 s (estourou, mapeia mesmo assim), autocura que confere no X
  se a janela devia estar visível e está (remapeia/reposiciona/
  recorta, execv com freio anti-loop), watchdog de mainloop,
  tomada de trava com batimento velho, máscara XShape na cadeia
  inteira, hover 24 px, log detalhado com motivo de cada
  mostrar/esconder em `dock.log`. Testado Xvfb sem compositor
  1366×768 e 1920×1080, captura travada antes/depois, autocura e
  watchdog provados quebrando por fora.
- **Flash azul ao abrir a Biblioteca** (vídeo 17:44): janela
  nascia visível com canvas navy e o desenho pesado vinha 60 ms
  depois — laje azul sólida por segundos no Core 2 Duo (1,7 s
  medidos aqui). Agora nasce escondida, desenha aurora+ícones e
  só então aparece pronta; blur do fundo em ¼ de resolução.
  Mesma correção na Configuração Inicial. Teste: 0 frames azuis
  em 1920×1080 e 1366×768.
- **Ícones novos não apareciam na Tela de Início** (vídeo 17:44,
  fundinho branco antigo): a Tela de Início e o Spotlight
  redesenhavam o fundinho por cima do ícone completo novo; quem
  já estava na versão nova nunca regenerava; falha de geração era
  silenciosa com sucesso falso; PNG velho vencia o .b64 novo.
  Agora regra do ícone completo (≥92% passa reto) em todas as
  superfícies, geração incremental com carimbo (só o que mudou,
  .b64 manda), conferência de boot regenera e reinicia superfícies,
  falha vira aviso honesto sem sucesso falso. Geração completa
  11,0 s → 8,3–8,9 s aqui; incremental 0,12 s.
- **Camada pesada em repouso** (relato 17:50, Firefox travou sem
  nada aberto): relitura de JSON em loop e polling curto em
  barra/Dock/tela inicial/Ilha/áreas/janelas/guardião cortados com
  cache por mtime e backoff, sem perder função; Ilha não pergunta
  mais clipboard desligada. Medido Xvfb 1920×1080 sem compositor,
  camada completa 60 s: CPU parada 2,80% → 1,55% de um núcleo
  (−45%), acordadas ~309/s → ~176/s, nenhum spawn em loop, nenhum
  log crescendo, nenhuma captura repetindo. Novo
  `pc/diagnostico.sh` coleta versão/carga/memória/resolução/
  processos da camada/dock.log num arquivo texto, sem senha.
  Limite honesto: PSS da camada ~290 MB não mudou (Dock ~139 MB)
  — próximo alvo se o diagnóstico confirmar pressão de RAM.

## v10.13.1 — publicado no GitHub em 2026-12-26

- **Dock não voltava no PC real** (relato 16:55, Arquivos
  maximizado, "a Dock n tem"): causa raiz — atualizar não
  reiniciava a camada visual; a Dock da versão antiga seguia
  rodando o código velho e a correção da 10.13.0 nunca entrava
  sem reiniciar o PC. Agora o atualizador mata e relança Dock,
  barra de menus e Ilha ao terminar, e a Dock renasce sozinha
  quando a versão muda no disco. Faixa de hover inferior mínima
  de 4 para 14 px (overscan da TV) e topmost reafirmado a cada
  aparição, pra subir por cima de janela maximizada. Testado
  Xvfb 1920×1080 sem compositor, janela maximizada + painel
  inferior: mouse embaixo levantou a Dock por cima (foto
  dock-max-depois-1655.png no goal hidden_files).

- **Verificar agora instala de verdade** (bug real 16:38, vídeo do
  Gustavo): o botão só verificava (`--check`), achava a versão nova
  e clicar de novo não instalava nada, sem botão Instalar. Agora o
  mesmo clique verifica e, achando versão nova, baixa e instala na
  hora (`atualizar-sistema.sh` sem `--check`), mostrando o progresso
  real linha a linha sem travar a janela; sucesso diz a versão nova,
  reconstrói a página (linha "Versão atual" atualizada) e pede fechar
  e abrir os apps ou reiniciar; já atualizado não reinstala; falha de
  rede/download não anuncia sucesso (estado vem do
  `atualizacao-status.json`). De quebra no atualizador: backup sem
  `__pycache__`/`*.pyc` (app aberto escrevendo cache derrubava o tar),
  erro do tar vai pro log e extração com `--no-same-owner`. Testado
  clicando em Xvfb 1920×1200 sem compositor, cópia isolada 10.12.0 +
  repositório falso 10.13.0: instalou (marcador de prova), segundo
  clique não reinstalou, rede falhando não anunciou sucesso.
  Publicado na 10.13.1.

## v10.13.0 — publicado no GitHub em 2026-12-26 (aprovação do Gustavo 16:04)

- **Correções do PC real (relatos do Gustavo 16:04–16:12)**: janela
  nasce cabendo inteira na área útil da TV e zoom respeita a área
  útil; foco de teclado vai pra janela Retrô ao abrir/clicar (senha
  não cai mais no terminal); Ilha Dinâmica é pílula arredondada de
  verdade sem compositor (máscara XShape agora também na janela
  externa do Tk, com vigia que reaplica); Dock aparece e sobe com o
  mouse embaixo mesmo com o painel do Mint; entrada numa tela só,
  aurora desde o começo, sem desktop do Mint no meio, pasta/zip
  abrem no Retrô; Ajustes sem texto de iPad/UTM/Face ID/hash no PC
  (Wi-Fi lê Ethernet no cabo, código de bloqueio em linguagem
  simples); escala de fonte fixa (TV que anuncia DPI alto não infla
  mais a interface); atualizador confere e conserta sozinho
  autostart/permissão/pacote que faltar — atualizar passa a valer
  como instalar. Junta tudo que acumulou desde a v10.12.0 abaixo.

## v10.12.0 — publicado no GitHub em 2026-12-26 (aprovação do Gustavo)

- Publicação autorizada pelo Gustavo em 2026-12-26 02:31
  ("Publica") pra o PC dele achar a atualização em
  Ajustes > Atualizações. Junta tudo desde a v10.8.0
  (última no GitHub, 2026-12-16): v10.9–v10.11 nunca
  publicadas, guardião de memória que comprime em vez
  de fechar, fundinho branco iPad em todos os apps,
  Ponte iPhone completa, janelas divididas ao abrir,
  áreas de trabalho Ctrl+T, usuários nos Ajustes,
  polimento visual completo de 2026-12-25, instalação
  no PC real (Mint Xfce, Bambu Studio) e reparo v5
  (Dock, aurora no monitor real, janelas azuis).
  Binários (ícones PNG, aurora JPG, seed.iso) fora do
  snapshot por limite do conector UTF-8; as versões
  .b64 dos assets vão junto. Backups .bak-* e
  __pycache__ fora.


- **Ajustes > Wi-Fi lê a rede de verdade, sem texto de UTM
  no PC** (bug real na foto do Gustavo 2026-12-26 16:04:
  PC no cabo enp2s0 lia "Rede compartilhada do UTM / Wi-Fi
  de verdade é o do iPad / trocar nos Ajustes do iPad").
  Novo `dados_rede()` em apps/ajustes.py: rota padrão diz a
  interface ativa, sysfs (`wireless`/`phy80211`) ou nmcli
  dizem se é sem fio, SSID só medido (nmcli/iwgetid, sem
  inventar), UTM só com prova de virtualização
  (systemd-detect-virt qemu/kvm ou DMI QEMU/UTM). Página e
  subtítulo da mesma medição: cabo = "Ethernet pelo cabo /
  Cabo Ethernet", trocar aponta pras configurações de rede
  do Mint (botão abre nm-connection-editor se existir);
  Wi-Fi real mostra o SSID; UTM SE mantém o texto atual;
  detecção que falha diz "Não identificado", sem chutar.
  Testado unidade simulando cabo enp2s0, Wi-Fi com/sem SSID,
  UTM por detect-virt e por DMI, tun0 desconhecido e sem
  rota nos dois ambientes (11/11), + foto Xvfb 1920×1200 sem
  compositor casa isolada no caso cabo
  (hidden_files/computador-retro-wifi-pc-1604.png, script
  teste-wifi-pc-1604.py, backup .bak-antes-wifi-pc-1604).
  Só local, nada publicado.

- **Sem python3-pil.imagetk os Ajustes não quebravam mais**
  (bug real no PC do Gustavo 2026-12-26 15:47: Mint tinha
  python3-pil mas não o pacote separado do ImageTk, e abrir
  Ajustes morria no semáforo com ImportError). Instaladores
  agora pedem python3-pil.imagetk (pc/instalar-pc.sh PACOTES,
  setup.sh, utm-se/instalar-primeiro-boot.py) e há blindagem:
  apps/macbook.py garantir_imagetk() registra um PIL.ImageTk
  de reserva (PhotoImage via PNG em memória pro Tk 8.6) se o
  pacote faltar, chamado na importação do macbook e pelo
  apps/abrir_app.py antes de executar qualquer app — vale
  pro semáforo e pra todo `from PIL import ImageTk` do
  processo. Testado Xvfb 1920×1200 sem compositor, casa
  isolada, ImageTk bloqueado com ImportError igual ao PC:
  Ajustes abriu em Atualizações, clique no semáforo fechou
  limpo, e a foto saiu pixel a pixel idêntica à do modo
  normal com ImageTk (0 pixels diferentes).

- **Ícones padrão: copiados da App Store ou estilo Apple**
  (ordem do Gustavo 2026-12-26 15:37 por voz; cron estacionado,
  nada publicado). Copiados do artwork oficial Apple 512px da
  App Store (seller Apple Inc. conferido, .png + .b64 em
  assets/icones-originais/, fontes em FONTES.md): Notas,
  Lembretes, Atalhos, Arquivos, Calculadora, Relógio, Clima,
  Traduzir e Música. Desenhados squircle completo estilo Apple
  atual, sem fundinho/borda branca: Ajustes, Calendário (data
  real da geração, não a fixa do artwork), Câmera, Galeria,
  Jogos (sem app Apple na App Store BR), Telefone, Terminal,
  Muse, Launchpad, Biblioteca, Navegador (Safari), Fotos,
  AirDrop, Android, ipa, Launcher, Skydive, Muft e Lixeira.
  Todos os 39 saem inteiros (96% do tile, bbox >=92%, Dock e
  Biblioteca não recolocam moldura); Unity segue glifo no
  fundinho. Folha hidden_files/icones-padrao-apple-1537.png
  (+48px), backups .bak-antes-padrao-apple-1537. Core 2 Duo e
  UTM SE não testados.

- **Ícones padrão redesenhados + semáforo refeito** (ordens do
  Gustavo 14:44 "Melhora esses ícones padrão pelo amor de Deus"
  e 14:48 "Os ícones q aparecem no cemafaro tá ridículo"; cron
  de rodadas estacionado, nada publicado). Os 29 ícones do
  sistema em `gerar-icones-v9.py` foram redesenhados um a um
  com gradiente e sombra suave, renderizados em supersampling
  (1536 px -> 512 LANCZOS, sem serrilhado): engrenagem de
  verdade com dentes trapezoidais, pasta com aba/folha/
  profundidade, calculadora com visor e grade legível com
  coluna laranja, câmera com anéis de lente e vidro, controle
  com pegadas/D-pad/botões, relógio com marcações e ponteiros,
  clima com céu azul atrás do sol e da nuvem, telefone com
  fone desenhado à mão sobre verde, traduzir A/あ limpos,
  terminal centrado, Launchpad e Biblioteca diferentes
  (Biblioteca 3 grandes + miniatura), navegador bússola,
  galeria/fotos pétalas translúcidas, música nota desenhada,
  AirDrop, Android, iPhone, Launcher, Skydive, Muft código +
  play, Muse faísca, Bambu Studio com o ícone ORIGINAL (verde com o B branco, extraído do resources/Icon.icns do repositório oficial bambulab/BambuStudio; o carretel desenhado virava alvo verde, Gustavo reclamou 15:27 "Olha o bambuuuu" e 15:28 "Era pra ser o original né?" — agora é marca, igual Spotify/Canva). Na sequência o Gustavo apontou o Canva ("O canva n tá original", foto do iPhone dele) e mandou pegar da App Store pesquisando o nome do app: Spotify, Canva, Maps, ChatGPT, YouTube, Gmail, Firefox, WhatsApp e Telegram trocados pelo artwork oficial atual da App Store (512px) e sem a borda branca do fundinho ("Por tem uma borda branca?" 15:32 — ícone original completo já é squircle pronto, ocupa o tile inteiro; Dock e Biblioteca reconhecem e não recolocam a moldura; sistema e Unity, que são glifo, seguem no fundinho),
  furos e ponta do fio, lixeira metálica com aro, nervuras e
  bola de papel. Fundinho branco iPad mantido em todos, sem
  gloss, sem emoji/iniciais; ícones de marca originais
  intocados. Semáforo (`apps/macbook.py`, usado por todas as
  janelas): o traço do símbolo tinha 2 px num botão de 13 e o
  × virava borrão; agora desenho 8x, anel interno sutil de
  meio pixel, sombra levíssima, símbolos ×/−/+ como traço fino
  de ~1,1 px escuro translúcido, centrados e com o mesmo peso
  óptico, hover do grupo igual ao Mac, apertado escurece, sem
  ação cinza e janela inativa cinza (foco do aplicativo
  inteiro). Testado clicando em Xvfb 1920×1200 sem compositor,
  casa isolada com ícones gerados nela (39 apps, 4 tamanhos,
  ~23 s aqui), relógio real de Brasília: folha antes/depois
  dos 29 ícones inspecionada um a um, foto HQ da Tela de
  Início/Dock 14:55, Calculadora com hover no semáforo,
  maximizar 332×600 -> 452×700 -> restaurar, minimizar
  escondeu, fechar encerrou (poll 0), semáforo inativo cinza
  no pixel (216,216,222 contra vermelho 255,95,87 antes),
  log sem erro do sistema. Fotos
  `computador-retro-icones-sistema-1455.png` (1920×1200),
  `icones-sistema-antes-depois.png` e
  `semaforo-antes-depois-zoom.png`, scripts
  `folha-icones-sistema.py`, `teste-icones-sistema.py`,
  `teste-semaforo.py`, patches `patch-icones-sistema-1444.diff`
  e `patch-semaforo-1448.diff`, backup
  `backup-icones-sistema-1444/` em `hidden_files/` do goal.
  Limites: Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: clique no texto do Spotlight pousa
  o cursor** (14:48, ordem do Gustavo das 02:39; só
  correção, nada publicado). Clicar na pílula não movia o
  cursor: corrigir uma letra no começo exigia Home/seta
  segurada e digitar grudava no fim; com Ctrl+A o clique
  nem desfazia a seleção e digitar apagava tudo. Agora o
  clique pousa o cursor na letra clicada (respeitando a
  janela rolada do texto longo, sem roubar o × de limpar
  nem o microfone) e a janela do texto longo não pula
  mais pra trás ao clicar/digitar no meio. Testado
  clicando em Xvfb 1920×1200 sem compositor, casa isolada,
  relógio real de Brasília: antes 14:43 clique no começo
  + x = "calculadorax" e Ctrl+A+clique+digitar apagou o
  texto; depois 14:48 "xcalculadora", Ctrl+A+clique no
  meio inseriu sem apagar, texto longo manteve a janela
  ("…zencomenda clie…") e o × limpou, log sem erro do
  sistema. Fotos `computador-retro-spot-cursor-1448.png`
  (1920×1200) + `spot-cursor-antes-depois.png`, script
  `teste-spotlight-cursor.py`, patch
  `patch-spot-cursor-1448.diff` e backup
  `backup-spot-cursor-1450/` em `hidden_files/` do goal.
  Limites: Core 2 Duo/UTM SE não testados, veredito
  pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: pulo do ícone da Dock não corta mais**
  (14:34, ordem do Gustavo das 02:39; só correção, nada
  publicado). Clicar num ícone faz ele pular igual ao Mac, mas
  a janela da Dock tinha só a altura da pílula: ícone ampliado
  no hover + pulo passava do topo e o fundinho branco cortava
  reto na borda de cima da Dock. Agora a janela ganha uma
  faixa de 30 px acima da pílula, recortada por XShape só na
  coluna do ícone que está pulando (o resto da faixa não
  bloqueia clique no app atrás) e pintada com a foto do fundo
  capturado, sem laje sem compositor; o rótulo fica, porque o
  topo do ícone para ~7 px abaixo dele e esconder o rótulo
  deixava a fatia de baixo sem repintar. Testado clicando e
  gravando em Xvfb 1920×1200 sem compositor, casa isolada,
  relógio real de Brasília: antes 14:26 topo do fundinho
  grudado em y=1072 (borda da pílula, 311 px brancos cortados
  na faixa de cima); depois 14:34 topo em y=1066, ícone
  inteiro com os cantos redondos acima da pílula, rótulo
  intacto e Dock normal no fim do pulo, log sem erro do
  sistema. Fotos `computador-retro-dock-pulo-1434.png`
  (1920×1200) + `dock-pulo-antes-depois.png`, script
  `teste-dock-pulo.py`, patch `patch-dock-pulo-1434.diff` e
  backup `backup-dock-pulo-1429/` em `hidden_files/` do goal.
  Limites: Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: texto longo do Spotlight segue o cursor**
  (14:04, ordem do Gustavo das 02:39; só correção, nada
  publicado). Busca longa mostrava sempre o começo cortado
  ("chaveiro personali…") e o que ele acabava de digitar ficava
  invisível, cursor solto no fim da pílula. Agora a janela do
  texto termina no cursor (com … na frente quando rolou), Home
  volta a mostrar o começo e a seleção do Ctrl+A acompanha a
  parte visível. Testado clicando/colando em Xvfb 1920×1200 sem
  compositor, casa isolada, relógio real de Brasília: antes
  14:03 "chaveiro personali…" sem o fim; depois 14:04
  "…encomenda cliente" com cursor no fim e Home mostrando o
  começo, log sem erro do sistema. Fotos
  `computador-retro-spot-longo-1404.png` (1920×1200) +
  `spot-longo-antes-depois.png`, script
  `teste-spotlight-longo.py`, patch `patch-spot-longo-1404.diff`
  e backup `backup-spot-longo-1405/` em `hidden_files/` do goal.
  Limites: Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: menu da Dock não fica órfão**
  (13:43, ordem do Gustavo das 02:39; só correção, nada
  publicado). Com app na frente a Dock esconde e volta no
  hover embaixo; botão direito num ícone abre o menu
  (Abrir/Remover da Dock) ACIMA da Dock, então subir o
  mouse pro menu disparava o `<Leave>`, limpava o
  `mouse_x` e os dois vigias (700 ms e 120 ms) escondiam
  a Dock embaixo do menu — menu flutuando sozinho sobre o
  app. Agora menu aberto segura a Dock nos dois vigias
  (`_menu_aberto`), igual ao Mac; fechou o menu (Esc),
  volta a regra normal na hora. Testado clicando em Xvfb
  1920×1200 sem compositor, casa isolada, relógio real de
  Brasília, Calculadora na frente: antes 13:41 menu
  aberto com 0 px brancos na faixa da Dock (sumiu);
  depois 13:43 menu aberto com 36.150 px (Dock embaixo,
  pontinho aceso), Esc + mouse longe esconde (19/19
  amostras escondida) e hover embaixo sobe de novo, log
  sem erro do sistema. Fotos
  `computador-retro-dock-menu-1343.png` (1920×1200) +
  `dock-menu-antes-depois.png`, script
  `teste-dock-menu.py`, patch `patch-dock-menu-1343.diff`
  e backup `backup-dock-menu-1345/` em `hidden_files/` do
  goal. Limites: Core 2 Duo/UTM SE não testados, veredito
  pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: Dock não pisca mais com app minimizado**
  (13:27, ordem do Gustavo das 02:39; só correção, nada
  publicado). Com só um app minimizado aberto, os dois vigias
  da Dock brigavam: o de 700 ms escondia olhando `not apps`
  (minimizado conta na lista) e o rápido de 120 ms mostrava
  de novo olhando `tem_app` (minimizado não é app na frente)
  — Dock piscando a cada ~700 ms, e cada mostrar captura o
  fundo e regenera o vidro, pesado no Core 2 Duo. Agora os
  dois usam o mesmo `tem_app`. Testado em Xvfb 1920×1200 sem
  compositor, casa isolada, relógio real de Brasília,
  Calculadora minimizada e mouse longe, amostrando a
  visibilidade da Dock a cada 80 ms por 5 s: antes 13:26
  14 trocas (41 visível/15 escondida) e a foto pegou a Dock
  escondida; depois 13:27 0 trocas (55/55 visível),
  pontinho da Calculadora aceso (27 px). Fotos
  `computador-retro-dock-pisca-1327.png` (1920×1200) +
  `dock-pisca-antes-depois.png`, script `teste-dock-pisca.py`,
  patch `patch-dock-pisca-1327.diff` e backup
  `backup-dock-pisca-1335/` em `hidden_files/` do goal.
  Limites: Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: minimizar não apaga o pontinho nem
  duplica o app** (13:23, ordem do Gustavo das 02:39; só
  correção, nada publicado). Minimizar apagava o pontinho de
  app aberto da Dock como se o app tivesse fechado: app do
  Retrô vira a pílula "Janela minimizada" (genérica, contava
  como app na frente e escondia a Dock) e app de fora o
  xfwm4 desmapeia com _NET_WM_STATE_HIDDEN, que o vigia não
  olhava. Pior: janela Tk não marca _NET_WM_PID, então o
  abridor não achava a janela do app já aberto
  (xdotool search --pid vazio) e passados 20 s da abertura
  cada clique na Dock abria OUTRA cópia do app — e clicar no
  ícone do app minimizado não restaurava nada (windowactivate
  não mapeia janela overrideredirect; windowmap o Tk
  desmapeia de volta). Agora: pílula se chama
  "<app> (minimizada)", o vigia marca minimizada (pontinho
  aceso, Dock aberta na tela inicial, barra de menus ignora),
  a leitura de propriedade X formato 32 não corta mais os
  dados pela metade (no xfwm4 o vigia enxergava só metade
  das janelas e nenhum estado), toda janela do sistema marca
  _NET_WM_PID (macbook.marcar_pid_x, Skydive também) e o
  abridor pede o restaurar pela propriedade _RETRO_RESTAURAR
  na pílula, que o próprio app atende. Testado clicando em
  Xvfb 1920×1200 sem compositor, casa isolada, relógio real
  de Brasília, Calculadora real + Firefox de teste minimizado
  igual ao xfwm4 (HIDDEN + unmap): antes 13:04 pontinhos
  27→0 px nos dois ao minimizar; depois 13:23 os dois com
  27 px minimizados, Notas fechado 0, Dock aberta com mouse
  longe, clique restaura a mesma Calculadora (pílula some,
  um processo só). Fotos
  `computador-retro-dock-minimizada-1323.png` (1920×1200) +
  `dock-minimizada-antes-depois.png`, script
  `teste-dock-minimizada.py`, patch
  `patch-dock-minimizada-1323.diff` e backup
  `backup-dock-minimizada-1307/` em `hidden_files/` do goal.
  Limites: Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: pontinho da Dock acende nos Ajustes**
  (12:43, ordem do Gustavo das 02:39; só correção, nada
  publicado). O mesmo app tinha dois nomes: na Dock o item é
  "Configurações" (Name do .desktop), a janela se chama
  "Ajustes" e a classe X é "liquid-ajustes" (ícone
  ajustes.png) — nenhum casamento de `_indices_abertos`
  (título começando com o nome / classe igual à chave do
  ícone) pegava, então o pontinho de app aberto nunca
  acendia nos Ajustes. Agora o apelido
  ajustes↔configurações casa pelo título e o prefixo
  "liquid-" sai da classe antes de comparar com a chave do
  ícone (vale pra todos os apps do Retrô; app de fora, tipo
  Firefox, continua casando direto). Testado em Xvfb
  1920×1200 sem compositor, casa isolada, relógio real de
  Brasília, Ajustes + Calculadora reais abertos: antes
  12:42 pontinho só na Calculadora (27 px brancos na faixa
  do ponto, Ajustes 0); depois 12:43 os dois com pontinho
  (27 px cada) e Notas fechado segue 0, log sem erro do
  sistema. Fotos `computador-retro-dock-pontinho-1243.png`
  (1920×1200) + `dock-pontinho-antes-depois.png`, script
  `teste-dock-pontinho.py`, patch
  `patch-dock-pontinho-1243.diff` e backup
  `backup-dock-pontinho-1243/` em `hidden_files/` do goal.
  Limites: Core 2 Duo/UTM SE não testados, veredito
  pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: Dock não manda mais "%F" como arquivo
  pro Bambu Studio** (12:30, ordem do Gustavo das 02:39; só
  correção, nada publicado). O `.desktop` que o
  `instalar-bambu.sh` põe na Dock tem `Exec="<abridor>" %F`
  ("%F" = arquivos a abrir, no padrão .desktop) e a Dock lia o
  Exec cru e rodava no shell: o clique mandava o texto "%F"
  como se fosse um arquivo pro Bambu, e o argumento fantasma
  ainda derrotava o "acordar o Bambu comprimido" do abridor
  (`$# != 0`), lançando segunda cópia pesada no Core 2 Duo.
  Agora `apps/dock_vidro.py` lê `.desktop` do jeito certo
  (`_ler_desktop`, usado na Dock e no remover pelo botão
  direito): só a seção `[Desktop Entry]` (um
  `[Desktop Action]`, tipo "nova janela privativa", não
  sobrescreve mais o app), nome em pt_BR, códigos de campo
  fora do Exec (dentro de aspas, `sh -c '...'`, intacto) e
  `Terminal=true` abrindo no terminal. Testado clicando em
  Xvfb 1920×1200 sem compositor, casa isolada, relógio real
  de Brasília: antes 12:28 o Bambu (teste) recebeu `['%F']`;
  depois 12:30 abriu limpo (`[]`), ação ignorada com nome
  pt_BR, remover da Dock segue casando, comandos `sh -c` do
  Retrô inalterados, log sem erro do sistema. Fotos
  `computador-retro-dock-bambu-1230.png` +
  `dock-bambu-antes-depois.png` no goal hidden_files.

- **Anti-bug da noite: Spotlight acha Música, Vídeos e a
  raiz da casa** (12:04, ordem do Gustavo das 02:39; só
  correção, nada publicado). O índice de arquivos só olhava
  Documentos/Imagens/Downloads/Área de Trabalho: mp3 em
  Música, vídeo em Vídeos (timelapse da impressão), STL
  salvo direto em `~/` ou em pasta fora do padrão
  (`~/encomendas`) davam Arquivos 0 — só "Pedir ao Muse" e
  o Enter não abria nada. Agora Música/Vídeos entram nas
  bases, arquivo solto na raiz da casa entra direto e pasta
  não-oculta fora do padrão vira base (ela mesma aparece
  como resultado); oculto continua fora e `snap` fica fora
  pra não pesar a varredura no HD lento. Testado clicando
  em Xvfb 1920×1200 sem compositor, casa isolada, relógio
  real de Brasília: antes 12:02 Arquivos 0 e Enter sem
  abrir; depois 12:04 Arquivos 1 selecionado
  ("MP4 · 0,1 MB · hoje · Vídeos"), Enter abriu o vídeo,
  louvor/forma-peixe-casa/peca-cliente achados, oculto
  fora, "250+10%" segue copiando 275, log sem erro do
  sistema. Fotos `computador-retro-spot-casa-1204.png` +
  `spot-casa-antes-depois.png` no goal hidden_files.

- **Anti-bug da noite: Spotlight acha pastas pelo nome**
  (11:44, ordem do Gustavo das 02:39; só correção, nada
  publicado). O índice de arquivos só guardava arquivos:
  a pasta do cliente `Documentos/encomendas-cliente` não
  aparecia na busca — só o `encomendas-cliente.zip` de
  Downloads, e o Enter abria o zip. Agora pastas entram
  no mesmo índice/ranking (mesmo nível: pasta antes do
  arquivo de mesmo nome), inclusive a própria base
  ("documentos" acha a pasta Documentos), oculta continua
  fora, ícone de pasta azul estilo Finder e subtítulo
  "Pasta · hoje · Documentos" sem tamanho inventado.
  Testado clicando em Xvfb 1920×1200 sem compositor, casa
  isolada, relógio real de Brasília: antes 11:43 Arquivos
  1 (só o zip) e Enter abriu o zip; depois 11:44 Arquivos
  2, pasta selecionada primeiro, Enter abriu a pasta,
  "documentos" acha Documentos, pasta oculta fora,
  "250+10%" segue copiando 275, log sem erro do sistema.
  Fotos `computador-retro-spot-pastas-1144.png`
  (1920×1200), `spot-pastas-antes-depois.png`, zoom
  `zoom-spot-pastas-depois-busca.png`, script
  `teste-spotlight-pastas.py`, patch
  `patch-spot-pastas-v9.diff` e backup
  `backup-spot-pastas-1140/` em `hidden_files/` do goal.
  Limites: pastas simuladas na casa de teste, Core 2
  Duo/UTM SE não testados, veredito pendente. Só local,
  nada GitHub/Drive.

- **Anti-bug da noite: Spotlight acha os apps instalados no
  sistema** (11:27, ordem do Gustavo das 02:39; só correção,
  nada publicado). A busca só conhecia os apps internos do
  Retrô: digitar "libreoffice" (vem instalado no Mint) ou
  "vlc" dava Apps 0 e só o "Pedir ao Muse" — app que ele
  instalasse no PC nunca aparecia no Spotlight. Agora lê os
  `.desktop` do sistema (usuário, XDG, Flatpak) uma vez por
  abertura (cache no processo, não a cada tecla no HD lento),
  na mesma régua de ranking dos apps internos (empate: interno
  primeiro), com o ícone do app no fundinho branco. Cuidados:
  `NoDisplay`/`Hidden` não aparece; Firefox/Bambu Studio e os
  `.desktop` do próprio Retrô não duplicam; os códigos de
  campo do `Exec=` (`%U`, `%F`…) saem — senão o programa
  recebia "%U" como se fosse um arquivo; `Terminal=true` abre
  no terminal; ícone quebrado não derruba a busca. Testado
  clicando em Xvfb 1920×1200 sem compositor, casa isolada,
  relógio real de Brasília, apps falsos instalados
  (LibreOffice, LibreOffice Writer, VLC, um oculto e um
  Firefox do sistema): antes 11:24 "libreoffice" Apps 0, só
  "Pedir ao Muse", Enter não abriu nada; depois 11:27 Apps 2
  (LibreOffice selecionado + Writer, ícone no fundinho
  branco), Enter abriu de verdade sem "%U" no argumento,
  "segredo oculto" Apps 0, Firefox sem duplicar na sonda,
  "250+10%" segue copiando 275, log sem erro do sistema.
  Fotos `computador-retro-spot-sistema-1127.png` (1920×1200),
  `spot-sistema-antes-depois.png`, antes/depois
  `spot-sistema-*`, zoom `zoom-spot-sistema-depois-busca.png`,
  script `teste-spotlight-apps-sistema.py`, patch
  `patch-spot-sistema-apps-v9.diff` e backup
  `backup-spot-sistema-1125/` em `hidden_files/` do goal.
  Limites: apps do sistema simulados na casa de teste, Core 2
  Duo/UTM SE não testados, veredito pendente. Só local, nada
  GitHub/Drive.

- **Anti-bug da noite: Spotlight acha o arquivo exato e
  mostra os dois de mesmo nome** (11:03, ordem do Gustavo
  das 02:39; só correção, nada publicado). A busca de
  arquivos cortava nos 40 primeiros da ordem do disco
  antes de ranquear: com dezenas de versões numeradas
  (`forma-peixe-final-01…60.stl`), o arquivo exato
  `forma-peixe-final.stl` nem entrava na lista e o Enter
  abria a versão errada — bem o tipo de arquivo de cliente
  dele. E a tela deduplicava por nome: `chaveiro-cassia.stl`
  em Documentos e em Downloads mostrava um só. Agora
  ranqueia antes de cortar (exato > começando com a busca
  > palavra começando > trecho no meio, empate pelo nome
  mais curto), caminho repetido sai uma vez e mesmo nome
  em pastas diferentes aparece os dois, com a pasta no
  subtítulo. Testado clicando em Xvfb 1920×1200 sem
  compositor, casa isolada, relógio real de Brasília, 60
  versões + exato criado por último: antes 11:02 exato
  fora da lista (primeiro era a -01) e Arquivos 1 pro
  chaveiro; depois 11:03 exato primeiro e selecionado,
  Arquivos 2 (Documentos + Downloads), "250+10%" segue
  copiando 275, log sem erro do sistema. Fotos
  `computador-retro-spot-rank-1103.png` (1920×1200),
  `spot-rank-antes-depois.png`, antes/depois `spot-rank-*`,
  zoom `zoom-spot-rank-depois-busca.png`, script
  `teste-spotlight-ranking.py`, patch
  `patch-spot-rank-apps-v9.diff` e backup
  `backup-spot-rank-1103/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor/gerenciador de janelas,
  Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: atualizador não trava pra sempre nem
  anuncia sucesso falso** (10:49, ordem do Gustavo das 02:39;
  só correção, nada publicado). A trava do `atualizar-sistema.sh`
  era só uma pasta criada com `mkdir`: desligar o PC (ou kill -9)
  no meio da atualização deixava `atualizando.lock` pra sempre e
  nenhuma atualização futura rodava, em silêncio — justo no PC de
  HD SMART BAD que ele desliga na TV. Agora a trava grava dono
  (pid + boot_id): dono morto, pid reusado por outro programa ou
  trava de outro boot libera; verificação de verdade rodando
  continua barrando a segunda. Extrair o pacote, fazer backup e
  aplicar por cima não conferiam erro: pacote quebrado ou tar
  falhando no meio (disco cheio/HD falhando) ainda anunciava
  "atualizado" e gravava sucesso com o sistema meio velho meio
  novo. Agora pacote quebrado para antes de mexer, backup que
  falha nem começa, aplicar que falha (ou versão gravada que não
  bate) restaura o backup e avisa a falha. De quebra: download do
  pacote com limite de 600 s (60 s no total derrubava internet
  lenta pra sempre), status gravado com troca atômica e poda de
  backups antigos (ficam os 2 mais novos; antes acumulava pra
  sempre enchendo o HD). Testado com GitHub dublê (curl falso,
  versão 10.13.0 simulada, nada publicado) em Xvfb 1920×1200 sem
  compositor, casa isolada, relógio real de Brasília: antes
  10:48 trava velha e kill -9 no download bloquearam pra sempre
  (ficou 10.12.0, sem status) e pacote quebrado/aplicar quebrado
  anunciaram "atualizado-agora" rc 0; depois 10:49 os dois casos
  atualizaram (jogos preservados, backups podados pra 2), segunda
  verificação simultânea barrada, pacote quebrado rc 1
  `pacote-quebrado` sem mexer, aplicar quebrado rc 1
  `falha-ao-aplicar` com a versão anterior restaurada, Spotlight
  250+10% segue copiando 275, log sem erro do sistema. Fotos
  `computador-retro-atualizador-1049.png` (1920×1200),
  `atualizador-antes-depois.png`, antes/depois `atualizador-*`,
  zoom `zoom-atualizador-depois-status.png`, script
  `teste-atualizador-trava.py`, patch
  `patch-atualizador-atualizar-sistema.diff` e backup
  `backup-atualizador-1042/` em `hidden_files/` do goal.
  Limites: GitHub/pacote simulados localmente, Core 2 Duo/UTM SE
  não testados, veredito pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: nome de arquivo não passa pelo
  shell** (10:25, ordem do Gustavo das 02:39; só correção,
  nada publicado). Spotlight, Arquivos e a ação "abrir
  arquivo" dos Atalhos abriam montando `xdg-open "caminho"`
  num shell: arquivo de cliente com `$10` no nome virava
  outro caminho e não abria (sem aviso nenhum), aspas
  quebravam o comando e um `$(...)` no nome executava de
  verdade. A URL de "abrir site"/"pesquisar na web" dos
  Atalhos tinha o mesmo problema. Agora arquivo e URL vão
  como argumento literal, sem shell (`abrir_externo` em
  `apps/apps_v9.py`, `_abrir_externo`/`_abrir_site` em
  `apps/atalhos_usuario.py`, com `gio open`/`exo-open` de
  reserva se faltar o `xdg-open`). De quebra, o ícone da
  Biblioteca no aviso de desligada era reduzido sem filtro
  (512→84 serrilhado); agora usa LANCZOS, igual ao resto.
  Testado clicando em Xvfb 1920×1200 sem compositor, casa
  isolada, relógio real de Brasília, `xdg-open` dublê
  registrando o que recebeu, arquivo
  `forma $10 "peixe" $(touch PWNED-SPOT).stl` em
  Documentos: antes 10:23 o Enter no Spotlight entregou
  `forma 0 peixe .stl` e o `touch` executou; depois 10:25
  entregou o caminho exato, nada executou, Atalhos idem e
  a URL foi literal, "250+10%" segue copiando 275, log sem
  erro do sistema. Fotos
  `computador-retro-nome-shell-1025.png` (1920×1200),
  `nome-shell-antes-depois.png`, antes/depois
  `nome-shell-*`, zoom `zoom-nome-shell-depois-busca.png`,
  script `teste-nome-arquivo-shell.py`, patches
  `patch-nome-shell-*.diff` e backup
  `backup-nome-shell-1024/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor/gerenciador de janelas,
  Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: pid velho reusado não barra os
  daemons** (10:05, ordem do Gustavo das 02:39; só
  correção, nada publicado). Vigia da Dock, janelas
  divididas e áreas de trabalho só liam o pidfile e
  faziam `os.kill(pid, 0)`: depois de reiniciar o PC, o
  pid velho reusado por outro programa (Firefox etc.)
  barrava os três pra sempre em silêncio — sem vigia,
  sem divisão de janelas e o Ctrl+T mandava o comando
  pra ninguém (a lateral nunca abria). A Dock conferia
  o cmdline, mas ler-depois-escrever deixava dois
  lançamentos juntos (autostart + abrir na mão, HD
  lento) nascerem empilhados. Agora os quatro usam
  trava flock segurada a vida toda, igual
  Ilha/barra/guardião: quem perde sai em silêncio, o
  kernel solta se morrer (kill -9/queda de energia),
  pid reusado não barra ninguém, e o arquivo da trava
  não é mais apagado antes do execv da Dock
  (Biblioteca/resolução), que fechava o descritor e
  deixaria outro processo travar um arquivo novo. O
  `_daemon_vivo` das áreas confere a trava (e o cmdline,
  pro daemon de versão antiga na troca de atualização).
  Testado clicando em Xvfb 1920×1200 sem compositor,
  casa isolada, relógio real de Brasília, pid de um
  processo inocente nos 4 pidfiles: antes 10:03 vigia/
  divididas/áreas mortos, `--mostrar` saía 0 sem abrir
  a lateral e 2 de 4 Docks simultâneas vivas; depois
  10:05 os 4 daemons vivos, a lateral abriu (foto),
  1 Dock de 4, toggle Biblioteca reiniciou a Dock por
  execv voltando uma só (off e on), segundo lançamento
  não duplicou e "250+10%" segue copiando 275, log sem
  erro do sistema. Fotos
  `computador-retro-trava-pid-1005.png` (1920×1200),
  `trava-pid-antes-depois.png`, antes/depois
  `trava-pid-*`, zoom `zoom-trava-pid-depois-areas.png`,
  script `teste-trava-pid-reusado.py`, patches
  `patch-trava-pid-*.diff` e backup
  `backup-trava-pid-1003/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor/gerenciador de janelas,
  Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: config cortada não apaga ajustes**
  (09:44, ordem do Gustavo das 02:39; só correção, nada
  publicado). Gravar ajuste truncava o `config.json` antes
  de escrever: queda de energia ou o HD com SMART BAD
  falhando no meio apagava todos os ajustes, e JSON válido
  de tipo errado (lista) derrubava a barra de menus a cada
  tick e congelava a Dock no padrão. De quebra, com a Dock
  desligada nos Ajustes o vigia rápido do mouse lia o
  padrão (ligada) e ressuscitava a Dock. Agora a gravação
  é atômica (serializa antes, temporário + troca) com
  cópia boa `.bak` guardada a cada gravação, a leitura
  exige o tipo certo e recupera da cópia boa, e o estado
  da Dock é atualizado antes de esconder/mostrar — vale
  pra config, bloqueio, Ilha, dados dos apps e recentes.
  Testado clicando em Xvfb 1920×1200 sem compositor, casa
  isolada, relógio real de Brasília: antes 09:42 gravação
  que falha deixava o arquivo cortado (`{"x":`), config
  cortada fazia a Dock desligada voltar e a barra quebrava
  com AttributeError; depois 09:44 o arquivo fica intacto,
  a Dock respeita o ajuste recuperado da cópia boa (foto
  antes/depois), tipo errado lê a cópia boa, log limpo e
  "250+10%" segue copiando 275. Fotos
  `computador-retro-config-cortada-0944.png` (1920×1200),
  `config-cortada-antes-depois.png`, antes/depois
  `config-cortada-*`, script `teste-config-cortada.py`,
  patches `patch-config-cortada-*.diff` e backup
  `backup-config-cortada-0942/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor/gerenciador de
  janelas, Core 2 Duo/UTM SE não testados, veredito
  pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: teclado do Spotlight no PC real**
  (09:26, ordem do Gustavo das 02:39; só correção, nada
  publicado). O Enter do teclado numérico não confirmava
  nada (só o Enter comum), o Ctrl+A só movia o cursor pro
  fim — digitar grudava no texto velho em vez de
  substituir —, o Ctrl+Backspace apagava 1 letra em vez da
  palavra e colar texto com quebra de linha vazava da
  pílula em duas linhas, sobrepondo a linha do Muse.
  Agora o KP_Enter confirma igual ao Enter (e as setas/Home/
  End do numérico navegam), o Ctrl+A seleciona de verdade
  com a seleção azul atrás do texto (digitar/colar/
  Backspace substituem, Ctrl+C copia, Ctrl+X recorta, Esc
  desfaz a seleção antes de fechar), Ctrl+Backspace/Delete
  apaga a palavra, Ctrl+setas pula palavra, Ctrl+U limpa
  até o cursor, colar quebra de linha/tab vira espaço e o
  cursor nunca sai da pílula em texto longo. Testado
  clicando em Xvfb 1920×1200 sem compositor, casa isolada,
  relógio real de Brasília: antes 09:23 "250 x 4" +
  KP_Enter não copiava (sonda = "250 x 4"), Ctrl+A +
  digitar "notas" grudava em "forma peixe cliente",
  colar "forma\npeixe" vazava da pílula; depois 09:26
  KP_Enter copia 1.000, Ctrl+A mostra a seleção e
  "notas" substitui (acha o app Notas), Ctrl+Backspace
  deixa só "forma ", colar com quebra vira "forma peixe"
  numa linha e acha o STL, "250+10%" Enter/Esc segue
  copiando 275, log sem erro do sistema. Fotos
  `computador-retro-spotlight-teclado-0926.png`
  (1920×1200), `spotlight-teclado-antes-depois.png`,
  antes/depois `spotlight-teclado-*`, zooms
  `zoom-teclado-*`, script `teste-spotlight-teclado.py`,
  patch `patch-spotlight-teclado-apps_v9.diff` e backup
  `backup-spotlight-teclado-0925/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor/gerenciador de
  janelas, Core 2 Duo/UTM SE não testados, veredito
  pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: copiar no Spotlight sobrevive ao Esc**
  (09:09, ordem do Gustavo das 02:39; só correção, nada
  publicado). Enter no cálculo dizia "copia o resultado", mas
  quem segurava a área de transferência do X11 era o próprio
  Spotlight: apertou Esc, o dono morria e colar no Notas/Bambu
  vinha vazio (o histórico mostrava o número, a cópia não
  existia mais; o instalador nem punha xclip/xsel no PC dele).
  Agora `area_transferencia.copiar` assume na hora na janela
  atual e passa a cópia pra um segurador leve que sobrevive ao
  fechamento (xclip/xsel/wl-copy se existirem; senão um
  python3-tk mínimo que lê o texto pelo stdin, nunca pela
  linha de comando, e sai sozinho quando outra cópia toma o
  lugar) — vale pro resultado da conta/conversão, pro item do
  histórico e pro copiar data/hora; instalador do PC ganhou
  xclip nos pacotes. Testado clicando em Xvfb 1920×1200 sem
  compositor, casa isolada, relógio real de Brasília, sem
  xclip/xsel na máquina de teste (o caminho do PC dele):
  antes 09:06 "250 x 4" Enter copia 1.000, Esc, sonda de outro
  processo = VAZIO e colar de novo não colava nada; depois
  09:09 sonda depois do Esc = 1.000, colar mostra 1.000 na
  pílula, "250+10%" Enter/Esc sonda = 275 e "forma peixe"
  segue achando o STL, log sem erro do sistema. Fotos
  `computador-retro-spotlight-copia-0909.png` (1920×1200),
  `spotlight-copia-antes-depois.png`, antes/depois
  `spotlight-copia-*`, zooms `zoom-copia-*`, script
  `teste-spotlight-copia.py`, patches
  `patch-spotlight-copia-*.diff` e backup
  `backup-spotlight-copia-0907/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor/gerenciador de janelas, Core 2
  Duo/UTM SE não testados, veredito pendente. Só local, nada
  GitHub/Drive.

- **Anti-bug da noite: símbolos da conta no Spotlight**
  (08:45, ordem do Gustavo das 02:39; só correção, nada
  publicado). O Spotlight mostrava a conta com × e ÷, mas
  não aceitava digitar ×, ÷, − nem o x de todo dia —
  "250 x 4" e "1000÷4" não calculavam nada, só * e /; conta
  começando negativa ("-5+3") também não. Agora os símbolos
  são normalizados antes de conferir (o x só vira vezes
  entre número/parênteses, busca comum nunca vira conta) e
  o negativo inicial calcula, com a exibição limpa
  ("-5 + 3"). Testado clicando em Xvfb 1920×1200 sem
  compositor, casa isolada, relógio real de Brasília:
  antes 08:43 "250 x 4" sem cálculo; depois 08:45
  "250 x 4" = 1.000, "1000÷4" = 250, "250×4" = 1.000,
  "-5+3" = -2, "250+10%" segue 275 e "forma xyz" segue
  sem resultado, Esc fecha, log sem erro do sistema.
  Fotos `computador-retro-spotlight-simbolos-0845.png`
  (1920×1200), `spotlight-simbolos-antes-depois.png`,
  antes/depois `spotlight-simbolos-*`, zooms
  `zoom-simbolos-*`, script `teste-spotlight-simbolos.py`,
  patch `patch-spotlight-simbolos-apps_v9.diff` e backup
  `backup-spotlight-simbolos-0844/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor/gerenciador de
  janelas, Core 2 Duo/UTM SE não testados, veredito
  pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: Spotlight com duas palavras**
  (08:27, ordem do Gustavo das 02:39; só correção, nada
  publicado). Buscar "forma peixe" não achava
  `forma-peixe-cliente.stl` (espaço na busca, hífen no nome)
  e "studio bambu" não achava o Bambu Studio — as ações
  rápidas já aceitavam duas palavras, apps/arquivos não.
  Agora cada palavra da busca precisa casar, em qualquer
  ordem e com qualquer separador no nome (hífen, underline,
  ponto), na régua única `_nivel_busca` (Spotlight,
  Biblioteca e Tela de Início), na busca de arquivos e nos
  copiados; palavra que não casa continua sem resultado
  ("forma xyz" não inventa arquivo). Testado clicando em
  Xvfb 1920×1200 sem compositor, casa isolada igual ao Mint
  pt, relógio real de Brasília: antes 08:22 "forma peixe"
  Arquivos 0 e "studio bambu" Apps 0; depois 08:27
  "forma peixe"/"peixe cliente" acham o STL em Documentos,
  "studio bambu" acha o Bambu Studio, "dinossauro azul"
  acha o 3MF, "forma xyz" segue vazio e "camera" segue
  achando a Câmera, Esc fecha, log sem erro do sistema.
  Fotos `computador-retro-spotlight-2pal-0827.png`
  (1920×1200), `spotlight-2pal-antes-depois.png`, antes/
  depois `spotlight-2pal-*`, zoom
  `zoom-spotlight-2pal-depois.png`, script
  `teste-spotlight-duas-palavras.py`, patch
  `patch-spotlight-2pal-apps_v9.diff` e backup
  `backup-spotlight-2pal-0824/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor/gerenciador de janelas,
  Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: remover da Dock + Dock sobrevive à
  atualização** (08:09, ordem do Gustavo das 02:39; só
  correção, nada publicado). A Dock não tinha menu de botão
  direito: fixar funcionava (rodada 07:48), desfixar era
  impossível, a Dock só crescia. E o `aplicar-visual` que o
  atualizador roda apagava todos os launchers e resetava a
  lista (o v8 limpava, o v9 remontava a padrão) — app fixado
  e o Bambu Studio sumiam da Dock a cada atualização, e item
  removido ressuscitaria. Agora botão direito no ícone abre
  menu de vidro igual ao Mac (Abrir / Remover da Dock;
  Lixeira não sai, item apagado), remover grava na hora
  (settings + `.dockitem`, duplicados antigos junto, lista
  padrão de reserva materializada sem o item) e a Dock
  renasce sem ele pelo vigia de assinatura; configuração
  existente com poucos itens não volta pra lista padrão
  (antes <4 ressuscitava os removidos). O v8 não apaga Dock
  configurada nem monta lista quando chamado pelo v9, e o
  v9 preserva a lista existente (órfãos fixados antes da
  Lixeira, Lixeira garantida no fim, gsettings junto); home
  nova continua ganhando a Dock padrão de 17. Testado
  clicando em Xvfb 1920×1200 sem compositor, casa isolada,
  relógio real de Brasília, Relógio fixado + Bambu na Dock:
  antes 08:04 botão direito não abria nada e a atualização
  apagou Relógio+Bambu (19→17); depois 08:07 menu abriu,
  Remover tirou o Relógio na hora (19→18) e a atualização
  manteve os 18 com o Bambu, sem ressuscitar o Relógio; home
  nova ganhou os 17 padrão, Lixeira recusou remoção e
  remover até sobrar 3 não ressuscitou a lista, log sem
  erro do sistema. Fotos
  `computador-retro-dock-remover-0809.png` (1920×1200),
  `dock-remover-antes-depois.png`, antes/depois
  `dock-remover-*`, zoom `zoom-dock-remover-depois-menu2.png`,
  script `teste-dock-remover.py`, patches
  `patch-dock-remover-*.diff` e backup
  `backup-dock-remover-0801/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor/gerenciador de janelas (ícone
  do Bambu genérico na casa de teste, sem o PNG que o
  instalador gera no PC dele), Core 2 Duo/UTM SE não
  testados, veredito pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: fixar na Dock nunca aparecia**
  (07:48, ordem do Gustavo das 02:39; só correção, nada
  publicado). "Fixar na Dock" (Tela de Início, Biblioteca,
  Launcher, Atalhos, Muft) só criava o arquivo `.dockitem`
  em `launchers/` e nunca entrava no `DockItems` do
  settings — e a Dock só lia o settings, então o app
  fixado não aparecia nem no próximo login (a casa de
  teste já tinha a Galeria fixada órfã assim), apesar de
  a Biblioteca dizer "Já está na Dock". O Launcher ainda
  criava um `.dockitem` duplicado a cada clique. Agora
  fixar registra no `DockItems` antes da Lixeira
  (`dock_vidro.registrar_na_dock`, idempotente), a Dock
  também lê os fixados órfãos antigos na posição do
  número deles sem duplicar ícone, e a Dock aberta
  percebe a mudança e nasce de novo com o item — aparece
  na hora, sem login; as mensagens "aparece ao reabrir"
  saíram. Testado clicando em Xvfb 1920×1200 sem
  compositor, casa isolada, relógio real de Brasília:
  antes 07:44 fixar Relógio/PES27 não mudava nada e o
  Launcher duplicava arquivo; depois 07:48 a Galeria
  órfã já estava na Dock ao abrir, Relógio fixado
  apareceu antes da Lixeira com rótulo, repetir não
  duplicou, PES27 entrou uma vez só e clicar no Relógio
  fixado abriu o Relógio (07:49), log sem erro do
  sistema. Fotos `computador-retro-dock-fixar-0748.png`
  (1920×1200), `dock-fixar-antes-depois.png`, antes/depois
  `dock-fixar-*`, zoom `zoom-dock-fixar-depois.png`,
  script `teste-dock-fixar.py`, patches
  `patch-dock-fixar-*.diff` e backup
  `backup-dock-fixar-0744/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor/gerenciador de janelas,
  Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: menus mortos da barra do topo**
  (07:34, ordem do Gustavo das 02:39; só correção, nada
  publicado). Retrô > Reiniciar…/Desligar…, Finder >
  Esvaziar Lixeira…, Editar (Desfazer/Refazer/Copiar/Colar)
  e Janela (Minimizar/Zoom/Trazer Tudo) eram `lambda: None`:
  clicava e nada acontecia, bem na barra do PC real. Agora
  Desligar/Reiniciar pedem confirmação em diálogo do sistema
  (Esc/Cancelar não desligam; confirmar chama
  `systemctl poweroff/reboot`, igual ao Spotlight, com
  `xfce4-session-logout` de reserva), Esvaziar Lixeira conta
  os itens, confirma e apaga de verdade (vazia avisa), Editar
  manda a tecla pra janela de app da frente e Janela minimiza
  virando a pílula de restaurar (sinal interno Ctrl+Super+M;
  app de fora cai pro `windowminimize` do xfwm4), Zoom vai e
  volta respeitando as margens da janela flutuante e Trazer
  Tudo levanta as janelas de app. No caminho, três bugs do
  diálogo/janela flutuante: fechar o diálogo no X devolvia o
  botão destrutivo como confirmado (agora o padrão é
  Cancelar, Esc/X cancelam, e os chamadores que caíam pra
  Apagar/Excluir em exceção caem pra Cancelar); o diálogo
  ficava com metade vazia (altura mínima de janela de app) e
  sem foco X, então o Esc ia pro app de trás — janela
  overrideredirect não reclama foco pelo Tk, o diálogo pede
  via xdotool; e clicar num campo de texto perdia o foco pra
  janela (focus_force do arrastar rodava depois do clique no
  campo), agora campo fica com o foco dele. Testado clicando
  em Xvfb 1920×1200 sem compositor, casa isolada, relógio
  real de Brasília, systemctl dublê que só registra e
  Lixeira com 2 itens: antes 07:22 nada respondia; depois
  Copiar/Colar pelo menu colou "ola retro", Zoom
  700×300→1888×1080 e de volta exato, Minimizar virou pílula
  e restaurou, Esc cancelou Lixeira e Desligar sem pedido,
  Cancelar também, confirmar esvaziou a Lixeira e registrou
  poweroff e reboot no dublê, log sem erro do sistema.
  Fotos `computador-retro-barra-menus-0734.png` (1920×1200),
  `barra-mortos-antes-depois.png`, antes/depois
  `barra-mortos-*`, zoom `zoom-barra-mortos-depois.png`,
  scripts `teste-barra-menus-mortos.py` e
  `editor-teste-barra.py`, patches
  `patch-barra-mortos-barra_menus.diff` e
  `patch-barra-mortos-macbook.diff` e backup
  `backup-barra-mortos-0719/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor/gerenciador de janelas
  (minimizar app de fora via xfwm4 e desligar de verdade só
  o PC dele confirma), Core 2 Duo/UTM SE não testados,
  veredito pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: Spotlight fecha ao clicar fora**
  (07:03, ordem do Gustavo das 02:39; só correção, nada
  publicado). Abrir o Spotlight e clicar num app atrás
  (Bambu Studio, Notas) deixava o vidro flutuando por cima
  do app até apertar Esc ou Ctrl+Espaço de novo — no Mac,
  clicar fora dispensa. Agora perder o foco pra fora do
  processo fecha (o xfwm4 do Mint dá o foco pra janela
  clicada), com espera curta antes de conferir pra clique
  dentro (foco raiz→canvas) não fechar, carência na
  abertura com reconferência, e modo plano/resposta do
  Muse fora da regra — fechar ali mataria a thread no
  meio de um plano confirmado; ali quem fecha é o Esc.
  Testado clicando em Xvfb 1920×1200 sem compositor, casa
  isolada, relógio real de Brasília, foco dado ao app
  atrás com xdotool windowfocus (o que o xfwm4 faz):
  antes 07:02 Spotlight ficou por cima depois do clique
  fora, depois 07:03 fechou; clique dentro da pílula
  manteve aberto e Esc fechou, log sem erro do sistema.
  Fotos `computador-retro-spotlight-fora-0703.png`
  (1920×1200), `spotlight-fora-antes-depois.png`,
  antes/depois `spotlight-fora-*`, zoom
  `zoom-spotlight-fora-antes.png`, script
  `teste-spotlight-fora.py`, patch
  `patch-spotlight-fora-apps_v9.diff` e backup
  `backup-spotlight-fora-0702/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor/gerenciador de
  janelas, Core 2 Duo/UTM SE não testados, veredito
  pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: Spotlight abre mais rápido**
  (06:43, ordem do Gustavo das 02:39; só correção, nada
  publicado). Cada abertura é um processo novo que regerava
  o vidro inteiro: a pílula (74 px) e o cartão eram
  calculados na altura toda (1090 px em 1920×1200) e a
  refração era buscada até no miolo, onde o alfa é zero —
  geração do vidro medida em ~354 ms nesta máquina, no
  Core 2 Duo bem mais, e abrir levava 1,80/1,32/1,10 s.
  Agora cada forma é calculada só na sua faixa de linhas
  (margem de 40 px pra suavização da normal, mesmo
  resultado) e a refração entra só na banda do aro
  (alfa > 0 até 68 px da borda); a captura de reserva com
  scrot pega só a região do Spotlight, igual à Dock, em
  vez da tela cheia em PNG. Vidro 354→233 ms medido,
  abertura 1,68/1,11/0,95 s, diferença máxima de 2 em
  15 de 588.600 pixels com fundo de ruído (recorte da
  foto real: diferença máxima 2). Testado clicando em
  Xvfb 1920×1200 sem compositor, casa isolada, relógio
  real de Brasília: 3 aberturas pelo caminho do atalho,
  digitado 250+10% = 275, Esc fechando cada vez, log sem
  erro do sistema. Fotos
  `computador-retro-spotlight-rapido-0643.png`
  (1920×1200), `spotlight-rapido-antes-depois.png`,
  antes/depois `spotlight-rapido-*`, zoom
  `zoom-spotlight-rapido-depois.png`, script
  `teste-spotlight-rapido.py`, patch
  `patch-spotlight-rapido-apps_v9.diff` e backup
  `backup-spotlight-rapido-0642/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor, Core 2 Duo/UTM SE
  não testados, veredito pendente. Só local, nada
  GitHub/Drive.

- **Anti-bug da noite: Dock sobe na hora no hover**
  (06:35, ordem do Gustavo das 02:39; só correção, nada
  publicado). Com app aberto a Dock esconde e volta com o
  mouse bem embaixo, mas levava **0,77–1,12 s** medidos
  nesta máquina pra subir: o vigia só olhava o mouse a
  cada 700 ms e cada reaparecimento regerava o vidro
  inteiro (SDF + normais suavizadas + campos de reflexo
  em 1758×450, 372 ms) — no Core 2 Duo/HD lento dele,
  pior. Agora a geometria do vidro (que só depende do
  tamanho da Dock) fica guardada e é reusada, o fundo
  continua capturado de novo a cada vez e o vidro sai
  **pixel a pixel igual** (diferença máxima 0 em 3
  tamanhos; geração 372→173 ms); um vigia leve olha só
  a posição do mouse a cada 120 ms (janelas/pontinhos
  continuam nos 700 ms); o scrot captura só a faixa da
  Dock em vez da tela inteira em PNG; e a aurora-reserva
  (sem captura) decodifica uma vez só. Testado clicando
  em Xvfb 1920×1200 sem compositor, casa isolada,
  relógio real de Brasília: Notas aberta pela Dock,
  Dock escondida com app aberto, 3 hovers subindo em
  **0,19–0,20 s**, rótulo e pontinho certos, log sem
  erro do sistema. Fotos
  `computador-retro-dock-rapida-0635.png` (1920×1200),
  `dock-rapido-antes-depois.png`, antes/depois
  `dock-rapido-*`, zoom `zoom-dock-rapido-depois.png`,
  script `teste-dock-vidro-rapido.py`, patch
  `patch-dock-rapida-dock_vidro.diff` e backup
  `backup-dock-vidro-rapido-0623/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor, Core 2 Duo/UTM SE
  não testados, veredito pendente. Só local, nada
  GitHub/Drive.

- **Anti-bug da noite: conversao do Spotlight com acento**
  (06:08, ordem do Gustavo das 02:39; so correcao, nada
  publicado). A conversao do Spotlight casava a unidade com
  `[a-z]` puro: "180 centimetros em polegadas" COM acento,
  "2 pes em cm" e "1 galao em litros" nao calculavam -- so
  funcionava digitando sem acento, o contrario do teclado
  pt do Mint. Agora o texto e normalizado sem acento antes
  do regex (mesmo `_sem_acento` da busca) e "32 graus
  celsius em graus fahrenheit" tambem converte. Testado
  clicando em Xvfb 1920x1200 sem compositor, casa isolada,
  relogio real de Brasilia, texto colado exato (o xdotool
  do Xvfb engole letra acentuada): antes 06:06 sem linha de
  Conversao, depois 70,8661 polegadas / 60,96 centimetros /
  3,7854 litros / 89,6 F, Esc fechando cada vez, log sem
  erro do sistema; unidade conferiu ainda km->milhas,
  C->F com grau, GB->MB e frase invalida devolvendo nada.
  Fotos `computador-retro-spotlight-acento-0608.png`
  (1920x1200), `spotlight-acento-antes-depois.png`,
  antes/depois `spotlight-acento-*`, zooms
  `zoom-spotlight-acento-*`, script
  `teste-spotlight-acento.py`, patch
  `patch-spotlight-acento-apps_v9.diff` e backup
  `backup-spotlight-acento-0607/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor, Core 2 Duo/UTM SE nao
  testados, veredito pendente. So local, nada GitHub/Drive.

- **Anti-bug da noite: porcento do Spotlight sobre o valor**
  (05:44, ordem do Gustavo das 02:39; só correção, nada
  publicado). O cálculo do Spotlight tratava `%` como
  dividir por 100 em qualquer posição: `250+10%` dava
  **250,1** e `250-10%` dava 249,9 — preço com acréscimo ou
  desconto saía errado, diferente da Calculadora. Agora,
  depois de `+` ou `-`, o porcento é sobre o valor da
  esquerda igual ao Mac (`250+10% = 275`, `250-10% = 225`,
  encadeado `250+10%+10% = 302,5`); nas outras posições
  continua dividido por 100 (`200*10% = 20`), parêntese
  explícito continua absoluto (`250+(10%) = 250,1`) e
  `10% de 250 = 25` também calcula. Testado clicando em
  Xvfb 1920×1200 sem compositor, casa isolada, relógio real
  de Brasília: antes 250,1 (05:42), depois 275 / 225 / 25 /
  20 nas quatro contas digitadas no Spotlight, Esc fechando
  cada vez, log sem erro do sistema (só avisos do Xvfb);
  unidade conferiu ainda 1.250+10% = 1.375, 2,5*4 = 10 e
  conta inválida devolvendo nada. Fotos
  `computador-retro-spotlight-porcento-0544.png`
  (1920×1200), `spotlight-porcento-antes-depois.png`,
  antes/depois `spotlight-porcento-*`, zooms
  `zoom-spotlight-porcento-*`, script
  `teste-spotlight-porcento.py`, patch
  `patch-spotlight-porcento-apps_v9.diff` e backup
  `backup-spotlight-porcento-0543/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor, Core 2 Duo/UTM SE não
  testados, veredito pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: Tela de Início não abre em dobro**
  (05:26, ordem do Gustavo das 02:39; só correção, nada
  publicado). Era a única camada sem trava própria — barra e
  Ilha ganharam flock às 05:08 e a Dock já tinha. Lançada
  direto (primeiro boot do UTM: o `.xinitrc` roda
  `python3 apps/tela_inicial.py &`) e depois pelo caminho
  normal (autostart, `pc/abrir-computador-retro.sh` via
  `abrir_app.py`), abria uma SEGUNDA tela cheia idêntica por
  cima — invisível na foto, mas com a aurora HQ decodificada
  em dobro (medido: RSS 55 -> 113 MB), vigia de
  papel/posições em dobro e o arrastar de ícone brigando
  entre as duas cópias no Core 2 Duo. Agora tem trava flock
  própria (`tela-inicial.lock`) segurada pelo processo
  (morreu, soltou; espera curta pra quem mata e relança;
  troca de resolução via execv pega a trava de novo;
  importar o módulo na Biblioteca não passa pela trava).
  Testado clicando em Xvfb 1920×1200 sem compositor, casa
  isolada, caminhos exatos de lançamento, relógio real de
  Brasília: antes 2 processos/113 MB (05:23), depois 1
  processo/55 MB com o 2º lançamento saindo rc 0, arrastar
  o ícone Notas (150,200)->(260,300) salvando a posição,
  matar e relançar funcionando (05:26), log sem erro do
  sistema (só avisos do Xvfb). Fotos
  `computador-retro-tela-dupla-0526.png` (1920×1200),
  `tela-dupla-antes-depois.png`, antes/depois
  `tela-dupla-*`, zoom `zoom-tela-dupla-icones.png`, script
  `teste-tela-dupla.py`, patch
  `patch-tela-dupla-tela_inicial.diff` e backup
  `backup-tela-dupla-0524/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor, Core 2 Duo/UTM SE não
  testados, veredito pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: barra e Ilha não abrem em dobro**
  (05:08, ordem do Gustavo das 02:39; só correção, nada
  publicado). A barra de menus e a Ilha Dinâmica não tinham
  trava própria — quem segurava a segunda cópia era só o
  `abrir_app.py`, e só quando a primeira também tinha vindo
  por ele. Lançadas direto (os Ajustes relançam a Ilha
  assim; o primeiro boot do UTM lança as duas assim) e
  depois pelo caminho normal (autostart,
  `pc/abrir-computador-retro.sh`), abriam uma SEGUNDA barra
  e uma SEGUNDA pílula por cima — relógio, menus, vigia de
  Foco e de área de transferência em dobro no Core 2 Duo
  (medido: 2 + 2 processos). E o menu Exibir > Ilha
  Dinâmica chamava `ilha.py --demo 6`, que não existia:
  morria rc 1 sem mostrar nada. Agora barra e Ilha têm
  trava flock própria segurada pelo processo (morreu,
  soltou; espera curta pra quem mata e relança no mesmo
  instante, como os Ajustes; troca de resolução via execv
  pega a trava de novo), comandos de evento da Ilha
  (notificar/música/timer) continuam passando, e `--demo`
  expande a Ilha que já está na tela (ou sobe o daemon se
  nenhuma estiver rodando). Testado clicando em Xvfb
  1920×1200 sem compositor, casa isolada, caminhos exatos
  de lançamento, relógio real de Brasília: antes 2 barras
  + 2 Ilhas e menu rc 1 (05:05), depois 1 + 1, menu
  expandindo a Ilha rc 0, notificação funcionando, matar
  e relançar funcionando (05:08), log sem erro do sistema
  (só avisos do Xvfb). Fotos
  `computador-retro-camada-dupla-0508.png` (1920×1200),
  `camada-dupla-antes-depois.png`, antes/depois
  `camada-dupla-*`, zooms `zoom-camada-dupla-*`, script
  `teste-camada-dupla.py`, patches
  `patch-camada-dupla-*.diff` e backup
  `backup-camada-dupla-0506/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor, Core 2 Duo/UTM SE não
  testados, veredito pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: app já aberto não abre em dobro**
  (04:46, ordem do Gustavo das 02:39; só correção, nada
  publicado). Clicar de novo no ícone da Dock com o app já
  aberto abria uma SEGUNDA cópia — medido: clique duplo
  rápido = 2 Notas, terceiro clique = 3 processos, RAM
  multiplicada no Core 2 Duo de 4 GB com HD lento, onde o
  clique impaciente enquanto a janela não aparece é o
  normal. Agora o abridor único (`apps/abrir_app.py`, caminho
  de Dock/Biblioteca/Spotlight/Tela de Início) traz a janela
  já aberta pra frente igual ao Mac, com trava em
  `~/.config/computador-retro/abertos/` gravada antes de
  executar pra corrida do clique duplo rápido também cair
  nela; pid reusado não segura ninguém (cmdline conferido),
  processo sem janela há mais de 20 s não bloqueia reabrir,
  e congelado fora do registro do guardião acorda com
  SIGCONT. Exceções que rodam a cada clique: Spotlight
  (alternância de fechar), executar atalho, rodar app Muft
  e Terminal (várias janelas). Testado clicando em Xvfb
  1920×1200 sem compositor, casa isolada, comando exato da
  Dock, relógio real de Brasília: antes 2→3 Notas (04:43),
  depois clique duplo rápido = 1, terceiro clique traz pra
  frente rc 0, Spotlight continua alternando, fechar e
  reabrir funciona (04:45), log sem erro. Fotos
  `computador-retro-app-duplo-0446.png` (1920×1200),
  `app-duplo-antes-depois.png`, antes/depois `app-duplo-*`,
  script `teste-app-duplo.py`, patch
  `patch-app-duplo-abrir_app.diff` e backup
  `backup-app-duplo-0445/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor, Core 2 Duo/UTM SE não
  testados, veredito pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: Spotlight não abre em dobro**
  (04:24, ordem do Gustavo das 02:39; só correção, nada
  publicado). Ctrl+Espaço/Super+Espaço e a lupa da barra
  lançam `apps_v9.py spotlight` a cada vez, sem trava:
  apertar de novo com ele aberto abria um SEGUNDO Spotlight
  vazio por cima (vidro capturado com o primeiro dentro,
  texto digitado escondido; medido 2 processos) e um Esc
  fechava só o de cima — o antigo continuava na tela.
  Agora alterna igual ao Mac: o segundo lançamento manda o
  aberto fechar (trava `spotlight.pid` + SIGUSR1, cmdline
  conferido pra pid reusado não fechar ninguém) e sai sem
  gerar vidro nenhum, poupando a parte pesada no Core 2
  Duo; apertar outra vez reabre limpo. Testado clicando em
  Xvfb 1920×1200 sem compositor, casa isolada, comando
  exato do atalho, relógio real de Brasília: antes 2
  processos e Esc deixando 1 (04:23), depois 2º atalho
  fecha (0 processos), reabre, "not" acha Notas e Esc
  fecha (04:24), log sem erro. Fotos
  `computador-retro-spotlight-duplo-0424.png` (1920×1200),
  `spotlight-duplo-antes-depois.png`, antes/depois
  `spotlight-duplo-*`, script `teste-spotlight-duplo.py`,
  patch `patch-spotlight-duplo-apps_v9.diff` e backup
  `backup-spotlight-duplo-0422/` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor, Core 2 Duo/UTM SE
  não testados, veredito pendente. Só local, nada
  GitHub/Drive.

- **Anti-bug da noite: Dock/Spotlight sem numpy/scrot**
  (04:04, ordem do Gustavo das 02:39; só correção, nada
  publicado). O instalador do PC não garantia
  `python3-numpy` nem `scrot` (fora dos PACOTES), mas o
  vidro líquido da Dock/Spotlight depende dos dois: sem
  numpy o Spotlight nem abria (`_gerar_vidro()` sem
  proteção, ImportError) e a Dock caía numa laje
  retangular sólida. Agora: vidro de reserva só com PIL
  (fundo real desfocado + tinta + aro, sem refração) na
  Dock e no Spotlight, captura do fundo também pelo
  `xfce4-screenshooter` que já vem no Mint, e
  `python3-numpy` + `scrot` nos pacotes do instalador PC
  e do setup. Testado clicando em Xvfb 1920×1200 sem
  compositor, casa isolada simulando Mint limpo (stub de
  numpy que falha + scrot que falha), relógio real de
  Brasília: antes Spotlight morto rc 1 e Dock laje
  (04:02), depois Spotlight abre, busca "not", Esc fecha
  rc 0 e Dock em vidro arredondado (04:04), log vazio;
  regressão com numpy presente confere o caminho normal.
  Fotos `computador-retro-sem-numpy-0404.png`
  (1920×1200), `sem-numpy-antes-depois.png`, antes/depois
  `sem-numpy-*`, script `teste-sem-numpy.py`, patches
  `patch-sem-numpy-*.diff` e backups
  `backup-sem-numpy-0403/` em `hidden_files/` do goal.
  Limites: se o PC dele já tem numpy por outro pacote, o
  vidro completo já funcionava — a reserva cobre o caso
  sem; Core 2 Duo/UTM SE não testados, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: pastas reais do Mint em português**
  (03:55, ordem do Gustavo das 02:39; só correção, nada
  publicado). No PC real as pastas são Documentos/Imagens/
  Área de Trabalho/Música/Vídeos (XDG user-dirs do Mint pt),
  mas o Retrô só procurava Documents/Pictures/Desktop/Music/
  Videos em inglês: o Spotlight não achava arquivo nenhum, o
  Arquivos abria Documentos/Imagens vazios (só a Pictures
  antiga que o próprio Retrô criou), a Galeria não via as
  fotos de verdade, capturas/aurora iam pra Pictures separada
  da Imagens do Mint e a troca de usuários guardava as pastas
  em inglês, deixando os arquivos reais visíveis pro outro
  usuário. Agora fonte única `configuracoes.pasta_usuario()`
  /`pastas_usuario()` lê o `~/.config/user-dirs.dirs` (sem
  ele, a pasta pt/en que existir; inglês antigo continua
  valendo no UTM) e vale pra Spotlight (busca nas reais +
  variantes antigas), Arquivos (lateral e menu Ir), Galeria
  (Imagens + Pictures antiga, excluir/editar nas duas),
  Ajustes/Configuração Inicial/áreas/agente (papéis na
  Imagens real), Atalhos (abrir/contar pasta, captura,
  importar .atalho de Documentos), seletor de arquivos e
  usuários (guarda/restaura as reais e as variantes antigas
  com conteúdo). Testado clicando em Xvfb 1920×1200 sem
  compositor, casa isolada igual ao Mint dele (pastas pt +
  user-dirs.dirs + Pictures antiga), relógio real de
  Brasília: antes Spotlight "peixe" Arquivos 0 e Documentos
  "Pasta vazia" (03:48), depois acha
  forma-peixe-cliente.stl em Documentos e o Arquivos mostra
  os arquivos reais (03:54), log sem erro novo; unidade:
  casas pt/en/sem user-dirs resolvem certo e a troca de
  usuários esconde/devolve Documentos e Pictures. Fotos
  `computador-retro-pastas-pt-0355.png` (1920×1200),
  `pastas-pt-antes-depois.png`, antes/depois `pastas-pt-*`,
  script `teste-pastas-pt.py`, patches
  `patch-pastas-pt-*.diff` e backups `backup-pastas-pt-0345/`
  em `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito pendente. Só
  local, nada GitHub/Drive.

- **Anti-bug da noite: resolução da TV muda depois do login**
  (03:24, ordem do Gustavo das 02:39 + "parecendo 144p" das
  02:44; só correção, nada publicado). Dock, barra de menus,
  Ilha e Tela de Início calculavam a geometria uma vez, na
  abertura, e o Tk guarda a resolução do login pra sempre
  (medido: tela virando 1280×720 no meio, `winfo_screenwidth`
  seguiu dizendo 1920×1200). No PC real: ligou com a TV
  desligada/resolução errada e corrigiu depois no Mint (ou a
  TV trocou de modo), tudo ficava preso no tamanho antigo —
  Dock no meio da tela ou fora dela, barra curta com relógio
  no meio, Ilha fora do centro, fundo cobrindo só um canto e
  o resto preto. Agora `macbook.tamanho_tela_atual()` pergunta
  o tamanho real ao servidor X (XGetGeometry na raiz, sem
  subprocesso) e `vigiar_resolucao()` olha a cada 1,5 s: tamanho
  novo confirmado em duas olhadas seguidas (não reinicia no
  meio da troca de modo da TV), a superfície nasce de novo já
  no tamanho novo — mesmo padrão da Dock com o interruptor da
  Biblioteca; a Dock solta a trava antes, a Tela de Início
  nunca reinicia no meio de arrastar um ícone. Spotlight já
  nascia na resolução atual (processo novo a cada abertura).
  Testado clicando em Xvfb sem compositor, casa isolada,
  relógio real de Brasília: superfícies abertas em 1280×720,
  tela virando 1920×1200 de verdade via RandR — antes tudo
  preso no canto 1280×720 com o resto preto (03:23), depois
  tela cheia, barra inteira, Ilha centrada, Dock no pé no
  tamanho aprovado com hover/rótulo e Spotlight "not"+Esc
  (03:24), log de erros vazio. Fotos
  `computador-retro-resolucao-tv-0324.png` (1920×1200),
  `resolucao-tv-antes-depois.png`, antes/depois
  `resolucao-tv-*`, script `teste-resolucao-tv.py`, patches
  `patch-resolucao-tv-*.diff` e backups
  `backup-resolucao-0325/` em `hidden_files/` do goal.
  Limites: testado crescendo 1280→1920 (encolher é o mesmo
  caminho, não fotografado), Xvfb sem compositor, Core 2
  Duo/UTM SE não testados, resolução real da TV dele ainda
  não conferida (nativa + Just Scan quando o PC ligar),
  veredito pendente. Só local, nada GitHub/Drive.

- **Anti-bug da noite: nitidez — aurora HQ em toda tela**
  (03:04, ordem do Gustavo das 02:39 + "parecendo 144p" das
  02:44; só correção, nada publicado). Causa achada no código:
  a aurora comum tem 630×360 e a Tela de Início (padrão),
  Biblioteca e os fundos-reserva da Dock/Spotlight esticavam
  essa versão pra tela toda (3× de upscale; Dock/Spotlight sem
  filtro = NEAREST pixelado quando a captura do fundo falha),
  mesmo existindo a de 1890×1080 nos assets. Pior: o agente/
  atalho "volta pra aurora" copiava a de 630 por cima da cópia
  boa em ~/Pictures, gravava a chave errada
  ("papel_de_parede", que nenhum leitor reconhece) e só
  escrevia xfconf em monitor0/Virtual-1 — no PC real
  (monitorHDMI-1) nem aplicava; a Configuração Inicial/Ajustes
  tinha o mesmo monitor fixo. Agora fonte única
  `configuracoes.aurora_hq()` (1890, decodifica o .b64 uma vez
  pós-atualização do GitHub) em Tela de Início, Biblioteca,
  Dock, Spotlight, agente, áreas e opções de papel; escolha
  salva apontando pra cópia baixa da aurora sobe pra HQ (foto
  do usuário respeitada); fundos-reserva em cover+LANCZOS sem
  distorcer; `aplicar_papel_xfconf()` descobre o monitor real
  (xfconf+xrandr, com hífen) e aplica nas 4 áreas em zoom.
  Investigado também: nenhum GDK_SCALE/DPI forçado no código e
  ícones-fonte de 512px reduzidos com LANCZOS — se a imagem
  seguir borrada na TV, a causa provável é a resolução do
  Mint/TV (conferir resolução nativa em Configurações de Tela
  e Just Scan/ponto a ponto na TV), que só o PC dele confirma.
  Testado clicando em Xvfb 1920×1200 sem compositor, casa
  isolada degradada (Pictures 630 + config apontando pra ela),
  relógio real de Brasília 03:04: antes/depois da Tela de
  Início com menu de ícone (botão direito/Esc), hover da Dock
  e Spotlight "not"+Esc — log de erros vazio; unidade: .b64
  decodifica pra 1890×1080, papel degradado sobe pra HQ, foto
  do usuário respeitada; agente com xfconf/xrandr em stub
  declarado restaurou Pictures pra 1890×1080, chave certa e
  last-image nas 4 áreas do monitorHDMI-1. Fotos
  `computador-retro-aurora-hq-0304.png` (1920×1200),
  `aurora-hq-antes-depois.png`, `zoom-aurora-hq-antes-depois.png`,
  antes/depois `aurora-hq-*`, script `teste-aurora-hq.py`,
  patches `patch-aurora-hq-*.diff` e backups
  `backup-aurora-hq-0305/` em `hidden_files/` do goal.
  Limites: Xvfb sem compositor, Core 2 Duo/UTM SE não testados,
  resolução real da TV não conferida, veredito pendente.
  Só local, nada GitHub/Drive.

- **Anti-bug da noite: Dock e Spotlight em tela menor**
  (02:52, ordem do Gustavo das 02:39; só correção de bug,
  nenhuma funcionalidade nova, nada publicado). Em
  1280×720 sem compositor (resolução típica do PC/TV dele;
  a resolução real do Mint/TV ainda não foi conferida —
  ele relatou imagem parecendo 144p), a Dock de 17 itens
  só encolhia a largura: ícone/altura/raio continuavam os
  de tela grande, ícones espremidos um no outro e sombra
  cortada nas pontas. Agora a Dock inteira escala na
  mesma proporção quando não cabe (ícone, respiro, altura,
  raio, separador, pontinho, ampliação do hover); em tela
  grande a escala é 1 e o tamanho aprovado não muda.
  Spotlight: largura/altura inicial nunca passam da tela
  e só entram linhas que cabem inteiras no cartão com o
  rodapé de dicas visível — antes iam 9 linhas sempre, as
  últimas ficavam fora do cartão em tela baixa, a seta
  selecionava item invisível e o Enter abria o que ele
  não estava vendo. Testado clicando de verdade em Xvfb
  sem compositor, casa isolada, relógio real de Brasília:
  1280×720 antes/depois (Dock hover/rótulo, Spotlight
  busca + 12 setas até o fim: seleção visível em
  Configurações com rodapé, Esc fechou, Dock voltou com
  mouse embaixo) e regressão 1920×1200 (9 linhas, seleção
  em Câmera, Dock no tamanho de sempre) — log de erros
  vazio. Fotos `dockspot-tela-menor-antes-depois.png`
  (1920×1200) e `computador-retro-dockspot-tela-menor-0250.png`,
  antes/depois `dockspot-menor-*`/`dockspot-hq-depois-*`,
  crops `zoom-dockspot-menor-*`, script
  `teste-dockspot-tela-menor.py`, patches
  `patch-dock-tela-menor.diff`/
  `patch-spotlight-tela-menor.diff` e backups
  `*.bak-antes-tela-menor-0247` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor, Core 2 Duo/UTM SE
  não testados, resolução real da TV dele não conferida,
  veredito pendente. Só local, nada GitHub/Drive.

- **Correção urgente do primeiro login no PC real** (01:38,
  Core 2 Duo E8400/4 GB/Intel G33, Mint Xfce): Dock não
  aparecia, aurora não aplicava e Configuração Inicial +
  Configurar Muse prendiam como janelas azuis sem fechar.
  Vigia da Dock agora ignora setup/configurar-muse/sombra;
  sombra alpha só com compositor confiável (xfwm4/GMA cai
  pro contorno de 1px, sem laje azul) e empilhamento
  reafirmado; Esc/X sempre fecham setup e Muse; papel de
  parede/xfwm4 via xfconf-query ao vivo no monitor real
  (monitorHDMI-1), XML só sem xfconfd; autostarts
  escalonados com log (apps/iniciar_autostart.py) e
  Configurar Muse só depois do setup. Pacote
  computador-retro-pc-v5.zip (3,3 MB) + reparo autocontido
  reparar-computador-retro-pc.sh (0,39 MB) que mata as
  janelas presas, atualiza ~/computador-retro, reaplica
  aurora e religa Dock/tela inicial sem reinstalar.
  Testado em Xvfb 1920×1200 sem compositor, casa isolada
  simulando v4 (xfconf/xrandr stub monitorHDMI-1):
  reparo matou as presas, 176/176 xfconf, Dock visível
  na aurora, Esc fechou setup e Muse novos, logs
  criados — FALHAS nenhuma, foto relógio real 01:38
  `reparo-v5-depois.png`, script `teste-reparo-v5.py`.
  Hardware real do Gustavo ainda não retestado.

- **Polimento visual: Dock e Spotlight** (00:53, pedido
  do Gustavo enquanto o Mint instalava no PC dele; só
  visual, nenhuma funcionalidade nova). Dock: pontinho
  branco de app aberto embaixo do ícone, igual ao Mac
  (antes a Calculadora aberta na foto não tinha sinal
  nenhum; casamento conservador nome/título ou
  chave/classe da janela que o vigia já lista, redesenha
  só quando muda) e fio de luz no topo do vidro, sem
  gloss velho. Spotlight: tinta do cartão um pouco mais
  escura/fechada (68,82,102 a 0,47) pra leitura sobre a
  aurora clara, divisórias mais delicadas (alfa 115 →
  72), hover da linha mais visível (alfa 56 → 84) e
  respiro maior entre lupa, cursor e texto na pílula.
  Fundinho branco e Liquid Glass forte só Dock/Spotlight
  mantidos. Testado clicando de verdade em Xvfb
  1920×1200, casa isolada, relógio real de Brasília:
  Dock hover centro/pontas/Lixeira, clique abriu a
  Calculadora e o pontinho acendeu embaixo dela, esconde
  com app aberto e volta com mouse embaixo; Spotlight
  busca "not", seta, Tab filtros, conta 125 + 375,
  hover, Esc fechou — logs de erro vazios. Foto final
  `computador-retro-dock-spotlight-polimento-0053.png`,
  antes/depois `dockspot-antes-*`/`dockspot-depois-*`/
  `dockspot-final-*` (+`dockspot-antes-depois.png`),
  crops `zoom-dockspot-*`, script
  `teste-dockspot-final.py`, patches
  `patch-dockspot-dock.diff`/
  `patch-dockspot-spotlight.diff` e backups
  `*.bak-antes-dockspot-0051` em `hidden_files/` do
  goal. Limites: Xvfb sem compositor, Core 2 Duo/UTM SE
  não testados, veredito do Gustavo pendente. Só local,
  nada GitHub/Drive.
- **Polimento visual: Ajustes > Ilha Dinâmica em
  quatro cartões** (00:09, só visual/texto, mesmos
  controles vivos e mesmas chaves). Defeitos reais da
  foto antes (00:05): o título da página repetia no
  cartão e no interruptor ("Ilha Dinâmica" três
  vezes), a nota longa de duas linhas misturava
  pílula/expansão/desligar no tamanho das linhas, os
  dois rádios (Pequena/Normal/Grande e No
  topo/Embaixo) não diziam o que eram, os três botões
  de teste ficavam empilhados todos azuis com
  larguras diferentes, nada dizia que com a Ilha
  desligada os testes não mostram nada
  (`_ilha_evento` confere `ilha_dinamica`) e o
  subtítulo "Pílula preta menor no topo da tela"
  nem valia com a posição embaixo. Agora cartões
  Pílula (interruptor "Mostrar Ilha Dinâmica") /
  Tamanho / Posição / Testar (botões lado a lado,
  notificação azul e os outros cinza), notas menores
  (tamanho 11) com uma linha por fato (expande para
  notificações/música/timer/Muse/AirDrop; desligado
  some da tela; tamanho vale pra fechada e expandida;
  no topo centrada na barra de menus, embaixo logo
  acima da Dock; botão direito na pílula também muda
  tamanho e posição; música fica na pílula fechada;
  com a Ilha desligada os testes não mostram nada) e
  subtítulo "Pílula, tamanho, posição e testes".
  Nenhum controle morto: `ilha.py` lê
  `ilha_dinamica`/`ilha_tamanho`/`ilha_posicao`.
  Testado clicando de verdade em Xvfb 1920×1200,
  relógio real de Brasília, casa isolada,
  xfconf-query em stub declarado que só registra os
  argumentos, Ilha de verdade dentro do Xvfb
  (`_aplicar_ilha` mata e relança `apps/ilha.py`;
  nenhuma Ilha rodando fora do teste e nenhum órfão
  no fim): os três testes dispararam evento de
  verdade (notificação expandiu a pílula na foto,
  música e AirDrop conferidos no arquivo de evento),
  tamanho Grande → Normal e posição Embaixo → No
  topo conferidos no config com a Ilha relançando,
  interruptor desligou (config e processo morto),
  teste com a Ilha desligada não disparou nada,
  religou e a Ilha voltou, troca pra Geral pela
  barra lateral e volta, rolagem sem vão, zoom
  ampliou e voltou ao tamanho/posição exatos, Esc
  ok — FALHAS: nenhuma, log de erros vazio. Foto
  final `computador-retro-ilha-ajustes-polimento.png`,
  antes/depois `ilha-ajustes-antes-*`/
  `ilha-ajustes-depois-*`
  (+`ilha-ajustes-antes-depois.png`), crops
  `zoom-ilha-ajustes-*`, script
  `teste-ilha-ajustes-polimento.py`, patch
  `patch-ilha-ajustes-polimento.diff` e backup
  `ajustes.py.bak-antes-ilha-ajustes-0006` em
  `hidden_files/` do goal. Limites: xfconf em stub,
  Xvfb sem compositor, Core 2 Duo/UTM SE não
  testados, veredito do Gustavo pendente. Só local,
  nada GitHub/Drive.

## Não publicado (local) — 2026-12-25

- **Polimento visual: Ajustes > Tela de Início com a
  nota certa dos ícones** (23:45, só visual/texto,
  mesmos controles vivos e mesmas chaves). Defeitos
  reais da foto antes (23:42): cartão único no vazio,
  a nota de "Ícones grandes" dizia "Dock e área de
  trabalho", mas o interruptor só muda o tamanho dos
  ícones da área de trabalho (os da Dock não mudam),
  "Mostrar Dock" não dizia que desligado ela some de
  vez, notas longas de duas linhas e subtítulo
  "Ícones e dock". Agora cartões Ícones / Dock /
  Biblioteca, nota menor e uma linha por fato
  (desligado os ícones voltam ao normal; Dock
  desligada não volta nem com o mouse embaixo;
  "Manter visível" desligado só aparece com o mouse
  bem embaixo) e subtítulo "Ícones, Dock e
  Biblioteca". Testado clicando de verdade em Xvfb
  1920×1200, relógio real de Brasília, casa isolada,
  xfconf-query em stub declarado que só registra os
  argumentos: os quatro interruptores desligaram e
  religaram no config, icon-size 48 e 64 conferidos
  no stub, lateral Geral → Tela de Início, rolagem,
  zoom voltando exato, Esc, log de erros vazio.
  Xvfb sem compositor; Core 2 Duo/UTM SE não
  testados. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Notificações com o
  estilo certo** (23:27, só visual/texto, mesmos
  controles vivos e mesmas chaves). Defeitos reais da
  foto antes (23:22): o segmento abria em "Nenhum" sem
  chave salva, mas o sistema age como Banners
  (`foco.prefs_notificacoes`), a nota dizia "Alertas
  ficam até clicar" (somem em 30 segundos), Som dos
  Avisos e Mostrar na Ilha não tinham nota nenhuma,
  Por app não explicava interruptor nem estilo, os
  Recentes não diziam que mostram só os 2 mais novos
  (guardam até 30) e o subtítulo "Avisos dos apps" não
  dizia o que tem na página. Agora cartões Avisos
  (Permitir no topo, segmento em Banners de verdade,
  uma nota menor por estilo) / Som e Ilha (som exige
  também "Sons do Sistema" em Sons; com Foco ligado os
  avisos ficam segurados) / Por app (desligado só
  guarda nos Recentes; estilo do app vale mais que o
  geral) / Recentes (nota dos 2/30, "Limpar recentes"
  cinza com texto vermelho, não mais azul igual ao
  botão de teste) e subtítulo "Estilo, som, Ilha e
  avisos por app". Testado clicando de verdade em Xvfb
  1920×1200, relógio real de Brasília, casa isolada,
  xfconf-query em stub declarado que só registra os
  argumentos: Permitir desligou/religou no config e
  chamou o stub com do-not-disturb true/false, estilo
  Alertas → Banners, Som e Ilha desligaram/religaram,
  Lembretes desligou/religou e o popup trocou pra
  Alertas e voltou pra Igual ao geral, aviso de teste
  de verdade entrou nos Recentes (Ilha expandiu na
  foto) e Limpar esvaziou, troca pra Geral pela barra
  lateral e volta, rolagem sem vão, zoom ampliou e
  voltou ao tamanho/posição exatos, Esc ok — FALHAS:
  nenhuma, log de erros vazio. Foto final
  `computador-retro-notificacoes-polimento.png`,
  antes/depois `notificacoes-antes-*`/
  `notificacoes-depois-*`
  (+`notificacoes-antes-depois.png`), crops
  `zoom-notificacoes-*`, script
  `teste-notificacoes-polimento.py`, patch
  `patch-notificacoes-polimento.diff` e backup
  `ajustes.py.bak-antes-notificacoes-polimento-2322`
  em `hidden_files/` do goal. Limites: xfconf em stub,
  Xvfb sem compositor, Core 2 Duo/UTM SE não testados,
  veredito do Gustavo pendente. Só local, nada
  GitHub/Drive.
- **Polimento visual: Ajustes > Busca sem interruptor
  morto** (23:04, só visual/texto, mesmos controles
  vivos e mesmas chaves). Defeitos reais da foto antes
  (23:01): um cartão só no vazio da página, o botão de
  abrir o Spotlight perdido no fim da lista e o
  interruptor "Spotlight" morto — a chave `spotlight`
  era salva e nenhum código lia, então desligar não
  impedia o Spotlight de abrir. Agora três cartões
  (Spotlight com o botão no topo / O que aparece /
  Histórico), notas menores (tamanho 11) com uma linha
  por fato (painel na lateral com o Muse, também abre
  pela lupa na barra de menus; desligado o histórico
  nada novo é anotado e fica só neste aparelho) e
  subtítulo "Spotlight, resultados e histórico".
  Testado clicando de verdade em Xvfb 1920×1200,
  relógio real de Brasília, casa isolada, sem stub:
  Mostrar Apps e Buscas Recentes desligaram e
  religaram no config, nenhuma chave spotlight
  gravada, o botão abriu o Spotlight de verdade
  (processo apps_v9 spotlight conferido) e o Esc
  fechou, troca pra Geral pela barra lateral e volta
  pra Busca, rolagem sem vão, zoom ampliou e voltou
  ao tamanho/posição exatos, Esc ok — FALHAS:
  nenhuma, log de erros vazio. Foto final
  `computador-retro-busca-polimento.png`, antes/depois
  `busca-antes-*`/`busca-depois-*`
  (+`busca-antes-depois.png`), crops `zoom-busca-*`,
  script `teste-busca-polimento.py`, patch
  `patch-busca-polimento.diff` e backup
  `ajustes.py.bak-antes-busca-polimento-2300` em
  `hidden_files/` do goal. Limites: Xvfb sem
  compositor, Core 2 Duo/UTM SE não testados,
  veredito do Gustavo pendente. Só local, nada
  GitHub/Drive.
- **Polimento visual: Ajustes > Sons sem interruptor
  morto** (22:45, só visual/texto, mesmos controles
  vivos e mesmas chaves). Defeitos reais da foto antes
  (22:42): um cartão só no vazio da página, slider de
  volume sem nota nenhuma e o interruptor "Som do
  Teclado" morto — a chave `som_teclado` era salva e
  nenhum código lia, então ligar não fazia som nenhum.
  Agora dois cartões (Volume / Sons), notas menores
  (tamanho 11) com uma linha por fato (0% a 100% com a
  porcentagem na Ilha, 0% mudo; desligado os avisos
  chegam sem som; pra tocar, este interruptor e o
  "Som dos Avisos" de Notificações precisam estar
  ligados, que é como o foco.py lê), descrição no
  interruptor que fica e subtítulo "Volume, avisos e
  sons do sistema". Testado clicando de verdade em
  Xvfb 1920×1200, relógio real de Brasília, casa
  isolada, pactl/amixer em stubs declarados que só
  registram os argumentos: slider gravou volume 43 no
  config e chamou pactl/amixer com 43%, Sons do
  Sistema desligou e religou no config, nenhuma chave
  som_teclado gravada, troca pra Geral pela barra
  lateral e volta rolando a lateral até Sons, rolagem
  sem vão, zoom ampliou e voltou ao tamanho/posição
  exatos, Esc ok — FALHAS: nenhuma, log de erros
  vazio. Foto final
  `computador-retro-sons-polimento.png`, antes/depois
  `sons-antes-*`/`sons-depois-*`
  (+`sons-antes-depois.png`), crops `zoom-sons-*`,
  script `teste-sons-polimento.py`, patch
  `patch-sons-polimento.diff` e backup
  `ajustes.py.bak-antes-sons-polimento-2242` em
  `hidden_files/` do goal. Limites: pactl/amixer em
  stub (sem placa de som aqui), Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Central de Controle com
  botões lado a lado** (22:26, só visual/texto, mesmos
  botões e mesmas ações, nenhuma chave nova). Defeitos
  reais da foto antes (22:24): um cartão só no vazio da
  página, os dois botões empilhados os dois azuis com
  larguras diferentes, o botão "Foco" sem dizer que abre
  o painel (parecia ligar um modo direto), nada sobre o
  que o Spotlight abre, notas no tamanho das linhas
  misturando modos e barra de menus numa frase só, e
  brilho/volume soltos no mesmo cartão; o subtítulo
  "Atalhos rápidos que funcionam" repetia o cartão sem
  dizer o que tem na página. Agora botões lado a lado
  (Abrir Spotlight azul, Abrir painel do Foco cinza),
  notas menores (tamanho 11) com uma linha por fato
  (Spotlight abre a busca de aplicativos/arquivos/Muse;
  o painel liga e desliga os seis modos; com modo
  ligado as notificações ficam seguradas e o resumo
  chega ao desligar; o mesmo painel abre pela lua na
  barra de menus), cartão separado "Brilho e volume"
  apontando Tela e Brilho e Sons, subtítulo "Spotlight,
  Foco, brilho e volume". Testado clicando de verdade
  em Xvfb 1920×1200, relógio real de Brasília, casa
  isolada, sem stub: Spotlight abriu de verdade (janela
  e processo apps_v9 spotlight conferidos) e fechou no
  Esc, painel do Foco abriu de verdade (janela e
  processo foco.py painel conferidos) e fechou no Esc,
  config intacto, troca pra Geral pela barra lateral e
  volta, rolagem sem vão, zoom ampliou e voltou ao
  tamanho/posição exatos, Esc ok — FALHAS: nenhuma, log
  de erros vazio. Foto final
  `computador-retro-controle-polimento.png`, antes/depois
  `controle-antes-*`/`controle-depois-*`
  (+`controle-antes-depois.png`), crops
  `zoom-controle-*`, script
  `teste-controle-polimento.py`, patch
  `patch-controle-polimento.diff` e backup
  `ajustes.py.bak-antes-controle-polimento-2224` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Tela e Brilho em três
  cartões** (22:05, só visual/texto, mesmos controles e
  mesmas chaves). Defeitos reais da foto antes (22:01):
  o slider de brilho não tinha nota nenhuma (não dizia o
  mínimo de 20%, nem que o brilho físico do iPad/monitor
  é outra coisa), e o segundo cartão misturava "Liquid
  Glass e bloqueio" — o radio do vidro duplicado de
  Aparência sem dizer que só mexe na opacidade da
  moldura das janelas (frame_opacity 92/100), nota do
  bloqueio no tamanho das linhas e "Bloqueio: Nunca"
  redundante. Agora três cartões (Brilho / Liquid Glass /
  Bloqueio automático), notas menores (tamanho 11) com
  uma linha por fato, subtítulo "Brilho, vidro e bloqueio
  automático" e o segmento só "Nunca". Testado clicando
  de verdade em Xvfb 1920×1200, relógio real de Brasília,
  casa isolada, xfconf-query e xrandr em stubs declarados
  (argumentos exatos conferidos): brilho baixo → alto
  salvando no config e chamando xrandr --brightness na
  tela conectada do stub, Liquid Glass tingido →
  transparente conferindo frame_opacity 100 → 92 no stub,
  bloqueio 5 minutos → Nunca, troca pra Geral pela barra
  lateral e volta, rolagem sem vão, zoom ampliou e
  voltou ao tamanho/posição exatos, Esc ok — FALHAS:
  nenhuma, log de erros vazio. Foto final
  `computador-retro-tela-polimento.png`, antes/depois
  `tela-antes-*`/`tela-depois-*` (+`tela-antes-depois.png`),
  crops `zoom-tela-*`, script `teste-tela-polimento.py`,
  patch `patch-tela-polimento.diff` e backup
  `ajustes.py.bak-antes-tela-polimento-2202` em
  `hidden_files/` do goal. Limites: xfconf/xrandr em stub,
  Xvfb sem compositor, Core 2 Duo/UTM SE não testados,
  veredito do Gustavo pendente. Só local, nada
  GitHub/Drive.
- **Polimento visual: Ajustes > Aparência sem promessa
  falsa** (21:48, só visual/texto, mesmos controles e
  mesmas chaves). Defeitos reais da foto antes (21:42):
  o cartão repetia o título da página ("Aparência"), as
  notas estavam no tamanho das linhas, o Liquid Glass
  prometia "vidro leve e claro" contra "vidro mais
  fechado" (o código só mexe na opacidade da moldura das
  janelas, frame_opacity 92/100; o vidro desenhado na
  Dock/Ilha/menus não muda), a cor de destaque dizia
  "vale na hora" sem dizer que os menus só pegam a cor
  nova ao abrir de novo, e "Tamanho do texto" não tinha
  nota nenhuma — só vale pras letras dos Ajustes ao
  reabrir, os outros apps não mudam. Agora cartão "Claro
  ou escuro", notas menores (tamanho 11) com uma linha
  por fato, subtítulo "Claro ou escuro, cor, vidro e
  texto" e a nota do texto com os tamanhos (11/12/14).
  De quebra, o tamanho do texto agora salva como número
  no config (antes o arquivo guardava texto e a memória
  número). Testado clicando de verdade em Xvfb 1920×1200,
  relógio real de Brasília, casa isolada, xfconf-query em
  stub declarado (não existe nesta máquina; argumentos
  exatos conferidos): prévia Escuro → Claro conferindo
  config e tema Materia-dark/light no stub, cor roxo →
  azul, Liquid Glass tingido → transparente conferindo
  frame_opacity 100 → 92 no stub, texto Grande → Normal
  salvando número 14 → 12, troca pra Geral pela barra
  lateral e volta, rolagem sem vão, zoom ampliou e
  voltou ao tamanho/posição exatos, Esc ok — FALHAS:
  nenhuma, log de erros vazio. Foto final
  `computador-retro-aparencia-polimento.png`,
  antes/depois `aparencia-antes-*`/`aparencia-depois-*`
  (+`aparencia-antes-depois.png`), crops
  `zoom-aparencia-*`, script
  `teste-aparencia-polimento.py`, patch
  `patch-aparencia-polimento.diff` e backup
  `ajustes.py.bak-antes-aparencia-polimento-2141` em
  `hidden_files/` do goal. Limites: xfconf em stub (quem
  aplica de verdade é o Xfce no sistema), Xvfb sem
  compositor, Core 2 Duo/UTM SE não testados, veredito do
  Gustavo pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Acessibilidade sem promessa
  falsa** (21:28, só visual/texto, mesmos três interruptores
  e mesmas chaves). Defeitos reais da foto antes (21:24): o
  subtítulo dizia "Visão e movimento" sem nenhum controle
  de movimento na página, era um cartão só "Visão" perdido
  no vazio, "Zoom" não dizia que só mexe nos ícones da área
  de trabalho, "Reduzir Transparência" prometia desligar
  "os efeitos de vidro" (só o compositor das janelas
  desliga; o vidro desenhado nos apps continua) e "Texto
  em Negrito — fonte maior e mais forte" era falso: o
  código só põe a Noto Sans em 14, peso igual. Agora três
  cartões no desenho das páginas polidas: "Área de
  trabalho" (Ícones Maiores, 48 para 64, nota menor dizendo
  que janelas/Dock/apps não aumentam), "Janelas" (Reduzir
  Transparência, nota dizendo que o vidro da Dock/Ilha/
  menus continua e que ao desligar o compositor volta) e
  "Texto" (Texto Maior, 14 em vez do tamanho escolhido,
  nota dizendo que o peso não muda e que ao desligar volta
  o tamanho de Aparência); subtítulo virou "Ícones,
  transparência e texto". De quebra, desligar o Texto
  Maior agora volta pro tamanho escolhido em Aparência
  (config), não pro de quando os Ajustes abriram. Testado
  clicando de verdade em Xvfb 1920×1200, relógio real de
  Brasília, casa isolada, xfconf-query em stub declarado
  (não existe nesta máquina; o teste confere os argumentos
  exatos de cada chamada): os três ligaram e desligaram
  conferindo o config e a volta exata no stub (ícone
  64→48, compositor false→true, fonte 14→12), troca pra
  Geral pela barra lateral e volta, rolagem sem vão, zoom
  ampliou e voltou ao tamanho/posição exatos, Esc ok —
  FALHAS: nenhuma, log de erros vazio. Foto final
  `computador-retro-acessibilidade-polimento.png`,
  antes/depois `acessibilidade-antes-*`/
  `acessibilidade-depois-*`
  (+`acessibilidade-antes-depois.png`), crops
  `zoom-acessibilidade-*`, script
  `teste-acessibilidade-polimento.py`, patch
  `patch-acessibilidade-polimento.diff` e backup
  `ajustes.py.bak-antes-acessibilidade-polimento-2125` em
  `hidden_files/` do goal. Limites: xfconf em stub (quem
  aplica de verdade é o Xfce no sistema), Xvfb sem
  compositor, Core 2 Duo/UTM SE não testados, veredito do
  Gustavo pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Bateria em português e sem
  interruptor falso** (21:06, só visual/texto, nenhum
  controle novo). Defeitos reais da foto antes (21:03, com
  bateria simulada declarada — esta máquina não tem bateria,
  a página só existe com BAT de verdade): o estado vinha cru
  em inglês ("82% • Charging"), o interruptor "Modo de
  Economia de Energia" era morto (salvava a chave
  economia_energia, nenhum código a lia) e prometia reduzir
  efeitos sem fazer nada, o subtítulo repetia a promessa
  ("Nível e economia de energia") e era um cartão só sem
  cabeçalho perdido no vazio. Agora o mesmo desenho das
  páginas polidas: cartão "Agora" com o nível grande, o
  estado em português embaixo e a pilha desenhada à direita
  na proporção da carga (verde carregando, raio desenhado
  sem emoji, laranja com 20% ou menos fora da tomada);
  cartão "Carregamento" com a fonte de energia (Tomada/
  Bateria) e a nota menor dizendo que no UTM a bateria do
  iPad não aparece aqui dentro. O status do sysfs agora é
  traduzido na leitura (Charging/Discharging/Full/Not
  charging/Unknown), interruptor removido com a chave antiga
  intacta no config, subtítulo virou "Nível e carregamento".
  Testado clicando de verdade em Xvfb 1920×1200, relógio
  real de Brasília, casa isolada, bateria simulada 82%
  Charging: tradução conferida nos cinco estados e sem
  bateria, chave antiga intacta, troca pra Geral pela barra
  lateral e volta, rolagem sem vão, zoom ampliou e voltou
  ao tamanho/posição exatos, Esc ok — FALHAS: nenhuma, log
  de erros vazio. Foto final
  `computador-retro-bateria-polimento.png`, antes/depois
  `bateria-antes-*`/`bateria-depois-*`
  (+`bateria-antes-depois.png`), crops `zoom-bateria-*`,
  script `teste-bateria-polimento.py` (+ lançador
  `abrir-ajustes-bateria-simulada.py`), patch
  `patch-bateria-polimento.diff` e backup
  `ajustes.py.bak-antes-bateria-polimento-2102` em
  `hidden_files/` do goal. Limites: bateria da foto é
  simulada (declarado), Xvfb sem compositor, Core 2 Duo/UTM
  SE não testados, veredito do Gustavo pendente. Só local,
  nada GitHub/Drive.
- **Polimento visual: Ajustes > Data e Hora com exemplos de
  hoje e relógio analógico** (20:43, só visual/texto, mesmos
  controles). Defeitos reais da foto antes (20:42): os
  exemplos dos interruptores eram fixos — "sáb." e "19 de
  dez." — mentindo no resto do ano (hoje é sex., 25 de
  dez., igual à barra de menus); as notas dos cartões
  estavam no tamanho das linhas; o título da seção "Fuso
  horário" repetia a primeira linha do cartão; e o cartão
  Agora era só a hora perdida num vazio à direita. Agora
  os exemplos são o dia e a data de hoje de verdade, as
  notas desceram pro tamanho menor das páginas polidas, a
  seção virou "Fuso" e o cartão Agora ganhou o relógio
  analógico desenhado à direita (hora real, redesenha no
  mesmo segundo do relógio digital). Testado clicando de
  verdade em Xvfb 1920×1200, relógio real de Brasília,
  casa isolada: segmentado 12h → 24h conferindo o config,
  interruptor de segundos ligou/desligou conferindo o
  config, troca pra Geral pela barra lateral e volta,
  rolagem sem vão, zoom ampliou e voltou ao
  tamanho/posição exatos, Esc ok — FALHAS: nenhuma, log de
  erros vazio. Foto final
  `computador-retro-datahora-polimento.png`, antes/depois
  `datahora-antes-*`/`datahora-depois-*`
  (+`datahora-antes-depois.png`), crops
  `zoom-datahora-*`, script `teste-datahora-polimento.py`,
  patch `patch-datahora-polimento.diff` e backup
  `ajustes.py.bak-antes-datahora-polimento-2042` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.

- **Polimento visual: Ajustes > Multitarefa e Gestos sem
  interruptor falso** (20:29, só visual/texto, mesmas ações).
  Defeitos reais da foto antes (20:24): o título da seção
  repetia o da página, era um cartão só perdido no vazio com
  o segmentado sem rótulo, uma parede de texto das áreas de
  trabalho no tamanho das linhas, a nota do Stage Manager
  solta depois do botão e um interruptor morto — "Gestos"
  salvava a chave gestos no config, mas nenhum código a lia.
  Agora três cartões: "Modo das janelas" (segmentado com a
  nota do Stage Manager menor), "Janelas divididas"
  (interruptor real) e "Áreas de Trabalho" com uma linha por
  fato (abrir, o que cada área guarda, criar/renomear/apagar)
  e o mesmo botão; interruptor morto removido, chave antiga
  intacta no config. Testado clicando de verdade em Xvfb
  1920×1200, relógio real de Brasília, casa isolada:
  segmentado Stage Manager → Apps em Janelas conferindo o
  config, interruptor ligou/desligou conferindo o config,
  botão abriu as Áreas de Trabalho de verdade, troca pra
  Busca pela barra lateral e volta, rolagem sem vão, zoom
  ampliou e voltou ao tamanho/posição exatos, Esc ok —
  FALHAS: nenhuma, log de erros vazio. Foto final
  `computador-retro-multitarefa-polimento.png`, antes/depois
  `multitarefa-antes-*`/`multitarefa-depois-*`
  (+`multitarefa-antes-depois.png`), crops
  `zoom-multitarefa-*`, script
  `teste-multitarefa-polimento.py`, patch
  `patch-multitarefa-polimento.diff` e backup
  `ajustes.py.bak-antes-multitarefa-polimento-2026` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Conta com avatar e dois
  cartões** (20:03, só visual/texto, nenhum controle novo).
  Defeitos reais da foto antes (20:02): o nome aparecia três
  vezes (barra lateral, título da página e título da seção),
  a página não tinha o avatar que a lateral e Usuários já
  mostram, e era um cartão só perdido no vazio, com a nota
  das atualizações no tamanho das linhas e o valor de
  Usuários em minúsculas ("trocar, criar e apagar"). Agora:
  cartão "Conta" com avatar desenhado de 64px (cor/foto do
  usuário atual), nome uma vez só e "Usuário atual neste
  computador" em verde discreto, linha Usuários com
  "Trocar, criar e apagar"; cartão "Este aparelho" com nome
  do aparelho, versão do sistema e "Atualizações — GitHub
  ao ligar", nota menor embaixo. Nome/avatar continuam de
  `usuarios.atual()` e a versão de `versao_atual()`, nada
  inventado. Testado clicando de verdade em Xvfb 1920×1200,
  relógio real de Brasília, casa isolada: linha Usuários
  abriu Usuários e a lateral voltou pra Conta, rolagem sem
  vão, zoom ampliou e voltou ao tamanho/posição exatos,
  Esc ok — FALHAS: nenhuma, log de erros vazio. Foto final
  `computador-retro-conta-polimento.png`, antes/depois
  `conta-antes-*`/`conta-depois-*`
  (+`conta-antes-depois.png`), crops `zoom-conta-*`, script
  `teste-conta-polimento.py`, patch
  `patch-conta-polimento.diff` e backup
  `ajustes.py.bak-antes-conta-polimento-2003` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Wi-Fi e Bluetooth**
  (19:45, só visual/texto, nenhum controle novo).
  Defeitos reais das fotos antes (19:42): só o Wi-Fi tinha
  cabeçalho de seção ("Rede", repetindo o subtítulo da
  página) e o Bluetooth não, então o cartão de uma página
  nascia mais embaixo que o da outra; o estado era um valor
  cinza igual pra conectado e pra sem adaptador, com o nome
  cru da interface entre parênteses ("Conectado (host0)");
  e cada página era um cartão só com uma parede de texto no
  tamanho das linhas, perdido no vazio. Agora as duas têm
  o mesmo desenho das páginas polidas: cartão "Conexão" /
  "Acessórios" com estado em ponto colorido (verde
  conectado/ligado, cinza sem), uma linha por fato
  (interface e como chega / como conecta e o que aparece
  aqui dentro), nota menor, e um segundo cartão "Trocar de
  rede" / "Parear um acessório" dizendo onde isso se faz
  (Ajustes do iPad) e que aqui dentro não há lista de
  redes nem pareamento. Estado continua vindo de
  `info_rede()`/`info_bluetooth()`, sem rede inventada.
  Testado clicando de verdade em Xvfb 1920×1200, relógio
  real de Brasília, casa isolada, comandos de leitura
  reais (nada de rede alterada): troca Wi-Fi ↔ Bluetooth
  pela barra lateral e volta nas duas, rolagem sem vão,
  zoom ampliou e voltou ao tamanho/posição exatos nas
  duas, Esc ok — FALHAS: nenhuma, log de erros vazio.
  Foto final `computador-retro-rede-polimento.png`,
  antes/depois `rede-antes-*`/`rede-depois-*`
  (+`rede-antes-depois.png`), crops `zoom-rede-*`, script
  `teste-rede-polimento.py`, patch
  `patch-rede-polimento.diff` e backup
  `ajustes.py.bak-antes-rede-polimento-1943` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Programas do Windows, Apps
  Android e Apps de iPhone** (19:27, só visual, mesmas ações).
  Defeitos reais das fotos antes (19:21–19:22): nas três
  páginas o título da seção repetia o título da página; os
  botões ficavam empilhados, os dois azuis e com larguras
  diferentes; o texto era uma parede misturando como funciona,
  onde funciona e o limite do iPad; no .exe um estado vazio
  deixava um vão entre o texto e os botões (Label cru com
  quebra fixa em 590px) e, sem o terminal do Xfce, instalar o
  Wine congelava os Ajustes inteiros; no .apk clicar em
  instalar o Play Services não mostrava nada. Agora: cartão
  "Suporte" com uma linha por fato (suporte, arquitetura/Play
  Services, como abre / o que dá pra ver), cartão "Onde
  funciona" no .exe e "Google Play Services e iPad" no .apk,
  botões lado a lado (principal azul, secundário cinza),
  estado desenhado com ponto colorido escondido até a primeira
  ação nas três páginas e instalação do Wine fora da janela
  (botão cinza "Instalando…", pontinhos andando, mesmo script
  e mesmo limite de tempo). Testado clicando de verdade em
  Xvfb 1920×1200, relógio real de Brasília, casa isolada,
  comandos externos em stub declarado (nada instalado nem
  aberto de verdade): instalar .exe, Canva, abrir .apk,
  Play Services e abrir .ipa chamaram os comandos certos com
  o estado aparecendo, rolagem sem vão, zoom ampliou e voltou
  ao tamanho/posição exatos nas três, Esc ok — FALHAS:
  nenhuma, log de erros vazio. Foto final
  `computador-retro-programas-polimento.png`, antes/depois
  `programas-antes-*`/`programas-depois-*`
  (+`programas-antes-depois.png`), crops `zoom-programas-*`,
  script `teste-programas-polimento.py`, patch
  `patch-programas-polimento.diff` e backup
  `ajustes.py.bak-antes-programas-polimento-1922` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: seletor de arquivo de vidro no lugar do
  diálogo cru do Tk** (19:11, só visual, mesma função).
  Defeitos reais da foto antes (19:03): todo "Escolher
  arquivo" do sistema abria a caixa bege quadrada do Tk, sem
  título nem semáforo, com o caminho inteiro exposto em
  "Diretório:", ícones minúsculos, barra de rolagem
  horizontal, botões quadrados com sublinhado e aviso de
  substituir com triângulo e o caminho completo. Agora
  `escolher_arquivo` em `apps/macbook.py` é uma janela do
  sistema: cantos recortados na escala única (raio de
  diálogo), semáforo, título centrado, barra lateral de
  Favoritos, voltar + nome da pasta + caminho curto
  (~/Downloads), lista em cartão branco com ícone desenhado
  (pasta azul, documento com faixa da extensão),
  tamanho em KB/MB/GB e data, seleção em pílula azul, campo
  de nome em pílula branca com anel de foco e o nome sem a
  extensão já selecionado, botões pílula e "Substituir
  arquivo?" no diálogo arredondado da casa (que também
  perdeu o vão do ícone vazio). Todas as 12 chamadas
  trocadas: Exportar/Importar configurações, foto do
  usuário, papel de parede, foto/papel da tela de bloqueio
  (Ajustes), AirDrop, Ponte iPhone, exportar nota (Notas),
  importar atalho (Atalhos) e imagem do ícone (Launcher);
  filtro por tipo, extensão padrão, Nova pasta, Esc
  cancelando e duplo clique abrindo continuam iguais.
  Testado clicando de verdade em Xvfb 1920×1200, relógio
  real de Brasília, casa isolada: Esc cancelou sem tocar no
  zip, Salvar por cima confirmou Substituir e exportou o
  zip de verdade, Importar com duplo clique importou e
  aplicou (estado verde na página) — FALHAS: nenhuma, log
  de erros vazio. Foto final
  `computador-retro-arquivo-polimento.png`, antes/depois
  `arquivo-antes-*`/`arquivo-depois-*`
  (+`arquivo-antes-depois.png`), crops `zoom-arquivo-*`,
  script `teste-arquivo-polimento.py`, patch
  `patch-arquivo-polimento.diff` e backups
  `*.py.bak-antes-arquivo-polimento-1905` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Desempenho e Modos sem
  interruptor falso** (18:43, só visual/texto, nenhum
  controle novo). Defeitos reais da foto antes (18:41): o
  mesmo controle "modo" tinha nomes diferentes aqui
  ("Mais desempenho/Mais visual") e na página Game
  ("Desempenho/Visual"); os três modos vinham numa parede
  de texto com "scaling" em inglês; e o cartão "Leveza
  v7" (nome interno vazando) tinha dois interruptores
  mortos — Serviços leves e Aquecer cache dos apps
  salvavam servicos_leves/cache_apps no config, mas
  nenhum código lia essas chaves. Agora: cartão "Modo de
  uso" com os mesmos nomes da página Game, uma linha por
  modo (Menos efeito, mais RAM livre / Liquid Glass
  completo / Emulador em primeiro lugar) e rodapé "a
  ampliação de gráficos só entra se sobrar bastante RAM"
  (também na página Game); cartão morto removido, chaves
  antigas intactas no config. Testado clicando de verdade
  em Xvfb 1920×1200, relógio real de Brasília, casa
  isolada: Desempenho → Modo Game → Visual conferindo o
  config a cada clique, rolagem sem vão, zoom ampliou e
  voltou ao tamanho/posição exatos, Esc ok — FALHAS:
  nenhuma, log de erros vazio. Foto final
  `computador-retro-desempenho-polimento.png`,
  antes/depois `desempenho-antes-*`/`desempenho-depois-*`
  (+`desempenho-antes-depois.png`), crops
  `zoom-desempenho-*`, script
  `teste-desempenho-polimento.py`, patch
  `patch-desempenho-polimento.diff` e backup
  `ajustes.py.bak-antes-desempenho-polimento-1844` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Apps com nome e ícone de
  verdade** (18:25, só visual/leitura, nenhum controle
  novo). Defeitos reais da foto antes (18:23): a lista lia
  só `/usr/share/applications` e mostrava o nome cru do
  arquivo (libreoffice-startcenter, libreoffice-xsltfilter,
  python3.12, vim), incluindo dois apps ocultos
  (NoDisplay) e nenhum app do Computador Retrô, que mora
  em `~/.local/share/applications`; cada linha repetia
  "instalado", a lista cortava em 10 sem dizer e, se não
  achasse nada, inventava quatro nomes. Agora: cartão
  "Resumo" com o total real (38 aplicativos na foto) e o
  caminho da Biblioteca, e cartão "Todos os aplicativos"
  em ordem alfabética com o nome do `.desktop` (pt_BR
  quando tem) e o ícone certo no fundinho branco igual ao
  do iPad; ocultos fora, duplicado pelo nome uma vez só,
  sem ícone resolvível entra grade de pontos desenhada
  (sem inicial nem emoji) e lista vazia diz que não achou
  nada. Testado rolando de verdade em Xvfb 1920×1200,
  relógio real de Brasília, casa isolada: rolagem até o
  fim (YouTube) e volta sem vão, zoom ampliou e voltou ao
  tamanho/posição exatos, Esc ok, config intacta —
  FALHAS: nenhuma, log de erros vazio. Foto final
  `computador-retro-apps-polimento.png`, antes/depois
  `apps-antes-*`/`apps-depois-*` (+`apps-antes-depois.png`),
  crops `zoom-apps-*`, script `teste-apps-polimento.py`,
  patch `patch-apps-polimento.diff` e backup
  `ajustes.py.bak-antes-apps-polimento-1825` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Memória Virtual em dois
  cartões e segmentado que volta a salvar** (18:07, só
  visual/texto, nenhum controle novo). Defeitos reais da
  foto antes (18:04): o título da seção repetia o da
  página; o segmentado estava quebrado — com a config em
  4 GB a pílula marcava 0,5 GB e clicar em qualquer
  segmento levantava ValueError ('4.0' não casava com as
  opções '4'/'8'), sem salvar config nem
  memoria-virtual.conf; o texto presumia "2 GB de RAM +
  16 GB = 18 GB" contradizendo a RAM real de 8,4 GB logo
  acima; e a parede de texto misturava capacidade,
  lentidão, ponto ideal e "vale no próximo login", com o
  segmentado sem rótulo (não dizia que é o tamanho
  escolhido, diferente do atual) e desalinhado das linhas
  (padx 8 contra 14). Agora: cartão "Neste computador"
  (RAM e memória virtual atual reais) e cartão "Tamanho
  escolhido" com explicação curta, segmentado alinhado
  marcando o valor da config, linhas "Ponto ideal 4 a
  8 GB" e "Capacidade com 16 GB" calculada da RAM real
  já lida (8,4 + 16 = 24,4 GB na foto) e "Vale no
  próximo login" como rodapé. Mesmo salvar de sempre
  (memoria_virtual_gb + ZRAM_GB/SWAP_GB). Testado
  clicando de verdade em Xvfb 1920×1200, relógio real de
  Brasília, casa isolada: hover e clique 4→8 GB
  conferindo config.json e memoria-virtual.conf, volta
  pra 4 GB conferindo os dois, rolagem sem vão, zoom
  ampliou e voltou ao tamanho/posição exatos, Esc ok —
  FALHAS: nenhuma, log de erros vazio (no antes o mesmo
  clique gerava o ValueError). Foto final
  `computador-retro-memoria-polimento.png`, antes/depois
  `memoria-antes-*`/`memoria-depois-*`
  (+`memoria-antes-depois.png`), crops `zoom-memoria-*`,
  script `teste-memoria-polimento.py`, patch
  `patch-memoria-polimento.diff` e backup
  `ajustes.py.bak-antes-memoria-polimento-1806` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Código de Bloqueio com
  campo arredondado que recebe o teclado** (17:47, só
  visual, nenhum comportamento mudou). Defeitos reais da
  foto antes (17:43): o título da seção repetia o da
  página, o campo era um retângulo cinza quadrado sem
  rótulo nem anel de foco — e clicar nele e digitar não
  entrava nada sem gerenciador de janelas —, estado/erro
  eram texto solto e o Face ID vinha entre parênteses na
  parede de texto. Agora: seção "Código deste
  computador", campo "Novo código" na mesma moldura
  arredondada de Usuários (foco forçado no clique, anel
  azul, Enter define), estado/erro/sucesso em pílula de
  uma linha com altura reservada alinhada ao campo,
  botão alinhado ao campo e cartão "Biometria" com
  "Face ID — Do iPad, não entra no UTM", sem botão
  falso. Testado clicando/digitando de verdade em Xvfb
  1920×1200, relógio real de Brasília, casa isolada:
  código curto com letra (letra não entra, erro vermelho
  sem salvar), código válido salvo com hash PBKDF2
  (nunca o puro, campo limpo), rolagem sem vão, zoom
  ampliou e voltou ao tamanho/posição exatos, Esc ok —
  FALHAS: nenhuma, log de erros vazio. Foto final
  `computador-retro-codigo-polimento.png`, antes/depois
  `codigo-antes-*`/`codigo-depois-*`
  (+`codigo-antes-depois.png`), crops `zoom-codigo-*`,
  script `teste-codigo-polimento.py`, patch
  `patch-codigo-polimento.diff` e backup
  `ajustes.py.bak-antes-codigo-polimento-1744` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Privacidade e Segurança
  em dois cartões, sem título repetido** (17:25, só
  visual, nenhum comportamento mudou). Defeitos reais da
  foto antes (17:22): o título da seção repetia o título
  da página, uma parede de texto misturava dois assuntos
  (o que sai daqui e câmera/microfone/localização do
  iPad) e a página tinha só duas linhas. Agora: cartão
  "O que sai deste computador" (nada é enviado; a única
  pesquisa é a de atualização no GitHub; configurações
  ficam aqui) e cartão "Câmera, microfone e localização"
  com uma linha por item, "Do iPad, não entra no UTM",
  sem permissão falsa; subtítulo da página virou "O que
  sai daqui e o que é do iPad" pra não repetir o título
  do primeiro cartão. Mesmos fatos, nenhum controle
  novo. Testado clicando de verdade em Xvfb 1920×1200,
  relógio real de Brasília, casa isolada: hover e clique
  nas linhas sem mudar a config, rolagem sem vão e
  volta, zoom ampliou e voltou ao tamanho/posição
  exatos, Esc ok — FALHAS: nenhuma, log de erros vazio.
  Foto final `computador-retro-privacidade-polimento.png`,
  antes/depois `privacidade-antes-*`/`privacidade-depois-*`
  (+`privacidade-antes-depois.png`), crops
  `zoom-privacidade-*`, script
  `teste-privacidade-polimento.py`, patch
  `patch-privacidade-polimento.diff` e backup
  `ajustes.py.bak-antes-privacidade-polimento-1723` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Ajustes > Modo Game sem a parte do FIFA** (17:10, a
  pedido do Gustavo: "Tira essa parte do fifa"). Saiu o
  cartão inteiro do FIFA da página, o subtítulo virou
  "Jogos e emuladores", a busca da página não usa mais
  "fifa" e a seção do FIFA na Ajuda virou "Memória
  virtual" genérica. Testado clicando nos três modos,
  zoom e Esc, foto HQ 1920×1200 relógio real 17:10 em
  `computador-retro-game-sem-fifa.png`. Só local.
- **Polimento visual: Ajustes > Modo Game com o que cada
  modo faz e FIFA sem "VRAM" errado** (17:05, só visual,
  nenhum comportamento mudou). Defeitos reais da foto
  antes (17:02): o título dizia "FIFA com 2 GB de RAM e
  4 GB de VRAM" — errado, é memória virtual; a página
  não dizia o que cada modo faz (o texto só existia na
  página Desempenho); o texto do FIFA era uma parede
  densa começando com "Resposta:"; e o título da seção
  repetia o título da página. Agora: seção "Modo de
  uso", uma linha por modo com os mesmos fatos da página
  Desempenho (Desempenho/Visual/Modo Game + scaling só
  com RAM sobrando) e o FIFA em uma linha por geração
  (14 / 15 e 16 / 17 a 20 e EA FC 24/25), título
  corrigido pra memória virtual e "Nenhum jogo vem
  incluído" como rodapé. O segmentado continua salvando
  o modo e chamando o mesmo aplicar. Testado clicando de
  verdade em Xvfb 1920×1200, relógio real de Brasília,
  casa isolada: hover e clique nos três segmentos
  conferindo o config.json (desempenho→visual→game→
  desempenho), rolagem sem vão e volta, zoom ampliou e
  voltou ao tamanho/posição exatos, Esc ok — FALHAS:
  nenhuma, log de erros vazio. Foto final
  `computador-retro-game-polimento.png`, antes/depois
  `game-antes-*`/`game-depois-*` (+`game-antes-depois.png`),
  crops `zoom-game-*`, script `teste-game-polimento.py`,
  patch `patch-game-polimento.diff` e backup
  `ajustes.py.bak-antes-game-polimento-1704` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Exportar Configurações sem
  vão vazio, botões lado a lado e tamanho em MB** (16:45,
  só visual, nenhum comportamento mudou). Defeitos reais da
  foto antes (16:42): o estado era um Label cru do Tk vazio
  com quebra fixa em 590px — deixava um vão enorme entre o
  texto e os botões e, depois de exportar, virava uma
  coluna estreita com sobra à direita (pior no zoom);
  Exportar/Importar ficavam empilhados, os dois azuis
  primários, com larguras diferentes; o sucesso mostrava o
  tamanho em bytes; e a lista "O que vai dentro do arquivo"
  não mostrava foco.json, atalhos-usuario.json e
  launcher.json, que o arquivo leva de verdade. Agora:
  botões lado a lado (Exportar azul, Importar cinza),
  estado desenhado em 4x com ponto verde/vermelho e
  divisória, escondido até a primeira ação e quebrando na
  largura toda do cartão, tamanho em MB/GB (0,20 MB no
  teste) e a lista completa. Testado clicando de verdade
  em Xvfb 1920×1200, relógio real de Brasília, casa
  isolada: exportou o zip pra Downloads da casa teste,
  importou o mesmo arquivo de volta, rolagem sem vão, zoom
  ampliou com o estado em 1 linha e voltou ao
  tamanho/posição exatos, Esc ok — FALHAS: nenhuma, log de
  erros vazio. Foto final
  `computador-retro-exportar-polimento.png`, antes/depois
  `exportar-antes-*`/`exportar-depois-*`, crops
  `zoom-exportar-*`, script `teste-exportar-polimento.py`,
  patch `patch-exportar-polimento.diff` e backup
  `ajustes.py.bak-antes-exportar-polimento-1643` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, veredito do Gustavo
  pendente. Só local, nada GitHub/Drive.
- **Polimento visual: Ajustes > Atualizações com estado
  desenhado e verificação sem congelar a janela** (16:36,
  só visual, nenhum comportamento mudou). Defeitos reais da
  foto antes (16:33): o estado da verificação era um Label
  cru do Tk com quebra fixa em 590px — no zoom virava uma
  coluna estreita com um vão enorme à direita — flutuando
  colado na descrição do interruptor, sem divisória; e
  "Verificar agora" rodava a pesquisa síncrona, congelando
  os Ajustes inteiros (até 90s) com o botão ainda azul e
  clicável na aparência (no antes, clicar no interruptor
  durante a verificação de 2s do stub não valeu na hora).
  Agora: divisória antes do estado, ponto de estado
  desenhado em 4x com halo (verde ok, laranja pesquisando,
  vermelho erro) e texto quebrando na largura toda do
  cartão, alinhado com os rótulos; a pesquisa roda fora da
  janela, o botão apaga pra cinza "Verificando…" e os
  pontinhos do estado andam, com a janela respondendo —
  mesmo script, mesmo resultado, mesmo timeout. Testado
  clicando de verdade em Xvfb 1920×1200, relógio real de
  Brasília, casa isolada, status falso longo e
  atualizar-sistema.sh em stub declarado (nenhuma rede,
  nada baixado): interruptor desliga/religa na config,
  durante a verificação o interruptor respondeu na hora e
  voltou ligado, resultado longo coube em 2 linhas (1 no
  zoom), zoom ampliou e voltou ao tamanho/posição exatos,
  Esc ok — FALHAS: nenhuma, log de erros vazio. Foto final
  `computador-retro-atualizacoes-polimento.png`, antes/
  depois `atualizacoes-antes-*`/`atualizacoes-depois-*`,
  crops `zoom-atualizacoes-*`, script
  `teste-atualizacoes-polimento.py`, patch
  `patch-atualizacoes-polimento.diff` e backup
  `ajustes.py.bak-antes-atualizacoes-polimento-1635` em
  `hidden_files/` do goal. Limites: Xvfb sem compositor,
  Core 2 Duo/UTM SE não testados, GitHub real não
  exercitado (stub), veredito do Gustavo pendente. Só
  local, nada GitHub/Drive.
- **Polimento visual: Ajustes > AirDrop e iPhone sem vão
  branco, interruptores alinhados e botões lado a lado**
  (16:25, só visual, nenhum comportamento mudou). A janela
  da Ponte já tinha sido polida às 15:16; a página dos
  Ajustes não. Defeitos reais da foto antes (15:45): os
  interruptores ficavam no meio das descrições de três
  linhas, não na linha do título; rolar um clique expunha
  um vão branco enorme na metade de baixo (canvas abaixo
  da dobra não pintavam na largura final); depois de
  desligar/religar a Ponte a página recarregada nascia
  estreita/cortada e em branco por segundos; no zoom o
  conteúdo também nascia em branco na largura nova; o
  campo "Nome deste aparelho" era um retângulo cinza
  quadrado com o texto colado na borda e rótulo em negrito
  destoando, e apertar End nele (sem foco forçado) pulava
  os Ajustes pra Exportar Configurações; Aceitar/Recusar
  do pedido, Abrir/Esquecer da Ponte e Instalar/Testar
  placa ficavam empilhados com larguras diferentes, todos
  azuis primários, inclusive os destrutivos/secundários.
  Agora: a página repinta os canvas visíveis ao abrir, ao
  rolar e quando a largura muda (debounce de 70 ms,
  pulando quem já cobre a largura, pra não redesenhar
  tudo em 4x no Core 2 Duo); Home/End dentro de campo de
  texto não troca mais de seção; interruptor alinhado ao
  título; nome do aparelho na mesma moldura arredondada
  de Usuários, com respiro, anel azul de foco, foco
  forçado ao clicar e divisória antes; botões em pares
  lado a lado quando cabem (senão empilham), primário
  azul e secundário/destrutivo cinza, com divisória antes
  do pedido pendente. Textos, comandos e pareamento
  iguais. Testado clicando de verdade em Xvfb 1920×1200,
  relógio real de Brasília, casa isolada e Ponte/AirDrop/
  terminal em stubs declarados (nenhum servidor, nada
  instalado, nenhuma rede): controle ligou, Ponte
  desligou/religou, rolar um clique pintou a metade de
  baixo (21098 pixels escuros, sem vão), Abrir Ponte,
  Esquecer aparelhos, AirDrop ligou, nome digitado e
  salvo, confirmar desligou/religou, pedido aceito,
  Instalar/Testar/LocalSend chamariam os stubs, zoom
  ampliou pintado e voltou ao tamanho/posição exatos,
  Esc não quebrou — FALHAS: nenhuma, log de erros vazio.
  No antes com o mesmo roteiro, religar a Ponte falhou e
  a página ficou em branco. Foto final
  `computador-retro-airdrop-ajustes-polimento.png`, antes/
  depois `airdrop-antes-*`/`airdrop-depois-*`, crops
  `zoom-airdrop-depois-*`, script
  `teste-airdrop-ajustes-polimento.py`, patch
  `patch-airdrop-ajustes-polimento.py` e backup
  `ajustes.py.bak-antes-airdrop-ajustes-polimento-1548`
  em `hidden_files/` do goal. Limites: Xvfb sem
  compositor, Core 2 Duo/UTM SE não testados, iPhone/
  Wi-Fi/Owly/LocalSend reais não exercitados (stubs),
  veredito do Gustavo pendente. Só local, nada
  GitHub/Drive.
- **Polimento visual: Ajustes > Usuários com campos
  arredondados, aviso em pílula e avatar suave**
  (2026-12-25 15:40, ordem dele 02:27: só polimento visual):
  a página tinha um vão vazio de 38px sob a introdução e,
  quando o aviso aparecia, a segunda linha ficava cortada
  (quebra fixa em 640px), o campo de senha pra trocar era um
  retângulo cinza sem borda, os campos eram quadrados com o
  texto colado na borda, avatar e bolinhas de cor eram canvas
  1x serrilhados, a divisória atravessava embaixo do avatar,
  os botões ficavam desalinhados do campo e a página
  recarregada (criar/apagar/renomear/cor) nascia estreita e
  cortada, só assentando depois de clicar ou rolar (foto
  antes 15:27) — agora aviso em pílula de uma linha na
  largura do cartão (vermelha/verde, fonte encolhe um fio se
  o nome for longo, altura reservada menor e aparecer não
  empurra os botões), campos arredondados desenhados em 4x
  com respiro e anel azul de foco (o de trocar com os
  pontinhos no centro), avatar em 4x com gradiente delicado
  e pessoa desenhada sem inicial (foto recortada em círculo
  com fio de contorno), nome/detalhe em 4x com reticências
  (nome longo não empurra os botões; "Usuário atual" em
  verde discreto), divisória recuada até o nome, bolinhas
  em 4x com anel com respiro e hover, botões alinhados com
  o começo do campo, coluna do rótulo mais enxuta e
  assentamento de largura ao abrir/recarregar. Só visual:
  textos, comandos e senhas iguais. Testado clicando de
  verdade (Xvfb 1920x1200, relógio real 15:27 antes /
  15:38 depois, casa isolada com usuários falsos declarados):
  senha errada avisa e não troca, Apagar pede confirmação
  sem apagar no 1º clique, criar com senhas diferentes não
  cria e corrigindo cria, apagar o criado nos 2 cliques,
  renomear, trocar a cor do avatar pra roxo, salvar nova
  senha (hash conferido), zoom 1240x864→1864x1068 e volta
  ao tamanho (a posição da volta varia, comportamento
  antigo da janela; no zoom a coluna mantém a largura,
  como já era nos Ajustes), Esc não quebra, crops
  conferidos (a primeira foto depois mostrou o Apagar da
  linha com senha cortado na direita — canvas do nome
  enxutado e retestado), log de erros vazio, FALHAS
  nenhuma. Foto HQ 1920x1200 em
  hidden_files/computador-retro-usuarios-polimento.png
  (+usuarios-antes-*.png, usuarios-depois-*.png,
  usuarios-antes-depois-composicao.png,
  zoom-usuarios-*.png, teste-usuarios-polimento.py,
  patch-usuarios-polimento.py,
  ajustes.py.bak-antes-usuarios-polimento-1521). Limite:
  Xvfb sem compositor, Core 2 Duo/UTM SE não testados.
  Só local, nada GitHub/Drive. Próxima rodada: só
  polimento visual sem repetir (…Ponte 15:16, Usuários
  15:40 já foram).
- **Polimento visual: janela da Ponte iPhone com botões que
  cabem, campo de link em pílula e rodapé dentro da janela**
  (2026-12-25 15:16, ordem dele 02:27: só polimento visual): a
  janela era alta demais e o rodapé (status + aviso "não é
  AirDrop") ficava cortado fora dela, "Abrir recebidos" vazava
  do cartão e sumia, "Mandar link" era expulso pelo campo de
  link quadrado (canvas sem largura definida roubava o espaço),
  o campo não pegava o teclado sem gerenciador de janelas, a
  parede de texto dos 6 interruptores dos Ajustes ocupava 12
  linhas repetidas, rótulos vazios deixavam vãos, cursor X do
  X11 e Esc não fechava (foto antes 15:01) — agora ícone no
  fundinho branco ao lado do título, semáforo fixo no canto da
  janela, QR maior em tile arredondado com código agrupado
  3+3, pílula de estado medida no texto, passos 1-2-3 no
  cartão do QR, botões em fileiras que cabem, campo de link em
  pílula com anel azul de foco e Enter manda, estados dos
  Ajustes em 6 linhas com ponto verde/cinza, status com altura
  reservada (aparecer não empurra os cartões), rodapé
  reservado embaixo sempre visível, cursor seta e Esc fecha.
  Só visual: pareamento, comandos e textos iguais. Testado
  clicando de verdade (Xvfb 1920x1200, relógio real 15:01
  antes / 15:16 depois, casa isolada, portas de teste,
  xdg-open em stub): Abrir recebidos chamaria xdg-open,
  digitar e mandar link no servidor isolado, Novo código,
  interruptor desliga/religa a ponte, zoom 920x1076→1864x1068
  e volta exata, Esc fecha sem fantasma, crops conferidos
  (a primeira foto depois mostrou botão cortado e rodapé fora
  — corrigido e retestado; centralizar a coluna no zoom
  gerava fantasma de pintura sem compositor, revertido),
  log de erros vazio, FALHAS nenhuma. Foto HQ 1920x1200 em
  hidden_files/computador-retro-ponte-polimento.png
  (+ponte-antes-*.png, ponte-depois-*.png,
  teste-ponte-polimento.py, patch-ponte-polimento.py,
  ponte_iphone.py.bak-antes-ponte-polimento-1501). Limite:
  Xvfb sem compositor, Core 2 Duo/UTM SE e iPhone real não
  testados. Só local, nada GitHub/Drive. Próxima rodada: só
  polimento visual, sem repetir (…Android/iPhone 14:53,
  Ponte iPhone 15:16).

- **Polimento visual: Android (.apk) e iPhone (.ipa) com
  fundinho branco, botões que cabem na janela e Esc fecha**
  (2026-12-25 14:53, ordem dele 02:27: só polimento visual): o
  ícone ".apk"/".ipa" ia em texto sobre bloco colorido sem o
  fundinho branco de 2026-12-24, a pílula de estado tinha
  largura estimada por len(texto) com sobra vazia, as linhas de
  informação eram um retângulo cinza de cantos retos, nome de
  arquivo longo atropelava o rótulo e vazava da caixa, os
  botões passavam da largura da janela (com Waydroid o terceiro
  cortado na borda mostrando só "In"; sem Waydroid o segundo
  cortado em "sem Go"; no iPhone com arquivo as linhas e os
  botões ficavam abaixo da janela, inalcançáveis), sobrava vão
  cinza embaixo do cartão, sem fio divisor sob o título e Esc
  não fechava (foto antes 14:45) — agora cartão de vidro
  preenchendo a janela (760x740) com conteúdo centrado em
  coluna de leitura de 660 (no zoom fica centrado, sem vão),
  ícone no fundinho branco estilo iPad com o bloco colorido
  recuado (no .ipa, o ícone real do app arredondado dentro do
  tile, sem o quadrado solto de cantos retos), pílula de estado
  medida no texto com fio de borda, linhas numa caixa
  arredondada estilo Ajustes com valor longo truncado com
  reticências medindo na fonte, nome/versão/bundle do .ipa
  truncados medidos, parágrafo com quebra acompanhando a
  coluna, botões em fileiras centradas que cabem (Play Services
  + Abrir Android, Instalar .apk centrada embaixo; sem Waydroid
  pilha de mesma largura), título com fio divisor, cursor seta
  e Esc fecha. Só visual: textos e ações iguais. Testado
  clicando de verdade (Xvfb 1920x1200, relógio real 14:45 antes
  / 14:53 depois, casa isolada, subprocess.Popen em stub e
  Waydroid falso no PATH pra nada instalar/abrir de verdade,
  .ipa falso isolado declarado com nome/versão/ícone
  inventados): hover Play Services e semáforo, cliques provando
  os mesmos comandos (instalar-android.sh --play-services,
  waydroid show-full-ui, abrir-apk com o arquivo, abrir-webapp
  altstore/sidestore, instalar-android.sh sem Google), zoom
  760x740→1864x1068 e volta exata, Esc fecha nas quatro telas
  (apk com/sem Waydroid, ipa com/sem arquivo) sem fantasma,
  crops conferidos, log de erros vazio, FALHAS nenhuma. Foto HQ
  1920x1200 em hidden_files/computador-retro-android-
  polimento.png (+android-antes-*.png, android-depois-*.png,
  zoom-android-*.png, teste-android-polimento.py,
  android-stub.py, android.py.bak-antes-android-polimento-
  1442). Limite: Xvfb sem compositor, Core 2 Duo/UTM SE real
  não testado, instalação/abertura reais não disparadas (stub).
  Só local, nada GitHub/Drive. Próxima rodada: só polimento
  visual, sem repetir (…Skydive 14:07, Tela de Instalação
  14:26, Android/iPhone 14:53).

- **Polimento visual: tela de instalação centrada, cartão de
  vidro escuro e erro que não vaza mais do cartão**
  (2026-12-25 14:26, ordem dele 02:27: só polimento visual): a
  janela abria colada no canto superior esquerdo, cursor X do
  X11, cartão chapado de polígono, barra chapada, erro longo
  vazando dos dois lados da tela, "Pronto!" com subtítulo
  "Instalando" em cima e a aurora inteira redesenhada a cada
  500 ms (foto antes 14:23) — agora janela centrada, cartão de
  vidro escuro desenhado em PIL (aurora desfocada atrás, degradê,
  fio de luz no topo, hairline, sombra macia, raio 28 da escala
  do sistema), ícone de instalação desenhado no fundinho branco
  estilo iPad, barra em pílula PIL 3x com degradê (azul
  instalando, verde pronto, laranja no erro), etapa/erro/detalhe
  com quebra de linha dentro do cartão, subtítulo coerente com o
  estado ("Instalação concluída" / "Algo parou a instalação"),
  rodapé de tempo decorrido + relógio real em pílula discreta,
  cursor seta e redesenho só quando algo visível muda (mais leve
  pro Core 2 Duo/UTM SE, sem piscar). Só visual: lê o mesmo
  arquivo de estado, mesmos textos, porcentagem e tempos reais,
  nenhuma estimativa inventada. Testado clicando de verdade
  (Xvfb 1920x1200, relógio real 14:23 antes / 14:26 depois, casa
  isolada, arquivo de estado falso isolado, nada instalou de
  verdade): hover e clique no cartão (não fecha nem quebra),
  avanço 38%→68% relendo o estado sozinha, erro longo quebrado
  em 2 linhas dentro do cartão com barra laranja, pronto 100%
  verde sem fechar sozinha; crops conferidos (a primeira foto
  depois mostrou o aviso quebrando e encostando na pílula do
  rodapé — corrigido e retestado), log de erros vazio. Foto HQ
  1920x1200 em
  hidden_files/computador-retro-tela-instalacao-polimento.png
  (+tela-instalacao-antes-*.png, tela-instalacao-depois-*.png,
  zoom-tela-instalacao-*.png, teste-tela-instalacao-polimento.py,
  tela_instalacao.py.bak-antes-tela-instalacao-polimento-1422).
  Limite: Xvfb sem compositor, Core 2 Duo/UTM SE real não
  testado, instalação real não disparada (estado falso). Só
  local, nada GitHub/Drive. Próxima rodada: só polimento visual,
  sem repetir (…ChatGPT 13:27, Configurar Muse 13:46, Skydive
  14:07, Tela de Instalação 14:26).

- **Polimento visual: Skydive em pílula de vidro escuro, com
  botão de fechar que faltava** (2026-12-25 14:07, ordem dele
  02:27: só polimento visual): a pílula tinha cantos pretos
  quadrados, cursor X do X11, miniatura da tela quadrada, caixa
  de passos quadrada, botões quadrados do Tk, campo branco sem
  dica nem anel de foco, texto inicial duplicado ("Ex.: tela.
  Ex.: abre a calculadora…") e nenhum jeito de fechar — nem Esc
  fechava (foto antes 14:01) — agora vidro escuro desenhado em
  PIL 3x com degradê, fio de luz e hairline, cantos recortados
  de verdade (XShape, raio 24 da escala do sistema), miniatura
  144x90 arredondada com fio de borda, passos recuados num
  cartão arredondado com thumb fino e roda do mouse, campo em
  pílula com dica "Pede alguma coisa…" (some na primeira tecla,
  nunca vaza pro pedido) e anel azul no foco, botões Voz/
  Executar/Parar/Confirmar em pílula de vidro com hover e
  apertado, botão Voz acende verde enquanto ouve, ponto de
  estado muda de cor (pronto/ouve/trabalha/para), fechar em
  círculo discreto com X desenhado que acende vermelho no hover
  e Esc fecha, acentos que faltavam ("Ouvindo você…", "próximo
  passo") e cursor seta/mãozinha/texto. Só visual: executar,
  confirmar antes de apagar, voz e Parar fazem o mesmo de antes.
  Testado clicando de verdade (Xvfb 1920x1200, relógio real
  14:01 antes / 14:07 depois, casa isolada, agente e voz em stub
  pra nada executar nem falar de verdade, miniatura real):
  hover Voz, voz ligada com botão verde, Parar, digitar o pedido
  da calculadora, Executar com passos até o 275, pedido de apagar
  parando no Confirmar verde, confirmar, hover no fechar e
  fechar pelo botão; crops conferidos (a primeira foto depois
  mostrou a dica sumindo no foco — corrigido e retestado). Foto
  HQ 1920x1200 em hidden_files/computador-retro-skydive-
  polimento.png (+skydive-antes-*.png, skydive-depois-*.png,
  zoom-skydive-*.png, teste-skydive-polimento.py,
  skydive-stub.py, aplicar-skydive-polimento.py,
  skydive.py.bak-antes-skydive-polimento-1403). Limite: Xvfb sem
  compositor, Core 2 Duo/UTM SE real não testado, agente/voz
  reais não disparados (stub). Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir (…ChatGPT
  13:27, Configurar Muse 13:46, Skydive 14:07).

- **Polimento visual: Configurar Muse com janela arredondada,
  semáforo e cartões de vidro por provedor**
  (2026-12-25 13:46, ordem dele 02:27: só polimento visual):
  era uma janela quadrada 760x760 colada no topo, sem semáforo
  nem Esc, com a laje cinza da janela pai escondida atrás,
  cartões brancos quadrados, etiqueta "nuvem gratuita" quadrada,
  campo de chave quadrado, barra de rolagem clássica, Subir/
  Descer invertidos, botões do rodapé desalinhados à esquerda e
  cursor X do X11 (foto antes 13:41) — agora usa a janela
  flutuante arredondada do sistema (780x880) com semáforo
  fechar/minimizar/zoom, título com fio divisor, cartão de vidro
  arredondado por provedor, etiqueta e campo de chave em pílula
  (anel azul no foco, foco de teclado forçado no clique como nos
  outros apps), thumb de rolagem fino desenhado com arrasto,
  Subir à esquerda do Descer com o botão sem efeito nas pontas
  apagado, rodapé centrado com espaço reservado pro status e Esc
  fecha. Só visual, nenhuma função nova: textos iguais, mover na
  fila, "Pegar chave grátis", salvar a fila e instalar o modelo
  local fazem o mesmo de antes. Testado clicando de verdade
  (Xvfb 1920x1200, relógio real 13:41 antes / 13:46 depois, casa
  isolada, sh em stub pra não abrir navegador/terminal): hover
  no Descer, Groq desceu pra 2º, chave fictícia digitada no novo
  1º com anel azul, "Pegar chave grátis" chamaria o abrir-webapp
  do Gemini, rolagem até o fim (Cerebras com Descer apagado) e
  volta, Salvar gravou muse.json com os 6 provedores na ordem
  nova e modo nuvem, hover no semáforo, Esc fechou; crops
  conferidos, log de erros vazio. Foto HQ 1920x1200 em
  hidden_files/computador-retro-configurar-muse-polimento.png
  (+configurar-muse-antes-*.png, configurar-muse-depois-*.png,
  zoom-configurar-muse-*.png, teste-configurar-muse-polimento.py,
  configurar-muse-stub.py, aplicar-configurar-muse-polimento.py,
  apps_v9.py.bak-antes-configurar-muse-polimento-1642). Limite:
  Xvfb sem compositor, Core 2 Duo/UTM SE real não testado,
  navegador/terminal reais não disparados (stub). Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual, sem repetir
  (…Lembretes 2ª passada 13:11, ChatGPT 13:27, Configurar Muse
  13:46).

- **Polimento visual: ChatGPT com cartão de vidro arredondado,
  ícone no fundinho branco e semáforo que faltava**
  (2026-12-25 13:27, ordem dele 02:27: só polimento visual; ele
  despausou o Retrô às 13:21): a janela era um cartão branco
  quadrado de cantos retos com o glifo solto sem o fundinho
  branco de 2026-12-24, botões de larguras diferentes (azul mais
  curto que o cinza), um vão cinza enorme embaixo do atalho,
  cursor X do X11 e nenhum semáforo pra fechar/minimizar/zoom —
  nem Esc fechava (foto antes 13:23) — mesmo padrão da Unity
  polida hoje: semáforo + título e subtítulo na mesma linha com
  fio divisor, cartão de vidro arredondado preenchendo a janela
  com o conteúdo centrado (no zoom a coluna fica em largura de
  leitura, sem vão embaixo), ícone ChatGPT no squircle branco
  com fio de borda e sombra macia, texto em cinza mais escuro e
  largura de leitura menor, botões em pílula de vidro com a
  mesma largura (hover clareia, mãozinha) e o atalho numa pílula
  discreta com largura medida no texto; Esc agora fecha e o
  cursor é seta. Só visual, nenhuma função nova: textos iguais,
  "Ativar Modo Skydive" continua abrindo o Skydive e "Abrir
  ChatGPT na web (sua conta)" continua abrindo
  https://chatgpt.com/ pela web(). Testado clicando de verdade
  (Xvfb 1920x1200, relógio real 13:23 antes / 13:26 depois, casa
  isolada, abrir_app/sh em stub pra não disparar o Skydive nem
  abrir navegador de verdade): hover nos dois botões e no
  semáforo (símbolos aparecem), clique no Skydive chamaria
  abrir_app("skydive"), clique na web chamaria o abrir-webapp
  com https://chatgpt.com/, Esc fechou; crops conferidos (a
  primeira foto depois mostrou o texto do botão cinza colado nas
  bordas — botões alargados e retestado), log de erros vazio.
  Foto HQ 1920x1200 em
  hidden_files/computador-retro-chatgpt-polimento.png
  (+chatgpt-antes-*.png, chatgpt-depois-*.png, zoom-chatgpt-*.png,
  teste-chatgpt-polimento.py, chatgpt-stub.py,
  aplicar-chatgpt-polimento.py,
  apps_v9.py.bak-antes-chatgpt-polimento-1324). Limite: Xvfb sem
  compositor, Core 2 Duo/UTM SE real não testado, Skydive e
  navegador reais não disparados (stub). Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual, sem repetir
  (…Configuração Inicial 12:48, Lembretes 2ª passada 13:11,
  ChatGPT 13:27).

- **Polimento visual: Lembretes, segunda passada — lateral rolável com
  nomes truncados, pílulas de lista inteiras nos Detalhes e anel
  vermelho no campo que errou**
  (2026-12-25 13:11, ordem dele 02:27: só polimento visual; segunda
  passada nos estados que a rodada das 05:58 não cobriu — listas
  personalizadas longas/muitas, Concluídos, busca vazia e erros das
  folhas): com 6 listas criadas a lateral vazava da janela — "Estudos
  de programac" cortado no meio, as últimas listas e o "Adicionar
  Lista" inalcançáveis sem rolagem, nome longo cortando seco na borda
  e comendo o contador (foto antes 13:02) — lateral agora rola com
  thumb discreto, "Adicionar Lista" fixo embaixo, nome truncado com
  reticências medindo na fonte e contador sempre visível, posição da
  rolagem mantida ao remontar e lista nova nasce rolando até ela
  aparecer. Na linha do lembrete o nome longo da lista comia o título
  ("Entregar a encom...") — truncado em 132px com reticências, título
  ganhou espaço. Nos Detalhes as pílulas de lista tinham teto fixo de
  2 fileiras: da terceira em diante as listas sumiam e ficavam
  inalcançáveis — fileiras calculadas de verdade (6 fileiras com 9
  listas na foto), nome inteiro na pílula (trunca só se não caber),
  hover que clareia e folha sempre inteira na tela. Erro das folhas
  (data inválida, título vazio, nome de lista repetido/vazio) agora
  marca o campo com anel vermelho e fundo rosado e foca nele; o anel
  some ao voltar a digitar (não no soltar do Enter que disparou o
  erro). Concluídos com "Limpar concluídos" e busca sem resultado já
  estavam bons, sem mexer. Só visual, nenhuma função nova. Testado
  clicando de verdade (Xvfb 1920x1200, relógio real 13:02 antes /
  13:08 depois, casa isolada com 6 listas criadas): hover na lista
  longa, Concluídos + hover no Limpar, busca "xyzzy" vazia e Esc,
  lista longa selecionada, marcar/desmarcar pelo círculo salvando,
  Detalhes com 9 listas, hover em pílula, data inválida com anel
  vermelho, Esc, menu do botão direito com submenu Mover para Lista
  inteiro, Nova Lista com nome repetido e anel vermelho, lateral
  rolada até o fim, lista vazia aberta e lembrete adicionado nela,
  fechar pelo semáforo; regressão do teste das 05:58 também passou,
  crops conferidos, log de erros vazio. Foto HQ 1920x1200 em
  hidden_files/computador-retro-lembretes-polimento.png
  (+lembretes2-antes-*.png, lembretes2-depois-*.png, zoom-
  lembretes2-*.png, teste-lembretes-polimento2.py, aplicar-lembretes-
  polimento2.py, aplicar-lembretes-polimento2b.py, aplicar-lembretes-
  polimento2c.py, lembretes.py.bak-antes-lembretes-polimento-1301).
  Limite: Xvfb sem compositor, Core 2 Duo/UTM SE real não testado. Só
  local, nada GitHub/Drive. Próxima rodada: só polimento visual, sem
  repetir (…Launcher 12:29, Configuração Inicial 12:48, Lembretes 2ª
  passada 13:11).

- **Polimento visual: Configuração Inicial com papel de parede
  em grade dentro do cartão, hover em tudo e erro sem atropelar
  o progresso** (2026-12-25 12:48, ordem dele 02:27: só
  polimento visual): a etapa Papel de parede punha as 8
  miniaturas numa fila só de 1750px num cartão de 980px —
  Aurora, Maré azul, Meia-noite e Amanhecer rosa ficavam fora
  do cartão, com o nome ilegível sobre o fundo (foto antes
  12:42); o resumo do Pronto e o erro da Conta caíam por cima
  dos pontinhos de progresso, não havia hover em nada, o
  cursor era um X, os ícones em círculo eram serrilhados, o
  avatar tinha uma faixa azul cortada embaixo, o campo não
  mostrava foco e Boas-vindas/Idioma/Wi-Fi tinham um vazio
  enorme embaixo — papel em grade 4x2 dentro do cartão com
  nome legível, selecionado em azul com visto de anel branco,
  hover com sombra macia e miniaturas em cache (redesenho de
  hover não reabre as imagens; leve pro Core 2 Duo/UTM SE).
  Cartão em degradê com fio de luz e sombra em cache, barra
  superior em degradê com data e hora reais, Ilha com contorno
  discreto, botões em pílula de vidro com degradê, hover/
  apertado, mãozinha e chevron desenhado no Continuar/Voltar,
  linhas de opção com hover, chevron e título truncado com
  reticências medindo na fonte (SSID longo não vaza), fechar
  fica vermelho no hover. Ícones em círculo com degradê
  desenhado em 3x e sombra, avatar pessoa recortada no
  círculo, campo com anel azul no foco (rótulo acende junto,
  foco volta pro campo certo depois de cada redesenho) e
  anel vermelho nas senhas quando erra, erro em pílula rosada
  acima do progresso sem cobrir a dica, progresso com trilho,
  estado do Wi-Fi centrado na pílula, novidades da atualização
  num cartão com divisores, aviso de simulação em pílula,
  prévia da Ilha composta e recortada nos cantos com Dock de
  fundinho branco, resumo do Pronto com divisores sem tocar
  no progresso. Bug no caminho: neste PIL desenhar com alpha
  substitui o pixel em vez de misturar — sombra/pílulas
  viraram cores já misturadas com o fundo (a primeira foto
  depois saiu com crescente preto e pílula vermelha sólida
  escondendo o texto; corrigido e retestado). Só visual,
  nenhuma função nova: etapas, salvamentos, verificação de
  atualização e concluir continuam os mesmos. Testado
  clicando de verdade (Xvfb 1920x1200, relógio real 12:42
  antes / 12:48 depois, casa isolada, --reabrir
  --simular-update 10.12.0 declarado sem baixar nada, nmcli/
  xfconf-query em stub pra não tocar rede nem config real):
  hover, idioma English e volta, Voltar, Wi-Fi, Lembrar
  depois sem atualizar, conta digitada com erro de senhas
  diferentes e correção, aparência escuro/claro, Ilha
  sem/com, papel trocou e voltou pra Aurora, Pronto e
  Começar fechando com tudo salvo na casa isolada; crops
  conferidos, log de erros vazio. Foto HQ 1920x1200 em
  hidden_files/computador-retro-configuracao-polimento.png
  (+configuracao-antes-*.png, configuracao-depois-*.png,
  zoom-configuracao-*.png, teste-configuracao-polimento.py,
  aplicar-configuracao-polimento.py,
  configuracao_inicial.py.bak-antes-configuracao-polimento-1241).
  Limite: Xvfb sem compositor, Core 2 Duo/UTM SE real não
  testado, Wi-Fi com redes reais não exercitado (stub).
  Só local, nada GitHub/Drive. Próxima rodada: só polimento
  visual, sem repetir (…Foco 12:02, Notificação 12:08,
  Launcher 12:29, Configuração Inicial 12:48).

- **Polimento visual: Launcher (ícones personalizados) com busca em
  pílula de vidro, cartões que não cortam o nome e formulário
  centrado** (2026-12-25 12:29, ordem dele 02:27: só polimento
  visual): a busca era um retângulo quadrado e clicar/digitar
  não entrava sem WM (o Esc fechava a janela, foto antes
  12:22), nome longo vazava pra fora do cartão e cortava na
  borda, os botões de mover e o "＋" viravam quadradinho (glifo
  que a fonte não tem), sem hover e sem menu de botão direito
  — busca em pílula de vidro escuro desenhada em PIL 3x com
  lupa, anel azul no foco e X pra limpar, foco forçado na
  janela e depois no campo. Cartões de vidro com degradê, fio
  de luz, hover que clareia (redesenha só o cartão sob o
  mouse; redesenhar a grade apagava os cartões em loop
  Enter/Leave), selecionado com anel azul, fundinho branco
  com a imagem recuada e recortada no squircle ou a cor com
  play desenhado, nome em até 2 linhas medido na fonte com
  reticências. Setinhas de mover desenhadas, "+ Adicionar" com
  o sinal que a fonte tem, menu de botão direito de vidro
  (Abrir/Editar/Mover/Pôr na Dock/Remover; Esc fecha o menu,
  não o Launcher). Formulário centrado sobre a janela com
  cantos recortados, prévia do ícone ao vivo, campos em
  pílula com anel azul/vermelho de erro, cores em bolinhas
  com anel e visto (antes radiobutton cinza), Cancelar e
  Salvar sem cortar embaixo nem o "Escolher…" na direita.
  Só visual, nenhuma função nova. Testado clicando de verdade
  (Xvfb 1920x1200, relógio real 12:22 antes / 12:29 depois):
  hover, busca "art" filtrando 2, Esc limpando sem fechar,
  menu de botão direito, formulário preenchido e atalho novo
  salvo, setas andando a seleção, crops conferidos. Foto HQ
  1920x1200 em hidden_files/computador-retro-launcher-
  polimento.png (+launcher-antes-*.png, launcher-depois-*.png,
  zoom-launcher-*.png, teste-launcher-polimento.py,
  trecho-launcher-polimento.py,
  launcher.py.bak-antes-launcher-polimento-1222). Limite:
  Xvfb sem compositor, Core 2 Duo/UTM SE real não testado.
  Só local, nada GitHub/Drive. Próxima rodada: só polimento
  visual, sem repetir (…Áreas 11:45, Foco 12:02, Notificação
  12:08, Launcher 12:29).

- **Polimento visual: banner de notificação em vidro claro,
  ícone do app no fundinho branco e banners empilhados**
  (2026-12-25 12:08, ordem dele 02:27: só polimento visual):
  o banner era um círculo azul vazio (o ícone nunca vinha),
  título por cima do "agora" e cortado na borda, mensagem
  cortada seca em 52 letras, raio desenhado 36 com recorte
  em pílula e cantos quadrados brancos, sombra pontilhada
  do alpha sem compositor, dois banners um em cima do outro
  escondendo o primeiro e o banner sumindo embaixo do mouse
  (foto antes 12:06) — cartão de vidro claro raio 22 (o
  mesmo do diálogo) desenhado em imagem 3x com degradê, fio
  de luz e hairline, fundinho branco com o desenho certo do
  app (Lembretes, Calendário com o dia real, Relógio com a
  hora real, Atalhos, Terminal, Muse, Atualizações, Foco,
  Notas, Arquivos, Spotify e sininho pro resto, sem emoji
  nem inicial), título truncado com reticências medindo na
  fonte sem atropelar o "agora", mensagem quebrada em até
  2 linhas e altura conforme a mensagem. Banners agora
  empilham um abaixo do outro (registro entre processos;
  quando o de cima fecha, o de baixo sobe suave), X aparece
  no hover igual ao MacBook, o hover segura o banner pra ele
  não sumir embaixo do mouse, apertado escurece e ele entra
  e sai deslizando. Alpha só com compositor, redesenho só
  em hover/clique (leve pro Core 2 Duo/UTM SE). Só visual,
  nenhuma função nova: clique continua fechando, tempo de
  tela e Foco/seguradas continuam os mesmos. Testado
  clicando de verdade (Xvfb 1920x1200, relógio real 12:06
  antes / 12:08 depois): dois banners empilhados, hover com
  X, X fechando o primeiro e o segundo subindo, clique no
  corpo fechando, hover segurando além dos 3 s e sumindo
  sozinho depois, banner do Terminal; foco.py --teste
  passou, crops conferidos. Foto HQ 1920x1200 em
  hidden_files/computador-retro-notificacao-polimento.png
  (+notificacao-antes-*.png, notificacao-depois-*.png,
  zoom-notificacao-*.png, teste-notificacao-polimento.py,
  trecho-notificacao-polimento.py,
  macbook.py.bak-antes-notificacao-polimento-1206,
  foco.py.bak-antes-notificacao-polimento-1206). Limite:
  Xvfb sem compositor (sem desfoque atrás do vidro), Core 2
  Duo/UTM SE real não testado. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir (menus
  03:01, Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight
  04:25, Tela de Início 04:48, Biblioteca 05:14,
  Calculadora 05:43, Lembretes 05:58, Terminal 06:14, Notas
  06:27, Calendário 06:51, Relógio 07:15, Arquivos 07:40,
  Ajustes 08:02, Atalhos 08:31, Galeria 08:44, Clima 08:56,
  Traduzir 09:08, Telefone 09:27, Câmera 09:44, Unity
  10:04, AirDrop 10:25, Muft 10:45, Bloqueio 11:05, Áreas
  11:45, Foco 12:02, Notificação 12:08).

- **Polimento visual: painel rápido do Foco em vidro escuro da
  Central de Controle, ícones sem pontilhado e nome que não
  atropela o horário** (2026-12-25 12:02, ordem dele 02:27: só
  polimento visual): o painel era uma laje azul-marinho plana
  com raio desenhado 34 e recorte 28 desencontrados, lua/
  maleta/controle com recorte pontilhado quadriculado sobre o
  círculo colorido, sem hover, rodapé "Ajustes de Foco" solto
  como texto e nome longo por cima do horário e do
  interruptor, vazando da linha (foto antes 11:52) — vidro
  escuro estilo Central de Controle com gradiente, fio de luz
  no topo e raio 28 no desenho e no recorte, pílula de estado
  Silenciado/Desligado com sininho desenhado no cabeçalho e
  subtítulo com o modo ligado e desde quando. Linha do modo
  ligado na cor do modo (círculo branco com o glifo na cor,
  texto escuro se a cor for clara), horário em pílula com
  reloginho desenhado, interruptor 51x31 com sombra no
  botãozinho, hover/apertado e mãozinha, nome longo truncado
  com reticências medindo na fonte. Rodapé em pílulas: "3
  seguradas" com sininho à esquerda e "Ajustes de Foco" com
  chevron à direita. Ícones redesenhados limpos, sem stipple
  (crescente da lua de verdade, tampa/fecho da maleta, cruz e
  botões do controle recortados na cor do círculo) — vale
  também pros Ajustes, que usam o mesmo desenho. Bugs no
  caminho: o redesenho em imagem cheia por linha deixava o
  clique um passo atrasado (gradiente/sombra agora só no
  recorte) e apagar/recriar o item da imagem gerava Leave
  falso que comia o clique (item único trocado no lugar).
  Imagem 3x com cache, redesenho só em hover/clique/mudança
  (leve pro Core 2 Duo/UTM SE). Só visual, nenhuma função
  nova: tocar liga/desliga, segurar/resumo, horário, Esc,
  clique fora e rodapé pros Ajustes continuam os mesmos.
  Testado clicando de verdade (Xvfb 1920x1200, relógio real
  11:52 antes / 12:02 depois, casa copiada com Trabalho ativo,
  Sono e nome longo com horário ativo, 3 notificações
  seguradas): hover, ligar Pessoal, desligar com resumo e
  seguradas limpas, religar Trabalho pelo interruptor, Esc,
  clique fora, rodapé abrindo Ajustes > Foco com os ícones
  limpos; foco.py --teste passou, crops conferidos, log de
  erros vazio. Foto HQ 1920x1200 em
  hidden_files/computador-retro-foco-polimento.png
  (+foco-antes-*.png, foco-depois-*.png, zoom-foco-*.png,
  teste-foco-polimento.py, trecho-foco-polimento.py,
  foco.py.bak-antes-foco-polimento-1151). Limite: Xvfb sem
  compositor (sem desfoque atrás do vidro; com compositor o
  painel ganha alpha, sem ele fica opaco com gradiente),
  Core 2 Duo/UTM SE real não testado. Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual, sem
  repetir (menus 03:01, Ilha 03:32, janelas 04:07, Dock
  04:17, Spotlight 04:25, Tela de Início 04:48, Biblioteca
  05:14, Calculadora 05:43, Lembretes 05:58, Terminal 06:14,
  Notas 06:27, Calendário 06:51, Relógio 07:15, Arquivos
  07:40, Ajustes 08:02, Atalhos 08:31, Galeria 08:44, Clima
  08:56, Traduzir 09:08, Telefone 09:27, Câmera 09:44, Unity
  10:04, AirDrop 10:25, Muft 10:45, Bloqueio 11:05, Áreas
  11:45, Foco 12:02).

- **Polimento visual: lateral das Áreas de Trabalho (Ctrl+T) em
  vidro, cartões com foto do fundo e clique fora que fecha**
  (2026-12-25 11:45, ordem dele 02:27: só polimento visual): a
  lateral era uma laje branca fixa de 980px com cartões quadrados,
  miniatura larga cortada, nome longo cortando seco na borda e
  botões quadrados (foto antes 11:25) — painel de vidro claro
  raio 26 com sombra macia, altura conforme o número de áreas
  (uma área só vira painel compacto, sem vão vazio), contagem de
  áreas em pílula, cartões arredondados raio 20 com sombra, foto
  do papel de parede em proporção de tela com as janelinhas da
  área desenhadas por cima no lugar salvo (semáforo incluso),
  área atual com anel azul + pílula "Atual", hover/apertado e
  mãozinha, nome longo truncado com reticências medindo na fonte.
  Nova área virou pílula azul de largura cheia com + desenhado,
  campo de renomear em pílula com anel de foco azul, Renomear em
  pílula de vidro, Apagar em pílula rosada com lixeira desenhada
  e confirmação vermelha em duas linhas. Bugs no caminho: clique
  fora não fechava (a área de trabalho não pega foco — vigia de
  clique via XInput2, sem roubar o clique do app), roda do mouse
  não rolava a lista (agora rola, com barrinha fina arrastável),
  área nova nascia escondida embaixo da lista (rola até ela), o
  texto de confirmar apagar estourava dos dois lados do botão e
  o vigia de clique fora fechava a lateral ao apagar área (o
  painel encolhe e o clique parecia fora). Imagens em 2x com
  cache, redesenho só no hover/clique/rolagem (leve pro Core 2
  Duo/UTM SE). Só visual, nenhuma função nova: Ctrl+T alterna,
  clicar troca sem fechar app, criar/renomear/apagar e menu
  Janela/Ajustes continuam os mesmos. Testado clicando de
  verdade (Xvfb 1920x1200, relógio real 11:25 antes / 11:45
  depois, casa copiada com 3 áreas de teste e Calculadora
  aberta): hover, trocar pra Estudos e voltar (Calculadora some
  sem fechar e reaparece), área de nome longo, criar a 4ª (rola
  até ela), renomear digitando nome longo, apagar em dois
  cliques sem fechar app, Esc, clique fora, Ctrl+T alternando,
  6 áreas com roda do mouse e apagar até sobrar uma só; teste
  antigo teste-areas-trabalho.py também passou (coordenadas
  atualizadas pro layout novo), crops conferidos, log de erros
  vazio. Foto HQ 1920x1200 em
  hidden_files/computador-retro-areas-polimento.png
  (+areas-antes-*.png, areas-depois-*.png, zoom-areas-*.png,
  teste-areas-polimento.py, aplicar-areas-polimento.py,
  areas_trabalho.py.bak-antes-areas-polimento-1122). Limite:
  Xvfb sem compositor (sombra vira fio de contorno), Core 2
  Duo/UTM SE real não testado. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir (menus 03:01,
  Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight 04:25, Tela
  de Início 04:48, Biblioteca 05:14, Calculadora 05:43,
  Lembretes 05:58, Terminal 06:14, Notas 06:27, Calendário
  06:51, Relógio 07:15, Arquivos 07:40, Ajustes 08:02, Atalhos
  08:31, Galeria 08:44, Clima 08:56, Traduzir 09:08, Telefone
  09:27, Câmera 09:44, Unity 10:04, AirDrop 10:25, Muft 10:45,
  Bloqueio 11:05, Áreas 11:45).

- **Polimento visual: Tela de Bloqueio + Senha com pessoa
  desenhada, vidro e erro visível** (2026-12-25 11:05, ordem
  dele 02:27: só polimento visual): o avatar e o seletor de
  usuários mostravam a INICIAL do nome (foto antes 11:01) —
  pessoa desenhada (cabeça + ombros) em gradiente da cor do
  usuário, anel fino e sombra macia, igual aos Ajustes; o
  seletor ganhou cartão de vidro arredondado raio 24 com o
  escolhido em anel branco. O campo de senha era pílula plana
  sem foco visível e desalinhada do teclado — pílula de vidro
  256px alinhada ao teclado, interior na cor exata do campo
  (sem retângulo quadrado dentro), borda acende no foco e
  fica vermelha com tremidinha curta na senha errada (volta
  exata pro lugar). As teclas eram discos planos sem hover,
  com ⌫/✓ em glifo miúdo — discos de vidro em cache
  (normal/hover/apertado, mãozinha), ⌫ e ✓ desenhados em
  traço. No bloqueio, a sombra dura preta da data/relógio
  virou sombra macia de 1px e o aviso virou pílula de vidro
  medida no texto; widgets em cartão de vidro com divisores.
  Bugs no caminho: clicar ✓ com senha certa logava TclError
  (focus depois de destruir a janela) e o processo saía em
  segfault (-11) no shutdown do Tk — saída limpa (poll=0);
  o campo antigo agora morre ao trocar de tela (sem
  fantasma/acúmulo), fundo desfocado e vidro em cache e
  relógio só redesenha quando o minuto vira (leve pro Core 2
  Duo/UTM SE). Só visual, nenhuma função nova: autenticação,
  só números, Esc volta e trocar de usuário continuam os
  mesmos. Testado clicando/digitando de verdade (Xvfb
  1920x1200, relógio real 11:01 antes / 11:05 depois, casa
  copiada com 2 usuários de teste, senhas só nela): Enter
  abre a senha, hover na tecla, 1-2 pelo teclado numérico +
  34 pelo físico (letra não entrou, 4 bolinhas), apagar pelo
  botão e pelo BackSpace, Esc volta, clique reabre sem
  fantasma, seletor troca pro Teste, senha errada mostra o
  erro e limpa, senha certa pelo numérico + ✓ fecha sem
  fantasma; crops conferidos, log de erros vazio. Foto HQ
  1920x1200 em hidden_files/computador-retro-bloqueio-polimento.png
  (+bloqueio-antes-*.png, bloqueio-depois3-*.png,
  zoom-bloqueio-*.png, teste-bloqueio-polimento.py,
  aplicar-bloqueio-polimento.py,
  tela-bloqueio.py.bak-antes-bloqueio-1100). Limite: Xvfb sem
  compositor, Core 2 Duo/UTM SE real não testado; avatar com
  foto e widgets com dado real não apareceram na casa de
  teste. Só local, nada GitHub/Drive. Próxima rodada: só
  polimento visual, sem repetir (menus 03:01, Ilha 03:32,
  janelas 04:07, Dock 04:17, Spotlight 04:25, Tela de Início
  04:48, Biblioteca 05:14, Calculadora 05:43, Lembretes
  05:58, Terminal 06:14, Notas 06:27, Calendário 06:51,
  Relógio 07:15, Arquivos 07:40, Ajustes 08:02, Atalhos
  08:31, Galeria 08:44, Clima 08:56, Traduzir 09:08,
  Telefone 09:27, Câmera 09:44, Unity 10:04, AirDrop 10:25,
  Muft 10:45, Bloqueio 11:05).

- **Polimento visual: Muft Playground com semáforo, botões sem
  corte e celular redondinho** (2026-12-25 10:45, ordem dele
  02:27: só polimento visual): o Muft não tinha semáforo
  (janela sem moldura e sem fechar/minimizar/zoom) — ganhou o
  semáforo igual aos outros apps. Os botões do topo estouravam
  a largura e o último cortava ("Exportar pra Doc", foto antes
  10:40) — rótulos curtos (Verificar, Salvar) e fonte menor,
  tudo cabendo com respiro simétrico; tamanho mínimo honesto
  1320x760. Ícone no fundinho branco igual ao do iPad. Lateral,
  cartão da lição, missão e editor eram lajes quadradas —
  cartões arredondados raio 20 (missão raio 14), fio sob o topo,
  títulos da lateral alinhados e seleção em pílula visível
  (antes a seleção nunca aparecia: a lateral não redesenhava
  ao abrir lição/exemplo; e a pílula cortava reta na direita).
  O celular da prévia era um retângulo preto de cantos retos —
  moldura desenhada arredondada com tela branca dentro e ilha;
  o campo da prévia ganhou caixa arredondada. Editor: números
  de linha acompanham a rolagem (antes ficavam parados), linha
  atual destacada, seleção roxa, roda do mouse só rola a
  lateral com o mouse nela, textos da lição/status acompanham
  a largura real, cursor seta (era o X do X11). Só visual,
  nenhuma função nova: lições, executar, verificar, salvar e
  exportar continuam os mesmos. Testado clicando de verdade
  (Xvfb 1920x1200, relógio real 10:40 antes / 10:45 depois,
  casa copiada): abertura com seleção, hover, lição clicada,
  exemplo Minhas Notas com campo, digitar no editor, rolar,
  zoom pelo verde (1560x940 -> 1864x1068) e volta exata,
  fechar pelo vermelho sem fantasma; `--teste` das 7 lições e
  4 exemplos ok, crops conferidos, log de erros vazio. Foto HQ
  1920x1200 em hidden_files/computador-retro-muft-polimento.png.
  Limite: Xvfb sem compositor, Core 2 Duo/UTM SE real não
  testado. Só local, nada GitHub/Drive. Próxima rodada: só
  polimento visual, sem repetir (menus 03:01, Ilha 03:32,
  janelas 04:07, Dock 04:17, Spotlight 04:25, Tela de Início
  04:48, Biblioteca 05:14, Calculadora 05:43, Lembretes 05:58,
  Terminal 06:14, Notas 06:27, Calendário 06:51, Relógio
  07:15, Arquivos 07:40, Ajustes 08:02, Atalhos 08:31, Galeria
  08:44, Clima 08:56, Traduzir 09:08, Telefone 09:27, Câmera
  09:44, Unity 10:04, AirDrop 10:25, Muft 10:45).

- **Polimento visual: AirDrop com lista arredondada, radar no
  fundinho branco e religar sem quebrar** (2026-12-25 10:25,
  ordem dele 02:27: só polimento visual): a lista de aparelhos
  era um retângulo cinza de cantos retos com vão vazio (foto
  antes 10:21) — lista arredondada raio 16, linhas de 46px com
  divisores recuados, seleção em pílula azul, hover, setas do
  teclado e estado vazio centrado com o radar. O radar do topo
  ia solto, sem o fundinho branco de 2026-12-24 — squircle
  branco com fio de borda e sombra macia, glifo centrado. A
  pílula de estado tinha largura fixa de 310px com sobra no
  pausado — medida no texto nos dois estados; o arquivo
  escolhido virou pílula medida também. Fio sob o subtítulo,
  Enviar alinhado à direita, aviso com altura reservada e cor
  pelo tipo (verde ok, âmbar aviso, cinza neutro), janela
  860x740 com respiro simétrico e no zoom coluna centrada em
  largura de leitura preenchendo a janela (antes texto estreito
  e meio ecrã vazio embaixo); volta exata do zoom. Cursor seta
  nos fundos (era o X do X11), mãozinha só nos controles.
  Bugs no caminho: pausar e religar o recebimento quebrava
  (porta ocupada, interruptor ligado com pílula "Pausado") —
  religar funciona e, se a porta estiver ocupada, o
  interruptor volta e avisa; o anúncio no Wi-Fi continuava
  mesmo pausado — pausar para servidor e anúncio de verdade;
  o aviso não mostra mais caminho completo nem bytes. Só
  visual/verdade do estado, nenhuma função nova: enviar,
  receber e LocalSend continuam os mesmos. Testado clicando
  de verdade (Xvfb 1920x1200, relógio real 10:21 antes /
  10:25 depois, tudo só na casa copiada e sem rede externa —
  o servidor ligou só dentro do teste, nada anunciado no
  Wi-Fi e nenhum arquivo enviado; nunca clicou Escolher
  arquivo): abertura, hover nos botões, Enviar sem arquivo
  (só o aviso), pausar e religar pelo interruptor, zoom pelo
  verde (860x740 -> 1864x1068) e volta exata, fechar pelo
  vermelho sem fantasma; crops conferidos, log de erros vazio
  (só avisos do xkbcomp). Foto HQ 1920x1200 em
  hidden_files/computador-retro-airdrop-polimento.png
  (+airdrop-antes-*.png, airdrop-depois3-*.png,
  zoom-airdrop-depois-*.png, teste-airdrop-polimento.py,
  aplicar-airdrop-polimento.py,
  airdrop.py.bak-antes-airdrop-1020). Limite: sem compositor
  no Xvfb as sombras de vidro não aparecem como apareceriam
  com compositor; estado testado é o sem aparelhos por perto
  (sem rede no teste), transferência real com iPhone/iPad e
  Core 2 Duo/UTM SE não testados. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir (menus
  03:01, Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight
  04:25, Tela de Início 04:48, Biblioteca 05:14, Calculadora
  05:43, Lembretes 05:58, Terminal 06:14, Notas 06:27,
  Calendário 06:51, Relógio 07:15, Arquivos 07:40, Ajustes
  08:02, Atalhos 08:31, Galeria 08:44, Clima 08:56, Traduzir
  09:08, Telefone 09:27, Câmera 09:44, Unity 10:04, AirDrop
  10:25).

- **Polimento visual: Unity com fundinho branco, caixa
  arredondada e pílula medida** (2026-12-25 10:04, ordem
  dele 02:27: só polimento visual): a caixa de informações
  (Tamanho do Hub/editor, Onde roda melhor, Conta Unity) era
  um retângulo cinza de cantos retos dentro do cartão
  arredondado (foto antes 10:01) — caixa arredondada raio 16
  com linhas de 44px, divisores recuados e redesenho
  assentado ao redimensionar. O ícone do Unity ia solto, sem
  o fundinho branco de 2026-12-24 — squircle branco com fio
  de borda e sombra macia, glifo centrado. A pílula "Ainda
  não instalado" tinha largura fixa de 190px com sobra vazia
  no fim — largura medida no texto, respiro simétrico. Fio
  divisório sob o título, parágrafo em 3 linhas equilibradas,
  janela 760x584 com respiro simétrico em cima/embaixo, e no
  zoom o cartão preenche a janela com a coluna centrada em
  largura de leitura (antes ficava no tamanho do conteudo
  com vão cinza embaixo); volta exata do zoom. Cursor seta
  nos fundos (era o X do X11), mãozinha nos botões. So
  visual, nenhuma função nova: detectar o Hub, instalar e
  aprender na web continuam os mesmos. Testado clicando de
  verdade (Xvfb 1920x1200, relógio real 10:01 antes /
  10:03-10:04 depois, tudo so na casa copiada; nunca clicou
  Instalar/Aprender, só hover nos dois botões): abertura,
  hover nos botões, zoom pelo verde (760x584 -> 1864x1068)
  e volta exata, fechar pelo vermelho sem fantasma; crops
  conferidos, log de erros vazio (só avisos do xkbcomp).
  Foto HQ 1920x1200 em
  hidden_files/computador-retro-unity-polimento.png
  (+unity-antes-*.png, unity-depois2-*.png,
  zoom-unity-*.png, teste-unity-polimento.py,
  aplicar-unity-polimento.py,
  apps_v9.py.bak-antes-unity-1000). Limite: sem compositor
  no Xvfb as sombras de vidro não aparecem como apareceriam
  com compositor; estado testado é o "ainda não instalado"
  (Hub não instalado na casa copiada); não testado no
  Core 2 Duo/UTM SE real. Só local, nada GitHub/Drive.
  Proxima rodada: só polimento visual, sem repetir (menus
  03:01, Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight
  04:25, Tela de Início 04:48, Biblioteca 05:14,
  Calculadora 05:43, Lembretes 05:58, Terminal 06:14,
  Notas 06:27, Calendário 06:51, Relógio 07:15, Arquivos
  07:40, Ajustes 08:02, Atalhos 08:31, Galeria 08:44,
  Clima 08:56, Traduzir 09:08, Telefone 09:27, Câmera
  09:44, Unity 10:04).

- **Polimento visual: Câmera com captura centrada, selo em
  pílula e visor recortado nos cantos** (2026-12-25 09:44,
  ordem dele 02:27: só polimento visual): o botão de captura
  ficava ~50px à esquerda do centro da janela, desencontrado
  do aviso centrado embaixo dele (foto antes 09:42) — três
  colunas iguais, captura no centro exato, galeria e modos
  com margens simétricas e os três na mesma linha de centro.
  O selo "Sem câmera" era um retângulo cinza quadrado —
  pílula arredondada com pontinho de estado, alinhada com o
  semáforo e o título, fio divisório sob a barra do topo. A
  textura do visor vazava quadrada nos 4 cantos por fora da
  borda arredondada — recortada no mesmo raio, em cache por
  tamanho e redesenho assentado (redimensionar não refaz o
  desfoque a cada pixel, leve pro Core 2 Duo/UTM SE). O zoom
  do semáforo era um 1180x760 ancorado no canto superior
  esquerdo — agora igual aos outros apps (quase tela cheia
  flutuando, volta exata 980x640). Ícone da galeria era o
  glifo listrado com o rótulo espremido — miniatura de
  paisagem desenhada (sol e montanhas) com "Galeria" legível.
  Hover de verdade na galeria, na captura (anel acende) e nos
  modos; apertar a captura encolhe o miolo; área do aviso com
  altura fixa; cursor seta nos fundos (era o X do X11),
  mãozinha só nos controles. Só visual, nenhuma função nova.
  Testado clicando/digitando de verdade (Xvfb 1920x1200,
  relógio real 09:42 antes / 09:43–09:44 depois, tudo só na
  casa copiada; sem /dev/video* no Xvfb, então o estado
  testado é o "sem câmera", dito plainly — nada foi capturado
  e a Galeria só teve hover, sem clique): seta direita e
  Espaço sem clicar antes (Vídeo + aviso), clicar Vídeo/Foto,
  hover nos três controles, clicar a captura com o aviso
  alinhado embaixo dela, seta depois de clicar, zoom
  (980x640 → 1864x1068) e volta exata, fechar sem fantasma;
  crops conferidos, log de erros vazio (só avisos do
  xkbcomp). Foto HQ 1920x1200 em
  hidden_files/computador-retro-camera-polimento.png
  (+camera-antes-*.png, camera-depois-*.png,
  zoom-camera-*.png, teste-camera-polimento.py,
  aplicar-camera-polimento.py,
  apps_v9.py.bak-antes-camera-0941). Limite: sem compositor
  no Xvfb as sombras de vidro não aparecem como apareceriam
  com compositor; câmera de verdade (webcam) não testada,
  só o estado sem câmera; não testado no Core 2 Duo/UTM SE
  real. Só local, nada GitHub/Drive. Próxima rodada: só
  polimento visual, sem repetir (menus 03:01, Ilha 03:32,
  janelas 04:07, Dock 04:17, Spotlight 04:25, Tela de Início
  04:48, Biblioteca 05:14, Calculadora 05:43, Lembretes
  05:58, Terminal 06:14, Notas 06:27, Calendário 06:51,
  Relógio 07:15, Arquivos 07:40, Ajustes 08:02, Atalhos
  08:31, Galeria 08:44, Clima 08:56, Traduzir 09:08,
  Telefone 09:27, Câmera 09:44).

- **Polimento visual: Telefone com teclado que não foge do
  clique** (2026-12-25 09:27, ordem dele 02:27: só polimento
  visual): o teclado inteiro descia ~20px quando o primeiro
  dígito aparecia (a fonte do número pulava de 17 pra 32) e
  de novo quando o aviso surgia — clicar 11987654321 nas
  teclas virava "(16) 5432-1" (foto antes 09:21). Área do
  número e do aviso com altura fixa: o teclado não se mexe
  mais, clicar dá "(11) 98765-4321" exato. Número longo
  encolhe a fonte pra caber na janela. Etiqueta "Teclado"
  era um retângulo cinza quadrado — pílula arredondada. O
  texto "Ligar" vazava dos lados do círculo verde — fone
  desenhado em PIL dentro do círculo, com hover. Teclas com
  hover e sombra leve, apagar com hover só quando há número
  (cursor seta quando vazio). Zoom do semáforo era um
  620x780 ancorado no canto com vão embaixo — agora igual
  aos outros apps (quase tela cheia flutuando, conteúdo
  centrado, volta exata 520x700). Janela na altura do
  conteúdo, sem o vão cinza embaixo; fios divisores sob o
  topo e sobre o aviso; cursor seta nos fundos (era X).
  Só visual, nenhuma função nova. Testado clicando/digitando
  de verdade (Xvfb 1920x1200, relógio real 09:21 antes /
  09:24–09:27 depois, tudo só na casa copiada; nunca chamou
  número válido nem clicou WhatsApp/Telegram): digitar pelo
  teclado sem clicar, clicar nas teclas o número inteiro
  exato, hover na tecla 5, apagar um, Esc limpando, número
  curto + Enter com o aviso sem o teclado descer, número de
  16 dígitos cabendo, zoom (520x700 → 1864x1068) digitando
  e volta exata, fechar sem fantasma; crops conferidos, log
  de erros vazio (só avisos do xkbcomp). Foto HQ 1920x1200
  em hidden_files/computador-retro-telefone-polimento.png
  (+telefone-antes-*.png, telefone-depois-*.png,
  telefone-depois2-*.png, zoom-telefone-*.png,
  teste-telefone-polimento.py, aplicar-telefone-polimento.py
  e -2.py, apps_v9.py.bak-antes-telefone-0924). Limite: sem
  compositor no Xvfb as sombras de vidro não aparecem como
  apareceriam com compositor; no zoom o conteúdo fica
  centrado mas não cresce (teclas do mesmo tamanho); não
  testado no Core 2 Duo/UTM SE real. Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual, sem
  repetir (menus 03:01, Ilha 03:32, janelas 04:07, Dock
  04:17, Spotlight 04:25, Tela de Início 04:48, Biblioteca
  05:14, Calculadora 05:43, Lembretes 05:58, Terminal
  06:14, Notas 06:27, Calendário 06:51, Relógio 07:15,
  Arquivos 07:40, Ajustes 08:02, Atalhos 08:31, Galeria
  08:44, Clima 08:56, Traduzir 09:08, Telefone 09:27).

- **Polimento visual: Traduzir com pílulas e painéis
  arredondados, que digita clicando** (2026-12-25 09:08, ordem
  dele 02:27: só polimento visual): clicar no painel, Ctrl+A e
  digitar não entrava no texto sem gerenciador de janelas (foto
  antes 09:02, texto inicial intacto) e não havia sinal de onde
  o teclado estava — janela foca primeiro e painel depois, igual
  às Notas/Clima, com anel azul no painel focado e Ctrl+A
  selecionando o texto todo. O verde do semáforo era
  cinza/desligado — zoom igual aos outros apps, ida e volta
  exata, painéis crescendo junto. Sobrava um vão cinza de ~90px
  embaixo do cartão (ele não preenchia a janela) — agora
  preenche e os painéis ocupam a altura toda. Idiomas eram
  barras quadradas chapadas e o ⇄ um quadrado azul — pílulas
  arredondadas com borda fina e hover, botão de troca redondo
  com hover. Painéis de texto eram caixotes quadrados —
  arredondados (raio 16), seleção azul clara. O aviso
  "Tradução copiada" encostava no Limpar — a dica do rodapé sai
  por um instante e volta. Cursor seta nos fundos, mãozinha nas
  pílulas/⇄/botões, texto nos painéis. Só visual, nenhuma função
  nova. Testado clicando/digitando de verdade (Xvfb 1920x1200,
  relógio real 09:02–09:03 antes / 09:04–09:05 e 09:07 depois,
  tudo só na casa copiada, rede real dos serviços de tradução,
  sem stub): abertura já traduzida ("Hello everything is
  fine?"), clicar e digitar "Eu gosto de imprimir em tres
  dimensoes." traduzindo sozinho ("I like to print in three
  dimensions."), pílula Inglês→Espanhol, ⇄ trocando idiomas e
  textos, Ctrl+T de volta, Limpar, "Obrigado"→"Gracias" com
  Copiar e aviso sem encostar, Esc limpando os dois painéis,
  zoom pelo semáforo (520,290 880x620 → 28,96 1864x1068) e
  volta exata, fechar sem fantasma; crops conferidos, log de
  erros vazio (só avisos do xkbcomp). Foto HQ 1920x1200 em
  hidden_files/computador-retro-traduzir-polimento.png
  (+traduzir-antes-*.png, traduzir-depois-*.png,
  traduzir-depois2-*.png, zoom-traduzir-*.png,
  teste-traduzir-polimento.py, aplicar-traduzir-polimento.py
  e -2.py, apps_v9.py.bak-antes-traduzir-0904). Limite: sem
  compositor no Xvfb as sombras de vidro não aparecem como
  apareceriam com compositor; no zoom as pílulas de idioma
  ficam bem largas (acompanham a coluna); painel sem indicador
  de rolagem pra texto longo; não testado no Core 2 Duo/UTM SE
  real. Só local, nada GitHub/Drive. Próxima rodada: só
  polimento visual, sem repetir (menus 03:01, Ilha 03:32,
  janelas 04:07, Dock 04:17, Spotlight 04:25, Tela de Início
  04:48, Biblioteca 05:14, Calculadora 05:43, Lembretes 05:58,
  Terminal 06:14, Notas 06:27, Calendário 06:51, Relógio
  07:15, Arquivos 07:40, Ajustes 08:02, Atalhos 08:31, Galeria
  08:44, Clima 08:56, Traduzir 09:08).

- **Polimento visual: Clima que abre de verdade, com ícones
  desenhados e busca em pílula** (2026-12-25 08:56, ordem
  dele 02:27: só polimento visual): o Clima nem ficava
  aberto — faltavam o `buscar()` inicial e o `mainloop()`,
  o processo saía na hora e nenhuma janela aparecia (foto
  antes 08:47, área de trabalho vazia); com um wrapper só
  de teste pra segurar a janela, ela abria vazia ("…",
  títulos órfãos, metade cinza embaixo) e só carregava
  clicando em Buscar. Agora abre assentada já carregando
  São Paulo sozinha. Clicar na busca e digitar "Curitiba"
  não entrava no campo sem gerenciador de janelas (sem
  anel de foco, Esc também não limpava) — janela foca
  primeiro e campo depois, igual às Notas/Galeria (clique
  e Ctrl+F), busca em pílula cinza arredondada com anel
  azul, placeholder "Buscar cidade" voltando no Esc e
  Ctrl+A selecionando a cidade toda (o padrão do Tk ia
  pro início e grudava "CuritibaSão Paulo"). O verde do
  semáforo era cinza/desligado — zoom igual aos outros
  apps, ida e volta exata, conteúdo centrado na janela.
  Ícone de hora/dia era a última palavra da condição em
  texto e cortada no dia ("iaro", "ubla", "ncac") — agora
  ícone desenhado em canvas leve (sol, sol com nuvem,
  nublado, neblina, garoa/chuva, tempestade com raio,
  neve), sem emoji; códigos de neve/granizo que viravam
  "—" ganharam nome e desenho. Cartões de detalhe e
  colunas de hora eram caixotes quadrados chapados —
  arredondados (raio 14) do mesmo tamanho, alinhados.
  Linha do dia: seleção quadrada virou arredondada, barra
  de temperatura de canto reto com 190px fixos (metade da
  linha vazia à direita) virou pontas redondas ocupando a
  largura toda e acompanhando o zoom, máxima inteira.
  Cursor seta nos fundos/cartões, mãozinha nos dias,
  texto na busca. Resposta velha de uma busca não pinta
  mais por cima da cidade nova. Só visual, nenhuma função
  nova. Testado clicando/digitando de verdade (Xvfb
  1920x1200, relógio real 08:47–08:48 antes / 08:55–08:56
  depois, tudo só na casa copiada, rede real do
  Open-Meteo, sem stub): abertura carregando São Paulo
  sozinha (32°, céu limpo), Buscar recarregando, busca
  clicando digitando "Curitiba" com anel azul e Enter
  carregando Curitiba (28°, tempestade no dia), Ctrl+F
  "Fortaleza", Esc com placeholder de volta, setas
  baixo/End/Home e clique no dia selecionando com o
  detalhe embaixo, cidade inválida "Xyzqwkj" com a
  mensagem sem travar, zoom pelo semáforo (580,210
  760x780 → 28,96 1864x1068) e volta exata, fechar sem
  fantasma; crops conferidos, log de erros vazio (só
  avisos do xkbcomp). Foto HQ 1920x1200 em
  hidden_files/computador-retro-clima-polimento.png
  (+clima-antes-*.png, clima-depois-*.png,
  clima-depois2-*.png, clima-depois3-*.png,
  zoom-clima-*.png, teste-clima-polimento.py,
  clima-wrapper-teste.py só pro "antes",
  aplicar-clima-polimento.py e -2.py/-3.py,
  apps_v9.py.bak-antes-clima-0847). Limite: sem
  compositor no Xvfb as sombras de vidro não aparecem
  como apareceriam com compositor; no zoom o conteúdo
  fica centrado mas os títulos das seções seguem à
  esquerda e sobra branco em volta (cartões não crescem);
  ícone de tempestade é pequeno; não testado no Core 2
  Duo/UTM SE real. Só local, nada GitHub/Drive. Próxima
  rodada: só polimento visual, sem repetir (menus 03:01,
  Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight
  04:25, Tela de Início 04:48, Biblioteca 05:14,
  Calculadora 05:43, Lembretes 05:58, Terminal 06:14,
  Notas 06:27, Calendário 06:51, Relógio 07:15, Arquivos
  07:40, Ajustes 08:02, Atalhos 08:31, Galeria 08:44,
  Clima 08:56).

- **Polimento visual: Galeria com busca que digita, rodinha
  sobre as fotos e folha que fecha no Esc** (2026-12-25
  08:44, ordem dele 02:27: só polimento visual): clicar na
  busca e digitar "por do sol" não entrava no campo sem
  gerenciador de janelas — o placeholder nunca saía, sem anel
  de foco (o mesmo no Ctrl+F e no nome do Novo álbum) —
  agora a janela foca primeiro e o campo depois, igual às
  Notas, com anel azul na busca e rosa no álbum; digitar
  rápido também redesenhava a grade a cada tecla — respiro
  curto antes de filtrar. A rodinha sobre as fotos não
  rolava nada (só estava ligada no fundo do canvas, onde o
  mouse nunca fica) e não havia indicador nenhum — rola em
  qualquer ponto da grade, com indicador fino cinza recuado
  dos cantos numa calha própria de 12px (some quando cabe
  tudo, dá pra arrastar; a grade não pula). A folha Novo
  álbum era caixote quadrado chapado e o Esc não fechava —
  ficava fantasma sobre a grade até o fim — agora tem
  sombra, X redondo no canto e Esc fecha sem fantasma. O
  zoom do semáforo era só 1440x920 colado na origem, sem
  usar a tela — igual aos outros apps, ida e volta exata.
  Cursor seta nos fundos/palco/lateral/folha (antes X do
  X11), mãozinha nas fotos, texto nos campos. Só visual,
  nenhuma função nova. Testado clicando/digitando de verdade
  (Xvfb 1920x1200, relógio real 08:35–08:41 antes /
  08:42–08:44 depois, tudo só na casa copiada e semeada com
  36 fotos de nomes com hífen/acento, favoritas e 2 álbuns):
  hover de foto, busca "por do sol" achando 1 de 40 clicando
  e Ctrl+F "aniversario", Esc com placeholder de volta,
  rolagem da grade até novembro e volta com indicador,
  Recentes/Favoritos/Papéis de parede/álbum, menu do botão
  direito no álbum, folha Novo álbum digitando "Teste
  Natal" e Esc sem fantasma, Selecionar com 2 marcadas,
  detalhe com setas/coração/info/Editar e Esc, teclado
  setas+Enter+Esc, vistas Anos/Meses, zoom pelo semáforo
  (320,180 1280x840 → 28,96 1864x1068) e volta exata, fechar
  sem fantasma; crops conferidos, log de erros vazio. Foto
  HQ 1920x1200 em
  hidden_files/computador-retro-galeria-polimento.png
  (+galeria-antes-*.png, galeria-antes2-*.png,
  galeria-antes3-*.png, galeria-depois-*.png,
  zoom-galeria-*.png, teste-galeria-polimento.py,
  aplicar-galeria-polimento.py,
  apps_v9.py.bak-antes-galeria-0841). Limite: sem compositor
  no Xvfb as sombras de vidro não aparecem como apareceriam
  com compositor; indicador de rolagem é faixa reta fina,
  sem o arredondado do Mac; folha com cantos retos por
  dentro; menu do botão direito numa foto ainda não existe;
  não testado no Core 2 Duo/UTM SE real. Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual, sem
  repetir (menus 03:01, Ilha 03:32, janelas 04:07, Dock
  04:17, Spotlight 04:25, Tela de Início 04:48, Biblioteca
  05:14, Calculadora 05:43, Lembretes 05:58, Terminal
  06:14, Notas 06:27, Calendário 06:51, Relógio 07:15,
  Arquivos 07:40, Ajustes 08:02, Atalhos 08:31, Galeria
  08:44).

- **Polimento visual: Atalhos com busca que digita, abertura
  assentada e zoom do semáforo funcionando** (2026-12-25
  08:31, ordem dele 02:27: só polimento visual): clicar na
  busca e digitar "estudar" não entrava no campo sem
  gerenciador de janelas — o placeholder nunca saía, sem anel
  de foco (o mesmo valia pra Nova Pasta, nome/tecla/parâmetro
  do editor e horário da Automação) — agora a janela foca
  primeiro e o campo depois, igual às Notas (clique e
  Ctrl+F), com anel azul na busca e nos campos; digitar
  rápido também engolia letra ("bom" virava "bo" porque a
  grade redesenhava a cada tecla) — respiro curto antes de
  filtrar. A janela abria branca por segundos e assentava
  torta (3ª coluna cortada, contador pela metade, barra de
  abas fora) porque cada cartão era desenhado em 4x com
  gradiente linha a linha — gradiente/sombra do jeito leve e
  cartão em 2x (continua antisserrilhado), página assentada
  no topo e na largura certa já na abertura. O botão verde
  do semáforo quebrava (NameError) e não ampliava — zoom de
  verdade, ida e volta exata. Barra crua do Tk colada na
  borda virou indicador fino cinza recuado dos cantos numa
  calha própria (some quando cabe tudo, dá pra arrastar; a
  grade não pula mais), também na folha de ações — e fechar
  a folha devolve a rodinha pro editor (antes a rolagem
  morria). Cursor seta nos fundos (antes X do X11), mãozinha
  nos cartões/chips, texto nos campos. Galeria: descrição
  que quebrava em 2 linhas era cortada no pé do cartão —
  uma linha com reticências, hover azulzinho e destaque com
  gradiente, sombra e fundinho claro atrás do glifo.
  Automação: switch colado no "Rodar" ganhou respiro, X em
  círculo cinza e as pílulas de escolher atalho quebram em
  fileiras (antes sumiam cortadas à direita). Folhas Nova
  Pasta/Importar sem o semáforo solto (X redondo no canto),
  folha de execução com sombra e altura pelo número de
  ações (antes caixote alto meio vazio), blocos do editor
  arredondados e pílulas sobre fundo cinza sem canto branco.
  Só visual, nenhuma função nova. Testado clicando/digitando
  de verdade (Xvfb 1920x1200, relógio real 08:05–08:08
  antes / 08:29–08:31 depois, tudo só na casa copiada e
  semeada com 18 atalhos): abertura assentada com barra de
  abas, hover de cartão, busca "estudar" clicando e Ctrl+F
  "bom" filtrando, Esc com placeholder de volta, rolagem da
  grade até o fim e volta, menu do botão direito no cartão,
  filtro de pasta Estudos, Nova Pasta digitando "Teste" e
  Esc sem fantasma, Importar fechando pelo X, rodar pelo
  cartão com folha na altura certa e fechar sem fantasma,
  editor pelo "..." com nome digitado "EstudarX", folha de
  ações buscando "hora" e editor rolando depois de fechar,
  Galeria e rolagem dela, Automação com formulário em
  fileiras e horário digitado 08:15, zoom pelo semáforo
  (350,175 1220x850 → 28,96 1864x1068) e volta exata,
  fechar sem fantasma; crops conferidos, log de erros
  vazio. Foto HQ 1920x1200 em
  hidden_files/computador-retro-atalhos-polimento.png
  (+atalhos-antes-*.png, atalhos-antes2-*.png,
  atalhos-depois-*.png, zoom-atalhos-*.png,
  teste-atalhos-polimento.py,
  aplicar-atalhos-polimento.py e -2.py a -5.py,
  atalhos_usuario.py.bak-antes-atalhos-polimento-0810).
  Limite: sem compositor no Xvfb as sombras de vidro não
  aparecem como apareceriam com compositor; indicador de
  rolagem é faixa reta fina, sem o arredondado do Mac; não
  testado no Core 2 Duo/UTM SE real. Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual, sem
  repetir (menus 03:01, Ilha 03:32, janelas 04:07, Dock
  04:17, Spotlight 04:25, Tela de Início 04:48, Biblioteca
  05:14, Calculadora 05:43, Lembretes 05:58, Terminal
  06:14, Notas 06:27, Calendário 06:51, Relógio 07:15,
  Arquivos 07:40, Ajustes 08:02, Atalhos 08:31).

- **Polimento visual: Ajustes com busca que digita, página
  na largura certa e rolagem que não despenca** (2026-12-25
  08:02, ordem dele 02:27: só polimento visual): clicar na
  busca e digitar "papel" não entrava no campo sem
  gerenciador de janelas — o placeholder sumia e o campo
  ficava vazio, sem anel de foco — agora a janela foca
  primeiro e o campo depois, igual às Notas (clique e
  Ctrl+F), com anel na cor de destaque e o "Buscar" cinza
  voltando ao sair vazio. Buscar "som" não encontrava Sons
  (só casava título/descrição) — agora casa também pelas
  palavras que a pessoa usa (som, fundo, rede, senha...).
  Depois de filtrar, a seção que sobrava ficava no topo da
  lateral pra sempre (Sons acima da conta) — a lista
  reempacota na ordem certa. Rolar pra cima no topo
  despencava o conteúdo pro meio da janela (Acessibilidade
  com vazio gigante, também no zoom) — lateral e conteúdo
  não passam mais do topo/fim, e ganharam indicador fino
  cinza recuado dos cantos, que some quando cabe tudo.
  Página recém-aberta nascia na largura do conteúdo
  (Aparência cortada à direita, prévia Escuro e cor grafite
  pela metade; Usuários estreita) e só assentava depois de
  rolar — agora assenta já na abertura. Cursor seta nos
  fundos/cartões/textos (antes X do X11), mãozinha nas
  linhas e texto nos campos. Popup do Teclado era menu cru
  do Tk sem marca — mesmo menu arredondado dos outros, com
  ✓ no atual e alinhado à direita do botão. Avatar sem
  foto era a inicial do nome — agora pessoa desenhada
  (cabeça e ombros). Campo Nome de Usuários com anel azul
  de foco. Prévia Claro/Escuro não quebra mais em largura
  intermediária. Só visual, nenhuma função nova. Testado
  clicando/digitando de verdade (Xvfb 1920x1200, relógio
  real 07:44–07:48 antes / 08:00–08:02 depois, tudo só na
  casa copiada): hover lateral, busca "papel" filtrando e
  Ctrl+F "som" achando Sons, Esc com a ordem de volta,
  rolagem da lateral e do conteúdo até o fim e volta sem
  despencar, menus do botão direito na lateral e no
  painel, popup Teclado com ✓, Aparência/Papel/Tela e
  Brilho/Usuários abrindo na largura toda, toggle Zoom
  liga/desliga, cor de destaque verde e volta pro azul,
  campo Nome digitado "GustavoX", slider de brilho com a
  Ilha mostrando 55%, zoom pelo semáforo (340,168→28,96)
  com o conteúdo no topo e volta exata, fechar sem
  fantasma; crops conferidos, log de erros vazio. Foto HQ
  1920x1200 em
  hidden_files/computador-retro-ajustes-polimento.png
  (+ajustes-antes-*.png, ajustes-antes2-*.png,
  ajustes-depois-*.png, zoom-ajustes-*.png,
  teste-ajustes-polimento.py,
  aplicar-ajustes-polimento.py e -2.py,
  ajustes.py.bak-antes-ajustes-polimento-0743). Limite: sem
  compositor no Xvfb as sombras de vidro não aparecem como
  apareceriam com compositor; indicador de rolagem é faixa
  reta fina, sem o arredondado do Mac; não testado no Core
  2 Duo/UTM SE real. Só local, nada GitHub/Drive. Próxima
  rodada: só polimento visual, sem repetir (menus 03:01,
  Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight 04:25,
  Tela de Início 04:48, Biblioteca 05:14, Calculadora
  05:43, Lembretes 05:58, Terminal 06:14, Notas 06:27,
  Calendário 06:51, Relógio 07:15, Arquivos 07:40,
  Ajustes 08:02).

- **Polimento visual: Arquivos com busca que digita, rolagem
  sobre as linhas e diálogos redondinhos** (2026-12-25
  07:40, ordem dele 02:27: só polimento visual): clicar na
  busca e digitar "peixe" não entrava no campo sem
  gerenciador de janelas — as letras caíam no
  selecionar-digitando e selecionavam pasta, placeholder
  nunca saía — agora a janela foca primeiro e o campo
  depois, igual às Notas (clique e Ctrl+F), com anel azul e
  filtro de verdade. Girar a roda sobre um arquivo não
  rolava nada (a roda só estava ligada no fundo e as linhas
  cobrem o fundo) e não havia indicador de rolagem — agora
  rola em qualquer ponto da área de arquivos, duas linhas
  por clique, com barrinha fina cinza recuada dos cantos
  numa calha própria (some quando cabe tudo). O "✓" do menu
  Agrupar/Etiquetas virava caixinha (a fonte não tem o
  glifo) e os itens sem marca desalinhavam — o MenuVidro
  agora desenha o sinal de certo e recua todos os rótulos
  do menu por igual. Diálogos Renomear/Ir para a pasta/
  Informações/Opções de Exibição eram caixas quadradas com
  campo quadrado e os botões cortados na borda de baixo —
  cantos recortados de verdade (raio 22, recorte ainda
  escondida igual às janelas), campo em pílula arredondada
  com anel azul sem costura, altura que cabe os botões,
  Cancelar à esquerda e ação à direita, Informações com o
  ícone do item ao lado do nome. Bolinha de etiqueta
  flutuava solta no canto da célula nas vistas ícones e
  galeria — agora encostada no canto do desenho. Zoom pelo
  semáforo mantém o centro e volta pro centro (antes
  crescia pra direita/baixo). Rodapé com respiro (texto
  encostava no canto arredondado), hover suave no
  segmentado de vistas e cursor seta/mãozinha/texto certos
  (antes X do X11 nos fundos, colunas, galeria e diálogos).
  Só visual, nenhuma função nova. Testado clicando/
  digitando de verdade (Xvfb 1920x1200, relógio real
  07:22–07:25 antes / 07:29–07:40 depois, arquivos e
  etiquetas semeados só na casa copiada): hover lateral e
  de linha, menu do botão direito, busca "peixe" filtrando
  1 de 29 e Ctrl+F "dino", Esc limpa, vistas ícones/
  colunas/galeria/lista, rolagem sobre as linhas até o fim
  e volta, nova pasta pelo +, Renomear digitado, Ctrl+I
  Informações, menu Agrupar com sinal desenhado, etiqueta
  Verde, Recentes, Ctrl+J Opções, Ctrl+Shift+G Ir para a
  pasta digitado, zoom pelo semáforo (320,190→240,140) e
  volta exata, fechar sem fantasma; crops conferidos. Foto
  HQ 1920x1200 em
  hidden_files/computador-retro-arquivos-polimento.png
  (+arquivos-antes-*.png, arquivos-depois-*.png,
  zoom-arquivos-antes-*.png, zoom-arquivos-depois-*.png,
  teste-arquivos-polimento.py,
  aplicar-arquivos-polimento.py até -4.py,
  apps_v9.py.bak-antes-arquivos-0727,
  macbook.py.bak-antes-arquivos-0727). Limite: sem
  compositor no Xvfb as sombras de vidro não aparecem como
  apareceriam com compositor; XShape tem serrilha de 1 bit
  de perto; não testado no Core 2 Duo/UTM SE real. Só
  local, nada GitHub/Drive. Próxima rodada: só polimento
  visual, sem repetir (menus 03:01, Ilha 03:32, janelas
  04:07, Dock 04:17, Spotlight 04:25, Tela de Início
  04:48, Biblioteca 05:14, Calculadora 05:43, Lembretes
  05:58, Terminal 06:14, Notas 06:27, Calendário 06:51,
  Relógio 07:15, Arquivos 07:40).

- **Polimento visual: Relógio sem fantasma, com foco de
  verdade e zoom centrado** (2026-12-25 07:15, ordem dele
  02:27: só polimento visual): a folha Adicionar cidade
  fechada pelo + deixava a sombra gigante cinza cobrindo o
  app (destruía só a folha, não a sombra) — agora fecha
  folha e sombra juntas, Esc fecha folha aberta e trocar de
  aba fecha as folhas (a de Novo timer flutuava sobre o
  Mundial). Clicar na busca de cidades, na hora/rótulo do
  alarme e nos campos do timer não dava foco de teclado
  sem gerenciador de janelas: digitar "lisboa" não entrava
  e digitar a hora caía nos atalhos 1–7 desligando os dias
  dom/qui — agora a janela foca primeiro e o campo depois,
  igual às Notas; clicar na hora seleciona tudo (digitar
  substitui, antes grudava e virava "008:15") e "Rótulo" é
  placeholder cinza que some ao focar. A janela abria em
  branco por segundos e trocar de aba demorava: o cartão de
  vidro redesenhava em 4x a cada Configure — agora coalesce
  a rajada, pula tamanho igual, cartão grande (zoom) em 2x,
  lateral com gradiente rápido e cache por aba/hover.
  Cartão preenche a janela (antes faixa cinza embaixo em
  Alarmes/Cronômetro/Timers e cartão miúdo no zoom); zoom
  pelo semáforo mantém o centro e volta pro centro (antes
  crescia pra direita/baixo e voltava deslocado). Hover
  suave na lateral com mãozinha só sobre o item, cursor
  seta nos fundos/rótulos (antes X do X11), hora local do
  Mundial alinhada com as demais (antes mais à direita por
  não ter ×) e o + some no Cronômetro (marcava volta,
  enganava). Só visual, nenhuma função nova. Testado
  clicando/digitando de verdade (Xvfb 1920x1200, relógio
  real 07:01–07:03 antes / 07:14–07:15 depois, cidades/
  alarmes/timers semeados só na casa copiada): hover,
  folha de cidades com busca "lisboa" filtrando, Esc e
  fechar pelo + sem fantasma, alarme 08:15 "Teste do
  polimento" digitado e criado na casa de teste com os
  dias intactos, menu do botão direito em alarme,
  cronômetro iniciar/volta/pausar com a Ilha expandida,
  Timers com recentes, folha Novo timer digitável e Esc,
  zoom pelo semáforo e volta ao centro, fechar sem
  fantasma; zoom/crop conferido. Foto HQ 1920x1200 em
  hidden_files/computador-retro-relogio-polimento.png
  (+relogio-antes-*.png, relogio-depois-*.png,
  zoom-relogio-depois-*.png, teste-relogio-polimento.py,
  apps_v9.py.bak-antes-relogio-0705,
  liquid.py.bak-antes-relogio-0705). Limite: folhas
  continuam de cantos retos por dentro da janela e a
  última linha da folha de cidades pode cortar no rodapé;
  troca de aba ainda assenta com um respiro; não testado
  no Core 2 Duo/UTM SE real. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir (menus
  03:01, Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight
  04:25, Tela de Início 04:48, Biblioteca 05:14,
  Calculadora 05:43, Lembretes 05:58, Terminal 06:14,
  Notas 06:27, Calendário 06:51, Relógio 07:15).

- **Polimento visual: Calendário com foco de verdade e zoom
  que acompanha** (2026-12-25 06:51, ordem dele 02:27: só
  polimento visual): clicar no campo "Novo evento" ou no
  campo da folha Novo calendário não dava foco de teclado
  sem gerenciador de janelas — digitar sumia, o placeholder
  nunca saía e o evento não criava (foto antes 06:45, 7
  eventos); agora a janela foca primeiro e o campo depois,
  igual às Notas, e vale pra busca (lupa/Ctrl+F/clique na
  pílula) e Ctrl+N. Segmentado Dia/Semana/Mês/Ano parado no
  mesmo lugar: na vista Ano ele pulava ~200 px pra esquerda
  porque o título encolhe de "dezembro de 2026" pra "2026"
  — título com largura fixa, hover no segmentado, nos
  botões do topo/Adicionar e nas linhas de calendários da
  lateral. Folha Novo calendário com sombra, campo
  arredondado com anel vermelho de foco sem costura
  retangular (antes caixa cinza quadrada) e menos espaço
  vazio. Zoom/redimensionar redesenha: pílula do evento,
  cabeçalho DOM–SÁB alinhado com o número do dia, linhas de
  hora da Semana, cartão do evento na vista Dia e os meses
  da vista Ano acompanham a célula (antes pílula fixa de
  111 px com texto cortado em célula larga, DOM centrado
  longe do número, mês miúdo no canto da célula enorme e a
  6ª semana encostando na borda de baixo). Cursor certo:
  seta nos fundos/rótulos/painel de busca, mãozinha no
  clicável, texto nos campos (antes o X do X11 no fundo da
  vista Dia). Só visual, nenhuma função nova. Testado
  clicando/digitando de verdade (Xvfb 1920x1200, relógio
  real 06:44–06:46 antes / 06:50–06:51 depois, eventos de
  teste semeados só na casa copiada): hover, selecionar
  dia, mês seguinte/Hoje, Semana/Dia/Ano/Mês, busca
  "peixe" e Esc, evento novo digitado e criado na casa de
  teste, esconder/mostrar Trabalho na lateral, folha Novo
  calendário digitada e cancelada, menu do botão direito
  em evento (submenu Calendário) e em dia vazio, zoom pelo
  semáforo e volta, fechar sem fantasma; zoom/crop
  conferido. Foto HQ 1920x1200 em hidden_files/
  computador-retro-calendario-polimento.png
  (+calendario-antes-*.png, calendario-depois-*.png,
  zoom-calendario-antes-*.png, zoom-calendario-depois-*.png,
  teste-calendario-polimento.py,
  apps_v9.py.bak-antes-calendario-0646). Limite: folha
  continua de cantos retos por dentro da janela (sombra e
  campo arredondados); não testado no Core 2 Duo/UTM SE
  real. Só local, nada GitHub/Drive. Próxima rodada: só
  polimento visual, sem repetir (menus 03:01, Ilha 03:32,
  janelas 04:07, Dock 04:17, Spotlight 04:25, Tela de
  Início 04:48, Biblioteca 05:14, Calculadora 05:43,
  Lembretes 05:58, Terminal 06:14, Notas 06:27, Calendário
  06:51).

- **Polimento visual: Notas com foco de verdade e zoom
  centrado** (2026-12-25 06:27, ordem dele 02:27: só
  polimento visual): clicar na busca ou no editor não dava
  foco de teclado sem gerenciador de janelas — digitar caía
  na lista (o End pulava pra última nota, o placeholder
  "Buscar" nunca saía e a seleção arrastando não pegava);
  agora a janela foca primeiro e o campo depois, igual aos
  Lembretes, e vale também pra Nova nota e Ctrl+F. Busca
  "filamento" filtra pra 3 notas com anel azul e cursor de
  texto; editor digita no fim, seleção em âmbar suave igual
  à seleção da lista, cursor de inserção âmbar mais firme.
  Zoom do semáforo verde mantendo o centro (antes crescia
  só pra direita e pra baixo, descentrando da tela), preso
  às bordas. Cursor certo: seta nos fundos/rótulos/menu de
  vidro (antes o X do X11 sobre o item do menu do botão
  direito), mãozinha no clicável, texto na busca e no
  editor. Lista com passo de rolagem de meia linha e
  respiro no fim, pro último item não encostar no canto
  arredondado ao rolar até o fim (vale pra galeria).
  Ícones da toolbar: fixar com cabeça arredondada de pin
  (antes lia como "T") e círculos da lista um tico maiores
  e mais espaçados. Só visual, nenhuma função nova.
  Testado clicando/digitando de verdade (Xvfb 1920x1200,
  relógio real 06:22 antes / 06:26–06:27 depois): hover em
  pasta/lista/toolbar, seleção de nota, rolagem da lista,
  busca "filamento" filtrando e Esc, digitar no editor,
  seleção arrastando, menu do botão direito com hover,
  galeria e volta pra lista, pasta Trabalho e Todas, nota
  nova digitada e apagada na casa de teste, zoom pelo
  semáforo e fechar sem fantasma; zoom/crop conferido.
  Foto HQ 1920x1200 em hidden_files/
  computador-retro-notas-polimento.png
  (+notas-antes-*.png, notas-depois-*.png,
  zoom-notas-antes-*.png, zoom-notas-depois-*.png,
  teste-notas-polimento.py,
  apps_v9.py.bak-antes-notas-0621,
  macbook.py.bak-antes-notas-0624). Não testado no
  Core 2 Duo/UTM SE real. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir (menus
  03:01, Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight
  04:25, Tela de Início 04:48, Biblioteca 05:14, Calculadora
  05:43, Lembretes 05:58, Terminal 06:14, Notas 06:27).

- **Polimento visual: Terminal com menu de vidro escuro e abas
  legíveis** (2026-12-25 06:14, ordem dele 02:27: só polimento
  visual): o botão direito nascia caixa branca quadrada do
  tk.Menu cru no meio da janela escura — o Terminal nunca
  chamava o tema do sistema que instala o menu de vidro;
  agora é cartão escuro arredondado, item aceso em pílula
  azul, atalho cinza à direita, "Fechar Aba" em vermelho
  suave. Aba ativa clara com fio de luz e ×, inativa apagada
  sem × (só aparece no hover, igual ao MacBook; antes as duas
  quase iguais, as duas com × aceso). Botões de marcas,
  divisão, + e perfis com o mesmo fundo discreto (antes só o
  + tinha círculo, os outros flutuavam). Busca: pílula sem
  costura retangular do campo dentro, anel azul com foco,
  placeholder "Buscar" que sai no foco e volta ao sair vazio,
  hover nas setas/fechar, e digitar já rola até o achado
  (antes contava "1 de 2" com o destaque fora da tela).
  Janela na grade de linhas (980×692, 85×21): sem a linha
  cortada pela metade no topo ao rolar até o fim. Texto
  alinhado com o semáforo e as pílulas (16 px), cursor bloco
  cheio, barra de rolagem recuada dos cantos arredondados e
  mais larga/clara no hover (antes encostava no canto de
  baixo). Divisão: pílula da divisória maior e legível, fio
  do painel ativo em tom suave (antes verde neon de ponta a
  ponta). Painéis Marcas/Perfis: seta no fundo, mãozinha só
  no clicável, fio de luz recuado dos cantos, comando da
  marca usando a largura da linha. Cursor certo: seta nas
  faixas/menu, mãozinha no clicável, texto no corpo e na
  busca. Bug do caminho: selecionar texto antigo deixava o
  cursor bloco parado no meio da saída — ao soltar volta pro
  prompt, seleção mantida. Só visual, nenhuma função nova.
  Testado clicando/digitando de verdade (Xvfb 1920x1200,
  relógio real 06:01 antes / 06:12–06:13 depois): comandos
  echo/ls/pwd, linha longa com quebra, seq 1 45 com rolagem
  pra cima e pra baixo, busca "echo" com destaque e Enter,
  segunda aba pelo +, troca de aba, divisão com comando nos
  dois painéis e fechar, Marcas, Perfis, menu do botão
  direito com hover, seleção arrastando, hover nos botões,
  zoom pelo semáforo e fechar sem fantasma; zoom/crop
  conferido. Foto HQ 1920x1200 em hidden_files/
  computador-retro-terminal-polimento.png
  (+terminal-antes-*.png, terminal-depois-*.png,
  zoom-terminal-*.png, teste-terminal-polimento.py,
  terminal.py.bak-antes-terminal-0604). Não testado no
  Core 2 Duo/UTM SE real. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir (menus
  03:01, Ilha 03:32, janelas 04:07, Dock 04:17, Spotlight
  04:25, Tela de Início 04:48, Biblioteca 05:14, Calculadora
  05:43, Lembretes 05:58, Terminal 06:14).

- **Polimento visual: Lembretes limpos e campos arredondados**
  (2026-12-25 05:58, ordem dele 02:27: só polimento
  visual): "Apagar" cinza, "i" e bandeira vazia saíram
  de toda linha — agora só aparecem no hover/seleção,
  igual ao MacBook, e o título longo usa o espaço até o
  nome da lista (antes cortava em "sistema co...", agora
  vai até "com calma, olha..."); bandeira cheia de
  sinalizado continua sempre visível, encostada no nome
  da lista. Lateral ganhou o título "Minhas Listas"
  separando as inteligentes das listas dele. Folhas
  Detalhes e Nova Lista: campos quadrados cinza viraram
  arredondados com gradiente delicado, fio de luz e anel
  azul com foco (sem costura retangular dentro), Salvar/
  Criar em azul de botão principal, separadores no
  segmentado de Prioridade. Pílula "Novo lembrete"
  clareia com anel azul ao focar e o placeholder volta
  ao sair vazio. Cursor certo: seta no fundo, mãozinha
  no clicável, texto nos campos (antes o X do X11 sobre
  a janela toda). Bugs do caminho: clicar na busca, no
  "Novo lembrete" ou abrir Nova Lista não dava foco de
  teclado sem gerenciador de janelas — digitar caía na
  lista e o Espaço concluía lembrete; agora a janela
  foca primeiro e o campo depois, placeholder sai já no
  clique. Zonas de clique da linha ("i"/bandeira/Apagar)
  só nasciam ao gerar a imagem e paravam de responder
  depois de redesenhar com foto em cache — calculadas
  sempre agora. Só visual, nenhuma função nova. Testado
  clicando/digitando de verdade (Xvfb 1920x1200, relógio
  real 05:47 antes / 05:54–05:58 depois): hover,
  seleção com seta, busca "filamento" filtrando, Esc,
  Programados com rolagem, Detalhes digitando no
  título, menu do botão direito, novo lembrete digitado
  e adicionado com Enter, Nova Lista digitando, clique
  no "i" depois de redesenhos, zoom e fechar pelo
  semáforo; zoom/crop conferido. Foto HQ 1920x1200 em
  hidden_files/computador-retro-lembretes-polimento.png
  (+lembretes-antes-*.png, lembretes-depois-*.png,
  zoom-lembretes-*.png, teste-lembretes-polimento.py).
  Não testado no Core 2 Duo/UTM SE real. Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual,
  sem repetir (menus 03:01, Ilha 03:32, janelas 04:07,
  Dock 04:17, Spotlight 04:25, Tela de Início 04:48,
  Biblioteca 05:14, Calculadora 05:43, Lembretes 05:58).

- **Polimento visual: Calculadora centrada e alinhada**
  (2026-12-25 05:43, ordem dele 02:27: só polimento
  visual): abrir Científica/Histórico/Programador/
  Converter fazia a janela crescer só pra direita e
  descentrar da tela — agora cresce mantendo o centro
  (zoom do semáforo verde também), presa às bordas.
  Grade científica/programador com as margens da básica
  (círculo a 27 px da esquerda, 25 da direita, vão de
  18 entre as grades; antes 14/27 e vão de 35, a janela
  parecia torta). Visor alinhado com a coluna do
  operador (margem da grade, antes 24 fixo e o número
  passava 5 px da coluna; vale também no zoom) e a
  expressão encostou no número, igual ao MacBook.
  Cursor certo: seta no visor/fundo, mãozinha no
  clicável (antes o X do X11 sobre o visor). Histórico:
  a lista agora é recortada entre a busca e o rodapé,
  com fade e fio separando — antes o rodapé escrevia
  por cima da última conta. Programador: número do bit
  (31/15/24/8/16/0) dentro do cartão, sem cortar na
  borda de baixo. Converter: botão de inverter no
  centro do painel de verdade. Bugs do caminho: trocar
  direto de Científica pra Programador esticava a
  janela pra 1124 px (o tamanho lido atrasava um
  instante e o delta somava duas vezes) — tamanho e
  posição pedidos ficam rastreados. Só visual, nenhuma
  função nova. Testado clicando/digitando de verdade
  (Xvfb 1920x1200, relógio real 05:31 antes /
  05:42–05:43 depois): conta clicada 125 + 375 = 500,
  número longo, científica com 2nd e 2 + 3 × 4 = 14,
  troca direta pro Programador, bit 0 ligando
  (14 → 15), Histórico com rolagem e hover, Converter,
  menu do botão direito, Esc, zoom e fechar pelo
  semáforo sem fantasma; zoom/crop conferido. Foto HQ
  1920x1200 em hidden_files/
  computador-retro-calculadora-polimento.png
  (+calculadora-antes-*.png, calculadora-depois-*.png,
  zoom-calculadora-*.png,
  teste-calculadora-polimento.py). Não testado no
  Core 2 Duo/UTM SE real. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir
  (menus 03:01, Ilha 03:32, janelas 04:07, Dock 04:17,
  Spotlight 04:25, Tela de Início 04:48, Biblioteca
  05:14, Calculadora 05:43).

- **Polimento visual: Biblioteca com fundinho branco**
  (2026-12-25 05:14, ordem dele 02:27: só polimento
  visual): os ícones da Biblioteca estavam sem o
  fundinho branco que ele pediu em 2026-12-24 (Dock e
  Tela de Início já tinham) — glifo solto na aurora
  desfocada, cada um de um tamanho/forma (Canva e
  Spotify redondos, YouTube largo, pasta baixa,
  engrenagem) e a grade parecia desalinhada. Agora
  todos no mesmo squircle branco com o desenho em 80%
  (quem já nasceu com fundinho passa reto, sem encolher
  duas vezes — mesma regra da Dock/Tela de Início),
  sombra suave embaixo e sombra macia do desenho dentro
  do fundinho, pra parte branca do glifo não sumir no
  branco (nuvem do Clima, página das Notas, parte de
  baixo do Calendário). Vale pros grandes, mini do
  quadrante, lista A-Z, categoria, menu de contexto e
  ícones do Launcher; ícone faltando vira fundinho com
  janelinha desenhada (antes bloco roxo). Grupo com 1
  ou 2 apps alinhado na fileira de cima da grade
  (antes centrado na vertical: Meus Ícones flutuava
  abaixo dos vizinhos). Cursor certo: seta no fundo,
  mãozinha no clicável, texto na busca (antes o X do
  X11 sobre a tela toda). Bugs do caminho: clicar na
  busca não dava foco de teclado sem gerenciador de
  janelas e o placeholder apagava a primeira letra
  digitada ("not" virava "ot") — foco forçado no clique
  e placeholder sai já no clique; separadores da lista
  A-Z numa camada só (antes uma imagem de tela cheia
  por linha). Limite medido: digitar no mesmo instante
  do clique ainda pode perder letra enquanto a lista
  redesenha; esperando o redesenho, "not" entra inteiro
  e filtra. Só visual, nenhuma função nova. Testado
  clicando/digitando de verdade (Xvfb 1920x1200,
  relógio real 05:01 antes / 05:10–05:14 depois):
  grade completa, hover, busca, Esc voltando, categoria
  Produtividade, menu do botão direito nas Notas;
  zoom/crop conferido. Foto HQ 1920x1200 em
  hidden_files/computador-retro-biblioteca-polimento.png
  (+biblioteca-antes-*.png, biblioteca-depois-*.png,
  zoom-biblioteca-*.png, teste-biblioteca-polimento.py).
  Não testado no Core 2 Duo/UTM SE real. Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual,
  sem repetir (menus 03:01, Ilha 03:32, janelas 04:07,
  Dock 04:17, Spotlight 04:25, Tela de Início 04:48,
  Biblioteca 05:14).

- **Polimento visual: Tela de Início com fundinho branco**
  (2026-12-25 04:48, ordem dele 02:27: só polimento
  visual): os ícones da Tela de Início estavam sem o
  fundinho branco que ele pediu em 2026-12-24 (só o do
  Launcher tinha) — glifo solto no papel de parede, cada
  um de um tamanho/forma (pasta larga e baixa, engrenagem,
  relógio redondo) diferente da Dock. Agora todos no
  mesmo squircle branco de 92 px com o desenho em 80%
  (quem já nasceu com fundinho passa reto, sem encolher
  duas vezes — mesma regra da Dock), sombra suave embaixo
  dentro da própria imagem e ícone faltando vira fundinho
  com janelinha desenhada (antes bloco roxo com bolinha).
  Nome embaixo em PIL 2x com sombra macia e reticências se
  passar da coluna (antes dois textos deslocados 1 px,
  borrado de perto). Pílula da dica virou vidro fosco com
  largura medida no texto de verdade — antes a largura era
  chute e o texto vazava dos dois lados — e desceu pra
  encostar na Dock sem cobrir o nome de ícone na última
  fileira (cobria o da Galeria). Passar o mouse acende
  placa de vidro atrás do ícone+nome com mãozinha;
  arrastar levanta o ícone (100 px, sombra forte) e soltar
  volta ao normal salvando a posição. Caches de ícone/
  nome/papel de parede: redesenhar não relê nem
  redimensiona tudo de novo (leve pro Core 2 Duo/UTM SE).
  Só visual, nenhuma função nova. Testado clicando/
  arrastando de verdade (Xvfb 1920x1200, relógio real
  04:42 antes / 04:46–04:48 depois): grade completa,
  hover na Calculadora e em Configurações, arrastar o
  Relógio e soltar (posição salva no json), menu do botão
  direito em Arquivos; zoom/crop conferido. Foto HQ
  1920x1200 em hidden_files/
  computador-retro-inicio-polimento.png (+inicio-antes-*.png,
  inicio-depois-*.png, zoom-inicio-*.png,
  teste-tela-inicial-polimento.py). Não testado no
  Core 2 Duo/UTM SE real. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir
  (menus 03:01, Ilha 03:32, janelas 04:07, Dock 04:17,
  Spotlight 04:25, Tela de Início 04:48).

- **Polimento visual: Spotlight alinhado**
  (2026-12-25 04:25, ordem dele 02:27: só polimento
  visual): margem única do cartão (32 até a direita
  menos 32) pra chips de filtro, caixa de seleção/hover,
  divisores e rodapé — antes a seleção era mais larga
  que todo o resto, o último chip passava da margem e
  o rodapé começava noutra linha. Chips agora cabem na
  margem mesmo com contador de dois dígitos (respiro
  encolhe sozinho se precisar), contador menor e
  apagado, filtro com zero mais apagado ainda, e o
  vidro do chip não escolhido ficou visível (antes era
  só contorno). Seleção em vidro azul mais claro no
  topo com contorno mais presente, raio 16; hover mais
  visível. Contador da seção virou cápsula de vidro na
  margem direita (antes número solto). Ícones da
  direita (lupa-estrela, microfone, seta de retorno)
  todos no mesmo centro. Botão de limpar da pílula em
  vidro (antes disco cinza chapado). Bug do caminho:
  sem cursor definido o ponteiro virava o X do X11
  sobre a pílula — agora cursor de texto na pílula,
  mãozinha no item e seta no resto. Distorção Liquid
  Glass do Spotlight, fundinho branco e reflexo médio
  mantidos; só visual, nenhuma função nova. Testado
  clicando/digitando de verdade (Xvfb 1920x1200,
  relógio real 04:21 antes / 04:24–04:25 depois):
  vazio com Sugestões/Atalhos, busca "not" com filtros,
  seta, Tab trocando filtro, conta 125 + 375 = 500,
  busca "a" com hover, apagar voltando ao vazio e Esc
  fechando; zoom/crop conferido. Foto HQ 1920x1200 em
  hidden_files/computador-retro-spotlight-polimento.png
  (+spotlight-antes-*.png, spotlight-depois-*.png,
  zoom-spotlight-*.png, teste-spotlight-polimento.py).
  Não testado no Core 2 Duo/UTM SE real. Só local,
  nada GitHub/Drive. Próxima rodada: só polimento
  visual, sem repetir (menus 03:01, Ilha 03:32,
  janelas 04:07, Dock 04:17, Spotlight 04:25).

- **Polimento visual: Dock, ícones e rótulo de vidro**
  (2026-12-25 04:17, ordem dele 02:27: só polimento
  visual): a ampliação ao passar o mouse ia a 97 px
  ancorada na base e o topo do ícone cortava reto na
  borda da Dock (visto no Gmail da foto das 04:14) —
  agora teto de 90 px com centro vertical fixo no meio
  da pílula (respiro 21 em cima e embaixo no tamanho
  normal; antes 23/19), cresce pros dois lados sem
  sair do vidro. Rótulo do nome deixou de ser caixa
  escura quadrada com risquinho claro solto: pílula de
  vidro fosco PIL 3x com cache, raio 12 recortado de
  verdade (máscara ainda escondida, mesma lição das
  janelas), respiro igual dos dois lados, e só redesenha
  quando troca de ícone. Ícones ganharam sombra suave
  dentro da própria imagem, proporção original sem
  esticar pra quadrado, e ícone faltando vira fundinho
  branco com desenho (cesto na Lixeira, janelinha nos
  outros) — nunca mais a inicial do nome. Separador da
  Lixeira na altura dos ícones, pontas redondas.
  Filete do aro baixou um pouco (a faixa de cima
  estourava branca) e entrou fio de contorno de 1 px
  claro em cima/escuro embaixo definindo a pílula sem
  sombra-laje. Bugs do caminho: trava de instância com
  pid velho reusado por outro programa barrava a Dock
  pra sempre (agora confere se o processo é outra Dock)
  e o mouse redesenhava a Dock inteira a cada pixel
  (quantizado em 4 px, tamanhos pares no cache — leve
  pro Core 2 Duo/UTM SE). Fundinho branco e Liquid
  Glass da Dock mantidos, tamanho/formato que ele pediu
  (25% maior, um pouco mais quadrada) intactos. Só
  visual: nenhum comando, ajuste ou função nova.
  Testado clicando de verdade (Xvfb 1920x1200, relógio
  real 04:14 antes / 04:17 depois): Dock completa com
  Galeria+Lixeira, hover no centro/pontas/Lixeira com
  rótulo, clique abrindo a Calculadora de verdade,
  Dock escondendo com app aberto e voltando com o
  mouse embaixo; zoom/crop conferido (ampliação sem
  corte, rótulo, separador). Foto HQ 1920x1200 em
  hidden_files/computador-retro-dock-polimento.png
  (+dock-antes-*.png, dock-depois-*.png,
  zoom-dock-antes-*.png, zoom-dock-depois-*.png,
  teste-dock-polimento.py). Não testado no Core 2
  Duo/UTM SE real. Só local, nada GitHub/Drive.
  Próxima rodada: só polimento visual, sem repetir
  (menus 03:01, Ilha 03:32, janelas 04:07, Dock 04:17).

- **Polimento visual: curvatura das janelas, sombra e
  semáforo** (2026-12-25 04:07, ordem dele 02:27: só
  polimento visual): a sombra da janela deixou de ser uma
  laje única azul-marinho (#0b1526, alpha 0.14, deslocada
  6 px, borda dura) — sem compositor o alpha era ignorado e
  ela virava bloco sólido embaixo da janela, o mesmo bug
  corrigido nos menus/barra; agora são três camadas suaves
  expandidas (raio proporcional) só com compositor, e sem
  compositor vai só um fio de contorno de 1 px
  cinza-azulado atrás, definindo a borda sobre a aurora sem
  laje escura, acompanhando mover/redimensionar/minimizar/
  restaurar/fechar sem fantasma. Curvatura numa escala só:
  janela principal 28, janela estreita (menos de 560 de
  largura) no máximo 24, diálogo 22 — antes era 30/28/36
  (Calculadora)/40 (playground)/34 (painel do Foco, agora
  28)/36 (padrão do recorte); quem pede raio maior numa
  janela estreita cai pra escala no código compartilhado,
  sem mudar geometria externa de janela nenhuma. Semáforo
  redesenhado em PIL 4x com cache (mesma geometria de
  canvas): círculo antialiased, anel no tom escuro da
  própria cor (saiu o contorno cinza igual nos três),
  símbolos ×/−/+ como traço centrado do mesmo peso (antes
  fonte, desalinhados e de tamanhos diferentes), os três
  na mesma linha de base, hover mostrando símbolo nos três,
  apertado escurecendo e botão sem ação cinza mantidos, sem
  gloss velho. Pílula de minimizar estava quadrada na foto:
  agora arredondada de verdade, respiro simétrico e
  pontinho amarelo. Bugs do caminho: recorte XShape
  reaplicado ainda com a janela escondida no
  remapear/restaurar (recortar depois de mapear não pegava
  e o canto virava triângulo cinza depois do zoom), fade
  do diálogo só com compositor, raio inteiro igual no
  desenho e na máscara. Limite honesto: XShape é máscara de
  1 bit, sem antialiasing — o fio de contorno suaviza o
  contraste, mas o canto continua serrilhado de perto; sem
  compositor, canto de janela que ficou coberta pode guardar
  resíduo de pintura até redesenhar. Só visual: nenhum
  comando, ajuste ou função nova; fundinho branco e Liquid
  Glass onde estava. Testado clicando de verdade (Xvfb
  1920x1200, relógio real 03:57 antes / 04:07 depois):
  Ajustes + Lembretes + diálogo reais com barra e Ilha
  fechada, hover no semáforo com símbolos, arrastar pelo
  topo com a sombra junto, redimensionar pelas bordas
  mantendo o canto recortado, minimizar virando pílula e
  clicando restaurando, zoom verde alternando e voltando,
  diálogo fechando no Cancelar, fechar no vermelho sem
  sombra fantasma; zoom/crop conferido (semáforo, canto
  superior/inferior, diálogo, pílula). Foto HQ 1920x1200 em
  hidden_files/computador-retro-janelas-polimento.png
  (+janelas-antes-*.png, janelas-depois-*.png,
  zoom-janelas-antes-*.png, zoom-janelas-depois-*.png,
  teste-janelas-polimento.py). Não testado no Core 2
  Duo/UTM SE real nem com compositor de verdade (camadas
  suaves só conferidas no código). Só local, nada
  GitHub/Drive. Próxima rodada: só polimento visual, sem
  repetir.

- **Polimento visual: Ilha Dinâmica**
  (2026-12-25 03:32, ordem dele 02:27: só polimento
  visual): a Ilha ganhou fio de luz delicado no topo
  (contorno branco fraco sumindo pra baixo, tudo dentro
  do recorte XShape, sem laje quadrada sem compositor;
  fechada segue menor, preta lisa, sem câmera e sem
  relógio), margem única de 20 dos dois lados em todos
  os estados expandidos (antes a capa ficava a 18 e cada
  valor à direita a 22, 28 ou 32 conforme o estado),
  capa com degrade mais manso, contorno menos claro e
  raio proporcional ao lado (54→14, 42→11, 24→6), ícone
  desenhado escalando junto com a capa (o alto-falante
  do HUD de volume encostava nas bordas da capa menor),
  "agora" alinhado pelo topo com o título, anel do
  timer/cronômetro sem o calombo do ponto da ponta,
  barra de volume/brilho em cápsula lisa e mais grossa
  (saíram os risquinhos de segmento), equalizador mais
  fino, chevron da atualização dentro de um disco de
  vidro (Liquid Glass só neste controle da Ilha, sem
  voltar o efeito pro sistema todo), progresso com a
  conta limpa até a margem de 20, e a pílula compacta
  alinhada (capinha, equalizador, contagem e ícone do
  Foco maior, margens casando dos dois lados). Fundo e
  capa ganharam cache de imagem (a música redesenha
  8x/s sem refazer degrade de 216 linhas), leve pro
  Core 2 Duo/UTM SE. Bugs visuais do caminho: raio do
  desenho agora é o mesmo inteiro da máscara XShape e
  o fundo preenche 2 px além dela (a borda virava
  pontilhado no canto superior esquerdo), máscara
  constante no tamanho alvo durante a expansão, e o
  alpha da barra superior só liga com compositor
  (mesma regra dos menus de vidro). Só visual: nenhum
  comando, ajuste ou função nova; tamanho/posição/
  desativar dos Ajustes continuam valendo. Testado
  clicando de verdade (Xvfb 1920x1200, relógio real
  03:32–03:33): fechada, notificação expandida e
  recolhida no clique, música expandida/compacta,
  timer expandido e compacto com música e Foco
  dividindo a pílula, Foco Trabalho expandido, bateria
  82%, HUD de volume recolhendo sozinho, progresso
  AirDrop 45%, atualização com o disco de vidro, Muse
  pensando, botão direito abrindo o menu de vidro e
  Esc fechando; zoom/crop conferido em todos os
  estados (canto, margens, anel, barra). Foto HQ
  1920x1200 em hidden_files/computador-retro-ilha-polimento.png
  (+ilha-antes-*.png, ilha-final2-*.png,
  zoom-ilha-antes-*.png, zoom-ilha-final2-*.png).
  Não testado no Core 2 Duo/UTM SE real. Só local,
  nada GitHub/Drive. Próxima rodada: só polimento
  visual, sem repetir.

- **Polimento visual: menus Liquid Glass + barra com ícones**
  (2026-12-25 03:01, nova ordem dele 02:27: "Faça apenas
  polimento visual como ilha dinâmica, alinhamento, correção
  de bugs, curvatura das janelas, ícones corretos, botões e
  menus Liquid Glass e etc"): todo menu do sistema deixou de
  ser o tk.Menu cru (caixa branca quadrada, hover azul colado
  nas bordas, separador de ponta a ponta) e virou cartão de
  vidro desenhado em PIL 3x (`MenuVidro` em `apps/macbook.py`,
  instalado pelo `tema_tk` como tk.Menu do processo, então
  barra, Ajustes, Calendário, Notas, Lembretes, Relógio,
  Calculadora, Terminal, Atalhos, Ilha e Tela de Início
  nascem de vidro sem mudar comando nenhum): cantos recortados
  de verdade (XShape, raio 16), gradiente fosco claro/escuro,
  fio de luz no topo, sombra suave em camadas só quando há
  compositor (sem ele o alpha virava laje escura quadrada —
  bug visto e corrigido na foto), item aceso em pílula
  recuada na cor de destaque dos Ajustes (não mais o vermelho
  do Calendário/laranja do Relógio fazendo item comum parecer
  apagar), atalho em cinza à direita, separador recuado,
  submenu com setinha abrindo pro lado (vira se não couber),
  item desligado cinza, destrutivo vermelho, "..." vira "…",
  teclado (setas/Enter/Esc), clique fora fecha. A barra
  superior foi redesenhada em PIL 3x: à direita saíram as
  palavras "Ajustes Wi-Fi Buscar Foco" e entraram ícones
  brancos desenhados (deslizantes, Wi-Fi, lupa, lua do Foco
  com o nome roxo quando ativo), menus da esquerda com pílula
  arredondada recuada no hover/aberto em vez do bloco
  quadrado, relógio na mesma linha de base. Só visual: nenhum
  comando, ajuste ou função nova. Testado clicando de verdade
  (Xvfb 1920x1200, relógio real 02:59–03:01): menu Retrô da
  barra com hover, Esc fechou, botão direito no evento do
  Calendário abriu menu+submenu "Mover para" e clicar
  "Amanhã" moveu o evento de verdade no arquivo, botão
  direito na Ilha e na lateral dos Ajustes abriram o menu de
  vidro; zoom/crop conferido (canto, pílula, ícones). Foto HQ
  1920x1200 em hidden_files/computador-retro-menus-vidro.png
  (+menus-depois-1-retro.png, zoom-barra-depois.png). Só
  local, nada GitHub/Drive. Próxima rodada: só polimento
  visual, sem repetir.

- **Interação PC–iPhone: Calendário do PC no iPhone**
  (2026-12-25 02:45): a página da Ponte ganhou o cartão
  "Calendário do PC" com os próximos eventos de verdade — os
  mesmos `eventos.json` e `calendarios.json` do app
  Calendário, sem cópia nem sincronização fingida, agrupados
  por dia (Hoje/Amanhã/data) com o pontinho da cor e o nome
  de cada calendário. Calendário escondido no PC
  (`visivel=false`) não vai pro iPhone, nem pra escolher ao
  criar. No iPhone dá pra criar evento (título, data e
  calendário entre os que existem e estão visíveis; data no
  passado é recusada com aviso) e apagar com confirmação na
  página. Interruptor próprio "Calendário do PC no iPhone"
  em Ajustes > AirDrop e iPhone, desligado por padrão
  (evento pode ser particular): desligado a página nem
  mostra a lista e o servidor recusa mexer (403), sem parear
  401. Leve pro PC fraco: a vigia de 4 s da página leva só
  os próximos 60 dias, até 100 eventos. Identidade sem
  inventar campo que o app apagaria: impressão do dia e do
  evento inteiro (campos extras incluídos) + ocorrência —
  apagar com chave velha, depois de o evento mudar no PC,
  não apaga outro evento, e duplicado igual mexe só no
  certo; campos extras de eventos sobrevivem e o
  `calendarios.json` nunca é tocado. O caminho de volta é
  vivo dos dois lados: evento criado no PC aparece na página
  aberta sozinho, e o app Calendário aberto no PC passou a
  vigiar `eventos.json`/`calendarios.json` a cada 2 s —
  evento criado/apagado pelo iPhone aparece/some na janela
  sem reabrir (só espera com menu aberto; salvamento próprio
  não redesenha). A Ilha avisa "Do iPhone" ao criar/apagar
  (só ver não avisa), Ajustes ganharam "Último evento pelo
  iPhone" e a janela da Ponte a linha do calendário.
  Testado de verdade (iPhone simulado por HTTP): desligado
  escondeu e deu 403, sem parear 401, escondido/passado/
  longe fora da lista, cor e nome certos, criar vazio/sem
  data/passado barrado, calendário escondido ao criar caiu
  no primeiro visível, chave velha depois de edição no PC
  barrou sem apagar, duplicado só a segunda ocorrência
  apagou, campo extra intacto e `calendarios.json` intacto
  byte a byte; clicando (1920×1200, janelas divididas) o
  iPhone simulado criou "Forma do peixe (veio do iPhone)"
  pra hoje e o app Calendário aberto mostrou sozinho na
  grade e nos Próximos eventos, Ilha avisando "Do iPhone" e
  a janela da Ponte com a linha; apagar pelo iPhone sumiu
  sozinho também; Ajustes com o interruptor verde e o
  último evento. Só o iPhone real prova o cartão no Safari
  dele. Foto HQ 1920×1200 relógio real 02:44 em
  hidden_files/computador-retro-ponte-calendario.png
  (+calendario-2-ajustes.png). Só local, nada GitHub/Drive.
  Próxima rodada: ajustes/funcionalidades e interação
  PC–iPhone sem repetir.

- **Interação PC–iPhone: Notas do PC no iPhone**
  (2026-12-25 02:24): a página da Ponte ganhou o cartão
  "Notas do PC" com as notas de verdade do PC — o mesmo
  `notas.json` do app Notas, sem cópia nem sincronização
  fingida. No iPhone dá pra ver (fixadas primeiro, com pasta,
  data e prévia; Apagadas Recentemente não vão), tocar numa
  nota pra ler e editar o texto inteiro, criar nova na pasta
  escolhida (Notas/Ideias/Trabalho, primeira linha vira o
  título igual ao app), fixar/desafixar e apagar pra Apagadas
  Recentemente por 30 dias. Interruptor próprio "Notas do PC
  no iPhone" em Ajustes > AirDrop e iPhone, desligado por
  padrão (nota pode ser particular): desligado a página nem
  mostra a lista e o servidor recusa mexer (403), sem parear
  401. Leve pro PC fraco: a vigia de 4 s da página leva só
  título e prévia de até 100 notas; o texto inteiro só vai
  quando ele toca numa nota. Se a nota mudar no PC enquanto
  ele edita no iPhone, salvar não passa por cima — a chave
  (impressão do conteúdo + ocorrência, sem inventar campo que
  o app apagaria) não bate e ele é avisado; duplicada igual
  mexe só na certa. Editar o texto pelo iPhone tira a
  formatação de negrito/itálico do PC (as posições não valem
  pro texto novo, dito na própria página), o texto fica
  inteiro e os outros campos da nota sobrevivem. O caminho
  de volta é vivo dos dois lados: nota criada no PC aparece
  na página aberta sozinha, e o app Notas aberto no PC
  passou a vigiar o arquivo a cada 2 s — nota criada/editada
  pelo iPhone aparece na janela sem reabrir (só espera se
  houver edição em curso, folha ou menu aberto; a nota
  aberta que não mudou mantém o cursor). A Ilha avisa "Do
  iPhone" a cada mexida (abrir pra ler não avisa), Ajustes
  ganharam "Última nota pelo iPhone" (e a página passou a
  recarregar sozinha também quando o iPhone mexe em nota ou
  lembrete) e a janela da Ponte a linha das notas. Testado
  de verdade (iPhone simulado por HTTP): desligado escondeu
  e deu 403, sem parear 401, fixada primeiro, apagada fora
  da lista, prévia sem texto inteiro, criou, abriu, chave
  velha depois de edição no PC barrou sem passar por cima,
  editou trocando de pasta, duplicada só a segunda fixou,
  apagou pra Apagadas com o arquivo guardando, campo extra
  e formatação de outra nota intactos; clicando (1920×1200,
  janelas divididas) o iPhone simulado criou "Entregar forma
  do peixe (veio do iPhone)" e editou "Encomendas da semana"
  e o app Notas aberto mostrou os dois sozinho com "Notas
  atualizadas", Ilha avisando e a janela da Ponte com a
  linha; Ajustes com o interruptor verde. Só o iPhone real
  prova o cartão no Safari dele. Foto HQ 1920×1200 relógio
  real 02:18 em hidden_files/computador-retro-ponte-notas.png
  (+notas-2-ajustes.png). Só local, nada GitHub/Drive.
  Próxima rodada: ajustes/funcionalidades e interação
  PC–iPhone sem repetir.

- **Usuários de verdade nos Ajustes**
  (2026-12-25 02:06, pedido dele 01:02: "Ponha tbm usuários, caso
  tiver mais de um nos ajustes"): módulo novo `apps/usuarios.py` e
  seção nova Ajustes > Usuários (a lateral da conta agora mostra o
  nome de quem está usando). Dá pra criar mais de um usuário, cada
  um com nome, avatar desenhado (cor + inicial, ou foto escolhida,
  guardada quadrada na pasta dele) e senha só com números própria;
  renomear, trocar cor/foto e trocar/tirar a senha do usuário
  atual; apagar outro usuário com confirmação (apaga configurações,
  áreas e arquivos dele; o atual e o último não apagam). Trocar de
  usuário nos Ajustes (campo de senha do outro) ou na tela de
  bloqueio/login ("Entrar como", avatar + nome de cada um embaixo
  do teclado numérico) guarda as coisas de quem estava e traz as
  do outro: configurações, áreas de trabalho, notas, lembretes e
  dados dos apps, e as pastas de arquivos (Desktop, Documents,
  Downloads, Pictures, Music, Videos, Projetos) — quem entra só vê
  as dele, e voltar restaura tudo no lugar. A tela de senha passou
  a conferir a senha de verdade (antes qualquer número abria):
  errada mostra "Senha incorreta" e não abre. Senha nunca em texto
  puro: PBKDF2-HMAC-SHA256 com sal por usuário (200 mil rodadas) em
  usuarios.json 0600; o código antigo (sha256 puro no config.json)
  migra pra lá, sai do config e vira PBKDF2 na primeira conferência
  certa; Ajustes > Código de Bloqueio agora define a senha do
  usuário atual. Segurança honesta escrita na própria página: a
  separação é da camada do Retrô, que roda numa conta só do Linux
  (UTM SE e PC) — quem abrir os arquivos do Linux por fora ainda
  enxerga as pastas dos outros; não é criptografia. Junto, o corpo
  das páginas dos Ajustes ganhou rolagem de verdade (rodinha sobre
  o painel principal; a lateral rola separada), porque a página de
  Usuários não cabia na janela e ficava cortada. Testado clicando
  de verdade (Xvfb 1920x1200, relógio real 02:06): criou a usuária
  de teste com avatar rosa e senha, troca com senha errada barrou,
  com a certa entrou sem documentos/lembretes/config do Gustavo,
  bloqueio mostrou os dois, senha errada não abriu, clicar no
  Gustavo + senha dele voltou com arquivo, lembrete e config dele
  no lugar, apagar só apagou na confirmação. Foto HQ 1920x1200 em
  hidden_files/computador-retro-usuarios.png
  (+usuarios-5-bloqueio.png com o "Entrar como"). Só local, nada
  GitHub/Drive. Fila de 25/12 completa; próxima rodada segue
  ajustes/funcionalidades e interação PC-iPhone sem repetir.

- **Áreas de trabalho com Ctrl+T**
  (2026-12-25 01:39, pedido dele 01:02): vigia novo
  `apps/areas_trabalho.py` (libX11 direto, olhada a cada
  0,35 s — leve pro Core 2 Duo 2 GB e UTM SE; autostart +
  pc/abrir + pc/sair + camada protegida do guardião). Ctrl+T
  de qualquer app mostra as áreas numa lateral esquerda
  branca flutuando (fundinho branco, sem emoji): cada área é
  um cartão com a foto do fundo dela, nome e quantos apps
  estão nela. Clicar troca de verdade: as janelas da área
  atual somem sem fechar (sombras e pílulas de minimizado
  vão junto; minimizada volta minimizada), as da outra
  voltam na posição/tamanho salvos, e o papel de parede e a
  configuração dela (aparência, cor de destaque, Ilha, Dock,
  janelas divididas, formato da hora...) voltam junto —
  configuração mexida nos Ajustes fica guardada na área em
  que ele estava. Janela nova pertence à área atual; fechar
  tira da área. Na lateral dá pra criar (nasce vazia, com
  fundo próprio entre os degradês dos Ajustes), renomear
  (campo + Renomear ou Enter) e apagar com confirmação —
  apagar não fecha app, as janelas passam pra área que
  ficar. Sem teclado (PC reserva) abre pelo menu Janela >
  Áreas de Trabalho da barra ou pelo botão em Ajustes >
  Multitarefa e Gestos, onde o recurso também está explicado.
  Trocar de área pausa a divisão automática por uns segundos,
  pra janela restaurada não ser redividida (o Ctrl+T vale até
  no Terminal, onde nova aba continua no botão/menu). Estado
  salvo em areas-trabalho.json (0600): reiniciando, áreas,
  nomes, fundos e configurações continuam, e os apps do
  Computador Retrô de cada área reabrem ao clicar nela, no
  lugar salvo; app de fora (Firefox etc.) não reabre sozinho.
  Junto, a Tela de Início passou a ler o papel de parede do
  config (antes era sempre a aurora, então trocar o fundo
  não aparecia nela) e redesenha sozinha ao trocar de área.
  Testado clicando de verdade (Xvfb 1920x1200, relógio real
  01:39): Notas+Lembretes divididas na Principal, Ctrl+T
  abriu a lateral, Nova área escondeu as duas e nasceu com
  fundo maré azul, renomeou pra Estudos, Calculadora abriu
  só nela, config roxo/escuro guardada nela, clicar na
  Principal restaurou as duas no lugar exato com aurora e
  azul/claro, voltar pra Estudos restaurou a Calculadora no
  lugar com fundo e config dela e só a sombra dela na tela,
  apagar a Estudos não fechou nada (os 3 apps vivos) e
  Ajustes > Multitarefa mostrou texto e botão. Foto HQ
  1920x1200 em hidden_files/computador-retro-areas-trabalho.png
  (+areas-1-lateral.png, areas-2-nova.png, areas-3-ajustes.png).
  Só local, nada GitHub/Drive. Próxima da fila: usuários nos
  Ajustes.

- **Janelas divididas somente ao abrir**
  (2026-12-25 01:09, pedido dele 00:59: "Ponha aquele recurso
  q as janelas se dividem na tela e se redimensionam somente
  ao abrir"): vigia novo `apps/janelas_divididas.py` (libX11
  direto, sem processo filho, olhada a cada 0,35 s — leve pro
  Core 2 Duo 2 GB e UTM SE; autostart + pc/abrir + pc/sair +
  camada protegida do guardião). Abriu janela nova de app com
  2 ou mais abertas, naquele momento todas se dividem: 2 lado
  a lado, 3 em três colunas, 4 em grade 2x2, depois grade
  equilibrada, respiro nas bordas e abaixo da barra/Ilha.
  Depois nada se mexe sozinho: foco, mouse, tempo, fechar uma
  janela ou ajuste manual não redividem; uma janela só não é
  mexida; restaurada da pílula conta como abrir de novo. Tela
  cheia, diálogo, menu, sombra, Ilha, Dock, barra, Spotlight
  e tela inicial fora da divisão. A conta respeita o mínimo/
  máximo que cada janela declara: coluna do Lembretes ganha
  os 640 do mínimo dele, Calculadora (máximo 820 de altura)
  fica centrada na coluna, e o arranjo escolhido é o que
  menos viola os mínimos (4 apps grandes = 2x2 pesado, não 4
  colunas espremidas; quando os mínimos somados não cabem na
  tela, o app grampeia no mínimo e pode sobrepor um pouco —
  limite físico, dito na foto). Interruptor real "Janelas
  divididas ao abrir" em Ajustes > Multitarefa e Gestos,
  ligado por padrão (ele pediu), valendo na hora: desligado
  não divide, religar não mexe nas já abertas, só da próxima
  abertura em diante. Testado de verdade abrindo apps reais
  e medindo posição/tamanho (Xvfb 1920x1200): Notas sozinha
  intacta (1260x780), Lembretes dividiu 938+938, Calculadora
  três colunas 612/640/612 com ela centrada 820, ajuste
  manual 500x700 ficou, fechar a Calculadora não redividiu,
  desligado o Terminal abriu sem dividir, religado nada se
  mexeu, Ajustes abriram e dividiu 2x2 (796/1080) com o
  interruptor verde na foto; sombras acompanharam cada
  janela. Foto HQ 1920x1200 relógio real 01:09 em
  hidden_files/computador-retro-janelas-divididas.png
  (+janelas-1-dividiu-2.png, janelas-2-tres-colunas.png).
  Só local, nada GitHub/Drive. Próxima rodada: ajustes/
  funcionalidades e interação PC–iPhone sem repetir.

- **Interação PC–iPhone: Lembretes do PC no iPhone**
  (2026-12-25 00:51): a página da Ponte ganhou o cartão
  "Lembretes do PC" com os lembretes de verdade do PC — o
  mesmo `lembretes.json` do app Lembretes, sem cópia nem
  sincronização fingida. No iPhone dá pra ver (pendentes
  primeiro, com lista, data relativa, sinalizado e
  prioridade), adicionar novo (texto, lista — incluindo as
  listas criadas no PC — e data/hora opcionais; sem data
  nasce agora, igual ao app do PC), concluir/reabrir no
  círculo e apagar (com confirmação). Interruptor próprio
  "Lembretes do PC no iPhone" em Ajustes > AirDrop e iPhone,
  desligado por padrão (lembrete pode ser particular):
  desligado a página nem mostra a lista e o servidor recusa
  mexer (403), sem parear 401. O caminho de volta é vivo dos
  dois lados: lembrete criado no PC aparece na página aberta
  do iPhone sozinho (vigia de 4 s que já existia), e o app
  Lembretes aberto no PC passou a vigiar o arquivo a cada
  2 s — lembrete criado/concluído/apagado pelo iPhone
  aparece na janela sem reabrir o app (só espera se a folha
  de Detalhes estiver aberta, pra não perder edição em
  curso; salvamento próprio não recarrega). A Ilha avisa
  "Do iPhone" a cada mexida (sem eco pros avisos), Ajustes
  ganharam "Último lembrete pelo iPhone" e a janela da Ponte
  a linha dos lembretes. Identidade do item é a impressão do
  conteúdo + ocorrência, sem inventar campo novo que o app
  apagaria ao salvar: duplicado igual mexe só no certo e
  chave velha não apaga outro. Testado de verdade (iPhone
  simulado por HTTP): desligado escondeu e deu 403, sem
  parear 401, lista real com lista criada/sinalizado/
  prioridade, adicionou com data e sem data, vazio e data
  inválida 400 sem gravar, concluiu/reabriu, duplicado só o
  segundo, apagou e chave velha 400, arquivo final no formato
  exato do app; clicando (1920×1200) o iPhone simulado
  adicionou "Entregar forma do peixe" e concluiu "Comprar
  filamento verde" e o app Lembretes aberto mostrou os dois
  sozinho, Ajustes com o interruptor verde e o último
  lembrete, janela da Ponte com a linha. Só o iPhone real
  prova o cartão no Safari dele. Foto HQ 1920×1200 relógio
  real 00:51 em
  hidden_files/computador-retro-ponte-lembretes.png
  (+lembretes-2-ajustes.png). Só local, nada GitHub/Drive.
  Próxima rodada: interação PC–iPhone.

- **Interação PC–iPhone: avisos do PC no iPhone**
  (2026-12-25 00:27): o aviso que aparece na Ilha Dinâmica
  também cai na página da Ponte — timer/alarme que termina,
  guardião de memória, atualização, bateria e AirDrop
  concluído (não a cada % do progresso), com cartão "Avisos
  do PC", faixa "Aviso do PC" e contador no título quando a
  página está aberta, lista dos últimos 10 com hora e botão
  Limpar avisos. Interruptor próprio "Avisos do PC no
  iPhone" em Ajustes > AirDrop e iPhone, desligado por
  padrão (aviso pode ser particular): desligado não guarda
  nada, ligar não vaza o aviso que já estava na Ilha,
  desligar apaga a lista guardada, e o que veio do próprio
  iPhone não volta como eco (nem música/cronômetro). A
  Ponte vigia o arquivo de evento da Ilha a cada 0,5 s
  (leve pro PC fraco), então o aviso é guardado mesmo com a
  página fechada; sendo sincero, com a página fechada o
  Safari não entrega aviso de endereço local — ele espera
  na lista ao abrir a página/ícone. Ajustes ganharam a
  linha "Último aviso pro iPhone" atualizando sozinha e a
  janela da Ponte a linha dos avisos; a janela ficou um
  pouco mais alta pro rodapé sincero não cortar.
  Testado de verdade (iPhone simulado por HTTP): desligado
  não guardou, sem parear 401, ligar não vazou o aviso
  velho, timer e guardião caíram na lista, eco/música/
  cronômetro filtrados, AirDrop só concluído, limpar
  limpou, desligar apagou a lista (arquivo 600); clicando
  (1920×1200) Ajustes mostraram o interruptor ligado e
  "Último aviso pro iPhone: Timer terminou" e a janela da
  Ponte a linha dos avisos. Só o iPhone real prova a faixa
  no Safari dele. Foto HQ 1920×1200 relógio real 00:27 em
  hidden_files/computador-retro-ponte-avisos.png.
  Só local, nada GitHub/Drive. Próxima rodada: interação
  PC–iPhone.

- **Interação PC–iPhone: ver a tela do PC no iPhone**
  (2026-12-25 00:04): o controle deixou de ser cego. A página
  da ponte ganhou o cartão "Tela do PC": foto leve da tela
  (JPEG de no máximo 960 px de largura, cache de 0,8 s no PC)
  atualizando a cada 2 s, com botão Pausar e pausa sozinha
  quando a página sai da frente. Interruptor próprio "Ver a
  tela do PC no iPhone" em Ajustes > AirDrop e iPhone,
  desligado por padrão (parear pra mandar foto não ganha a
  tela junto); a Ilha avisa quando a tela começa a ser vista,
  a janela da Ponte e os Ajustes mostram aparelho e hora, e
  a foto da tela nunca fica gravada. Com o teclado e mouse
  também ligados, tocar na foto clica naquele ponto do PC
  (a fração do toque vira o ponto real da tela). Janela da
  Ponte ficou um pouco mais alta pra linha nova não cortar.
  Testado de verdade (Xvfb + iPhone simulado por HTTP):
  desligada 403, sem parear 401, ligada devolveu JPEG de
  16 KB (960×600 de uma tela 1280×800, botão vermelho do app
  alvo visível no pixel certo), cache rápido, toque na foto
  clicou no botão de verdade, toque fora 400, controle
  desligado 403 sem clicar; clicando (1920×1200) Ajustes
  mostraram o interruptor ligado e "Tela vista pelo iPhone"
  e a janela da Ponte a linha da tela. Só o iPhone real prova
  a foto atualizando no Safari dele. Foto HQ 1920×1200
  relógio real 00:04 em
  hidden_files/computador-retro-ponte-tela.png.
  Só local, nada GitHub/Drive. Próxima rodada: interação
  PC–iPhone.

## Não publicado (local) — 2026-12-24

- **Interação PC–iPhone: iPhone vira teclado e mouse do PC**
  (2026-12-24 23:48): a página da ponte ganhou o cartão
  "Teclado e mouse do PC" — touchpad (arrastar move, toque
  clica), clicar/duplo/direito/rolar, campo pra escrever no
  iPhone e mandar digitar no PC, e teclas Enter/Apagar/Tab/
  Esc/setas/Copiar/Colar/Desfazer/Selecionar tudo/Salvar.
  Pensado pro PC reserva sem teclado. Segurança: interruptor
  próprio "Teclado e mouse do iPhone" em Ajustes > AirDrop e
  iPhone, desligado por padrão (parear pra mandar foto não
  ganha o teclado junto); só aparelho pareado, teclas numa
  lista fechada, o texto digitado nunca fica gravado (o
  registro diz só "digitou N caracteres", aparelho e hora, na
  janela da Ponte e nos Ajustes) e a Ilha avisa quando o
  controle começa. Ligar/desligar nos Ajustes aparece na
  página aberta do iPhone sozinho, sem atualizar. Executa
  com xdotool (já estava no setup e no instalador do PC);
  sem xdotool/display, responde que não foi, sem fingir.
  Acento: digitar instantâneo derrubava "á/ç", então com
  acento digita a 12 ms por caractere e sai certinho.
  Testado de verdade (Xvfb + xdotool + iPhone simulado por
  HTTP): desligado 403, sem parear 401, digitou "Olá Gustavo,
  encomenda pronta!" com acento num app aberto, Enter e
  segunda linha, tecla fora da lista 400, touchpad moveu o
  mouse e clicou num botão de verdade, estado sem o texto
  digitado; clicando (1920x1200) Ajustes mostraram o
  interruptor ligado e "Último controle pelo iPhone" e a
  janela da Ponte a linha do controle. Só o iPhone real prova
  o touchpad no Safari dele. Foto HQ 1920x1200 relógio real
  23:48 em hidden_files/computador-retro-ponte-controle.png.
  Só local, nada GitHub/Drive. Próxima rodada: interação
  PC–iPhone.

- **Interação PC–iPhone: caixa viva + confirmação de download**
  (2026-12-24 23:28): o caminho PC→iPhone deixou de ser
  "atualiza a página pra ver". Arquivo que o PC deixa em
  Downloads/Para o iPhone (ou pelo botão Enviar arquivo da
  janela da Ponte) aparece sozinho na página aberta do iPhone
  em até 4 s, com faixa "Chegou do PC" e contador no título;
  texto copiado no PC vai pelo botão novo "Texto copiado" da
  janela e aparece na página pra copiar lá (antes o iPhone
  tinha que pedir). E quando o iPhone baixa um arquivo
  inteiro, o PC confirma: janela da Ponte mostra "Baixado no
  iPhone: nome (aparelho, hora)" e Ajustes > AirDrop e iPhone
  ganha a linha "Último download no iPhone" atualizando
  sozinha. Download cortado no meio não confirma nada.
  De quebra, corrigido bug dos Ajustes: recarregar a página
  automaticamente apagava as linhas desenhadas (cache de
  imagens limpava foto em uso); agora a página remontada
  pinta inteira. Testado: HTTP de verdade com iPhone
  simulado (arquivo novo no canal vivo, download cortado de
  30 MB sem confirmar, download inteiro confirmando com
  aparelho/hora, texto empurrado, sem admin 403) e clicando
  (Xvfb 1920x1200) janela + Ajustes mostraram a confirmação.
  Só o iPhone real prova a faixa aparecendo no Safari dele.
  Foto HQ 1920x1200 relógio real 23:28 em
  hidden_files/computador-retro-ponte-caixa-viva.png.
  Só local, nada GitHub/Drive. Próxima rodada: interação
  PC–iPhone.

- **Interação PC–iPhone: endereço fixo ponte-retro.local**
  (2026-12-24 23:11): o ícone da ponte na Tela de Início
  guardava o IP do dia do pareamento e morria quando o
  roteador trocava o IP do PC. Agora, com a ponte ligada, o
  PC anuncia o nome fixo ponte-retro.local na rede (mDNS/
  Bonjour próprio em Python puro dentro de
  apps/ponte_iphone.py, sem biblioteca: responde pergunta
  unicast e multicast do iPhone com o IP atual, anuncia ao
  ligar, manda adeus TTL 0 ao desligar, reanuncia se o IP
  trocar; leve, um socket UDP que só acorda quando perguntam).
  A página da ponte ganhou o botão "Abrir pelo endereço fixo"
  ensinando parear uma vez lá e adicionar o ícone dali; a
  janela da Ponte e Ajustes > AirDrop e iPhone mostram o
  endereço fixo — ou "indisponível nesta rede" quando o
  anúncio não sai, sem fingir (o QR pelo IP segue valendo).
  De quebra, parear digitando o código também lembra por
  180 dias (o cookie era de 1 dia nesse caminho). Testado:
  perguntas iguais às do iPhone por socket simulado
  responderam ponte-retro.local com o IP certo (unicast e
  multicast, nome errado em silêncio, adeus TTL 0), HTTP de
  verdade pareou com cookie de 180 dias e a página traz o
  link fixo; clicando (Xvfb 1920x1200) o iPhone simulado
  pareou, enviou a foto e os Ajustes mostraram a linha nova.
  Sendo sincero: a máquina de teste bloqueia UDP, então nela
  o endereço fixo aparece indisponível; só o Wi-Fi de casa
  com o iPhone real prova o nome resolvendo lá. Core 2 Duo/
  UTM SE não medidos. Foto HQ 1920x1200 relógio real 23:11
  em hidden_files/computador-retro-ponte-endereco-fixo.png.
  Só local, nada GitHub/Drive. Próxima rodada: interação
  PC–iPhone.

- **Interação PC–iPhone: aparelho lembrado por 180 dias**
  (2026-12-24 22:52): parear uma vez basta — o cookie do Safari
  dura 180 dias e o PC guarda só o hash do token
  (ponte-aparelhos.json, 0600, até 8 aparelhos, vencido é
  podado), então reiniciar o PC/serviço não pede o código de
  novo. Nome honesto pelo Safari (ex.: iPhone (iOS 26.1); o iOS
  não expõe o modelo). Janela da Ponte e Ajustes > AirDrop e
  iPhone listam os aparelhos lembrados (Ajustes abertos
  atualizam sozinhos por vigia leve dos arquivos de estado) e
  têm Esquecer aparelhos, que revoga na hora; Novo código agora
  troca só o código de entrada, sem deslogar quem já pareou.
  Página da ponte ensina Adicionar à Tela de Início (ícone
  Ponte iPhone abre já pareado; atalho da página local, não é
  app da App Store). Testado: iPhone simulado pareou, serviço
  reiniciou com código novo e o mesmo cookie entrou, novo
  código manteve, esquecer clicando nos Ajustes fez o cookie
  virar 401 e a lista esvaziar, vencido podado. Foto HQ
  1920x1200 relógio real 22:52 em
  hidden_files/computador-retro-ponte-lembrado.png. Só o iPhone
  real prova o ícone na Tela de Início e o cookie guardado no
  Safari dele. Core 2 Duo/UTM SE não medidos. Só local, nada
  GitHub/Drive. Próxima rodada: interação PC–iPhone.

- **Interação PC–iPhone: Ponte iPhone sem aplicativo**
  (2026-12-24 22:43, nova prioridade do Gustavo): o PC mostra
  um QR Code (apps/qr.py, gerador de QR próprio em Python puro,
  modo byte/correção M/versões 1–10, sem biblioteca externa)
  com código de pareamento de 6 dígitos; o iPhone aponta a
  câmera, abre a página da ponte no Safari (mesmo Wi-Fi, sem
  instalar nada) e troca de verdade: fotos/vídeos/arquivos pro
  PC (Downloads/iPhone, transmitidos em pedaços, até 2 GB sem
  encher a RAM), baixar do PC (Downloads/Para o iPhone), área
  de transferência nos dois sentidos, link pra abrir no PC e
  link do PC pra tocar no iPhone, aviso na Ilha Dinâmica.
  Janela própria no fundinho branco (QR, código, pílula
  "iPhone conectado agora", recebidos, enviar arquivo/link,
  novo código que desconecta todo mundo) e cartão novo em
  Ajustes > AirDrop e iPhone (seção renomeada) com interruptor
  valendo na hora, endereço e código reais. Código errado não
  pareia, 10 erros bloqueiam por 1 minuto, download não sai da
  pasta compartilhada. Autostart + pc/abrir + pc/sair +
  protegido no guardião; desligada nos Ajustes, não sobe.
  Sendo sincero na tela: não é AirDrop/Handoff (fechados) — é
  página local no Wi-Fi; no UTM SE a rede da VM em geral não
  deixa o iPhone alcançar (lá segue o LocalSend). Testado de
  verdade local: QR decodificado por caminho separado
  (síndromes Reed-Solomon zero, versões 1/3/6/10); "iPhone"
  simulado pareou, enviou 300 KB intactos + duplicado virou
  " (2)", baixou, travessia barrada, texto/link/aviso ok,
  novo código desconectou; clicando (Xvfb 1920x1200) o
  interruptor dos Ajustes desligou e religou o serviço e a
  foto enviada apareceu na janela e na Ilha. Fotos HQ
  1920x1200 relógio real 22:39–22:43 em
  hidden_files/computador-retro-ponte-iphone.png e
  ponte-1-janela-e-ajustes.png. O que só o iPhone real dele
  prova: câmera lendo o QR e Safari no Wi-Fi de casa (aqui o
  endereço era o da máquina de teste). Core 2 Duo/UTM SE não
  medidos. Só local, nada GitHub/Drive. Próxima rodada:
  interação PC–iPhone.

- **Ajustes/funcionalidades: Biblioteca de Apps valendo**
  (2026-12-24 22:24): o interruptor de Ajustes > Tela de
  Início > Biblioteca de Apps só salvava no config.json — o
  ícone continuava na Dock e a Biblioteca abria do mesmo
  jeito. Agora apps/biblioteca_ajustes.py lê o interruptor
  (cache pelo mtime) e ele vale de verdade: desligado, o
  ícone sai da Dock na hora (a Dock percebe a mudança e
  reinicia, vale também pra lista do plank) e tentar abrir
  a Biblioteca — pela Dock, menu, agente ou atalho, todos
  passam por app_biblioteca — mostra um aviso no fundinho
  branco com "Religar e abrir a Biblioteca" e "Fechar",
  sem fingir que abriu. Religar pelo aviso abre a
  Biblioteca em tela cheia, o ícone volta pra Dock e o
  interruptor nos Ajustes já abertos vira ligado sozinho
  (vigia de 1,2 s). Descrição nova no interruptor
  explicando isso. Testado clicando de verdade (Xvfb
  1920x1200): clique desligou (biblioteca_apps=False) e o
  ícone sumiu da Dock; abrir desligada mostrou o aviso;
  clique em religar (biblioteca_apps=True) abriu a
  Biblioteca; Esc e o ícone estava de volta com o
  interruptor ligado nos Ajustes. Fotos HQ 1920x1200
  relógio real 22:24–22:26 em
  hidden_files/computador-retro-biblioteca-ajustes.png e
  biblioteca-ajustes-1/3/5. Core 2 Duo real e UTM SE não
  medidos. Só local, nada GitHub/Drive. Próxima rodada:
  ajustes e funcionalidades.

- **Ajustes/funcionalidades: Mostrar Apps/Arquivos na Busca
  valendo no Spotlight** (2026-12-24 22:10): os dois
  interruptores de Ajustes > Busca só salvavam no config.json
  e o Spotlight mostrava tudo do mesmo jeito. Agora
  apps/busca_ajustes.py lê os interruptores (cache pelo mtime
  do config, sem abrir arquivo a cada tecla) e o Spotlight
  obedece: Apps desligado some com Aplicativos, Meus Apps,
  Launcher e a grade inicial de apps; Arquivos desligado
  some com os arquivos e nem procura no disco (mais leve no
  Core 2 Duo/UTM SE); o grupo desligado sai também da barra
  de filtros/contadores, e se era o filtro atual volta pra
  Tudo. Descrições novas nos interruptores explicando isso.
  Testado clicando de verdade (Xvfb 1920x1200, arquivo
  notas-da-familia.txt casando com o app Notas na mesma
  busca "notas"): Apps desligado pelo clique
  (busca_apps=False) → Tudo 2, Arquivos 1, sem filtro Apps,
  app Notas ausente, grade inicial sem apps; Apps ligado +
  Arquivos desligado pelo clique (busca_arquivos=False) →
  Tudo 2, Apps 1 (Notas), sem filtro Arquivos, arquivo
  ausente. Fotos HQ 1920x1200 relógio real 22:10 em
  hidden_files/computador-retro-busca-ajustes.png e
  busca-ajustes-2-sem-apps.png. Core 2 Duo real e UTM SE não
  medidos. Só local, nada GitHub/Drive. Próxima rodada:
  ajustes e funcionalidades.

- **Ajustes/funcionalidades: bloqueio automático de verdade**
  (2026-12-24 22:04, novo foco do Gustavo; fundinho branco
  conferido no cartão): Ajustes > Tela e Brilho > Bloqueio
  (Nunca/2/5/15 minutos) só salvava a escolha no config.json e
  nada bloqueava. Agora apps/bloqueio_automatico.py é o vigia:
  lê o tempo sem mouse/teclado direto do X
  (XScreenSaverQueryInfo via ctypes, sem processo externo),
  uma olhada a cada 5 s (30 s desligado, leve pro Core 2 Duo/
  UTM SE), instância única por flock, e ao passar do limite
  abre a tela de bloqueio (a mesma do menu, com senha). Depois
  de bloquear só rearma quando o contador de inatividade zera
  (atividade de verdade), então fechar sem mexer não reabre em
  loop. Clicar num tempo nos Ajustes sobe o vigia na hora;
  botão novo "Bloquear agora" na mesma tela. Ligado no login
  (autostart bloqueio-automatico.desktop), no
  pc/abrir-computador-retro.sh, fora no pc/sair-… e protegido
  no guardião (camada do sistema). Testado clicando de verdade
  (Xvfb 1920x1200): clique em "2 minutos" salvou
  bloqueio_auto=2 e o vigia subiu; vigia de teste de 3 s sem
  mexer abriu a tela de bloqueio, fechando sem atividade não
  reabriu em 4,5 s, mexendo o mouse e parando bloqueou de
  novo. Foto HQ 1920x1200 relógio real 22:04 em
  hidden_files/computador-retro-bloqueio-auto.png. Core 2 Duo
  real e UTM SE não medidos. Só local, nada GitHub/Drive.
  Próxima rodada: ajustes e funcionalidades.

- **Guardião: maior parado comprime, nunca
  fecha** (2026-12-24 21:52, só exe/desempenho; fundinho
  branco conferido na Dock da foto): maior parado
  (categoria 6, ocioso ≥ 60 s e RSS ≥ 150 MB, ainda não
  parado de verdade) era o último fechável com estado do
  usuário — marca OOM 400 e, com a compressão falhando,
  o maior de 165 MB fechou junto do cache no pico
  simulado de 94,9% (1 GB), contador de estado preso no
  1, uso 75,1%; comprimindo no extremo, congelava
  (SIGSTOP) um app largado há só 1 min, contador preso
  no 2. Agora ele é "só comprime" igual ao app parado,
  mantendo a categoria 6 (último da fila): só a página
  (esperando, sem SIGSTOP: se acordar, toca na página e
  ela volta do zram), nunca fecha, sem marca OOM; leve
  de peso próprio entra em conjunto no fim da fila
  também só-comprime; filho maior parado segura o pai
  comum e comprime junto do pai só-comprime. Medido
  depois, mesmo pico: OOM 400→0, aperto igual (cache +
  suspenso, uso 87,0%, maior intocado); extremo
  comprimiu só a página sem congelar (contador 2→3
  comprimido), uso 84,4%; RAM caiu, registro limpo em
  0,1 s, contador 4 e suspenso seguiu suspenso;
  compressão falhando, só o cache fechou e maior e
  suspenso seguiram vivos (contador 3→4). Regressão:
  suspenso igual (95,0%→87,1%, fg 4→7). Fechar sobrou
  pra cache/Wine ocioso, que não têm estado do usuário.
  Foto HQ 1920x1200 relógio real 21:52 em
  hidden_files/computador-retro-guardiao-maior-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: processo suspenso comprime, nunca
  fecha** (2026-12-24 21:32, só exe/desempenho; fundinho
  branco conferido na Dock da foto): processo suspenso
  (categoria 5, Ctrl-Z/kill -STOP, RSS ≥ 80 MB) era o
  fechável que sobrava com estado — marca OOM 450 e,
  com a compressão falhando, o suspenso de 79 MB fechou
  junto do cache no pico simulado de 95,0% (1 GB),
  contador preso no 4, uso 83,7%; comprimindo, a RAM
  cair mandava SIGCONT e desfazia a suspensão dele
  (contador 4→8 sem fg, suspenso pequeno acordava
  junto). Agora ele é "só comprime" igual ao app parado,
  mantendo a categoria 5: nunca fecha, sem marca OOM, e
  o registro guarda quem já estava suspenso
  (ja_suspensos, família inteira) — descomprimir pela
  RAM, sair do guardião, vigia, --descomprimir-todos e
  rollback de compressão que falhou limpam o registro
  sem SIGCONT nele: continua suspenso do mesmo ponto
  até o fg do usuário; filho suspenso segura o pai comum
  e comprime junto do pai só-comprime sem acordar na
  volta; mandar fechar (SIGTERM pendente) continua
  acordando pra fechar. Medido depois, mesmo pico:
  comprimiu cache + suspenso, uso 87,1%, OOM 450→0;
  extremo ninguém fechou e outro + pequeno comprimiram
  em conjunto; RAM caiu, registro limpo em 2,3 s,
  suspensos seguiram suspensos (contador 4→4), fg do
  usuário contador 4→7 do mesmo ponto; compressão
  falhando, só o cache fechou e suspenso, outro e
  pequeno seguiram vivos e suspensos (contador 4), uso
  91,6% sem fechar suspenso, fg 4→7. Regressão: aba
  igual (95,0%→87,4%, ninguém morreu). Fechar sobrou pra
  cache/Wine ocioso/maior parado. Foto HQ 1920x1200
  relógio real 21:32 em
  hidden_files/computador-retro-guardiao-suspenso-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: aba pesada parada comprime, nunca
  fecha** (2026-12-24 21:07, só exe/desempenho; fundinho
  branco conferido na Dock da foto): aba pesada parada
  (categoria 3, renderizador do navegador) era o
  fechável que sobrava com estado do usuário — marca
  OOM 550 no kernel e, com a compressão falhando, a
  aba de 74 MB fechou junto do cache no pico simulado
  de 95,0% (1 GB), formulário/scroll se perdeu,
  contador preso no 33, uso 84,2%; comprimindo, ela
  congelava (SIGSTOP no renderizador para
  timer/notificação da página junto). Agora ela é "só
  comprime" igual ao navegador inteiro, mantendo a
  categoria 3 (comprime cedo, antes do app parado):
  só a página (esperando, sem SIGSTOP: timer que
  acorda toca na página e ela volta do zram), nunca
  fecha, sem marca OOM; aba pequena (9 MB, abaixo do
  mínimo de 10 MB da categoria) entra em conjunto no
  fim da fila também só-comprime, em vez de sumir
  dela; filho aba segura o pai comum e comprime junto
  do pai só-comprime. Medido depois, mesmo pico:
  comprimiu cache + aba, uso 87,4%, não congelou
  (contador 46→49 comprimido), OOM 550→0; extremo
  ninguém fechou e a aba pequena comprimiu em
  conjunto; RAM caiu, registro limpo em 0,3 s,
  contador 61→65; compressão falhando, só o cache
  fechou e aba, outro e pequena seguiram vivos
  (contador 46→61), uso 91,6% sem fechar aba.
  Regressão: app parado igual (95,0%→87,4%, ninguém
  morreu). Fechar sobrou pra cache/Wine
  ocioso/suspenso/maior parado. Foto HQ 1920x1200
  relógio real 21:07 em
  hidden_files/computador-retro-guardiao-aba-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: app parado comum comprime, nunca
  fecha** (2026-12-24 20:47, só exe/desempenho; fundinho
  branco conferido na Dock da foto): app parado comum
  (categoria 4, o app da correção "não é para fechar
  app, comprime ele") era o fechável central que
  sobrava — marca OOM 500 no kernel e, com a
  compressão falhando, o app parado de 74 MB fechou
  junto do cache no pico simulado de 95,0% (1 GB),
  contador de estado preso no 32, uso 84,3%. Agora ele
  é "só comprime" igual documento/.exe: congela
  comprimido, nunca fecha, sem marca OOM, volta do
  ponto onde estava quando a RAM cai ou a janela
  reaparece; app pequeno (20 MB, abaixo do mínimo de
  30 MB) entra em conjunto no fim da fila também
  só-comprime, em vez de fechar em conjunto
  (documento/.exe pequeno segue fora). Quem espera
  (mensageiro/servidor/etc.) segue descendo pra
  categoria 6 sem congelar. Medido depois, mesmo
  pico: comprimiu cache + app, uso 87,4%, OOM
  500→0; extremo ninguém fechou e o app pequeno
  seguiu vivo; RAM caiu, registro limpo em 2,2 s,
  contador 32→36 do mesmo ponto; compressão
  falhando, só o cache fechou e app, outro e pequeno
  seguiram vivos (contador 46→61), uso 91,6% sem
  fechar app. Regressão: navegador igual (95,0%→
  87,4%, ninguém morreu). Fechar sobrou pra
  cache/Wine ocioso/aba pesada/suspenso/maior parado.
  Foto HQ 1920x1200 relógio real 20:47 em
  hidden_files/computador-retro-guardiao-app-parado-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: navegador inteiro comprime, nunca
  fecha** (2026-12-24 20:28, só exe/desempenho; fundinho
  branco conferido na Dock da foto): processo principal/
  infra do navegador minimizado era o último recurso
  FECHÁVEL que sobrava — marca OOM 400 no kernel e, com a
  compressão falhando, o Firefox parado de 74 MB fechou
  antes do outro app parado no pico simulado de 95,0%
  (1 GB): cache + Firefox mortos, todas as abas caíram
  junto, contador preso no 32, uso 84,2%; comprimindo,
  ele congelava (SIGSTOP no principal congela aba,
  notificação e sincronização junto). Agora ele é "só
  comprime" igual ao terminal: só a página (esperando,
  sem SIGSTOP: push/sync/download que chega acorda e a
  página volta do zram), nunca fecha, sem marca OOM;
  navegador pequeno (20 MB, abaixo do mínimo de 30 MB)
  entra em conjunto no fim da fila em vez de sumir dela;
  filho navegador principal comprime junto do pai
  só-comprime e segura o pai comum (cache/Wine não
  derruba as abas junto). Medido depois, mesmo pico:
  comprimiu cache + Firefox, uso 87,4%, não congelou
  (contador 46→49 comprimido), OOM 400→0; extremo
  ninguém fechou e o navegador pequeno seguiu vivo; RAM
  caiu, registro limpo em 2,3 s, contador 61→69;
  compressão falhando, cache+outro fecharam no último
  recurso e os dois navegadores seguiram vivos
  (contador 46→61). Regressão: terminal igual (95,0%→
  87,4%, ninguém morreu). Aba pesada parada segue na
  categoria 3, antes do navegador inteiro. Foto HQ
  1920x1200 relógio real 20:28 em
  hidden_files/computador-retro-guardiao-navegador-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: terminal/sessão aberta comprime, nunca
  fecha** (2026-12-24 20:05, só exe/desempenho; fundinho
  branco conferido na Dock da foto): terminal minimizado/
  servidor tmux/screen com sessão aberta (pty mestre) era
  o último recurso FECHÁVEL que restava dos que esperam —
  marca OOM 400 no kernel e, com a compressão falhando, o
  terminal parado de 74 MB fechou antes do outro app
  parado no pico simulado de 95,0% (1 GB): cache +
  terminal mortos, contador preso no 33, uso 84,2%.
  Fechar terminal é derrubar shell, ssh e jobs dentro
  dele. Agora ele é "só comprime" igual à trava: só a
  página (esperando, sem SIGSTOP: a sessão segue aberta
  comprimida e a página volta do zram quando o shell
  acordar), nunca fecha, sem marca OOM; terminal pequeno
  (20 MB, abaixo do mínimo de 30 MB) entra em conjunto
  no fim da fila em vez de sumir dela; filho terminal
  comprime junto do pai só-comprime e segura o pai comum
  (cache/Wine não derruba a sessão junto). Medido depois,
  mesmo pico: comprimiu cache + terminal, uso 87,4%, não
  congelou (contador 46→49 comprimido), OOM 400→0;
  extremo ninguém fechou e o terminal pequeno seguiu
  vivo; RAM caiu, registro limpo em 0,3 s, contador
  61→65; compressão falhando, cache+outro fecharam no
  último recurso e os dois terminais seguiram vivos
  (contador 46→61). Regressão: trava igual (95,0%→87,4%,
  ninguém morreu). pty de verdade no teste (os.openpty).
  Foto HQ 1920x1200 relógio real 20:05 em
  hidden_files/computador-retro-guardiao-terminal-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: arquivo travado (flock) comprime, nunca
  fecha** (2026-12-24 19:45, só exe/desempenho; fundinho
  branco conferido na Dock da foto): cofre de senhas/
  banco local/planilha compartilhada com trava (flock)
  no arquivo de trabalho era o próximo último recurso
  FECHÁVEL — marca OOM 400 no kernel e, com a
  compressão falhando, o cofre parado de 74 MB fechou
  antes do outro app parado no pico simulado de 95,0%
  (1 GB): cache + cofre mortos, contador preso no 33,
  uso 84,3%. Fechar é derrubar o banco aberto no meio.
  Agora ele é "só comprime" igual à montagem: só a
  página (esperando, sem SIGSTOP: a trava segue
  valendo comprimido e quem tenta abrir o arquivo
  espera igual), nunca fecha, sem marca OOM; trava
  pequena (20 MB, abaixo do mínimo de 30 MB) entra em
  conjunto no fim da fila em vez de sumir dela; filho
  com trava comprime junto do pai só-comprime e segura
  o pai comum (cache/Wine não derruba o cofre junto).
  Medido depois, mesmo pico: comprimiu cache + cofre,
  uso 87,4%, não congelou (contador 46→49 comprimido),
  OOM 400→0; extremo ninguém fechou e a trava pequena
  seguiu viva; RAM caiu, registro limpo em 0,2 s,
  contador 61→65; compressão falhando, cache+outro
  fecharam no último recurso e as duas travas seguiram
  vivas (contador 46→61). Regressão: montagem igual
  (95,0%→87,4%, ninguém morreu). flock de verdade no
  teste (fd de leitura, sem fd de escrita). Foto HQ
  1920x1200 relógio real 19:45 em
  hidden_files/computador-retro-guardiao-trava-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: pasta montada (FUSE) aberta comprime, nunca
  fecha** (2026-12-24 19:25, só exe/desempenho; fundinho
  branco conferido na Dock da foto): pasta montada
  (sshfs/rclone/AppImage, /dev/fuse) era o próximo
  último recurso FECHÁVEL — marca OOM 400 no kernel e,
  com a compressão falhando, a montagem parada de 74 MB
  fechou antes do outro app parado no pico simulado de
  95,0% (1 GB): cache + montagem mortos, contador preso
  no 33, uso 84,2%. Fechar montagem é derrubar a pasta
  com arquivo aberto nela virando erro. Agora ela é
  "só comprime" igual à VM: só a página (esperando, sem
  SIGSTOP: o acesso que chega na pasta acorda e a página
  volta do zram), nunca fecha, sem marca OOM; montagem
  pequena (20 MB, abaixo do mínimo de 30 MB) entra em
  conjunto no fim da fila em vez de sumir dela; filho
  montagem comprime junto do pai só-comprime e segura o
  pai comum (cache/Wine não derruba a pasta junto).
  Medido depois, mesmo pico: comprimiu cache + montagem,
  uso 87,4%, não congelou (contador 46→49 comprimida),
  OOM 400→0; extremo ninguém fechou e a montagem pequena
  seguiu viva; RAM caiu, registro limpo em 0,3 s,
  contador 61→65; compressão falhando, cache+outro
  fecharam no último recurso e as duas montagens
  seguiram vivas (contador 46→61). Regressão: VM igual
  (95,0%→87,4%, ninguém morreu). Sem FUSE nesta máquina:
  fd no caminho /dev/fuse simulado no teste. Foto HQ
  1920x1200 relógio real 19:25 em
  hidden_files/computador-retro-guardiao-montagem-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: máquina virtual aberta comprime, nunca
  fecha** (2026-12-24 19:05, só exe/desempenho; fundinho
  branco conferido na Dock da foto): VM (QEMU/KVM,
  VirtualBox, emulador Android) com o convidado ligado
  era o próximo último recurso FECHÁVEL — marca OOM 400
  no kernel e, com a compressão falhando, a VM parada
  de 74 MB fechou antes do outro app parado no pico
  simulado de 95,0% (1 GB): cache + VM mortos, contador
  do convidado preso no 32, uso 84,2%. Fechar VM é
  derrubar o convidado sem desligar, com o trabalho não
  salvo dentro dele. Agora ela é "só comprime" igual à
  VPN: só a página (esperando, sem SIGSTOP: o convidado
  que acorda toca na página e ela volta do zram), nunca
  fecha, sem marca OOM; VM pequena (20 MB, abaixo do
  mínimo de 30 MB) entra em conjunto no fim da fila em
  vez de sumir dela; filho VM comprime junto do pai
  só-comprime e segura o pai comum (cache/Wine não
  derruba o convidado junto). Medido depois, mesmo
  pico: comprimiu cache + VM, uso 87,4%, não congelou
  (contador 46→49 comprimida), OOM 400→0; extremo
  ninguém fechou e a VM pequena seguiu viva; RAM caiu,
  registro limpo em 0,3 s, contador 61→65; compressão
  falhando, cache+outro fecharam no último recurso e
  as duas VM seguiram vivas (contador 46→61).
  Regressão: VPN igual (95,0%→87,4%, ninguém morreu).
  Sem KVM nesta máquina: fd no caminho /dev/kvm
  simulado no teste. Foto HQ 1920x1200 relógio real
  19:05 em
  hidden_files/computador-retro-guardiao-vm-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: VPN/túnel aberto comprime, nunca
  fecha** (2026-12-24 18:46, só exe/desempenho; fundinho
  branco conferido na Dock da foto): VPN (OpenVPN/
  WireGuard/Tailscale) com o túnel aberto era o próximo
  último recurso FECHÁVEL — marca OOM 400 no kernel e,
  com a compressão falhando, a VPN parada de 74 MB
  fechou antes do outro app parado no pico simulado de
  95,0% (1 GB): cache + VPN mortos, contador de estado
  preso no 32, uso 84,3%. Fechar VPN é derrubar a rede
  de todo mundo junto. Agora ela é "só comprime" igual
  à impressora: só a página (esperando, sem SIGSTOP: o
  pacote que chega pelo túnel acorda e a página volta
  do zram), nunca fecha, sem marca OOM; VPN pequena
  (20 MB, abaixo do mínimo de 30 MB) entra em conjunto
  no fim da fila em vez de sumir dela; filho VPN
  comprime junto do pai só-comprime e segura o pai
  comum (cache/Wine não derruba o túnel junto). Medido
  depois, mesmo pico: comprimiu cache + VPN, uso
  87,4%, não congelou (contador 46→49 comprimida),
  OOM 400→0; extremo ninguém fechou e a VPN pequena
  seguiu viva; RAM caiu, registro limpo em 0,2 s,
  contador 61→65; compressão falhando, cache+outro
  fecharam no último recurso e as duas VPN seguiram
  vivas (contador 46→61). Regressão: impressora igual
  (95,0%→87,4%, ninguém morreu). Foto HQ 1920x1200
  relógio real 18:46 em
  hidden_files/computador-retro-guardiao-vpn-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: impressora 3D/serial aberta comprime, nunca
  fecha** (2026-12-24 18:25, só exe/desempenho; fundinho
  branco conferido na Dock da foto): host de impressora
  (Pronterface/OctoPrint) com a serial aberta era o próximo
  último recurso FECHÁVEL — marca OOM 400 no kernel e, com
  a compressão falhando, o host parado de 74 MB fechou
  antes do outro app parado no pico simulado de 95,0%
  (1 GB): cache + impressora mortos, contador da peça
  preso no 32, uso 84,3%. Fechar host é matar a peça da
  encomenda no meio. Agora ele é "só comprime" igual ao
  servidor: só a página (esperando, sem SIGSTOP: o comando
  que chega pela serial acorda e a página volta do zram),
  nunca fecha, sem marca OOM; impressora pequena (20 MB,
  abaixo do mínimo de 30 MB) entra em conjunto no fim da
  fila em vez de sumir dela; filho impressora comprime
  junto do pai só-comprime e segura o pai comum
  (cache/Wine não derruba a peça junto). Medido depois,
  mesmo pico: comprimiu cache + impressora, uso 87,4%,
  não congelou (contador 46→49 comprimido), OOM 400→0;
  extremo ninguém fechou e a impressora pequena seguiu
  viva; RAM caiu, voltou em 2,1 s, registro limpo,
  contador 61→68; compressão falhando, cache+outro
  fecharam no último recurso e as duas impressoras
  seguiram vivas (contador 46→61). Regressão: servidor
  igual (95,2%→87,6%, ninguém morreu). Foto HQ 1920x1200
  relógio real 18:25 em
  hidden_files/computador-retro-guardiao-impressora-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: servidor esperando conexão comprime, nunca
  fecha** (2026-12-24 18:06, só exe/desempenho; fundinho
  branco conferido na Dock da foto): dev server/LocalSend/
  compartilhamento esperando conexão era o próximo último
  recurso FECHÁVEL — marca OOM 400 no kernel e, com a
  compressão falhando, o servidor parado de 75 MB fechou
  antes do outro app parado no pico simulado de 95,2%
  (1 GB): cache + servidor mortos, contador de estado
  preso no 23, uso 84,4%. Fechar servidor é derrubar o
  serviço. Agora ele é "só comprime" igual ao mensageiro:
  só a página (esperando, sem SIGSTOP: a conexão que
  chega acorda e a página volta do zram), nunca fecha,
  sem marca OOM; servidor pequeno (21 MB, abaixo do
  mínimo de 30 MB) entra em conjunto no fim da fila em
  vez de sumir dela; filho servidor comprime junto do
  pai só-comprime e segura o pai comum (cache/Wine não
  derruba quem espera conexão junto). Medido depois,
  mesmo pico: comprimiu cache + servidor, uso 87,6%,
  não congelou (contador 33→35 comprimido), OOM 400→0;
  extremo ninguém fechou e o servidor pequeno seguiu
  vivo; RAM caiu, registro limpo, contador 43→46;
  compressão falhando, cache+outro fecharam no último
  recurso e os dois servidores seguiram vivos
  (contador 33→43). Regressão: mensageiro igual
  (95,0%→87,4%, ninguém morreu). Foto HQ 1920x1200
  relógio real 18:06 em
  hidden_files/computador-retro-guardiao-servidor-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: mensageiro esperando comprime, nunca
  fecha** (2026-12-24 17:47, só exe/desempenho; fundinho
  branco conferido na Dock da foto): Telegram/WhatsApp/
  e-mail/sync esperando era o último recurso FECHÁVEL —
  marca OOM 400 no kernel e, com a compressão falhando,
  o Telegram parado de 74 MB fechou antes do outro app
  parado no pico simulado de 95,0% (1 GB): cache +
  Telegram mortos, contador de estado preso no 32, uso
  84,3%. Fechar mensageiro é parar de receber. Agora ele
  é "só comprime" igual à chamada: só a página
  (esperando, sem SIGSTOP: a mensagem que chega acorda e
  a página volta do zram), nunca fecha, sem marca OOM;
  mensageiro pequeno (WhatsApp de 20 MB, abaixo do
  mínimo de 30 MB) entra em conjunto no fim da fila em
  vez de sumir dela; filho mensageiro comprime junto do
  pai só-comprime. Medido depois, mesmo pico: comprimiu
  cache + Telegram, uso 87,4%, não congelou (contador
  46→49 comprimido), OOM 400→0; extremo forçado
  comprimiu outro + WhatsApp pequeno sem congelar,
  ninguém fechou; RAM caiu, registro limpo, contador
  61→65; compressão falhando, cache+outro fecharam no
  último recurso e Telegram + WhatsApp seguiram vivos
  (contador 46→61). Regressões: captura igual
  (95,0%→87,5%); integração pico 97,6% ninguém morreu.
  Foto HQ 1920x1200 relógio real 17:47 em
  hidden_files/computador-retro-guardiao-mensageiro-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: câmera/microfone parado comprime sem
  congelar nem fechar** (2026-12-24 17:29, só
  exe/desempenho; fundinho branco conferido na Dock da
  foto): chamada/Câmera esquecida com câmera/microfone
  abertos era protegida absoluta e nunca comprimia —
  mesmo furo que o .exe, o Bambu e o não salvo tinham.
  No pico simulado de 95,0% (1 GB), cache + outro app
  comprimiram e a chamada parada de 74 MB seguiu
  ocupando RAM, uso preso em 91,0%. Agora chamada de
  verdade (CPU/IO, visível ou recente) continua
  protegida; parada de verdade, comprime só a página
  (esperando, sem SIGSTOP: congelar derrubaria a
  chamada quando ela voltar; a página volta do zram
  quando o áudio/vídeo tocar nela), nunca fecha, sem
  marca OOM, filho em captura comprime junto sem
  tornar a família imortal. Medido depois, mesmo pico:
  comprimiu cache + chamada, outro app intocado, uso
  87,5%, chamada não congelou (contador 46→49
  comprimida), OOM 0; extremo forçado ninguém fechou;
  RAM caiu, registro limpo, contador 61→65; compressão
  falhando, cache+outro fecharam no último recurso e a
  chamada seguiu viva (46→49). Regressões: não salvo
  comprime igual (95,1%→87,6%); integração pico 97,6%:
  cache+app+documento comprimidos, servidor respondeu,
  RAM caiu todos voltaram, ninguém morreu; câmera
  antiga sem helper: chamada e pai+filho vivos,
  reprodução pausada segue fechando. Foto HQ 1920x1200
  relógio real 17:29 em
  hidden_files/computador-retro-guardiao-captura-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: trabalho não salvo parado comprime sem
  fechar** (2026-12-24 17:10, só exe/desempenho; fundinho
  branco conferido na Dock da foto): editor fora da lista
  de documento com o arquivo aberto pra escrita (ou marca
  de não salvo no título) era protegido absoluto e nunca
  comprimia — mesmo furo que o .exe e o Bambu tinham. No
  pico simulado de 95,1% (1 GB), cache + outro app
  comprimiram e o editor parado de 74 MB seguiu ocupando
  RAM, uso preso em 90,0%. Agora não salvo parado de
  verdade (sem CPU/janela/IO/captura; visível, recente ou
  trabalhando continua protegido) é "só comprime": fora
  da fase de fechar mesmo no extremo, fora da marca OOM,
  filho não salvo comprime junto sem tornar a família
  imortal, e volta quando a RAM cai ou a janela reaparece,
  do ponto onde estava. Medido depois, mesmo pico:
  comprimiu cache + editor, outro app intocado, uso
  87,6%, estado preso (contador 32), OOM 0; extremo
  forçado ninguém fechou; RAM caiu, voltou em 2,2 s,
  contador 32→36, registro limpo; compressão falhando,
  cache+outro fecharam no último recurso e o editor
  seguiu vivo (contador 46→49). Regressões:
  Bambu/documento comprime igual (95,1%→87,6%, clique
  0,20 s); integração do guardião pico 97,6%:
  cache+app+documento não salvo comprimidos, servidor
  respondeu sem congelar, RAM caiu todos voltaram,
  ninguém morreu. Foto HQ 1920x1200 relógio real 17:10 em
  hidden_files/computador-retro-guardiao-nao-salvo-comprime.png.
  Core 2 Duo real não medido. Só local, nada GitHub/Drive.
  Próxima rodada: só exe/desempenho.

- **Guardião: Bambu/documento parado comprime sem fechar,
  acorda no clique** (2026-12-24 16:47, só exe/desempenho;
  fundinho branco conferido na Dock da foto): app de
  documento (Bambu Studio, LibreOffice, GIMP, VS Code...)
  era protegido absoluto e nunca comprimia — mesmo furo
  que o .exe tinha. No pico simulado de 95,1% (1 GB),
  cache + outro app comprimiram e o Bambu parado de 74 MB
  seguiu ocupando RAM, uso preso em 90,0%. Agora documento
  parado de verdade (sem CPU, sem janela; trabalho não
  salvo, visível ou recente continua protegido) é "só
  comprime": fora da fase de fechar mesmo no extremo, fora
  da marca OOM, subprocesso comprime junto sem tornar ele
  imortal, e clicar no Bambu (Biblioteca/Dock/atalho, via
  abridor gerado) acorda o comprimido em vez de segunda
  cópia pesada — com arquivo .stl/.3mf, acorda e lança pra
  o arquivo chegar na instância acordada. Medido depois,
  mesmo pico: comprimiu cache + Bambu, outro app intocado,
  uso 87,6%, estado preso (contador 33), OOM 0; extremo
  forçado ninguém fechou; compressão falhando, cache+outro
  fecharam no último recurso e o Bambu seguiu vivo
  (contador 46→49); clique acordou em 0,17 s, contador
  33→37, zero AppImage novo. Regressões: .exe comprime
  igual (95,2%→87,6%, clique 0,17 s), integração do
  guardião igual (pico 97,6%, documento intocado, ninguém
  morreu). Foto HQ 1920x1200 relógio real 16:47 em
  hidden_files/computador-retro-guardiao-documento-comprime.png.
  Core 2 Duo real não medido. Só local, nada GitHub/Drive.
  Próxima rodada: só exe/desempenho.

- **Guardião: Spotify/Canva/Firefox/jogo comprimido acorda
  no clique** (2026-12-24 16:29, só exe/desempenho; fundinho
  branco conferido na Dock da foto): só app Python e .exe
  acordavam no clique. Spotify/YouTube/Gmail/Maps
  (`abrir-webapp`), Canva, Firefox e RetroArch abriam por
  scripts próprios sem conferir o registro — clicar no app
  comprimido lançava cópia nova com o mesmo perfil, que
  Chromium/Firefox encaminham pra instância congelada: a
  janela nunca aparecia e o estado ficava preso (medido
  antes: contador parado, cópia lançada nos quatro); jogo
  abria 2ª cópia do mesmo jogo, RAM dobrada. Agora
  `abrir-webapp`/`abrir-canva` conferem o perfil
  (`--user-data-dir`), `abrir-firefox`/`abrir-jogo` o
  programa + arquivo, nascimento conferido, aba/infra não
  conta; mesma URL/jogo acorda sem lançar, outra URL no
  mesmo perfil (atalho) ou URL no Firefox acorda e lança
  pra URL chegar na instância acordada, outro jogo abre
  normal com o comprimido guardado, e Games da Dock
  (`abrir-jogo --acordar-ou-abrir`) acorda o emulador
  aberto. Custo no clique comum: test/grep, python só se
  pode ser ele. Medido depois (apps falsos de 74 MB
  congelados): Spotify acordou em 0,06 s (contador 4→8,
  zero Chromium novo, Canva seguiu congelado), Canva
  0,07 s, Firefox 0,06 s, mesmo jogo 0,07 s, Games 0,06 s;
  registro velho não acordou ninguém; clique comum sem
  registro mediana 50 ms. Regressões: clicar app
  comprimido igual (1 instância, contador 14→27), .exe
  comprime igual (95,2%→87,6%, clique 0,17 s), integração
  do guardião igual (pico 97,6%, ninguém morreu). Foto HQ
  1920x1200 relógio real 16:29 em
  hidden_files/computador-retro-guardiao-webapp-acorda.png.
  Core 2 Duo real não medido. Só local, nada GitHub/Drive.
  Próxima rodada: só exe/desempenho.

- **Guardião: .exe parado comprime sem fechar, acorda no
  clique** (2026-12-24 16:09, só exe/desempenho; fundinho
  branco conferido na Dock da foto): .exe/jogo aberto era
  protegido absoluto e nunca comprimia — no pico simulado
  de 95,2% (1 GB), cache + outro app comprimiram e o
  jogo.exe parado de 74 MB seguiu ocupando RAM, uso preso
  em 90,0%. Agora .exe/jogo parado de verdade (sem CPU,
  sem janela, sem captura/IO; trabalhando/visível/recente
  continua protegido) entra na fila como "só comprime":
  fora da fase de fechar mesmo no extremo, fora da marca
  OOM, wineserver compartilhado não congela junto, e
  `abrir-exe` acorda o mesmo .exe comprimido (caminho
  Unix/C:\/Z:\, mesmos argumentos, nascimento conferido)
  em vez de abrir segunda cópia pelo Wine — custo no
  clique comum é um test/grep, python3 só se o nome está
  no registro. Medido depois, mesmo pico: comprimiu
  cache + jogo.exe, outro app intocado, uso 87,6%,
  wineserver livre, estado preso (contador 32), OOM 0;
  extremo forçado ninguém fechou; compressão falhando,
  cache+outro fecharam no último recurso e o jogo seguiu
  vivo (contador 47→50); clique em outro .exe abriu
  normal sem acordar o jogo; clique no mesmo acordou em
  0,16 s, contador 32→36, zero Wine novo. Regressões:
  integração do guardião igual (pico 97,6%, servidor
  responde, documento intocado, ninguém morreu) e clicar
  app comprimido igual (1 instância, 0,06 s). Foto HQ
  1920x1200 relógio real 16:09 em
  hidden_files/computador-retro-guardiao-exe-comprime.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: clicar no app comprimido acorda ele**
  (2026-12-24 15:43, só exe/desempenho; fundinho branco
  conferido na Dock da foto): app comprimido/congelado e
  minimizado não reaparece sozinho na tela, então o
  clique na Dock/Biblioteca/Spotlight caía no abridor e
  abria uma SEGUNDA cópia — medido antes: app de 74 MB
  virou 148 MB em 2 instâncias, original congelado com
  o estado preso (contador parado em 15). Agora
  `apps/abrir_app.py` (caminho único de abertura) confere
  o registro do guardião — mesmo arquivo, mesmos
  argumentos (Arquivos não acorda Lixeira), nascimento
  conferido (pid reaproveitado não acorda ninguém) — e
  acorda o que já está aberto: WILLNEED pelo helper se
  houver, SIGCONT na família, janela pra frente via
  xdotool se der; quem limpa o registro é o guardião
  (acordado por fora, folga de 30 s). Quem espera
  (servidor/mensageiro, não congela) não entra.
  Medido depois: 1 instância, 76 MB, acordou em 0,06 s,
  estado preservado (contador 14→27); outro app abre
  normal sem acordar o congelado; registro velho não
  acorda ninguém; clique comum sem registro custo ~0
  (mediana 51 ms, igual sem a checagem). Regressão:
  integração do guardião igual (pico 97,6%, cache+app
  comprimem, servidor responde, documento intocado,
  RAM caiu e voltou, ninguém morreu). Foto HQ 1920x1200
  relógio real 15:43 em
  hidden_files/computador-retro-guardiao-acordar.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: uma varredura só pra julgar o app**
  (2026-12-24 15:32, só exe/desempenho; fundinho branco
  conferido na foto da rodada anterior e na Dock desta):
  cada prova de arquivo aberto (trabalho, captura,
  ouvindo, serial, túnel, VM, montagem, trava, terminal)
  varria /proc/pid/fd de novo — até 9 varreduras por
  candidato a cada foto no aperto, justo no PC fraco.
  Agora uma varredura (_sinais_fd) responde as 9 provas
  de uma vez, mesmas regras; tabelas de sockets/travas
  continuam lidas só se aparecer candidato rebaixável.
  Medido (mediana por julgamento): app com 333 fd
  19,2→4,7 ms (2.664→333 readlink), servidor ouvindo
  85 fd 3,5→0,6 ms, sessão+trava+documento 87 fd
  2,9→0,6 ms, provas idênticas nos 3 casos. Integração
  PC simulado 1 GB pico 97,6%: cache + app esquecido
  comprimiram congelados, servidor não congelou e
  respondeu no pico, documento aberto não foi tocado,
  RAM caiu e o app voltou (contador 14→22), ninguém
  morreu. Regressões: trava igual ao "depois" anterior;
  terminal segue vivo (comprime sem congelar, correção
  das 13:04). Foto HQ 1920x1200 relógio real 15:32 em
  hidden_files/computador-retro-guardiao-varredura.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Todos os apps com fundinho branco igual ao do iPad**
  (2026-12-24 15:18, ordem visual do Gustavo das 15:10):
  antes cada ícone era o glifo/logo solto sobre transparência
  (círculo num, retângulo noutro, Spotlight preenchia com a cor
  dominante). Agora todo app ganha o squircle branco limpo atrás
  do glifo/logo, sem gloss/reflexo velho, cores e desenho
  preservados, em todo lugar: Dock, Biblioteca (inclusive Meus
  Atalhos/Meus Ícones e app Muft/atalho desenhado), Spotlight,
  Tela de Início, Launcher e lista "Por app" dos Ajustes
  (seções da lateral não são apps e ficam coloridas como no
  iPad). Ícone que já é branco (Notas, Gmail, Clima...) ganha
  sombra e borda sutis e continua legível. A geração central é
  `gerar-icones-v9.py` (39 ícones; Bambu Studio ganhou ícone
  próprio de carretel de filamento, antes caía na reserva);
  Dock também compõe o fundinho na hora pra ícone
  personalizado/antigo e prefere o ícone regenerado da HOME
  atual ao caminho gravado no .desktop. Medido: 31/31 apps com
  branco opaco nas bordas do tile e glifo legível no miolo
  (teste automático), conferido em fotos HQ 1920x1200 reais
  15:18 (Biblioteca+Dock, Spotlight com relógio de Brasília,
  Ajustes>Notificações) em hidden_files/
  computador-retro-fundinho-*.png. Só local, nada GitHub/Drive.
  Próxima rodada: volta a só exe/desempenho (guardião
  comprime/descomprime).

- **Guardião: instância única de verdade (trava flock)**
  (2026-12-24 15:07, só exe/desempenho): ele sobe por dois
  caminhos no login (autostart e abrir-computador-retro.sh)
  e a checagem antiga era ler o pidfile e depois escrever —
  dois juntos podiam passar os dois (cada um com seu vigia,
  brigando pelo registro de comprimidos), e pidfile velho
  com pid reaproveitado por processo com "guardiao_memoria"
  no comando (editor aberto no arquivo) fazia o guardião de
  verdade sair em silêncio: PC sem proteção nenhuma (teste:
  não subiu). Agora quem manda é trava flock exclusiva
  segurada a vida toda: quem perde sai em silêncio (0,11 s),
  o kernel solta a trava se ele morrer (kill -9/OOM) e o
  restart imediato sobe, o vigia (fork) fecha a trava pra
  não segurar o restart, pidfile vira só informação pro
  vigia; --uma-vez real também respeita (--simular livre).
  Medido (PC simulado 1 GB, helper simulado): pidfile
  reaproveitado antes não subiu/depois subiu; 8 subindo
  juntos = 1 vivo, 1 vigia; pico 95,8% comprimiu cache+app
  pra 88,2% ninguém morreu, contador congelado em 15 e
  voltou a 23 ao cair a RAM; kill -9 + restart imediato o
  novo assumiu, app voltou, registro limpo, contador 35;
  saída limpa libera a trava e o próximo sobe. Regressões:
  lote 1,22 s documento vivo; gradual pico 84,9% sem loop;
  marca família pai/filho 500 cache 650. Foto HQ 1920x1200
  relógio real 15:07 em
  hidden_files/computador-retro-guardiao-duplicado.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: vigia solta os comprimidos se ele cair**
  (2026-12-24 14:49, só exe/desempenho): comprimido comum
  está congelado (SIGSTOP) e quem acorda é o guardião —
  saída limpa já soltava todos, mas morte brusca (OOM no
  PC de 2 GB, crash, kill -9) não roda código nenhum e o
  app ficava congelado pra sempre, estado preso. Agora o
  guardião tem um vigia (fork, páginas compartilhadas,
  7,4 MB de PSS medidos) que só espera ele morrer
  (PDEATHSIG + conferir o pai a cada 1 s, nascimento
  conferido): guardião caiu, o vigia acorda todos do
  registro (só SIGCONT, sem WILLNEED) e sai; guardião
  novo já de pé no pidfile, o vigia do velho não mexe no
  registro; vigia morto com guardião vivo, o guardião
  levanta outro; saída limpa, o vigia sai junto sem
  sobrar processo. Desliga com
  `COMPUTADOR_RETRO_GUARDIAO_VIGIA=0` (volta o risco).
  Medido (PC simulado 1 GB, pico 95,7%, cache + app
  74 MB com contador de estado comprimidos, uso 88,2%,
  helper simulado): antes SIGKILL no guardião e 8 s+
  depois os dois seguiam congelados, contador preso em
  14, registro ficou; depois app acordou em 0,25 s,
  contador continuou 14 → 18, registro limpou, ninguém
  morreu; vigia morto renasceu sozinho com o app ainda
  comprimido; saída limpa o vigia sai em 0,34 s.
  Regressões: lote 1,41 s documento vivo; família 88,1%
  outro vivo; gradual pico 84,9%; soltar 0,11 s. Foto HQ
  1920x1200 relógio real 14:49 em
  hidden_files/computador-retro-guardiao-vigia.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: fechar/acordar por fora vale de verdade**
  (2026-12-24 14:31, só exe/desempenho): comprimido comum
  está congelado (SIGSTOP) e o registro mandava nele —
  mandar fechar (SIGTERM do gerenciador de tarefas,
  logout, pkill) ficava pendente no congelado e ele não
  fechava nunca; acordar na mão (SIGCONT/fg) deixava ele
  no registro, fora da fila e imune no pico seguinte.
  Agora o guardião confere estado e sinal pendente
  (SigPnd/ShdPnd) do congelado na checagem rápida de
  0,25 s: sinal de fechar pendente acorda a família pra
  fechar de verdade; acordado por fora sai do registro
  com folga curta (30 s, pra fechar/usar sem recongelar
  no meio) e volta pra fila normal — visível protege,
  parado no pico recomprime. Quem espera não congela e
  não muda. Medido (PC simulado 1 GB, pico 100,1%,
  cache + app-fechar 74 MB + app-acordar 74 MB
  comprimidos, uso 87,4%, helper simulado): antes
  SIGTERM 10 s e não fechou (congelado), SIGCONT seguiu
  no registro e no reaperto a 95,4% continuou acordado
  ocupando RAM (o guardião comprimiu outro processo);
  depois fechou em 0,25 s e saiu do registro, acordado
  saiu do registro e no reaperto recomprimiu (pageout
  2x, uso 90,0%), RAM caiu todos voltaram e o registro
  limpou, cache vivo o tempo todo. Regressões: lote
  1,31 s documento vivo; família 88,1% outro vivo;
  gradual pico 84,9%. Foto HQ 1920x1200 relógio real
  14:31 em hidden_files/computador-retro-guardiao-fora.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: quem espera não congela ao comprimir**
  (2026-12-24 14:07, só exe/desempenho): mensageiro,
  servidor, impressora/serial, VPN, VM, pasta montada,
  arquivo travado e terminal foram rebaixados pro fim da
  fila nas rodadas anteriores porque o trabalho deles é
  responder quando algo chega — mas comprimir com SIGSTOP
  congelava ele igual fechar: mensagem não chega, conexão
  não responde, peça da impressora para. Agora quem espera
  comprime só a página (pageout pro zram, sem SIGSTOP):
  em accept/epoll ele não toca nas páginas, e quando o
  evento chega o kernel acorda e a página volta
  descomprimida sozinha. Se ele acordou, tocou nas páginas
  e voltou a esperar com a RAM ainda apertada (≥90%),
  o guardião recomprime a página dele com intervalo de
  30 s (quem está trabalhando de verdade não é
  recomprimido, seria thrash), sem congelar e sem mexer
  em outro app. App esquecido comum e navegador inteiro
  continuam congelando: o timer deles puxaria tudo de
  volta. Medido (PC simulado 1 GB, pico 97,8%, cache +
  outro parado + servidor 85 MB ouvindo e respondendo,
  helper simulado — página saindo de verdade já foi medido
  no auto-teste do helper): antes comprimiu os 3 mas o
  servidor congelou (estado T) e não respondeu em 3 s;
  depois servidor comprimido respondeu em 0,01 s com o
  estado intacto, cache e outro congelados, ninguém
  morreu; RAM apertando de novo a 91,7% recomprimiu a
  página do servidor sozinho (pageout 1→3 no intervalo
  curto do teste) e ele respondeu de novo; RAM caiu,
  todos voltaram e o registro limpou. Regressões: lote
  1,29 s documento vivo; família 88,1% outro vivo;
  gradual pico 84,9%. Foto HQ 1920x1200 relógio real
  14:07 em hidden_files/computador-retro-guardiao-esperando.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: sair não deixa app congelado pra sempre**
  (2026-12-24 13:52, só exe/desempenho): app comprimido
  está congelado (SIGSTOP) e quem acorda é o guardião —
  sair da camada, logout ou matar o guardião deixava o
  app parado pra sempre, com o estado preso, mesmo já de
  volta no Mint normal. Agora SIGTERM/SIGINT marcam a
  parada e o laço solta todos os comprimidos ao sair
  (só SIGCONT, sem WILLNEED: página volta se ele tocar
  no app, sem salto de RAM), desligar o guardião
  (`COMPUTADOR_RETRO_GUARDIAO=0`) também solta, e o novo
  `--descomprimir-todos` solta mesmo com o guardião já
  morto — o `pc/sair-computador-retro.sh` chama ele
  depois de fechar a camada (desinstalar passa pelo
  mesmo caminho). PID reaproveitado não acorda por
  engano: confere o nascimento do app e, nos registros
  novos, de cada filho da família. Medido (uso simulado
  90%, app de 64 MB comprimido): antes o SIGTERM deixou
  o app congelado (estado T) e o registro ficou; depois
  o guardião saiu em 0,11 s soltando todo mundo, app
  voltou a rodar (T → S) vivo, registro limpo, PID
  reaproveitado intacto; com o guardião já morto o
  `--descomprimir-todos` acordou em 0,1 s, e o script
  de sair de ponta a ponta também acordou. Regressões:
  lote 1,18 s documento vivo; família 88,1% outro vivo;
  gradual pico 84,9%. Foto HQ 1920x1200 relógio real
  13:52 em hidden_files/computador-retro-guardiao-soltar.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: RAM caiu descomprime aos poucos, sem loop**
  (2026-12-24 13:44, só exe/desempenho): comprimidos
  acumulam em vários picos, e quando o app grande fecha e
  a RAM cai abaixo de 80% ele soltava TODOS de uma vez com
  WILLNEED — o uso saltava de volta pro gatilho e o
  guardião recomprimia, loop travando o PC. Agora quem
  volta só porque a RAM caiu volta aos poucos: o mais
  recente primeiro (último a comprimir = mais útil dos
  guardados), só o que cabe na folga até 88% do uso
  projetado contando o retorno líquido (~70% do peso),
  sem WILLNEED (página só volta se o app tocar nela) e
  com intervalo de 30 s entre solturas pro uso medido
  refletir a anterior. Reabrir continua na hora, com
  WILLNEED, fora do orçamento e do intervalo. Medido
  (PC simulado 1 GB, 3 apps de 84 MB comprimidos, uso
  caiu pra 79%): antes soltou os 3, pico 96,6%,
  recomprimiu 2; depois soltou só o mais recente, pico
  84,9%, outros 2 seguem comprimidos, ninguém morreu,
  nenhuma recompressão. Unitário: uso 70% solta os 3 na
  ordem recente→antigo sem WILLNEED; intervalo bloqueia
  soltura por RAM; reabrir fura o intervalo com WILLNEED.
  Regressões: lote 1,16 s documento vivo; família 88,1%
  outro vivo; reabrir 0,3 s. Foto HQ 1920x1200 relógio
  real 13:44 em
  hidden_files/computador-retro-guardiao-gradual.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: reabrir descomprime mesmo quando a janela
  é do pai** (2026-12-24 13:37, só exe/desempenho):
  a aba/renderizador comprimido é filho do navegador e
  quem reabre é a janela do pai — o guardião só
  comparava o pid exato, então a aba ficava congelada
  até a RAM cair abaixo de 80%, contrariando o
  "abrir de novo descomprime" do Gustavo. Agora o
  registro de comprimidos guarda os parentes
  (ancestrais + descendentes, só pra reconhecer; quem
  congela continua sendo só a família) e quem já
  estava visível ao comprimir: parente NOVO na tela =
  reabriu; a Dock que lançou o app já estava visível
  e não conta (sem isso descomprimia em loop).
  Registro antigo/sem display mantém a regra de
  antes (ele/família na tela). A checagem de reabrir
  virou rápida: entre as fotos de /proc, a cada
  0,25 s só varre as janelas (libX11, 1,6 ms medidos
  com 5 janelas = 0,65% de um núcleo, só enquanto
  houver comprimido), sem esperar a foto de 2 s com
  o app congelado na cara dele. Medido (PC simulado
  1 GB, pico 95,7%, helper simulado): comprimiu a
  aba de 84 MB, ninguém morreu, outro vivo; reabriu
  o navegador com a RAM ainda a 89,9% — antes a aba
  ficou congelada os 8 s do teste, depois voltou em
  0,3 s (WILLNEED + SIGCONT, registro limpo).
  Unitário: Dock já visível não descomprime, janela
  sem relação não descomprime, pai novo descomprime,
  registro antigo continua. Regressões: lote 1,22 s
  documento vivo; família 88,1% outro vivo. Foto HQ
  1920x1200 relógio real 13:37 em
  hidden_files/computador-retro-guardiao-reabrir.png.
  Core 2 Duo real não medido. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Guardião: comprime, não fecha — e terminal aberto
  comprime por último** (2026-12-24 13:21, correção do
  Gustavo 13:04: "N é para fechar app, comprime ele e
  depois q a ram cair ou abrir de novo descomprime"):
  a fila inteira (cache → Wine ocioso → aba → app
  parado → último recurso → pequeno) virou ordem de
  COMPRIMIR. Comprimir = `MADV_PAGEOUT` nas páginas
  privadas (vão pro zram comprimidas) + congelar o app
  (SIGSTOP); descomprimir = `MADV_WILLNEED` + acordar
  quando a RAM cai abaixo de 80% ou a janela volta pra
  tela. Registro em `comprimidos.json` (guardião que
  reinicia não confunde comprimido com suspenso, e pai
  de comprimido não entra na fila). Fechar só se,
  depois de comprimir tudo, o uso continuar ≥95% (ou
  PSI travando), com aviso — e nunca quem já está
  comprimido. `process_madvise` em outro processo
  exige `CAP_SYS_PTRACE` (EPERM sem ela, medido até em
  filho próprio e em user namespace): novo
  `apps/comprimir_helper.py` (só PAGEOUT/WILLNEED, só
  mesmo usuário, só página rw privada) rodando na
  cópia do python com a capability que o
  `pc/proteger-memoria.sh` instala via `setcap`.
  Mecanismo medido no auto-teste do helper (150 MB):
  página de arquivo 169 → 19 MB, volta em 0,03 s,
  conteúdo idêntico (hash); página anônima de app aqui
  não saiu (swappiness=1 nesta máquina, pswpout=0) —
  no PC dele o script põe swappiness=100 + zram, que é
  a condição dela sair comprimida, ainda não medido no
  Core 2 Duo. Lógica medida (PC simulado 1 GB, pico
  95,1%, helper simulado porque aqui não há a
  capability): comprimiu cache+app+outro na ordem,
  ninguém morreu, os três congelados e registrados;
  RAM simulada a 70% → os três descomprimiram e
  voltaram a rodar sozinhos, registro limpo. Com
  helper real aqui (EPERM): tentou comprimir, registrou
  a falha no log e só então fechou cache+app como
  último recurso (83,4%, outro vivo) — não finge
  compressão. Junto: terminal/sessão aberta
  (`/dev/ptmx`, lado mestre do pty; escravo `/dev/pts/N`
  não conta) entra por último igual servidor — antes
  cache+terminal de 84 MB mortos (83,4%), depois
  95,1% → 87,9% com terminal vivo; filho terminal
  segura o pai (88,4%). Regressões: lote 1,20 s
  documento vivo; família 88,1% outro vivo. Foto HQ
  1920x1200 relógio real 13:21 em
  hidden_files/computador-retro-guardiao-comprimir.png.
  Só local, nada GitHub/Drive. Próxima rodada: só
  exe/desempenho.

- **Guardião: servidor UDP não é app parado — porta
  fixa esperando pacote é último recurso**
  (2026-12-24 12:49, só exe/desempenho, visual
  parado): servidor de jogo UDP (Minecraft Bedrock
  19132, CS 27015), DNS ou torrent minimizado usa
  CPU ~0 e IO ~0 esperando pacote na porta fixa. A
  fila só via TCP em LISTEN ("UDP não entra: DNS/
  mDNS"), então ele era "app parado" pesado. No
  teste (PC simulado de 1 GB, pico 95,2%: cache de
  34 MB + servidor UDP de 85 MB na porta 19132 +
  outro parado de 39 MB) o antes fechou cache +
  servidor (83,4%) e o esquecido sobreviveu. Agora
  quem conta é a porta UDP fixa abaixo da faixa
  efêmera e sem destino (`st 07`, rem 0, inode de
  `/proc/net/udp{,6}` casando com o fd; faixa lida
  de `ip_local_port_range`): ele vai pro fim da
  fila, categoria 6, igual servidor TCP — depois
  fechou cache + outro, 95,2% → 88,0%, servidor
  vivo. Filho servidor rebaixa o pai parado: 95,8%
  → 88,5%, pai e filho vivos. Não é imortal: sem
  outra saída ele fechou igual (83,5%), e servidor
  pequeno desce pra categoria 7 (em conjunto,
  95,7% → 90,2%) em vez de sumir da fila. UDP
  efêmero (cliente de DNS) não rebaixa (83,4%);
  cache/Wine ocioso também não. Detecção direta
  conferida: UDP fixa 19132 e UDP6 fixa 27015
  entram, efêmera e conectada ficam fora.
  Regressões: lote teimoso 1,17 s, documento vivo;
  família 88,1%, outro vivo. Foto HQ 1920x1200
  relógio real 12:49 em
  hidden_files/computador-retro-guardiao-udp.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de
  verdade ainda não medido. Próxima rodada: só
  exe/desempenho.

- **Guardião: arquivo travado não é app parado —
  cofre/banco aberto é último recurso**
  (2026-12-24 12:31, só exe/desempenho, visual
  parado): cofre de senhas (KeePass), banco de dados
  local ou planilha compartilhada minimizados usam
  CPU ~0 e IO ~0 e nem seguram o arquivo aberto pra
  escrita — só a trava (flock/POSIX lock) no arquivo
  de trabalho. Na fila antiga ele era "app parado"
  pesado. No teste (PC simulado de 1 GB, pico 95,1%:
  cache de 34 MB + cofre de 84 MB com a trava + outro
  parado de 39 MB) o antes fechou cache + cofre
  (83,4%) e o esquecido sobreviveu — o banco caía
  aberto no meio. Agora quem conta é a trava em
  arquivo de trabalho (`/proc/locks` casando com o
  fd do processo, só pelo inode: o major:minor de
  `/proc/locks` pode diferir do stat em overlayfs):
  ele vai pro fim da fila, categoria 6, igual
  servidor/VM — depois fechou cache + outro,
  95,1% → 87,9%, cofre vivo. Filho cofre rebaixa o
  pai parado: 95,7% → 88,4%, pai e filho vivos. Não
  é imortal: sem outra saída ele fechou igual
  (83,5%), e cofre pequeno desce pra categoria 7
  (em conjunto, 95,6% → 90,2%) em vez de sumir da
  fila. Trava em `.cache` (lock de instância única)
  não rebaixa (83,4%); cache/Wine ocioso também não.
  Trava OFD não traz o PID do dono em `/proc/locks`
  e fica de fora. Regressões: lote teimoso 1,18 s,
  documento vivo; família 88,1%, outro vivo. Foto HQ
  1920x1200 relógio real 12:31 em
  hidden_files/computador-retro-guardiao-trava.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: pasta montada aberta não é app parado —
  arquivos em jogo são último recurso**
  (2026-12-24 12:08, só exe/desempenho, visual
  parado): montagem FUSE parada (sshfs, rclone/Drive
  como pasta, AppImage aberto) usa CPU ~0 e IO ~0 — na
  fila antiga ela era "app parado" pesado. No teste
  (PC simulado de 1 GB, pico 95,1%: cache de 34 MB +
  montagem de 84 MB com o dispositivo aberto + outro
  parado de 39 MB) o antes fechou cache + montagem
  (83,4%) e o esquecido sobreviveu — a montagem caía e
  arquivo aberto nela por outro app virava erro. Agora
  quem conta é o dispositivo aberto (`/dev/fuse`): ele
  vai pro fim da fila, categoria 6, igual servidor/VM
  — depois fechou cache + outro, 95,1% → 87,9%,
  montagem viva. Filho montagem rebaixa o pai parado:
  95,7% → 88,4%, pai e filho vivos. Não é imortal:
  sem outra saída ela fechou igual (83,5%), e montagem
  pequena desce pra categoria 7 (em conjunto,
  95,5% → 90,2%) em vez de sumir da fila. Só
  `/dev/null` aberto não rebaixa (83,4%); cache/Wine
  ocioso também não. Regressões: lote teimoso 1,22 s,
  documento vivo; família 88,1%, outro vivo. Foto HQ
  1920x1200 relógio real 12:08 em
  hidden_files/computador-retro-guardiao-fuse.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: máquina virtual aberta não é app parado —
  convidado em jogo é último recurso**
  (2026-12-24 11:48, só exe/desempenho, visual
  parado): VM ligada (QEMU/KVM, VirtualBox, emulador
  Android) com o convidado parado e minimizada usa
  CPU ~0 e IO ~0 — na fila antiga ela era "app parado"
  pesado. No teste (PC simulado de 1 GB, pico 95,1%:
  cache de 34 MB + VM de 84 MB com o dispositivo
  aberto + outro parado de 39 MB) o antes fechou cache
  + VM (83,4%) e o esquecido sobreviveu — o convidado
  caía sem desligar, com o trabalho não salvo dentro
  dele. Agora quem conta é o dispositivo de
  virtualização aberto (`/dev/kvm`, `/dev/vboxdrv`,
  `/dev/vmmon`): ele vai pro fim da fila, categoria 6,
  igual servidor/VPN — depois fechou cache + outro,
  95,1% → 87,9%, VM viva. Filho VM rebaixa o pai
  parado: 95,7% → 88,4%, pai e filho vivos. Não é
  imortal: sem outra saída ela fechou igual (83,5%), e
  VM pequena desce pra categoria 7 (em conjunto,
  95,5% → 90,2%) em vez de sumir da fila. Só
  `/dev/null` aberto não rebaixa (83,4%); cache/Wine
  ocioso também não. Regressões: lote teimoso 1,16 s,
  documento vivo; família 88,1%, outro vivo. Foto HQ
  1920x1200 relógio real 11:48 em
  hidden_files/computador-retro-guardiao-vm.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: VPN/túnel aberto não é app parado — rede
  em jogo é último recurso**
  (2026-12-24 11:29, só exe/desempenho, visual
  parado): VPN ligada (OpenVPN/WireGuard/Tailscale)
  minimizada usa CPU ~0 e IO só de keepalive, abaixo do
  escudo de streaming — na fila antiga ela era "app
  parado" pesado. No teste (PC simulado de 1 GB, pico
  95,1%: cache de 34 MB + VPN de 84 MB com o túnel
  aberto + outro parado de 39 MB) o antes fechou cache
  + VPN (83,4%) e o esquecido sobreviveu — o túnel caía
  e a rede sumia junto. Agora quem conta é o
  dispositivo de túnel aberto (`/dev/net/tun`,
  `/dev/net/tap`): ele vai pro fim da fila, categoria 6,
  igual servidor/impressora — depois fechou cache +
  outro, 95,1% → 87,9%, VPN viva. Filho VPN rebaixa o
  pai parado: 95,7% → 88,4%, pai e filho vivos. Não é
  imortal: sem outra saída ele fechou igual (83,5%), e
  VPN pequena desce pra categoria 7 (em conjunto,
  95,5% → 90,2%) em vez de sumir da fila. Só
  `/dev/null` aberto não rebaixa (83,4%); cache/Wine
  ocioso também não. Regressões: lote teimoso 1,18 s,
  documento vivo; família 88,1%, outro vivo. Foto HQ
  1920x1200 relógio real 11:29 em
  hidden_files/computador-retro-guardiao-vpn.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: impressora 3D/serial aberta não é app
  parado — peça em jogo é último recurso**
  (2026-12-24 11:09, só exe/desempenho, visual
  parado): host de impressora imprimindo ou esperando
  a placa usa CPU ~0 e IO de serial abaixo do escudo
  de streaming (115200 baud = no máximo ~11 KB/s) —
  na fila antiga ele era "app parado" pesado. No teste
  (PC simulado de 1 GB, pico 95,1%: cache de 34 MB +
  impressora de 84 MB com a serial aberta + outro
  parado de 39 MB) o antes fechou cache + impressora
  (83,4%) e o esquecido sobreviveu — a peça morria no
  meio. Agora quem conta é o dispositivo aberto
  (`/dev/ttyUSB*`, `/dev/ttyACM*`, `/dev/ttyS*`,
  `/dev/rfcomm*`, `/dev/usb/lp*`, `/dev/lp*`): ele vai
  pro fim da fila, categoria 6, igual servidor —
  depois fechou cache + outro, 95,1% → 87,9%,
  impressora viva. Filho impressora rebaixa o pai
  parado: 95,7% → 88,4%, pai e filho vivos. Não é
  imortal: sem outra saída ele fechou igual (83,5%),
  e impressora pequena desce pra categoria 7 (em
  conjunto, 95,6% → 90,2%) em vez de sumir da fila.
  Só `/dev/null` aberto não rebaixa (83,4%); terminal
  (`/dev/pts`) e cache/Wine ocioso também não.
  Regressões: lote teimoso 1,16 s, documento vivo;
  família 88,1%, outro vivo. Foto HQ 1920x1200 relógio
  real 11:09 em
  hidden_files/computador-retro-guardiao-impressora.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: servidor esperando conexão não é app
  parado — porta TCP ouvindo é último recurso**
  (2026-12-24 10:46, só exe/desempenho, visual
  parado): dev server/LocalSend/compartilhamento
  minimizado usa CPU ~0 e IO ~0, porque o trabalho dele
  é esperar alguém conectar — na fila antiga ele era
  "app parado" pesado. No teste (PC simulado de 1 GB,
  pico 95,2%: cache de 34 MB + servidor de 85 MB ouvindo
  + outro parado de 39 MB) o antes fechou cache +
  servidor (83,4%) e o esquecido sobreviveu. Agora quem
  conta é a porta TCP em LISTEN aberta no processo
  (inode de /proc/net/tcp{,6} estado 0A casando com o
  fd): ele vai pro fim da fila, categoria 6, igual
  mensageiro — depois fechou cache + outro, 95,2% →
  88,0%, servidor vivo. Filho servidor rebaixa o pai
  parado: 95,8% → 88,5%, pai e filho vivos. Não é
  imortal: sem outra saída ele fechou igual (83,5%), e
  servidor pequeno desce pra categoria 7 (em conjunto)
  em vez de sumir da fila. Socket só conectado (cliente
  parado) não rebaixa: fechou igual ao antes (83,4%);
  UDP não entra (quase todo app segura um de DNS/mDNS)
  e cache/Wine ocioso não ganham o rebaixamento.
  Regressões: lote teimoso 1,16 s, documento vivo;
  família 88,1%, outro vivo. Foto HQ 1920x1200 relógio
  real 10:46 em
  hidden_files/computador-retro-guardiao-servidor.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: chamada/gravação minimizada não é app
  parado — câmera/microfone abertos são uso**
  (2026-12-24 10:30, só exe/desempenho, visual
  parado): chamada minimizada usa CPU quase zero e
  áudio de ~4 KB/s, abaixo do escudo de streaming
  (8 KB/s), sem janela e sem arquivo pra escrita — na
  fila antiga ela era "app parado" pesado. No teste
  (PC simulado de 1 GB, pico 95,1%: cache de 34 MB +
  chamada de 84 MB com a câmera aberta + outro parado
  de 39 MB) o antes fechou cache + chamada (83,4%) e
  o esquecido sobreviveu — a chamada caía. Agora quem
  conta é o dispositivo aberto: câmera (`/dev/video*`)
  ou microfone em captura (`/dev/snd/pcmC*D*c`) aberto
  = em uso, não fecha; depois fechou cache + outro,
  95,1% → 87,9%, chamada viva. Filho em chamada segura
  o pai parado: 95,7% → 88,4%, pai e filho vivos.
  Reprodução aberta não protege: música pausada
  segurando a saída de som (`pcmC*D*p`) fechou igual
  ao antes (83,4%, 10 casos do padrão conferidos).
  Cache/Wine ocioso não ganham o escudo, igual ao IO.
  Regressões: lote teimoso 1,15 s, documento vivo;
  família 88,1%, outro vivo. Foto HQ 1920x1200
  relógio real 10:30 em
  hidden_files/computador-retro-guardiao-camera.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: a marca pro kernel agora é da família
  inteira** (2026-12-24 09:47, só exe/desempenho, visual
  parado): fechar manda SIGTERM em pai + filhos e o peso
  já era o da família, mas a marca do OOM ia só no pai —
  filho parado de 69 MB ficava com adj 0, e se o kernel
  precisasse matar alguém, matava cache, depois o pai, e
  o filho órfão continuava pesando atrás do documento/app
  em uso na fila dele. No teste (uso simulado 85%, só
  marca, não fecha ninguém: pai de 44 MB + filho de
  69 MB + cache de 34 MB) o antes marcou pai 500, cache
  650, filho 0. Agora a família que morre junto recebe a
  marca do pai (filho 500), sem rebaixar quem já tem
  marca maior própria (cache dentro de app continua 650)
  e sem marcar protegido nem filho miúdo (<10 MB); na
  folga (50%) a marca de todos volta a 0 e ninguém
  morreu no teste. Regressões: lote teimoso 1,12 s,
  documento vivo; família 88,1%, outro vivo. Foto HQ
  1920x1200 relógio real 09:47 em
  hidden_files/computador-retro-guardiao-marca-familia.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: app pequeno parado em conjunto também pesa**
  (2026-12-24 09:25, só exe/desempenho, visual parado):
  app parado só fechava se liberasse 30 MB reais — faz
  sentido um por um, mas seis apps esquecidos de 22 MB
  cada são 132 MB presos e nenhum era candidato. No
  teste (PC simulado de 1 GB, pico 95,9%: cache de 34 MB
  + 6 pequenos de 22 MB) o antes fechou só o cache e
  ficou preso em 92,5%, sem candidato nenhum pra fechar.
  Agora app pequeno parado (≥12 MB reais) entra no fim
  da fila, categoria 7, depois de cache/Wine/aba/app
  esquecido/mensageiro/navegador, e o lote fecha só
  quantos faltam pra cair abaixo de 90%: depois fechou
  cache + 2 pequenos, 95,9% → 88,2% em 0,11 s, os outros
  4 vivos. Mensageiro/navegador pequeno não desce pra
  essa categoria (continua categoria 6). Regressões:
  lote teimoso 1,12 s, documento vivo; família 88,1%,
  outro vivo. Foto HQ 1920x1200 relógio real 09:25 em
  hidden_files/computador-retro-guardiao-pequenos.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: navegador inteiro só no último recurso —
  aba pesada fecha antes, não todas as abas**
  (2026-12-24 09:05, só exe/desempenho, visual parado):
  aba pesada parada já fechava na categoria 3, mas o
  processo principal do navegador minimizado entrava como
  "app parado" pesado, com o peso da família inteira, e
  fechava o navegador todo — todas as abas e formulário
  não enviado — antes do app esquecido leve. No teste (PC
  simulado de 1 GB, pico 95,1%: Firefox de 84 MB + cache
  de 34 MB + outro parado de 39 MB) o antes fechou cache
  + Firefox (83,4%) e o esquecido sobreviveu. Agora
  principal e infra do navegador (GPU/utility/socket/RDD:
  fechar derruba as abas igual) vão pro fim da fila,
  categoria 6, sem escudo absoluto: depois fechou cache +
  outro, 95,1% → 87,9% em 0,11 s, Firefox vivo; no aperto
  maior (pico 98,6%, sem outra saída) ele fechou igual
  (83,0%). Filho navegador principal segura o pai parado:
  96,1% → 88,9%, pai e filho vivos — mas o próprio
  navegador não se segura pelos filhos de infra dele,
  senão virava imortal. Só o nome do programa conta
  (menção em script não, 10 casos conferidos, incluindo
  Socket/RDD do Firefox, que nascem com -contentproc
  igual aba). Regressões: lote teimoso 1,12 s, documento
  vivo; família 88,1%, outro vivo. Foto HQ 1920x1200
  relógio real 09:05 em
  hidden_files/computador-retro-guardiao-navegador.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: documento não salvo mora no título da
  janela** (2026-12-24 08:51, só exe/desempenho, visual
  parado): editor fora da lista conhecida (Kate, Geany,
  Xed...) minimizado está parado de verdade e não segura
  o arquivo aberto pra escrita (editor moderno não segura
  o fd), então nem a lista de editores nem o arquivo
  aberto enxergavam o rascunho — quem conta é o título
  "*documento.txt". No teste (PC simulado de 1 GB, pico
  96,0%: editor de 94 MB + cache de 34 MB + outro parado
  de 39 MB) o antes fechou cache + editor (83,4%) e o
  esquecido sobreviveu. Agora título com marca de não
  salvo (* no começo/fim, bullet, [modificado]; 14 casos
  conferidos, "2 * 3" da calculadora não conta) protege
  igual documento, juntando título e PID na mesma árvore
  de janelas (moldura carrega o título, janela do app o
  PID): depois fechou cache + outro, 96,0% → 88,5% em
  0,18 s, editor vivo. Título limpo fecha igual (83,4%):
  quem protege é a marca, não a janela. Filho editor com
  título sujo segura o pai parado: 97,1% → 89,8%, pai e
  filho vivos. Só o dono do título fica protegido, não a
  família — aba com * no título não vira escudo pros
  renderizadores. De quebra, Xvfb entrou nos protegidos
  junto do Xorg: no primeiro depois o lote fechou o
  servidor de tela e o editor morreu sem display.
  Regressões: lote teimoso 1,15 s, documento vivo;
  família 88,1%, outro vivo. Foto HQ 1920x1200 relógio
  real 08:51 em
  hidden_files/computador-retro-guardiao-nao-salvo.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: mensageiro esperando mensagem não é app
  parado — vai pro fim da fila** (2026-12-24 08:24, só
  exe/desempenho, visual parado): Telegram/Discord/WhatsApp
  minimizado está parado de verdade — CPU ~0, sem janela na
  tela, IO só de keepalive abaixo do escudo de streaming —
  mas o trabalho dele é esperar: fechar é parar de receber
  mensagem. Na fila antiga ele era "app parado" pesado: no
  teste (PC simulado de 1 GB, pico 95,1%: Telegram de 84 MB
  + cache de 34 MB + outro parado de 39 MB) o antes fechou
  cache + Telegram (83,4%) e o esquecido sobreviveu. Agora
  mensageiro/e-mail/sync que espera (Telegram, Discord,
  Signal, WhatsApp, Slack, Thunderbird, Nextcloud...) vai
  pro fim da fila, categoria 6, depois de cache/Wine/aba/
  app esquecido/suspenso — sem escudo absoluto, porque num
  PC de 2 GB mensageiro pesado imortal travaria o resto:
  depois fechou cache + outro, 95,1% → 87,9% em 0,11 s,
  Telegram vivo; no aperto maior (pico 98,6%, sem outra
  saída) ele fechou igual (83,0%). Filho mensageiro segura
  o pai parado: 96,1% → 88,9%, pai e filho vivos. Só o nome
  do programa conta (menção em script não, 9 casos
  conferidos, incluindo comm cortado em 15 letras).
  Regressões: lote teimoso 1,09 s, documento vivo; família
  88,1%, outro vivo. Foto HQ 1920x1200 relógio real 08:24
  em hidden_files/computador-retro-guardiao-mensageiro.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: jogo pausado não é app parado — progresso
  não salvo também é trabalho** (2026-12-24 08:05, só
  exe/desempenho, visual parado): emulador pausado e
  minimizado (RetroArch, PCSX2, Dolphin, PPSSPP...) está
  parado de verdade — CPU ~0, sem janela na tela, sem
  arquivo aberto pra escrita, porque o save só grava ao
  sair. O progresso não salvo é invisível pro Linux,
  igual ao .exe que o guardião já protegia, mas o jogo
  nativo entrava na fila como app parado pesado. No teste
  (PC simulado de 1 GB, pico 95,1%: RetroArch de 84 MB +
  cache de 34 MB + outro parado de 39 MB) o antes fechou
  cache + RetroArch (83,4%) e o progresso sumia. Agora
  emulador/jogo aberto não fecha, e filho emulador segura
  o pai parado igual ao filho documento/.exe: depois
  fechou cache + outro parado, 95,1% → 87,9% em 0,09 s,
  jogo vivo; filho emulador: 96,1% → 88,9%, pai e jogo
  vivos. Só o jogo em si ganha escudo — launcher parado
  sem jogo aberto (Steam no teste) continua fechando
  igual (83,4%), e menção a retroarch no meio de script
  não conta (8 casos conferidos). Regressões: lote
  teimoso 1,10 s, documento vivo; família 88,1%, outro
  vivo. Foto HQ 1920x1200 relógio real 08:05 em
  hidden_files/computador-retro-guardiao-jogo.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: marca pro kernel na ordem certa — cache
  primeiro, app por último** (2026-12-24 07:47, só
  exe/desempenho, visual parado): no aperto o guardião marca
  o descartável pro OOM do kernel (oom_score_adj), pra se o
  kernel precisar matar alguém antes dele, matar o certo.
  Mas a fórmula somava a categoria (300 + cat*50) e
  invertia a fila: cache (categoria 1, primeiro a fechar)
  marcado 350, Wine ocioso 400, aba 450, app parado 500,
  suspenso 550. No teste (uso simulado 85%, só marca, não
  fecha; cinco categorias de verdade) a ordem que o kernel
  mataria era suspenso > app > aba > Wine > cache — o app
  do Gustavo morria antes do cache. Agora a marca desce
  com a categoria (700 − cat*50): cache 650, Wine 600, aba
  550, app 500, suspenso 450, último recurso 400 — mesma
  ordem da fila do guardião, conferida no oom_score real.
  Folga a 50% zerou todas as marcas e ninguém morreu.
  Regressões: lote teimoso 1,11 s, documento vivo; família
  88,1%, outro vivo. Foto HQ 1920x1200 relógio real 07:47
  em hidden_files/computador-retro-guardiao-ordem-oom.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: streaming minimizado não é app parado — IO
  também é trabalho** (2026-12-24 07:25, só exe/desempenho,
  visual parado): música/vídeo tocando minimizado usa CPU
  quase zero (decodificação leve), não tem janela na tela
  nem arquivo aberto pra escrita — só IO contínuo de
  rede/disco. Pela CPU só ele era "app parado": no teste
  (PC simulado de 1 GB, pico 95,1%: streaming de 84 MB a
  0,07% de CPU + cache de 34 MB + outro parado de 39 MB) o
  antes fechou cache + streaming (83,4%) e a música parava.
  Agora a taxa de IO (`rchar+wchar` de `/proc/pid/io`) na
  mesma janela também julga o útil: ≥8 KB/s sustentados
  (música de 64 kbps já dá isso) é trabalho — streaming,
  download, sincronização, chamada não fecham, e filho com
  IO de verdade segura o pai parado igual ao filho com CPU.
  Cache/indice não ganha escudo (tracker indexando continua
  descartável) e leitura fraca de timer (1 KB/s no teste)
  continua fechando igual ao antes. Depois fechou cache +
  outro parado, 95,1% → 87,9% em 0,11 s, streaming vivo;
  filho streaming: 96,1% → 88,9%, pai e filho vivos.
  Regressões: lote teimoso 1,10 s, documento vivo; família
  88,1%, outro vivo. Foto HQ 1920x1200 relógio real 07:25
  em hidden_files/computador-retro-guardiao-io.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade ainda
  não medido. Próxima rodada: só exe/desempenho.

- **Guardião: usado há pouco não é esquecido — vai pro
  fim da fila** (2026-12-24 07:05, só exe/desempenho,
  visual parado): app pesado que o Gustavo acabou de usar
  e minimizou está parado igual ao esquecido há horas, e
  a fila ordenava só por peso. No teste (PC simulado de
  1 GB, pico 96,2%: recente de 90 MB + esquecido de 55 MB
  + cache de 34 MB + outro de 39 MB) o antes fechou
  cache + recente que ele estava usando (84,2%) e o
  esquecido sobreviveu. Agora o guardião anota quem viu
  na tela na foto espaçada (libX11, sem processo filho) e
  quem foi visto há menos de 10 min vai pro fim da fila
  da categoria — cache continua primeiro, e a família
  conta junto (aba do navegador minimizado há pouco
  herda o "recente" da janela, conferido). Depois fechou
  cache + esquecido, 96,1% → 87,7% em 0,11 s, recente e
  outro vivos. Não é imortal: sozinho no aperto (pico
  97,7%, só cache + recente liberando o bastante) ele
  fechou depois do cache. Regressões: lote teimoso
  1,10 s, documento vivo; família 88,1%, outro vivo.
  Foto HQ 1920x1200 relógio real 07:05 em
  hidden_files/computador-retro-guardiao-recente.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: janela visível na tela não fecha, só a da
  frente não basta** (2026-12-24 06:46, só exe/desempenho,
  visual parado): lendo um PDF ao lado do app em uso, o
  leitor está parado — sem CPU, sem arquivo aberto pra
  escrita, fora da lista de apps de documento — e a
  proteção antiga só olhava a janela da frente
  (`getactivewindow`). No teste (PC simulado de 1 GB, pico
  96,1%: leitor visível de 89 MB + app minimizado de 54 MB
  + cache de 34 MB + outro parado de 39 MB) o antes fechou
  cache + leitor que ele está olhando (84,2%) e o
  minimizado sobreviveu. Agora toda janela visível na tela
  protege igual à da frente, lida via libX11 direto (sem
  processo filho; xdotool encadeado aborta na primeira
  janela sem `_NET_WM_PID` e não devolve nenhuma, e sem
  gerenciador a janela mora dentro de moldura sem pid —
  a varredura desce nos filhos); minimizada/oculta não
  protege. Depois fechou cache + minimizado, 96,2% →
  87,7% em 0,09 s, leitor e outro vivos. Regressões: lote
  teimoso 1,12 s, documento vivo; família 88,1%, outro
  vivo. Foto HQ 1920x1200 relógio real 06:46 em
  hidden_files/computador-retro-guardiao-visivel.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade ainda
  não medido. Próxima rodada: só exe/desempenho.

- **Guardião: travando abaixo de 90% também fecha o que
  não é útil** (2026-12-24 06:24, só exe/desempenho,
  visual parado): com zram/swap o % mente — 88% e o PC já
  travando relendo swap de HD (pressão PSI 25 = 25% do
  tempo com tarefa parada esperando RAM). O gatilho de
  pressão antigo exigia uso ≥90%: no teste (PC simulado
  de 1 GB, 88,4%, PSI 25, documento de 99 MB protegido +
  cache de 34 MB + outro parado de 39 MB) nada fechou e
  o uso ficou 88,4% travando, com o guardião só olhando.
  Agora pressão alta (PSI ≥15) a partir de 80% age igual
  aos 95%, com alvo de cair 5 pontos nessa rodada (piso
  80%; fechar "até 90%" não liberaria nada): fechou cache
  + outro parado, 88,4% → 81,2% em 0,1 s, documento vivo.
  Controle: 88,4% sem pressão (PSI 0) não fechou nada à
  toa. Regressões: lote teimoso 1,11 s, documento vivo;
  família 88,1%, outro vivo. Foto HQ 1920x1200 relógio
  real 06:24 em hidden_files/computador-retro-guardiao-psi.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: .exe aberto não é Wine ocioso**
  (2026-12-24 06:04, só exe/desempenho, visual parado): o
  comando real de um programa no Wine é só o caminho dele
  (tipo `C:\Jogos\jogo.exe`), sem a palavra "wine" — e a
  detecção antiga exigia ".exe" E "wine" no comando. No
  teste (PC simulado de 1 GB, pico 95,1%: wineserver de
  65 MB com jogo.exe de 74 MB aberto + cache de 34 MB +
  outro parado de 39 MB) o antes achou o Wine ocioso com
  o jogo aberto, fechou cache + wineserver e o jogo
  morreu junto (uso despencando pra 77,9%); o .exe sozinho
  também entrava na fila de app parado. Agora `_exe_em_uso`
  reconhece o .exe pelo nome/caminho do programa (menção a
  .exe no meio de comando de script não conta, infra tipo
  services.exe não conta): .exe aberto é app em uso — não
  fecha e segura a infra de pé; só Wine ocioso de verdade,
  sem nenhum .exe, volta pra RAM. Depois fechou cache +
  outro parado, 95,1% → 87,9% em 0,11 s, jogo e Wine vivos.
  Regressões: lote teimoso 1,08 s, documento vivo; família
  88,1%, outro vivo. Foto HQ 1920x1200 relógio real 06:04
  em hidden_files/computador-retro-guardiao-exe-uso.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade ainda
  não medido. Próxima rodada: só exe/desempenho.

- **Guardião: marca do OOM não fica pra sempre**
  (2026-12-24 05:45, só exe/desempenho, visual parado): no
  aperto o guardião marca o descartável pro kernel matar
  primeiro (oom_score_adj), mas a marca nunca voltava. No
  teste (uso simulado 85%, sem fechar ninguém: app parado
  marcado 500, cache 350) o app voltou a ser útil —
  documento aberto pra escrita — e continuou 500, na frente
  do cache parado na fila do kernel; com o uso caindo pra
  50%, as marcas continuavam lá. Agora quem deixa de ser
  descartável é desmarcado (500 → 0; voltar a zero o dono
  pode, negativo é que pede root), uso abaixo de 80% limpa
  todas as marcas e o próximo aperto remarca na primeira
  foto, e a revisão das marcas é de 10 em 10 s (a marca
  apareceu em 4,3 s no teste, antes 30,3 s). PID
  reaproveitado não herda desmarcação. Cache seguiu 350 no
  aperto e limpou na folga, ninguém fechado. Regressões:
  lote teimoso 1,08 s, mesmos 3, documento vivo; família
  88,1%, outro vivo. Foto HQ 1920x1200 relógio real 05:45
  em hidden_files/computador-retro-guardiao-marca.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade ainda
  não medido. Próxima rodada: só exe/desempenho.

- **Guardião: documento no pendrive também é trabalho**
  (2026-12-24 05:26, só exe/desempenho, visual parado): a
  proteção de trabalho não salvo só olhava arquivo aberto pra
  escrita dentro da pasta pessoal — documento num pendrive
  (/media) ou outro HD (/mnt) não protegia nada. No teste
  (PC simulado de 1 GB, pico 95,0%: app parado de 84 MB com
  documento externo aberto pra escrita + cache de 34 MB +
  outro parado de 39 MB) o antes fechava cache + app do
  documento externo (95,0% → 83,3%, trabalho não salvo
  junto). Agora arquivo de verdade aberto pra escrita em
  qualquer disco protege igual; terminal, log e cache do
  sistema continuam sem proteger ninguém (conferido: /tmp e
  /dev/null não protegem, externo protege). Depois fechou
  cache + outro parado, app vivo, 95,0% → 87,8% em 0,11 s.
  Regressões: lote teimoso 1,12 s, mesmos 3 fechados,
  documento vivo; família 88,1%, outro vivo. Foto HQ
  1920x1200 relógio real 05:26 em
  hidden_files/computador-retro-guardiao-externo.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade ainda
  não medido. Próxima rodada: só exe/desempenho.

- **Guardião: peso é da família que morre junto — 3 mortos
  → 2** (2026-12-24 05:04, só exe/desempenho, visual
  parado): fechar manda SIGTERM em pai + filhos, mas o peso
  do candidato era só o do pai e o filho parado entrava
  como candidato separado. No teste (PC simulado de 2 GB,
  pico 95,5%: pai parado de 45 MB com filho parado de
  69 MB + cache de 34 MB + outro parado de 59 MB) o antes
  fechava cache + filho + outro — 3 mortos e o pai órfão
  vivo (95,5% → 87,5%) — pra liberar o que cache + família
  (45+69=114 MB) já liberava. Agora o peso do candidato é
  o da família inteira, filho de candidato sai da fila (já
  morre com o pai; cache dentro de app parado continua
  fechável sozinho) e o lote pula quem já está coberto por
  um pai do lote: depois fechou cache + pai/família, outro
  vivo, 95,5% → 88,1% em 0,09 s. Regressões: lote teimoso
  1,08 s, mesmos 3 fechados, documento/pai vivos; filho
  útil (música) vivo, 89,5%. Foto HQ 1920x1200 relógio real
  05:04 em hidden_files/computador-retro-guardiao-familia.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião: filho útil não morre com o pai parado**
  (2026-12-24 04:45, só exe/desempenho, visual parado): a
  rodada anterior protegia filho de documento/trabalho
  aberto, mas filho simplesmente ÚTIL — tocando música,
  baixando, renderizando — ainda morria junto quando o pai
  parado fechava (SIGTERM vai na família inteira). No teste
  (PC simulado de 1 GB, pico 95,1%: pai parado de 95 MB com
  filho tocando música de 39 MB a ~3% de CPU + cache de
  34 MB + outro parado de 79 MB) o antes fechava cache +
  pai e a música morria junto (95,1% → 86,7%). Agora filho
  com CPU de verdade na janela (≥0,5% de um núcleo; a
  acordada de timer de 0,4% não conta, e sem janela medida
  não julga) segura o pai fora da fila: depois fechou
  cache + outro parado, 95,1% → 89,5% em 0,14 s, pai e
  música vivos. Regressões: lote teimoso 1,10 s, mesmos 3
  fechados; filho editor protegido vivo (89,2%). Foto HQ
  1920x1200 relógio real 04:45 em
  hidden_files/computador-retro-guardiao-filho-util.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Guardião não derruba o filho protegido junto**
  (2026-12-24 04:27, só exe/desempenho, visual parado): a
  proteção de trabalho não salvo olhava só o processo
  candidato, mas fechar manda SIGTERM na família inteira —
  app parado que tinha aberto um editor com documento aberto
  pra escrita dentro dele derrubava o editor junto. No teste
  (PC simulado de 1 GB, pico 95,1%: pai parado de 85 MB com
  filho editor de 44 MB + cache de 34 MB + outro parado de
  84 MB) o antes fechava cache + pai e o filho morria junto
  (95,1% → 87,0%, trabalho não salvo e tudo). Agora
  candidato com filho protegido, de documento, com trabalho
  aberto ou .exe em uso sai da fila (mapa de filhos montado
  uma vez por classificação, trabalho aberto com cache por
  processo) e o guardião fecha o próximo: depois fechou
  cache + outro parado, 95,1% → 89,2% em 0,14 s, pai e
  editor vivos. Regressão do lote teimoso: 1,11 s, mesmos 3
  fechados, documento/pai vivos. Foto HQ 1920x1200 relógio
  real 04:27 em hidden_files/computador-retro-guardiao-
  filho.png. Só local, nada GitHub/Drive; no Core 2 Duo de
  verdade ainda não medido. Próxima rodada: só
  exe/desempenho.

- **Guardião julga pelo peso real, não pelo RSS: 2 apps
  mortos → 1** (2026-12-24 04:10, só exe/desempenho, visual
  parado): página compartilhada (biblioteca, cache mapeado,
  abas do mesmo navegador) conta no RSS de todo mundo, então
  app parado de RSS 145 MB com 126 MB compartilhados com o
  documento da frente libera só 19 MB ao fechar. No teste
  (PC simulado de 1 GB, pico 95,8%, esse app + outro parado
  de RSS 110 MB/104 MB privados + documento protegido) a
  fila pelo RSS fechava o de 145 primeiro, continuava acima
  de 90% e fechava o outro também — uso despencou pra
  83,5%, dois apps mortos pelo preço de um. Agora o peso é
  o que volta ao fechar: Private_Clean+Private_Dirty do
  smaps_rollup (só nos candidatos, ~0,09 ms cada) mais
  SwapPss × 0,35 — app parado que o zram já comprimiu tem
  RSS pequeno e sumia do radar abaixo do mínimo de 30 MB,
  mas fechar ele devolve o espaço comprimido. Fila, lote e
  aviso usam o peso; descartável (cache/Wine/aba) fecha a
  partir de 10 MB reais, app parado só a partir de 30 MB.
  Depois: fechou só o app privado, 95,8% → 85,4% em 0,1 s,
  compartilhado e documento vivos. Regressão do lote
  teimoso: 1,12 s, mesmos 3 fechados, documento/pai vivos.
  Foto HQ 1920x1200 relógio real 04:10 em
  hidden_files/computador-retro-guardiao-peso.png. Só local,
  nada GitHub/Drive; no Core 2 Duo de verdade ainda não
  medido (swap real não deu pra fabricar nesta máquina:
  MADV_PAGEOUT ignorado, fator 0,35 é estimativa do zstd).
  Próxima rodada: só exe/desempenho.

- **Guardião: acordar à toa não é ser útil — preso em 93,4%
  → 86,0% em 0,1 s** (2026-12-24 03:54, só exe/desempenho,
  visual parado): o julgamento de "app parado" era tempo
  desde a última CPU, e qualquer acordada de timer (40 ms a
  cada 10 s = 0,4% de um núcleo) zerava o contador a cada
  foto — app pesado em segundo plano virava imortal. No
  teste (PC simulado de 2 GB, pico 95,8%: cache de 48 MB +
  app de 148 MB acordando à toa + documento de 98 MB
  protegido) o guardião fechava só o cache e o uso ficava
  preso em 93,4%, acima do alvo de 90% e abaixo do gatilho
  de 95%, sem nunca sair do aperto. Agora "parado" é taxa:
  amostras de CPU numa janela de 3 min, menos de 0,5% de um
  núcleo nela (com idade maior que a janela; recém-aberto
  não é julgado) é parado mesmo acordando, e o aviso diz a
  taxa ("0,4% de CPU em 3 min"). Depois: 95,8% → 86,0% em
  0,1 s fechando cache + app, documento vivo. Música
  tocando a 3% de CPU conferida fora dos candidatos; app da
  frente/documento/arquivo aberto pra escrita seguem
  protegidos. A amostra logo antes da janela entra na
  conta, senão a foto de 15 em 15 s na folga deixava o span
  curto demais pra julgar. Regressão do lote teimoso:
  1,08 s igual. Foto HQ 1920x1200 relógio real 03:54 em
  hidden_files/computador-retro-guardiao-acordado.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade ainda
  não medido. Próxima rodada: só exe/desempenho.

- **Guardião fecha em lote: sair do aperto 7,44 s → 1,08 s**
  (2026-12-24 03:24, só exe/desempenho, visual parado): o
  guardião fechava um candidato por vez, esperando 2 s de
  cada processo teimoso (que ignora SIGTERM) em fila, e
  processo parado (SIGSTOP) nem recebia o SIGTERM sem
  SIGCONT — com o PC em 95%+, isso segurava o aperto por
  segundos. Agora ele calcula quantos MB faltam pra cair
  abaixo de 90%, manda SIGTERM + SIGCONT no lote inteiro
  de uma vez, espera uma graça só (cache/Wine/aba 1 s, app
  parado 2 s) e SIGKILL só nos teimosos que sobraram, se a
  pressão continuar; se o lote liberou menos que o RSS
  prometia (página compartilhada), a volta seguinte fecha
  o próximo. Sem margem: a margem de 10% fechava um cache
  a mais que o necessário no teste e foi tirada. Medido
  com processos reais, PC simulado de 2 GB, pico 95,7%
  (1 cache parado de 59 MB + 4 teimosos de 39 MB +
  documento de 99 MB protegido): antes 7,44 s acima de
  90%, depois 1,08 s fechando os mesmos 3 (repetido:
  1,08 s); cache cooperativo sai em 0,06 s fechando só os
  3 necessários de 5; documento vivo nos dois. Foto HQ
  1920x1200 relógio real 03:24 em
  hidden_files/computador-retro-guardiao-lote.png. Só
  local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **Vigia da Dock sem nascer processo à toa: parado
  1,66% → 0,56% de um núcleo** (2026-12-24 03:03, só
  exe/desempenho, visual parado): o daemon que decide se a
  Dock abre/esconde olha a cada 0,6 s e, apesar do comentário
  "não fica martelando", cada olhada nascia um
  `gsettings get` (processo filho) mesmo sem nada mudar, e
  relia o config.json inteiro. Medido com gsettings de
  verdade, 100 olhadas no mesmo modo: 4,55 ms/olhada
  (6.000 olhadas/hora = ~28 s de CPU de filhos por hora
  parado nesta máquina rápida) → 0,00 ms, com o modo
  guardado na memória e o gsettings conferido só 1x por
  minuto ou quando o modo decidido muda. Daemon de verdade
  no Xvfb, 12 s parado: 1,66% → 0,56% de um núcleo (CPU dos
  filhos 139 ms → 17 ms). Config com cache por data+tamanho
  (mesmo truque da Ilha; editar vale na hora). Conferido:
  trocar de modo aplica na hora com os delays da Dock
  escondida, mudança feita por fora é corrigida na
  reconferência de 60 s, config sumindo devolve padrão,
  `COMPUTADOR_RETRO_VIGIA_SEM_CACHE=1` volta ao antigo.
  Foto HQ 1920x1200 relógio real 03:03 em
  hidden_files/computador-retro-vigia-sem-gsettings.png.
  Só local, nada GitHub/Drive; no Core 2 Duo/UTM SE nascer
  processo custa bem mais, ainda não medido lá. Próxima
  rodada: só exe/desempenho.

- **Guardião rápido e sem derrubar a sessão: pico fechado
  em 0,10 s** (2026-12-24 02:59, só exe/desempenho, visual
  parado): a primeira versão do guardião dormia 3 s entre
  olhadas na folga — um pico repentino (app pesado abrindo,
  70% → 96% de uma vez) esperava o sono acabar com o PC já
  travando. Agora a olhada barata no /proc/meminfo (~0,02 ms)
  é de 0,25 em 0,25 s e a foto cara de /proc (todos os
  processos) só vem no aperto (≥80%, de 2 em 2 s) ou de
  15 em 15 s na folga. Medido com processos reais e meminfo
  simulado, mediana de 3 picos: cache fechado em
  0,85 s → 0,10 s; parado 30 s com 150 processos:
  0,27% → 0,17% de um núcleo. Com zram a % pode mentir
  (92% mas já travando comprimindo): se a pressão real do
  kernel (PSI, some avg10 ≥15%) vier com uso ≥90%, ele age
  igual — conferido: 92% travando fechou o cache em 0,14 s,
  92% sem travar não fechou nada. **Defeito achado no teste
  e corrigido:** ao fechar um cache, a 1ª versão mandava
  SIGTERM pra família inteira, ancestrais junto — no PC de
  verdade isso derrubaria a sessão/login, o contrário de
  não travar (foi assim que a 1ª tentativa do teste morreu).
  Agora fecha só o processo e os filhos dele, nunca
  pai/sessão/protegidos; conferido com pai vivo. Pressão da
  rodada anterior refeita sem regressão: pico 98% → 86%
  fechando cache + Wine ocioso, app em uso/documento/
  Dock/Ilha vivos, sem reiniciar. Foto HQ 1920x1200 relógio
  real 02:59 em hidden_files/computador-retro-guardiao-rapido.png.
  Só local, nada GitHub/Drive; no Core 2 Duo de verdade
  ainda não medido. Próxima rodada: só exe/desempenho.

- **PC não trava de vez por falta de memória: guardião aos
  95%** (2026-12-24 02:51, prioridade dele das 02:27/02:29;
  só exe/desempenho, visual parado): novo
  `apps/guardiao_memoria.py` (12,7 MB de RAM, só biblioteca
  padrão) olha o uso real (MemAvailable) e, ao bater 95%,
  vê o que continua útil e o que não — protege sistema/
  sessão, Dock, Ilha, barra, app da janela da frente, app
  de documento e quem tem trabalho aberto pra escrita;
  fecha nesta ordem, parando abaixo de 90%: cache/indice,
  .exe/Wine ocioso (só a infra de pé, nenhum programa
  aberto), aba pesada parada, app parado em segundo plano,
  processo suspenso e, por último, o maior parado
  (earlyoom-equivalente, sem earlyoom brigando). SIGTERM
  primeiro, SIGKILL só se a pressão continuar; aviso na
  Ilha com o que fechou, motivo e MB; log em
  memoria.log.jsonl; descartáveis marcados no
  oom_score_adj pra o kernel escolher certo se precisar.
  Rede de segurança `pc/proteger-memoria.sh --aplicar`
  (ligado no instalador do PC, reaproveitando a senha do
  apt): zram de 75% da RAM em zstd, swap de emergência de
  2 GB no HD em prioridade baixa, vm tuning pra pouca RAM
  e guardião em todo login (autostart + abrir/sair do PC).
  Medido com pressão real (processos de verdade alocando/
  tocando páginas, orçamento simulado de 690 MB = a conta
  dos 95% do PC de 2 GB, namespace isolado): antes, sem
  guardião, 95,9% pinado por 8 s sem voltar; rodada 1
  95,9% → 89,4% em 0,5 s fechando só o cache (45 MB);
  rodada 2 com app novo, pico 98,8% → 75,6% em 2,2 s
  fechando Wine ocioso (50 MB) e aba pesada (110 MB);
  sobreviveram app em uso, documento não salvo,
  Dock/Ilha/sistema, app parado e o app novo — recuperação
  sem reiniciar. Foto NOVA HQ 1920x1200 relógio real
  02:51, aviso expandido na Ilha, Terminal com a medição,
  Dock de vidro aberta. Só local, nada GitHub/Drive. No PC
  fraco de verdade (Core 2 Duo, 2 GB, Mint XFCE) ainda não
  medido — é lá que ele vai morar. Próxima rodada: só
  exe/desempenho.

- **Login e Spotlight sem recompilar: Spotlight 2,57 s →
  1,98 s** (2026-12-24 02:31, rodada só de otimização de
  .exe/desempenho; visual parado): a rodada das 01:21 ligou
  os cliques no cache de bytecode, mas o login e o
  Ctrl+Espaço ainda chamavam `python3` direto — cada boot
  recompilava Ilha/Dock/Barra e cada Spotlight recompilava
  o apps_v9.py inteiro (893 KB). Medido localmente (Xvfb,
  mediana de 6): Spotlight tecla→janela 2,57 s → 1,98 s;
  compilar→ler do cache (CPU, mediana de 7): apps_v9.py
  292 ms → 6 ms, ilha.py 24 ms → 1 ms,
  configuracao_inicial.py 21 ms → 1 ms, dock_vidro.py
  7 ms → 0 ms, tela_inicial.py 6 ms → 0 ms,
  barra_menus.py 2 ms → 0 ms. Ligado em: autostarts
  (Dock, Ilha, Barra, vigia, configuração inicial, Muse),
  atalho Ctrl/Super+Espaço, .desktop
  Biblioteca/Spotlight/Lixeira, Dock após atualizar e no
  PC fraco (abrir/sair/tela inicial, com os pgrep/pkill
  acompanhando o novo comando). Conferido: gerar os
  autostarts numa casa limpa (34 comandos pelo abridor),
  sintaxe ok. Foto NOVA HQ 1920x1200 relógio real 02:31,
  Terminal com a medição, Ilha preta fechada, Dock de
  vidro aberta. Só local, nada GitHub/Drive. No iPad/UTM
  SE e no PC fraco compilar custa bem mais que aqui,
  ainda não medido lá. Próxima rodada: só exe/desempenho.

- **Parado não acorda à toa: Ilha+Dock 1,85% → 0,50% de um
  núcleo** (2026-12-24 02:12, rodada só de otimização de
  .exe/desempenho; visual parado): a Ilha acordava 30x/s
  pra conferir que nada mudou e a Dock 25x/s conferindo
  se algum ícone estava pulando — no UTM SE emulado e no
  PC fraco (Core 2 Duo, 2 GB) acordar custa bem mais.
  Medido localmente, 20 s parado: Ilha 1,05% → 0,30% e
  Dock 0,80% → 0,20% de um núcleo. Ilha com ritmo
  adaptativo (expandindo 33 ms, música 110 ms — a
  barrinha já era 8 quadros/s —, contagem acordando na
  virada do segundo, parada 250 ms; evento novo e clique
  chamam despertar() e animam na hora, latência
  evento→expandir igual no mesmo teste: 0,43–0,58 s
  antes, 0,45–0,50 s depois) e config/evento/Foco só
  relendo quando o arquivo muda (data+tamanho), não 5x/s.
  Dock: o pulo só agenda enquanto o ícone pula, o clique
  religa. Conferido: notificação expande/recolhe, Foco
  liga/desliga na pílula, timer zera com aviso, desligar
  a Ilha na config fecha o daemon, clique na Dock pula e
  para, --teste da Ilha e do Foco ok. Foto NOVA HQ
  1920x1200 relógio real 02:12, Terminal com a medição,
  Ilha preta fechada, Dock de vidro aberta. Só local,
  nada GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Vigia da Dock sem processo filho: 89,7 ms → 1,4 ms por
  olhada** (2026-12-24 01:43, rodada só de otimização de
  .exe/desempenho; visual parado): a Dock olha as janelas
  abertas pra saber se esconde — o vigia a cada 0,6 s e a
  própria Dock a cada 0,7 s — e cada olhada chamava
  xdotool/xprop ~4x por janela. Medido localmente com 8
  janelas abertas: 89,7 ms/olhada (mediana de 20), 78 ms de
  CPU só dos processos filhos; a 3,1 olhadas/s isso é ~24%
  de um núcleo gasto pra sempre só vigiando nesta máquina
  rápida — no UTM SE emulado e no PC fraco (Core 2 Duo,
  2 GB) cada processo filho custa bem mais. Agora
  `janelas_de_app()` lê direto na libX11 (ctypes, conexão
  reaproveitada, tratador de erro pra janela que fecha no
  meio da varredura): 1,4 ms/olhada (mediana de 50), nenhum
  processo filho, ~0,4% de núcleo. Mesmas 7 janelas de app
  vistas dos dois jeitos (barra/ilha fora, filtro igual);
  300 varreduras com janela abrindo/fechando sem cair; se a
  libX11 não abrir, volta sozinho pro xdotool antigo
  (COMPUTADOR_RETRO_VIGIA_XDOTOOL=1 força o antigo). Foto
  NOVA HQ 1920x1200 relógio real 01:43, Terminal com a
  medição, Ilha preta fechada, Dock de vidro aberta. Só
  local, nada GitHub/Drive. Próxima rodada: só
  exe/desempenho.

- **Prefixo do Wine já nasce enxuto: 651 MB → 59 MB, duas
  primeiras aberturas 16,12 s → 7,97 s** (2026-12-24 01:32,
  rodada só de otimização de .exe/desempenho; visual
  parado): antes o wineboot copiava ~600 MB de DLLs para
  dentro do prefixo e o enxugar varria tudo na segunda
  abertura. Agora `enxugar-prefixo-exe.py --preparar` cria
  os links (system32, syswow64 e drivers/*.sys) ANTES do
  wineboot, só em prefixo novo (sem system.reg) — ele não
  copia nada. Ligado no `abrir-exe` e no `instalar-exe.sh`;
  desliga com COMPUTADOR_RETRO_EXE_ENXUGAR=0. Medido
  localmente (Wine 9.0, 3 prefixos novos de cada jeito,
  mediana): 1ª abertura 8,38 s → 7,86 s, prefixo ao nascer
  651 MB → 59 MB, 2ª abertura 7,74 s (enxugando) → 0,11 s.
  Conferido: hostname.exe real abre (rc=0) nos 3 prefixos
  novos e prefixo que já existe não é tocado. Honestidade:
  nesta máquina de teste sem wine32, programa com janela
  não abre em prefixo novo nem do jeito antigo nem do
  novo — limitação do teste, já registrada; no iPad/UTM SE
  e no PC fraco copiar 600 MB custa bem mais que aqui,
  ainda não medido lá. Foto NOVA HQ 1920x1200 relógio real
  01:32, Terminal com a medição, Ilha preta fechada, Dock
  de vidro aberta. Só local, nada GitHub/Drive. Próxima
  rodada: só exe/desempenho.

- **Apps abrem sem recompilar: Relógio 0,687 s → 0,220 s**
  (2026-12-24 01:21, rodada só de otimização de
  .exe/desempenho; visual parado): o Python só guarda o
  bytecode compilado de módulo importado — o arquivo
  principal do app era recompilado inteiro a cada clique.
  Só compilar o apps_v9.py (893 KB) custava 294 ms de CPU
  aqui antes da janela aparecer; no UTM SE emulado isso
  vira segundos por clique. Novo `apps/abrir_app.py` guarda
  o bytecode em ~/.cache/computador-retro/bytecode/
  conferindo data+tamanho da fonte (editou o app, recompila
  uma vez e atualiza sozinho — conferido editando um app de
  teste). Medido localmente, clique até a janela, mediana
  de 5: Relógio 0,687 s → 0,220 s (RAM 125 → 75 MB),
  Calculadora 0,210 s → 0,152 s (42 → 38 MB), Ajustes
  0,250 s → 0,164 s (95 → 84 MB). Cache de 2,7 MB, 31 apps
  pré-compilados em 0,76 s uma vez; no login
  (aquecer-cache.sh) a conferência leva 33 ms e só
  recompila o que mudou. 39 comandos ligados no abridor:
  Dock, Biblioteca/Spotlight (lista de apps), barra de
  menus, tela inicial, Launcher, Muft e Atalhos (inclusive
  o .desktop que ele gera). Desliga com
  COMPUTADOR_RETRO_SEM_CACHE=1. No iPad/UTM SE e no PC
  fraco o ganho tende a ser maior, ainda não medido lá.
  Foto NOVA HQ 1920x1200 relógio real 01:21, Terminal com a
  medição, Ilha preta fechada, Dock de vidro aberta. Só
  local, nada GitHub/Drive. Próxima rodada: só
  exe/desempenho.

- **Prefixo do Wine enxuto: 690 MB → 75 MB** (2026-12-24
  01:08, rodada só de otimização de .exe/desempenho; visual
  parado): o wineboot copiava todas as DLLs do Wine para
  dentro do prefixo, cópias idênticas às já instaladas no
  sistema. Novo `enxugar-prefixo-exe.py`: cada cópia idêntica
  (tamanho + conteúdo conferidos) vira link para o original —
  medido localmente (Wine 9.0): 708 cópias viraram link,
  616 MB liberados, prefixo de 690 MB para 75 MB, enxugar
  uma única vez em 8,3 s nesta máquina, reabrir o mesmo .exe
  igual (0,065 s, mediana). Conferido: notepad.exe abre no
  prefixo enxuto, os links sobrevivem à atualização do Wine
  (prefixo continua 74 MB), DLL trocada por instalador tem
  conteúdo diferente e nunca é linkada, e o Wine do sistema
  fica intacto. Vale na instalação (`instalar-exe.sh`, depois
  do wineboot) e uma vez no `abrir-exe` para quem já tinha
  prefixo (marca `.computador-retro-enxuto`); desliga com
  COMPUTADOR_RETRO_EXE_ENXUGAR=0. Honestidade: nesta máquina
  de teste sem wine32, prefixo novo não abre programa com
  janela nem gordo nem enxuto — limitação do teste, não do
  enxugar; no UTM SE/iPad e no PC fraco o disco liberado é o
  mesmo tipo de ganho, ainda não medido lá. Foto NOVA HQ
  1920x1200 relógio real 01:08, Terminal com a medição, Ilha
  preta fechada, Dock de vidro aberta. Só local, nada
  GitHub/Drive. Próxima rodada: só exe/desempenho.

- **.exe reabre quase na hora: servidor do Wine vivo por
  5 minutos** (2026-12-24 00:24, primeira rodada só de
  otimização de .exe/desempenho pedida às 00:01; visual
  parado): o caro não era o programa, era subir
  wineserver + services + explorer do zero a cada clique.
  Medido localmente com .exe real (Wine 9.0): reabrir o
  mesmo .exe caiu de 2,08 s (mediana de 5) para 0,064 s,
  a 1ª abertura criando o prefixo de 12,38 s para
  10,46 s, e ler o cabeçalho PE trocou python3 (28 ms)
  por od (3 ms). Custo honesto: 85 MB de RAM (PSS)
  parados nesses 5 minutos, depois o servidor morre
  sozinho e libera; desliga com
  COMPUTADOR_RETRO_EXE_TEMPO=0. Também sem
  winemenubuilder varrendo menu e sem debug do Wine
  (WINEDEBUG=-all), no abrir-exe e no instalar-exe.sh.
  Conferido: notepad.exe abre de verdade, instalador
  32-bit vai pro wine, 64-bit pro wine64, .msi pro
  msiexec. No UTM SE/iPad e no PC fraco o ganho tende a
  ser maior, mas ainda não foi medido lá. Foto NOVA HQ
  1920x1200 relógio real 00:23, Terminal com a medição,
  Ilha preta fechada, Dock de vidro aberta. Só local,
  nada GitHub/Drive. Próxima rodada: só exe/desempenho.

- **Ajustes ganham Favoritos e o menu de botão direito,
  igual ao MacBook** (2026-12-24 00:08, rodízio depois da
  Calculadora de 2026-12-23 23:57; futebol pausado):
  botão direito numa seção da lateral seleciona ela e
  abre a seção (atual), Adicionar/Remover dos Favoritos,
  Copiar Nome da Seção, Buscar nos Ajustes e Ir para com
  submenu (Geral/Aparência/Papel de Parede/Atualizações/
  Exportar, o atual marcado e desligado). Favorito
  aparece no bloco Favoritos logo abaixo da conta e
  continua no lugar dele na lista; sem favorito o bloco
  some, e buscando ele some pra não duplicar seção.
  Salva em ajustes_favoritos no config.json. Botão
  direito no painel abre Copiar Título da Página, Buscar,
  favoritar a página atual, Cor de Destaque com submenu
  (as 8 cores, a atual marcada e desligada, vale na
  hora) e Ir para. Na busca, botão direito abre Colar
  (filtra na hora) e Limpar Busca, desligados sem uso.
  Conferido clicando: adicionar Wi-Fi gravou ["wifi"] e
  remover voltou [], Cor de Destaque > Verde gravou
  verde, copiar "Aparência" e colar na busca filtrou só
  ela, Ir para > Papel de Parede abriu a página. Foto
  NOVA HQ 1920x1200 relógio real 00:08, Favoritos com
  Aparência/Papel de Parede na lateral, menu e submenu
  Cor de Destaque abertos com Azul (atual), Ilha preta
  fechada, Dock recolhida (mouse no menu). Só local,
  nada GitHub/Drive. Próxima rotação: Fototeca.

## Não publicado (local) — 2026-12-23

- **Calculadora ganha o menu de botão direito, igual ao
  MacBook** (2026-12-23 23:47, rodízio recomeçando na
  Calculadora depois da Ilha Dinâmica de 2026-12-21 13:19;
  Gustavo despausou o Computador Retrô e pausou o futebol;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito no visor ou nos botões abre
  Copiar Resultado, Colar Número (desligado sem número
  copiado), Limpar Entrada/Tudo, Modo com submenu
  (Básica/Científica/Programador, o atual marcado e
  desligado), Converter, Histórico e Limpar Histórico em
  vermelho (desligado se vazio). Numa conta do Histórico,
  o botão direito seleciona ela e abre Usar Resultado,
  Copiar Resultado e Apagar Conta em vermelho. Conferido
  clicando: copiar o 810 pelo menu, limpar e colar pelo
  menu voltou 810 no visor; Modo > Científica abriu a
  grade científica; Usar Resultado pôs 810 da conta e
  Apagar Conta tirou ela do JSON. Foto NOVA HQ 1920x1200
  relógio real 23:57, menu e submenu Modo abertos com
  Básica (atual), 18 × 45 = 810 no visor, Ilha preta
  fechada, Dock recolhida (mouse no menu). Só local, nada
  GitHub/Drive. Próxima rotação: Ajustes.

## Não publicado (local) — 2026-12-21

- **Ilha Dinâmica ganha o menu de botão direito**
  (2026-12-21 13:19, rodízio depois do Spotlight das
  12:59; expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito na pílula abre Expandir/
  Recolher Ilha, Mostrar Música/Timer (ou Cronômetro)/
  Foco só do que está vivo, Tirar Música da Ilha, Ocultar
  Timer da Ilha (ele continua contando no Relógio, nada é
  cancelado), Tamanho e Posição com submenu e o atual
  marcado e desligado (grava na mesma config dos Ajustes
  e aplica na hora, sem reiniciar a Ilha) e Desativar Ilha
  Dinâmica em vermelho (religa em Ajustes > Ilha
  Dinâmica). Antes o botão direito tirava a música em
  silêncio, sem aviso. O menu abre logo abaixo da pílula
  (embaixo, logo acima dela, e a pílula embaixo agora
  flutua acima da Dock em vez de ficar por cima dos
  ícones), e menu aberto não esconde mais a Dock.
  Conferido clicando: Expandir abriu o timer (Termina às
  hora real), Mostrar Música abriu a música, Tirar Música
  deixou só o timer, Ocultar Timer deixou só a música,
  Grande gravou ilha_tamanho na config e engrossou a
  pílula, Embaixo gravou ilha_posicao e desceu a pílula
  pra cima da Dock, Desativar gravou ilha_dinamica false
  e a pílula sumiu; `ilha.py --teste` cobre gravação sem
  apagar as outras chaves e os itens de cada estado.
  Foto NOVA HQ 1920x1200 relógio real 13:34, música +
  timer na pílula, menu e submenu Tamanho abertos com
  Normal (atual), Dock de vidro aberta. Só local, nada
  GitHub/Drive. Próxima rotação: Calculadora (recomeça).

- **Spotlight ganha Buscas recentes, igual ao MacBook**
  (2026-12-21 12:59, rodízio depois do Terminal das 12:39;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): o que você busca e abre/executa a partir do
  Spotlight fica guardado neste aparelho
  (spotlight-buscas.json, máximo 12; repetir a mesma busca,
  com ou sem acento, só traz pro topo e soma na contagem;
  ação destrutiva só entra depois de confirmar; busca de
  1 letra não entra). Ao abrir o Spotlight vazio, a seção
  Buscas recentes mostra as 3 últimas com relógio desenhado
  em tile roxo, quando foi e quantas vezes ("há 18 min ·
  4 vezes · Enter busca de novo"); tocar ou Enter refaz a
  busca com o primeiro resultado selecionado, o × apaga uma
  e o Limpar do cabeçalho apaga tudo. Com as buscas na tela,
  Copiados e Ações rápidas mostram 2 pra o cartão não
  passar da altura da tela. Desliga em Ajustes > Busca >
  Buscas Recentes (desligado, nada novo é anotado e a seção
  some). Comando novo: `spotlight_buscas.py listar/limpar`.
  Conferido clicando: tocar em "chaveiro cássia" refez a
  busca, × tirou o "125 + 375" do JSON, Limpar zerou,
  buscar "notas" e abrir pôs "notas" no topo do arquivo e
  --teste cobre dedupe com acento, contagem e limites.
  Foto NOVA HQ 1920x1200 relógio real 13:07, buscas/copiados
  semeados na casa de teste pra foto. Só local, nada
  GitHub/Drive. Próxima rotação: Ilha Dinâmica.

- **Terminal ganha o menu de botão direito, igual ao macOS**
  (2026-12-21 12:39, rodízio depois do Relógio das 12:19;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito no texto foca o painel clicado
  e abre Copiar (só com seleção), Colar (só com algo
  copiado; entra na linha do comando sem rodar sozinho,
  quebra de linha vira espaço), Selecionar Tudo, Buscar
  (com a seleção preenchida), Marcas, Perfil com submenu
  (o atual marcado e desligado), Nova Aba, Dividir
  Painel/Fechar Divisão, Limpar, Salvar Saída como Texto
  em Downloads (sem sobrescrever, com aviso) e Fechar Aba
  em vermelho. Cmd+C/V/A do MacBook viram Ctrl+Shift+C/V/A
  (Ctrl+C continua cancelando). Conferido clicando: copiar
  pelo menu e colar pelo teclado pôs o trecho na linha,
  colar pelo menu trouxe tudo numa linha só sem executar,
  Perfil Oceano salvou no terminal-perfil.txt, Dividir
  abriu o segundo painel, Limpar zerou a tela, Salvar
  criou saida-terminal-20261221-125238.txt em Downloads
  com a saída inteira e Fechar Aba fechou a janela. Foto
  NOVA HQ 1920x1200 relógio real 12:53, menu e submenu
  Perfil abertos com seleção visível e Colar desligado.
  Só local, nada GitHub/Drive. Próxima rotação: Spotlight.

- **Relógio ganha o menu de botão direito, igual ao macOS**
  (2026-12-21 12:19, rodízio depois do Calendário das
  11:59; expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito num alarme abre Desativar/
  Ativar Alarme, Duplicar Alarme, Repetir com submenu
  (Nunca, Todo Dia, Dias Úteis, Fins de Semana, o atual
  marcado e desligado) e Apagar Alarme em vermelho.
  Numa cidade do Relógio Mundial: Mover para Cima/Baixo
  (reordena de verdade, a local fica no topo e traz
  Adicionar Cidade) e Remover Cidade em vermelho. Num
  timer recente: Iniciar Timer (começa a contar na hora),
  Usar de Novo e Remover dos Recentes em vermelho. Tudo
  salvo nos JSON do Relógio. Conferido clicando:
  desativar e duplicar o 06:30 gravaram no
  relogio-alarmes.json, Repetir Dias Úteis pôs ele seg a
  sex, apagar tirou ele do arquivo, Mover para Baixo
  trocou Nova York com Londres no relogio-cidades.json,
  Iniciar Timer pôs o 25:00 pra contar e Remover dos
  Recentes tirou ele do relogio-timers.json. Foto NOVA
  HQ 1920x1200 relógio real 12:41, menu e submenu Repetir
  abertos sobre o alarme das 06:30. Só local, nada
  GitHub/Drive. Próxima rotação: Terminal.

- **Calendário ganha o menu de botão direito, igual ao macOS**
  (2026-12-21 11:59, rodízio depois do Atalhos das 11:39;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito num evento — na grade do mês,
  na Semana e no cartão da vista Dia — seleciona ele e abre
  o menu com Duplicar Evento (Ctrl+D novo no selecionado),
  Mover para com submenu (Amanhã e Próxima Semana, contando
  do dia do evento), Calendário com submenu (os calendários
  reais, o atual marcado e desligado; mover pra um escondido
  mostra ele de novo), Ver Dia e Apagar Evento em vermelho.
  Botão direito num dia vazio seleciona o dia e traz Novo
  Evento neste Dia (Ctrl+N), Ver Dia e Ir para Hoje
  (desligado se já é hoje). O evento mexido continua
  selecionado onde caiu, e a dica do rodapé avisa do botão
  direito. Conferido clicando: duplicar criou a cópia no
  mesmo dia, Mover para Amanhã pôs o Entregar chaveiros em
  22/12, Calendário trocou ele de Trabalho pra Família,
  Ctrl+D duplicou e Delete apagou a cópia, tudo no
  eventos.json; menu do dia vazio abriu sobre 28/12. Foto
  NOVA HQ 1920x1200 relógio real 12:09, menu e submenu
  Mover para abertos sobre o evento de hoje. Só local, nada
  GitHub/Drive. Próxima rotação: Relógio.

- **Atalhos ganha Recentes de verdade**
  (2026-12-21 11:39, rodízio depois dos Lembretes das
  11:19; expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): toda execução que termina anota no mesmo
  JSON quantas vezes o atalho já rodou e quando foi a
  última (execução que para pedindo confirmação não
  conta). Filtro novo Recentes na linha de pílulas, com
  contador real, mostrando só quem já executou, do último
  uso pro mais antigo, com o título "Usados
  recentemente"; quem nunca rodou não entra inventado e
  o estado vazio explica onde os usados vão aparecer. O
  rodapé de cada cartão mostra o último uso e a contagem
  ("hoje 11:33 · 6 vezes", "ontem 09:45 · 9 vezes",
  "19/12 09:45 · 12 vezes"), botão direito no cartão
  ganha Remover dos Recentes (zera contagem e última vez)
  e cópia duplicada nasce sem histórico. Comando novo:
  `atalhos_usuario.py recentes`. Conferido clicando:
  executar o Orçamento rápido subiu a contagem de 9 pra
  10 com a hora de agora gravada, e Remover dos Recentes
  zerou o Imprimir chaveiro no JSON; --teste cobre
  registrar, não contar confirmação, ordem, duplicar sem
  histórico e limpar. Foto NOVA HQ 1920x1200 relógio real
  11:45, filtro Recentes aberto com 7 atalhos ordenados.
  Só local, nada GitHub/Drive. Próxima rotação:
  Calendário.

- **Lembretes ganha o menu de botão direito, igual ao macOS**
  (2026-12-21 11:19, rodízio depois das Notas das 10:59;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito num lembrete seleciona ele e
  abre o menu com Concluir/Reabrir Lembrete,
  Sinalizar/Remover Sinalização, Adiar para com submenu
  (Amanhã, Próxima Semana e Remover Data — mantém a hora
  marcada, ou cai às 09:00 se estava sem data ou vencido;
  adiar um concluído reabre ele), Prioridade com submenu
  (Nenhuma, Baixa (!), Média (!!), Alta (!!!), a atual
  marcada e desligada), Mover para Lista com submenu (as
  listas reais, incluindo as criadas por você, a atual
  marcada e desligada), Duplicar (Ctrl+D), Detalhes…
  (Ctrl+I) e Apagar Lembrete em vermelho (Ctrl+Backspace
  novo, fora dos campos de texto, igual ao Cmd+Delete do
  MacBook). Depois de adiar, mudar a prioridade ou mover
  de lista, o lembrete continua selecionado onde caiu na
  ordenação. Conferido clicando: concluir e sinalizar
  gravaram no lembretes.json, Adiar para Amanhã pôs o
  filamento em 22/12 às 16:30 mantendo a hora, Prioridade
  Alta gravou !!!, mover pôs o filamento em Trabalho,
  duplicar criou a cópia pendente e apagar pelo menu e
  pelo Ctrl+Backspace tiraram do arquivo. Foto NOVA HQ
  1920x1200 relógio real 11:28, menu e submenu Adiar
  abertos sobre o Comprar filamento PLA verde. Só local,
  nada GitHub/Drive. Próxima rotação: Atalhos.

- **Notas ganham o menu de botão direito, igual ao macOS**
  (2026-12-21 10:59, rodízio depois da Biblioteca das 10:39;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito numa nota — na lista e nos
  cartões da galeria — seleciona a nota clicada e abre o
  menu com Fixar Nota (Desafixar se já estiver fixada),
  Mover para Pasta com submenu (Notas/Ideias/Trabalho, a
  atual marcada e desligada), Duplicar Nota (Ctrl+D),
  Exportar como Texto e Apagar Nota em vermelho
  (Ctrl+Backspace novo, fora do editor e da busca, igual ao
  Cmd+Delete do MacBook). Nas Apagadas Recentemente o menu
  vira Restaurar Nota, Exportar como Texto e Apagar de Vez
  em vermelho. Mover de pasta agora salva antes, avisa no
  rodapé ("Movida para Ideias") e, se a vista filtrava pela
  pasta antiga, abre a primeira nota que sobrou. Título
  "Apagadas Recentemente" da lista menor pra caber inteiro.
  Conferido clicando: fixar gravou fixada no notas.json,
  mover pelo submenu pôs a Lista de compras em Ideias,
  duplicar criou "Lista de compras cópia", apagar mandou
  pras Apagadas, restaurar tirou de lá, e o menu abriu
  também na galeria (Desafixar na nota fixada). Foto NOVA
  HQ 1920x1200 relógio real 11:10, menu e submenu abertos
  sobre a Lista de compras. Só local, nada GitHub/Drive.
  Próxima rotação: Lembretes.

- **Biblioteca ganha Ocultos, igual à App Library nova**
  (2026-12-21 10:39, rodízio depois dos Arquivos das 10:19;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito num app ganhou "Ocultar da
  Biblioteca" com olho cortado desenhado. O app escondido
  sai das Sugestões, dos Adicionados, da categoria dele, da
  lista A-Z e da busca, e fica só na categoria Ocultos no
  fim da grade (grupinho 2x2 direto no papel de parede, só
  aparece se tiver algo escondido), com a explicação
  "Escondidos por você — botão direito num app pra mostrar
  de novo" ao abrir. De lá o mesmo menu vira "Mostrar na
  Biblioteca" (olho aberto) e "Ver em Ocultos"; esvaziar a
  categoria volta pra grade. Guardado em
  biblioteca-ocultos.json. Conferido clicando: ocultar o
  Spotify tirou ele das Sugestões/Entretenimento e pôs em
  Ocultos (JSON gravado), mostrar o AirDrop de volta tirou
  do JSON e buscar "skydive" escondido deu "Nenhum
  aplicativo encontrado". Foto NOVA HQ 1920x1200 relógio
  real 10:46, Ocultos semeados na casa de teste pra foto.
  Só local, nada GitHub/Drive. Próxima rotação: Notas.

- **Arquivos ganha o Agrupar, igual ao Finder do MacBook**
  (2026-12-21 10:19, rodízio depois da Fototeca das 09:59;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão novo desenhado na barra (acende azul
  agrupando) abre o menu Agrupar por — Nenhum, Tipo, Data de
  Modificação, Tamanho ou Etiquetas — e o mesmo está no
  botão direito e nas Opções de Exibição (Ctrl+J ganhou a
  seção Agrupar por, com o "Agora:" mostrando a escolha). A
  lista e a vista em ícones ganham cabeçalho de grupo em
  caixa alta com a contagem real (Pastas, Imagens, Filmes,
  Documentos, Modelos 3D, Arquivos compactados; Hoje,
  Ontem, Esta semana, Últimos 30 dias, Anteriores; faixas
  de tamanho; cor da etiqueta e Sem etiqueta), mantendo a
  ordenação dentro de cada grupo e a zebra reiniciando por
  grupo. O rodapé diz "agrupado por tipo" e a escolha fica
  guardada em arquivos-prefs.json, como o Finder lembra.
  Recentes continua agrupando por dia. Conferido clicando:
  Tipo, Data, Tamanho e Etiquetas agruparam certo com as
  contagens, ícones agrupados por tipo, painel Ctrl+J com
  Tipo marcado e Nenhum voltando à lista solta (prefs
  gravadas em cada troca). Foto NOVA HQ 1920x1200 relógio
  real 10:32, Documentos semeados na casa de teste pra foto.
  Só local, nada GitHub/Drive. Próxima rotação: Biblioteca
  de Aplicativos.

- **Fototeca ganha o Editar, igual ao Fotos do MacBook**
  (2026-12-21 09:59, rodízio depois dos Ajustes das 09:39;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): a foto ampliada ganhou o botão Editar na
  barra (vira Salvar azul editando). O painel da direita tem
  Filtros com miniatura de verdade da foto (Original, Vivo,
  Mono, Noir, Quente, Frio, anel azul no escolhido), Ajustes
  com prévia ao vivo no palco (Brilho, Contraste, Saturação
  e Nitidez de -50 a +50 com o valor do lado), Girar para a
  esquerda (miniaturas giram junto) e Cancelar/Esc descarta.
  Salvar grava no arquivo guardando o original em
  originais-fotos/, então reabrir o Editar mostra Reverter
  ao original de verdade; foto do sistema não edita (botão
  apagado) e editando as setas/tira não trocam de foto.
  Conferido clicando: Vivo + Brilho +20 + Contraste +10 +
  Saturação +30 mudou a prévia, Salvar trocou o arquivo e
  guardou o original, Reverter devolveu o arquivo idêntico
  ao de antes (hash igual) e Girar deixou a foto em pé.
  Foto NOVA HQ 1920x1200 relógio real 10:09, fotos semeadas
  na casa de teste pra foto. Só local, nada GitHub/Drive.
  Próxima rotação: Arquivos.

- **Ajustes > Notificações por app, igual ao MacBook**
  (2026-12-21 09:39, rodízio depois da Calculadora das 09:19;
  expansão do Atalhos pra 576 ações já entregue em 2026-12-19):
  a seção era três interruptores soltos. Agora tem Estilo de
  aviso (Nenhum / Banners / Alertas — Banners somem sozinhos,
  Alertas ficam até clicar, Nenhum só guarda nos Recentes),
  Permitir, Som dos Avisos (som do sistema, se houver) e
  Mostrar na Ilha Dinâmica; Por app com Lembretes, Relógio,
  Atalhos, Calendário, Atualizações e Muse, cada um com ícone
  desenhado, interruptor próprio e estilo próprio (Igual ao
  geral / Banners / Alertas / Nenhum); e Recentes com contador
  real, últimos avisos com data/hora, Enviar aviso de teste e
  Limpar recentes. Tudo ligado na porta única
  foco.notificar() (app inferido pelo título ou passado por
  quem chama — Atalhos avisa como Atalhos), histórico em
  notificacoes-historico.json (30 últimos), Foco continua
  segurando e o banner perdeu a inicial. Conferido clicando:
  popup do Relógio pra Nenhum salvou, interruptor dos
  Lembretes desligou e salvou, aviso de teste expandiu a Ilha,
  mostrou o banner e entrou nos Recentes (2→3); foco --teste
  cobre estilo Nenhum e app desligado. Foto NOVA HQ 1920x1200
  relógio real 09:46, preferências/recentes semeados na casa
  de teste pra foto. Só local, nada GitHub/Drive. Próxima
  rotação: Fototeca.

- **Calculadora: Histórico com busca, dias e apagar uma conta**
  (2026-12-21 09:19, rodízio recomeçando na Calculadora depois
  da Ilha Dinâmica das 08:59; expansão do Atalhos pra 576 ações
  já entregue em 2026-12-19): o Histórico era uma lista solta.
  Agora cada conta guarda o dia em que foi feita e a lista
  agrupa em Hoje / Ontem / data (conta antiga sem data fica em
  Antes), com contador por dia; a pílula Buscar nas contas
  filtra pela expressão ou pelo resultado sem acento (buscar
  45 achou 18 × 45 de hoje e 45 × 12 de ontem, rodapé "2 de 6
  contas"), Enter reusa a primeira que casou, Esc limpa/sai e
  busca sem resultado mostra lupa desenhada com "Nada para…".
  Passar o mouse ou escolher uma conta mostra dois botãozinhos
  desenhados: copiar o resultado (certo verde "Copiado") e ×
  pra apagar só aquela conta (Delete no teclado também; o
  Limpar continua apagando tudo). Setas andam só nas contas
  filtradas e a lista rola em pixels mostrando as 50 guardadas.
  Conferido clicando: grupos Hoje 3 / Ontem 2 / sex, 18 de dez
  1, busca 45 reusando 810 no visor, copiar com certo verde,
  × tirando a conta do JSON e busca 99 no estado vazio. Foto
  NOVA HQ 1920x1200 relógio real 09:29, histórico semeado na
  casa de teste pra foto. Só local, nada GitHub/Drive. Próxima
  rotação: Ajustes.

- **Ilha Dinâmica ganha a Live Activity do Cronômetro, igual
  ao iPhone** (2026-12-21 08:59, rodízio depois do Spotlight
  das 08:39; expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): o timer já ia pra Ilha, o cronômetro não —
  fechar o Relógio escondia a contagem. Agora iniciar,
  pausar, continuar e marcar volta no Relógio expandem a
  Ilha com o decorrido grande em laranja, o anel dos
  segundos correntes e a volta atual ("Volta 2 · última
  00:06,51"); depois ela recolhe pra pílula compacta
  contando pra cima sozinha (pelo instante de início, sem
  depender da janela aberta), dividindo os lados com música
  e Foco igual ao timer, e clicar no lado da contagem
  reabre. Pausado congela em cinza com as barrinhas, zerar
  tira só o cronômetro da Ilha (música e Foco ficam) e
  também dá pela linha de comando (`ilha.py cronometro`,
  `ilha.py cronometro parar`). Conferido clicando no
  Relógio de verdade: iniciar, duas voltas, compacta em
  0:22, pausar em 0:15 cinza, zerar voltando pra pílula
  preta e música dividindo a pílula com a contagem. Foto
  NOVA HQ 1920x1200 relógio real 09:10. Só local, nada
  GitHub/Drive. Próxima rotação: Calculadora (rodízio
  recomeça).

- **Spotlight ganha histórico da área de transferência, igual
  ao macOS novo** (2026-12-21 08:39, rodízio depois do
  Terminal das 08:19; expansão do Atalhos pra 576 ações já
  entregue em 2026-12-19): o que você copia fica guardado
  neste aparelho (clipboard-historico.json, só o seu usuário
  lê, máximo 20 itens, repetir a cópia só traz pro topo) e
  aparece no Spotlight na seção Área de transferência com
  prancheta desenhada, tipo do conteúdo (link, texto de
  tantas linhas, caracteres) e quando foi (há 4 min, hoje,
  ontem 21:40). Enter ou tocar copia de novo e a linha ganha
  o certo verde "Copiado · pronto pra colar"; o × apaga um
  item e o Limpar do cabeçalho apaga tudo. Buscar também
  acha nos copiados (com o trecho em destaque) e entrou a
  pílula de filtro Copiados com contador real, apertando as
  pílulas pra caberem as cinco. Quem anota cada cópia nova
  é a Ilha Dinâmica, que fica sempre rodando; o Spotlight
  também anota o que já está copiado ao abrir, e copiar o
  resultado de uma conta entra no histórico. Desliga em
  Ajustes > Busca > Histórico da Área de Transferência
  (desligado, nada novo é anotado). Conferido clicando:
  copiar de novo virou certo verde, busca "chaveiro" achou
  os 3 copiados, × apagou o orçamento, Limpar zerou o JSON
  e uma cópia nova de verdade foi anotada pela Ilha no
  topo. Foto NOVA HQ 1920x1200 relógio real 08:46,
  histórico semeado na casa de teste pra foto. Só local,
  nada GitHub/Drive. Próxima rotação: Ilha Dinâmica.

- **Terminal ganha Marcas, igual ao MacBook** (2026-12-21
  08:19, rodízio depois do Relógio das 07:59; expansão do
  Atalhos pra 576 ações já entregue em 2026-12-19): cada
  comando executado vira uma marca automática com hora,
  pasta, duração e código de saída (verde terminou bem,
  vermelho com o código, amarelo rodando; cd/history
  embutidos também marcam, clear limpa as marcas junto).
  O botão de marcador laranja na faixa da aba, com selo da
  contagem real, ou Ctrl+Shift+M abre o painel Marcas com
  os comandos da aba/painel da frente: tocar numa linha
  pula pra aquele comando no texto com a linha destacada,
  o botão de copiar copia o comando (vira certo verde) e
  o de tocar roda ele de novo de verdade; estado vazio
  desenhado quando ainda não rodou nada. Cmd+seta pra
  cima/baixo (Ctrl+seta no teclado do UTM SE) pula entre
  os comandos sem abrir o painel. Conferido clicando:
  6 comandos marcados com o ls que falhou em código 2,
  pular destacou o ls -lh, copiar, rodar de novo o ls -lh
  e Ctrl+seta pra cima 3 vezes destacou o cat. Foto NOVA
  HQ 1920x1200 relógio real 08:25, comandos rodados de
  verdade na casa de teste pra foto. Só local, nada
  GitHub/Drive. Próxima rotação: Spotlight.

- **Relógio ganha timers personalizados com rótulo e Recentes,
  igual ao MacBook** (2026-12-21 07:59, rodízio depois do
  Calendário das 07:39; expansão do Atalhos pra 576 ações já
  entregue em 2026-12-19): antes os Timers só tinham os
  presets 1–30 min e o "+" somava 1 min escondido. Agora tem
  a pílula Personalizado (e o "+" abre a mesma folha Novo
  timer dentro da janela) com horas/minutos/segundos e
  rótulo, validação na folha (maior que zero, até 23:59:59),
  Definir ou Iniciar timer direto; o rótulo aparece em
  laranja embaixo do anel, na Ilha Dinâmica e no aviso de
  fim ("Impressão do chaveiro terminou"), e o anel mostra
  horas quando passa de 1 h. Embaixo entrou a lista
  Recentes salva em relogio-timers.json: começar um timer
  guarda ele no topo (sem repetir, máximo 6, mostra 4),
  tocar numa linha usa de novo com tempo e rótulo, o ×
  remove e salva. Conferido clicando: criar 0:12:30
  "Impressão do chaveiro" e iniciar salvou 750 s no topo
  dos recentes, tempo zerado foi barrado com aviso na
  folha, tocar no recente de 25:00 carregou tempo e rótulo
  e remover pelo × tirou do JSON (os valores foram
  inseridos via Tk send porque o Xvfb sem gerenciador de
  janelas não entrega teclado; no UTM quem digita é o
  iPad). Foto NOVA HQ 1920x1200 relógio real 08:10,
  recentes semeados na casa de teste pra foto. Só local,
  nada GitHub/Drive. Próxima rotação: Terminal.

- **Calendário ganha calendários coloridos, igual ao MacBook**
  (2026-12-21 07:39, rodízio depois do Atalhos das 07:19;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): a lateral agora lista os calendários com
  caixinha colorida desenhada e contador real — tocar na
  caixinha mostra/esconde os eventos daquele calendário em
  Mês, Semana, Dia, Ano, busca, mini-calendário e próximos
  eventos; tocar no nome escolhe onde o evento novo entra
  (o campo de baixo mostra "· Encomendas…"). "Novo
  calendário" abre folha dentro da janela com nome e 8 cores
  (nome vazio/repetido sem acento barrado com aviso, máximo
  6), botão direito num calendário exclui com confirmação e
  os eventos dele voltam pra Meu calendário. Cada evento
  aparece na cor do seu calendário (pílula, cartão do Dia com
  o nome do calendário, pontinho e nome na busca, que também
  casa pelo nome do calendário); evento antigo em texto puro
  continua valendo como Meu calendário e a tela de bloqueio
  lê o formato novo. Salvo em calendarios.json. Conferido
  clicando: esconder a Igreja salvou visivel=false, criar
  "Família" verde salvou e virou o ativo, excluir Estudos
  devolveu os eventos pra Meu calendário, busca "igreja"
  achou os 3 com pontinho roxo. Foto NOVA HQ 1920x1200
  relógio real 07:48, calendários/eventos semeados na casa de
  teste pra foto. Só local, nada GitHub/Drive. Próxima
  rotação: Relógio.

- **Atalhos ganha Compartilhar, Duplicar e Importar, igual ao
  MacBook** (2026-12-21 07:19, rodízio depois dos Lembretes das
  06:59; expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão direito num cartão agora tem Duplicar
  (cópia logo depois do original, mesma cor/ícone/pasta/ações,
  sem a tecla de teclado) e Compartilhar…, que salva o atalho
  como arquivo .atalho de verdade em Downloads (nome, cor,
  ícone, pasta e ações em JSON legível, sem a tecla) pra mandar
  pra quem quiser. O botão Importar no cabeçalho, ao lado do +,
  abre a folha Importar Atalho listando os .atalho reais de
  Downloads e Documentos com cor, ícone desenhado, quantas
  ações e de onde veio; tocar importa conferindo cada ação
  contra o catálogo (arquivo inválido é barrado com aviso,
  nome repetido entra como "nome 2", pasta do arquivo é criada
  se não existir) e Procurar arquivo… abre o seletor. Também
  pela linha de comando: duplicar/exportar/importar. Conferido
  clicando: duplicar o Imprimir chaveiro, compartilhar salvando
  imprimir-chaveiro.atalho em Downloads e importar o Treino de
  sábado pela folha. Foto NOVA HQ 1920x1200 relógio real 07:27,
  arquivos .atalho semeados na casa de teste pra foto. Só
  local, nada GitHub/Drive. Próxima rotação: Calendário.

- **Lembretes ganha a folha de Detalhes, igual ao MacBook**
  (2026-12-21 06:59, rodízio depois das Notas das 06:39;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): o círculo "i" desenhado no fim de cada linha
  (ou Ctrl+I no selecionado, ou duplo clique) abre a folha
  de Detalhes com título, notas, data e hora (vazio tira a
  data, data inválida avisa na folha), prioridade em
  segmentado Nenhuma/!/!!/!!!, lista em pílulas com a cor
  de cada uma (quebrando em fileiras quando há listas
  criadas) e interruptor Sinalizado — tudo salvo no
  lembretes.json. A prioridade aparece em laranja antes do
  texto (!!!/!!/!) e ordena os pendentes, a primeira linha
  das notas aparece embaixo do lembrete junto da data, a
  busca também procura nas notas e duplicar preserva
  notas/prioridade. Conferido clicando: abrir pelo "i",
  mudar !!! pra !!, mover de Trabalho pra Encomendas,
  desligar o Sinalizado e Salvar gravou tudo no JSON.
  Foto NOVA HQ 1920x1200 relógio real 07:07, lembretes
  semeados na casa de teste pra foto. Só local, nada
  GitHub/Drive. Próxima rotação: Atalhos.

- **Notas ganha Pastas Inteligentes, igual ao MacBook**
  (2026-12-21 06:39, rodízio depois da Biblioteca das 06:19;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): seção nova na lateral entre Apagadas e
  Etiquetas, com pasta de engrenagem desenhada e contador
  real. "Nova Pasta Inteligente" abre folha dentro da janela
  pra combinar critérios de verdade — etiqueta, pasta,
  somente fixadas, com item de lista aberto e editadas nos
  últimos 7/30 dias, todos precisando combinar — com prévia
  ao vivo de quantas notas entram, nome vazio/repetido sem
  acento ou nenhum critério barrado com aviso na folha.
  Salva em pastas-inteligentes-notas.json (só a regra, sem
  copiar nota: a nota entra e sai sozinha conforme muda,
  apagada nunca entra), a lista mostra o nome da pasta com
  os critérios embaixo da contagem, nota nova criada dentro
  dela já nasce combinando (etiqueta, pasta, fixada e item
  de lista conforme a regra) e o botão direito edita os
  critérios ou apaga a pasta com diálogo do sistema, sem
  apagar nota nenhuma. Nome comprido na lateral corta com
  reticências medidas sem invadir o contador. Conferido
  clicando: criar "Encomendas abertas" (#encomenda + item
  aberto) salvou e filtrou 1 nota, editar "Clientes da
  semana" abriu preenchido com prévia de 2, apagar pelo
  menu confirmou no diálogo e sumiu do JSON, Ctrl+N dentro
  da "Pra fazer" nasceu com item de lista aberto. Foto NOVA
  HQ 1920x1200 relógio real 06:50, pastas semeadas na casa
  de teste pra foto. Só local, nada GitHub/Drive. Próxima
  rotação: Lembretes.

- **Biblioteca ganha Adicionados recentemente e os ícones do
  Launcher, igual à App Library do iPad** (2026-12-21 06:19,
  rodízio depois dos Arquivos das 05:59; expansão do Atalhos
  pra 576 ações já entregue em 2026-12-19): os ícones
  personalizados do Launcher, que só viviam na aba Launcher e
  no Spotlight, agora entram na Biblioteca em Meus Ícones com
  ícone, comando e cor de verdade — abrem pelo clique, entram
  nas Sugestões pelo uso, aparecem na lista A-Z e na busca, e o
  menu do botão direito põe na Tela de Início (com o ícone
  certo lá) e na Dock. Logo depois das Sugestões entra
  Adicionados recentemente: a Biblioteca anota quando cada
  item apareceu (biblioteca-adicionados.json; na primeira vez
  tudo que já existe é base, sem novidade inventada) e mostra
  os novos dos últimos 30 dias do mais novo pro mais antigo,
  com "Hoje/Ontem/Há X dias · categoria" embaixo do nome;
  sem novidade a categoria não aparece. Com até 9 categorias
  a grade encolhe um pouco e cabe em 3 fileiras acima da Dock,
  grupinhos 2x2 direto no papel de parede como sempre.
  Conferido clicando: categoria aberta com PES27 Hoje e Art &
  Tech Ontem, menu do PES27 e ele entrando na Tela de Início
  pelo menu, lista A-Z. Foto NOVA HQ 1920x1200 relógio real
  06:27, itens semeados na casa de teste pra foto. Só local,
  nada GitHub/Drive. Próxima rotação: Notas.

- **Arquivos ganha a vista em galeria, a 4ª vista do Finder**
  (2026-12-21 05:59, rodízio depois da Fototeca das 05:39;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): o segmentado da toolbar ganhou o 4º segmento
  desenhado (prévia grande + tira) e o Ctrl+4/Cmd+4 abre a
  galeria igual ao MacBook — prévia grande do item escolhido
  no meio (foto de verdade com cantos arredondados e sombra,
  texto com as primeiras linhas numa folha, pasta e documento
  desenhados grandes com a extensão), nome e
  tipo/tamanho/data/dimensões embaixo com "3 de 8", e a tira
  de miniaturas no pé com anel azul no escolhido, nome curto
  e bolinha da etiqueta. Clicar numa miniatura troca a
  prévia, setas andam pela tira, duplo clique abre, botão
  direito é o mesmo menu da lista e Espaço continua a
  Visualização Rápida; prévia e tira ficam em cache pra
  navegar sem travar. Conferido clicando: setas chegaram na
  foto, clique na miniatura abriu o logo com a etiqueta
  Verde, o roteiro .txt mostrou as linhas de verdade, a
  pasta Encomendas mostrou a pasta grande com a contagem e
  Ctrl+2 voltou pra lista. Foto NOVA HQ 1920x1200 relógio
  real 06:09, Documentos semeados na casa de teste pra foto.
  Só local, nada GitHub/Drive. Próxima rotação: Biblioteca
  de Aplicativos.

- **Fototeca ganha álbuns personalizados, igual ao Fotos do
  MacBook** (2026-12-21 05:39, rodízio depois dos Ajustes das
  05:29; expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): a seção ÁLBUNS da lateral, que só tinha Papéis
  de parede, agora tem álbuns de verdade salvos em
  albuns-fotos.json, com pilha de fotos desenhada e contador
  real. "Novo álbum" abre folha dentro da janela (nome vazio
  ou repetido sem acento barrado com aviso na folha) e já
  abre o álbum criado, com estado vazio explicando como
  guardar fotos. O rodapé do Selecionar ganhou a ação Álbum
  (Favoritar / Álbum / Exportar / Excluir): abre a folha
  Adicionar a álbum com os álbuns e contadores, ou cria um
  novo já com as fotos marcadas. Título e voltar da foto
  ampliada mostram o nome do álbum, botão direito no álbum
  exclui só o álbum (as fotos ficam na Biblioteca) e excluir
  uma foto tira ela dos álbuns também. Conferido clicando:
  criar "Estudos" salvou e abriu vazio, adicionar 2 fotos
  levou Igreja de 2 pra 4 no JSON, excluir Igreja pelo botão
  direito manteve todas as fotos. Foto NOVA HQ 1920x1200
  relógio real 05:47. Só local, nada GitHub/Drive. Próxima
  rotação: Arquivos.

- **Ajustes > Papel de Parede vira galeria, igual ao MacBook**
  (2026-12-21 05:19, rodízio depois da Calculadora das 04:59;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): antes era uma lista de botões com nome de
  arquivo. Agora tem a prévia do papel atual como mini área
  de trabalho (barra de menus, Ilha fechada preta, Dock de
  vidro e reloginho que atualiza sozinho), nome com "Em uso
  agora", botão Adicionar foto (copia pra
  ~/Pictures/papeis-de-parede e entra na grade) e grade 4x2
  de miniaturas arredondadas com anel e selo no escolhido,
  hover delicado e clique aplicando na hora na área de
  trabalho e na tela de bloqueio (mesmos lugares que o
  sistema lê). Papéis do sistema: a aurora do Gustavo
  (padrão, continua) + 7 degradês gerados em
  ~/Pictures/computador-retro-papeis — Maré azul, Pôr do
  sol, Grafite e os novos Violeta, Floresta, Meia-noite e
  Amanhecer rosa (os mesmos da Configuração Inicial, que
  ganhou os 4 novos; gerar degradê ficou bem mais rápido).
  Fotos do usuário em ~/Pictures entram embaixo em "Suas
  fotos", rolando na rodinha. Conferido clicando: Floresta
  salvou em config.json e tela-bloqueio.json e a prévia
  trocou; grade rolou pras Suas fotos semeadas. Foto NOVA
  HQ 1920x1200 relógio real 05:29. Só local, nada
  GitHub/Drive. Próxima rotação: Fototeca.

- **Calculadora ganha conversão de moeda, igual ao MacBook**
  (2026-12-21 04:59, rodízio recomeçando depois da Ilha
  Dinâmica das 04:39; expansão do Atalhos pra 576 ações já
  entregue em 2026-12-19): o Converter ganhou a categoria
  Moeda na frente das outras 8 — Real, Dólar, Euro, Libra,
  Peso argentino, Iene, Yuan, Dólar canadense, Dólar
  australiano e Franco suíço, dinheiro com 2 casas, taxa do
  par no rodapé ("1 US$ = 5,68 R$") e as outras moedas
  equivalentes embaixo. A cotação é de verdade: ao abrir o
  Converter ela é buscada na internet (fonte gratuita, base
  Real), salva em cotacao-moedas.json e a tela mostra a data
  ("cotação de 21/12"); sem internet usa a salva/reserva e
  avisa, nunca passa cotação velha por de hoje. Usar
  resultado volta pro visor arredondado em centavos e entra
  no Histórico. De quebra: o botão Prog do topo não fica
  mais cortado (as pílulas Histórico/Converter/Prog cabem
  nos 332) e o redesenho do Converter caiu de 2,5s pra
  ~0,3s (sombra/gradiente só no recorte de cada cartão;
  antes o hover travava e o painel apagava). Conferido
  clicando: 1.000 US$ viraram 5.676,98 R$ com a cotação do
  dia, inverter mostrou 1.000 R$ = 176,15 US$ e Usar
  resultado pôs o valor no visor. Foto NOVA HQ 1920x1200
  relógio real 05:20. Só local, nada GitHub/Drive. Próxima
  rotação: Ajustes.

- **Ilha Dinâmica ganha atividades ao mesmo tempo, igual ao
  iPhone** (2026-12-21 04:39, rodízio depois do Spotlight das
  04:24; expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): a música não some mais depois de expandir — fica
  na pílula fechada com a capinha rosa desenhada à esquerda e o
  equalizador animado à direita até parar (`ilha.py musica
  parar` ou botão direito na Ilha, que não cancela o timer).
  Música, timer e Foco dividem a pílula, uma atividade de cada
  lado do miolo preto: capinha + contagem laranja, Foco +
  contagem, capinha + ícone do Foco, e os três juntos com o
  Foco miúdo no meio; largura sob medida de cada combinação,
  timer pausado com as barrinhas cinza antes da contagem.
  Clicar num lado abre a atividade daquele lado (no meio, o
  Foco, com "Notificações silenciadas"); notificação por cima
  expande e recolhe de volta pras atividades; Foco ligando/
  desligando e a contagem encolhendo ajustam a largura com a
  Ilha fechada. Fechada sem atividade segue a pílula preta
  menor, sem câmera e sem relógio. Conferido clicando: o
  equalizador reabriu a música, o ícone do Foco abriu o
  Trabalho, botão direito tirou a música deixando Foco + timer
  e a notificação recolheu pras três atividades. Foto NOVA HQ
  1920x1200 relógio real 04:48, música/timer/Foco semeados na
  casa de teste pra foto. Só local, nada GitHub/Drive. Próxima
  rotação: Calculadora (rodízio recomeça).

- **Spotlight ganha barra de filtros, igual ao macOS novo**
  (2026-12-21 04:19, rodízio depois do Terminal das 04:14;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): buscando, o topo do cartão mostra as pílulas
  de vidro Tudo / Apps / Arquivos / Ações com contador real
  de cada grupo (antes do corte de 9), a escolhida acesa em
  azul; clicar ou apertar Tab (Shift+Tab volta) filtra de
  verdade — Apps junta Aplicativos/Meus Apps/Launcher,
  Ações junta Ações rápidas/Meus Atalhos, e nos filtros
  Arquivos/Ações a lista mostra até 9 itens em vez de 4.
  Grupo vazio mostra "Nada em Apps" com Enter perguntando ao
  Muse; limpar a busca volta pra Tudo e some com as pílulas;
  rodapé ganhou a cápsula Tab filtrar. Vidro líquido 16x,
  reflexo médio e sem costura mantidos. Conferido clicando:
  "nota" contou Tudo 7 / Apps 1 / Arquivos 4 / Ações 1, Tab
  foi pra Apps, clique em Arquivos listou os 4 arquivos,
  "encomenda" em Apps mostrou o estado vazio e o X limpou
  voltando às Sugestões. Foto NOVA HQ 1920x1200 relógio real
  04:24, arquivos nota* semeados na casa de teste pra foto.
  Só local, nada GitHub/Drive. Próxima rotação: Ilha
  Dinâmica.

- **Terminal ganha divisão de painel, igual ao MacBook**
  (2026-12-21 03:59, rodízio depois do Relógio das 03:49;
  expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): botão de divisão desenhado na faixa da aba
  (retângulo dividido, painel de baixo verde quando aberto),
  Cmd+D ou Ctrl+Shift+D divide a aba em dois painéis um
  embaixo do outro, cada um com sessão, pasta, histórico e
  comando próprios rodando de verdade (ttys001 no painel
  novo), fio verde no topo do painel focado, divisória com
  pílula de três pontinhos que arrasta pra mudar a proporção
  (25%–75%, prompt sempre à vista), clicar alterna o foco,
  Cmd+D de novo ou Ctrl+Alt+setas alternam pelo teclado e
  Shift+Cmd+D, Ctrl+Alt+D ou o botão fecham a divisão.
  exit/Cmd+W fecha só o painel focado — saindo do de cima, o
  de baixo assume a aba inteira com a pasta dele; o × da aba
  fecha a aba toda. Perfil, tamanho da fonte e busca valem
  pros dois painéis e o título mostra a grade do painel
  focado. De quebra, clicar no texto antigo e digitar não
  engole mais a primeira letra do comando. Conferido
  clicando e digitando de verdade: dividir pelo botão (cima
  em ~, baixo em ~/encomendas), alternar clicando no painel
  de cima (pwd na casa), arrastar a divisória pra cima
  (título virou 84×12), fechar pelo botão, exit no painel de
  baixo e exit no de cima promovendo o de baixo. Foto NOVA
  HQ 1920x1200 relógio real 04:14, arquivos de encomenda
  semeados na casa de teste pra foto. Só local, nada
  GitHub/Drive. Próxima rotação: Spotlight.

- **Relógio Mundial ganha adicionar cidade de verdade, igual ao
  MacBook** (2026-12-21 03:39, rodízio depois do Calendário das
  03:27; expansão do Atalhos pra 576 ações já entregue em
  2026-12-19): o "+" abre a folha Adicionar cidade dentro da
  janela — busca por cidade ou país sem acento/maiúscula
  atrapalhar, catálogo rolável de 48 cidades com fuso real
  (zoneinfo), hora atual e diferença pra São Paulo em cada
  linha, contador real e selo laranja "Adicionada" nas que já
  estão. Clicar adiciona na hora e salva em
  relogio-cidades.json (fica entre aberturas, São Paulo local
  sempre primeiro); o × ao lado de cada cidade remove e salva
  também; máximo de 6 cidades com aviso na folha e estado
  vazio na busca sem resultado. Antes o "+" só enfileirava a
  próxima de uma lista fixa de 4, sem escolher, remover nem
  salvar. Conferido clicando: buscar "lisboa" achou 1
  (Portugal, Hoje, +3h), clicar adicionou e salvou no JSON,
  remover Lisboa pelo × tirou e salvou, busca sem resultado
  mostrou o estado vazio (o termo foi inserido via Tk send
  porque o Xvfb sem gerenciador de janelas não entrega
  teclado; no UTM quem digita é o iPad). Foto NOVA HQ
  1920x1200 relógio real 03:49, cidades semeadas na casa de
  teste pra foto. Só local, nada GitHub/Drive. Próxima
  rotação: Terminal.

- **Calendário ganha busca de eventos, igual ao MacBook**
  (2026-12-21 03:19, rodízio depois do Atalhos das 03:14;
  expansão do Atalhos pra 576 ações já entregue em 2026-12-19):
  lupa desenhada no topo (ou Ctrl+F) abre o painel de busca
  sobre a grade — digitar filtra todos os eventos de verdade,
  sem acento/maiúscula atrapalhar e casando também pelo nome
  do mês ("janeiro" acha os de janeiro), contador real de
  encontrados, cada resultado com selo do dia e data por
  extenso (Hoje/Amanhã quando é o caso) e clicar pula pra
  data com o evento já selecionado em azul. Sem termo o
  painel mostra os próximos eventos; sem resultado, estado
  vazio com o termo; X limpa, Enter abre o primeiro, Esc
  fecha, e adicionar/apagar evento atualiza o painel aberto.
  Conferido clicando: buscar "encomenda" achou 5 (incluindo
  5 de janeiro, atravessando o mês), clicar no primeiro
  pulou pra 18 de dezembro com o evento selecionado e busca
  sem resultado mostrou o estado vazio (o termo foi inserido
  via Tk send porque o Xvfb sem gerenciador de janelas não
  entrega teclado; no UTM quem digita é o iPad). Foto NOVA
  HQ 1920x1200 relógio real 03:27, eventos semeados na casa
  de teste pra foto. Só local, nada GitHub/Drive. Próxima
  rotação: Relógio.

- **Atalhos ganha pastas personalizadas, igual ao MacBook**
  (2026-12-21 02:59, rodízio depois dos Lembretes das 02:54;
  expansão pra 576 ações já entregue em 2026-12-19): linha
  PASTAS embaixo dos filtros, com pasta desenhada na cor dela
  e contador real em cada pílula; "Nova pasta" abre a folha
  dentro da janela (nome + 10 cores, nome repetido sem acento
  barrado com aviso) e a pasta criada já abre selecionada,
  com estado vazio "Pasta vazia ainda". Botão direito num
  cartão abre o menu Executar/Editar/Mover para cada pasta/
  Tirar da pasta/Nova pasta, o rodapé do cartão mostra a
  pasta, o editor ganhou a linha Pasta (Nenhuma + pastas) e
  atalho novo criado dentro de uma pasta já nasce nela.
  Botão direito numa pílula de pasta confirma no diálogo do
  sistema e exclui devolvendo os atalhos pra Todos — nenhum
  some junto. Tudo no mesmo atalhos-usuario.json (pastas +
  campo pasta em cada atalho). Conferido clicando: criar
  "Art & Tech" (salvou e abriu selecionada), mover o Bom dia
  pra Encomendas pelo menu e excluir Estudos com os 2
  atalhos voltando pra Todos; --teste cobre criar/mover/
  filtrar/excluir. Foto NOVA HQ 1920x1200 relógio real 03:14,
  pastas Encomendas/Igreja/Estudos semeadas na casa de teste
  pra foto. Só local, nada GitHub/Drive. Próxima rotação:
  Calendário.

- **Lembretes ganha listas personalizadas, igual ao MacBook**
  (2026-12-21 02:39, rodízio depois das Notas das 02:25;
  expansão do Atalhos pra 576 ações já entregue em 2026-12-19):
  "Adicionar Lista" no rodapé da lateral (o bloco de atalhos de
  teclado saiu, os atalhos continuam valendo) abre a folha Nova
  Lista com nome e 8 cores em círculos desenhados; criar salva
  em listas-lembretes.json, a lista entra na lateral com tile
  colorido e contador real, já abre selecionada com o título na
  cor dela e recebe lembretes novos pelo campo de baixo. Nome
  vazio ou repetido (sem acento/maiúscula) não entra e o aviso
  aparece na folha. Botão direito numa lista criada pede
  confirmação no diálogo do sistema e exclui a lista mandando
  os lembretes dela pra lista Lembretes — nenhum some junto.
  Conferido clicando: criar "Igreja" verde (salvou no JSON e
  abriu selecionada), aviso de nome vazio, excluir "Estudos"
  com o lembrete dela voltando pra Lembretes (o nome foi
  inserido via Tk send porque o Xvfb sem gerenciador de
  janelas não entrega teclado, nem num campo mínimo; no UTM
  quem digita é o iPad). Foto NOVA HQ 1920x1200 relógio real
  02:54, listas Encomendas/Estudos semeadas na casa de teste
  pra foto. Só local, nada GitHub/Drive. Próxima rotação:
  Atalhos.

- **Notas ganha Etiquetas, igual ao MacBook** (2026-12-21
  02:19, rodízio depois da Biblioteca das 02:16; expansão do
  Atalhos pra 576 ações já entregue em 2026-12-19): escrever
  #cliente em qualquer lugar de uma nota cria a etiqueta de
  verdade — seção Etiquetas na lateral embaixo das Apagadas,
  cerquilha desenhada em âmbar e contagem real de cada uma
  (ordenadas pela mais usada), clicar filtra as notas com
  aquela etiqueta em qualquer pasta com o título "#cliente"
  na lista, clicar de novo desfaz e trocar de pasta limpa o
  filtro. A nota aberta mostra os selos das etiquetas dela em
  pílula âmbar suave embaixo da data (desenhados em 4x, o da
  etiqueta escolhida mais forte) e clicar num selo filtra por
  ele; nota nova criada dentro de uma etiqueta já nasce com
  ela escrita, e editar/apagar/restaurar atualiza a lateral
  na hora (nota apagada não conta). Maiúscula e acento não
  duplicam etiqueta. Conferido clicando: filtrar #cliente
  (2 notas), selo #encomenda no editor (1 nota) e Ctrl+N
  dentro da etiqueta nascendo com "#cliente" no texto. Foto
  NOVA HQ 1920x1200 relógio real 02:25, etiquetas semeadas na
  casa de teste pra foto. Só local, nada GitHub/Drive.
  Próxima rotação: Lembretes.

- **Biblioteca ganha Sugestões pelo uso de verdade, igual à
  App Library do iPad** (2026-12-21 02:09, rodízio retomado a
  pedido do Gustavo começando pela Biblioteca, depois dos
  Arquivos das 00:05; expansão do Atalhos pra 576 ações já
  entregue em 2026-12-19): antes as Sugestões eram só a lista
  de recentes com os principais fixos atrás. Agora toda
  abertura anota uso de verdade (uso-apps.json: quantas vezes,
  última vez e período do dia — madrugada/manhã/tarde/noite),
  incluindo atalho e app Muft abertos pela Biblioteca, e a
  ordem das Sugestões sai da pontuação frequência + recência +
  horário do dia (quem abre de madrugada sugere de madrugada;
  sem uso ainda, completa com os principais e a lista antiga
  de recentes migra sem inventar contagem). Abrir as Sugestões
  mostra a explicação e o uso de cada um embaixo do nome
  ("Hoje · 12 aberturas", "Ontem · 14 aberturas", atalho
  Estudar dentro), tocar na busca abre a lista A–Z com a seção
  Recentes no topo (últimos abertos, incluindo atalho) e o
  menu do botão direito ganhou "Tirar das Sugestões" com
  estrela desenhada, que apaga o uso anotado daquele app.
  Conferido isolado (a ordem vira entre madrugada e tarde,
  migração, esquecer) e clicando de verdade: grade, Sugestões,
  lista com Recentes, menu e tirar o Notas das Sugestões
  (sumiu do uso-apps.json). Foto NOVA HQ 1920x1200 relógio
  real 02:16, uso semeado na casa de teste pra foto. Só local,
  nada GitHub/Drive. Próxima rotação: Notas.

## Não publicado (local) — 2026-12-19

- **Arquivos ganha o Recentes, igual ao Finder do MacBook**
  (2026-12-19 23:59, rodízio depois da Fototeca das 23:48;
  expansão do Atalhos pra 576 ações já entregue 17:29):
  primeiro item dos Favoritos, com relógio desenhado, junta
  os arquivos mexidos por último de todas as pastas da casa
  (sem ocultos, sem Lixeira/cache, até 80), do mais novo pro
  mais antigo, agrupados em HOJE / ONTEM / ESTA SEMANA /
  ANTERIORES com cabeçalho cinza, igual ao Finder. Seleção,
  busca, etiquetas, menu de contexto e Visualização Rápida
  valem nos itens de verdade; voltar/avançar lembram do
  Recentes como lembram das Etiquetas. Conferido clicando:
  abrir o Recentes (15 itens reais agrupados), selecionar o
  primeiro (rodapé "1 de 15 selecionado") e voltar pro
  Início com a seta de avançar acesa. Foto NOVA HQ 1920x1200
  relógio real 00:05. Só local, nada GitHub/Drive. Próxima
  rotação: Biblioteca de Aplicativos.

- **Fototeca ganha o modo Selecionar, igual ao Fotos do
  iPad/MacBook** (2026-12-19 23:40, rodízio depois dos
  Ajustes das 23:25; expansão do Atalhos pra 576 ações já
  entregue 17:29): pílula Selecionar na barra (vira Cancelar
  azul) marca várias fotos com o círculo de visto azul no
  canto da miniatura e a contagem "3 fotos selecionadas" no
  topo. No rodapé, cápsula com Favoritar / Exportar / Excluir
  de verdade: favoritar salva todas de uma vez, exportar copia
  pra Imagens/Exportadas sem sobrescrever (sufixo (2), (3)...),
  excluir pede confirmação no próprio rodapé ("Mover 2 fotos
  para a Lixeira?") e move pra Lixeira com .trashinfo — foto
  do sistema (assets) não exclui, só as de Imagens. Teclado:
  Espaço/Enter marca, Ctrl+A marca todas, Delete pede
  excluir, Esc cancela a seleção; trocar de filtro, busca ou
  vista limpa as marcas. Conferido clicando de verdade:
  marcar 3, favoritar, exportar (3 cópias reais em Exportadas)
  e excluir (2 pra Lixeira, a do sistema ficou, contadores da
  lateral e total atualizados). Foto NOVA HQ 1920x1200 relógio
  real 23:48. Só local, nada GitHub/Drive. Próxima rotação:
  Arquivos.

- **Ajustes ganha Data e Hora, igual ao MacBook**
  (2026-12-19 23:20, rodízio depois da Calculadora das
  23:06; expansão do Atalhos pra 576 ações já entregue
  17:29): seção nova na lateral (ícone de relógio
  desenhado) com relógio ao vivo contando os segundos em
  fonte fina 4x (23:25:21 na foto) e a data por extenso,
  formato 24/12 horas em segmentado e as opções do
  relógio da barra de menus do Mac — mostrar segundos,
  dia da semana e data — valendo de verdade na hora: a
  barra de menus lê o config a cada segundo e a tela de
  bloqueio usa o mesmo formato (macbook.formatar_hora),
  sem cada um mostrar uma hora diferente. Fuso horário
  detectado do sistema (América/São Paulo, GMT-3,
  horário de verão não em vigor na foto) e texto honesto:
  no UTM quem entrega a hora é o iPad, aqui só muda como
  ela aparece — nada de ajustar hora na mão fingindo.
  Conferido isolado (23:24:07, 11:24 PM, 12:05:09 AM) e
  clicando de verdade: 12 horas + segundos viraram
  "11:24:52 PM" na barra de menus. Foto NOVA HQ
  1920x1200 relógio real 23:25. Só local, nada
  GitHub/Drive. Próxima rotação: Fototeca (Galeria).

- **Calculadora ganha o modo Programador, igual ao MacBook**
  (2026-12-19 23:00, rodízio recomeçando na Calculadora
  depois da Ilha das 22:48; expansão do Atalhos pra 576 ações
  já entregue 17:29): era o único modo da Calculadora do
  MacBook que faltava. Botão Prog no topo (ou Ctrl+4) abre o
  painel ao lado da grade básica com as bases Hex/Dec/Oct/Bin
  (a escolhida acesa, visor mostrando nela, com selo
  "Hex · 32 bits"), leitura do valor nas 4 bases ao mesmo
  tempo em fonte mono (F / 15 / 17 / 1111 na foto), teclas
  A–F e de lógica AND/OR/XOR/NOT e deslocamentos << >>, os
  32 bits clicáveis pra ligar/desligar um a um (acesos em
  laranja) e o tamanho da palavra 8/16/32/64 no cabeçalho
  dos bits. Conta inteira de verdade na base escolhida
  (+ − × ÷ % também inteiros, ± é o complemento de dois,
  dígito fora da base avisa e a tecla apaga, resultado entra
  no Histórico com a base), teclado com letras A–F e
  & | ^ ~ < >, e abrir o Programador fecha a científica e
  vice-versa, como os modos do MacBook. Conferido isolado
  (255 vira FF, FF AND F = F, 10 << 4 = 100 em Hex, Bin
  agrupado, NOT, clique no bit 0, troca pra 8 bits) e pelo
  teclado na foto (Ctrl+4, FF & F Enter). Foto NOVA HQ
  1920x1200 relógio real 23:06. Só local, nada GitHub/Drive.
  Próxima rotação: Ajustes.

- **Ilha Dinâmica ganha a atividade compacta do timer, igual à
  Live Activity do iPhone** (2026-12-19 22:40, rodízio depois
  do Spotlight das 22:28; expansão do Atalhos pra 576 ações já
  entregue 17:29): antes o timer expandido sumia depois de
  10 s mesmo rodando e a Ilha voltava pra pílula preta pelada,
  perdendo a contagem. Agora ela encolhe pra compacta —
  cronômetro laranja desenhado à esquerda, contagem de verdade
  à direita (4:55 na foto), miolo preto no meio — e fica até
  zerar; clicar reexpande com "Termina às" e o anel, outra
  notificação expande por cima e depois volta pra compacta do
  timer sem perder a contagem, pausado mostra as barrinhas e
  o tempo cinza congelado, e ao zerar recolhida ela expande
  sozinha com "Timer terminou". Sem timer, fechada segue
  preta sem câmera/relógio, como pedido (apps/ilha.py
  _timer_vivo/_largura_compacta/recolher). Conferido clicando
  de verdade: recolher, reexpandir, notificação por cima e
  volta (4:47), fim recolhido e pausado (1:35). Foto NOVA HQ
  1920x1200 relógio real 22:48. Só local, nada GitHub/Drive.
  Próxima rotação: Calculadora (rodízio recomeça).

- **Spotlight ganha ações rápidas do sistema, igual ao macOS
  novo** (2026-12-19 22:20, rodízio depois do Terminal das
  22:07; expansão do Atalhos pra 576 ações já entregue 17:29):
  digitar "esvaziar lixeira", "captura", "não perturbe",
  "bloquear", "nova nota", "desligar" acha a ação na seção
  Ações rápidas e o Enter executa de verdade — captura salva
  em Imagens com aviso na Ilha, Não Perturbe e os outros
  modos de Foco ligam/desligam pelo foco.py, bloquear volta
  pra tela de bloqueio, nova nota/lembrete/atalho abrem o app,
  copiar data e hora copia, verificar atualizações roda o
  atualizador e Wi-Fi/Bluetooth/volume só aparecem quando o
  aparelho tem aquilo de verdade (sonda com cache de 10 s, sem
  fingir no UTM). O subtítulo mostra o estado real ("3
  item(ns) · Enter pede confirmação" na foto) e as destrutivas
  (Esvaziar Lixeira, Suspender, Reiniciar, Desligar) pedem
  confirmação: primeiro Enter vira "de verdade? Enter de novo
  confirma · Esc cancela", Esc cancela, digitar cancela. No
  estado vazio entraram 3 ações sugeridas (Captura de tela,
  Ligar Não Perturbe, Esvaziar Lixeira) com contador da seção.
  Conferido isolado (busca de 10 termos) e clicando de
  verdade: confirmar manteve os 3 itens, Enter de novo zerou
  a Lixeira, "nao perturbe" ligou o Foco (foco.json ativo) e
  "captura" salvou o PNG em Imagens (apps/apps_v9.py
  _acoes_spotlight/_buscar_acoes_spotlight/
  _executar_acao_spotlight). Foto NOVA HQ 1920x1200 relógio
  real 22:28. Só local, nada GitHub/Drive. Próxima rotação:
  Ilha Dinâmica.

- **Terminal ganha Ctrl+R de verdade, igual ao MacBook**
  (2026-12-19 22:00, rodízio depois do Relógio das 21:46;
  expansão do Atalhos pra 576 ações já entregue 17:29): antes o
  histórico morria ao fechar a janela e não tinha busca nele.
  Agora o histórico fica salvo entre aberturas (como o
  ~/.zsh_history do MacBook, últimos 500 comandos, sem repetir
  o mesmo comando em seguida) e Ctrl+R abre a busca reversa do
  bash ocupando o lugar do prompt —
  "(reverse-i-search)`encom': cat encomendas-art-tech.txt" na
  foto, com o trecho achado destacado em laranja e o cursor
  dentro das aspas. Digitar procura na hora, Ctrl+R de novo
  acha o comando anterior com o mesmo trecho, seta pra baixo
  volta pro mais novo, Enter roda o comando achado, Tab põe
  ele na linha pra editar, Esc/Ctrl+G/Ctrl+C volta pra linha
  que estava sendo digitada, Backspace/Ctrl+U/Ctrl+W editam o
  termo e termo sem resultado mostra "(failed
  reverse-i-search)". history -c limpa o histórico salvo.
  Conferido clicando de verdade: Ctrl+R + "encom" achou o
  comando salvo de abertura anterior, Ctrl+R de novo caiu em
  "ls -1 encomendas" e Enter rodou o cat mostrando as
  encomendas (apps/terminal.py abrir_busca_hist/
  fechar_busca_hist/_carregar_historico). Foto NOVA HQ
  1920x1200 relógio real 22:07. Só local, nada GitHub/Drive.
  Próxima rotação: Spotlight.

- **Relógio: alarme agora repete nos dias que você escolher,
  igual ao MacBook** (2026-12-19 21:40, rodízio depois do
  Calendário das 21:24; expansão do Atalhos pra 576 ações já
  entregue 17:29): antes todo alarme nascia "todos os dias"
  sem escolha e tocava em qualquer dia. Agora o formulário dos
  Alarmes tem os chips dom a sáb desenhados em 4x (escolhido
  laranja cheio, clique ou teclas 1–7; nenhum escolhido =
  uma vez só, que desliga sozinho depois de tocar), a lista
  mostra a repetição de verdade ("Acordar, seg a sex",
  "fins de semana", "uma vez"), o toque respeita os dias e
  uma linha laranja mostra o próximo alarme calculado com a
  espera ("Próximo alarme: amanhã às 08:00 · Café da manhã
  (em 10 h 14 min)" na foto de sábado à noite — o de seg a
  sex pula o domingo). Alarmes antigos em texto continuam
  valendo. Conferido isolado (seg a sex, fins de semana, uma
  vez, formato antigo, próximo pulando o domingo), nas teclas
  1/7 deixando seg a sex e clicando em Adicionar (07:00
  entrou ordenado como "Alarme, seg a sex"; apps/apps_v9.py
  dias_alarme/texto_dias_alarme/proximo_alarme/ChipDia).
  Foto NOVA HQ 1920x1200 relógio real 21:46. Só local, nada
  GitHub/Drive. Próxima rotação: Terminal.

- **Calendário agora apaga evento de verdade, igual ao
  MacBook** (2026-12-19 21:20, rodízio depois do Atalhos das
  21:04; expansão do Atalhos pra 576 ações já entregue 17:29):
  antes o evento criado não tinha como sair — clicar na pílula
  só selecionava o dia. Agora clicar num evento nas vistas
  Mês, Semana ou Dia seleciona ele (pílula/cartão azul cheio
  com texto branco e sombra delicada), Delete ou Backspace
  apaga e salva na hora, Esc ou clicar numa célula vazia
  desmarca, e na vista Dia cada cartão ganhou a lixeirinha
  desenhada no canto pra apagar direto no clique. A dica do
  rodapé ensina o gesto ("clique num evento e Delete apaga").
  Conferido clicando no evento de hoje e apertando Delete
  (15 virou 14, o outro evento do dia ficou) e na vista Dia
  com as lixeirinhas (apps/apps_v9.py evento_sel/
  selecionar_evento/apagar_evento). Foto NOVA HQ 1920x1200
  relógio real 21:24. Só local, nada GitHub/Drive.
  Próxima rotação: Relógio.

- **Atalhos ganha pastas/filtros em Meus Atalhos igual ao
  MacBook** (2026-12-19 21:00, rodízio depois dos Lembretes
  das 20:45; expansão pra 576 ações já entregue 17:29): acima
  da grade entraram as pílulas Todos, Na Biblioteca, Com
  tecla, Criados pelo Muse e Da Galeria, desenhadas em
  imagem 4x com o contador real de cada uma e a escolhida
  escura. Tocar (ou Ctrl+1 a Ctrl+5) filtra a grade de
  verdade pela origem/destino guardados no atalho, o título
  e a contagem acompanham o filtro, a busca continua valendo
  dentro dele, as setas andam só pelos cartões visíveis e
  filtro vazio mostra "Nada neste filtro ainda"
  (apps/atalhos_usuario.py FILTROS_ATALHOS/filtrar_atalhos).
  Conferido isolado, no --teste do app e clicando em
  Criados pelo Muse (3 cartões), Ctrl+3 pra Com tecla e
  voltando pra Todos (9 cartões; Biblioteca 7, Galeria 4 no
  teste). Foto NOVA HQ 1920x1200 relógio real 21:04. Só
  local, nada GitHub/Drive. Próxima rotação: Calendário.

- **Lembretes ganha a lista inteligente Programados igual ao
  MacBook** (2026-12-19 20:40, rodízio depois das Notas das
  20:28; expansão do Atalhos pra 576 ações já entregue 17:29):
  a lateral ganhou Programados em vermelho, com calendário e
  relógio desenhados no tile, entre Hoje e Todos, com contador
  real dos pendentes com data. A lista junta os lembretes com
  data de todas as listas, ordenados pela data e agrupados em
  Atrasados (vermelho), Hoje, Amanhã, Próximos 7 dias, Depois e
  Concluídos no fim, com cabeçalho desenhado em imagem 4x e
  contagem por seção; o subtítulo mostra "6 programados · 1
  atrasado" no teste. Setas andam de lembrete em lembrete
  pulando os cabeçalhos e a rolagem conta os cabeçalhos pra
  manter o selecionado visível; criar lembrete aqui continua
  caindo na lista Lembretes com a data de agora. Janela um
  pouco mais alta (670) pra caber a linha nova da lateral sem
  apertar os atalhos do rodapé. Conferido clicando em
  Programados, descendo 3 vezes pelo teclado até o lembrete de
  amanhã e voltando pra Hoje, e as seções conferidas isoladas
  (atrasado/hoje/amanhã/3 e 7 dias/depois/concluído). Foto NOVA
  HQ 1920x1200 relógio real 20:45. Só local, nada GitHub/Drive.
  Próxima rotação: Atalhos.

- **Notas ganha a vista em galeria igual ao MacBook**
  (2026-12-19 20:20, rodízio depois da Biblioteca das 20:09;
  expansão do Atalhos pra 576 ações já entregue 17:29): o
  segmentado lista/galeria no topo da coluna (Ctrl+1/Ctrl+2,
  escolha salva em notas-vista.json) troca a lista por cartões
  2 por linha agrupados por Fixadas/data — título, prévia do
  texto com a checklist desenhada (círculo aberto/feito âmbar),
  reticências quando corta, pin nas fixadas, data e pasta no
  rodapé, selecionado com borda âmbar. Clicar abre a nota,
  setas andam de cartão em cartão (baixo/cima pulam a linha),
  e busca, pastas e Apagadas Recentemente funcionam nas duas
  vistas. Conferido clicando na galeria, num cartão, voltando
  pra lista e pela seta pra baixo. Foto NOVA HQ 1920x1200
  relógio real 20:28. Só local, nada GitHub/Drive.
  Próxima rotação: Lembretes.

- **Biblioteca ganha a lista alfabética A–Z igual à App Library
  do iPad** (2026-12-19 20:00, rodízio depois dos Arquivos das
  19:49; expansão do Atalhos pra 576 ações já entregue 17:29):
  tocar na pílula Buscar (ou Ctrl+F) agora abre a lista de todos
  os aplicativos em ordem alfabética — incluindo atalhos e apps
  Muft do Gustavo — agrupada por letra em painel de vidro, com
  ícone, nome e categoria em cada linha, índice de letras à
  direita clicável pra pular de letra, barra de rolagem fina e
  rolagem pela roda, setas, PageUp/PageDown e Home/End andando
  de linha em linha sem cortar nada na borda. Digitar filtra a
  própria lista (buscar "ca" mostra Calculadora, Calendário,
  Câmera e Canva, sem Telefone/Gmail pela categoria), Enter abre
  o selecionado, botão direito continua abrindo o menu do app e
  Cancelar/Esc volta pra grade de categorias 2x2. Conferido
  clicando na busca, no índice de letras, digitando "ca", nas
  setas e no Cancelar. Foto NOVA HQ 1920x1200 relógio real
  20:09. Só local, nada GitHub/Drive. Próxima rotação: Notas.

- **Arquivos ganha vista em colunas igual ao Finder**
  (2026-12-19 19:40, rodízio depois da Fototeca das 19:26;
  expansão do Atalhos pra 576 ações já entregue 17:29): o
  segmentado da toolbar ganhou o terceiro botão (ícones /
  lista / colunas, Ctrl+3). Cada pasta escolhida abre a
  coluna seguinte ao lado com chevron, a seleção da coluna
  ativa é azul e a das pastas mães fica cinza, igual ao
  MacBook; arquivo escolhido mostra a prévia grande à
  direita — foto com cantos arredondados e sombra, nome,
  Tipo/Tamanho/Modificado/Dimensões reais e botões Abrir e
  Visualização Rápida que funcionam. Setas esquerda/direita
  voltam/entram de coluna, cima/baixo andam na coluna da
  seleção, a barra de caminho acompanha a trilha inteira e
  trilha profunda rola mostrando as últimas colunas.
  Conferido clicando Início › Imagens › papeis-de-parede ›
  papel-de-parede-aurora.jpg e pelo teclado
  (esquerda/baixo/direita/baixo). Foto NOVA HQ 1920x1200
  relógio real 19:49. Só local, nada GitHub/Drive.
  Próxima rotação: Biblioteca de Aplicativos.

- **Fototeca: Anos/Meses/Dias em cartões e grade por mês**
  (2026-12-19 19:20, rodízio depois dos Ajustes das 19:14;
  expansão do Atalhos pra 576 ações já entregue 17:29): o
  segmentado Anos/Meses/Dias só trocava o título e todas as
  fotos ficavam sob o mês da primeira. Agora Anos/Meses/Dias
  são cartões grandes igual ao Fotos do Mac — foto de capa
  recortada sem distorcer, degradê embaixo, data forte em
  branco e contagem real (16 e 15 de dezembro, 2 fotos cada;
  Anos em cartão largo 2026) — clicar num cartão (ou Enter)
  abre Todas as Fotos naquela foto, e a grade agrupa por mês
  de verdade, com o cabeçalho de cada mês rolando junto.
  Conferido clicando Dias, no cartão e em Anos. Foto NOVA HQ
  1920x1200 relógio real 19:26. Só local, nada GitHub/Drive.
  Próxima rotação: Arquivos.

- **Ajustes > Aparência com prévia Claro/Escuro igual ao MacBook**
  (2026-12-19 19:00, rodízio depois da Calculadora das 19:08;
  expansão do Atalhos pra 576 ações já entregue 17:29): o
  segmentado Claro/Escuro virou dois mini desktops desenhados em
  imagem 4x — papel de parede aurora de verdade, barra de menus
  com relógio real, Ilha fechada preta, janela com lateral e
  seleção na cor de destaque e Dock de vidro flutuando — com
  anel na cor de destaque e bolinha de rádio no escolhido.
  Clicar salva e aplica de verdade (conferido clicando no
  Escuro na casa de teste). Foto NOVA HQ 1920x1200 relógio real
  19:14. Só local, nada GitHub/Drive. Próxima rotação: Fototeca.

- **Calculadora ganha Converter igual ao MacBook** (2026-12-19
  18:40, rodízio recomeçando na Calculadora depois da Ilha das
  18:25; expansão do Atalhos pra 576 ações já entregue 17:29):
  pílula Converter no topo (ou Ctrl+3) abre painel ao lado em
  imagem 4x com 8 categorias de verdade — Comprimento, Massa,
  Temperatura, Volume, Tempo, Área, Velocidade e Dados, 43
  unidades — usando o valor do visor, que acompanha ao digitar.
  Cartões De/Para com unidade clicável pra trocar, botão de
  inverter desenhado, "Usar resultado" volta pro visor e entra
  no Histórico, e "Também equivale a" mostra outras unidades da
  categoria. Conversões conferidas (100 km = 62,1371 mi,
  30 °C = 86 °F, 1 kg = 2,204623 lb...). De quebra: janela
  flutuante não remapeia mais ao mudar de tamanho (cantos
  expostos ficavam com triângulo cinza sem repintar) e a área de
  trabalho redesenha em blocos quando uma região é exposta.
  Foto NOVA HQ 1920x1200 relógio real 19:08. Só local, nada
  GitHub/Drive. Próxima rotação: Ajustes.

- **Ilha Dinâmica com HUD de volume e brilho** (2026-12-19 18:20,
  rodízio depois do Spotlight; expansão do Atalhos pra 576 ações
  já entregue 17:29): mexer no volume/brilho agora expande a Ilha
  igual ao iPhone — alto-falante desenhado (com X de mudo no zero)
  ou sol do brilho, barra branca segmentada e percentual, aviso
  mais baixo que uma Live Activity e some em 2,5 s (apps/ilha.py
  tipos volume/brilho, comandos `ilha.py volume 70`/`brilho 90`).
  Ligado de verdade nos sliders de Ajustes > Sons e Tela e Brilho
  (com freio ao arrastar) e nas ações de volume/brilho do
  Atalhos. Fechada segue pílula preta sem câmera/relógio.


- **Spotlight responde datas em português** (2026-12-19 18:00,
  rodízio depois do Terminal): "quantos dias até 25 de dezembro"
  mostra sexta-feira, 25 de dezembro, faltam 6 dias e 25/12/2026;
  também "daqui a 15 dias/semanas/meses/anos", "1 de janeiro",
  "25/12/2026", hoje/amanhã/ontem — tudo local com a data real,
  Enter copia a data (apps/apps_v9.py _data_spotlight).

- **AirDrop de verdade no PC, módulo opcional (pacote PC v3)**
  (2026-12-19 ~17:42, Gustavo perguntou se não existe ferramenta de
  código aberto pra Linux dar compatibilidade com AirDrop de
  verdade): existe — o Owly (t4t5/owly, MIT, sucessor do
  OWL+OpenDrop) fala o enlace AWDL, mas depende da placa Wi-Fi
  (modo monitor com injeção; Intel AX* só em modo exclusivo, com o
  Wi-Fi comum caindo enquanto ligado; modo compartilhado pede o
  roteador no canal 6, 44 ou 149; "somente contatos" continua
  impossível sem certificados da Apple, funciona em "Todos").
  Novo pc/airdrop_real.py: detector em português (placa, driver,
  PCI ID, modo monitor via iw, canal atual, ambiente virtualizado,
  tabela de placas testadas/que falham, owly doctor quando
  instalado) com veredito honesto sem promessa; supervisor que sobe
  `owly radio up --json` + `owly receive --json` em
  Downloads/AirDrop, pedidos com Aceitar/Recusar por socket local
  (expiram em ~15 s), aviso na Ilha Dinâmica e notificação, nome do
  aparelho configurável (só passa --name se a versão do Owly tiver
  a opção; senão avisa que o iPhone mostra o nome do computador) e
  "perguntar antes de aceitar" ligável. Novo pc/instalar-airdrop.sh:
  detecta primeiro, baixa o .deb oficial do GitHub do projeto na
  hora (código do Owly NÃO embutido no zip), instala pelo apt,
  libera TCP 8771 só na awdl0 se o ufw estiver ativo,
  --so-detectar/--dry-run/--atualizar/--desinstalar/--forcar;
  instalar-pc.sh ganhou --com-airdrop. Ajustes > AirDrop refeito:
  interruptor do AirDrop de verdade, nome, confirmar, botões
  Aceitar/Recusar nos pedidos pendentes, instalar/testar placa, e o
  LocalSend como plano B declarado (não é AirDrop). LEIA-ME-PC
  ganhou o Passo 5 com requisitos, canais, velocidade esperada
  (~1,3 MB/s recebendo) e o aviso de que no UTM do iPad não
  funciona por falta de acesso direto à placa. Testado aqui:
  sintaxe, detector neste ambiente dizendo honestamente que não há
  placa Wi-Fi real (virtualizado, sem provar transferência),
  dry-run resolvendo o pacote oficial v0.5.0, supervisor inteiro
  com Owly falso (ligar, pedido, aceitar pelo socket, recebido,
  desligar) e a seção dos Ajustes construindo/recarregando em Xvfb.
  NÃO testado: download/instalação do Owly de verdade nem
  transferência com iPhone — só no PC dele, com a placa dele.
  Pacote computador-retro-pc-v3.zip nos files do goal. Só local,
  nada pro GitHub/Drive.

- **Terminal com Perfis igual ao do MacBook** (foto 17:45,
  2026-12-19, rodízio retomado no Terminal depois dos 576
  atalhos): botão de ajustes desenhado na barra de título (ou
  Ctrl+Shift+P) abre o painel Perfis em imagem 4x com 8 perfis
  de verdade — Pro, Básico, Oceano, Grama, Areias Vermelhas,
  Romance, Homebrew e Aerogel Prata — cada cartão com mini
  Terminal nas cores do perfil (fundo, prompt, texto, cursor),
  nome e selo no escolhido. Clicar aplica na hora em todas as
  abas (fundo, texto, texto suave, prompt, cursor, seleção e
  rolagem) e salva em terminal-perfil.txt pra próxima abertura;
  aba nova já nasce no perfil. Conferido clicando no Oceano na
  casa de teste: fundo azul aplicado e "oceano" salvo no arquivo.
  Foto NOVA HQ 1920x1200 relógio real 17:45 com o painel aberto e
  o Oceano aplicado. Sem emoji, Ilha preta fechada, Dock vidro
  25% maior e mais quadrada mantida. Só local, nada pro
  GitHub/Drive. Próxima rotação: Spotlight.

- **Configuração Inicial igual à do MacBook, com tela de update e
  etapa da Ilha Dinâmica** (2026-12-19 ~17:26–17:42, pedidos do
  Gustavo: "Reforma igual à configuração inicial do MacBook",
  "coloca uma tela de update caso não estiver na versão mais
  recente", "põe uma configuração para se vai querer ilha dinâmica
  ou não" e grade com todas as telas): novo
  apps/configuracao_inicial.py, assistente em tela cheia sobre a
  aurora (cartão de vidro bem arredondado, progresso com pontinhos
  e "Etapa X de 9", Voltar/Continuar/Pular, sem emoji/inicial, sem
  faixa branca, Ilha preta fechada sem câmera/relógio, relógio real
  na barra superior). 9 etapas salvando de verdade: Boas-vindas/Olá;
  Idioma (pt-BR/English/Español, salva "idioma" e troca o idioma do
  próprio assistente na hora); Wi-Fi (redes reais via nmcli quando
  existe, com senha e conectar; no UTM mostra o estado real da rede
  compartilhada do iPad e segue, sem rede fake); Atualização
  (verifica de verdade o version.json de
  programacaogu/computador-retro igual ao atualizar-sistema.sh —
  no teste, local 10.11.0 x remota 10.8.0 = "está atualizado";
  havendo nova, mostra atual x nova + novidades, Atualizar agora
  roda o updater real com a última linha do log, sem % inventada,
  Lembrar depois pula; sem internet diz que não conseguiu verificar
  e segue); Conta (nome vai pra tela de bloqueio, senha só com
  números com confirmação e hash em config.json, ou Definir depois);
  Aparência claro/escuro com prévia (salva "aparencia", cartão muda
  na hora); Ilha Dinâmica sim/não com prévia das duas telas (salva
  "ilha_dinamica", mesma chave de Ajustes > Ilha Dinâmica, e a Ilha
  do topo do assistente reflete na hora); Papel de parede (aurora
  padrão + Maré azul/Pôr do sol/Grafite reais em ~/Pictures, fundo
  muda na hora e salva nos dois lugares que o sistema lê); Pronto
  com resumo. Roda sozinho só na primeira vez em instalação nova
  (autostart configuracao-inicial.desktop via
  aplicar-visual-macbook-v9.py, --primeira-vez; quem já usa não é
  interrompido), marca "configurado" e cai na tela de bloqueio;
  reabrir pra testar em Ajustes > Geral > Configuração Inicial.
  Nada fake (sem Apple ID/iCloud/Face ID/Apple Pencil/bateria).
  Testado em casa nova clicando o fluxo inteiro (Xvfb 1920x1200,
  teste-setup-macbook.py): idioma en->pt salvo, update real
  conferido, erro de senha e correção, escuro->claro, Ilha
  desligada->ligada, papel Maré->Aurora, concluído sem reabrir
  sozinho, --reabrir com Esc e casa nova caindo na tela de bloqueio.
  Fotos HQ de cada etapa + grade com as 9 telas rotuladas em
  hidden_files/computador-retro-setup-macbook-*.png (grade:
  computador-retro-setup-macbook-todas-as-telas.png; tela de update
  com versão nova capturada em simulação declarada na própria tela,
  --simular-update). Só local, nada pro GitHub/Drive.
- **Atalhos com 576 ações de verdade** (foto 17:29, 2026-12-19,
  pedido do Gustavo às 17:18: "o Atalhos deve ter mais de 500
  atalhos"): o catálogo saiu de 26 pra 576 ações em 12 categorias
  (Rotinas prontas, Apps, Web, Produtividade, Arquivos, Sistema,
  Foco, Tempo, Voz e Avisos, Muse, Cálculos e Conversões, Texto),
  com contador real no topo da folha Adicionar ação, busca e
  rolagem por categoria em lotes de 90 (Mostrar mais no fim, pra
  folha não travar). Cada entrada combina uma operação real com
  app/site/busca/modelo/valor pronto — abrir cada app e pasta,
  53 sites, buscas prontas por serviço e tema (YouTube, Spotify,
  Maps, Wikipédia, Gmail, GitHub, Printables, Mercado Livre,
  tradutor por idioma, clima por cidade), modelos de nota,
  lembrete, evento e texto de atendimento, pastas e arquivos
  modelo, volume/brilho em valores prontos, informações reais do
  sistema, modos de Foco, timers, frases de voz e aviso, comandos
  pro agente Muse e 32 rotinas em sequência (Bom dia, Estudar pra
  valer, Imprimir encomenda, Silêncio total…). Operações novas que
  executam de verdade: calcular (com % e raiz), converter unidade,
  transformar texto, mostrar/copiar informação, contar arquivos da
  pasta e rotina em sequência; nota modelo já vem com conteúdo.
  Ao tocar, cada uma vira bloco comum com parâmetro pronto e
  editável. Conferido em casa de teste: 576 rótulos únicos, apps
  e sites válidos, planos do agente sem confirmação pendente,
  todas as contas e conversões executadas e amostras de cada
  operação rodando (teste-atalhos-500-1720.py, --teste OK). Sem
  emoji, Ilha preta fechada, Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada pro GitHub/Drive. Próxima rotação:
  Terminal (retoma o rodízio completo).

- **PC v2 com Bambu Studio de verdade (computador-retro-pc-v2.zip,
  1,32 MB)** (2026-12-19 ~17:24, Gustavo perguntou se roda o Bambu
  no PC parado): pc/instalar-bambu.sh em português baixa o AppImage
  oficial do GitHub da Bambu Lab (a wiki manda baixar a versão
  Linux de lá; variante ubuntu22.04/24.04 conforme a base do Mint,
  versão mais nova consultada na API com reserva v02.09.02.65
  conferida em 2026-12-19; binário fora do zip, cerca de 189 MB
  baixados na instalação). Idempotente (mesma versão não baixa de
  novo), instala libfuse2 se faltar (com modo extrair-e-rodar de
  reserva), ícone original extraído do próprio AppImage, atalhos
  no menu e área de trabalho do Mint, item na Dock (plank/dock1,
  com backup do settings) e entrada na Biblioteca (Criatividade;
  clicar sem ter instalado abre o instalador num terminal).
  --remover-atalho tira só atalhos/Dock, sem tocar no programa nem
  em ~/.config/BambuStudio. instalar-pc.sh pergunta se quer o
  Bambu junto (ou --com-bambu) e refaz os atalhos dele ao
  reinstalar. LEIA-ME-PC ganhou o Passo 4. Testado aqui: sintaxe,
  dry-run (também de dentro do zip extraído), atalhos/Dock criados
  duas vezes em HOME temporária sem duplicar, remover-atalho
  restaurando o settings da Dock, busca 'bambu' na Biblioteca e
  cabeçalho dos dois links oficiais vivos (HTTP 200, 188.738.040
  bytes na variante 24.04). NÃO baixado/instalado aqui nem testado
  num PC/Mint real. Nada pro GitHub/Drive.
- **Versão para PC preparada (computador-retro-pc-v1.zip, 1,31 MB)**
  (2026-12-19 ~17:20, pedido do Gustavo pro PC parado Core i3/2 GB/
  Windows 7 que ele quer com 8 GB + SSD e Bambu Studio): pacote de
  instalação x86_64 sobre Linux Mint XFCE/Ubuntu em
  goals/.../files/computador-retro-pc-v1.zip, com fontes em pc/
  (instalar-pc.sh idempotente em português com --dry-run, backup das
  configurações alteradas, camada MacBook via autostart sobre o XFCE
  sem trocar a sessão do Mint, desktop normal como saída de
  emergência, desinstalar-pc.sh restaurando o backup, abrir/sair e
  LEIA-ME-PC.md com o passo a passo seguro: testar Mint pelo
  pendrive sem instalar, só depois do upgrade instalar o Linux e o
  pacote, como voltar atrás). Convive com o Bambu Studio (base
  Ubuntu); com 2 GB fica pesado, alvo é 8 GB — dito no instalador e
  no LEIA-ME. Testado de verdade aqui: sintaxe bash/Python, dry-run,
  instalação simulada em HOME temporária duas vezes (idempotente,
  backup original mantido), camada inteira subindo do caminho
  instalado em Xvfb 1920x1200 (barra de menus, Ilha, tela inicial,
  Dock — foto em hidden_files/computador-retro-pc-v1-teste-
  instalacao.png), sair fechando tudo e desinstalador restaurando
  o arquivo original. NÃO testado num PC/Mint real nem com apt de
  verdade. Sem segredos/ROM/BIOS/FIFA/filler; nada pro GitHub/Drive.
- **Relógio: Cronômetro e Timers com botões circulares do MacBook**
  (foto 17:06, 2026-12-19, rodízio completo — Relógio depois do
  Calendário das 16:48): os botões em pílula genéricos viraram os
  círculos tingidos do Relógio do MacBook — Iniciar verde, Pausar
  vermelho, Volta/Zerar/Cancelar cinza, desenhados em 4x com anel
  fino da mesma cor. Mostrador do Cronômetro maior e leve, voltas
  centralizadas com fio separador (mais rápida verde, mais lenta
  vermelha, conferido rodando com duas voltas reais na foto).
  Timers: anel maior (300px), presets em pílula clarinha com o
  selecionado tingido de laranja (5 min já marcado ao abrir) e os
  mesmos círculos Cancelar/Iniciar. Sem emoji/inicial, Ilha preta
  fechada, Dock vidro 25% maior e mais quadrada mantida. Só local,
  nada pro GitHub/Drive. Próxima rotação: Terminal.

- **Calendário com Dia/Semana/Mês/Ano igual ao MacBook**
  (foto 16:48, 2026-12-19, rodízio completo retomado depois das
  quatro correções prioritárias — Calendário depois do Atalhos
  das 16:26): o Calendário só tinha a vista Mês. Agora tem o
  segmentado Dia/Semana/Mês/Ano no topo, igual ao MacBook, e as
  quatro vistas de verdade: Semana com colunas DOM–SÁB, hoje em
  vermelho com a coluna tingida, eventos em pílula azul e linhas
  de hora (8h–17h); Dia com cartão grande do dia (dia da semana,
  número enorme, selo Hoje) e a lista de eventos ao lado, com
  estado vazio limpo; Ano com os 12 meses em grade 4x3, hoje em
  vermelho, pontinho nos dias com evento e clique no mês abrindo
  a vista Mês dele. As setas ‹ › andam conforme a vista (dia,
  semana, mês ou ano), duplo clique num dia abre a vista Dia e
  o título vira só o ano na vista Ano. Conferido à parte nas
  quatro vistas (teste-calendario-dia/ano/mes-1640.png; a grade
  do Ano foi refeita de 3x4 pra 4x3 porque os mini-meses cortavam
  embaixo). Eventos da foto são só da casa de teste. Sem
  emoji/inicial, Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada pro GitHub/Drive. Próxima rotação: Relógio.
- **Atalhos com variedade de ações de verdade** (foto 16:26,
  2026-12-19, correção prioritária 4 de 4 que o Gustavo pediu às
  14:55-15:04 — app inteiro na tela de criar um atalho novo, pra
  ele julgar a variedade): eram só 10 ações, agora são 26 reais
  em 9 categorias (Apps, Web, Produtividade, Arquivos, Sistema,
  Foco, Tempo, Voz e Avisos, Muse) — novas: abrir pasta/arquivo,
  pesquisar na web, pesquisar e resumir, marcar no Calendário,
  copiar texto, criar pasta/arquivo de texto, organizar
  Downloads, aparência clara/escura, volume, brilho, capturar a
  tela, bloquear a tela, timer na Ilha e mostrar a hora, todas
  executando de verdade (testadas em casa de teste). A folha
  Adicionar ação virou agrupada por categoria, rolável com a
  rodinha, com contador "26 ações em 9 categorias" no topo e a
  dica de cada ação; campo de nome ganhou "Nome do atalho" em
  cinza. Sem emoji, ícones desenhados, Dock vidro 25% maior e
  mais quadrada mantida. Só local, nada pro GitHub/Drive. As
  quatro correções prioritárias acabaram: o rodízio completo
  retoma a partir de Calendário.
- **Ajustes com a lateral mais espaçada, igual ao MacBook**
  (foto 16:06, 2026-12-19, correção prioritária 3 de 4 que o
  Gustavo pediu às 14:55-15:04): as linhas da lateral eram de
  30px coladas umas nas outras, com o separador de grupo quase
  sem respiro. Agora cada item tem 38px, a seleção/hover respira
  dentro da linha (recuo maior, cantos mais redondos), o ícone
  fica centrado com mais folga pro texto, os grupos ganharam
  respiro de verdade em volta do fio separador, a conta subiu
  pra 62px e o topo (semáforo e busca) ficou mais arejado.
  Como linhas mais altas escondem mais seções abaixo da dobra,
  a rodinha da lateral foi consertada junto: ela só escutava
  MouseWheel, que no Linux/UTM não chega, e agora rola com a
  rodinha de verdade (Button-4/5) só com o mouse sobre a
  lateral — conferido rolando até o fim da lista
  (teste-ajustes-rolagem-1600.png, Exportar Configurações
  visível sem corte). Sem emoji/inicial, nada fake nos Ajustes,
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  pro GitHub/Drive. Próxima correção prioritária: Atalhos por
  último, tela de criar atalho novo inteira; só depois retoma
  o rodízio a partir de Calendário.
- **Relógio refeito igual ao macOS 26** (foto 15:52, 2026-12-19,
  correção prioritária 2 de 4 que o Gustavo pediu às 14:55-15:04):
  saiu o segmentado do topo; agora tem a lateral flutuante de vidro
  do macOS 26 desenhada em 4x, com ícones desenhados em laranja
  (globo, sino, cronômetro, timer — sem emoji) e seleção em pílula
  branca de vidro: Relógio Mundial / Alarmes / Cronômetro / Timers.
  O Mundial virou lista igual à do MacBook: mostrador analógico
  pequeno (claro de dia, escuro à noite, segundos laranja), cidade
  e diferença no meio e hora digital grande e leve à direita, com
  fio entre as linhas; o botão + de vidro no topo adiciona cidade
  (Lisboa, Buenos Aires, Los Angeles, Sydney). Alarmes é novo e de
  verdade: hora grande e leve, rótulo e dias, switch verde, apagar
  no × e formulário pra adicionar, salvo em relogio-alarmes.json;
  na hora certa toca e avisa na Ilha Dinâmica. Cronômetro e Timers
  mantidos, título do painel acompanha a lateral e as setas andam
  pelas quatro seções. Conferido à parte clicando em Alarmes na
  lateral (teste-relogio-alarmes-1540.png, com alarmes de exemplo
  só na casa de teste). Sem emoji/inicial, Dock vidro 25% maior e
  mais quadrada mantida. Só local, nada pro GitHub/Drive. Próxima
  correção prioritária: Ajustes com a lateral mais espaçada;
  depois Atalhos por último; só depois retoma o rodízio a partir
  de Calendário.
- **Biblioteca refeita igual à App Library do iPad de verdade**
  (foto 15:22, 2026-12-19, correção prioritária 1 de 4 refeita a
  pedido do Gustavo às 15:04 — "Olha a do iPad"; a versão das
  15:02 com cartões de vidro gigantes não conta): sem cartão de
  vidro atrás das categorias; grupinhos 2x2 de ícones em tamanho
  normal de tela inicial direto sobre o papel de parede
  desfocado, 3 ícones grandes + grupinho de mini-ícones no canto
  inferior direito, nome da categoria embaixo, busca em pílula no
  topo ao centro, Sugestões no topo à esquerda e grade começando
  mais para a esquerda com bastante respiro. Clique no rótulo
  Social conferido abrindo a categoria. Só local, nada
  GitHub/Drive. Próxima correção prioritária: Relógio idêntico
  ao macOS 26; depois Ajustes com a lateral mais espaçada e
  Atalhos por último; só depois retoma o rodízio a partir de
  Calendário.
- **Biblioteca: grade ancorada à esquerda, que nem a App Library
  do iPad** (foto 15:02, 2026-12-19, 1ª das correções prioritárias
  que o Gustavo pediu às 14:55, furando a fila do rodízio): a
  grade de categorias era centralizada e a última fileira
  (Social/Utilitários/Meus Atalhos) flutuava no meio da tela com
  um recuo. Agora a grade começa na margem da esquerda, os
  cartões ficaram um pouco menores (respiro maior à direita) e a
  fileira incompleta fica alinhada embaixo da primeira coluna,
  com o lugar vazio no canto inferior direito, igual ao iPad. O
  painel de categoria/busca também ancorou na mesma margem da
  esquerda (antes centrado) e o estado vazio centra no painel.
  Conferido à parte clicando no rótulo Social na primeira coluna:
  a categoria abriu com o painel à esquerda. Sem emoji/inicial,
  Biblioteca tela cheia, Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada pro GitHub/Drive. Próxima correção
  prioritária: Relógio idêntico ao macOS 26.

- **Lembretes: Sinalizados e Concluídos igual ao MacBook** (foto
  14:47, 2026-12-19, rodízio completo de 20 em 20 min, Lembretes
  depois das Notas das 14:30): a lateral só tinha Hoje/Todos e as
  listas. Agora tem as listas inteligentes Sinalizados (bandeira
  laranja desenhada) e Concluídos (visto em círculo cinza), com
  contadores reais. Cada linha ganhou a bandeira desenhada no fim
  (laranja cheia se sinalizado, contorno cinza clarinho senão,
  mais presente no hover): clicar sinaliza/dessinaliza, e
  Ctrl+Shift+F faz o mesmo no selecionado; o campo sinalizado
  fica no lembretes.json, a busca acha por "sinalizado", duplicar
  copia a bandeira e lembrete criado em Sinalizados já nasce
  sinalizado. Concluídos junta os feitos de todas as listas com
  subtítulo próprio e o botão Limpar concluídos no topo direito
  (saiu da lateral, que com 7 linhas não cabia mais). Conferido
  no lembretes.json da casa de teste: clicar na bandeira ligou o
  sinalizado; na inspeção, Canvas.lift (que é tag_raise) quebrava
  a troca pra Concluídos e foi trocado por tk.Misc.lift. Sem
  emoji/inicial, Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada pro GitHub/Drive. Próxima rotação: Atalhos.

- **Notas: Apagadas Recentemente igual ao MacBook** (foto
  14:30, 2026-12-19, rodízio completo de 20 em 20 min, Notas
  depois da Biblioteca das 14:12): apagar apagava de vez na
  hora, sem volta. Agora a nota vai pra pasta Apagadas
  Recentemente embaixo das pastas da lateral (lixeira
  desenhada âmbar, contagem real, lateral um pouco mais larga
  pro rótulo caber sem reticências), some das outras pastas e
  das contagens, e fica 30 dias: na lista, dias restantes e
  pasta de origem; no editor, somente leitura com aviso âmbar
  desenhado em 4x ("Será apagada de vez em 29 dias") e botões
  Restaurar (volta pra pasta dela) e Apagar de vez. Passados
  30 dias some sozinha ao abrir o app; formatar/lista/fixar/
  mover/duplicar não agem na nota apagada, Nova sai das
  Apagadas pra pasta Notas e o rodapé não trunca mais texto
  longo. Guardado só no campo apagada_em do notas.json.
  Conferido à parte no notas.json da casa de teste: lixeira da
  toolbar moveu a nota fixada pras Apagadas (desfixando),
  Restaurar limpou o apagada_em e Apagar de vez removeu a
  nota. Na inspeção: frase do aviso encurtada (passava
  embaixo dos botões), contador descolado do rótulo e
  cabeçalho de grupo redundante removido. Sem emoji/inicial,
  Dock vidro 25% maior e mais quadrada mantida. Só local,
  nada pro GitHub/Drive. Próxima rotação: Lembretes.

- **Biblioteca: menu do botão direito igual à App Library**
  (foto 14:12, 2026-12-19, rodízio completo de 20 em 20 min,
  Biblioteca depois dos Arquivos das 13:45): não havia menu
  nenhum num app — pra pôr na Tela de Início só arrastando, e
  pra Dock não tinha caminho a partir daqui. Agora botão
  direito (ou tecla Menu no app selecionado) abre o cartão de
  vidro escuro perto do ícone, desenhado em 4x com sombra,
  fio de luz e ícones desenhados: app e categoria no topo,
  Abrir, Adicionar/Remover da Tela de Início (conforme o
  estado real), Adicionar à Dock ou "Já está na Dock" com
  certo verde, e Ver em <categoria>. Tudo vale de verdade:
  conferido à parte pondo o Canva na Tela de Início
  (tela-inicial.json ganhou o item) e abrindo Criatividade
  pelo menu; destaque azul da linha ao passar o mouse, Esc e
  clique fora fecham só o menu. Na inspeção o menu ficou mais
  fechado, porque os ícones de trás vazavam por ele. Sem
  emoji/inicial, Biblioteca tela cheia, Dock vidro 25% maior
  e mais quadrada mantida. Só local, nada pro GitHub/Drive.
  Próxima rotação: Notas.

- **Arquivos: Etiquetas igual ao Finder do MacBook** (foto
  13:45, 2026-12-19, rodízio completo de 20 em 20 min,
  Arquivos depois da Fototeca das 13:30): a lateral terminava
  na Lixeira e metade dela ficava vazia, sem jeito de marcar
  arquivo. Agora tem a seção Etiquetas com as 7 cores do
  MacBook (vermelho, laranja, amarelo, verde, azul, roxo,
  cinza), bolinha desenhada em 4x com fio de luz e contagem
  real à direita. Botão direito num arquivo ganha o submenu
  Etiquetas pra marcar, trocar ou remover (a cor atual vem
  com sinal de certo); o arquivo marcado ganha a bolinha da
  cor ao lado do nome na lista e no canto do ícone na vista
  em ícones. Clicar numa cor junta os marcados de todas as
  pastas numa vista só (na foto, Verde com 4: Início,
  Documentos e Downloads), com título, trilha "Etiquetas ›
  Verde", busca, ordenação e voltar/avançar funcionando;
  etiqueta vazia explica como marcar. Guardado em
  etiquetas.json, duplicar copia a etiqueta e arquivo apagado
  sai da contagem sozinho. Vista em ícones conferida à parte.
  Sem emoji/inicial, Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada pro GitHub/Drive. Próxima rotação:
  Biblioteca de Aplicativos.

- **Fototeca: foto ampliada e painel de informações, igual ao
  Fotos do MacBook** (foto 13:30, 2026-12-19, rodízio completo
  de 20 em 20 min, Fototeca depois dos Ajustes das 13:05):
  clicar duas vezes abria uma janelinha preta crua, sem voltar,
  sem trocar de foto e sem informação, e o (i) só trocava o
  texto do rodapé. Agora a foto abre na mesma janela: voltar
  com o nome do álbum, data e "1 de 4 fotos" no topo, coração
  e (i), lupa de zoom (clique duplo amplia e arrastar move,
  setas somem com zoom), setas dos lados, tira de miniaturas
  embaixo centrada na foto e painel Informações à direita com
  prévia, data por extenso, arquivo, formato, dimensões,
  tamanho, megapixels e pasta reais (sem inventar local nem
  câmera). Setas do teclado trocam de foto, Esc volta pra
  grade e o (i) da grade abre direto no painel. Conferido à
  parte: seta pra segunda foto (1.890 × 1.080, 204 KB) e zoom.
  Sem emoji/inicial, Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada pro GitHub/Drive. Próxima rotação:
  Arquivos.

- **Ajustes: cor de destaque igual à do MacBook** (foto 13:05,
  2026-12-19, rodízio completo de 20 em 20 min, Ajustes depois
  da Calculadora das 12:56): a página Aparência era só
  claro/escuro, Liquid Glass e tamanho do texto, com metade da
  janela vazia. Agora tem as 8 bolinhas do MacBook (azul, roxo,
  rosa, vermelho, laranja, amarelo, verde, grafite), escolhida
  com anel e sinal de certo e nome ao lado, desenhadas em 4x.
  Vale de verdade e na hora, sem reabrir: seleção da lateral
  tingida na cor (na foto, verde), botões, controles
  deslizantes e barra de armazenamento; salvo em config.json
  (cor_destaque), páginas já abertas renascem na cor nova.
  Sem emoji/inicial, Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada pro GitHub/Drive. Próxima rotação:
  Fototeca (Galeria).

- **Calculadora: científica completa e ordem das operações,
  igual à do MacBook** (foto 12:56, 2026-12-19, rodízio
  completo de 20 em 20 min, Calculadora recomeçando a volta
  depois da Ilha das 12:25): a científica era uma coluna de 5
  botões e a conta ia da esquerda pra direita (2 + 3 × 4 dava
  20). Agora é a grade inteira do MacBook, 6×5 ao lado da
  básica com o visor na largura toda: parênteses, memória
  mc/m+/m−/mr (mc/mr apagam com a memória vazia, selo
  "M = 1.250" no visor), 2nd aceso trocando pra sin⁻¹/cos⁻¹/
  tan⁻¹, sinh⁻¹/cosh⁻¹/tanh⁻¹, yˣ, 2ˣ, logᵧ e log₂, x²/x³/
  xʸ/eˣ/10ˣ, 1/x/²√x/³√x/ʸ√x, ln/log₁₀, x!, sin/cos/tan,
  sinh/cosh/tanh, e, EE (1,5×10³), Rad/Deg com selo Rad no
  visor em radianos, π e Rand. A expressão inteira aparece em
  cima com parênteses e expoente pequenininho (2¹⁰, ³√(27),
  log₂(8)), a ordem das operações é a de verdade (2 + 3 × 4 =
  14, parênteses mudam a conta), encostar número multiplica
  (2π), π/e/resultados guardam o valor exato (ln(e) = 1) e os
  erros explicam em português. Na foto: 1.250 guardado no m+,
  sin(30°) = 0,5 no visor e no Histórico; estado 2nd/Rad
  conferido à parte e 36 contas testadas. Sem emoji/inicial,
  Dock vidro 25% maior e mais quadrada mantida. Só local,
  nada pro GitHub/Drive. Próxima rotação: Ajustes.

- **Ilha Dinâmica: timer de verdade, igual à Live Activity**
  (foto 12:25, 2026-12-19, rodízio completo de 20 em 20 min,
  Ilha depois do Spotlight das 12:09): o timer na Ilha era
  enfeite — "Timer / Contagem em andamento", anel fixo e o
  tempo restante jogado fora. Agora o evento carrega fim/total,
  a Ilha conta sozinha a cada segundo, mostra o restante grande
  em laranja à direita (4:54 na foto), anel proporcional ao que
  falta com pontas arredondadas e "Termina às 12:30" real;
  pausado mostra o restante congelado e "Pausado", e o aviso de
  fim mantém título/texto com anel cheio. O Relógio avisa a Ilha
  ao iniciar, pausar e cancelar o timer. A largura sob medida
  passou a medir com a mesma fonte do desenho (antes media com
  fonte menor e cortava texto que cabia, tipo "Pensando no
  próximo pas…"). Sem emoji/inicial, só local (nada pro
  GitHub/Drive). Próxima rotação: Calculadora (recomeça o
  rodízio completo).

- **Spotlight: conversão de unidades, destaque da busca e
  rodapé de teclas, igual ao MacBook** (foto 12:09, 2026-12-19,
  rodízio completo de 20 em 20 min, Spotlight depois do
  Terminal das 11:49): o vidro líquido não mudou (distorção
  forte no aro, reflexo médio, sem costura); o que faltava era
  o resto do Spotlight do MacBook. Agora "25 km em milhas",
  "180 cm em polegadas", "32 °c em °f", "2 gb em mb" e afins
  convertem na hora (comprimento, massa, volume, dados, tempo
  e temperatura, tudo local — moeda não entra, cotação velha
  seria número inventado), com linha grande do resultado,
  seção "Também" com as outras unidades da família e Enter
  copiando; o trecho buscado vem em branco forte nos títulos
  dos resultados com o resto fosco; arquivo mostra tipo,
  tamanho real em MB/GB, data (hoje/ontem/dia) e pasta;
  seção com mais de um resultado mostra a contagem à direita;
  o estado vazio ganhou o rótulo "Sugestões" sobre a grade; e
  o cartão ganhou rodapé com teclas desenhadas em cápsula de
  vidro (setas navegar, Enter abrir, Esc fechar). Busca
  "nota", conversão e estado vazio conferidos em foto. Sem
  emoji/inicial, só local (nada pro GitHub/Drive). Próxima
  rotação: Ilha Dinâmica.

- **Terminal: abas de verdade, busca, fonte e cores ANSI
  completas, igual ao Terminal do MacBook** (foto 11:49,
  2026-12-19, rodízio completo de 20 em 20 min, Terminal depois
  do Relógio das 11:26): era uma aba só (o + abria outra janela,
  Ctrl+T transpunha letras) e título/aba eram Labels do Tk
  serrilhados. Agora Cmd+T/Ctrl+T/+ abre aba nova na pasta atual
  dentro da janela, cada aba com texto, pasta, histórico e
  comando próprios (ttys000, ttys001...), aba ativa em pílula com
  gradiente e ícone+rótulo centrados em imagem 4x, inativa fosca,
  × fecha só aquela aba, Cmd+W/Ctrl+Shift+W fecha, Ctrl+1..9 e
  Ctrl+Tab trocam, e a aba mostra a pasta ou o processo rodando.
  Título em imagem 4x suave com a grade real (84×20), janela
  980×680, busca Cmd+F/Ctrl+F com pílula, lupa desenhada,
  destaque amarelo/laranja e contagem "1 de 3", fonte com
  Cmd+/Cmd-/Cmd+0 (Ctrl), rolagem fina em imagem 4x, saída com
  ANSI 256 cores/truecolor/fundo/itálico/sublinhado, OSC e \r de
  barra de progresso tratados, cd - volta pra pasta anterior e
  history lista o histórico da aba. Duas abas e busca conferidas
  em foto. Sem emoji/inicial, só local (nada pro GitHub/Drive).
  Próxima rotação: Spotlight.

- **Relógio: mostradores, textos, cronômetro e timer suaves,
  igual ao Relógio do MacBook** (foto 11:26, 2026-12-19, rodízio
  completo de 20 em 20 min, Relógio depois do Calendário das
  11:04): título, data, cidades, detalhes e dica ainda eram
  Labels do Tk serrilhados e os mostradores eram linhas do Canvas
  sem sombra. Agora tudo é imagem 4x reduzida com cache
  (RotuloRelogio, só redesenha quando o texto muda), a face do
  mostrador é imagem 4x em cache dia/noite com sombra delicada,
  gradiente leve, fio de luz e marcas arredondadas (ponteiros
  movidos com coords(), sem apagar tudo no tick), São Paulo
  ganhou o selo "Local", o cronômetro ganhou mostrador/voltas
  suaves e estado vazio "Nenhuma volta ainda", o timer ganhou
  anel em imagem 3x com pontas arredondadas e texto suave, e os
  cartões do Cronômetro/Timer ocupam a janela como o Mundial.
  Mundial, Cronômetro e Timer conferidos. Sem emoji/inicial, só
  local (nada pro GitHub/Drive). Próxima rotação: Terminal.

- **Calendário: lateral igual à do MacBook, com mini-calendário,
  resumo e próximos eventos** (foto 11:04, 2026-12-19, rodízio
  completo de 20 em 20 min, Calendário depois dos Atalhos das
  10:45): o app era só a grade do mês, sem a lateral do
  Calendário do MacBook, as células de fim de semana/mês vizinho
  eram brancas iguais às outras e a pílula de evento tinha um
  pontinho. Agora a janela (1100x700, pra grade não apertar) tem
  lateral cinza clara em imagem 4x com o semáforo, mini-calendário
  clicável do mês exibido (hoje em vermelho, selecionado em
  cinza, pontinho nos dias com evento), "Meu calendário" com a
  contagem real, cartão de resumo (eventos do mês e o próximo) e
  lista de próximos eventos com o dia em destaque; células de
  fim de semana levemente sombreadas, mês vizinho mais cinza com
  fundo casando nos rótulos/pílulas e evento com barrinha lateral
  azul e texto maior. Sem emoji/inicial, só local (nada pro
  GitHub/Drive). Próxima rotação: Relógio.

- **Atalhos: cabeçalho, cartões, abas e estado vazio suaves,
  igual ao Atalhos do MacBook** (foto 10:45, 2026-12-19, rodízio
  completo de 20 em 20 min, Atalhos depois dos Lembretes das
  10:23): título/subtítulo ainda eram Labels do Tk serrilhados,
  a faixa cinza da rolagem ficava na borda mesmo com tudo
  cabendo, o "..." do cartão encostava na lateral, o ícone
  flutuava sem fundo e o estado vazio era um bloco quadrado de
  texto. Agora título/subtítulo e a seção "Todos os atalhos"
  (com contagem à direita) são imagem 4x reduzida, a rolagem só
  aparece quando o conteúdo passa da tela, o cartão ficou mais
  baixo com ícone em quadrado fosco arredondado, play alinhado
  à direita com o "..." centrado embaixo, fio interno delicado
  e anel de foco com respiro branco, a aba ativa ganhou pílula
  azul clara com fio superior em fade e o vazio ganhou cartão
  arredondado desenhado com grade de cartões coloridos.
  Grade cheia e vazia conferidas. Sem emoji/inicial, só local
  (nada pro GitHub/Drive). Próxima rotação: Calendário.

- **Lembretes: cabeçalhos, dicas, botões, separadores e estado
  vazio suaves, igual aos Lembretes do MacBook** (foto 10:23,
  2026-12-19, rodízio completo de 20 em 20 min, Lembretes depois
  das Notas das 10:05): título da lateral, dicas de teclado,
  título/contagem da lista ainda eram Labels do Tk serrilhados,
  Limpar concluídos e o botão + tinham sombra dura/glifo de
  fonte, o fio entre lembretes parava longe da direita e o
  estado vazio era só texto. Agora tudo é imagem 4x reduzida
  com cache (RotuloLembretes com reticências medidas,
  BotaoSuave em gradiente com sombra desfocada/fio de luz/hover
  e + desenhado, separador com fade nas pontas alinhado ao
  texto) e o vazio ganhou cartão desenhado com círculo/visto
  laranja em gradiente e linhas de lista. Lista cheia e vazia
  conferidas. Sem emoji/inicial, só local (nada pro
  GitHub/Drive). Próxima rotação: Atalhos.

- **Notas: cabeçalhos, rodapés, seções e estado vazio suaves,
  igual às Notas do MacBook** (foto 10:05, 2026-12-19, rodízio
  completo de 20 em 20 min, Notas depois da Biblioteca das
  09:44): "Pastas", rodapé da lateral, título/contagem da lista,
  data do editor, rodapé Salvo/contagem e cabeçalhos de seção
  (Fixadas/Últimos 7 dias) ainda eram Labels do Tk serrilhados, e
  o estado vazio era só texto. Agora tudo é imagem 4x reduzida
  (RotuloNotas, mesma chamada .config(text=...), reticências
  medidas, alinhamento esquerda/centro/direita) e o vazio ganhou
  folha de nota desenhada com topo âmbar em gradiente, linhas
  suaves e sombra desfocada. Lista cheia e vazia conferidas.
  Sem emoji/inicial, só local (nada pro GitHub/Drive).
  Próxima rotação: Lembretes.

- **Biblioteca: categoria aberta inteira suave, igual à App
  Library do MacBook** (foto 09:44, 2026-12-19, rodízio completo
  de 20 em 20 min, Biblioteca depois dos Arquivos das 09:23):
  a categoria/busca ainda era texto do Tk — chevron e "Biblioteca"
  serrilhados, título e nomes dos apps sem sombra, estado vazio
  de uma linha só e painel de tela quase inteira com uma fileira
  de apps no topo e um vazio enorme embaixo. Agora tudo é imagem
  4x reduzida com cache: pílula Voltar igual à Buscar/Fechar com
  chevron desenhado, título semibold com contagem de aplicativos,
  nomes com sombra desfocada e reticências medidas na fonte,
  estado vazio com lupa desenhada e explicação, painel do
  tamanho do conteúdo centrado entre a busca e a Dock com grade
  adaptativa (4/6/8 colunas), anel de seleção do teclado com
  brilho desfocado e faixa de arrastar/soltar em pílula de
  gradiente com largura medida. Categoria Produtividade e busca
  sem resultado conferidas. Sem emoji/inicial, Biblioteca tela
  cheia, só local (nada pro GitHub/Drive). Próxima rotação: Notas.

- **Arquivos: painel principal inteiro suave, igual ao Finder
  do MacBook** (foto 09:23, 2026-12-19, rodízio completo de 20
  em 20 min, Arquivos depois da Fototeca das 09:04): título,
  caminho, rodapé, cabeçalho de colunas e linhas da lista eram
  Labels/canvas 1x do Tk — texto serrilhado, colunas por largura
  em caracteres desalinhando dos valores, seleção azul chapada
  e ícone com fundo sólido marcando costura sobre a seleção.
  Agora o painel inteiro é imagem 4x reduzida com cache:
  título/caminho/rodapé/Favoritos antisserrilhados, cabeçalho e
  linhas na mesma geometria de colunas (Nome | Data de
  Modificação | Tamanho à direita | Tipo), chevron de ordenação
  desenhado, hover no cabeçalho e nas linhas, seleção azul
  arredondada em gradiente com fio de luz, ícone transparente
  sem costura, reticências no meio medidas na fonte e fio do
  cabeçalho com fade nas pontas. Estado vazio ganhou glifo
  desenhado (lupa na busca, pasta na pasta vazia) e a vista em
  ícones ganhou nome antisserrilhado e pílula azul de seleção
  em gradiente. Lista, vista em ícones e busca sem resultado
  conferidas. Sem emoji/inicial, só local (nada pro
  GitHub/Drive). Próxima rotação: Biblioteca de Aplicativos.

- **Fototeca: cabeçalho, busca, rodapé e estado vazio suaves,
  igual ao Fotos do MacBook** (foto 09:04, 2026-12-19, rodízio
  completo de 20 em 20 min, Fototeca depois dos Ajustes das
  08:45): título, contagem, mês, cabeçalhos da lateral
  (FOTOTECA/ÁLBUNS), rodapés e nome da foto selecionada eram
  Labels do Tk serrilhados; agora são desenhados em imagem 4x
  reduzida (semibold no título/mês, reticências medidas no
  nome), os sinais −/+ do zoom são desenhados com pontas
  redondas, e o estado vazio (sem favoritos/busca sem
  resultado) ganhou glifo de foto desenhado com título e
  explicação suaves, sem o nome da foto anterior sobrando no
  rodapé. A pílula de busca compartilhada (liquid.campo_busca,
  usada também em Notas/Arquivos) virou imagem 4x: gradiente
  raso sem costura do campo, fio de luz no topo, lupa
  antisserrilhada e, com foco, fundo branco com anel azul
  suave igual ao macOS.

- **Ajustes: painel principal inteiro suave, igual ao MacBook**
  (foto 08:45, 2026-12-19, rodízio completo de 20 em 20 min,
  Ajustes depois da Calculadora das 08:30): a lateral já estava
  suave, mas o painel da direita ainda era Label/Frame do Tk —
  título, cabeçalhos de seção, linhas e textos serrilhados,
  divisória dura de ponta a ponta e controles (cartão, switch,
  segmentado e botão) em canvas 1x com sombra cinza deslocada.
  Agora o painel inteiro é desenhado em imagem 4x reduzida com
  cache: título e seções em semibold antisserrilhado, linhas de
  informação/navegação com reticências medidas na fonte e hover
  delicado nas clicáveis, divisória que some nas pontas, texto
  descritivo na largura toda do cartão (antes quebrava em 590px
  e sobrava vazio), rótulos de toggle/popup suaves, barra de
  armazenamento e legenda em gradiente com bolinhas
  antisserrilhadas, e cartão/switch/segmentado/botão em
  gradiente com sombra desfocada, fio de luz no topo e largura
  do botão medida na fonte. Botão e slider alinhados com o
  rótulo das linhas. Páginas Geral, Aparência, Acessibilidade
  e Central de Controle conferidas. Sem emoji/inicial, só
  configurações que funcionam no UTM SE. Dock vidro 25% maior
  e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Calculadora: visor e Histórico suaves, igual ao MacBook**
  (foto 08:30, 2026-12-19, rodízio completo de 20 em 20 min,
  Calculadora abrindo a nova volta depois da Ilha das 08:03):
  o visor e todo o painel do Histórico eram Labels do Tk —
  texto serrilhado, painel chapado sem divisor e seleção azul
  quadrada. Agora os dois são desenhados em imagem 4x reduzida
  com cache: número em fonte leve antisserrilhado que encolhe
  medido na fonte pra caber sem cortar nem pular de tamanho,
  expressão suave com reticências medidas, Histórico em
  gradiente delicado com divisor à esquerda, separadores que
  somem nas pontas, cartão arredondado em gradiente azul na
  conta escolhida pelo teclado (hover cinza bem mais leve),
  Limpar que acende no hover e apaga sem contas, rolagem com
  a rodinha quando enche, estado vazio com relógio desenhado
  e dica do rodapé com setinhas desenhadas. O menos das
  expressões não vira mais caixinha (a Noto não tem o glifo)
  e a costura do arco nas pílulas (Histórico ativo e zero)
  saiu. Conta real 1.250 + 375 = 1.625 na foto, seleção e
  estado vazio conferidos à parte. Sem emoji/inicial. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Ilha Dinâmica: primeiro plano inteiro suave, igual à Live
  Activity da Apple** (foto 08:03, 2026-12-19, rodízio completo
  de 20 em 20 min, Ilha depois do Spotlight das 07:47, fechando
  a volta): a Ilha era o último pedaço em canvas 1x — texto com
  franja colorida e serrilha, capa com contorno duro, nota
  borrada e equalizador áspero. Agora ela inteira é desenhada
  em imagem 4x reduzida com cache por estado: fundo preto com
  fio delicado só expandida, capa em degradê suave recortado no
  canto arredondado com fio de luz no topo, todos os ícones
  desenhados antisserrilhados (nota, sino, cronômetro, AirDrop,
  raio, estrela do Muse, lua e os modos de Foco), texto semibold
  limpo com reticências medidas na fonte, equalizador em
  barrinhas redondas, pontinhos do Muse, anel do timer, barra
  de progresso em cápsula com %/check e percentual da bateria.
  Fechada segue pílula preta menor, sem câmera e sem relógio
  (só o ícone do Foco quando ativo); tamanhos e recorte da
  janela não mudaram. Estados conferidos à parte (notificação,
  timer, AirDrop 45%, bateria 82%, Muse, Foco Trabalho e
  fechada). Sem emoji/inicial. Dock vidro 25% maior e mais
  quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Spotlight: primeiro plano inteiro suave, igual ao MacBook**
  (foto 07:47, 2026-12-19, rodízio completo de 20 em 20 min,
  Spotlight depois do Terminal das 07:26): o vidro líquido já
  estava certo (distorção forte no aro, reflexo médio, sem
  costura) e não mudou; o que destoava era o primeiro plano em
  canvas 1x — texto e glifos serrilhados, seleção azul chapada
  de canto duro, divisor duro e tile sem sombra. Agora pílula,
  grade de apps, linhas de resultado, Atalhos de Apps, plano e
  resposta do Muse são desenhados em imagem 2x reduzida com
  cache por estado, compostos sobre o vidro: texto
  antisserrilhado com pesos certos e sombra delicada de
  leitura, lupa/microfone/limpar/lupa-estrela/seta de retorno
  desenhados com pontas redondas, seleção em gradiente azul
  com fio de luz no topo, sombra desfocada e contorno suave
  (hover bem mais leve que a seleção), divisores que somem nas
  pontas, ícone de arquivo com folha em gradiente e dobra
  suave, sombra delicada sob os tiles e cursor arredondado.
  A primeira versão travava a digitação (sombra em camada da
  tela inteira a cada tecla); otimizado pra camada local e
  redução só na altura do cartão — busca "125 + 375" digitada
  inteira na foto, = 500 selecionado. Estado vazio conferido
  à parte (grade + Atalhos de Apps). Sem emoji/inicial. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Terminal: reformulado igual ao Terminal do MacBook**
  (foto 07:26, 2026-12-19, rodízio completo de 20 em 20 min,
  Terminal depois do Relógio das 07:02): a janela era chapada,
  com semáforo pequeno, texto apertado e saída toda branca;
  agora a barra de título tem fio de luz, título bem no centro
  com o tamanho real da grade (colunas × linhas, atualizado ao
  redimensionar), faixa de aba com pílula em gradiente desenhada
  em imagem 4x (glifo >_ desenhado, × fecha, botão + abre um
  Terminal novo de verdade na pasta atual e a pasta aparece à
  direita), prompt em dois tons (MacBook:~ em negrito branco,
  usuário verde), fonte maior com respiro, cursor branco visível
  e barra de rolagem fina arredondada que só aparece quando há
  texto fora da tela. A saída colorida de verdade chegou: ls e
  grep rodam com cor e os códigos ANSI são desenhados (pastas
  em ciano negrito, imagens em rosa, .stl/.3mf/.pdf em amarelo),
  nunca crus na tela. O "Last login" não nasce mais rolado pra
  fora da janela. Sem emoji/inicial. Dock vidro 25% maior e mais
  quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Relógio: aba Mundial com mostradores analógicos**
  (foto 07:02, 2026-12-19, rodízio completo, Relógio depois do
  Calendário das 06:43): mostradores desenhados de São Paulo,
  Nova York, Londres, Paris e Tóquio, face clara de dia e escura
  à noite, ponteiro de segundos laranja, hora e diferença
  embaixo, janela 920×748. Só local, nada GitHub/Drive.

- **Calendário: app inteiro suave, igual ao MacBook**
  (foto 06:43, 2026-12-19, rodízio completo de 20 em 20 min,
  Calendário depois dos Atalhos das 06:22): as colunas da grade
  eram desiguais (QUA/QUI apertadas), o círculo de hoje era oval
  serrilhado do canvas, as pílulas de evento eram retângulos
  quadrados com texto encostando na borda e o campo "Novo
  evento" era um retângulo cinza quadrado; agora tudo é imagem
  4x reduzida com cache — colunas/linhas uniformes com fio
  claro, título do mês em semibold antisserrilhado (mês
  vermelho), dias da semana alinhados aos números, hoje em
  círculo vermelho em gradiente com sombra desfocada,
  selecionado/hover em círculo cinza delicado, pílulas de
  evento arredondadas em gradiente azul com pontinho desenhado
  e reticências medidas na fonte, "+N mais" suave, botões
  Hoje/‹/› em pílula/círculo com sombra e chevron desenhado,
  campo em pílula arredondada com anel vermelho no foco e
  fundo casando sem costura, botão Adicionar em gradiente
  vermelho. Janela um pouco mais alta (660) pra grade uniforme
  caber com o rodapé. Sem emoji/inicial. Dock vidro 25% maior
  e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Atalhos: tela inteira suave, igual ao iPhone/MacBook**
  (foto 06:22, 2026-12-19, rodízio completo de 20 em 20 min,
  Atalhos depois dos Lembretes das 06:02): os cartões coloridos
  eram canvas 1x chapado com glifo/texto serrilhado, a busca era
  uma pílula chapada com lupa serrilhada, o botão + e as abas
  eram formas duras do canvas e a barra de rolagem era grossa e
  escura; agora tudo é imagem 4x reduzida com cache — cartão em
  gradiente delicado na cor viva com sombra desfocada, fio de
  luz no topo, glifo desenhado antisserrilhado (todos os ícones,
  coração de curva suave, lua recortada), play branco com sombra,
  reticências, nome/rodapé suaves com reticências medidas na
  fonte, anel azul suave no selecionado e leve clareada no
  hover; busca em gradiente com lupa fina de pontas redondas e
  fundo do campo casando sem costura; botão + em gradiente com
  sombra; abas com glifo/rótulo antisserrilhados; barra de
  rolagem fina e clara estilo macOS. Sem emoji/inicial. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Lembretes: app inteiro suave, igual ao MacBook**
  (foto 06:02, 2026-12-19, rodízio completo de 20 em 20 min,
  Lembretes depois das Notas das 05:41): a lateral não tinha
  ícone nenhum, as linhas eram canvas 1x com círculo fino e
  texto serrilhado e o campo "Novo lembrete" era um retângulo
  cinza quadrado; agora tudo é imagem 4x reduzida com cache —
  lateral com tile colorido em gradiente e glifo desenhado à
  mão (calendário, lista, sacola, maleta), seleção em gradiente
  com fio de luz e hover leve; linhas com cartão de seleção em
  gradiente, círculo antisserrilhado (concluído cheio em
  gradiente com visto desenhado), texto/data suaves, riscado
  desenhado, "Apagar" que acende em vermelho no hover e
  reticências medidas na fonte; campo de novo lembrete em
  pílula arredondada com gradiente e fio de luz. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Notas: lateral e lista suaves, igual ao MacBook**
  (foto 05:41, 2026-12-19, rodízio completo de 20 em 20 min,
  Notas depois da Biblioteca das 05:25): as linhas de pasta da
  lateral e as linhas da lista eram canvas 1x — seleção chapada,
  pasta facetada e título/preview serrilhados; agora as duas são
  imagem 4x reduzida com cache — seleção em gradiente delicado
  com fio de luz no topo (cinza na lateral, quente na lista),
  hover mais leve, pasta em contorno âmbar antisserrilhado com
  recheio clarinho em gradiente, nome/título semibold só no
  selecionado, contador/data/preview suaves e reticências medidas
  na fonte de verdade. Sem emoji/inicial. Dock vidro 25% maior e
  mais quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Biblioteca: ícones desenhados suaves, com gradiente**
  (foto 05:25, 2026-12-19, rodízio completo de 20 em 20 min,
  Biblioteca depois dos Arquivos das 05:02): os ícones
  desenhados (app Muft e atalhos do Gustavo) eram um
  retângulo chapado de 1x com canto facetado e glifo do
  canvas/texto serrilhado, destoando dos ícones reais no
  mesmo cartão; agora base e glifo são uma imagem 4x
  reduzida com cache — gradiente delicado na cor do
  app/atalho, fio de luz no topo, borda fina, sombra
  desfocada e glifo antisserrilhado de pontas redondas
  (todos os glifos de atalho, o </> do Muft desenhado à mão
  e o ícone que segue o mouse ao arrastar pra Tela de
  Início). Sem emoji/inicial, Biblioteca em tela cheia.
  Dock vidro 25% maior e mais quadrada mantida. Só local,
  nada enviado pro GitHub/Drive.

- **Arquivos: lateral inteira suave, igual ao Finder**
  (foto 05:02, 2026-12-19, rodízio completo de 20 em 20 min,
  Arquivos depois da Fototeca das 04:41): cada linha da lateral
  era desenhada no canvas — seleção chapada, texto grande e
  serrilhado e cabeçalho em caixa alta; agora a linha inteira é
  imagem 4x reduzida (com cache), com seleção em gradiente
  delicado e fio de luz no topo, hover mais leve que a seleção,
  glifo menor e texto no tamanho do Finder do MacBook (semibold
  só no selecionado), cabeçalho "Favoritos" e a pastinha da
  barra de caminho também em imagem suave com gradiente. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Fototeca: grade de miniaturas suave, com hover**
  (foto 04:41, 2026-12-19, rodízio completo de 20 em 20 min,
  Fototeca depois dos Ajustes das 04:22): as miniaturas eram
  reduzidas sem suavização (estrelas serrilhadas), com cantos
  recortados em 1x facetados, contorno duro do canvas e anel
  azul de seleção com cantos em faceta; agora a grade inteira é
  imagem 4x reduzida com cache — redução LANCZOS, cantos suaves,
  fio interno delicado, anel branco/azul antisserrilhado e anel
  cinza leve ao passar o mouse — e a tipografia do cabeçalho
  (título, contagem, mês e rodapé) subiu pro tamanho do Fotos do
  MacBook. Sem emoji/inicial. Dock vidro 25% maior e mais
  quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Ajustes: lateral inteira suave, com hover**
  (foto 04:22, 2026-12-19, rodízio completo de 20 em 20 min,
  Ajustes depois da Calculadora das 04:07): cada linha da
  lateral (conta e seções) era desenhada no canvas — seleção
  chapada, texto serrilhado e nenhum retorno ao passar o
  mouse; agora a linha inteira é imagem 4x reduzida (com
  cache), com seleção em gradiente delicado e fio de luz no
  topo, hover mais leve que a seleção, ícone/avatar e texto
  antisserrilhados, igual aos Ajustes do MacBook. Sem
  emoji/inicial, só configurações que funcionam de verdade.
  Dock vidro 25% maior e mais quadrada mantida. Só local,
  nada enviado pro GitHub/Drive.

- **Calculadora reformulada igual à do MacBook**
  (foto 04:07, 2026-12-19, primeira do rodízio completo de
  20 em 20 min, Calculadora antes dos Ajustes): todos os botões
  (básicos, zero em pílula e coluna científica) e as pílulas do
  topo (Histórico e √x) eram do canvas — chapados, com anel duro
  de 1px, arco de reflexo com costura, glifos serrilhados e
  contorno/sombra claros sobre o fundo escuro; agora são
  desenhados em imagem 4x e reduzidos (com cache), com gradiente
  delicado, sombra desfocada, fio de luz no topo, glifos
  antisserrilhados, hover que clareia, operador ativo
  branco/laranja e pílula ativa invertida. Menos e raiz são
  desenhados à mão (a Noto Sans não tem esses glifos e eles
  viravam caixinha). Visor em peso leve maior, expressão
  alinhada à borda direita da grade. Sem emoji/inicial. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Arquivos: botões de navegação suaves, sem contorno duro**
  (foto 03:49, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Arquivos depois da Fototeca das 03:33): voltar,
  avançar, subir e nova pasta eram círculos do canvas com
  contorno duro de 1px, sombra cinza deslocada e glifo de fonte
  fino serrilhado, destoando do controle de vista e do botão de
  outra janela; agora são desenhados em imagem 4x e reduzidos
  (com cache), mesma geometria/gradiente/sombra desfocada deles,
  chevrons/seta/+ desenhados com pontas redondas e estado sem
  destino em cinza clarinho. Sem emoji/inicial. Dock vidro 25%
  maior e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Fototeca: lateral suave, sem serrilha**
  (foto 03:33, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Fototeca depois dos Ajustes das 03:18): as linhas
  da lateral (Biblioteca, Recentes, Favoritos e Papéis de
  parede) eram desenhadas no canvas, com glifos serrilhados,
  seleção chapada e texto áspero; agora são desenhadas em
  imagem 4x e reduzidas, com glifos antisserrilhados no rosa do
  app, seleção em gradiente delicado com fio de luz no topo e
  texto/contador suaves, igual ao Fotos do MacBook. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Ajustes: busca da lateral suave, sem contorno duro**
  (foto 03:18, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Ajustes depois da Biblioteca das 03:05): o campo
  de busca era pílula do canvas com contorno duro de 1px, cantos
  facetados e lupa grossa serrilhada (e no modo escuro o fundo
  do campo continuava claro); agora é desenhado em imagem 4x e
  reduzido (com cache por largura/tema), com cantos
  antisserrilhados, fio de luz no topo, sombra suave embaixo,
  lupa fina desenhada com pontas redondas e fundo do campo
  casando com o centro da pílula nos dois temas, sem costura.
  Sem emoji/inicial. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Biblioteca: cartões de categoria em vidro com gradiente**
  (foto 03:05, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 02:47): os
  cartões eram véu branco chapado desenhado em 1x, com contorno
  duro de 1px igual em volta toda; agora são desenhados em
  imagem 2x e reduzidos (com cache pra redesenhar sem pesar no
  UTM SE), com véu em gradiente mais presente no topo e mais
  leve embaixo, borda clara que some embaixo e fio de luz suave
  no topo, igual à pasta da App Library. Sem emoji/inicial,
  Biblioteca tela cheia, Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Arquivos: vista e outra janela suaves, sem serrilha**
  (foto 02:47, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Arquivos depois da Fototeca das 02:32): o controle
  de vista ícones/lista e o botão de outra janela eram desenhados
  no canvas, com trilho chapado de contorno duro de 1px, pílula
  branca com sombra cinza deslocada, glifos serrilhados e círculo
  chapado; agora são desenhados em imagem 4x e reduzidos, com
  gradiente delicado, sombra desfocada, fio de luz e glifos
  antisserrilhados, igual ao Finder do MacBook. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Fototeca: controle segmentado suave, sem contorno duro**
  (foto 02:32, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Fototeca depois dos Ajustes das 02:18): o
  segmentado Anos/Meses/Dias/Todas as Fotos era desenhado no
  canvas, com pílula branca de contorno duro de 1px, sombra
  cinza deslocada embaixo, trilho chapado e texto serrilhado;
  agora é desenhado em imagem 4x e reduzido, com trilho em
  gradiente delicado, pílula branca com sombra desfocada e
  fio de luz, separadores finos e texto antisserrilhado,
  igual ao Fotos do MacBook. Sem emoji/inicial. Dock vidro
  25% maior e mais quadrada mantida. Só local, nada enviado
  pro GitHub/Drive.

- **Ajustes: botão popup e chevron suaves, sem serrilha**
  (foto 02:18, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Ajustes depois da Biblioteca das 02:05): o botão
  popup (Teclado) era desenhado no canvas com contorno duro de
  1px, preenchimento chapado e setinhas serrilhadas, e o chevron
  das linhas de navegação era linha do canvas; agora os dois são
  desenhados em imagem 4x e reduzidos, com gradiente delicado,
  fio de luz no topo, sombra desfocada e texto/setas
  antisserrilhados, igual aos Ajustes do MacBook. Sem
  emoji/inicial, só configurações que funcionam no UTM SE.
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Biblioteca: pílulas Buscar e Fechar em vidro suave**
  (foto 02:05, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 01:48): as
  pílulas do topo eram chapadas, com contorno duro e lupa
  serrilhada do canvas; agora são desenhadas em imagem 4x e
  reduzidas, com gradiente escuro delicado, sombra desfocada,
  fio de luz no topo e lupa, "Buscar", "Fechar" e botão limpar
  antisserrilhados, igual à App Library. Sem emoji/inicial,
  Biblioteca tela cheia, Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Arquivos: ícones da lateral suaves, sem serrilha**
  (foto 01:48, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Arquivos depois da Fototeca das 01:32): os glifos
  azuis da lateral (Início, Área de Trabalho, Documentos,
  Downloads, Imagens, Música, Vídeos, Jogos e Lixeira) eram
  linhas do canvas sem suavização, com serrilha e junções
  duras; agora cada um é desenhado em imagem 4x e reduzido,
  com traço antisserrilhado e pontas redondas, igual aos
  símbolos do Finder do Mac. Sem emoji/inicial. Dock vidro
  25% maior e mais quadrada mantida. Só local, nada enviado
  pro GitHub/Drive.

- **Fototeca: controle de zoom do rodapé fino e suave**
  (foto 01:32, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Fototeca depois dos Ajustes das 01:18): o slider
  era desenhado no canvas sem suavização — trilho grosso, um
  quadrado azul à esquerda da bolinha e sombra achatada na
  borda; agora é desenhado em imagem 4x e reduzido, com trilho
  fino de pontas redondas, preenchimento azul em gradiente
  suave e bolinha com sombra desfocada, igual ao Fotos do Mac.
  Sem emoji/inicial. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Ajustes: ícones da lateral suaves, com gradiente e sombra**
  (foto 01:18, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Ajustes depois da Biblioteca das 01:03): os tiles
  das seções eram formas do canvas sem suavização — glifo
  serrilhado e cor chapada; agora cada ícone é desenhado em
  imagem 4x e reduzido, com gradiente vertical delicado, fio de
  luz no topo, sombra desfocada e glifo branco antisserrilhado,
  igual aos Ajustes do MacBook. O avatar da conta e a setinha
  ganharam o mesmo tratamento. Sem emoji/inicial, só ajustes que
  funcionam no UTM SE. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Biblioteca: nome das categorias com sombra suave**
  (foto 01:03, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 00:49): o nome
  embaixo de cada cartão tinha sombra pontilhada e dura
  (stipple do canvas deslocado); agora o rótulo é desenhado em
  imagem 4x e reduzido, com sombra desfocada de verdade atrás
  do branco, igual à App Library. Sem emoji/inicial, Biblioteca
  tela cheia, Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Arquivos: ícones da lista com gradiente e sombra**
  (foto 00:49, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Arquivos depois da Fototeca das 00:33): as pastas
  da lista eram chapadas, com faixa dura no topo, e a folha dos
  arquivos era estreita com o cubinho 3D apertado; agora os
  ícones são desenhados em imagem 4x e reduzidos — pasta azul
  com gradiente, aba clara recuada e sombra delicada, folha
  branca maior com dobra e marca do tipo, igual à lista do
  Finder. Sem emoji/inicial. Dock vidro 25% maior e mais
  quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Fototeca: coração da barra e selinho das miniaturas suaves**
  (foto 00:33, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Fototeca depois dos Ajustes das 00:21): o coração
  da cápsula de ações ainda era o desenho antigo de arcos + V,
  com topo achatado sem lobos, e o selinho de favorita tinha
  sombra pontilhada; agora os dois são desenhados em imagem 4x
  e reduzidos — coração de curva suave igual ao da lateral,
  círculo do info redondo e selinho branco com sombra desfocada.
  Sem emoji/inicial. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Ajustes: barra de armazenamento com pontas suaves e legenda
  legível** (foto 00:21, 2026-12-19, rodízio Ajustes/Fototeca/
  Arquivos/Biblioteca, Ajustes depois da Biblioteca das 00:02):
  a pílula era desenhada com ovais do canvas, sem suavização —
  a ponta azul virava uma setinha recortada e a ponta direita
  da trilha quebrava facetada; agora é desenhada em imagem 4x
  e reduzida, com pontas redondas de verdade e respiro entre
  o segmento usado e o livre, igual aos Ajustes do MacBook.
  A bolinha do "Livre" na legenda, que sumia sobre o cartão
  branco, ganhou tom presente. Sem emoji/inicial, só ajustes
  que funcionam no UTM SE. Dock vidro 25% maior e mais
  quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Biblioteca: sombra também nos ícones desenhados** (foto
  00:02, 2026-12-19, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 23:48): os
  ícones dos atalhos, do app Muft e as reservas eram quadrados
  chapados sobre o vidro, destoando dos ícones reais que já
  tinham sombra; agora a base desenhada tem a mesma sombra
  delicada seguindo o canto arredondado, com o glifo por cima.
  Sem emoji/inicial, Biblioteca tela cheia, Dock vidro 25%
  maior e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

## Não publicado (local) — 2026-12-18

- **Arquivos: colunas de informação no corpo do Finder, zebra
  delicada e seleção limpa** (foto 23:48, 2026-12-18, rodízio
  Ajustes/Fototeca/Arquivos/Biblioteca, Arquivos depois da
  Fototeca das 23:34): data/tamanho/tipo eram 11pt apagados,
  cara de legenda; agora 12pt em cinza presente, com o
  cabeçalho no mesmo corpo pra alinhar com os valores. A
  zebra ficou bem mais delicada (as faixas vazias pesavam
  como linhas em branco), a seleção azul perdeu a sombra
  pontilhada que desenhava linha escura embaixo e a pílula
  da lateral clareou. Sem emoji/inicial. Dock vidro 25%
  maior e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Fototeca: coração de Favoritos de verdade e fio nas
  miniaturas** (foto 23:34, 2026-12-18, rodízio
  Ajustes/Fototeca/Arquivos/Biblioteca, Fototeca depois dos
  Ajustes das 23:18): o glifo de Favoritos era dois arcos +
  retas e virava um V com orelhas; agora é um coração de
  curva suave fechada, igual ao Fotos do Mac. A montanha do
  glifo Biblioteca recuou pra dentro da moldura (antes
  encostava nas laterais e no fundo) e as miniaturas
  ganharam fio delicado seguindo o canto arredondado. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Ajustes: divisória dos cartões alinhada ao conteúdo e
  sombra delicada** (foto 23:18, 2026-12-18, rodízio
  Ajustes/Fototeca/Arquivos/Biblioteca, Ajustes depois da
  Biblioteca das 23:03): a divisória entre linhas ia até a
  borda direita do cartão, passando do fim do valor; agora é
  recuada dos dois lados, alinhada com o rótulo e com o valor,
  igual aos Ajustes do MacBook. A sombra dos cartões, que
  virava linha dura embaixo, ficou bem delicada. Sem
  emoji/inicial, só ajustes que funcionam no UTM SE. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Biblioteca: sombra dos ícones e brilho no topo dos cartões**
  (foto 23:03, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 22:47): os
  ícones flutuavam chapados sobre o vidro; agora têm sombra
  delicada seguindo o formato de cada um, igual à App Library,
  e os cartões ganharam brilho na borda superior (luz de cima)
  em vez de borda uniforme em volta toda. Sem emoji/inicial,
  Biblioteca tela cheia, Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Arquivos: chevron de ordenação discreto e barra de caminho
  igual ao Finder** (foto 22:47, 2026-12-18, rodízio
  Ajustes/Fototeca/Arquivos/Biblioteca, Arquivos depois da
  Fototeca das 22:32): o indicador da coluna ordenada era um
  triângulo grande e preto; agora é um chevronzinho delicado ao
  lado de "Nome", igual ao Finder do Mac. A pastinha da barra de
  caminho ganhou os cantos arredondados e o brilho da pasta da
  lista (antes polígono chapado e quadrado) e o nome da pasta
  atual ficou em semibold escuro. Sem emoji/inicial. Dock vidro
  25% maior e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Fototeca: segmentado Anos/Meses/Dias/Todas igual ao Fotos
  do Mac** (foto 22:32, 2026-12-18, rodízio
  Ajustes/Fototeca/Arquivos/Biblioteca, Fototeca depois dos
  Ajustes das 22:19): o controle segmentado era baixo (30px),
  sem separadores entre os segmentos e com o rótulo selecionado
  no mesmo peso dos outros; agora tem 32px, respiro óptico igual
  em cada rótulo, separadores finos entre os não selecionados e
  "Todas as Fotos" selecionado em semibold. A cápsula
  coração/informações acompanhou a altura (32px), ganhou
  divisória fina entre os dois botões e os glifos recentraram.
  Sem emoji/inicial. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Ajustes: lateral com selecionado em semibold e fade do
  rodapé dissolvendo até a borda** (foto 22:19, 2026-12-18,
  rodízio Ajustes/Fototeca/Arquivos/Biblioteca, Ajustes depois
  da Biblioteca das 22:03): o item selecionado da lateral
  (Geral) tinha o mesmo peso dos outros; agora fica em
  semibold igual aos Ajustes do MacBook, e a pílula de seleção
  alinhou com a busca/conta (14px da borda). O fade do rodapé
  parava antes de ficar opaco, então o item cortado continuava
  legível e era cortado de repente no canto arredondado; agora
  o gradiente estica até a borda e dissolve de verdade, e é
  reaplicado após cada redesenho da linha (antes o redesenho
  apagava o fade conforme o tempo dos eventos). Sem
  emoji/inicial, só ajustes que funcionam no UTM SE. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Biblioteca: busca centrada igual à App Library** (foto
  22:03, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 21:49): a
  lupa e o "Buscar" ficavam encostados na esquerda da pílula
  com o resto vazio; agora vazia e sem foco o conjunto fica
  centrado na pílula igual à App Library, e ao focar ou
  digitar vai pra esquerda como no campo da Apple. Clicar em
  qualquer ponto da pílula foca a busca (antes só o campo
  estreito recebia o clique), o texto de exemplo ficou em
  branco secundário e a sombra do nome da categoria ficou
  translúcida e delicada, sem engrossar a letra. Sem
  emoji/inicial, Biblioteca tela cheia. Dock vidro 25% maior
  e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Arquivos: lateral e coluna ordenada em semibold igual ao
  Finder** (foto 21:49, 2026-12-18, rodízio Ajustes/Fototeca/
  Arquivos/Biblioteca, Arquivos depois da Fototeca das 21:33):
  o item selecionado da lateral (Início) era regular igual aos
  outros; agora fica em semibold igual ao Finder do Mac. A
  coluna ordenada (Nome) também ficou em semibold e mais
  escura, com Data/Tamanho/Tipo mais claros, e a pílula azul
  da linha selecionada ganhou sombra delicada embaixo. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Fototeca: bolinha do zoom inteira e busca centrada**
  (foto 21:33, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Fototeca depois dos Ajustes das 21:18): o slider
  de zoom das miniaturas tinha 24px de altura pra uma bolinha
  de 26px, então ela era cortada em cima e embaixo; agora tem
  32px e a bolinha com sombra cabe inteira, igual ao Fotos do
  Mac. A busca era desenhada com 38px numa caixa de 32px
  (lupa e texto fora do centro); agora é desenhada nos 32px
  reais. Item selecionado da lateral em semibold e selo de
  favorito com sombra delicada sobre a foto. Sem emoji/inicial.
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Ajustes: barra de armazenamento em pílula segmentada igual
  ao Mac** (foto 21:18, 2026-12-18, rodízio Ajustes/Fototeca/
  Arquivos/Biblioteca, Ajustes depois da Biblioteca das 21:04):
  a barra tinha cantos pouco arredondados e o segmento azul
  encostava no cinza sem respiro; agora é pílula de verdade,
  com respiro de 2px entre usado e livre igual aos segmentos
  do Mac, bolinhas da legenda redondas e centradas no texto e
  o item "Livre" logo depois do "Usado", medido pelo texto
  real (antes posição fixa com gap grande). Sem emoji/inicial,
  só ajustes que funcionam no UTM SE. Dock vidro 25% maior e
  mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Biblioteca: tamanho óptico dos ícones igual à App Library**
  (foto 21:04, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 20:48): a escala
  era pelo maior lado do ícone, então o redondo (Spotify, Canva,
  Telefone) enchia o lugar inteiro e o largo e baixo (YouTube,
  Games, Gmail) ficava fino e pequeno na mesma grade. Agora a
  escala é pela área do ícone aparado, com teto de largura e
  altura pra não invadir o vizinho, e o nome da categoria ficou
  em semibold igual ao da App Library. Sem emoji/inicial,
  Biblioteca tela cheia. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Arquivos: cabeçalho das colunas alinhado igual ao Finder**
  (foto 20:48, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Arquivos depois da Fototeca das 20:32): Nome, Data
  de Modificação, Tamanho e Tipo ficavam 14px à esquerda dos
  valores; agora cada rótulo fica exatamente sobre a coluna dele
  e o fio do cabeçalho vai de ponta a ponta. Sem emoji/inicial.
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Fototeca: mês com maiúscula e anel de seleção com respiro**
  (foto 20:32, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Fototeca depois dos Ajustes das 20:27): o cabeçalho
  da grade era "dezembro de 2026" minúsculo; agora é "Dezembro de
  2026" igual ao Fotos do MacBook. Anel azul da foto selecionada
  ganhou respiro branco entre a foto e o azul, e o segmento
  selecionado (Todas as Fotos) e a cápsula coração/informações
  ganharam sombra delicada embaixo, igual à toolbar do Mac. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida. Só
  local, nada enviado pro GitHub/Drive.

- **Ajustes: fade de rolagem no rodapé da lateral** (foto 20:27,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Ajustes depois da Biblioteca das 20:06): o último item visível
  da lateral dissolve em vez de cortar no meio na borda da janela
  e o fade some ao chegar ao fim da lista. Sem emoji/inicial, só
  ajustes que funcionam no UTM SE. Dock vidro 25% maior e mais
  quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Biblioteca: cartões foscos de pasta igual à App Library**
  (foto 20:06, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 19:53): o véu
  dos cartões de categoria era tão fraco que sobre a aurora
  clara a pasta quase sumia e só os ícones flutuavam; agora o
  vidro é fosco de verdade, com bordinha mais viva, sombra
  delicada embaixo do cartão e sombrinha atrás do nome da
  categoria pra ler sobre o fundo claro. Painel de categoria/
  busca no mesmo fosco. Sem emoji/inicial, Biblioteca tela
  cheia. Dock vidro 25% maior e mais quadrada mantida. Só
  local, nada enviado pro GitHub/Drive.

- **Arquivos: seleção da lista arredondada igual ao Finder**
  (foto 19:53, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Arquivos depois da Fototeca das 19:34): a linha
  selecionada era um retângulo azul quadrado colado nas bordas;
  agora é arredondada e recuada 8px de cada lado, igual à lista
  do Finder do MacBook, com a zebra aparecendo nos cantos. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Fototeca: toolbar agrupada e clique igual ao Fotos do Mac**
  (foto 19:34, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Fototeca depois dos Ajustes das 19:18): coração e
  informações deixaram de flutuar soltos e ficam agrupados numa
  cápsula cinza arredondada igual à toolbar do MacBook; clique
  simples na miniatura agora só seleciona (antes já ampliava, sem
  deixar selecionar/favoritar outra foto) e o duplo clique amplia,
  igual ao Mac; nome da foto no rodapé com maiúscula inicial em
  vez do slug minúsculo do arquivo. Sem emoji/inicial. Dock vidro
  25% maior e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Ajustes: painel Geral igual ao Mac, sem placeholder** (foto
  19:18, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Ajustes depois da Biblioteca das 19:02): a linha "Atualização
  de Software" mostrava o texto de placeholder "Seção
  Atualizações"; agora é linha de navegação de verdade, clicável,
  com a versão atual e chevron desenhado igual aos Ajustes do
  MacBook. Armazenamento sem duplicar: uma linha "Disco" com o
  livre de total, barra um pouco mais alta e legenda Usado/Livre
  (antes Usado/Livre apareciam nas linhas e na legenda). Sem
  emoji/inicial, só ajustes que funcionam no UTM SE. Dock vidro
  25% maior e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Biblioteca: grade 2x2 fixa igual à App Library** (foto 19:02,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Biblioteca depois dos Arquivos das 18:50): categoria com 3 apps
  tinha o terceiro ícone centrado embaixo, flutuando entre as
  colunas com vazio dos dois lados (Entretenimento e Meus
  Atalhos); agora ele fica na casinha de baixo à esquerda,
  alinhado com o primeiro, e os mini ícones ocupam as casinhas
  do quadrante em ordem, sem centrar. Sem emoji/inicial. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Arquivos: lista na densidade do Finder do Mac** (foto 18:50,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Arquivos depois da Fototeca das 18:34): linhas da lista de
  36 pra 30px igual à lista do Finder do MacBook, com a zebra
  vazia acompanhando a mesma altura até a barra de caminho —
  antes a lista ficava espaçada demais. Sem emoji/inicial.
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Fototeca: grade na densidade do Fotos do Mac** (foto 18:34,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Fototeca depois dos Ajustes das 18:20): miniaturas menores por
  padrão (224 pra 156, seis colunas na janela padrão), respiro de
  6px entre elas, cantos arredondados de verdade (raio 10, anel
  de seleção acompanhando) e selo de coração desenhado no canto
  das fotos favoritas, igual ao Fotos do MacBook; favoritar
  redesenha a grade na hora pro selo aparecer/sumir. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Ajustes: lateral na densidade do Mac, sem corte no rodapé**
  (foto 18:20, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Ajustes depois da Biblioteca das 18:02): linhas
  da lateral de 32 pra 30px igual aos Ajustes do MacBook,
  conta e separadores acompanhando — antes "Memória Virtual"
  cortava no rodapé da janela; agora cabem três seções a mais
  (até Programas do Windows, rótulo encurtado porque o
  "(.exe)" cortava na divisória; a busca continua achando por
  exe) e a janela fecha limpa na última linha visível
  (recapturada 1x pra isso). Sem emoji/inicial, só ajustes que
  funcionam no UTM SE. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Biblioteca: ícones na mesma caixa quadrada da grade** (foto
  18:02, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Biblioteca depois dos Arquivos das 17:49): o maior lado de cada
  ícone encosta no limite do lugar e nada estoura pra fora —
  antes ícone alto (Notas, Calculadora) ficava mais alto que o
  vizinho e ícone largo (Câmera, Games) mais largo, desalinhando
  topo/base da fileira; agora a grade alinha igual à App Library.
  Sem emoji/inicial, Biblioteca tela cheia. Dock vidro 25% maior
  e mais quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Fototeca: Favoritos de verdade na lateral** (foto 17:33,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Fototeca depois dos Ajustes das 17:18): o coração marcava só
  na memória e sumia ao fechar; agora salva em
  favoritos-fotos.json, a lateral ganha Favoritos com coração
  desenhado rosa e contador vivo, o filtro mostra só as
  favoritas, estado vazio explica como favoritar e o contador
  do pé da lateral alinha com o rodapé. Sem emoji/inicial.
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Ajustes: alinhamento dos cartões igual ao Mac** (foto 17:18,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Ajustes depois da Biblioteca das 17:01): cabeçalho de seção
  alinhado com o rótulo das linhas (antes mais fundo que o
  "Nome"), respiro interno do cartão maior igual ao Mac,
  divisória recuada acompanhando o rótulo, seleção da lateral
  sem negrito pesado e último cartão cabendo inteiro
  (recapturada após o respiro cortar o cartão de Atualizações).
  Sem emoji/inicial, só ajustes que funcionam no UTM SE.
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Biblioteca: categoria com 4 apps em 2x2 grande** (foto 17:01,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Biblioteca depois dos Arquivos das 16:48): categoria com
  exatamente 4 apps mostra os 4 ícones grandes em 2x2 igual à
  App Library — antes o quarto ficava mini sozinho no canto
  (Social/AirDrop); com 1 ou 2 apps os ícones grandes ficam
  centrados no cartão, e o quadrante de mini ícones só aparece
  com 5 ou mais. Sem emoji/inicial, Biblioteca tela cheia.
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Arquivos: zebra até o rodapé e barra de caminho embaixo**
  (foto 16:48, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Arquivos depois da Fototeca das 16:33): as faixas
  alternadas da lista descem até o rodapé igual ao Finder (antes
  a metade de baixo ficava branca lisa) e a barra de caminho foi
  pra baixo, acima da barra de status, igual ao Finder do
  MacBook. Sem emoji/inicial. Dock vidro 25% maior e mais
  quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Fototeca: janela na proporção do Fotos do Mac** (foto 16:33,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Fototeca depois dos Ajustes das 16:18): janela maior igual ao
  Fotos aberto no MacBook (1280x840, zoom 1440x920; antes
  980x640 com vazio enorme), lateral 240 com linhas de 32,
  título grande, busca alinhada ao título, miniaturas padrão
  maiores preenchendo a largura de ponta a ponta e grade que
  redesenha quando a largura real chega ou muda (antes sobrava
  vão à direita), rodapé com divisória fina no topo. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Ajustes: janela na proporção do MacBook** (foto 16:18,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Ajustes depois da Biblioteca das 16:01): janela maior igual
  aos Ajustes abertos no MacBook (1240x860), lateral um pouco
  mais larga com linhas na altura do Mac e busca mais alta e
  arredondada, título da página no tamanho grande, nome longo
  da lateral (Privacidade e Segurança) sem cortar na divisória
  e respiros ajustados pra última seção e o último cartão
  caberem inteiros, sem meia linha cortada embaixo. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Biblioteca: cartões maiores e ícones preenchendo** (foto
  16:01, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Biblioteca depois dos Arquivos das 15:46): cartões
  um pouco maiores alinhados com as margens da pílula Fechar,
  ícones grandes maiores com respiro lateral menor igual ao de
  cima, categoria com só 3 apps (Entretenimento, Meus Atalhos)
  com o terceiro ícone centrado embaixo sem quadrante vazio, e
  nome da categoria/Fechar sem negrito pesado. Sem emoji/inicial.
  Dock vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Arquivos: janela na proporção do Finder** (foto 15:46,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Arquivos depois da Fototeca das 15:31): janela maior igual ao
  Finder aberto no MacBook (1280x820, zoom 1440x920), título da
  toolbar no tamanho do Finder (antes pesado), busca mais
  estreita e baixa, zebra da lista mais suave, linhas da lateral
  na altura do Finder e barra de status com divisória fina no
  topo e fundo clarinho. Sem emoji/inicial. Dock vidro 25% maior
  e mais quadrada mantida. Só local, nada enviado pro
  GitHub/Drive.

- **Fototeca: grade igual à do Fotos do Mac** (foto 15:31,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Fototeca depois dos Ajustes das 15:18): miniaturas preenchendo
  a largura de ponta a ponta com vão fininho de 3px (antes vão
  grande e sobra), canto quase reto igual ao Fotos (antes bem
  arredondado), anel azul de seleção por dentro da foto, grade
  alinhada com o cabeçalho, lateral e segmentado sem negrito
  pesado e slider de zoom do rodapé menor e mais delicado. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Ajustes: conteúdo igual ao Mac, teclado em popup** (foto
  15:18, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca, Ajustes depois da Biblioteca das 15:03): cartão
  com canto de grupo do Mac (menos redondo), cabeçalho do grupo
  alinhado com o rótulo das linhas e respiro maior entre
  grupos (nada cortado embaixo), saiu a linha "Sistema"
  duplicada, "RAM" virou "Memória", barra de armazenamento
  alta igual à do Mac com segmento azul e legenda desenhada
  (antes virava um pontinho), teclado em botão popup desenhado
  com setinhas e menu de verdade (antes segmentado gigante de
  ponta a ponta) e "Código de Bloqueio" agora cabe inteiro na
  lateral. Sem emoji/inicial, só ajustes que funcionam no UTM
  SE. Dock vidro 25% maior e mais quadrada mantida. Só local,
  nada enviado pro GitHub/Drive.

- **Biblioteca: grade centrada igual à App Library** (foto 15:03,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Biblioteca depois dos Arquivos das 14:47): fileira incompleta
  centrada na tela (antes encostava na esquerda e sobrava um vão
  do tamanho de um cartão na direita), mini ícones maiores
  preenchendo o quadrante com respiro entre eles (um sozinho,
  como no Social, vai pro centro), ícones grandes um pouco
  maiores, cartão de vidro mais presente e canto mais redondo,
  busca e Fechar em pílula menor e menos pesada, nome da
  categoria sem sombra dura e anel de seleção só quando usar as
  setas do teclado. Sem emoji/inicial. Dock vidro 25% maior e
  mais quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Arquivos: lista e lateral igual ao Finder** (foto 14:47,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Arquivos depois da Fototeca das 14:33): lateral 232 pra 224
  com linhas de 32 pra 30, seleção sem negrito, divisória fina
  pro conteúdo, ícone da lista por tipo desenhado (pasta azul
  arredondada do Finder, faixa vermelha no PDF, montanha na
  imagem, cubinho verde no STL/3MF, ziper no ZIP, play no
  vídeo, nota no áudio), linha mais baixa, data/tamanho/tipo
  mais escuros e legíveis, cabeçalho sem negrito pesado e
  Tamanho alinhado à direita com respiro pro Tipo. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Fototeca: toolbar igual ao Fotos do Mac** (foto 14:33,
  2026-12-18, rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  Fototeca depois dos Ajustes das 14:18): segmentado
  Anos/Meses/Dias/Todas as Fotos desenhado e funcional (muda o
  cabeçalho da grade: ano, mês ou dia), coração de favorito
  desenhado que preenche de rosa na foto selecionada, botão de
  informações desenhado que troca o rodapé por data e tamanho
  reais da foto, lateral 248 pra 232 com linhas de 34 pra 30
  (contador sem encostar em "Papéis de parede"), título 20 pra
  17 e grade justificada na largura, sem vão à direita. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Ajustes: lateral igual ao Mac, conta alta e grupos**
  (foto 14:18, 2026-12-18, rodízio Ajustes/Fototeca/Arquivos/
  Biblioteca de volta aos Ajustes depois da Biblioteca das
  14:04): saiu o título grande "Ajustes" da lateral (o Mac não
  tem), busca baixa de canto arredondado logo abaixo do
  semáforo, conta alta com avatar redondo desenhado, nome,
  subtítulo "Conta do Retrô" e seta, separadores finos entre
  os grupos (conta/rede/sistema/avisos/jogos/atualizações,
  somem ao filtrar na busca), linhas de 36 pra 30, lateral
  272 pra 252 com divisória fina pro conteúdo — Tela de
  Bloqueio, Notificações, Sons e Foco agora cabem inteiros.
  Sem emoji/inicial, só ajustes que funcionam no UTM SE.
  Dock vidro 25% maior e mais quadrada mantida. Só local,
  nada enviado pro GitHub/Drive.

- **Biblioteca: pasta igual à App Library, nome embaixo e busca
  em vidro escuro** (foto 14:04, 2026-12-18, quarto do rodízio
  Ajustes/Fototeca/Arquivos/Biblioteca, depois dos Arquivos das
  13:50): os cartões esticavam até as bordas com o nome dentro e
  a busca era uma pílula cinza opaca. Agora as pastas são quase
  quadradas, centradas entre a busca e a Dock, com o nome da
  categoria embaixo fora do cartão (com sombrinha, clicável),
  busca/Fechar em vidro escuro translúcido sem costura do campo,
  ícone largo/estreito (YouTube, Câmera, controle, Maps) no
  mesmo peso visual dos quadrados, atalho com o glifo desenhado
  dele (livro/play de verdade, não três plays iguais) e anel de
  seleção acompanhando o raio do ícone. Sem emoji/inicial. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Arquivos: toolbar igual ao Finder** (foto 13:50, 2026-12-18,
  terceiro do rodízio Ajustes/Fototeca/Arquivos/Biblioteca,
  depois da Fototeca das 13:33): controle segmentado
  ícones/lista desenhado e funcional na toolbar (segmento ativo
  em pílula branca, acompanha Ctrl+1/Ctrl+2), "Abrir em outra
  janela" virou só ícone desenhado de duas janelinhas, título
  20→17, busca 300→248, caminho duplicado some no nível único
  (só aparece com trilha), cabeçalho Nome cinza e zebra mais
  suave. Sem emoji/inicial. Dock vidro 25% maior e mais
  quadrada mantida. Só local, nada enviado pro GitHub/Drive.

- **Fototeca: grade não corta mais, zoom de miniaturas e mês**
  (foto 13:33, 2026-12-18, segundo do rodízio
  Ajustes/Fototeca/Arquivos/Biblioteca, depois dos Ajustes das
  13:18): a última miniatura ficava cortada na borda da janela
  e embaixo era só branco. Agora as colunas são calculadas pela
  largura (setas ↑/↓ andam a fileira de verdade), tem zoom de
  miniaturas de verdade na barra de baixo (slider de vidro
  −/+, 110–196), cabeçalho de mês acima da grade ("dezembro de
  2026", da foto mais recente), seção ÁLBUNS na lateral
  (Papéis de parede), divisória fina, contagem real no rodapé
  da lateral e nome da foto selecionada embaixo. Sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada mantida.
  Só local, nada enviado pro GitHub/Drive.

- **Ajustes: painel agrupado igual ao Mac** (foto 13:18,
  2026-12-18, rodízio novo de volta aos Ajustes depois da
  Biblioteca das 13:04): título da página de 24 pra 20,
  cabeçalho de seção pequeno acima do cartão (antes título
  grande dentro dele), cartão raio 34 pra 16, divisória fina
  recuada entre as linhas de info/toggle, linhas mais justas
  e barra de armazenamento mais fina — o cartão de Idioma,
  data e teclado, que ficava cortado na base, agora cabe
  inteiro com o segmentado de teclado visível. Sem emoji/
  inicial, só ajustes que funcionam no UTM SE. Dock vidro
  25% maior e mais quadrada mantida. Só local, nada enviado
  pro GitHub/Drive.

- **Biblioteca: grade cabe acima da Dock, sem dica e sem
  costura na busca** (foto 13:04, 2026-12-18, quarto do
  rodízio novo Ajustes/Fototeca/Arquivos/Biblioteca, depois
  dos Arquivos das 12:47): os cartões de baixo e os nomes
  das categorias ficavam escondidos atrás da Dock, tinha
  texto de dica embaixo, a pílula de busca mostrava a
  costura do campo e o Muft era um quadrado roxo vazio.
  Agora a grade para acima da Dock com todos os nomes
  visíveis (Social, Utilitários, Meus Atalhos), sem dica,
  pílula de busca/Fechar mais fina e sem costura, grade de
  ícones centrada acima do nome, anel de seleção mais fino
  e o Muft com o glifo </> desenhado no tile roxo — sem
  emoji/inicial. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Arquivos: lateral igual ao Finder do Mac** (foto 12:47,
  2026-12-18, terceiro do rodízio novo
  Ajustes/Fototeca/Arquivos/Biblioteca, depois da Fototeca
  das 12:33): a lateral era só texto, sem ícone nenhum, com
  um blocão de 15 linhas de atalhos embaixo. Agora tem
  cabeçalho "FAVORITOS", glifo desenhado azul por favorito
  (casa, tela, documento, seta de baixar, foto, nota
  musical, filme, controle, lixeira — sem emoji/inicial),
  seleção em retângulo arredondado cinza, linhas finas e
  nenhum blocão. Dock vidro 25% maior e mais quadrada
  mantida. Só local, nada enviado pro GitHub/Drive.

- **Fototeca: lateral e miniaturas iguais ao Fotos do Mac**
  (foto 12:33, 2026-12-18, segundo do rodízio novo
  Ajustes/Fototeca/Arquivos/Biblioteca, depois dos Ajustes
  das 12:22): a lateral era só texto, com título grande de
  iPhone e dica "Ctrl+F buscar" embaixo, e as miniaturas
  eram quadradas com moldura azul quadrada. Agora tem
  cabeçalho de seção "FOTOTECA", glifo desenhado no rosa do
  app por filtro (foto, tela, relógio — sem emoji/inicial),
  seleção em retângulo arredondado cinza, sem dica, título
  menor, busca mais fina e miniaturas com cantos
  arredondados e anel de seleção azul arredondado. Dock
  vidro 25% maior e mais quadrada mantida. Só local, nada
  enviado pro GitHub/Drive.

- **Ajustes: lateral igual ao Mac, com ícones coloridos
  desenhados** (foto 12:22, 2026-12-18, primeiro do rodízio
  novo Ajustes/Fototeca/Arquivos/Biblioteca pedido às 12:11,
  depois da Ilha casa das 12:03): a lateral era só texto com
  setinha, barra de rolagem Linux visível, dica "Enter abre"
  e título grande de iPhone. Agora cada seção tem o tile
  colorido arredondado com glifo branco desenhado igual aos
  Ajustes do MacBook (pessoa, Wi-Fi, Bluetooth, engrenagem,
  sol, casa, pílula da Ilha, lupa, cadeado...), sem emoji e
  sem inicial, sem setinha, sem barra visível (rola na roda
  e nas setas), sem dica, título menor e linhas finas
  (40→36). Só configurações que funcionam no UTM SE, nada
  fake. Dock vidro 25% maior e mais quadrada mantida. Só
  local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: casa do Foco personalizado igual ao
  house.fill** (foto 12:03, 2026-12-18, rotação depois do
  Notas sidebar das 11:49): a casa era uma bolha branca
  derretida na capa azul — o suavizado arredondava o pico e
  os beirais, as paredes eram estreitas e não tinha porta.
  Agora é a silhueta firme da Apple: telhado largo com
  beiral avançando sobre paredes retas ocupando a capa e
  porta em arco recortada no centro. Dock vidro 25% maior e
  mais quadrada mantida; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Notas: sidebar igual ao macOS, sem título de iPhone**
  (foto 11:49, 2026-12-18, rotação depois do Spotlight anel
  das 11:37): a sidebar tinha título grande estilo iPhone
  ("Notas" + "Neste computador") empurrando as pastas pra
  baixo e linhas gordas (38, fonte 14). Agora é igual ao
  Mac: semáforo, cabeçalho "Pastas" pequeno e as pastas
  logo embaixo, linhas finas (32, fonte 13, ícone de pasta
  menor), sidebar mais estreita (224→208), título da lista
  20→17 e rodapé da sidebar sem cortar. Toolbar em
  cápsulas de vidro com sombra leve e Dock 25% maior e
  mais quadrada mantidas; sem emojis. Só local, nada
  enviado pro GitHub/Drive.

- **Spotlight: anel fantasma dos tiles apagado de verdade**
  (foto 11:37, 2026-12-18, rotação depois da Ilha estudo das
  11:18): o círculo original ainda lia dentro do tile do
  Canva/Spotify. Medindo pixel a pixel: a arte tem um anel
  claro opaco a 94% do raio e o resize LANCZOS recriava o
  anel por overshoot na borda (468 px claros no tile do
  Canva). Agora pixel quase igual ao fundo achata pro fundo
  antes e depois do resize — tile sólido igual ao ícone da
  Apple, glifo intacto. Vidro 16x/reflexo médio/sem costura
  e Dock 25% maior e mais quadrada mantidos; sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: livro do Foco Estudo igual ao book.fill**
  (foto 11:18, 2026-12-18, rotação depois do Notas editor
  delicado das 11:01): as páginas com suavizado encolhiam
  pra duas bolinhas brancas no meio da capa laranja — nem
  lia como livro, era o único ícone de Foco sem polimento.
  Agora é o livro aberto da Apple: páginas largas e altas
  ocupando a capa, curva no topo e no pé subindo pra
  lombada no centro, laterais retas e lombada recortada
  firme. Dock vidro 25% maior e mais quadrada mantida;
  sem emojis. Só local, nada enviado pro GitHub/Drive.

- **Notas: editor delicado igual ao Mac** (foto 11:01,
  2026-12-18, rotação depois da Ilha pessoa das 10:46):
  título 26 e corpo 15 com margem 58 liam grandes/gordos
  perto da lista delicada. Agora título 24, corpo 14,
  margem 46, entrelinha mais justa, data menor e círculo
  da checklist acompanhando (22→20). Toolbar em cápsulas
  de vidro com sombra leve e Dock 25% maior e mais
  quadrada mantidas; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Ilha Dinâmica: pessoa do Foco Pessoal no tamanho da
  Apple** (foto 10:46, 2026-12-18, rotação depois do
  Spotlight tiles cheios das 10:33): a pessoa era miúda na
  capa verde, cabeça pequena e ombros estreitos/achatados,
  com vazio em volta. Agora é o person.fill da Apple:
  cabeça redonda grande, respiro curto e ombros largos em
  cúpula ocupando a capa, base reta embaixo. Dock vidro
  25% maior e mais quadrada mantida; sem emojis. Só local,
  nada enviado pro GitHub/Drive.

- **Spotlight: tiles cheios, sem anel fantasma** (foto
  10:33, 2026-12-18, rotação depois do Notas lista
  delicada das 10:17): os tiles desenhavam o ícone a
  94%, então o círculo original aparecia como anel
  fantasma dentro do squircle (Spotify/Canva) e a faixa
  amarela do Notas ficava recuada das bordas com margem
  branca, porque a folha é retrato e o encaixe limitava
  pela altura. Agora o ícone preenche o tile (overscan
  leve empurra a borda pra fora da máscara), o Notas
  entra em cover alinhado ao topo com a faixa amarela
  de ponta a ponta igual ao ícone da Apple, e o nome
  embaixo do tile ganhou respiro. Vidro
  16x/reflexo médio/sem costura e Dock 25% maior e mais
  quadrada mantidos; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Notas: lista delicada e checklist riscada** (foto
  10:17, 2026-12-18, rotação depois da Ilha jogo das
  10:03): a lista lia pesada, com título e prévia
  gordos cortando cedo, a pasta da sidebar lia como
  envelope (aba subindo só 3px) e o item feito da
  checklist só esmaecia. Agora título e prévia estão
  um ponto menores em linhas mais baixas (cabe mais
  texto, igual ao Mac), a aba da pasta subiu com
  degrau visível e o item feito risca de leve em
  cinza, igual ao Notas da Apple. Toolbar em cápsulas
  de vidro com sombra leve e Dock 25% maior e mais
  quadrada mantidas; sem emojis. Só local, nada
  enviado pro GitHub/Drive.

- **Ilha Dinâmica: controle do Foco Jogo** (foto 10:03,
  2026-12-18, rotação depois do Spotlight lupas das
  09:48): o controle era uma pilulazinha achatada no meio
  da capa rosa, com a cruz miúda, só dois botões em
  pontinho invisível e vazio em cima e embaixo. Agora é
  o gamecontroller.fill da Apple: corpo largo ocupando a
  capa, pegadas descendo nas pontas, barriga recortada
  embaixo no meio, cruz grande à esquerda, quatro botões
  em losango à direita e dois botoezinhos no centro.
  Dock 25% maior e mais quadrada mantida; sem emojis.
  Só local, nada enviado pro GitHub/Drive.

- **Spotlight: lupas e microfone de ação estilo SF** (foto
  09:48, 2026-12-18, rotação depois do Notas checklist das
  09:31): a estrela dentro da lupa da linha "Pedir ao Muse"
  era miúda e lia como um "+", o microfone da linha "Ditar
  e enviar" era menor que o da pílula e lia apagado ao lado
  da lupa, e o cabo da lupa da pílula era comprido e fino.
  Agora a estrela é maior e côncava de verdade, o círculo
  um pouco maior com cabo curto, o microfone da linha está
  no mesmo tamanho do da pílula, os dois terminando na
  margem direita do cartão, e a lupa da pílula tem círculo
  maior com cabo curto e firme a 45 graus. Vidro
  16x/reflexo médio/sem costura e Dock 25% maior e mais
  quadrada mantidos; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Notas: círculos da checklist no tamanho do texto**
  (foto 09:31, 2026-12-18, rotação depois da Ilha sono
  das 09:18): os círculos eram miúdos perto do texto, o
  check branco fininho sumia no amarelo e o contorno do
  aberto era pálido a ponto de quase sumir no branco.
  Agora são maiores, na altura do texto, com check maior
  e mais grosso e contorno aberto firme, igual à
  checklist das Notas do Mac. Toolbar em cápsulas de
  vidro com sombra leve e Dock 25% maior e mais
  quadrada mantidas; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Ilha Dinâmica: cama do Foco Sono** (foto 09:18,
  2026-12-18, rotação depois do Spotlight atalhos/mic das
  09:02): a cama era miúda na capa, com a cabeceira um
  palitinho, o travesseiro uma bolinha fundida no
  colchão e vazio roxo em cima e embaixo. Agora é o
  bed.double.fill da Apple: cama larga e alta ocupando a
  capa, cabeceira grossa de topo redondo, travesseiro
  comprido de lados retos, pé da cama mais baixo à
  direita, dobra do cobertor recortada e pezinhos
  curtos e firmes. Dock 25% maior e mais quadrada
  mantida; sem emojis, sem faixa branca. Só local, nada
  enviado pro GitHub/Drive.

- **Spotlight: microfone justo e Atalhos maiores** (foto
  09:02, 2026-12-18, rotação depois do Notas toolbar das
  08:47): o arco do microfone lia como um sorriso solto
  embaixo da cápsula, o cursor encostava no "B" do
  "Busque ou pergunte" e os ícones das linhas de Atalhos
  de Apps liam miúdos ao lado do texto. Agora o arco
  abraça a cápsula estilo SF, o cursor tem respiro sem o
  texto pular ao digitar e os ícones de Atalhos são
  maiores, na mesma margem da grade. Vidro
  16x/reflexo médio/sem costura e Dock 25% maior e mais
  quadrada mantidos; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Notas: ícones da toolbar estilo SF** (foto 08:47,
  2026-12-18, rotação depois da Ilha maleta das 08:32):
  no zoom da foto das 08:02 o pin lia como um "T", o
  duplicar eram dois quadradinhos lado a lado, o lápis
  da Nova era um losango miúdo no canto, a pasta do
  Mover não tinha lado direito e a seta fundia com a
  borda, e os círculos da Lista liam quadrados. Agora
  pin de verdade (tampa larga, corpo afunilando, flange
  e agulha), folhas retrato sobrepostas, lápis comprido
  saindo do quadrado, pasta fechada com seta por cima,
  círculos maiores e traço mais fino. Cápsulas de vidro
  com sombra leve e Dock 25% maior e mais quadrada
  mantidas; sem emojis. Só local, nada enviado pro
  GitHub/Drive.

- **Ilha Dinâmica: maleta do Foco Trabalho** (foto 08:32,
  2026-12-18, rotação depois do Spotlight margens das
  08:17): a maleta era um arquinho miúdo flutuando sobre
  um corpo achatado, com o fecho sumindo — lia como
  cadeado. Agora é o briefcase.fill da Apple: alça baixa
  de cantos redondos saindo de trás do corpo, corpo mais
  largo e baixo, linha da tampa e fecho maior centrado
  nela. Dock 25% maior e mais quadrada mantida; sem
  emojis, sem faixa branca. Só local, nada enviado pro
  GitHub/Drive.

- **Spotlight: margens simétricas** (foto 08:17,
  2026-12-18, rotação depois do Notas busca das
  08:02): a grade de apps começava a 40 da borda
  esquerda mas terminava a 57 da direita, então o
  cartão lia torto, com o vazio maior do lado do
  Notas; e o microfone da pílula ficava mais pra
  dentro que a lupa. Agora a grade tem 40 dos dois
  lados (espaço entre tiles um pouco maior, tile do
  mesmo tamanho) e o microfone termina a mesma
  distância da borda que a lupa começa. Vidro
  16x/reflexo médio/sem costura e Dock 25% maior e
  mais quadrada mantidos; sem emojis. Só local, nada
  enviado pro GitHub/Drive.

- **Notas: busca em pílula fina** (foto 08:02,
  2026-12-18, rotação depois da Ilha AirDrop das
  07:54): o campo de busca era uma pílula gorda de
  38, com a lupa miúda sentando acima do centro e o
  texto pequeno pra coluna. Agora é a pílula fina de
  32 do macOS, lupa maior centrada na linha do texto
  e fonte 13; os outros apps seguem com a busca de
  antes. Toolbar de cápsulas de vidro com sombra leve
  e Dock 25% maior e mais quadrada mantidas; sem
  emojis. Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: AirDrop em cápsula** (foto 07:54,
  2026-12-18, rotação depois do Spotlight pílula das
  07:39): a barra de progresso era fina, de pontas quase
  quadradas, a trilha sumia no preto e o preenchimento
  cortava seco na vertical, com o % branco e miúdo
  competindo com o título. Agora é a cápsula da Live
  Activity da Apple: pontas em semicírculo, trilha cinza
  visível, preenchimento com ponta redonda (e bolinha
  mínima no começo) e % em azul alinhado à margem da
  barra. Dock 25% maior e mais quadrada mantida; sem
  emojis, sem faixa branca. Só local, nada enviado pro
  GitHub/Drive.

- **Spotlight: pílula alinhada** (foto 07:39,
  2026-12-18, rotação depois do Notas pastas das
  07:19): o placeholder era 22 numa coluna e o texto
  digitado 24 noutra, então o texto pulava de tamanho
  e de lugar ao começar a digitar, e o microfone
  sentava acima do centro da pílula. Agora placeholder
  e texto têm a mesma fonte e a mesma coluna, o cursor
  fica na mesma linha, o microfone está no centro
  óptico, a estrela da lupa de ação é côncava de
  verdade e os ícones de ação terminam na margem do
  cartão. Vidro 16x/reflexo médio/sem costura e Dock
  25% maior e mais quadrada mantidos; sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Notas: pastas estilo SF Symbol** (foto 07:19,
  2026-12-18, rotação depois da Ilha timer das 07:08): o
  ícone de pasta da barra lateral era um polígono suavizado
  que fundia a aba no corpo e lia como envelope mole. Agora
  a geometria é limpa igual ao símbolo da Apple: aba com
  degrau visível, cantos pouco arredondados, traço âmbar
  firme, linha da tampa da frente clarinha e ícone centrado
  na linha do texto. Toolbar de cápsulas de vidro com
  sombra leve e Dock 25% maior e mais quadrada mantidas;
  sem emojis. Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: timer estilo Apple** (foto 07:08,
  2026-12-18, rotação depois do Spotlight tiles das
  06:53): o cronômetro da capa lia como pirulito — a coroa
  fundia no aro e marcadores/ponteiros grossos viravam
  borrão — e o anel da direita era miúdo, com a trilha
  sumindo no preto e a ponta de cima chapada. Agora o
  botãozinho fica separado por um respiro, aro fino, um
  marcador só no topo e ponteiro único delicado; o anel
  ficou maior, com trilha visível e pontas redondas dos
  dois lados, igual à Live Activity da Apple. Dock 25%
  maior e mais quadrada mantida; sem emojis, sem faixa
  branca. Só local, nada enviado pro GitHub/Drive.

- **Spotlight: tiles sem círculo fantasma** (foto 06:53,
  2026-12-18, rotação depois do Notas grade das 06:38): o
  fundo de cada tile era a cor dominante arredondada de 24
  em 24 (YouTube 240,0,48) e o ícone por cima tem a cor
  real (255,0,51), então a forma original do ícone aparecia
  como um círculo/retângulo fantasma dentro do tile. Agora
  o fundo é a cor exata mais comum do ícone e os tiles
  ficam chapados igual ao iOS. Vidro 16x/reflexo médio/sem
  costura e Dock 25% maior e mais quadrada mantidos; sem
  emojis. Só local, nada enviado pro GitHub/Drive.

- **Notas: grade da lista alinhada** (foto 06:38,
  2026-12-18, rotação depois da Ilha Muse das 06:31): o
  título "Todas as Notas" e a contagem começavam 12px à
  esquerda do texto das notas e o campo de busca não batia
  com as bordas do cartão selecionado. Agora título,
  contagem, cabeçalho de seção e texto da nota ficam na
  mesma coluna, a busca tem a mesma largura do cartão, o
  divisor termina na borda do cartão e as reticências
  preenchem até perto da borda sem vazio à direita.
  Toolbar de cápsulas de vidro com sombra leve e Dock 25%
  maior e mais quadrada mantidas; sem emojis. Só local,
  nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: Muse pensando** (foto 06:31,
  2026-12-18, rotação depois do Spotlight cálculo das
  06:13): a estrela da capa roxa lia como um losango mole
  (o smooth arredondava o côncavo) e os pontinhos fixos
  pareciam quadradinhos cinza. Agora a estrela é o sparkle
  de 4 pontas da Apple — côncavo fundo, pontas finas, ponta
  vertical mais alta (a curva paramétrica testada lia como
  sinal de mais e foi descartada) — e os três pontinhos
  pulsam em tamanho e brilho juntos, redondos, igual ao
  indicador da Apple. Dock 25% maior e mais quadrada
  mantida; sem emojis, sem faixa branca. Só local, nada
  enviado pro GitHub/Drive.

- **Spotlight: cálculo em destaque** (foto 06:13,
  2026-12-18, rotação depois do Notas checklist das
  06:02): o resultado da conta aparecia como linha comum,
  "= 1.625" pequeno perdido na seleção azul, igual a
  qualquer aplicativo. Agora é igual ao macOS: linha mais
  alta, resultado grande em negrito e a conta com o
  "Enter copia o resultado" embaixo, sem encostar. Vidro
  16x/reflexo médio/sem costura e Dock 25% maior e mais
  quadrada mantidos; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Notas: checklist com check branco** (foto 06:02,
  2026-12-18, rotação depois da Ilha notificação das
  05:48): o item feito era só a bolinha amarela do glifo,
  sem check nenhum, e o círculo aberto era o glifo fino da
  fonte. Agora os dois são desenhados igual ao macOS —
  aberto com contorno cinza delicado e feito amarelo
  preenchido com o check branco dentro, mesmo tamanho e
  alinhados ao texto; o desenho acompanha edição, rolagem
  e redimensionamento, clicar no círculo continua
  alternando o item e o texto salvo na nota não muda.
  Toolbar de cápsulas de vidro com sombra leve e Dock 25%
  maior e mais quadrada mantidas; sem emojis. Só local,
  nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: notificação com sino Apple** (foto
  05:48, 2026-12-18, rotação depois do Spotlight busca
  das 05:21): o sino da notificação era estreito e
  pontudo em cima, com o badalo miúdo lendo como um
  trapézio solto, e sobrava um vazio preto à direita do
  subtítulo. Agora é o bell.fill da Apple desenhado:
  cabinho redondo, cúpula larga de lados retos, saia bem
  aberta e badalo em semicírculo maior com respiro fino,
  e a largura mínima da notificação caiu de 292 pra 274
  (sob medida do conteúdo). Dock 25% maior e mais
  quadrada mantida; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Spotlight: busca em escala macOS** (foto 05:21,
  2026-12-18, rotação depois do Notas lista das 05:08):
  lupa no peso ótico do texto digitado, botão de limpar
  maior e com ar do microfone, cabeçalhos de seção com
  respiro do topo do cartão e cor secundária, linha de
  resultado mais justa com ícone/título em escala macOS,
  seleção azul com raio e margem de lista do Mac, seta de
  retorno menor na margem e pé do cartão sem vazio
  sobrando. Vidro 16x/reflexo médio/sem costura e Dock
  25% maior e mais quadrada mantidos; sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Notas: lista em escala macOS** (foto 05:08,
  2026-12-18, rotação depois da Ilha música das 04:57;
  pedidos das 22:50-22:53 já entregues na rodada
  22:53-23:13): as reticências da lista agora preenchem
  a largura da coluna igual ao Mac (antes voltava pra
  palavra inteira anterior e sobrava um vazio grande à
  direita do título e da prévia), a linha da nota ficou
  mais justa (68 pra 60), o cabeçalho de seção virou
  secundário, o divisor ficou mais delicado, a pasta da
  sidebar virou um contorno único desenhado (antes dois
  retângulos sobrepostos liam como envelope) e a seleção
  da sidebar ganhou o raio do macOS. Toolbar de cápsulas
  de vidro com sombra leve mantida; Dock 25% maior e
  mais quadrada mantida; sem emojis. Só local, nada
  enviado pro GitHub/Drive.

- **Ilha Dinâmica: música sem vazio** (foto 04:57,
  2026-12-18, rotação depois do Spotlight inicial das
  04:34; pedidos das 22:50-22:53 já entregues na rodada
  22:53-23:13): a Ilha de música abria larga demais pra
  título curto, com um vazio preto enorme entre o texto e
  o equalizador, as barrinhas finas e quase da mesma
  altura e a nota da capa com a cabeça borrada. Agora a
  largura mínima caiu de 380 pra 330 (sob medida do
  conteúdo), o equalizador tem traço mais firme, passo
  maior e amplitude de verdade com fases desencontradas,
  e a nota ficou mais fina, com bandeira curva maior.
  Dock 25% maior e mais quadrada mantida; sem emojis.
  Só local, nada enviado pro GitHub/Drive.

- **Spotlight: estado inicial em escala Apple** (foto
  04:34, 2026-12-18, rotação depois do Notas tipografia das
  04:18; pedidos das 22:50-22:53 já entregues na rodada
  22:53-23:13): placeholder mais secundário, grade com topo
  e rótulos proporcionais, cabeçalho Atalhos de Apps menor
  com mais ar e sem o divisor de largura cheia que destoava
  dos divisores das linhas, linhas/ícones/texto em escala
  macOS e ícones de ação com o mesmo peso na mesma margem.
  Vidro 16x/reflexo médio/sem costura e Dock 25% maior e
  mais quadrada mantidos; sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Notas: tipografia Apple e checklist sem risco** (foto
  04:18, 2026-12-18, rotação depois da Ilha bateria das
  04:03; pedidos das 22:50-22:53 já entregues na rodada
  22:53-23:13): sidebar e lista em escala macOS (títulos,
  pastas mais justas, seções presentes, título/subtítulo da
  nota maiores), editor com entrelinha menos arejada e
  título proporcional, e item de checklist feito só
  esmaecendo, sem risco atravessando o texto, igual ao Mac.
  Toolbar de cápsulas de vidro com sombra leve mantida;
  Dock 25% maior e mais quadrada mantida; sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: bateria carregando** (foto 04:03,
  2026-12-18, rotação depois do Spotlight busca das 03:48 e
  dos ajustes da Dock pedidos às 03:54/03:58; pedidos das
  22:50-22:53 — menos sombra, ícones iPad e vídeo abrindo o
  YouTube — já entregues na rodada 22:53-23:13): o estado de
  bateria existia só no papel, com pilha genérica de contorno
  fino e nenhum comando pra disparar. Agora `ilha.py bateria
  82` abre a Ilha igual à do iPhone carregando: raio
  bolt.fill desenhado na capa verde, título "Carregando" e
  percentual grande em verde na margem direita, com respiro
  de verdade entre título e percentual e largura sob medida.
  Dock 25% maior e mais quadrada mantida; sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Dock 25% maior** (foto 03:58, 2026-12-18; pedido do
  Gustavo às 03:58, logo depois da Dock mais quadrada:
  "Deixa 25% maior"): a Dock de vidro líquido inteira
  escalou 1.25x — altura 88 pra 110, ícones 54 pra 68,
  respiros, separador, rótulo e raio dos cantos 28 pra 35
  proporcionais, mantendo o formato um pouco mais quadrado
  recém-aprovado. Largura com 17 itens: 1134 pra 1418
  (+25%), flutuando e aberta na home sem cortar nas bordas
  da tela 1920x1200. Vidro líquido 16x/reflexo médio/sem
  costura mantido; Spotlight, Notas e Ilha sem mexer. Sem
  emojis. Só local, nada enviado pro GitHub/Drive.

- **Dock um pouco mais quadrada** (foto 03:55, 2026-12-18;
  pedido do Gustavo às 03:54: "Deixa a Dock um pouco mais
  quadrada"): só o raio dos cantos da Dock de vidro líquido
  caiu de 44 (pílula total, metade da altura) pra 28 —
  redução perceptível e moderada, sem virar retângulo reto.
  Vidro líquido 16x/reflexo médio/sem costura, flutuando,
  aberta na home, ícones e tamanho como estavam; Spotlight,
  Notas e Ilha sem mexer. Sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Spotlight: busca refinada** (foto 03:48, 2026-12-18,
  rotação depois da Ilha AirDrop das 03:38; pedidos das
  22:50-22:53 — menos sombra, ícones iPad e vídeo abrindo o
  YouTube — já entregues na rodada 22:53-23:13; vidro
  16x/reflexo médio/sem costura e Dock mantidos): seleção da
  busca em azul do sistema sobre o vidro, menos chapada e com
  cantos mais redondos; título/subtítulo da linha em escala
  Apple; texto digitado e placeholder na mesma coluna, cursor
  na altura da fonte; microfone com arco justo e haste curta;
  lupa+estrela com a estrela centrada; ícones de ação, seta de
  retorno e divisores todos na margem direita de 40;
  cabeçalho "Atalhos de Apps" secundário. Sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: leque do AirDrop de verdade e capa sem
  entalhe** (foto 03:38, 2026-12-18, rotação depois do Notas
  sombra/ícones das 03:17; pedidos das 22:50-22:53 — menos
  sombra, ícones iPad e vídeo abrindo o YouTube — já entregues
  na rodada 22:53-23:13; Spotlight 16x/reflexo médio/sem
  costura e Dock em vidro líquido bem arredondada mantidos):
  os arcos curtos e achatados liam como Wi-Fi; agora é o leque
  aberto do AirDrop (arcos de -5 a 185 graus descendo dos
  lados, traço fino com respiro entre eles e ponto colado no
  foco), e a base da capa é preenchida antes do degradê, sem
  o entalhe preto dentro do filete nos cantos de baixo. Sem
  emojis. Só local, nada enviado pro GitHub/Drive.

- **Notas: sombra das cápsulas bem mais leve e ícones iPad
  refinados** (foto 03:17, 2026-12-18, rotação depois do
  Spotlight respiro das 03:03; pedidos das 22:50-22:53 —
  menos sombra, ícones iPad e vídeo abrindo o YouTube — já
  entregues na rodada 22:53-23:13; Spotlight 16x/reflexo
  médio/sem costura e Dock em vidro líquido bem arredondada
  mantidos): véu da sombra das cápsulas da toolbar pela
  metade e colado no vidro, sem a faixa cinza embaixo, corpo
  do vidro mais clarinho e borda inferior delicada; lápis de
  Nova com lados paralelos e ponta, pin estreito estilo SF,
  seta de Mover separada da pasta; item feito da checklist
  em cinza legível. Sem emojis. Só local, nada enviado pro
  GitHub/Drive.

- **Spotlight: respiro simétrico e ícones de ação alinhados**
  (foto 03:03, 2026-12-18, rotação depois da Ilha Foco das
  02:49; pedidos das 22:50-22:53 — menos sombra, ícones iPad
  e vídeo abrindo o YouTube — já entregues na rodada
  22:53-23:13; vidro 16x/reflexo médio/sem costura e Dock
  mantidos): grade com respiro de cima igual ao lateral,
  rótulo mais perto do tile, cabeçalho "Atalhos de Apps" mais
  junto da grade, lupa+estrela e microfone das linhas maiores
  e alinhados à margem direita, pé do cartão igual ao topo.
  Sem emojis. Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: Foco com ícone e cor do modo** (foto 02:49,
  2026-12-18, rotação depois do Notas checklist das 02:34;
  pedidos das 22:50-22:53 — menos sombra, ícones iPad e vídeo
  abrindo o YouTube — já entregues na rodada 22:53-23:13;
  Spotlight 16x/reflexo médio/sem costura e Dock em vidro
  líquido bem arredondada mantidos): ligar Trabalho, Pessoal,
  Sono, Estudo ou Jogo não mostra mais a lua roxa do Não
  Perturbe — a Ilha expandida e a fechada desenham o ícone
  do modo (maleta, pessoa, cama, livro, controle e os demais)
  na cor dele, igual ao Foco da Apple. Sem emojis. Só local,
  nada enviado pro GitHub/Drive.

- **Notas: checklist em escala Apple e sombra da janela mais
  leve** (foto 02:34, 2026-12-18, rotação depois do Spotlight
  inicial das 02:22; pedidos das 22:50-22:53 — menos sombra,
  ícones iPad e vídeo abrindo o YouTube — já entregues na
  rodada 22:53-23:13; Spotlight 16x/reflexo médio/sem costura
  e Dock em vidro líquido bem arredondada mantidos): o item
  feito não é mais o alvo miúdo — círculo preenchido de
  amarelo igual às Notas da Apple, círculo aberto maior e
  cinza bem visível, notas antigas migradas ao abrir; e a
  sombra da janela ficou bem mais leve e curta, sem a faixa
  preta grossa embaixo. Sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Spotlight: estado inicial em escala Apple** (foto 02:22,
  2026-12-18, rotação depois da Ilha Atualização das 02:04;
  pedidos das 22:50-22:53 — menos sombra, ícones iPad e vídeo
  abrindo o YouTube — já entregues na rodada 22:53-23:13;
  vidro 16x/reflexo médio/sem costura e Dock mantidos): lupa
  fina estilo SF, placeholder cinza secundário com respiro,
  microfone com arco encostado e haste visível, rótulos da
  grade menores e "Atalhos de Apps" sem o título gigante —
  cabeçalho secundário, linhas mais justas, ícone maior
  alinhado à margem e texto em escala de lista Apple. Sem
  emojis. Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: Atualização com seta pra bandeja** (foto
  02:04, 2026-12-18, rotação depois do Notas alinhamento das
  01:50; pedidos das 22:50-22:53 — menos sombra, ícones iPad
  e vídeo abrindo o YouTube — já entregues na rodada
  22:53-23:13; Spotlight 16x/reflexo médio/sem costura e
  Dock em vidro líquido bem arredondada mantidos): a seta
  pelada e grossa virou o arrow.down.to.line da Apple, traço
  fino descendo até a linha da bandeja; a Ilha encolhe pro
  conteúdo (mínimo 320) e ganhou o chevron fino à direita,
  sem vazio preto ao lado do subtítulo. Sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Notas: alinhamento da lista e do editor** (foto 01:50,
  2026-12-18, rotação depois do Spotlight alinhado das 01:34;
  pedidos das 22:50-22:53 — menos sombra, ícones iPad e vídeo
  abrindo o YouTube — já entregues na rodada 22:53-23:13;
  Spotlight 16x/reflexo médio/sem costura e Dock em vidro
  líquido bem arredondada mantidos): a coluna da lista não tem
  mais cada elemento com uma margem esquerda diferente — busca
  alinhada ao título e cabeçalho de seção ("Fixadas", "Últimos
  7 dias") alinhado ao título das notas, igual às Notas do
  macOS; linha da lista centrada opticamente no cartão e
  subtítulo legível sobre o amarelo da seleção; rodapé do
  editor alinhado à coluna de texto e rodapé da sidebar ao
  título; data do editor mais perto do título da nota. Sem
  emojis. Só local, nada enviado pro GitHub/Drive.

- **Spotlight: pílula e cartão alinhados** (foto 01:34,
  2026-12-18, rotação depois da Ilha Foco das 01:21; pedidos
  das 22:50-22:53 — menos sombra, ícones iPad e vídeo
  abrindo o YouTube — já entregues na rodada 22:53-23:13;
  vidro 16x/reflexo médio/sem costura e Dock em vidro
  líquido bem arredondada mantidos): pílula e cartão de
  resultados agora têm a mesma largura e as bordas batem,
  igual ao Spotlight do iOS (antes o cartão era menor de
  cada lado), com o vão entre eles mais justo; cursor fino
  estilo Apple, botão de limpar mais perto do microfone,
  cabeçalho de categoria secundário, seleção no azul do
  sistema menos chapado, ícone da linha um tico maior e
  divisor mais delicado. Sem emojis. Só local, nada
  enviado pro GitHub/Drive.

- **Ilha Dinâmica: Foco com lua centrada e largura sob medida**
  (foto 01:21, 2026-12-18, rotação depois do Notas vidro
  legível das 01:03; pedidos das 22:50-22:53 — menos sombra,
  ícones iPad e vídeo abrindo o YouTube — já entregues na
  rodada 22:53-23:13; Spotlight 16x/reflexo médio/sem costura
  e Dock em vidro líquido bem arredondada mantidos): a lua
  crescente do Não Perturbe não fica mais miúda e encostada
  na esquerda da capa roxa — maior, mais grossa e centrada
  opticamente, igual ao moon.fill da Apple; e a Ilha do Foco
  encolhe pro conteúdo (mínimo 292, igual à notificação), sem
  o vazio preto grande à direita do subtítulo. Sem emojis.
  Só local, nada enviado pro GitHub/Drive.

- **Notas: vidro da toolbar legível sobre o branco** (foto 01:03,
  2026-12-18, rotação depois do Spotlight nítido das 00:48;
  pedidos das 22:50-22:53 — menos sombra, ícones iPad e vídeo
  abrindo o YouTube — já entregues na rodada 22:53-23:13;
  Spotlight 16x/reflexo médio/sem costura e Dock em vidro
  líquido bem arredondada mantidos): as cápsulas agrupadas não
  somem mais no fundo branco do editor — corpo do vidro um
  tico mais denso, borda inferior definida e ícones SF com
  traço um pouco mais firme, com a sombra continuando bem
  leve; seleção da lista no amarelo das Notas da Apple,
  pasta da sidebar com contorno âmbar mais definido e
  checklist legível (círculo aberto visível, feito cinza que
  dá pra ler). Sem emojis. Só local, nada pro GitHub/Drive.

- **Spotlight: texto nítido e alinhamento fino** (foto 00:48,
  2026-12-18, rotação depois da Ilha timer das 00:32; pedidos
  das 22:50-22:53 — menos sombra, ícones iPad e vídeo abrindo
  o YouTube — já entregues na rodada 22:53-23:13; vidro
  16x/reflexo médio/sem costura e Dock em vidro líquido bem
  arredondada mantidos): cabeçalho de categoria alinhado à
  borda do ícone, subtítulo e placeholder sem a sombra dobrada
  que borrava, seleção azul com respiro interno de Apple
  (margem 28, raio 16), seta de retorno simétrica estilo SF,
  lupa centrada na altura do texto, botão de limpar menor e
  discreto e respiro de baixo do cartão igual ao de cima.
  Sem emojis. Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: timer com anel de contagem** (foto 00:32,
  2026-12-18, rotação depois do Notas toolbar iPad das 00:18;
  pedidos das 22:50-22:53 — menos sombra, ícones iPad e vídeo
  abrindo o YouTube — já entregues na rodada 22:53-23:13;
  Spotlight 16x/reflexo médio/sem costura e Dock em vidro
  líquido bem arredondada mantidos): o estado Timer não abre
  mais com um vazio preto grande à direita do texto — ganhou
  o anel de contagem laranja igual ao da Ilha do iPhone
  (trilha escura + arco vivo), sem dígitos de relógio na Ilha.
  Sem emojis. Só local, nada enviado pro GitHub/Drive.

- **Notas: toolbar só ícone igual ao iPad** (foto 00:18,
  2026-12-18, rotação depois do Spotlight compacto das 00:05;
  pedidos das 22:50-22:53 — menos sombra, ícones iPad e vídeo
  abrindo o YouTube — já entregues na rodada 22:53-23:13;
  Spotlight 16x/reflexo médio/sem costura e Dock em vidro
  líquido bem arredondada mantidos): cápsulas de vidro mais
  finas e estreitas, só com o ícone desenhado estilo SF (sem
  o rótulo embaixo de cada botão, que deixava a cápsula alta
  e com cara de Linux), nome do botão aparece no rodapé ao
  passar o mouse e o pin amarelo da lista saiu (a seção
  "Fixadas" já diz; o losango lia como emoji). Sombra bem
  leve mantida. Sem emojis. Só local, nada pro GitHub/Drive.

- **Spotlight: cartão compacto + lupa e microfone estilo SF**
  (foto 00:05, 2026-12-18, rotação depois da Ilha Muse das
  23:49; pedidos das 22:50-22:53 — menos sombra, ícones iPad
  e vídeo abrindo o YouTube — já entregues na rodada
  22:53-23:13; vidro 16x/reflexo médio/sem costura e Dock em
  vidro líquido bem arredondada mantidos): lupa fina desenhada
  à esquerda do texto da pílula (antes um vazio), microfone
  preenchido estilo mic.fill com arco justo e haste curta
  (antes lia como pirulito), botão de limpar mais clarinho,
  cartão de resultados compacto estilo macOS (categorias e
  linhas mais justas, sem o vazio grande embaixo do último
  resultado), seleção azul chapada sem contorno claro e
  subtítulo legível sobre o reflexo do vidro. Sem emojis.
  Só local, nada enviado pro GitHub/Drive.

## Não publicado (local) — 2026-12-17

- **Ilha Dinâmica: Muse pensando compacto** (foto 23:49,
  2026-12-17, rotação depois do Notas delicado das 23:32;
  pedidos das 22:50-22:53 — menos sombra, ícones iPad e vídeo
  abrindo o YouTube — já entregues na rodada 22:53-23:13;
  Spotlight 16x/reflexo médio/sem costura e Dock em vidro
  líquido bem arredondada mantidos): o estado "Muse /
  Pensando..." não abre mais nos 340 mínimos com um vazio
  preto enorme entre o texto e os pontinhos (mínimo 276, sob
  medida do conteúdo), a estrela de 4 pontas ficou maior
  (ponta vertical 18, horizontal 15, côncavo delicado) e os
  três pontinhos ficaram maiores, vivos em roxo clareando na
  onda e alinhados à margem direita. Sem emojis. Só local,
  nada enviado pro GitHub/Drive.

- **Notas: acabamento delicado estilo macOS** (foto 23:32,
  2026-12-17, rotação depois do Spotlight busca das 23:23;
  Spotlight 16x/reflexo médio/sem costura e Dock em vidro
  líquido bem arredondada mantidos): cabeçalho "Pastas" sem
  letras espaçadas na mão, cartão da nota selecionada sem
  contorno e com cantos mais redondos, busca em pílula sem
  borda e mais clarinha, item feito da checklist em cinza
  mais leve e círculo aberto mais visível. Sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Spotlight: busca digitando estilo macOS** (foto 23:23,
  2026-12-17, rotação depois da Ilha música das 23:19; vidro
  16x/reflexo médio/sem costura e Dock em vidro líquido bem
  arredondada mantidos): resultado selecionado em azul macOS
  com seta de retorno fina desenhada (sem caixinha), cabeçalhos
  de categoria legíveis e alinhados, título/subtítulo maiores,
  divisor fino entre resultados da mesma categoria e botão de
  limpar delicado afastado do microfone. Sem emojis. Só local,
  nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: música estilo Apple Music** (foto 23:19,
  2026-12-17, rotação Spotlight/Ilha/Notas depois do Notas
  das 22:56; Spotlight 16x/reflexo médio/sem costura e Dock
  em vidro líquido bem arredondada mantidos): as duas notas
  ligadas por barra reta viraram a nota única estilo SF
  Symbol (haste fina, bandeira curva, cabeça oval inclinada),
  o equalizador ficou mais fino e delicado (traço 4, passo
  10) e a Ilha de música agora encolhe pro conteúdo em vez
  de abrir nos 520 cheios com um vazio preto enorme entre o
  título e as barrinhas. Sem emojis, fechada segue preta sem
  câmera/relógio. Só local, nada enviado pro GitHub/Drive.

- **Notas: menos sombra + ícones iguais aos do iPad, e vídeo
  abrindo o YouTube** (foto 22:56 e vídeo 23:12, 2026-12-17,
  pedidos do Gustavo às 22:50-22:53: ícones iguais aos do iPad,
  vídeo abrindo o YouTube e "Deixa menos sombra"; Spotlight
  16x/reflexo médio/sem costura e Dock em vidro líquido bem
  arredondada mantidos): sombra das cápsulas da toolbar bem
  mais leve e delicada (véu clarinho espalhado, sem mancha
  cinza) e a mesma delicadeza na sombra interna da Dock;
  ícones da toolbar redesenhados em traço fino estilo SF
  Symbols, monocromáticos e de pontas redondas (checklist,
  square.and.pencil, doc.on.doc, pin, pasta+seta,
  square.and.arrow.up, lixeira), sem preenchimento chapado
  nem emojis. Vídeo HQ 1920x1200 30fps abrindo o YouTube de
  verdade pelo abrir-webapp (Firefox em janela própria,
  relógio real de Brasília 23:12-23:13, página carregou em
  português; no ambiente de teste foi preciso importar a CA
  do proxy local pro Firefox não barrar por certificado — no
  iPad/UTM dele não tem esse proxy). Só local, nada enviado
  pro GitHub/Drive.

- **Notas: agrupamento de abas em vidro líquido igual ao
  iPad** (foto 22:52, 2026-12-17, pedido do Gustavo às
  22:48 circulando a toolbar: "Coloca um agrupamento de
  abas com o liquid glas da Dock" + "Igual no ipad";
  Spotlight 16x/reflexo médio e Dock em vidro líquido bem
  arredondada mantidos): a toolbar solta virou dois
  agrupamentos flutuantes em cápsulas de vidro líquido com
  a mesma receita da Dock (SDF arredondado, normal
  suavizada sem costura, reflexo médio em faixa diagonal +
  filete claro no aro, pontas totalmente redondas, sombra
  suave), adaptada pro fundo branco do editor — B/I/U +
  Lista numa cápsula, Nova/Duplicar/Fixar/Mover/Exportar/
  Apagar noutra, sem a linha divisória antiga, ícones e
  rótulos desenhados nítidos por cima do vidro, hover em
  pílula dentro da cápsula. Sem emojis. Só local, nada
  enviado pro GitHub/Drive.

- **Spotlight: cartão sem vazio embaixo** (foto 22:47,
  2026-12-17, rotação depois da Ilha das 22:35; vidro intacto
  — distorção 16x, reflexo médio, sem costura — e Dock em
  vidro líquido bem arredondada mantida): linhas de Atalhos
  de Apps mais justas (84→72) e pé do cartão menor (36→28),
  acabando o vazio grande embaixo do "Ditar e enviar"; lupa
  com estrela menor e de traço fino estilo SF Symbol,
  microfone da linha menor e divisores mais suaves. Sem
  emojis. Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: notificação estilo banner do iOS** (foto
  22:35, 2026-12-17, rotação Spotlight/Ilha/Notas depois do
  Notas das 22:22; Spotlight 16x/reflexo médio e Dock em vidro
  líquido bem arredondada mantidos): o sino virou desenho
  estilo SF Symbol (cabinho curto, cúpula alta, saia aberta,
  badalo em semicírculo — antes polígono mole com bolinhas
  soltas), entrou o "agora" miúdo e cinza no canto da linha
  do título igual ao banner do iOS, subtítulo usando a
  largura toda e largura mínima da notificação menor (292)
  pra não sobrar vazio à direita. Sem emojis. Só local, nada
  enviado pro GitHub/Drive.

- **Notas: toolbar monocromatica e sidebar delicada** (foto
  22:22, 2026-12-17, rotacao Spotlight/Ilha/Notas depois do
  Spotlight das 22:08; Spotlight 16x/reflexo medio e Dock em
  vidro liquido bem arredondada mantidos): botoes da toolbar
  mais largos com respiro entre os rotulos (Exportar/Apagar nao
  se encostam mais), icones em cinza delicado sem vermelho nem
  amarelo chapado (ambar so no pin e na checklist), pasta da
  sidebar com traco fino e contador em texto puro igual ao
  macOS (sem pilula), cartao selecionado mais suave e circulo
  da checklist menor e mais delicado. Sem emojis. So local,
  nada enviado pro GitHub/Drive.

- **Spotlight: proporções da referência do iOS** (foto 22:08,
  2026-12-17, rotação Spotlight/Ilha/Notas depois da Ilha Timer
  das 22:00; vidro intacto — distorção 16x, reflexo médio, sem
  costura — e Dock em vidro líquido bem arredondada mantida):
  medindo a referência que o Gustavo mandou, os tiles ganharam
  margem 40 do cartão e respiro de ~25 entre eles (antes margem
  52 e respiro 17, grade apertada no meio), rótulos maiores e
  mais colados no tile, "Atalhos de Apps" em semibold alinhado
  com o ícone das linhas, ícone de linha menor (48) com texto
  maior (20), divisores mais suaves alinhados nas margens, e a
  pílula com cursor, placeholder e microfone afastados das
  bordas igual à referência. Sem emojis. Só local, nada enviado
  pro GitHub/Drive.

- **Ilha Dinâmica: cronômetro do Timer estilo Apple** (foto
  22:00, 2026-12-17, rotação Spotlight/Ilha/Notas depois do
  Notas das 21:34; Spotlight 16x/reflexo médio e Dock em vidro
  líquido bem arredondada mantidos): o ícone do Timer ganhou
  coroa em cima, marcadores nas quatro posições e ponteiros
  delicados com centro redondo, desenhados no Canvas — antes
  era um círculo pelado com dois traços grossos. Sem emojis,
  sem dígitos de relógio na Ilha. Só local, nada enviado pro
  GitHub/Drive.

- **Notas: toolbar alinhada e checklist maior** (foto 21:34,
  2026-12-17, rotação Spotlight/Ilha/Notas depois da Ilha das
  21:17; Spotlight 16x/reflexo médio e Dock em vidro líquido
  bem arredondada mantidos): o segmentado B/I/U subiu pra
  alinhar com o centro dos ícones da toolbar, rótulos dos
  botões mais legíveis, círculo da checklist maior (20) e
  respiro entre linhas do editor um pouco maior. Sem emojis.
  Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: equalizador de música estilo iPhone** (foto
  21:17, 2026-12-17, rotação Spotlight/Ilha/Notas depois do
  Notas das 21:07; Spotlight 16x/reflexo médio e Dock em vidro
  líquido bem arredondada mantidos): as 5 barrinhas grossas em
  onda uniforme viraram 4 barrinhas com alturas variadas de
  verdade (duas ondas somadas), a mais alta clareando um
  pouco, igual ao equalizador da Ilha do iPhone. Sem emojis,
  fechada segue preta sem câmera/relógio. Só local, nada
  enviado pro GitHub/Drive.

- **Notas com respiro e alinhamento estilo Mac** (foto 21:07,
  2026-12-17, rotação Spotlight/Ilha/Notas depois da Ilha das
  20:55; Spotlight 16x/reflexo médio e Dock em vidro líquido
  bem arredondada mantidos): sidebar mais clara com linhas de
  pasta mais altas e seleção suave, coluna da lista mais larga
  (340) com linhas de nota mais altas e seleção âmbar de raio
  maior — a primeira captura cortou títulos que cabiam antes,
  corrigido e recapturado —, toolbar com segmentado B/I/U
  maior e botões menos apertados, editor com margem e
  tipografia mais delicadas, checklist com círculo maior e
  item feito legível, rodapé do editor com filete. Sem
  emojis. Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: AirDrop concluído com check verde** (foto
  20:54, 2026-12-17, rotação Spotlight/Ilha/Notas depois do
  Spotlight+Dock das 20:48; Dock em vidro líquido bem
  arredondada e reflexo médio do Spotlight mantidos): ao
  chegar a 100%, sai o "100%" e entra o check verde desenhado
  (círculo + visto de traço grosso), a barra cheia fica verde
  e o título vira "AirDrop concluído", igual à Ilha do
  iPhone. A capa colorida ganhou filete interno claro de 1px,
  pra não encostar seca no preto da Ilha. Sem emojis. Só
  local, nada enviado pro GitHub/Drive.

- **Spotlight com reflexo médio de volta + Dock em vidro líquido
  bem arredondada** (foto 20:48, 2026-12-17, pedidos do Gustavo
  das 20:31 "Vc tirou muito o reflexo" e 20:32 "Ponha o efeito
  na doc e deixa ela arredondada"): o reflexo do Spotlight
  voltou ao meio-termo visível — metade do reflexo forte de
  antes das 19:10 (faixa diagonal larga e suave 30, filete do
  aro 38+64), bem acima do reflexo baixo da correção da
  costura — mantendo a distorção forte (16x) e nenhuma linha
  de costura claro-escuro. A Dock ganhou o MESMO efeito: como
  o Plank não faz refração do fundo, ela virou janela própria
  (`apps/dock_vidro.py`) em pílula flutuando com respiro das
  bordas, pontas totalmente redondas, vidro líquido com
  distorção forte na borda, reflexo médio e sem costura,
  ícones originais nítidos por cima, ampliação ao passar o
  mouse, rótulo com o nome, clique abre com pulinho e
  separador antes da Lixeira. Os itens vêm da mesma
  configuração de antes, ela segue aberta na tela inicial e
  esconde com app aberto (Ajustes respeitados); autostart,
  atualização e primeiro boot do UTM já sobem a Dock nova.
  Sem emojis. Só local, nada enviado pro GitHub/Drive.

- **Notas com checklist redonda igual ao Mac** (foto 20:36,
  2026-12-17, rotação Spotlight/Ilha/Notas depois da Ilha
  das 20:21; Spotlight 16x/reflexo baixo/sem costura mantido
  intacto): a caixinha quadrada virou círculo aberto pra
  fazer e círculo âmbar preenchido pra feito, igual às
  Notas do macOS — notas antigas com a caixinha são
  migradas ao abrir, sem mexer no resto do texto. Pin da
  nota fixada e da toolbar redesenhado inclinado (antes
  bola + haste, cara de pirulito), ícone Lista com os
  mesmos círculos, Nova com linhas na página, coluna da
  lista mais larga (324) com respiro de verdade entre o
  título e o pin. Sem emojis. Só local, nada enviado pro
  GitHub/Drive.

- **Ilha Dinâmica na largura do conteúdo + lua do Foco sem
  costura** (foto 20:21, 2026-12-17, rotação
  Spotlight/Ilha/Notas depois do Notas das 20:05): evento
  curto não abre mais a Ilha inteira de 520 com um vazio
  enorme à direita — a largura agora é medida no texto real
  (mínimo 340, música e progresso seguem na largura cheia);
  a lua do Foco virou crescente desenhada num polígono só
  (antes era círculo branco recortado por outro de cor
  chapada sobre a capa em degradê, costura visível) e o
  estado "Muse pensando" ganhou três pontinhos pulsando em
  onda à direita. Sem emojis, fechada segue preta sem
  câmera/relógio. Só local, nada enviado pro GitHub/Drive.

- **Notas com toolbar de ícones desenhados, estilo Mac**
  (foto 20:05, 2026-12-17, rotação Spotlight/Ilha/Notas
  depois da Ilha das 19:49): Lista/Nova/Duplicar/Fixar/
  Mover/Exportar/Apagar viraram ícones desenhados com
  rótulo miúdo embaixo e hover arredondado (saiu a fileira
  de texto solto; Nova âmbar, Apagar vermelho), sidebar
  ganhou rodapé com o total real de notas/fixadas, nota
  fixada ganhou pin âmbar desenhado na lista, seleção
  mais arredondada (raio 14) e editor com margem maior,
  título 28 e caixinha da checklist maior. Sem emojis.
  Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica: estado de progresso (AirDrop) polido**
  (foto 19:49, 2026-12-17, rotação Spotlight/Ilha/Notas
  depois do Notas das 19:41): borda da Ilha expandida quase
  preta (saiu o anel cinza duro), respiro de verdade entre
  o texto e as barrinhas de música/o % (reserva 62→84, as
  barrinhas encostavam nas reticências), título/subtítulo
  sobem um pouco quando há barra de progresso pra ela
  respirar embaixo, subtítulo usa a largura toda (o % mora
  só na linha do título), corte com reticências respeita
  hífen e ponto de nome de arquivo ("...-final-v3...", sem
  fragmento "fi..." nem ponto dobrado) e ícone do AirDrop
  desenhado com arcos maiores e ponto maior/colado. Sem
  emojis, fechada segue preta sem câmera/relógio. Só local,
  nada enviado pro GitHub/Drive.

- **Notas mais limpo, estilo MacBook** (foto 19:41, 2026-12-17,
  rotação Spotlight/Ilha/Notas depois da correção da costura
  do Spotlight): B/I/U viraram um controle segmentado único
  desenhado, os botões secundários (Duplicar/Fixar/Mover/
  Exportar/Apagar) viraram texto limpo com hover arredondado
  — saiu a fileira de pílulas lotada — e a Nova segue pílula
  âmbar. Sidebar mais estreita (220), lista com mais respiro
  e seleção delicada, editor com margem maior, checklist com
  caixinha maior e item feito mais claro, rodapé mostrando
  "Salvo". Sem emojis. Só local, nada enviado pro GitHub/Drive.

- **Spotlight sem as linhas de costura claro-escuro** (foto
  19:34, 2026-12-17, correção dos defeitos que o Gustavo
  circulou às 19:26 — "linhas de uma parte escura e outra
  clara" — mantendo a distorção forte e o reflexo baixo):
  a refração agora vive só no aro, com deslocamento forte
  na borda caindo em fade cosseno suave até sumir a ~68px
  pra dentro; a normal da refração é suavizada (nos cantos
  gira devagar, sem mancha; no eixo central as normais
  opostas se cancelam, sem corte reto metade
  escura/metade clara), a fonte da refração é local e mais
  desfocada (transição em gradiente contínuo) e a faixa
  diagonal de reflexo saiu (era a faixa sobre "Pedir ao
  Muse"). Grade com respiro interno maior (44 de cada
  lado, tile 92): "Notas"/"Canva" não encostam mais na
  borda direita; "Busque ou pergunte" nítido e livre do
  microfone. Conferido em zoom nas bordas da foto nova:
  sem linha de costura visível. Só local, nada enviado
  pro GitHub/Drive.

- **Ilha Dinâmica mais larga e baixa** (foto 19:25, 2026-12-17,
  rotação Spotlight/Ilha/Notas depois do Spotlight 16x):
  expandida de 452x96 pra 520x88 no tamanho normal — na foto
  das 18:07 o título cortava em "Encomendas da Art..." com
  vazio embaixo; agora cabe "Encomendas da Art & Tech para..."
  com capa, texto e barrinhas alinhados e sem sobra. Raio do
  squircle 36→32, capa 58→54, subtítulo um tom mais claro,
  barrinhas mais baixas e encostadas na direita com respiro.
  Sem emojis, fechada segue preta sem câmera/relógio. Só
  local, nada enviado pro GitHub/Drive.

- **Spotlight com 16x a distorção original e reflexo reduzido**
  (foto 19:15, 2026-12-17, pedidos do Gustavo das 19:10 "Deixa
  mais 4x" e 19:10:45 "Diminui o reflexo", escopo só no
  Spotlight): refração de borda da pílula e do cartão a 16x a
  intensidade original (deslocamento no aro 68→272px, alcance
  36→48 concentrado na borda), reflexo/brilho especular bem
  reduzido — vidro limpo, sem brilho forte nas bordas — e
  texto/ícones legíveis, sem emojis. Resto do sistema segue
  sem distorção. Só local, nada enviado pro GitHub/Drive.

- **Spotlight com 4x a distorção original** (foto 19:07,
  2026-12-17, pedido do Gustavo das 18:50 "Deixa 4x mais
  interessante", escopo só no Spotlight): refração de borda da
  pílula e do cartão dobrada de novo em relação ao dobro das
  18:48 — deslocamento no aro de 34px pra 68px (4x os 17px
  originais) com alcance 18→36, filete claro do aro mais
  espesso/forte, reflexo diagonal e sombra interna reforçados
  junto, e margem espelhada na fonte pra refração forte não
  borrar a coluna da borda. A aurora entorta bem mais nas
  bordas e texto/ícones seguem legíveis (são desenhados por
  cima do vidro). Sem emojis; resto do sistema segue sem
  distorção. Só local, nada enviado pro GitHub/Drive.

- **Spotlight com o DOBRO da distorção** (foto 18:48,
  2026-12-17, pedido do Gustavo das 18:44 "Deixa com o dobro da
  intensidade", escopo só no Spotlight): refração de borda da
  pílula e do cartão dobrada em relação à versão das 18:42 —
  deslocamento no aro de 17px pra 34px com alcance maior
  (10→18), filete claro do aro e reflexo diagonal reforçados
  junto. A aurora entorta bem mais nas bordas e texto/ícones
  seguem legíveis (são desenhados por cima do vidro). Sem
  emojis; resto do sistema segue sem distorção. Só local, nada
  enviado pro GitHub/Drive.

- **Spotlight em vidro líquido COM distorção** (foto 18:42,
  2026-12-17, pedidos do Gustavo das 18:29 "Spot light tá
  estranho" + "Deixa em vidro líquido com distorção", escopo só
  no Spotlight): pílula "Busque ou pergunte" SEPARADA acima do
  cartão, escura translúcida com microfone desenhado; cartão de
  vidro líquido translúcido de verdade — captura o fundo real
  atrás da janela, desfoca, tinge e desloca os pixels perto do
  aro, então a aurora aparece e entorta nas bordas igual à
  referência do iOS, com filete claro no aro e reflexo diagonal
  suave (nada de cinza chapado). Ícones em tiles squircle
  uniformes do mesmo tamanho com nome embaixo (glifo vazado do
  Spotify/Canva preenchido com contraste pra não sumir), sem
  caixa de seleção no estado vazio, respiro generoso e "Atalhos
  de Apps" com linhas espaçadas e ícone de ação desenhado à
  direita. Busca conferida digitando "re": Relógio selecionado
  e legível sobre o vidro, arquivos e ação do Muse idem. Sem
  emojis; resto do sistema segue sem distorção. Só local, nada
  enviado pro GitHub/Drive.

- **Sem emojis + Spotlight estilo iOS** (fotos 18:22/18:24,
  2026-12-17, pedidos do Gustavo "Tira os emojis" e "Meche no
  Spotlight, deixa mais ou menos assim" com foto de referência):
  as pastas da sidebar do Notas viraram contorno delicado âmbar
  (o amarelo chapado lia como emoji), lupa da busca desenhada
  (Notas/Ajustes), prévia da lista sem caixinha, "Salvo" sem
  símbolo e menu Mover com "(atual)" em texto. Spotlight e Ilha
  varridos: nota musical, aro, seta de retorno e microfones
  desenhados no Canvas, glifos mortos da Ilha removidos.
  Spotlight refeito no estilo da referência: pílula escura
  translúcida "Busque ou pergunte" com cursor no começo e
  microfone desenhado à direita, cartão de vidro escuro bem
  arredondado, fileira de ícones GRANDES originais (YouTube,
  Spotify, Canva, Notas) com nome embaixo e seção "Atalhos de
  Apps" (Pedir ao Muse com lupa-estrela desenhada, Ditar e
  enviar com microfone desenhado). Busca/agente seguem
  funcionando (conferido digitando "re": Relógio selecionado,
  arquivos e ação do Muse legíveis no escuro). Sem distorção.
  Só local, nada enviado pro GitHub/Drive.

- **Notas com tipografia e caixinhas de verdade** (foto 18:15,
  2026-12-17): editor com corpo 15 e título 27, respiro lateral
  maior e linhas com mais ar; a caixinha da lista de verificação
  ficou maior e na cor das Notas (aberta cinza clara, feita âmbar,
  igual ao círculo do macOS) em vez do glifo miúdo preto. O
  "Salvo ✓" saiu da barra de ferramentas (quando aparecia,
  empurrava B/I/U/Lista) e foi pro rodapé, à esquerda da
  contagem; B/I/U agrupados e ações da direita com respiro
  menor. Reticências da lista voltam à palavra inteira (nada de
  "Ideias pro Computador R..."), seleção mais delicada
  (raio 14) e linhas mais altas. Na foto: mesma nota fixada,
  relógio real 18:18. Só local, nada enviado pro GitHub/Drive.

- **Ilha Dinâmica mais larga, ícones desenhados** (foto 18:00,
  2026-12-17): expandida 392×92 → 452×96 (o título cortava em
  "Encomendas da Ar..." com vazio embaixo; agora respira igual
  à Live Activity da Apple), título/subtítulo 16/13, capa com
  degrade de verdade (claro em cima, escuro embaixo) e ícone
  desenhado no Canvas pra cada tipo (notas de música, sino,
  relógio, AirDrop, seta, estrela, lua, bateria) no lugar do
  glifo de fonte miúdo. Reticências não deixam mais fragmento
  feio ("Te...", "l..."): voltam à palavra inteira. Barrinhas
  mais grossas/altas alinhadas à direita, borda delicada um
  tom mais visível; fechada segue pílula preta sem câmera e
  sem relógio. Na foto: mesma música, relógio real 18:07.
  Só local, nada enviado pro GitHub/Drive.
- **Ilha Dinâmica com visual de verdade** (foto 17:15,
  2026-12-17): expandida ela ficou mais larga e alta
  (392×92, antes 340×82 apertando o título) e com cantos
  de squircle (raio 36 interpolado na expansão), igual à
  Ilha do iPhone — antes o raio acompanhava a altura e ela
  virava uma cápsula comprida de pontas em semicírculo. O
  círculo genérico virou capa quadrada bem arredondada com
  degrade suave da cor, título/subtítulo ganharam tamanho
  e respiro (15/12), as barrinhas de música ficaram
  maiores e alinhadas à direita, título sem subtítulo
  centra na altura e a expandida ganhou borda delicada pra
  separar do papel de parede escuro (fechada segue pílula
  preta pura, sem câmera e sem relógio). A primeira foto
  saiu com rastro pontilhado da borda no canto — corrigido
  remapeando uma vez quando a expansão para, igual ao
  Spotlight, e recapturada. Na foto: mesma música da foto
  das 16:30, relógio real 17:24. Só local, nada enviado
  pro GitHub/Drive.
- **Spotlight com cantos de verdade** (foto 17:00,
  2026-12-17): o cartão lateral agora tem os 4 cantos
  recortados de verdade (raio 34) com sombra flutuante atrás,
  igual às janelas — na foto das 16:05 os cantos de baixo
  saíam quadrados porque, sem compositor, a máscara nova não
  apagava o canto já pintado; agora ele remapeia uma vez
  quando deslizar/redimensionar para. Seleção ganhou borda
  delicada, cabeçalhos alinharam com a borda dos ícones,
  lupa e botão × da pílula ficaram legíveis e título ou
  subtítulo comprido vira reticências medidas na fonte em
  vez de cortar na borda. Na foto: "re" com o Relógio
  selecionado, relógio real 17:09. Só local, nada enviado
  pro GitHub/Drive.
- **Semáforo das janelas igual ao MacBook** (foto 16:45,
  2026-12-17): os símbolos ×/−/+ agora aparecem no tom
  escuro da própria cor de cada botão (antes era um marrom
  só pros três), botão sem ação fica cinza igual ao macOS
  (ex.: diálogo só com fechar), apertar escurece o botão
  antes de agir e o clique vale também em cima do símbolo.
  Vale pra todas as janelas que usam `macbook.semaforo`.
  Na foto: mouse sobre o semáforo dos Lembretes com os
  símbolos visíveis, relógio real 16:52. Só local, nada
  enviado pro GitHub/Drive.
- **Ilha Dinâmica com texto de verdade** (foto 16:30,
  2026-12-17): título e texto da Ilha expandida agora
  encurtam com reticências medindo a fonte (busca binária,
  poucas medições por quadro), sem cortar seco no meio da
  palavra e sem passar por baixo das barrinhas de música
  nem do % do progresso; e as barrinhas de música dançam
  de verdade (~8 quadros/s — antes ficavam congeladas,
  porque o redesenho só vinha com mudança de tamanho).
  Fechada continua a pílula preta menor, sem câmera e sem
  relógio. Na foto: música de título comprido virando
  "Encomendas da..." com as barrinhas livres, relógio real
  16:45. Só local, nada enviado pro GitHub/Drive.
- **Dock ganha Lixeira no fim** (foto 16:15,
  2026-12-17): igual ao MacBook, a Dock aberta na tela
  inicial agora termina com a Lixeira (cesto de arame
  cinza, ícone próprio em `gerar-icones-v9.py`); clicar
  abre os Arquivos já dentro da Lixeira
  (`apps_v9.py arquivos lixeira`). O docklet nativo do
  Plank foi testado e descartado: sem gvfs (que o
  instalador não traz) ele fica invisível. A Galeria
  também ficou fixa na Dock — antes ela só aparecia por
  um launcher solto e sumia se o visual fosse reaplicado.
  Na foto: mouse sobre a Lixeira mostrando o nome,
  relógio real 16:27. Só local, nada enviado pro
  GitHub/Drive.
- **Busca do Spotlight ordenada** (foto 16:00,
  2026-12-17): dentro de cada grupo (Aplicativos, Meus
  Atalhos, Meus Apps, Launcher e Arquivos), o melhor
  casamento vem primeiro — nome começando, depois palavra
  do nome, depois trecho no meio — com a mesma régua da
  Biblioteca (`_nivel_busca`). Buscar "re" agora põe o
  Relógio selecionado na frente de Lembretes/Firefox, então
  o Enter abre o Relógio em vez do primeiro da lista
  interna. Na foto: "re" no Spotlight lateral, relógio
  real 16:05. Só local, nada enviado pro GitHub/Drive.
- **Busca da Biblioteca ordenada** (foto 15:45,
  2026-12-17): melhor casamento primeiro (nome começando,
  depois palavra do nome, depois trecho no meio) e a
  categoria só conta no começo de palavra — buscar "ca"
  não traz mais Telefone/Gmail só porque a categoria
  "Social" contém "ca". Título mostra a contagem
  ("Resultados · 4 aplicativos"), a pílula ganhou o botão
  × de limpar igual ao da Apple e o rodapé da busca mostra
  "Enter abre o primeiro resultado · Esc limpa a busca".
  Na foto: "ca" com Calculadora, Calendário, Câmera e
  Canva, relógio real 15:50. Só local, nada enviado pro
  GitHub/Drive.
- **Busca dos Ajustes abre com Enter** (foto 15:30,
  2026-12-17): Enter na busca abre a melhor seção encontrada
  (título ganha de descrição), busca sem resultado mostra
  "Nenhum ajuste encontrado" na lateral em vez de vazio, e a
  descrição só casa no começo de palavra — buscar "ilha" não
  traz mais o Wi-Fi ("compartilhada"). Na foto: "ilha" +
  Enter abriu a Ilha Dinâmica, relógio real 15:35. Só local,
  nada enviado pro GitHub/Drive.
- **Calculadora ganha modo científico** (foto 15:15,
  2026-12-17): botão "√x" no topo (ou Ctrl+2, igual ao
  Cmd+2 do MacBook; Ctrl+1 volta) abre a coluna
  π/x²/x³/√x/1/x alinhada com a grade, tudo funcionando
  de verdade e entrando no histórico; raiz de negativo e
  1/0 mostram erro e digitar número depois começa conta
  nova. Na foto: √(144) = 12, relógio real 15:25. Só
  local, nada enviado pro GitHub/Drive.
- **Notas ganham lista de verificação** (foto 15:00,
  2026-12-17): botão "Lista" na toolbar (ou Ctrl+Shift+L)
  transforma a linha do cursor — ou as selecionadas — em
  item ☐, igual às Notas do macOS; apertar de novo marca
  ☑ e o item feito fica cinza e riscado, e a terceira vez
  tira o marcador. Clicar direto na caixinha também
  alterna. Na foto: encomendas da Art & Tech com dois
  itens feitos riscados, relógio real 15:04. Só local,
  nada enviado pro GitHub/Drive.

## v10.11 — 2026-12-17 (publicada no GitHub)

Aprovada pelo Gustavo em 2026-12-17 ("sobe essa versão aí pro
GitHub... só deixa arredondado"). Junta tudo que estava local
desde a v10.8 publicada: a v10.9 e a v10.10 (que nunca foram
publicadas sozinhas) mais os polimentos de 2026-12-17.

- **Cantos arredondados** nas janelas, na Dock e na Ilha
  Dinâmica, no visual de antes da reforma que ele aprovou:
  sem distorção Liquid Glass, sem iniciais antes dos menus,
  sem emojis nos menus, Ilha preta sem câmera/relógio e sem
  faixa branca no topo.
- **Arquivos igual ao Finder** (polimentos de 2026-12-17):
  vista em ícones e lista, prévia/Visualização Rápida,
  informações, copiar/recortar/mover, comprimir,
  Lixeira/recolocar, mostrar ocultos, ir para a pasta,
  digitar o nome pra selecionar, copiar caminho, opções de
  exibição e ícones próprios por tipo de arquivo (detalhe
  item a item na seção v10.10 abaixo).
- **Instalador do primeiro boot com porcentagem** (`utm-se/`):
  porcentagem grande desde o começo no UTM SE e pacotes
  pesados opcionais dentro da tela bonita, sem a tela preta
  sem porcentagem das versões anteriores.
- Entra também tudo das seções v10.10 e v10.9 abaixo:
  Atalhos igual ao iPhone, Muft Playground, Biblioteca em
  tela cheia, Foco igual ao da Apple e criar atalhos de
  verdade (inclusive pelo agente).

## v10.10 (entrou na v10.11) — 2026-12-16

- **Arquivos reconhece pacote Unity nos ícones** (foto 14:45,
  2026-12-17): na vista em ícones, pacote `.unitypackage`
  mostra o quadrado escuro com o cubo branco em arame e a
  setinha verde de importar, diferente do zíper do `.zip`.
  A coluna Tipo, as Informações e a Visualização Rápida
  também ganharam "Pacote Unity", e nome com extensão
  comprida agora quebra no ponto em duas linhas
  ("pes27-unity." / "unitypackage") sem a pílula azul
  cortar. Na foto: pes27-unity.unitypackage selecionado,
  relógio real 14:48.

- **Arquivos reconhece jogo de emulador nos ícones** (foto
  14:30, 2026-12-17): ROM `.nes`/`.smc`/`.sfc`/`.gba`/`.gb`/
  `.gbc` mostra o cartucho cinza com rótulo verde na vista
  em ícones, com o tipo do console na coluna Tipo, nas
  Informações e na Visualização Rápida. Na foto:
  futebol-retro.nes selecionado, relógio real 14:32.

- **Arquivos reconhece desenho de corte nos ícones** (foto
  14:15, 2026-12-17): desenho `.dxf`/`.dwg` mostra a folha
  com o contorno tracejado vermelho de corte e o furinho
  da argola na vista em ícones, com "Desenho de corte DXF"/
  "Desenho CAD DWG" na coluna Tipo, nas Informações e na
  Visualização Rápida. Na foto: molde-chaveiro.dxf
  selecionado, relógio real 14:16.

- **Arquivos reconhece modelo STEP nos ícones** (foto 14:00,
  2026-12-17): na vista em ícones, modelo CAD `.step`/`.stp`
  mostra o cubo verde com as linhas de medida laranjas de
  desenho técnico (setinhas nas pontas), diferente dos
  cantinhos de AR do `.usdz` e do anel do `.glb`. A coluna
  Tipo, as Informações e a Visualização Rápida também
  ganharam "Modelo CAD STEP". Na foto: jogador-pes27.step
  selecionado, relógio real 14:02.

- **Arquivos reconhece modelo FBX nos ícones** (foto 13:15,
  2026-12-17): na vista em ícones, modelo `.fbx` mostra o
  cubo verde com o esqueleto amarelo de ossos e
  articulações (o FBX guarda animação, tipo personagem de
  jogo), diferente da grade do `.obj` e dos triangulinhos
  do `.stl`. A coluna Tipo, as Informações e a
  Visualização Rápida também ganharam "Modelo 3D FBX".
  Na foto: jogador-pes27.fbx selecionado, relógio real
  13:18.

- **Arquivos reconhece modelo OBJ nos ícones** (foto 13:00,
  2026-12-17): na vista em ícones, modelo `.obj` mostra o
  cubo verde com a grade da malha e bolinhas nos vértices,
  diferente do `.stl` de triangulinhos e do `.3mf` colorido.
  A coluna Tipo, as Informações e a Visualização Rápida
  também ganharam "Modelo 3D OBJ". Na foto:
  modelo-chaveiro.obj selecionado, relógio real 13:02.

- **Visual anterior restaurado** (2026-12-17, Gustavo: "Tira isso
  pq piorou kkkkk" + "Volta o visual de antes da reforma"): a
  reforma Apple/Liquid Glass com distorção foi revertida — sem
  lente/distorção, botões redondos brancos com sombra, seleção
  cinza na lateral, busca em pílula cinza, toolbar dos Arquivos
  com "Abrir em outra janela" e +, Notas com botões de texto
  (Nova/Duplicar/Fixar/Mover/Exportar/Apagar), lista alternada com
  seleção azul, dicas Ctrl+… de volta nos rodapés/laterais e
  scrollbar visível de novo. Funções mantidas: renomear (F2 ou
  botão direito no item), duplicar, atalhos de teclado e o agente
  criando atalho/lembrete/conta. Sem iniciais nos menus, sem
  emojis. Nada enviado pro GitHub/Drive sem o "pode".

- **Arquivos reconhece imagem de disco nos ícones** (foto
  11:30): na vista em ícones, imagem de disco (.dmg/.iso)
  mostra o disquinho prateado do Mac com luzinha verde e
  setinha azul de montar, em vez da folha genérica. A coluna
  Tipo, as Informações e a Visualização Rápida também ganharam
  "Imagem de disco". Na foto: instalador-mac.dmg selecionado.

- **Arquivos reconhece programa do Windows nos ícones**
  (foto 10:45): na vista em ícones, programa/instalador
  (.exe/.msi) mostra a janelinha azul de app, pra reconhecer
  o .exe de longe em vez da folha genérica de documento.
  A coluna Tipo também ganhou "Instalador Windows" pro
  .msi. Na foto: programa-art-tech.exe selecionado.
- **Arquivos reconhece documento de texto rico nos ícones**
  (foto 10:30): na vista em ícones, documento
  (.docx/.doc/.pages/.odt/.rtf) mostra a folha com faixa azul
  e linhas de texto, igual ao Pages/Word do MacBook, em vez
  da folha genérica — diferente do .txt, que mostra as
  primeiras linhas de verdade. A coluna Tipo também ganhou
  os nomes (Documento Word/Pages, Texto Formatado). Na foto:
  contrato-art-tech.docx selecionado com a faixa azul,
  relógio real 10:32.
- **Arquivos reconhece fonte nos ícones** (foto 10:15): na
  vista em ícones, fonte (.ttf/.otf/.woff/.woff2) mostra o
  "Aa" grande na folha, igual ao Catálogo de Fontes do
  MacBook. Na foto: fonte-art-tech.ttf selecionado.
- **Arquivos reconhece apresentação nos ícones** (foto
  10:00): apresentação (.pptx/.ppt/.key/.odp) mostra o slide
  laranja com gráfico, igual ao Keynote do MacBook.
- **Arquivos reconhece planilha nos ícones** (foto 09:45):
  planilha (.xlsx/.xls/.csv/.ods/.numbers) mostra a grade de
  células com cabeçalho verde, igual ao Numbers do MacBook.
- **Arquivos reconhece código nos ícones** (foto 09:30):
  código (.py/.js/.html/.css/.json/.sh) mostra a folha escura
  de editor com </> verde.
- **Arquivos reconhece PDF nos ícones** (foto 09:15): PDF
  mostra a folha com a faixa vermelha escrito PDF, igual ao
  Finder/Prévia do MacBook.
- **Arquivos reconhece vídeo e áudio nos ícones** (foto
  09:00): vídeo (.mp4/.mov/.mkv/.webm) mostra a telinha
  escura com play e áudio (.mp3/.wav/.m4a/.ogg) a nota
  musical branca no quadrado rosa, igual ao app Música.
- **Arquivos reconhece .zip e modelo 3D nos ícones** (foto
  08:45): na vista em ícones, arquivo compactado
  (.zip/.rar/.7z/.tar/.gz) mostra o zíper no meio da folha,
  igual ao Finder, e modelo de impressão (.stl/.3mf/.obj)
  mostra um cubo 3D verde, em vez da folha genérica igual a
  qualquer documento. Na foto: chaveiro-cassia.stl com o cubo
  verde selecionado e projeto-pes27.zip com o zíper, relógio
  real 08:47.
- **Arquivos mostra as primeiras linhas do texto** (foto
  08:30): na vista em ícones, .txt/.md mostra as primeiras
  linhas de verdade na página, igual ao Finder, em vez dos
  risquinhos genéricos. Na foto: projeto-pes27.txt selecionado
  com o começo do texto visível na miniatura.
- **Arquivos mostra a miniatura da imagem** (foto 08:15): na
  vista em ícones, imagem (PNG/JPG/GIF/BMP/WebP) mostra a
  miniatura da própria foto com bordinha branca, igual ao
  Finder do MacBook, em vez da folha genérica; imagem
  quebrada ou grande demais volta pra folha. Na foto:
  logo-art-tech.png com a miniatura do logo preto/verde,
  selecionado só com a pílula azul, relógio real 08:17.
- **Arquivos seleciona só com a pílula azul** (foto 08:00):
  na vista em ícones, a seleção perdeu o retângulo cinza
  atrás da célula inteira; só o nome ganha a pílula azul
  arredondada, igual ao Finder, e o ícone fica no branco.
  Na foto: projeto-pes27.txt selecionado, relógio real 08:02.
- **Arquivos quebra o nome em duas linhas** (foto 07:45):
  na vista em ícones, nome comprido quebra em até duas
  linhas embaixo do ícone (no hífen mais perto do meio)
  antes de truncar, igual ao Finder — logo-art-tech.png e
  orcamento-art-tech.txt aparecem inteiros, sem "....txt".
- **Arquivos anda na grade com ↑↓** (foto 07:15): na vista
  em ícones, ↑/↓ pulam uma linha inteira da grade, igual ao
  Finder (na lista continua item a item). Na foto: a seleção
  desceu de Imagens 3D pro item logo abaixo, na 2ª linha.
- **Arquivos com vista em ícones** (foto 07:00): Ctrl+1
  mostra a pasta em ícones grandes com o nome embaixo e
  Ctrl+2 volta pra lista, igual ao Cmd+1/Cmd+2 do Finder,
  com dica na lateral. Na foto: Documentos em ícones.
- **Arquivos com Opções de Exibição** (foto 06:45): Ctrl+J
  (Cmd+J espelha, igual ao Finder do MacBook) abre o painel
  pra ordenar por Nome, Data de Modificação, Tamanho ou Tipo
  sem mirar no cabeçalho da coluna — setas escolhem, Enter
  ordena e o painel fica aberto mostrando o ✓ e o sentido
  ("do maior pro menor", "de A a Z"); Enter na mesma opção
  inverte a ordem, clique na linha também aplica e Esc fecha.
  Dica nova no pé da lateral. Na foto: em Documentos, o
  painel ordenou por Tamanho e a lista ficou 3 KB, 2 KB,
  1 KB atrás, relógio real marcando 06:49.
- **Arquivos pula pra pasta favorita pelo teclado** (foto
  06:30): Ctrl+Shift+H/D/O/L vai direto pra Início, Área de
  Trabalho, Documentos e Downloads, igual ao Shift+Cmd+H/D/O/L
  (menu Ir) do Finder do MacBook, com dica nova no pé da
  lateral; a pasta entra no histórico, então Ctrl+[ volta, e
  digitando na busca o atalho continua sendo do campo. Na foto:
  Ctrl+Shift+L foi do Início pra Downloads e "pro" selecionou o
  projeto-pes27.zip, relógio real marcando 06:32.
- **Arquivos copia o caminho do item** (foto 06:00):
  Ctrl+Shift+C (Option+Cmd+C espelha, igual ao Finder do
  MacBook, e botão direito > **Copiar caminho**) copia o
  caminho inteiro do item selecionado como texto, pra colar
  onde quiser; o rodapé confirma mostrando o caminho com "~"
  no lugar da casa, e o item copiado/recortado antes sai da
  área de transferência, que passa a ser texto. Digitando na
  busca, o atalho continua sendo do campo. Dica nova no pé da
  lateral (dicas compactadas pra caber tudo). Na foto: "pro"
  selecionou o projeto-pes27.txt em Documentos e o rodapé
  mostrou "Caminho copiado: ~/Documents/projeto-pes27.txt",
  relógio real marcando 06:07.
- **Arquivos seleciona digitando o nome** (foto 05:45): digitar
  o começo do nome acende o item na lista, igual ao Finder do
  MacBook — vale pelo nome em português e sem acento, a
  sequência esquece depois de uma pausa e, se nenhum nome
  começar com ela, recomeça pela última letra. Digitando na
  busca ou num diálogo, as letras continuam sendo do campo, e
  Ctrl/Cmd/Alt não entram na sequência. Dica nova no pé da
  lateral (dicas compactadas pra caber tudo). Na foto: "doc"
  selecionou Documentos no Início, Enter abriu a pasta e "rot"
  selecionou o roteiro-video.txt, relógio real marcando 05:50.
- **Arquivos mostra/esconde os ocultos** (foto 05:15):
  Ctrl+Shift+. (Cmd+Shift+. espelha) mostra os arquivos ocultos
  (nome começando com ponto) apagadinhos na lista, igual ao
  Finder do MacBook, e apertando de novo esconde; o rodapé avisa
  o estado, tem dica nova no pé da lateral (dicas compactadas
  pra caber tudo) e, escondendo, a seleção sai do item oculto.
  Digitando na busca, o atalho continua sendo do campo. Na foto:
  em Documentos, .config-projeto e .notas-secretas.txt
  apareceram apagadinhos, relógio real marcando 05:18.
- **Arquivos copia e cola arquivo** (foto 04:45): Ctrl+C/Cmd+C
  copiam o item selecionado (o rodapé avisa "copiado") e
  Ctrl+V/Cmd+V colam na pasta aberta, igual ao Finder do
  MacBook — mesma pasta ou nome que já existe ganha " cópia"
  ("cópia 2", "3"…), pasta cola tudo dentro, a data é a de
  agora, o colado já fica selecionado e dá pra colar de novo em
  outra pasta; botão direito também tem **Copiar** e **Colar
  item**, com dica nova no pé da lateral. Na Lixeira não cola e
  pasta não cola dentro dela mesma; digitando na busca, Ctrl+C/
  Ctrl+V continuam sendo do campo. Na foto: Ctrl+C copiou o
  projeto-pes27.txt em Documentos e Ctrl+V colou em Downloads,
  selecionado, "Hoje às 04:48", relógio real marcando 04:48.
- **Prévia rápida com ←→ e Home/End** (foto 04:30): com a
  Visualização Rápida aberta, ←→ também trocam de item e
  Home/End pulam direto pro primeiro/último da pasta, igual ao
  Finder do MacBook, com a dica atualizada no pé do painel. Na
  foto: Espaço abriu a prévia do primeiro item de Documentos e
  End pulou pro roteiro-video.txt, "item 3 de 3", já selecionado
  atrás, com o relógio real marcando 04:32.
- **Prévia rápida mostra a posição** (foto 04:15): o cabeçalho
  da Visualização Rápida mostra "item 2 de 3", igual ao Finder,
  pra saber onde está ao trocar com as setas. Na foto: Espaço
  abriu a prévia do primeiro item de Documentos e ↓ trocou pro
  projeto-pes27.txt.
- **Prévia rápida troca de item com as setas** (foto 04:00): com a
  Visualização Rápida aberta, ↑↓ andam a seleção na lista e a
  prévia troca pro item novo sem fechar, igual ao Finder do
  MacBook (nas pontas fica onde está), com a dica atualizada no
  pé do painel. Na foto: Espaço abriu a prévia do primeiro item
  de Documentos e ↓ trocou pro projeto-pes27.txt, já selecionado
  atrás, com o relógio real marcando 04:02.
- **Arquivos com Visualização Rápida** (foto 03:45): Espaço (ou
  botão direito > **Visualização Rápida**) mostra a prévia do item
  selecionado igual ao Finder do MacBook, sem abrir o app — texto
  mostra o conteúdo, imagem mostra a foto, pasta e .zip listam o
  que tem dentro e o resto mostra tipo/tamanho/data; Espaço ou Esc
  fecha e Enter abre de verdade, com dica no pé da lateral. Na
  foto: a prévia do projeto-pes27.txt em Documentos, relógio real
  marcando 03:49.
- **Arquivos move pra Lixeira** (foto 02:45): Ctrl+Delete (ou
  Cmd+Delete, ou botão direito > **Mover para a Lixeira**) move o
  item selecionado pra Lixeira igual ao Finder do MacBook — não
  apaga de vez, vai pra `~/.local/share/Trash/files` com o
  `.trashinfo`, nome repetido ganha " 2", " 3"… e o próximo item
  já fica selecionado; a **Lixeira entrou na lateral** dos
  Favoritos (embaixo de Jogos) pra ver o que foi pra lá, e as
  pastas dos Favoritos não vão pra Lixeira. Na foto: o
  rascunho-apagar.txt de teste saiu de Documentos com
  Ctrl+Delete e apareceu dentro da Lixeira, selecionado, com o
  relógio real marcando 02:51.
- **Arquivos renomeia o item** (foto 02:30): F2 ou o menu **… >
  Renomear selecionado** abrem um diálogo limpo igual ao Finder do
  MacBook, com o nome já selecionado sem a extensão (troca o nome
  e mantém o .txt), Enter confirma, Esc cancela e nome vazio, com
  barra ou que já existe na pasta não renomeia nada. Na foto:
  projeto-pes27.txt virou pes27-ideias.txt em Documentos, já
  selecionado, com o relógio real marcando 02:33.
- **Arquivos duplica o item** (foto 02:15): Ctrl+D/Cmd+D duplicam
  o arquivo ou pasta selecionado na mesma pasta, igual ao Finder
  do MacBook — a cópia ganha " cópia" antes da extensão ("cópia
  2", "3"… se já existir), pasta copia tudo dentro, a data de
  modificação é a de agora e a cópia já fica selecionada, com
  dica no pé da lateral. Na foto: projeto-pes27.txt foi duplicado
  em Documentos e a cópia apareceu selecionada, "Hoje às 02:17".
- **Lembretes duplica o lembrete** (foto 02:00): Ctrl+D/Cmd+D
  duplicam o lembrete selecionado, pendente e com a data de
  agora, já selecionado, com dica no pé da lateral. Na foto: a
  busca "filamento" achou 1 e o Ctrl+D fez virar 2 resultados.
- **Notas duplica a nota** (foto 01:45): Ctrl+D/Cmd+D (e botão
  **Duplicar** novo na barra) duplicam a nota aberta igual ao
  MacBook — a cópia ganha " cópia" no título ("cópia 2", "3"…
  se já existir), fica na mesma pasta, sem fixar, com a data de
  agora, abre selecionada e a barra mostra "Duplicada ✓", com
  dica atualizada no pé da lateral. Na foto: a nota fixada foi
  duplicada e a cópia apareceu em "Hoje" às 01:47, selecionada.
- **Arquivos navega pelo teclado** (foto 01:30): Ctrl+↑/Cmd+↑
  sobe um nível, Ctrl+[/Ctrl+] (e Cmd+[/Cmd+]) voltam e avançam
  no histórico, Ctrl+O abre o selecionado e Ctrl+Shift+N/
  Cmd+Shift+N criam pasta nova — os atalhos do Finder do
  MacBook, com dica atualizada no pé da lateral. Na foto: entrou
  em Documentos pelo teclado, Ctrl+↑ subiu pro Início, Ctrl+[
  voltou e Ctrl+Shift+N criou a "Nova pasta" selecionada.
- **Calculadora copia e cola** (foto 01:15): Ctrl+C/Cmd+C copia
  o resultado do visor (formatado pt-BR, com "Copiado:" no visor
  de cima) e Ctrl+V/Cmd+V cola um número da área de transferência
  direto pro visor ("Colado"), pronto pra continuar a conta —
  aceita 1.234,56, 1234,56, 1234.56 e 1.234 de milhar, igual à
  Calculadora do MacBook, com dica no rodapé. De quebra, o botão
  de limpar agora volta de **C** pra **AC** quando o visor já
  está em 0 (antes ficava C pra sempre depois de uma conta, e o
  AC nunca limpava a expressão).
- **Terminal com Tab** (foto 01:00): Tab autocompleta o caminho
  sendo digitado, como no Terminal do macOS — completa até onde
  der, põe "/" no fim de pasta e, se houver mais de uma opção sem
  avanço, lista as opções e redesenha o prompt com o comando
  intacto.
- **Busca do Launcher** (foto 00:45): pílula de busca nova no topo
  dos seus ícones personalizados — digitar filtra pelo nome (sem
  acento), Ctrl+F/Cmd+F vai direto pra ela (selecionando o texto
  que já estiver lá), Esc limpa e o placeholder "Buscar" volta na
  hora, cinza, devolvendo o foco pra grade; só fecha com a busca
  já vazia. Setas/PageUp/PageDown/Home/End andam só pelos ícones
  filtrados e, digitando, ←/→/Home/End continuam movendo o cursor
  do texto — igual ao Launchpad do MacBook e à Biblioteca.

- **Busca da Biblioteca pelo teclado** (foto 00:30): Ctrl+F/Cmd+F
  vai direto pra busca (selecionando o texto que já estiver lá),
  Esc limpa sem fechar e a dica no rodapé mostra o atalho — igual
  à App Library do MacBook e ao que Notas/Arquivos/Ajustes/Atalhos
  já tinham.

- **Busca do Atalhos pelo teclado** (foto 00:15): Ctrl+F/Cmd+F vai
  direto pra busca (selecionando o texto que já estiver lá), Esc
  limpa e o placeholder "Buscar" volta na hora, cinza, devolvendo
  o foco pra grade pras setas voltarem a andar pelos cartões, com
  dica embaixo da pílula de busca — igual ao Atalhos do MacBook e
  ao que Notas/Arquivos/Ajustes já tinham.

- **Busca da Galeria pelo teclado** (foto 22:45): Ctrl+F/Cmd+F vai
  direto pra busca (selecionando o texto que já estiver lá), Esc
  limpa e o placeholder "Buscar" volta na hora, cinza; setas
  digitando não andam pela grade e, depois do Esc, voltam a andar
  pelas fotos, com dica no pé da barra lateral — igual ao Fotos
  do MacBook e ao que Notas/Arquivos/Clima já tinham.

- **Calendário pelo teclado** (foto 23:00): Ctrl+N/Cmd+N vai direto
  pro campo de novo evento (selecionando o texto que já estiver
  lá), Esc limpa e o placeholder volta na hora, cinza, devolvendo
  o foco pra grade pras setas voltarem a andar pelos dias, com
  dica no rodapé — igual ao Calendário do MacBook e ao que
  Notas/Lembretes já tinham.

- **Notas pelo teclado** (foto 22:15): Ctrl+F/Cmd+F vai direto pra
  busca (selecionando o texto que já estiver lá), Esc limpa e o
  placeholder "Buscar" volta na hora, cinza, sem fechar nada;
  Ctrl+N/Cmd+N cria nota nova, com dica no pé da barra lateral —
  igual às Notas do MacBook e ao que Lembretes/Arquivos já tinham.

- **Instalação com porcentagem, sem agonia** (reclamação do Gustavo
  22:12, meia hora em "status: running" no UTM SE sem saber quanto
  faltava — com razão): o primeiro boot não instala mais
  xfce4/xfce4-goodies/xorg/lightdm (o `xorg` puxava driver AMD/
  Radeon/Nouveau/Vesa/fbdev/ATI/QXL/VMware, aspell, canberra...) nem
  a segunda leva do setup.sh (RetroArch, Falkon, temas) antes da
  tela bonita. Novo `utm-se/`: instalador mínimo (X enxuto com
  modesetting pro virtio-ramfb, Openbox, Dock, Tk/PIL, Noto) com
  **porcentagem grande na tela preta desde o primeiro segundo**
  (`progresso_console.py`), barra, etapa em português simples e
  tempo decorrido real — % de verdade via `APT::Status-Fd` e pelo
  tamanho do download dos apps. Extras pesados viram opcionais já
  dentro da tela bonita (`apps/instalar_opcionais.py` +
  `apps/tela_instalacao.py`, mesma tela de % sobre a aurora).
  `setup.sh` padrão agora é leve (só configura); `--pesados` é o
  comportamento antigo. `utm-se/gerar-user-data.py` gera o
  user-data/seed.iso do próximo pacote. Não mexe na instalação
  atual dele; nada enviado pro GitHub/Drive sem o "pode".

- **Tela de Início com ícones arrastáveis** (pedido do Gustavo por
  voz, 21:41, pro vídeo de uso completo): novo `apps/tela_inicial.py`
  com ícones originais sobre a aurora — clique abre, arrastar move e
  a posição fica salva (`tela-inicial.json`), soltar sobre a Dock
  fixa lá, botão direito remove. Na **Biblioteca**, arrastar um
  ícone pra baixo ("Solte para pôr na Tela de Início") põe ele na
  tela de início de verdade e fecha a Biblioteca pra mostrar.

- **Lembretes pelo teclado** (foto 21:45): Ctrl+F vai pra busca e
  Ctrl+N pro campo de novo lembrete (o ⌘F/⌘N do MacBook), com dica
  na barra lateral; Esc na busca limpa e o placeholder "Buscar"
  volta na hora, cinza, sem fechar nada.

- **Menus sem iniciais** (pedido do Gustavo: "Tire essas iniciais
  antes dos menus"): barras laterais de Notas, Arquivos, Galeria,
  Lembretes e Ajustes mostram só o nome limpo com seleção
  arredondada, sem letra nem bolinha com inicial; no Arquivos a
  palavra "Pasta" antes do nome virou ícone de pasta desenhado;
  Biblioteca (Meus Apps/Meus Atalhos), Launcher, Atalhos e Muft
  trocam a inicial por símbolo desenhado (play, </>).

Pedido do Gustavo por voz: "O app de atalhos tá horroroso, faz o
app de atalhos mais parecido com o do iPhone, mais puxado do iPhone
e deixa o agente criar atalhos também."

- **Atalhos igual ao do iPhone** (`apps/atalhos_usuario.py`
  refeito): **Meus Atalhos** em grade de cartões coloridos
  arredondados (cor viva, ícone desenhado branco sem emoji, nome,
  play no canto, tocar no cartão roda, "..." edita), busca em
  pílula no topo, botão **+** pra criar e abas embaixo
  **Meus Atalhos / Galeria / Automação** estilo iOS.
- **Galeria**: sugestões prontas (Hora de Estudar, Modo Jogo, Boa
  Noite, Organizar Downloads, Novo Projeto PES27…) pra adicionar
  com um toque.
- **Automação**: rodar um atalho todo dia num horário, com
  liga/desliga, rodar agora e apagar. Vale com o app Atalhos
  aberto ou por `atalhos_usuario.py automacoes verificar`.
- **Editor de blocos igual ao iPhone**: ações empilhadas
  arredondadas coloridas por categoria, **Adicionar ação** pela
  busca/lista, arrastar pela alça (ou Subir/Descer), tocar no bloco
  edita o parâmetro, cor e ícone escolhíveis, play roda mostrando
  os passos executando um por um (apagar/instalar/enviar continua
  pedindo confirmação).
- **O agente cria atalhos também** (Spotlight e Skydive): "cria um
  atalho chamado Estudar que liga o Foco Estudo e abre as Notas"
  cria de verdade no mesmo `atalhos-usuario.json`, o cartão aparece
  na grade sozinho com o selo "criado pelo Muse" e pode ir pra
  Dock/Launcher se pedir. As ações do atalho não executam na
  criação, só quando tocar no play.
- Ações, persistência e exportação de antes mantidas, sem segredos.
- **Muft Playground** (pedido do Gustavo: "Cria um playground q
  ensina a programar uma linguagem própria de programação para
  criar os próprios apps, o muft"): linguagem **Muft** em português
  simples (`apps/muft.py`, interpretador de verdade com erros
  amigáveis apontando a linha e sem comando perigoso — app Muft só
  desenha a própria tela) e app estilo Swift Playgrounds
  (`apps/muft_playground.py` + `apps/muft_conteudo.py`): 7 lições
  passo a passo (texto, botões, variáveis, condições, repetição e
  listas, campo e telas, crie seu app) com missão e conferência
  automática, editor com cores, prévia ao vivo em celular
  redondinho, exemplos prontos (Contador, Quiz de Futebol, Jogo de
  Clicar, Minhas Notas), projetos salvos e **Exportar app** pra
  Biblioteca (grupo Meus Apps), Launcher e Dock como app de
  verdade. Spotlight acha o Playground e os apps criados; o agente
  entende "cria um app no Muft..." e "abre o Muft".
- **Spotlight pelo teclado**: **PageUp/PageDown** pulam uma página
  de resultados e **Home/End** vão pro primeiro/último resultado
  quando não há texto digitado (digitando, continuam movendo o
  cursor), igual ao Spotlight do MacBook; apagar com o campo vazio
  não come mais as letras do placeholder "Buscar".
- **Galeria pelo teclado**: as setas andam pela grade de fotos
  (←/→ uma foto, ↑/↓ uma fileira) com anel azul na selecionada,
  **Home/End** vão pra primeira/última e **Enter** amplia, igual
  ao Fotos do MacBook; digitando na busca, a seta continua
  movendo o cursor do texto.
- **Relógio pelo teclado**: **←/→** andam pelas abas
  Mundial/Cronômetro/Timer com o deslize do controle segmentado
  (parando nas pontas), **Home/End** vão pra primeira/última aba,
  **Espaço** inicia/pausa o Cronômetro ou o Timer da aba atual e
  **L** marca volta, igual ao Relógio do MacBook. O botão do Timer
  agora mostra **Pausar/Continuar** como o do Cronômetro (antes
  ficava sempre "Iniciar").
- **Câmera pelo teclado**: **←/→** trocam Foto/Vídeo no controle
  segmentado (parando nas pontas) e **Espaço/Enter** acionam o
  botão de captura, igual aos apps de câmera da Apple. Sem câmera,
  a captura continua avisando honestamente que nada foi capturado.
- **Traduzir pelo teclado**: **Ctrl+T** troca os idiomas (os textos
  trocam de lado junto, igual ao botão ⇄) e **Ctrl+Enter** traduz
  agora, sem esperar a tradução automática enquanto digita, igual
  ao Tradução do MacBook.
- **Clima pelo teclado**: **Home/End** vão pro primeiro/último dia
  da previsão de 5 dias (↑/↓ já andavam dia a dia), com a dica no
  rodapé da janela; digitando a cidade, Home/End continuam movendo
  o cursor do texto, igual ao Tempo do MacBook.
- **Arquivos pelo teclado**: **Home/End** vão pro primeiro/último
  item da lista e **PageUp/PageDown** pulam uma página, igual ao
  Finder do MacBook; digitando na busca, as teclas continuam sendo
  do campo.
- **Notas pelo teclado**: **Home/End** vão pra primeira/última nota
  da lista e **PageUp/PageDown** pulam uma página de notas, com a
  lista rolando pra manter a selecionada visível, igual às Notas do
  MacBook; dentro do editor ou da busca, as teclas continuam
  movendo o cursor do texto.
- **Lembretes pelo teclado**: **PageUp/PageDown** pulam uma página
  da lista e **Home/End** vão pro primeiro/último lembrete, com a
  lista rolando pra manter o selecionado visível, igual aos
  Lembretes do MacBook; digitando na busca ou no campo de novo
  lembrete, as teclas continuam sendo do texto. Lembrete longo
  agora encurta com reticências sem empurrar **Apagar**/nome da
  lista pra fora da linha.
- **Ajustes pelo teclado**: **PageUp/PageDown** pulam uma página de
  seções da barra lateral e **Home/End** vão pra primeira/última
  seção, com a lateral rolando pra manter a escolhida visível,
  igual aos Ajustes do MacBook; digitando na busca, Home/End
  continuam movendo o cursor do texto.
- **Atalhos pelo teclado**: as setas andam pela grade de cartões
  de **Meus Atalhos** (←/→ um cartão, ↑/↓ uma fileira),
  **PageUp/PageDown** pulam três fileiras e **Home/End** vão pro
  primeiro/último cartão, com anel azul no selecionado e a grade
  rolando pra manter ele visível; **Enter** roda o selecionado e
  **Espaço** abre o editor dele, igual ao Atalhos do MacBook;
  digitando na busca, as teclas continuam sendo do texto.
- **Muft Playground pelo teclado**: **Ctrl+Enter** executa o
  código, **Ctrl+S** salva o projeto e **Ctrl+Shift+Enter**
  verifica a missão, sem tirar a mão do teclado, igual ao Swift
  Playgrounds do MacBook; no editor, **Tab** indenta quatro
  espaços e **Shift+Tab** volta a indentação, com a dica dos
  atalhos embaixo do editor.
- **Terminal pelo teclado**: **Ctrl+A/Ctrl+E** vão pro início/fim
  do comando, **Ctrl+U** apaga a linha, **Ctrl+K** apaga até o
  fim, **Ctrl+W** apaga a palavra anterior e **Ctrl+C** cancela a
  linha (ou interrompe o comando rodando) mostrando **^C**, igual
  ao Terminal do MacBook; os atalhos mexem só no comando sendo
  digitado, nunca no prompt nem no que já rodou.
- **Launcher pelo teclado**: **PageUp/PageDown** pulam uma página
  da grade de ícones personalizados (três fileiras de seis),
  parando no primeiro/último ícone quando a página passa da
  borda, igual ao Launchpad do MacBook; a dica aparece no
  subtítulo da janela.
- **Biblioteca pelo teclado**: **PageUp/PageDown** pulam uma
  página da grade (três fileiras) e **Home/End** vão pro
  primeiro/último ícone, parando nas pontas, igual à App Library
  do MacBook; digitando na busca, Home/End continuam movendo o
  cursor do texto, e a dica aparece no rodapé da tela cheia.

## v10.9 (entrou na v10.11) — 2026-12-16

Pedidos do Gustavo: "A biblioteca não é uma janela, ponha os
recursos de foco e configura pra eu poder criar atalhos".

- **Biblioteca em tela cheia, não é janela**: sem moldura, sem
  semáforo, sem barra de título, tela toda sobre a aurora
  desfocada, busca em pílula no topo, categorias em cartões de
  vidro com ícones originais. Esc, pílula Fechar ou tocar fora dos
  cartões fecha; tocar num ícone abre o app e fecha a Biblioteca.
  Atalhos criados por ele aparecem em **Meus Atalhos**.
- **Foco igual ao da Apple** (`apps/foco.py`): Não Perturbe,
  Trabalho, Pessoal, Sono, Estudo e Jogo, ícone desenhado sem
  emoji e cor por modo, criar/editar/apagar modo, horário
  automático por modo, painel rápido pela barra de menus e pela
  Central de Controle, tudo também em Ajustes > Foco. Efeito de
  verdade: com Foco ativo as notificações ficam **seguradas** (não
  aparecem) e ao desligar chega o **resumo**; a Ilha Dinâmica
  mostra a luazinha e o modo, a barra de menus mostra
  "Foco: <modo>".
- **Criar atalhos de verdade** (`apps/atalhos_usuario.py`): editor
  com nome, cor, tecla opcional e sequência de ações — abrir app,
  abrir site, criar nota/lembrete, mudar papel de parede,
  ligar/desligar Foco, falar texto, esperar, notificar e comando
  pro agente Muse (apagar/instalar/enviar pede confirmação).
  Salvar, executar com 1 toque, pôr no Launcher/Dock/Biblioteca,
  editar e apagar. Os atalhos dele entram na grade do app Atalhos
  e na busca do Spotlight.
- **Exportar configurações** leva `foco.json`,
  `atalhos-usuario.json` e `launcher.json` junto, sem segredos
  (Foco nunca viaja ligado).
- **Calendário**: as setas **←/→** andam um dia e **↑/↓** uma
  semana pelo mês (atravessando pro mês vizinho na borda), igual
  ao Calendário do MacBook; digitando um evento, a seta continua
  movendo o cursor do texto.

## v10.8 (polimento, entrou na v10.11) — 2026-12-16

- **Biblioteca de Aplicativos igual à App Library da Apple**: o
  Gustavo viu a foto e disse "Ele n tá parecendo apple". Refazida:
  painel flutuante de vidro sem moldura cinza, papel de parede
  aurora desfocado atrás, busca em pílula de vidro centralizada no
  topo (lupa + "Buscar"), categorias em cartões arredondados de
  vidro translúcido com ícones originais dentro (3 grandes + grade
  de mini ícones 2x2, como no iPad) e nome da categoria embaixo
  dentro do cartão. Tocar num ícone abre o app; tocar no cartão
  abre a categoria inteira (com pílula "‹ Biblioteca" pra voltar).
  Busca sem acento, setas + Enter e clique mantidos; sem emojis,
  sem gloss/reflexo retrô, semáforo discreto.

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
- **Ajustes**: as setas **↑/↓** sobem e descem pela barra lateral
  trocando de seção (respeitando o filtro da busca e rolando a
  lista pra seção ficar visível), igual aos Ajustes do MacBook;
  dentro de um campo de texto a seta continua movendo o cursor.
- **Biblioteca de Aplicativos**: as setas **←/→/↑/↓** andam pela
  grade acendendo o cartão selecionado (rolando pra ele ficar
  visível) e **Enter** abre o cartão aceso — na busca, sem mexer
  nas setas, continua abrindo o primeiro resultado, igual ao
  MacBook. E ela não abre mais vazia: o texto cinza "Buscar na
  biblioteca" era lido como busca e escondia todos os apps.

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
