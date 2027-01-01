# yt-pub-x3

[![yt-pub-x3](guia/assets/banner.jpg)](https://inematds.github.io/yt-pub-x3/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

O yt-pub-x3 é uma fila única de publicação para quem tem vários canais. Sua automação entrega um vídeo, uma foto ou um carrossel, e ele publica no YouTube e agenda nas redes pelo Metricool, nos horários de cada canal. Também corta lives em clipes para o YouTube. Um painel mostra, vídeo por vídeo, o que saiu, o que espera e o que precisa de você. Se um destino falhar, o outro continua. Roda num computador sempre ligado e pede alguém técnico ou uma IA de programação.

## 📖 Guia de uso

Guia completo: **https://inematds.github.io/yt-pub-x3/guia/**

## Peça para a sua IA analisar

```text
Leia o projeto yt-pub-x3 em https://github.com/inematds/yt-pub-x3 (o README explica tudo, inclusive a instalação).
Depois olhe como eu publico hoje e me responda em português simples:
1. Quais canais e redes eu tenho, e onde uma falha hoje derruba mais de um destino?
2. O que o yt-pub-x3 resolveria para mim, e o que ele não resolve?
3. O que preciso ter pronto (contas, logins, Metricool) e qual canal seria o melhor teste?
Não instale, não mude e não publique nada. Mostre o plano, comece em simulação e espere eu dizer sim.
```

**Estado:** v0.1.0, em teste. Passa nos testes com publicadores falsos, mas ainda não publicou em canal real. Os canais nascem desligados e, sem `X3_PUBLICAR=1`, tudo é simulação.

**Para quem é:** quem já opera canais com automações e tem alguém técnico ou uma IA de código. Foi feito para a operação INEMA e precisa de adaptação em outra máquina. Se você agenda posts à mão no Metricool, provavelmente não precisa dele.

## Quanto custa

O guia e o kit são gratuitos. Você precisa de um computador Linux sempre ligado e, para os textos, as capas e os cortes automáticos, de uma assinatura de IA. Para as redes, precisa de conta no Metricool. Confira os preços nos sites oficiais. No padrão, a IA não cobra por uso.

- **🧠 IA:** Escreve títulos e descrições, desenha capas e escolhe os trechos das lives. No padrão usa a assinatura do Codex e gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** Fila, horários, painel, avisos, corte do vídeo e transcrição rodam no seu computador, sem gastar o limite da IA.
- **🔌 Serviço externo:** YouTube: tem cota diária de uso. Metricool: confira o plano no site oficial. GitHub: hospeda a mídia das redes. API de IA paga vem desligada.

## O que vem no kit

Este kit serve para publicar em vários canais a partir de uma fila só, com cada destino separado: se o YouTube falhar, as redes seguem, e você vê no painel o que precisa de atenção. Para isso, você recebe:

**As peças principais**

- **[Fila de publicação](hub.py)**: publica um item por horário em cada destino do canal; começa em simulação, sem postar nada.
- **[Entrada de conteúdo](lib/entrada.py)**: confere vídeo, foto ou carrossel, recusa arquivo repetido ou inválido e põe o que passou na fila do canal.
- **[Painel no navegador](dashboard/server.py)**: mostra o que saiu, o que espera e o que deu erro; também muda horários e liga ou desliga cada destino.
- **[Corte de lives](lib/cortes.py)**: separa a live por assunto com ajuda de IA, corta os clipes e os coloca na fila do canal.
- **[Textos e capas por IA](lib/ia.py)**: pede ao Codex, a IA da OpenAI, os textos que faltam e a capa do vídeo deitado; usa programas à parte.
- **[Alerta de poucas visualizações](lib/vigia.py)**: confere as visualizações de cada post e avisa quando ficam baixas; vem desligado em todos os canais.
- **[Login do YouTube](lib/login.py)**: testa o acesso de cada canal ativo a cada 6 horas, avisa se venceu e deixa autorizar de novo pelo painel.

**O que vem junto**

- **[Ficha de canal](canais/_exemplo.yaml)**: serve de modelo para cada canal: horários, redes, cortes e capas; o canal nasce desligado.
- **[Comandos de terminal](yt-pub-x3)**: põe conteúdo na fila, mostra a situação dos canais e traz canais e clipes de um sistema antigo compatível.
- **[Avisos no Telegram](avisos.py)**: manda o link de cada vídeo publicado a quem está cadastrado no canal; precisa de um bot seu.
- **[Modelos de serviço](systemd/)**: mostra como deixar a fila, o painel e os avisos rodando sozinhos no Linux; os caminhos pedem ajuste.
- **[Testes automáticos](tests/test_x3.py)**: confere as regras da fila, das falhas e do painel com publicadores falsos, sem postar nada.

---

## Instalação técnica

Precisa de Linux, Python 3 com `PyYAML` e `cryptography`, `ffmpeg`/`ffprobe`, e `gh` para hospedar mídia do Metricool.

```bash
git clone https://github.com/inematds/yt-pub-x3 && cd yt-pub-x3
pip install -r requirements.txt
python3 -m unittest tests/test_x3.py
cp canais/_exemplo.yaml canais/meucanal.yaml   # ajuste os dados do canal
python3 hub.py --once                          # simulação
python3 dashboard/server.py 8090               # http://127.0.0.1:8090
```

`config_dir` guarda o login do YouTube: `.env` com `CLIENT_ID`, `CLIENT_SECRET` e `API_KEY`, `credentials.enc` e `.encryption_key`. Para criar: `GWS_CONFIG_DIR=<config_dir> scripts/yt-auth`. `importar-canais` só serve para quem já tem instâncias `yt-pub-livesN`. Depois de importar, `./yt-pub-x3 login copiar` dá a cada canal uma cópia própria em `~/.config/yt-pub-x3/youtube/<canal>/` (pastas 700, arquivos 600, fora do git) e aponta o `config_dir` para lá; a origem não é alterada.

**Conector do Metricool.** O publicador é um programa externo, indicado por `X3_METRICOOL_VIDEO` (padrão: `~/projetos/metricool-inematds/publicar.sh`). Ele recebe `<video> <legenda.txt> <repo-público>` e as variáveis `MARCA` e `REDES`. Saídas: `0` agendado (imprima `Metricool: <url>`), `2` formato recusado, outra = tentar de novo. Precisa ser idempotente. A mídia fica pública no repo de `X3_METRICOOL_REPO`, para o Metricool poder baixar: use um repo seu e leve isso em conta em conteúdo inédito. Foto e carrossel usam `scripts/metricool-imagens.sh`, que espera a mesma estrutura em `X3_METRICOOL_DIR`.

**Cortes.** `scripts/yt-clip` usa `yt-dlp`, `ffmpeg`, o motor de `scripts/ia.yaml` e `prompt_cortes.txt` no `config_dir`. Usa `fila-vaga` só se ele existir. Sem legenda no YouTube, transcreve com o Whisper do inemavox (`INEMAVOX_DIR`, padrão `~/projetos/inemavox`). Live em erro volta a ser cortada com `status='retentar'` na tabela `lives`. Para garantir vaga aos cortes, reserve um horário na ficha do canal (`clipes.so_cortes`): nele só sai corte de live 16:9; sem corte na fila, nada sai. Quem corta fora do x3 entrega com `enviar-arquivo --corte`; `passar-cortes <canal>` faz o x3 parar de cortar aquele canal (`--voltar` desfaz) e `registrar-live` recebe a transcrição da live cortada.

**Textos por IA** usam o `yt-pubx` local (`scripts/ia_ytpubx.py`). **Capa** pelo Codex (o padrão) é a thumb viral do image_gen (`thumbviral.py`, caminho em `X3_THUMBVIRAL`): 1280x720, o Codex escolhe o gancho e o desenha dentro da arte, com estilo sorteado. Quem gera é o que está no exb, em Recursos, linha Imagem (`INEMA_IMAGEM_MOTOR` e, se falhar, `INEMA_IMAGEM_RESERVA`, no `~/.config/inema/modelos.env`), lido a cada capa; não há escolha só do x3. Com `agnes` ou `inemaimg`, a arte vem sem texto e a manchete entra por código. Só vídeo deitado leva capa (Short não), e só em canal onde o YouTube permite capa personalizada: o primeiro 403 marca o canal como "sem permissão" e o x3 para de gerar ali (o painel tem "Tentar de novo"). Sem IA, informe os textos no `post.json` e coloque `capa.jpg` na pasta. Os avisos usam `avisa-v3.sh` na máquina INEMA; em outra, ficam no log e no painel.

**Serviços** de exemplo em `systemd/`. Eles não ligam a publicação real. Para levar clipes de instâncias antigas a outro canal: `./yt-pub-x3 migrar-clipes lives3 --para lives23 --clipes-pendentes --clipes-erro --imports-erro` mostra a prévia, e `--aplicar` põe na fila.

## Onde configurar

Cada canal tem uma ficha: `canais/<canal>.yaml`. O modelo comentado é `canais/_exemplo.yaml`. A ficha é lida de novo a cada ciclo: não precisa reiniciar nada.

| O que | Campo | Muda no painel? |
|---|---|---|
| Ligar o canal | `ativo` | não |
| Horários do YouTube, dos clipes e das redes | `youtube.horarios`, `clipes.horarios`, `rs.horarios` | sim |
| Ligar ou desligar o YouTube ou as redes | guardado no banco | sim |
| Redes que recebem e a conta de cada uma | `rs.redes`, `rs.marca`, `rs.blog_id` | não |
| Horário reservado para corte de live | `clipes.so_cortes` | não |
| Cortar as lives neste canal, quantas por dia | `cortes.ligado`, `cortes.max_por_dia` | só os horários |
| Canal de onde vêm as lives | `origem_id` | não |
| Pasta das lives baixadas | `lives_dir` | não |
| Título, descrição e capa das lives | `enriquecer` | não |
| Troca das capas dos clipes | `capas_clipes` | não |
| Login do YouTube | `config_dir` | sim, em Autenticar |

**Onde fica cada coisa.** Os caminhos podem mudar por variável de ambiente:

| O que | Caminho padrão | Variável |
|---|---|---|
| Fila, status e histórico | `data/x3.db` | `X3_DB` |
| Vídeos que entraram na fila | `data/acervo/` | `X3_ACERVO` |
| Pasta de entrada | `entrada/<canal>/` | `X3_ENTRADA` |
| Arquivos recusados, com o motivo | `data/recusados/` | `X3_RECUSADOS` |
| Fichas dos canais | `canais/` | `X3_CANAIS` |
| Login do YouTube de cada canal | `~/.config/yt-pub-x3/youtube/<canal>/` | `X3_LOGIN_DIR` |

A fila é um banco de dados: veja e mude pelo painel ou pelos comandos, não direto no arquivo. Um vídeo já publicado pode ir para outro disco, com um atalho (link simbólico) no lugar dele.

**Publicador em outra máquina.** Se existir `~/.config/yt-pub-x3/ponte`, com o caminho de um programa dentro, o comando `yt-pub-x3` chama esse programa com os mesmos argumentos, e o `hub.py` daqui se recusa a subir. Serve para gerar numa máquina e publicar em outra. Com `X3_DB` definido, a ponte é ignorada.

**Cortes feitos fora.** A [Máquina de Cortes](https://github.com/inematds/x4v-maquina-de-cortes) corta a live, mostra os cortes num painel e entrega para esta fila. Comandos que ela usa: `enviar-arquivo --corte`, `passar-cortes <canal>` (`--voltar` desfaz), `registrar-live` e `situacao-cortes <canal>` e `listar-cortes <canal>` (só leitura: o que saiu, o que está na fila e o link de cada corte).

## O processo, do início ao fim

| # | Passo | Comando | Quem faz |
|---|---|---|---|
| 1 | Gerar os canais a partir dos sistemas atuais, todos desligados | `./yt-pub-x3 importar-canais` | ⚙️ script |
| 2 | Trazer o histórico de lives de quem corta | `./yt-pub-x3 importar-lives lives1` | ⚙️ script |
| 3 | Escolher o canal do piloto e pôr `ativo: true` no YAML | editar `canais/livesN.yaml` | 🧠 sessão com o Nei |
| 4 | Subir hub e painel | `python3 hub.py` · `python3 dashboard/server.py 8090 --rede` · `python3 avisos.py` | ⚙️ serviço |
| 5 | Entregar conteúdo | pasta em `entrada/<canal>/` ou `./yt-pub-x3 enviar <pasta> --canal livesN` | ⚙️ produtor |
| 6 | Validar: formato, repetição e textos | automático; `contexto` usa o Codex | ⚙️ hub · 🤖 Codex |
| 7 | Cortar lives em clipes, nos canais com cortes ligados | automático | ⚙️ hub · 🤖 IA de `scripts/ia.yaml` |
| 8 | Publicar 1 item por horário, separado por destino | automático | ⚙️ hub |
| 9 | Aplicar capa quando permitido (gerador e reserva do exb, linha Imagem) | automático | ⚙️ hub · 🤖 gerador do exb |
| 10 | Acompanhar, pausar, pular ou reenviar | `http://127.0.0.1:8090` (rede: `http://<ip>:8090`, com senha) | 🧠 Nei |
| 11 | Alerta de shadowban: ativar por canal e destino, ver as leituras e destravar | painel do canal → linha **Alerta de shadowban** e aba de mesmo nome | 🧠 Nei · ⚙️ hub |
| 12 | Login próprio do YouTube: copiar uma vez, teste de 6 em 6 h, autenticar de novo quando vencer | `./yt-pub-x3 login copiar` · painel do canal → linha **Login do YouTube** (Testar / Autenticar) | ⚙️ script · ⚙️ hub · 🧠 Nei |
| 13 | Conferir se o catálogo do site leu o que o x3 publicou (o sync lê o `x3.db` só para leitura) | tela geral do painel → linha **Catálogo do site** | ⚙️ script · 🧠 Nei |
| 14 | Enriquecer lives: título genérico ganha título, descrição e capa (Codex); live sem descrição ganha só a descrição. Capa recusada (429) fica `capa_pendente` e é reenviada na rodada seguinte; o resultado lista as lives esperando transcrição. Desligado por padrão (`enriquecer: {ligado: true, horarios: [...], max_por_vez: 3}` no YAML do canal) | `./yt-pub-x3 enriquecer <canal>` (prévia) · `X3_PUBLICAR=1 ./yt-pub-x3 enriquecer <canal> --aplicar` | ⚙️ hub · 🧠 Nei liga |
| 15 | Capas que falharam e últimos clipes: vídeo ou clipe que saiu sem capa ganha capa nova. Gera de madrugada e sobe antes da virada da cota do YouTube (meia-noite do Pacífico = 04:00/05:00 de Brasília). Até `por_dia` (10) por dia (o YouTube limita a troca de capas por canal: o 429 veio depois de 10); com `retroativo` o que sobra anda para trás no histórico até todos os clipes terem a thumb viral. Desligado por padrão (`capas_clipes: {ligado: true, gerar: '01:30', subir: '03:30', ultimos: 10, por_dia: 10, retroativo: true}`) | hub, sem comando | ⚙️ hub · 🧠 Nei liga |
| 16 | Distribuição de links: cada vídeo publicado no YouTube vai, pelo bot @inemaytbot, para as pessoas cadastradas no canal (quem envia é o notifier do x3, `avisos.py`, serviço `yt-pub-x3-avisos`, migrado do painel antigo em 27/11/2026; fontes: lives.db dos canais, histórico do yt-pubx e o x3). Ver quem recebe o quê | painel → botão **Distribuição** · ligar ou desligar e cadastrar: `telegram_notify_*` no `lives.db` do canal (cadastro por mensagem ao bot) | ⚙️ x3 avisos · 🧠 Nei |
| 17 | Agendador parado: o serviço `yt-pub-x3-avisos` confere os `yt-schedulerN` a cada 5 min e avisa no bot v3 quando um para (confirmado em 2 leituras), repete a cada 6 h e avisa quando volta. `"monitorar": false` na lista de canais (`~/.config/yt-pub-x3/instancias.json`) tira um canal do aviso | automático (`avisos.py`) | ⚙️ x3 avisos · 🧠 Nei |
| 18 | Geração: todos os agendadores que FAZEM vídeo (clima, virais, gitbombando, imersão, vigias, r7ex/rtex/rtexjp, radar de oportunidades), a que horas cada um gera e para qual canal vai. Horários, próximo, último e resultado lidos ao vivo do systemd; o catálogo gerador → canal fica em `lib/geracao.py` | painel → botão **Geração** (faixa vermelha e ⚠ no botão quando a última rodada de um gerador falhou, lida do placar `~/.local/share/inema/rodadas.jsonl` com as retificações; grade por hora, por canal, filtros por canal e por gerador) · horário muda no `.timer` do projeto dono | ⚙️ systemd · 🧠 Nei |
| 19 | Limpeza das cópias no GitHub: o Metricool baixa a mídia de releases semanais (`social-AAAA-sNN`) do `inematds/yt-pubx`; as com mais de 4 semanas são apagadas toda segunda às 05:40 (timer `yt-pub-x3-limpeza`). Os originais ficam em `data/acervo`. Falhou → aviso no bot v3 | `python3 scripts/limpar-releases.py` (só mostra) · `--apagar` | ⚙️ timer |

## O que colocar na pasta

```
entrada/lives4/2026-11-18-enxame/
  video.mp4      ou foto.jpg, ou 01.jpg, 02.jpg...
  post.json
  capa.jpg       opcional, vídeo normal
  legenda.srt    opcional, vídeo
  pronto         arquivo vazio, criado por último
```

```json
{
  "tipo": "video",
  "titulo": "Título no YouTube",
  "descricao": "Descrição no YouTube",
  "texto_rs": "Texto das redes",
  "tags": ["ia"],
  "quando": "fila"
}
```

`tipo`: `video`, `foto` ou `carrossel`. `quando`: `fila` (padrão) ou `AAAA-MM-DD HH:MM`; `agora` foi desligado e vira `fila` (sai no próximo horário do canal). Sem os textos, informe `contexto` e o Codex escreve. Foto e carrossel vão só às redes e não gastam horário do YouTube.

## O que acontece quando algo falha

| Situação | Resultado |
|---|---|
| Login do YouTube caiu | YouTube do canal pausa por 1 h; o vídeo fica na fila; redes seguem. O teste de 6 h marca **Vencido** e avisa no v3 |
| Limite ou cota do YouTube | Igual, com pausa de 6 h |
| Rede temporária | Até 3 tentativas, depois erro |
| Queda durante o upload | Vai para **Conferir**; nunca reenvia sozinho |
| Vídeo 16:9 (salvo se liberado com `--redes-16x9` ou `liberar-16x9`, com menos de 3 min), ou vertical com mais de 3 min | Redes ficam como **Ignorado** |
| Arquivo repetido ou pasta inválida | **Recusado**, com o motivo, em `data/recusados/` |
| A capa não saiu | Vídeo sai sem capa e o painel marca pendente; com `capas_clipes` ligado no canal, o x3 tenta de novo toda madrugada |
| YouTube recusa capa personalizada no canal (403) | Canal marcado "sem permissão"; o x3 não gasta mais Codex com capa ali |
| Post com poucas views (alerta de shadowban ativo) | Aviso no v3. Com N posts baixos seguidos o destino fica **Travado**; só para de publicar se a pausa automática estiver ligada; destravar é manual no painel |

### Alerta de shadowban

Desativado em todo canal. Ativo, confere só o que foi publicado depois de ativar:
- **YouTube:** lê as views pela YouTube Data API (`videos.list`, 1 unidade por até 50 vídeos) depois de `espera_yt` minutos (padrão 120, desde 20/11/2026: com 60 min até o lives1 travava) e de novo com 24 h, para a análise. Por ora só o Short (em pé, até 180 s) entra na verificação que trava (`so_shorts: true`, Nei 20/11/2026: no Aventuras o Short entrega e o corte não); a leitura de 24 h continua em tudo.
- **RS:** não faz leitura nova; usa a foto diária do Metricool gravada pelo `verdade-das-redes` depois de `espera_rs` horas (padrão 24). Hoje cobre as marcas inema.tds, eventosextremos e FTD.
- Abaixo do limite (padrão 20 views) = aviso. `seguidos` posts baixos (padrão 2) = **Travado**. A pausa automática começa desligada.
- A aba mostra mediana, quantos posts dariam alerta com o limite atual e cada leitura, para calibrar o limite de cada canal.

### Placar por taxa

Na mesma aba, cada destino ganha um placar em % das views, não em views: compartilhamentos, curtidas, comentários e salvos por post, a mediana do canal e os 5 melhores. Meta do compartilhamento: 1%.
- **RS:** os números vêm da mesma foto do Metricool (curtidas, comentários, compartilhamentos, salvos, alcance); a ordem é por compartilhamento.
- **YouTube:** usa a leitura de 24 h (curtidas e comentários). Compartilhamentos não vêm na YouTube Data API, só na Analytics, que não está autorizada; a ordem é por curtidas.
- Só entra o que o alerta leu: o placar existe nos canais com o alerta ativo.

### Login do YouTube

- **Teste:** de 6 em 6 h o hub renova o token de cada canal ativo (sem cota). Só uma recusa do Google (`invalid_grant`, `disabled_client`, `invalid_client`) marca **Vencido**; erro de rede mantém o estado. O aviso no v3 sai só quando muda (venceu ou voltou). `./yt-pub-x3 login testar [canal]` faz o mesmo no terminal.
- **Autenticar:** o botão abre o Google com a conta do canal sugerida. O retorno registrado nos clientes OAuth é `http://localhost:8090/api/auth/callback`; desde 27/11/2026 o próprio painel do x3 escuta na 8090 (o painel antigo foi desligado) e conclui sozinho. Se o painel foi aberto de outro aparelho, `localhost` não abre: copie o endereço inteiro da barra e cole na caixa do painel (vale 15 min, uma vez). O x3 troca o código, confere se a conta é a do canal (`destino_id`, 1 unidade de cota) e só então grava o novo `credentials.enc` (o anterior fica em `.bak`). Conta errada não grava nada. Se a pausa do YouTube era de login, ela sai.

## Testes

```bash
python3 -m unittest tests/test_x3.py
```

## Segurança

Um processo só na porta 8090: no próprio servidor (`localhost`) entra sem senha, como o antigo painel local; não tem senha padrão nem rota que execute comandos, e ações exigem um cabeçalho próprio. O acesso pela rede local: `dashboard/server.py 8090 --rede` (serviço `yt-pub-x3-painel-rede`) exige usuário `x3`, `X3_PAINEL_SENHA` com 16 caracteres ou mais e `X3_PAINEL_REDES` só com redes privadas. A conexão é HTTP, sem criptografia: use apenas em rede de confiança. Logins, `canais/*.yaml`, `data/` e `entrada/` ficam fora do git.

Conectores: Metricool para vídeo e imagem. Blotato e Upload-Post ainda não têm conector ativo.
