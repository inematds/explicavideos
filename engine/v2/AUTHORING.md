# Explicavideos v2: como escrever o roteiro visual

O vídeo v2 mostra **o mecanismo do que está sendo falado, no momento em que é falado**. A fala e o avatar já existem.
Você escreve apenas o roteiro visual de cada cena, em `<output>/visual-v2/<bloco>.json`.

## Regra de ouro

Uma cena não é um slide. Cada frase importante da fala precisa de uma **imagem que explique**:

- processo vira fluxo;
- escolha vira radar ou órbitas;
- mito vira frase riscada e corrigida;
- passos viram trilho;
- comando vira terminal digitando;
- estrutura vira árvore de pastas;
- antes/depois vira comparação.

Nunca deixe mais de **10 s sem algo novo acontecer**. O build acusa essas lacunas.

**Nenhuma moldura vazia por mais de 3 s** (2.0.1). Um shot com cartões, raias, chat ou terminal não pode ficar
só com as molduras/títulos enquanto a fala segue: ponha o 1º item na mesma deixa do `at` do shot (ou até ~3 s
depois) e distribua os demais pelas frases seguintes. Se a fala demora a chegar no conteúdo, use antes um
`statement`/`keyword` curto. O runtime já segura o shot anterior até o próximo ter conteúdo; o que ele não
resolve é um shot que entra e fica com as caixas vazias. Confira nos snapshots.

**Outros idiomas.** Para EN/ES, parta do roteiro visual PT do mesmo módulo: mesma sequência de shots e tipos,
textos traduzidos (mesma terminologia do curso no idioma) e **todas as deixas refeitas** com trechos literais da
fala no idioma (`docs/lesson-<lang>.json`). Os rótulos fixos (PARA LEVAR, CENA…) já saem no idioma pelo `lang`.

## Formato

```json
{"block":"pt-b03","scenes":{
  "15":{"takeaway":"frase curta com **destaque** (opcional; substitui a da fonte)",
        "shots":[ {"type":"steps","at":"Vamos ao laboratório", ...}, {"type":"...","at":"...", ...} ]}}}
```

As regras de tempo:

- **Todo tempo é uma deixa falada.** `at` e qualquer campo `*_at` recebem um trecho literal da fala da **própria cena** (de 1 a 5 palavras). Nunca use segundos: o modo `--strict` recusa.
- **A comparação ignora maiúsculas, acentos e pontuação.** Se a mesma deixa aparece mais de uma vez na cena, use `"trecho#2"` para pegar a 2ª ocorrência.
- **Os shots ficam em ordem de fala.** Um shot substitui o anterior no seu `at`. Com `"keep": true`, o anterior continua na tela (por exemplo, uma frase no topo com `pos:"top"` e um radar embaixo).
- **Os itens internos são buscados a partir do `at` do próprio shot.** O build avisa se uma deixa estiver antes da anterior.
- **Markup nos textos:** `**x**` fica âmbar, `++x++` fica verde (certo) e `~~x~~` fica vermelho ou riscado (errado, no statement).
- **A área útil é a esquerda (x 90–1420).** O avatar fica no canto superior direito, e o cartão "PARA LEVAR" aparece sozinho sob o avatar. Seja conciso: textos curtos e grandes explicam melhor que parágrafos.

## Primitivos (`type`)

| type | quando usar | campos |
|---|---|---|
| `bullets` | ideias ou itens (≤4 curtos em linha; senão em coluna) | `items:[{text, at, icon?, sub?}]`, `layout?:"row"\|"column"`, `title?` |
| `hub` | um sistema e suas peças | `center:{label, icon?, at}`, `nodes:[{label, icon?, sub?, at}]` (≤8), `focus?:[{node, at}]` |
| `pipeline` | entrada → modelo → saída | `input:{title, files[], at}`, `core:{label, at}`, `output:{title, tokens[], at}` |
| `flow` | caminho e arquitetura | `nodes:[{id, label, icon?, col 0-4, row 0-3, at}]`, `edges:[{from, to, at, label?}]` |
| `orbs` | opções diferentes (nomes, tamanhos, custos) | `items:[{name, size 0.6-1.8, tag?}]` (≤7), `names_at?`, `sizes_at?`, `tags_at?`, `pick?:{name, at, note}` |
| `podium` | "qual é o melhor?" desmontado | `question`, `question_at`, `names[]` (3-6), `collapse_at` |
| `statement` | frase-chave, mito → verdade | `text`, `pos?:"top"`, `strike_at?`, `then?:{text, at, replace?:false}`, `src?` (2.16: imagem ilustrativa atrás, texto grande embaixo) |
| `radar` | critérios de escolha e encaixe | `axes:[{label, at, value 0-1}]` (3-6), `candidates:[{name, values[], fit, note, at}]` |
| `lanes` | separar por função ou categoria | `lanes:[{title, sub?, icon?}]` (2-4), `items:[{lane, text, at}]`, `chips?:[{label, lane, at}]`, `chaos_at?`, `sort_at?`, `lanes_at?` |
| `compare` | antes/depois, errado/certo | `left:{title, at, tone?, lines:[{text, at}]}`, `right:{...}`, `verdict?:{text, at}` (`tone` pode ser bad, good ou neutral) |
| `chat` | conversa com a IA | `title?`, `messages:[{role:"user"\|"ai"\|"note", text, at}]` (≤6) |
| `terminal` | comandos e saídas | `title?`, `lines:[{type:"cmd"\|"out"\|"comment"\|"err", text, at}]` (≤9) |
| `filetree` | pastas e arquivos | `root`, `entries:[{path, at, note?, kind?:"dir"}]` (≤9) |
| `fields` | ficha, contrato ou pedido preenchido | `title`, `fields:[{label, value, at}]` (≤6), `stamp?:{text, at}` |
| `steps` | laboratório passo a passo | `goal?`, `steps:[{title, at}]` (2-5), `done_at?` |
| `quiz` | "Confira o que aprendeu" | `question`, `at`, `answer`, `answer_at`, `note?`, `note_at?` |
| `timeline` | sequência no tempo | `events:[{label, sub?, at}]` (2-6) |
| `counter` | números | `items:[{value, label, prefix?, suffix?, decimals?, at}]` (1-3) |
| `keyword` | palavra ou número de impacto | `text`, `sub?`, `sub_at?` |
| `module_intro` | abertura "Módulo N" | `n`, `title`, `goal`, `goal_at`, `exercise`, `exercise_at` |
| `diagrama` | **um mecanismo explicado na cena inteira** (2.14) — preferir a vários shots curtos | `nos:[{id, label, icon?, sub?, x?, y?, forma?:"nucleo", at}]` (≤6), `ligacoes:[{de, para, at, label?, curva?}]`, `passos:[{at, foco?, pacote?, estado?, nota?, troca?}]` |
| `svg` | diagrama original da fonte (último recurso) | `marks?:[{text, at}]` |
| `tokens` | texto que o modelo lê em pedaços (2.15, perfil interface) | `linhas:[{texto?, pedacos[], ids?[], rotulo?, at, corta_at?, ids_at?}]` (1–3), `nota?:{texto, at}` |
| `probs` | o próximo pedaço mais provável (2.15) | `contexto` (≤38), `opcoes:[{texto, p 0–1, tom?:"certo"\|"erro"}]` (2–5), `barras_at?`, `escolhe?`, `escolhe_at?`, `tons_at?`, `nota?` |
| `arcos` | atenção: uma palavra olhando as outras (2.15) | `frase` (≤44), `passos:[{at, foco, arcos:[{para, peso 0–1}], frase?, nota?}]` |
| `etapas` | lista-mapa do vídeo com a etapa atual acesa (2.15) | `itens[]` (2–7, ≤26), `atual` (1..n), `titulo?`, `sub?`, `sub_at?` |

Os ícones (`icon`) disponíveis são: doc, folder, chat, terminal, key, lock, cloud, server, ai, user, team, check, x, clock,
money, star, search, gear, git, send, book, bulb, warn, target, list, image, video, code, link, shield, eye, pencil,
calendar, chart, cpu, play, pause, refresh, phone, globe, upload, download, bot, memory, flag e box.

## Diagrama que cresce (2.14) — o padrão para explicar mecanismos

Cena de conceito ("como funciona", "as peças", "o caminho") é **um `diagrama` só**, que fica na tela a cena inteira
e cresce no tempo da fala. Não troque de shot a cada frase: cada **passo** com deixa conta como troca no ritmo.

- **Peças** (`nos`): entram quando são nomeadas. `x`/`y` de 0 a 1 na área útil (sem eles, ficam em linha). `forma:"nucleo"`
  = o centro do mecanismo (círculo). Rótulo ≤ 22 caracteres em caixa alta; o detalhe vai em `sub`. Até 6 peças.
- **Ligações**: setas que se desenham; depois um ponto corre por elas o tempo todo (mostra a direção). `curva` de −1 a 1.
- **Passos** — o que acontece em cada deixa:
  - `foco`: id, lista de ids ou `"todos"`. Apaga o resto e a câmera aproxima (1,16 em 1 peça, 1,08 em várias; `"todos"` volta).
  - `pacote: {de, para, texto}`: um chip âmbar corre pela seta (o dado, o pedido, os tokens indo de uma peça à outra).
  - `estado: {id: "ok"|"erro"|"ativo"|"normal"}`: borda verde/vermelha com selo, ou brilho de "trabalhando".
  - `nota: {no, texto, lado?}`: balão grande junto da peça (≤ 70 caracteres). Uma por vez; sai quando o foco muda.
  - `troca: {no, label}`: o rótulo da peça muda no lugar.
- **A tela não repete a fala**: a nota diz o que a fala não mostra (o resultado, a relação, o número), em poucas palavras.
- Escala de vídeo: rótulo 30–44 px, sub 26 px, nota 34 px. O validador recusa id inexistente e avisa rótulo/nota longos.

```json
{"type":"diagrama","at":"Os modelos",
 "nos":[{"id":"ex","label":"EXEMPLOS","icon":"book","sub":"treinamento","x":0.14,"y":0.18,"at":"Durante o treinamento"},
        {"id":"mod","label":"MODELO","forma":"nucleo","x":0.5,"y":0.5,"at":"Os modelos"},
        {"id":"r","label":"RESPOSTA","icon":"doc","x":0.86,"y":0.5,"at":"para produzir"}],
 "ligacoes":[{"de":"ex","para":"mod","at":"ajusta parâmetros","label":"ajusta parâmetros","curva":0.25},
             {"de":"mod","para":"r","at":"para produzir"}],
 "passos":[{"at":"chamadas tokens","foco":"mod","nota":{"no":"mod","texto":"pensa em **tokens**"}},
           {"at":"a partir de exemplos","foco":"todos","pacote":{"de":"ex","para":"mod","texto":"exemplos"}},
           {"at":"uma resposta","pacote":{"de":"mod","para":"r","texto":"tokens"}},
           {"at":"pode conter","estado":{"r":"erro"},"nota":{"no":"r","texto":"convincente ≠ **correto**"}}]}
```

Protótipo comparado (antes × depois): `~/projetos/output/explica-KjKlBvX9G7w/prototipo-diagrama/`.

## Perfil interface (2.15) — diagramas animados de interface

`"profile_visual": "interface"` na config v2 liga o estilo dos explicativos de "UI motion" (referência: hhHkaZRwBBU,
"o que acontece quando você aperta enviar"): fundo escuro chapado (sem estrelas nem grade), **um acento só**
(amarelo INEMA `#FACC15`, V7 do kit), peças grafite que se montam no tempo da fala, texto "de máquina" em fonte mono.
É opcional: sem a chave nada muda. O `diagrama` fica grafite com núcleo e setas amarelos.

As 4 peças novas (`tokens`, `probs`, `arcos`, `etapas`) também funcionam fora do perfil: o build carrega
`runtime/interface.css/js` quando o perfil está ligado ou alguma delas aparece no roteiro.

Como montar um vídeo nesse estilo:
- **Mapa recorrente:** o vídeo tem 4–7 etapas; cada "Etapa N" abre com `etapas` (mesma lista, `atual` = N, `sub` curto).
  O público sempre sabe onde está.
- **Mecanismo:** `diagrama` (a cena inteira cresce); o dado andando é o `pacote`.
- **O que a máquina vê:** `tokens` (a palavra se parte, `corta_at` na frase que diz "vira N pedaços").
- **Escolha do modelo:** `probs` (barras contando; o escolhido entra no texto; `tom:"erro"` para a alucinação).
- **Relação entre palavras:** `arcos` (foco aceso, arcos com peso, `frase` troca o exemplo no mesmo shot).
- **Prova:** `media` com `highlights` (print com o trecho marcado); números: `counter`; frase-chave: `statement`.
- **Tela que seria só texto** (2.16, Nei 21/10/2026): `statement` com `src` = imagem ilustrativa (flux2-klein local, luz neutra,
  um assunto, terço de baixo escuro) com a frase grande por cima. No máximo uma a cada 30–40 s; diagrama e peças ficam sem imagem.
  Havendo prova real (artigo, página), use o print com `highlights` em vez de imagem gerada.
- Exemplo inventado na tela (pedaços, porcentagens) é ilustração: siga o que a fala diz e não invente ids de token.

Protótipo (cenas 5, 6, 8 e 9 do ia-crescendo, mesma fala e avatar): `~/projetos/output/ia-crescendo-interface/`
(`visual/gerar.py`, config `examples/ia-crescendo-interface-v2.json`).

## Padrões para as cenas recorrentes

- **"Módulo N. …":** use `module_intro`.
- **Conceito (cenas longas, de 40 a 90 s):** um `diagrama` que cresce pela cena (2.14) **quando o conteúdo cabe num diagrama
  certo** (peças que se ligam, um caminho, causa → efeito, entrada → saída) — decidir cena a cena; onde não é mecanismo, use os
  outros tipos. `keyword`/`statement` são pontuação, não a cena. Termine em "Pontos para lembrar" com `bullets`.
- **Entrada de tópico (Nei, 21/10/2026):** cada cena-tópico abre com um `hook` com imagem de impacto (`src`, 1 assunto forte,
  luz neutra), `kicker` "PARTE n DE N" e o título do tópico; 2–3 s depois o `diagrama` (ou o shot seguinte) entra e o título e
  a imagem somem. O primeiro nó do diagrama tem deixa igual ou posterior à do diagrama (senão todos entram juntos).
- **"Na prática":** a parte "Vamos a um exemplo" vira `compare`, `chat`, `terminal`, `lanes` ou `fields`, conforme o exemplo. A parte "Agora é sua vez" vira `bullets` (row, `title:"SUA AÇÃO"`), `fields` ou `terminal`.
- **"Vamos ao laboratório":** use `steps`, com um card por "Passo N" e deixas "Passo 1", "Passo 2"… Depois, `bullets` ou `fields` para o registro.
- **"Antes de avançar… pergunta":** use `quiz` (a deixa `answer_at` é "A resposta é").

## Vertical 9:16 (Reels/Shorts)

`"aspect": "9:16"` na config v2 (`examples/eventos-shorts-gestao-ia-v2.json`) renderiza 1080×1920. O roteiro visual é o mesmo
(as cenas continuam em 1920×1080 e são escaladas para o topo do quadro); só a coluna direita some (CENA n/N e PARA LEVAR —
use `"takeaway": false`). Para um short de ~30 s: 3 cenas (gancho → tese com fatos → CTA), títulos curtos (≤ 40 caracteres, o
título quebra linha no vertical), 1 a 3 shots por cena, e o CTA como `keyword` "inema.club".

### Reel (2.4.3) — `"reel_profile"` na config (v1 e v2)

`"aspect": "9:16"` só muda a proporção. **Reel** é escolha editorial: `"reel_profile": "divulgacao" | "tutorial" | "mini-aula"`
(contrato único em `~/projetos/makeshorts/.claude/skills/makeshorts/references/reel-profiles.json`, explicado em `spec-reel.md`
da mesma pasta). A chave `profile` continua sendo o perfil do navegador do HeyGen — não confundir.

## Gancho no 16:9 (2.6.6)

Todo vídeo, não só o reel, precisa prender nos primeiros 2 s pela voz e pela imagem. Shot com `"at"` em 0 s não basta: ele entra animado e o frame 0 sai só com o fundo. O `--strict` reprova o bloco 1 que não abre com shot `hook` em `"@start"`, a menos que a config tenha:
- `"cold_open": true` — a abertura é montada depois do `assemble`: o trecho da frase de impacto que o avatar já fala adiante (2–6 s, sem conectivo tipo "Então"), sobre imagem ligada ao assunto (Codex `image_gen`) com o texto JÁ NA IMAGEM — o Codex escreve bem; legenda sobreposta ficou feia — e o avatar no canto livre. Abertura curta (< 5 s) = UMA imagem só (duas se atropelam); de 5–6 s cabem thumb + imagem. A fala precisa ter o sujeito ("Por que ele vai…" sem dizer quem é "ele" não prende): se preciso, a abertura é o começo da fala sem o "Imagine que…" e o original continua dali (`resume`); a última imagem dissolve sobre o 1º segundo do original. Receita usada na trilogia gestão de agentes: `~/projetos/output/gestor-de-agentes/gancho/monta_gancho.py` (gera `<id>-pt-gancho.mp4/.srt/.json`, legendas e capítulos deslocados).
- `"allow_cold_start": true` — só quando abrir sem gancho for de propósito.

Capa com texto no topo da imagem: `"header": false` na cena tira o cabeçalho (capítulo/título) daquela cena no 16:9, para ele não cobrir o texto da capa (2.13.10).

No roteiro, a 1ª frase já é a de impacto: nada de "Imagine que…", "Pense num…", "Se você…" como abertura.

**Capa = o ganho da pessoa (09/10/2026).** A 1ª imagem da abertura (frame 0, `g0`) é a PROMESSA, o que o espectador ganha (ex.: "SEU AGENTE TRABALHANDO HORAS OU DIAS / DE FORMA SEGURA"; "QUALQUER UM CONSTRÓI SEU ASSISTENTE JARVIS"), e a 1ª frase da fala diz esse ganho. Só depois vêm a provocação (o problema/flagrante) e as peças. Abrir direto na provocação, sem o ganho, o Nei reprovou no vídeo Execução Longa.

Com `reel_profile`:
- **Frame 0 = capa.** A 1ª cena abre com um shot `hook` em `"at": "@start"` (só o `hook` aceita esse marcador; em qualquer
  outro shot "start" é deixa comum) — frase de 3–6 palavras (`**destaque**`),
  `kicker` opcional, `sub` opcional, `src` opcional (imagem de fundo com scrim). Nasce visível em t = 0, sem surgir do vazio.
  **2.20.11:** capa que já traz o título desenhado (ex.: capa feita pelo Nei) → `"scrim": false` e sem `text`: a imagem
  aparece inteira, sem escurecer e sem texto por cima (refazvideo "Qual bot", 22/10/2026).
  `--strict` reprova reel que não abre assim.
- **Prova real.** Shot `media`: `src` (imagem local em `<output>/media/` ou caminho absoluto; é copiada para
  `assets/media/<hash>-<nome>` — render sem rede, sem colisão de nomes), `focus` [fx, fy] (o zoom centraliza o foco e nunca
  deixa faixa vazia), `zoom` [z0, z1], `highlights` [{x, y, w, h, at}] (0–1 na imagem), `label`. Print do site/curso vale mais
  que card de texto. Vídeo ainda não é aceito.
- **Destaque no elemento, nunca no olho (2.41.17).** Tela que você renderizou de HTML: marque o alvo com
  `data-caixa="id"` e renderize com o `render.mjs` do `refazvideo/ferramentas/telas_pt`; ele grava `<imagem>.caixas.json`.
  No shot use `{"el": "id", "at": "…"}` (folga `pad` 0,012). Número digitado numa imagem com `.caixas.json` que não
  cobre ≥ 85 % de nenhum elemento vira aviso no `--strict` (no viral, reprova). Caso: "Qual bot você vai usar?"
  (YGtC8lUZ4gA), caixas dos bots chutadas em y 0,13 caíram no título; os bots estavam em y 0,30.
- **`calm: true`** no `media` (09/10, pedido do Nei): troca por dissolve suave (sem punch/blur), moldura no formato da
  imagem (ilustração inteira, nada cortado embaixo) e aproximação lenta. **`cont: true` + `from: {focus, zoom}`**: shot da
  MESMA imagem continuando o anterior — sem entrada, a câmera desliza de onde parou até o novo foco. Em ilustração com
  texto, zoom ≤ ~1,25 (close forte corta o texto). Exemplo: `~/projetos/output/explica-aZLW-iMjil0/visual/gerar_visual.py`.
- **`calm: true`** (2.7, pedido do Nei 09/10): troca por dissolve suave (sem punch/blur), moldura no formato da imagem
  (ilustração inteira, nada cortado embaixo) e aproximação lenta sem easing. **`cont: true` + `from: {focus, zoom}`**: shot da
  MESMA imagem que continua o anterior — sem entrada, a câmera desliza de onde parou até o novo foco. Para ilustração com
  texto, zoom ≤ ~1,25 (close forte corta o texto). Exemplo: `~/projetos/output/explica-aZLW-iMjil0/visual/gerar_visual.py`.
- **Legenda** de até 3 palavras / 22 caracteres por vez, 70 px, sem sobreposição no SRT.
- **Sem cabeçalho** de capítulo/título no topo (`"header": true` na cena devolve o cabeçalho).
- **`reel_profile` exige `"aspect": "9:16"`** na config v2 — o build recusa antes de montar.
- **Ritmo:** mais de 4 s sem troca de conteúdo (`at`/`*_at`; palavra aparecendo, `punch_at` e `strike_at` não contam) vira aviso — e no reel
  **`--strict` sai com código 3** se houver qualquer aviso. Fora do reel o comportamento antigo foi mantido.
- **`produce.py`:** render a 30 fps, loudness −14 LUFS em duas passadas e QA do makeshorts (`qa-<bloco>.json` e
  `sheet-<bloco>.png` em `verification/`). Bloco único reprovado no QA não é marcado como `rendered`.
- **v1:** com `reel_profile`, os pisos `min_block_seconds`/`min_words` caem sozinhos para 15 s/30 palavras.
- **Topo nunca vazio:** da 2ª cena em diante o 1º shot tem de entrar até 0,5 s (use uma deixa do começo da fala) — aviso no build.
- **Alinhamento rastreável:** o relatório `build-v2-<bloco>.json` lista `interpolated` (palavras do roteiro que o ASR não
  casou; o tempo delas é estimado). No reel, palavra crítica interpolada (IA, Nei, não, sem, só, zero, grátis, club, inema)
  ou mais de 10% interpoladas viram aviso. Equivalências já tratadas: IA ↔ "inteligência artificial", pro ↔ "para o",
  pra ↔ "para a", "inema ponto club" ↔ "inema.club" (`ALIASES` em `build_block.py`).
- **Pacote autossuficiente:** no reel o avatar é copiado para `assets/avatar.mp4` (fora do reel continua symlink).
- **Bullets no reel:** sempre em coluna e ~1,6× maiores (legíveis a 360×640); palco com margem de 6% (zona segura).
- **Publicar exige aprovação:** `publish_finished.py` recusa reel sem `<output>/APROVADO_REEL` contendo os 12 primeiros
  caracteres do sha256 do MP4 montado de cada idioma (o erro mostra o sha). Render novo = sha novo = nova aprovação.

Roteiro do reel: molde de 3 atos e banco de ganchos em `makeshorts/references/roteiro.md` — aprovar o roteiro **antes**
de enviar ao HeyGen. `statement` e `keyword` ficam ~25–30% maiores no reel (o palco é escalado 0,752).

```json
{"scenes": {"1": {"shots": [
  {"type": "hook", "at": "@start", "kicker": "AGI-ready", "text": "A IA parou de **esperar ordens**", "src": "agi-ready.png"},
  {"type": "media", "at": "Você diz o destino", "src": "agi-ready.png", "focus": [0.5, 0.3], "zoom": [1, 1.15],
   "highlights": [{"x": 0.08, "y": 0.35, "w": 0.6, "h": 0.12, "at": "responsabilidade"}], "label": "**eventos.inema.pro**/agi-ready"}
]}}}
```

## Aceite (por bloco)

```bash
cd ~/projetos/explicavideos && export EXPLICAVIDEOS_CONFIG=examples/oswork-v2.json
python3 engine/v2/build_block.py <N> --strict      # 0 erros; acerte até warnings = []
cd ~/projetos/output/oswork-completo-v2/final/pt-bNN && npx --yes hyperframes@0.8.77 check   # "Check passed"
npx --yes hyperframes@0.8.77 snapshot --at <t1,t2,...> --no-end --describe false          # olhe os quadros
```

O exemplo completo e aprovado está em `visual-v2/pt-b01.json`.

## Avatar que se move (16:9 viral, 2.24.11; corrigido em 2.41.16)

`"av": "<pose>"` em qualquer shot: a partir dele o avatar muda de TAMANHO no mesmo canto (transição suave de 0,8 s) e a legenda acompanha. Poses: `dir` (padrão), `maior` (20 % maior, no mesmo canto) e `mini` (menor). O avatar **não troca de lado nem de altura** (Nei 04/12/2026: "tá muito ruim ele pulando para todo lado… só o fato de aumentar às vezes já ajuda"): as poses antigas `esq`, `alto-*`, `grande*` e `meia*` ainda passam no build, mas caem no canto de baixo à direita (`grande`/`meia` viram `maior`). Use `maior` às vezes (1 em cada 3 cenas, no máximo), num shot de imagem sem texto do lado direito; o resto fica em `dir`. Em 9:16 o build reprova o `"av"`: lá o `"pip_move": true` faz o PiP crescer no mesmo canto a cada 3 cenas e voltar na seguinte.
