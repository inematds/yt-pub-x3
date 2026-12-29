# yt-pub-x3

Publicador único: fila por canal → YouTube + redes sociais, com status por destino, e cortes de lives. Decisões em `docs/ESPECIFICACAO.md`; uso em `README.md`.

- Conta GitHub: `inematds`.
- Publicar de verdade só com `X3_PUBLICAR=1` e canal `ativo: true`. Ligar canal novo é decisão do Nei.
- Não alterar yt-pubx, `~/.config/yt-pubx/config.json` nem os agendadores `yt-pub-livesN` sem pedido.
- Falha de login/cota nunca consome vídeo; envio interrompido vai para `conferir`.
- Blotato e Upload-Post só com autorização expressa do Nei.
- Testes: `python3 -m unittest tests/test_x3.py`, só com publicadores falsos.

## Self-learning

Quando for corrigido ou notar um erro seu, antes de continuar acrescente a lição em uma linha no topo de `## Lessons`.

## Lessons

- Nome de canal no YouTube só muda no Studio (a Data API ignora `brandingSettings.channel.title`), 2 vezes em 14 dias. Pelo Firefox logado com selenium + geckodriver funciona, mas ele deixa `user.js` e preferências de teste no perfil: guardar o `prefs.js` antes e restaurar depois, com o Firefox fechado. (29/12/2026)
- Capa que não saiu nunca é dada por perdida: falha de Codex ou 429 fica na dívida e vai primeiro no dia seguinte; "canal sem permissão de capa" vence em 7 dias, e antes de concluir isso testar um envio real (o lives10 estava marcado sem permissão e aceitava; o YouTube mostrou um quadro do vídeo no lugar da capa "A CASA CAIU. VOCÊ, NÃO."). (26/11/2026)
- Capas: além da cota diária, o YouTube limita a troca de capas por canal (429 "too many thumbnails recently" depois de 10 em poucas horas). Lote de capas: no máximo 10 por canal por dia, e não repetir o envio depois de um 429. (20/11/2026)
- Mudança de estado em lote no banco: limitar a itens já publicados ou contar antes. Marcar "sem capa" pegou 847 itens ainda na fila, que precisaram voltar. (20/11/2026)
- OAuth: não supor o tipo de cliente pelo client_secret.json de alguns canais. 16 dos 17 são "web" e só aceitam o retorno do painel antigo (8090). Testar a URL de autorização em todos antes. O YOUTUBE_CHANNEL_ID dos .env antigos foi copiado entre instâncias: conferir a conta só pelo destino_id. (20/11/2026)
- Painel: cortes de lives estão desligados nos canais; não montar caixa "Clips" com eles. Usar a publicação de clipes (`clipes.horarios`); leitura ainda a confirmar com o Nei. (18/11/2026)
- Pendência nos `yt-pub-livesN`: `publicados.filename` pode ser clip_id ou nome do arquivo. Conferir os dois, o título e `clips_pendentes` antes de enfileirar. (18/11/2026)
- `lives/` dos `yt-pub-livesN` é link para `/mnt/hd8t`: procurar arquivos com `find -L`, senão a contagem sai zero. (18/11/2026)
- Histórico importado não pode contar no limite diário de cortes: importar sem data de atualização. (18/11/2026)
