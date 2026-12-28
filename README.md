# Explicavideos

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

Processo reproduzível para vídeos explicativos com avatar e voz do Nei, ilustrações, capítulos e legendas. Derivado das produções concluídas do Astra Básico e OSWork Quick.

[Guia de uso](https://inematds.github.io/explicavideos/guia/) · [Fonte OSWork](https://inematds.github.io/oswork/)

## Fluxo real

Fonte → cenas com cobertura → blocos de até 4.400 caracteres → HeyGen Studio pela assinatura → download → transcrição Groq com tempos por palavra → composição HyperFrames → validação → renderização → concatenação → GitHub Release e player → bot v3.

O adaptador OSWork cobre os 48 tópicos, todos os campos explicativos, oito laboratórios e revisões em 122 cenas. Primeira produção: português. O motor aceita PT/ES/EN; outros idiomas precisam de arquivos de cenas revisados, não são traduzidos automaticamente.

## O processo, do início ao fim

Pelo bot (2.21.11, 22/10/2026): o Nei manda `/explicavideo <assunto, formato, canal>` no inemaccbot e não aprova nada no meio. O comando vale como OK do avatar e da publicação daquele pedido (`| portao` faz parar para aprovar depois da ficha e do visual). Ajuda: [HELP.md](HELP.md).

| # | Passo | Comando | Quem |
|---|---|---|---|
| B1 | Entende o pedido (formato, canal, estilo), **capta o material** dos links e anexos (`bot/captar.py`: vídeo pelo inemavox, foto principal das notícias com crédito → `material.json`), pesquisa, escreve a **chamada** (`chamada.json`), o **PLANO** (`plano.json`, 2.34.12: duração-alvo com teto de 100 s no viral e o que está NA TELA em cada trecho, material real até o fim) e só então o roteiro de 1 bloco para caber nele; gera as configs e prepara o bloco | fase `ficha`: [prompts/bot-ficha.md](prompts/bot-ficha.md) → `engine/v2/checar_material.py plano` → `engine/v2/checar_chamada.py` → `bot/configs.py` → `explica.py prepare` | 🤖 `claude -p` |
| B2 | Portão do plano (`checar_material.py plano`, 2.34.12: fala acima do teto, material real que não chega ao fim, código > 30% ou pedido com link sem nada captado BARRAM; escape `MATERIAL_SEGUE=1`), portão da chamada (reprova abertura sem dor/desejo, método sem nome, título de inventário, CTA "comenta PALAVRA"/"me pede o link") e crítico da atenção `critico_chamada.py` (nota < 7 BARRA, 2.27.11; escape `CRITICO_SEGUE=1`); envia o bloco ao estúdio HeyGen, baixa pela API de leitura, roda o v1 (render + transcrição) no `explica.slice`. Cota diária do estúdio esgotada (429, 2.44.20): a fase para sem gravar ID e o vigia `heygen-cota` avisa 🟥 no v3 quando voltar | fase `avatar`: `bot/avatar.sh <pasta>` | ⚙️ script |
| B3 | Visual v2 que executa o plano: material real primeiro (fotos e recortes, clipes mudos do vídeo), imagens Codex só nos trechos `codex`, `build_block --strict`, e o portão `checar_material.py visual` medindo o visual montado (real ≥ 35% da tela, presente no último quarto, nenhum buraco > 30 s, código ≤ 30%) antes do `VISUAL-OK` | fase `visual`: [prompts/bot-visual.md](prompts/bot-visual.md) + `bot/imagens.py` | 🤖 `claude -p` |
| B4 | Render de cada formato, som, `qa_viral` (2.33.12: roda o `qa_tecnico` — tela vazia, parada, área lisa, tremida — e depois julga o APELO no MP4: manchete enorme que para o feed nos primeiros 3 s, imagens que mostram o assunto, fala fraca compensada no visual, 4 públicos; reprova), publica no(s) canal(is) com o yt-pubx, link no inemaytbot, arquivo no v3, `BOT-FIM.md` no chat | fase `entrega`: `bot/entrega.sh <pasta>` | ⚙️ script |
| B5 | Relatório da manhã dos críticos (2.41.15; **uma mensagem só desde a 2.44.22**, Nei 22/12/2026): tenta de novo os vídeos prontos que falharam ao entrar na fila do x3 (`bot/recoloca_fila.py`), roda o crítico visual nos que não têm nota (para depois de 35 min) e manda ao v3 3 vídeos curtos da fila para o Nei dizer se publicaria, sem mostrar a nota, a estatística do dia e o que ficou de fora. A ficha de cada vídeo fica em `~/.local/share/explicavideos/relatorios/AAAA-MM-DD.md`; o voto volta por `--voto="1 sim, 2 não confuso, 3 sim"` (skill `votos-criticos` do v3; "não" pausa o vídeo no x3) | `bot/relatorio_criticos.py` (timer `relatorio-criticos.timer`, 07:00) | ⚙️ + 🧠 o voto |

A pasta do pedido fica em `textos/EV<n>/` (fora do git); a produção, em `~/projetos/output/<id>/`. Vídeo longo (mais de 1 bloco), EN/ES, portal e tópico no Telegram continuam pela sessão, como abaixo.

Pela sessão: fonte → roteiro (`examples/<id>.json` + cenas) → `explica.py prepare` 🧠 → envio do avatar no estúdio com o OK do Nei (`APROVADO_HEYGEN`) 🧠 → download, v1 render e montagem ⚙️ → visual v2 e `build_block --strict` 🧠 → `run_lane.sh` + `assemble_languages.py` ⚙️ → som e QA ⚙️ → publicação 🧠. Espera longa do HeyGen: vigia `continua` (`~/projetos/wifi/continua`).

## Operação

Requer Python 3 com requests e beautifulsoup4, Node, FFmpeg, gh autenticado, systemd de usuário, Xvfb e o perfil HeyGen autenticado. O adaptador de browser usa o Playwright instalado no inemaccbot. Esta versão é executável no ambiente INEMA; ajuste caminhos para outra máquina. Não é um serviço público.

```bash
python3 explica.py --config examples/oswork.json prepare
python3 explica.py --config examples/oswork.json preview
python3 engine/check_layouts.py
python3 explica.py --config examples/oswork.json start
python3 explica.py --config examples/oswork.json status
journalctl --user -u explica-oswork-completo-submit -n 20 --no-pager
```

`prepare` não sobrescreve produções já iniciadas. `start` lança cinco serviços persistentes; não interrompe os já ativos. Não reinicie uma submissão `needs_review`: confira primeiro se existe um ID no HeyGen. A produção em andamento já está preparada; use `status`, não `prepare`.

## Formato v2: animação explicativa (2.0.0)

> 2.47.22: **legenda sem amarelo, padrão do perfil viral** (Nei 28/12/2026: "sem o amarelo na legenda, vire padrão"): branca com borda preta e a palavra falada em azul ou verde, uma cor por frase, em todo vídeo novo do perfil viral. `"legenda": "amarela"` volta à de antes.

> 2.46.22: **texto leve, legenda em cores e carimbo falhado** (Nei 28/12/2026): no `"ritmo": "calmo"`, pergunta em letra fina inclinada e o resto em letra leve; `"legenda": "cores"` dá borda preta e palavra falada em amarelo, azul ou verde; o carimbo grande da capa sai com tinta gasta. As duas primeiras são opção por vídeo.

> 2.45.22: **ritmo calmo** (Nei 28/12/2026, vídeo "A IA inventou o número"): `"ritmo": "calmo"` na config do v2 (perfil viral) deixa uma imagem até 6 s na tela, com corte seco, título inteiro e foto clara. É opção por vídeo; sem a chave, tudo continua igual (troca a cada 2 s). A etapa visual passou a ler o `memoria/correcoes.md` do inema-design antes de escrever os pedidos de imagem.

> 2.44.22: **só conta o que uma pessoa notaria** (Nei 22/12/2026: "às vezes o escurecido não tem impacto algum, é imagem em tons mais escuros, que humanos nem notariam"). O `critico_visual.py` ganhou a régua 2: tom escuro não é defeito, cada quadro mostra dois momentos (0,7 s) e transição não conta; o registro leva `"regua": 2`. No mesmo dia: o título do YouTube é cortado por caractere e em frase inteira (`bot/titulo_yt.py`; o `cut -c` por bytes quebrou 53 títulos em 30 dias e tirou 2 vídeos da fila), e os marcadores amarelos usam um escuro só, com furo em tudo que já foi marcado (antes as sombras somavam e, com 4 ou mais, o texto marcado sumia).

> 2.44.21: **controle único da cota** em `engine/heygen-cota.mjs`, importado também pelos robôs próprios do rtex e do r7ex. Com um bloqueio aberto (`~/.cache/inemaccbot/heygen-cota.json`, sem `liberado`, com menos de 24 h), todo envio sai com código 5 **antes de abrir o navegador**: ninguém bate no estúdio até o vigia ver a cota voltar (só os `TESTE-COTA-*` do vigia passam; escape `HEYGEN_COTA_IGNORA=1`).

> 2.44.20: **cota diária do estúdio HeyGen** (20/12/2026). Quando o Gerar volta 429 (`text_draft.generate`) e a página fica no editor, o `engine/heygen-studio.mjs` sai na hora com código 5 (`ERRO: COTA_DIARIA`) e chama `wifi/scripts/heygen-cota-confere.py --bloqueio <título>`, que avisa 🟥 no v3, testa a cada 30 min e registra a retomada no `continua` (`heygen-cota-retoma`). `bot/avatar.sh` e `engine/submit.py` tratam o 5 como "nada gerado": não gravam o ID do rascunho (antes o baixador esperava 2 h um vídeo que não existia), guardam o log como `*.cota-HHMMSS.log` e deixam religar. Teste sem gastar: `HEYGEN_SIMULA_COTA=1` responde o 429 dentro do navegador.

> 2.44.19: **a nota do apelo (`qa_viral`) é sugestão, sem prazo** (Nei 16/12/2026; medição em `wifi/ANALISE-FALHAS-PUBLICACAO-2026-12-16.md`: 116 vídeos barrados em 30 dias). O juiz continua julgando e gravando a nota no `qa.json` e no relatório da manhã, mas não para o vídeo, nem na prévia. Barram o QA técnico e o engano na chamada. Para o apelo voltar a barrar: `QA_APELO_BARRA=1`.
>
> 2.42.19: **o crítico da chamada só barra engano** (Nei 12/12/2026, "faz o 3 e 4"; análise em `wifi/revisor-falhas-analise-2026-12-12.md`). Barra, igual em toda rodada, quando a chamada afirma o que a fala desmente (inclui "grátis" solto em produto de terceiro), promete o que a fala não entrega ou foge do pedido; precisa da maioria dos votos com o trecho. Nota e as nove perguntas são sugestão. Acabou a barra 7 → 6 → 5. O `pedido.json` sai antes do crítico (passo 4a) e o `vigia-comum/critica.py` usa a mesma decisão (`vetos`). O `critico_visual.py` ganhou as 4 perguntas do Nei (oferta, imagem específica, gancho do pedido, grátis/comprovado); ele continua só registrando.
>
> 2.41.15: **críticos só registram até 07/12 e crítico visual** (Nei 01/12/2026: "não temos críticos bloqueando por uns dias… deixar só registrar e aí depois eu avaliar", "faz o crítico visual em paralelo"). Um interruptor só, `engine/v2/criticos_modo.py` (`OBSERVAR_ATE`, `CRITICO_OBSERVAR=0` desliga): o `critico_chamada`, o `qa_viral` (MP4 e prévia) e a trava dos vigias (`wifi/vigia-comum/critica.py`, que lia a nota sozinha e parava no teto mesmo no modo observar de 21–28/11) registram e não barram; o juiz mudo também não barra. O `qa_tecnico`, o `checar_chamada` e o `checar_material` continuam barrando. Novo `critico_visual.py` (10 quadros legíveis do MP4, 9 pontos de acabamento tirados das críticas do Nei: texto legível e sem corte, sem sobreposição, manchete curta, imagem que acompanha a fala, sem defeito de IA, sem foto falsa de fato real, tela com assunto, avatar no lugar, capa que combina) roda só no relatório das 07:00 (passo B5).

> 2.34.12: **crítico do gancho, em modo sombra** (Nei 20/11/2026: "a capa, os 5 primeiros segundos, a chamada viral… é o que falha, mesmo que passe na crítica"; pesos aprovados no mesmo dia). `engine/v2/critico_gancho.py` não barra nada ainda e não está ligado a nenhuma fase. Dá dois vereditos com 3 leituras cada. O **gancho** tem juiz cego, que vê só título, texto da capa, 1ª frase e o resto dos 15 s; com `--entrega`, vê também o quadro 0, o de 3 s e a thumb. Pesos: capa 25, 1ª frase 30, título 15, público 15, 5–15 s 15. Passa com ≥ 70/100, e capa e 1ª frase sem zero. A **promessa** só bloqueia fato falso ou pergunta sem resposta; prova e entrega fracas dizem ONDE consertar (pesquisa, corpo, pauta). Teste em 20/11, em casos com veredito do Nei: o `critico_chamada` aprovou os 4. O novo reprovou fim-universidade (42) e fim-universidade-v2 (65), que o Nei tinha reprovado. Passou minhas-repeticoes (85 com imagem) e caminho-lives10 (72 com imagem, 58 só texto; 93.569 views no 9:16), e pegou nele o erro "90% de El Niño muito forte". Análise: `~/projetos/wifi/revisor-pesos-2026-11-20/SINTESE.md`. Com imagem, a etapa se sobrepõe ao `qa_viral.py` (3 s pós-render); a diferença é rodar antes do avatar e com pesos declarados.
>
> 2.33.12: **qa_viral julga o apelo** (Nei 19/11/2026: "qa_viral tem que mudar de nome e criar um qa_viral que valide gatilho de atenção, retenção e engajamento… o portão mais importante: nos primeiros 3 segundos a manchete que para a pessoa no feed"). O QA antigo virou `engine/v2/qa_tecnico.py` (mesmas opções). O novo `qa_viral.py` roda o técnico e depois manda a folha dos 3 primeiros segundos e a do vídeo inteiro + legenda ao `claude -p` (3 leituras, maioria): reprova sem manchete enorme nos 3 s, manchete-rótulo que não para, imagens genéricas que não mostram o assunto, fala fraca com visual morno, menos de 2 de 4 públicos (canal, jovem, executivo, dona de casa) parando ou nota < 7, e lista cada imagem fraca com o que mostrar no lugar. Calibrado: Short Gemini 4 do lives3 nota 5 (reprova na manchete e no assunto), ia-no-bolso 6, cirurgião raio-x 7 (passa na manchete, barra só no assunto). Escapes: `VIRAL_SEGUE=1` (ordem do Nei), `QA_VIRAL_APELO=0` (só técnico).

> 2.31.12: **público do crítico por canal** (D29, Nei 18/11/2026). `critico_chamada.py` usa `publico` do `pedido.json`; sem ele, a tabela `PUBLICO_CANAL`, com os canais de público único do mapa aprovado (lives2, lives4, lives7, lives8, lives11 e lives24); nos outros, a persona padrão.
>
> 2.30.11: **crítico pergunta `entrega`** (Nei 17/11/2026 sobre o fim-universidade-v2 no ar: "o que falou no vídeo é o óbvio… voltando atrás, como era feito antes, prova oral"). `paga` só via se o fecho responde ao título; agora o corpo tem de cumprir a promessa da isca com algo novo, não com o óbvio nem volta ao método antigo. Calibrado: o v2 (prova oral/portfólio) barra em `entrega` (nota 7), o v3 (6 mudanças com tecnologia + a conta) passa com 8, 3/3.

> 2.29.11: **crítico da chamada revisto** (D23, Nei 17/11/2026: "pode ser ele o problema"; "isca faz parte do jogo"). Lia a abertura cortada em 45 palavras (no meio da frase) e decidia com 1 leitura (24 de 40 críticas deram exatamente 7). Agora: abertura até o fim da frase; 3 leituras em paralelo (`CRITICO_VOTOS`), maioria por pergunta e nota mediana; persona do `publico` do `pedido.json`; perguntas novas `escada` (uma linha que sobe, não sumário) e `paga` (o fecho responde a provocação); a isca não baixa a nota. Calibrado em 3 casos conhecidos: abertura do lives11 (sumário) e escrita-e-engenharia barradas, a escada do Nei passa com 8.

> 2.28.11: **câmera parada** (Nei 16/11/2026, "zoom in e out rápido parece a tela tremida, na mesma imagem"): no perfil viral a foto fica com escala fixa (≤ 1,06) e os `pontos` não mexem mais na câmera; diagrama sem câmera; saída de bloco sem pulo de escala; URL do fim sem pulsar. `engine/v2/tremida.py` mede aproximar/afastar rápido (serve para qualquer motor) e o `qa_viral` reprova acima de 4; teto da área lisa 50% → 40%.

> 2.27.11: **portões que barram** (Nei 13/11/2026, "aplica"; PADRAO-VIRAL, Retenção item 4). `critico_chamada.py` com nota < 7 sai com erro ("chamada fraca: reescreva com outro gatilho"): a fase ficha para depois de 2 rodadas e `bot/avatar.sh` roda o mesmo crítico antes do envio ao estúdio (escape consciente: `CRITICO_SEGUE=1`). `qa_viral` soma o tempo dos quadros com mais de 60% de área lisa, fora de rosto, mapa e vídeo cheio (relatório do build, que agora vai pelo `entrega.sh` ou é achado sozinho): mais de 50% do vídeo reprova o 16:9 ("área lisa em X% do vídeo"); no 9:16 só avisa. Calibragem: ia-no-bolso 39% passa, swarm-ficha 52% reprova.

> 2.25.11: **chamada antes do roteiro** (D20, Nei 12/11/2026: "não adianta estar claro e correto se não chama atenção, não mexe na dor ou desejo"). A ficha grava `chamada.json` e `engine/v2/checar_chamada.py` reprova, antes do avatar, abertura sem dor/desejo em "você" nos primeiros segundos, método sem nome dito cedo e no fecho, título com contagem de inventário ("8 frases") e CTA que pede palavra ou link. Regra única: `~/projetos/inema-design/regras/chamada.md`.

> 2.24.11: `"av"` no shot do perfil viral 16:9 move e redimensiona o avatar a partir daquele shot (`dir`, `mini`, `alto-dir`, `grande`, `meia` e as versões `-esq`), com a legenda acompanhando. O conteúdo viral fica à esquerda e no centro, então use as poses da direita (`dir`, `mini`, `alto-dir`) em shot com texto, número ou gráfico; `grande`/`meia`/`-esq` só em shot sem texto. Primeiro uso: "2027: o ano da transformação" (27/10/2026).
> 2.23.11: `"sem_avatar": true` na config v2 (perfil viral) gera a versão sem avatar com a mesma voz: a imagem do avatar some e a legenda ocupa a largura toda; com `"pip_cena": 1` a cena usa o quadro inteiro desde o início. O build reprova shot `rosto` nessa versão. `bot/entrega.sh` lê `variante` do pedido para a legenda do v3. Primeiro uso: Kimi K3.1 9:16 com e sem avatar (23/10/2026).

> 2.11.9: `qa_viral` só reprova tela de uma cor só (> 90% lisa) ou parada; área lisa de 40% vira aviso com a folha dos momentos marcados (`sheet-marcados-*.jpg`) e grava `<video>.qa.json`, que o bot usa para mandar o vídeo com 🔴 REPROVADO e o motivo. No 9:16, o painel do `ranking` acompanha o número de linhas (15/10/2026).

> 2.10.9: perfil viral ganha a peça `colunas` (série no tempo com destaques), o carimbo ao lado (`x`) para não cobrir gráficos e a base de mapa `brasil-uf` (27 estados). Primeiro uso: queimadas e Itaipu refeitos com avatar reaproveitado (15/10/2026).

> 2.9.9: **formatos** — 16:9 viral (`"profile_visual": "viral"`), 16:9 aula (padrão v2), 9:16 simples (`"aspect": "9:16"`) e 9:16 reel (`"reel_profile"`), com quadros de exemplo e quando usar cada um: [guia, seção Formatos](https://inematds.github.io/explicavideos/guia/#formatos).


> 2.7.7: shot `media` com `calm: true` (troca por dissolve, ilustração inteira na moldura, aproximação lenta) e `cont`+`from` (a câmera desliza na mesma imagem em vez de cortar). Opcional; vídeos antigos não mudam.

> 2.6.7: `submit.py` espera o perfil do HeyGen ficar livre (SingletonLock de outra produção) antes de abrir o navegador, em vez de deixar o bloco em `needs_review`.

> 2.6.6: 16:9 também precisa de gancho — `build_block --strict` reprova o bloco 1 que não abre com shot `hook` em `"@start"` (o 1º shot em 0 s ainda entra animado e o frame 0 sai vazio); `"cold_open": true` na config quando a abertura com thumb + imagem + frase de impacto é montada depois (receita em `engine/v2/AUTHORING.md`), `"allow_cold_start": true` só de propósito.

> 2.5.6: reel — topo nunca vazio (1º shot ≤ 0,5 s da 2ª cena em diante), palavras interpoladas rastreáveis no relatório (`interpolated`) com equivalências do ASR (IA ↔ inteligência artificial, inema.club ↔ inema ponto club…), avatar copiado no pacote, bullets em coluna ~1,6× maiores e margem de 6%, e `publish_finished.py` exigindo `APROVADO_REEL` com o sha do MP4 montado.
>
> 2.4.6: correções da auditoria Astra (01/10): marcador `@start` só no `hook` ("start" volta a ser deixa comum nos outros shots); composições só trocadas depois de todas as cenas validarem; SRT sem cue de duração zero quando dois grupos começam juntos; mídia gravada como `<hash>-nome` (sem colisão) e zoom que nunca deixa faixa vazia; `punch_at`/`strike_at` não contam como mudança de conteúdo; `reel_profile` exige `aspect 9:16`; `header: true` chega ao runtime; pisos do v1 inclusivos; fps e perfis lidos do mesmo contrato que o QA. Fora do reel, `--strict` com fallback volta a só avisar.
>
> 2.4.3: **reel** — `"reel_profile"` (divulgacao | tutorial | mini-aula, contrato do makeshorts) liga: shot `hook` visível no frame 0, shot `media` (print real com zoom e destaques), legenda de até 3 palavras em 70 px, sem cabeçalho no topo, aviso de trecho parado > 4 s (e `--strict` reprovando no reel), render 30 fps, −14 LUFS e QA do makeshorts com folha de quadros. Fora do reel, nada muda. Detalhes em `engine/v2/AUTHORING.md`.
>
> 2.3.3: modo vertical 9:16 no v2 — `"aspect": "9:16"` na config v2 gera 1080×1920 (Reels/Shorts): as cenas continuam desenhadas em 1920×1080 com todos os primitivos, a área útil é escalada para o topo, a legenda (46 px, 2 linhas) fica na zona segura e o avatar 16:9 recortado ocupa a faixa de baixo; coluna direita (CENA n/N, PARA LEVAR) não aparece. Sem `aspect`, tudo igual (16:9). Para blocos curtos, a config v1 aceita `min_block_seconds` (padrão 60) e `min_words` (padrão 100), os pisos do download e da transcrição. Primeiro uso: 9 shorts das áreas do eventos.inema.pro (`examples/eventos-shorts-*.json` e `*-v2.json`).
>
> 2.2.3: Whisper local — trechos pulados (buracos > 3 s entre palavras) são retranscritos sozinhos, com até 3 inícios; a checagem de alinhamento (v1 e v2) conta como acerto número falado em dígitos ("83%") contra o roteiro por extenso. LOOP-R PT: 10 blocos reprovados entre 0,79 e 0,88 passaram para 0,97–0,99.
>
> 2.2.2: os serviços (`start`) sobem dentro de `explica.slice` (`~/.config/systemd/user/explica.slice`: MemoryMax=40G, sem swap). Se o lote de renders estourar, o kernel mata um render, não os terminais da sessão (incidente de 2026-09-27 04:01).
>
> 2.2.1: `"transcriber": "whisper-local"` na config troca a Groq pelo Whisper large-v3 local (um processo por vez, lock em /tmp; `whisper_prompt` para nomes próprios) e `"balanced_blocks": true` equilibra os blocos para não sobrar um último bloco curto (< 60 s). Sem as chaves, o comportamento é o anterior. Primeiro uso: LOOP-R (`examples/loop-r-*.json`).
>
> 2.1.1: v2 em PT/EN/ES (rótulos fixos e `lang` por idioma; `setup_output` aceita v1 de qualquer idioma) e regra de autoria "nenhuma moldura vazia por mais de 3 s".
>
> 2.0.1: o shot anterior fica na tela até o próximo mostrar conteúdo (rótulos não contam) e o título grande da cena espera o primeiro conteúdo — palco vazio medido caiu de 26% para 17% no OSWork v6.2 M1; o que resta são molduras com pouco conteúdo, a resolver no roteiro visual.

No v2, o visual explica o que está sendo falado, no instante da fala. Cada cena recebe um roteiro visual (`<output>/visual-v2/pt-bNN.json`), com shots de 21 primitivos animados em `engine/v2/runtime/v2.js`. Todo tempo é uma **deixa falada**, resolvida pela transcrição real. A legenda usa a grafia do roteiro, e o avatar e o áudio da produção v1 são reaproveitados, sem nova geração no HeyGen. Regras e catálogo: [engine/v2/AUTHORING.md](engine/v2/AUTHORING.md). Exemplo aprovado: `visual-v2/pt-b01.json` do OSWork.

```bash
export EXPLICAVIDEOS_CONFIG=examples/oswork-v2.json
python3 engine/v2/setup_output.py            # novo diretório de saída; o v1 não é tocado
python3 engine/v2/build_block.py 1 --strict   # deixas → tempos, 0 avisos, lacunas > 10 s acusadas
engine/v2/run_lane.sh 1 2 3                   # hyperframes check + render verificado por bloco; sai ≠0 se algum bloco falhar (2.4.5)
python3 engine/assemble_languages.py && python3 engine/publish_finished.py
```

O motor v1 (`explica.py`, `engine/*.py`) continua igual e disponível. A versão anterior do vídeo OSWork fica no release `video-v1.0.0`.

## Configuração para outros vídeos

Copie examples/oswork.json e altere id, title, source_repo, output, github_repo e release_tag. Para conteúdo que não é OSWork, forneça `scene_files` com caminhos por idioma, por exemplo `{"pt":"/caminho/lesson-pt.json"}`. Cada cena contém title, chapter, speech, labels, source, kind e takeaway; svg é opcional. O roteiro precisa ser revisado antes de `start`.

As mídias e os estados ficam em `~/projetos/output/<id>/`. O repositório contém o motor, configurações, documentação e recursos visuais; não contém credenciais nem MP4s.

## Qualidade e recuperação

- Fonte congelada em JSON, cobertura por tópico e SHA-256 de cada bloco.
- Nunca repetir automaticamente submissão com resultado ambíguo.
- Avatar: template TEMPLATE-AVATAR16, Nei, voz INEMATIME, Avatar III.
- Transcrição real; correspondência de palavras acima de 90% para render/publicação.
- Composição 1920×1080, 25 fps; legendas sem sobreposição.
- Conferência HyperFrames, duração real, presença de áudio e decodificação FFmpeg.
- MP4 e SRT em Release; player com capítulos e VTT no próprio curso.
- Aviso final no bot v3 somente depois de publicação e recibo do portal.

`verification/production.json` registra falhas por bloco. Corrija a causa e remova apenas o estado daquele bloco para retomá-lo, preservando seu ID HeyGen. Serviços têm janela de 12 horas; acompanhe com status e journalctl. Não há retentativa cega de geração.

## O crítico da chamada: como valida (21/11/2026)

`engine/v2/critico_chamada.py` lê só a abertura (primeiros ~15 s), o título e a manchete da capa, como quem rola o feed, e dá uma nota de 0 a 10. São 3 leituras em paralelo (`CRITICO_VOTOS`); a maioria decide cada pergunta e a nota vem do voto mais duro. Desde a 2.42.19 a nota não barra: só engano barra (ver o topo). Aprovação abaixo da barra cheia fica no registro com `"abaixo": true`.

**Modo observar (Nei, 21/11/2026).** Até 28/11/2026 (`CRITICO_OBSERVAR_ATE`) o crítico só avalia: não reprova e sai com código 0. Cada avaliação vai para `registro-critico-chamada.jsonl` (uma linha por pedido: nota, as 8 respostas, jargão, resumo, sugestão). Depois da data volta a barrar sozinho; `CRITICO_OBSERVAR=0` volta antes. Objetivo: medir, com o registro, quanto do que ele reprova é defeito de conteúdo e quanto é público errado.

### Blocos de validação, na ordem

| # | Bloco | O que faz | Tipo |
|---|---|---|---|
| 0 | Regras do gerador (`regras()` do vigia, `inema-design/regras/chamada.md`, D20) | Dor/desejo em "você", nome do método, sem fonte citada, CTA pergunta + inema.club | Qualidade |
| 1 | `checar_chamada.py` | Objetivo, sem IA: abertura proibida, "você", nome, título, CTA | Qualidade |
| 2 | Crítico, 8 perguntas | Detalhadas abaixo | Misto |
| 3 | Nota (0–10, mínimo 7) | Sai do voto mais duro, não da maioria | Misto |
| 4 | Jargão e catálogo | Lista termos de máquina; avisa se a peça parece catálogo | Público |
| 5 | Correção (`vigia-comum/critica.py`, até 3 tentativas) | Reescreve a abertura e reavalia; o corpo fica travado | Processo |
| 6 | Portão do avatar ("plano reprovado") | Etapa seguinte à chamada | Processo |

### As 8 perguntas, separadas

Qualidade do conteúdo (valem para qualquer público):
- **escada**: os 15 s seguem uma linha que sobe, ou viram sumário ou outro assunto?
- **paga**: o fecho responde à provocação do título?
- **entrega**: o corpo cumpre o que a abertura prometeu, com algo novo?
- **manchete**: só lendo a capa, sem som, dá para entender quem e o quê?
- **nome**: se há método, o nome da solução foi dito?

Encaixe no público (dependem da persona):
- **comigo**: sinto que é a minha dor ou desejo?
- **importa**: sei o que eu perco ou ganho?
- **problema**: sei qual é o problema ou a novidade? (pesa menos)
- **jargão** (bloco 4): o que é "máquina" para um técnico é vocabulário normal.

### Limite conhecido: a persona vem do canal

O público julgado é o do `publico` do `pedido.json`; sem ele vale `PUBLICO_CANAL` pelo 1º canal (D29). Os vigias não passam `publico`, então o vigia-saraev (lives7: "não precisa ser programadora") e o vigia-izabela (lives12: "não é de tecnologia") são julgados por um público que pode não ser o da fonte técnica. Diagnóstico do Fable (21/11/2026): o gerador não recebe a regra de escada (`prompts/bot-ficha.md` não a menciona) e `refazvideo/AGENTS.md:114` ainda diz "5 perguntas" (são 8). Proposta ainda NÃO aplicada: separar em dois juízes, qualidade (sem persona) e encaixe no público (com `publico` passado pelo vigia).

## Custos

Geração do avatar usa a sessão da assinatura HeyGen no navegador. A API HeyGen é usada só para consulta; Groq cobra transcrição conforme a conta. HyperFrames renderiza localmente. O motor não chama um LLM para coordenar cada etapa. Assinatura não significa uso ilimitado; este projeto registra duração e IDs, mas não calcula a fatura dos provedores.

## HeyGen: como o motor gera, confere e baixa (opções)

**Modelo atual — o padrão, e o que está em produção.** Não mudou.

| etapa | como é feito hoje | custo |
|---|---|---|
| gerar o avatar | script Playwright no **estúdio** do HeyGen (`engine/heygen-studio.mjs`): clona o `TEMPLATE-AVATAR16`, troca título e fala, "Gerar" → modal → "Enviar" | assinatura (sessão do navegador, perfil `~/.cache/inemaccbot/perfil-heygen`, tela `:99`) |
| conferir se entrou na fila | `submit.py` lê `GET /v3/videos/<id>` na **API** | só leitura; não gera cobrança |
| acompanhar até ficar pronto | `monitor.py` lê a mesma rota da **API** a cada 60 s | só leitura |
| baixar o MP4 | `monitor.py` baixa o `video_url` que a **API** devolve | só leitura |

A chave usada na leitura é a `HEYGEN_API_KEY` de `~/projetos/openpcbotv2/.env`. Cada produção registra essa permissão no `APROVADO_HEYGEN` ("API HeyGen só status/download").

**Opção em estudo — estúdio de ponta a ponta (ainda NÃO implementada).** Mesma rota `| estudio` do [promoavatar3](https://github.com/inematds/promoavatar3), levada até o fim: conferir o status e baixar também pelo estúdio, pelo título exato, sem nenhuma chamada de API.

| | modelo atual (API para ler) | estúdio de ponta a ponta |
|---|---|---|
| chave de API | usada para ler | nenhuma |
| status que enxerga | o da API — **rascunho aparece como `pending`** | o da tela: Draft, na fila, processando, pronto, falhou |
| velocidade da checagem | milissegundos, a cada 60 s | segundos (abre o navegador), a cada 5–10 min |
| o que pode quebrar | a chave (vencida, sem permissão) | a sessão do perfil expira; o layout do HeyGen muda |
| navegador `:99` | só no envio | envio e checagem disputam a mesma tela: um de cada vez |

**Por que a opção existe — o caso de 29/09/2026.** Três blocos do OSWork v6.2 (M3 PT b02, M6 PT b01, M6 EN b03) ficaram 4 dias como `pending` na API. No estúdio, os três estavam como **Draft**: o "Enviar" do modal não pegou (o modal veio em inglês, "Submit"), o script registrou o ID mesmo assim, e a API responde `pending` para rascunho. Nada foi gerado nem cobrado. O monitor não tinha como perceber; o estúdio mostra na hora. Conferência só de leitura em `~/projetos/output/oswork-v62/verification-estudio-2026-09-29/`.

**Proteção mínima que vale nos dois modelos (pendente):** depois do "Enviar", o `heygen-studio.mjs` confirma em Projetos que o título saiu de **Draft**; se não saiu, marca `needs_review` em vez de gravar o ID como enviado.

Destravar um rascunho é **gerar vídeo**: só com autorização explícita do Nei (novo `APROVADO_HEYGEN` com blocos e minutos). Nunca reenviar sem antes olhar o estúdio: se o título já está fora de Draft, o envio anterior valeu e já foi cobrado.

## Referências e licenças

Pipeline adaptado de astrabasico e oswork-quick. Fontes locais de layout: Montserrat e DejaVu; animação GSAP. Conteúdo educacional e diagramas pertencem ao curso fonte. Preserve as licenças dos recursos ao redistribuir.

## Verificação

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q engine
```


## Entrega OSWork

[Assistir ao vídeo completo](https://inematds.github.io/oswork/videos/). Recibo de publicação em docs/video-publication.json.
