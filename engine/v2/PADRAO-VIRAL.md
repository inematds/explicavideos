# Padrão viral (perfil `"profile_visual": "viral"`)

Para notícia, reel e vídeo com números (refazvideo `modo viral`, cortes de notícia). Aula continua no perfil
padrão. Nasceu do TeraFab (11/10/2026), que saiu com cara de slide e o Nei reprovou: "apresentação muito ruim".

## Roteiro (antes do HeyGen)
- **Chamada antes de tudo (2.25.11, D20, Nei 12/11/2026):** "não adianta estar claro e correto se não chama atenção,
  não mexe na dor ou desejo". `chamada.json` (dor/desejo, núcleo, por que importa, método, formato do gatilho) vem antes
  do roteiro; nos primeiros ~15 s a dor/desejo em "você"; com método, o nome dito até ~20 s e no fecho; título sem
  contagem de inventário; CTA com pergunta de verdade + "grátis no inema ponto club, direto na internet", nunca
  "comenta PALAVRA" nem "me pede o link". Regra: `~/projetos/inema-design/regras/chamada.md`. Trava:
  `engine/v2/checar_chamada.py <pasta>` (a fase avatar roda e para se falhar). Atenção (não só forma): `engine/v2/critico_chamada.py <pasta>` (desde a 2.42.19 só barra ENGANO: afirma o que a fala desmente, promete o que não entrega ou foge do pedido; nota e estilo são sugestão).
- **Retenção: gancho primeiro, conteúdo depois (2.26.11, Nei 13/11/2026).** Caso: /swarm lives7 e lives4
  (`~/projetos/output/explica-swarm-*`), publicados e reprovados: "muito fraca, nem eu consigo ficar assistindo". O roteiro
  era uma lista (5 regras, 8 conferências); o visual tinha 22–27 `cinetica` sobre fundo preto contra 11–19 `foto`; os clipes
  de interface escura ficaram ilegíveis em tela cheia; o avatar ficou no canto o vídeo todo; o crítico deu 5 e o QA acusou
  área lisa em quase tudo, e mesmo assim seguiu. A pergunta do Nei virou o checklist:
  "como vc vai fazer eu ter atenção, o que eu vou ganhar ou perder, onde está o medo ou a curiosidade… tem passo a passo
  que me mantém, promessas que me retêm até o fim, e o CTA me faz querer ser parte da comunidade".
  1. **Pesquisa de ganchos antes do roteiro.** No YouTube, levante quem fala do assunto (títulos + 1ª fala de 0–35 s;
     `yt-dlp --flat-playlist "ytsearch15:<termo>"` + legenda automática) e anote os gatilhos em `<OUT>/ganchos/LISTA.md`.
     Modelo: `~/projetos/output/explica-gemini-swarm/ganchos/LISTA.md`. O que funciona: número antes/depois da mesma
     coisa, perda concreta (dinheiro, semanas, conta), imagem fácil de ver (colmeia), "você também pode / sem ser técnico",
     promessa do fim. O que não funciona: "INSANE" sem conteúdo, notícia de modelo sem dor, abrir pedindo like. Número de
     terceiro não entra; use só o nosso medido ou o oficial.
  2. **Arco do vídeo, nesta ordem** (o mesmo do rtex):
     - **gancho 0–5 s:** uma cena de perda ou um número antes/depois, nunca conceito;
     - **o que a pessoa ganha ou perde:** em "você";
     - **loop aberto:** "no fim eu te conto…";
     - **passo a passo:** 3 passos numerados no MESMO exemplo, com "passo 1 de 3" na tela, e uma promessa pequena entre os
       passos ("o passo 3 é o que quase ninguém faz");
     - **prova:** número real (ex.: nota 2/8 → 8/8);
     - **o loop se fecha;**
     - **CTA de pertencimento:** "é isso que a gente faz toda semana no inema ponto club: pega a novidade, testa e vira
       kit grátis" + o tamanho real do catálogo + a pergunta de verdade.
     Lista falada de mais de 3 itens não entra: o resto fica no kit.
  3. **Visual de retenção:**
     - toda cena tem imagem (Codex de impacto ou recorte AMPLIADO e legível da interface, zoom ≥ 1,6 na região que
       importa; tela de UI escura nunca em tela cheia sem zoom);
     - `cinetica` só por cima de imagem, nunca sobre preto, e no máximo ~1/3 das peças;
     - número da prova vira `bignum`;
     - avatar abre em meia tela (`rosto`) no gancho e depois vai para o canto.
  4. **Portões que barram de verdade** (implementado na 2.27.11, 13/11/2026):
     - `critico_chamada.py` (2.42.19, Nei 12/12/2026): só ENGANO barra, igual em toda rodada ("chamada engana"). A fase
       ficha corrige o trecho apontado; 3 versões barradas = ERRO e vai ao Nei. `bot/avatar.sh` roda o mesmo crítico antes
       do estúdio. Nota baixa e estilo viram sugestão. Escape, só com ordem do Nei: `CRITICO_SEGUE=1`;
     - `qa_viral` com área lisa em mais de metade do vídeo: não publica, olha a folha e refaz o visual. Conta o tempo dos
       quadros com mais de 60% de área lisa (`--liso-reprova`), fora de rosto, mapa e vídeo cheio (relatório do build);
       acima de 40% (`--teto-liso`, era 50% até a 2.28.11) reprova o 16:9 com "área lisa em X% do vídeo". No nível 0,40 do aviso o vídeo bom
       (ia-no-bolso, 54%) não se separa dos /swarm; no 0,60 passa com 39% e o swarm-ficha reprova com 52%. No 9:16 só avisa
       (bom 51%, ruins 61–63%; `--reprova-916` liga). Gráficos ainda entram na conta.
     - **Apelo ANTES do render (2.38.15, Nei 28/11/2026: "faça eles, documenta em lição e vamos rodar novamente"):**
       depois do `build_block --strict`, `qa_viral.py --previa=<saída>/final/pt-b01 --pasta=<produção>` julga a composição
       pelo `hyperframes snapshot` (mesma régua, mesmo juiz, ~1 min, sem render). Reprovou → troque as imagens fracas
       que ele lista e rode de novo; só renderize com a prévia aprovada. Validado: no 16:9 do filme-blender a prévia deu
       6/6/6 e as mesmas imagens fracas do QA do MP4.
     - **Imagem que volta (2.38.15):** `checar_material.py visual` conta quantas vezes a mesma imagem volta depois de outra
       (re-enquadrar seguido com `cont` não conta): 7+ reprova, 4–6 avisa. Calibrado em 60 vídeos (aprovados ≤ 6; o
       16:9 do filme-blender, com o card de código repetido, mediu 9). Sem `media/material.json` ele avisa que não mede o real.
     - Medido e NÃO usado como barreira: tempo de tela escura (17 vídeos; um aprovado tem 3,5 s escuros seguidos e o
       reprovado 1 s). Quem pega quadro morto é a prévia, que olha a imagem.
- **Uma ideia só**, 45–75 s (teto 100 s; mais só se o Nei pediu a duração — briefing de outro agente não conta;
  ~1.080 caracteres de fala por minuto, medido). A 1ª frase diz o fato mais forte com o sujeito ("O maior prédio da história…").
- **Quadro 0 = capa**: imagem forte + o número/promessa mais forte, sem fade (vira thumbnail).
  **Capa ≥ 3 s (D30, 2.35.12, Nei 24/11/2026):** a capa fica parada no mínimo 3 s; o build avisa (e o `--strict` barra) se a deixa do 2º shot cair antes. Vídeo de ferramenta: `chamada.json` `"formato": "produto"` (nome + ganho + lista, sem história).
- **Manchetes grandes do começo ao fim** (Nei, 19/11/2026, "fim do capitalismo": "o modelo não vende"; o melhor
  trecho era a imagem com "FIM DO CAPITALISMO" escrito enorme, que estava aos 50 s). Capa = frase-dor curta em cima +
  tese gigante embaixo, desenhada na arte. Depois, manchete grande (`capitulo` size ≥ 100, `foto` com `titulo`,
  `cinetica` size ≥ 90; 2–5 palavras) no máximo a cada 10 s, sobre imagem. Imagem e fala sozinhas não seguram.
- **Manchete nunca na faixa da legenda, e uma por vez** (Nei, 19/11/2026, lives11 "fim do capitalismo": "a legenda
  está sobre a manchete"). No 9:16 a legenda ocupa a faixa de baixo ao lado do avatar (y ≈ 1590–1760 px) e, enquanto a
  capa cheia está na tela, o meio do quadro (y ≈ 1020–1190): a capa desenhada e as manchetes terminam ACIMA dessas
  faixas (manchete até y ≈ 1450). Duas manchetes empilhadas (cinética + título de foto ao mesmo tempo) não: uma sai
  antes da outra entrar.
- **Gráfico e diagrama ficam no ar e crescem no lugar** (Nei, 19/11/2026: "quando coloca um gráfico ele não pode
  sumir rápido; pode ficar no ar e os números aparecerem embaixo, assim dá tempo da pessoa ver"). O gráfico fica
  inteiro dentro do quadro (nó de diagrama com x entre 0,12 e 0,88, nada cortado na borda) e na tela por ≥ 6 s, até o
  fim do trecho que fala dele. O ritmo de 1,5–3 s vem do que ENTRA nele (cada barra, cada número embaixo, um a um, no
  tempo da fala, e `cont` de zoom), não de trocar por outra tela. A barra/número que é a conclusão aparece inteira e
  fica ≥ 2 s antes de qualquer troca. Dois gráficos seguidos sobre o mesmo dado = um só, com o segundo número entrando
  embaixo do primeiro.
- Promessa do que vem ("no fim, o que isso muda pra você") nos primeiros 8 s.
- Todo número com fonte; número sem fonte sai do roteiro. Fecho: cursos grátis no inema.club.
- Números por extenso na fala (o Whisper escreve algarismo; ver FALHAS 11/10).

## Visual
- **Tela cheia**: a cena ocupa o quadro todo; nada de "área útil à esquerda" nem cartão lateral.
- **Troca a cada 1,5–3 s** (corte, número, carimbo, pan para outro ponto da imagem). Nunca > 2 s parado **em imagem**. Gráfico animado (`linha`, `colunas`, `ranking`, `barra`, `escala`, `mapa`) pode ficar até 9 s: tem de dar tempo de ler (Nei 21/10/2026).
- **Ritmo calmo** (`"ritmo": "calmo"` na config do v2, 2.45.22, Nei 28/12/2026: movimento demais tira a emoção): opção por vídeo, o
  padrão não muda. Uma mesma imagem pode ficar até 6 s, corte seco sem clarão nem mergulho no preto, título entra inteiro (sem girar
  palavra por palavra) e a foto fica clara, só a base escurece. `titulo_top` (0–1) no `foto` desce ou sobe o título para não cair no
  rosto. Usar em história com personagem: uma imagem por momento, sem repetir recorte, 3 a 5 s nas de emoção.
  **Texto leve (2.46.22, Nei 28/12/2026: "o texto está muito duro… mesmo estilo da legenda, isso polui"):** título que termina em "?" sai
  em letra fina inclinada; os outros em letra reta e leve, tudo branco e sem maiúsculas. Só 4 a 6 títulos no vídeo, nos momentos fortes:
  não repetir na tela o que a legenda já diz. A capa e o número dos cartões continuam pesados.
- **Legenda = branca com borda preta, palavra falada em azul ou verde** (padrão do perfil viral desde a 2.47.22, Nei 28/12/2026: "sem o
  amarelo na legenda, vire padrão"): borda de 8 px, azul `#38BDF8` e verde `#4ADE80`, uma cor por frase. O amarelo fica para a manchete e o
  número. `"legenda": "amarela"` na config volta à de antes.
- **Carimbo falhado** (2.46.22, Nei 28/12/2026: "o carimbo tem de ser meio falho como eles são"): o `selo_grande` da capa sai com a tinta
  gasta (`runtime/carimbo-falho.png`), sem fundo. Vale sempre.
- **Número = peça própria** (`bignum`): gigante, contagem curta (≤ 0,8 s) que termina na deixa, fonte embaixo.
- **Comparação de escala** (`escala`), **mapa** (`mapa`), **tipografia cinética** (`cinetica`),
  **carimbo** (`carimbo`), **barra/percentual** (`barra`), **capítulo** (`capitulo`: tela limpa + assunto grande), **linha** (`linha`, 2.17: gráfico de linha real que se desenha no tempo da fala; `series[{n, pts:[[x,v]], de, ate, at, ate_at, passos:[{x, at}], cor, teto_txt}]` (`passos` = a linha chega em x na deixa, trecho a trecho), `x`, `y`, `xticks`, `yticks`, `marcos[{x, txt, at}]`, `unid`, `dec`; repetir o mesmo gráfico em shots seguidos com `de` = onde parou dá a continuidade).
- **Gráfico comparativo** (`ranking`, 14/10/2026): barras horizontais que crescem uma a uma, valor contando no fim;
  `itens` [{n, v, hl, at}] (até 5–6; `hl` = destaque âmbar), `titulo`, `unid`, `dec`, `max`, `fonte`. Cada item com a
  sua deixa na fala, senão o shot fica parado. `v_at` (opcional, 14/10/2026): a barra cresce numa 2ª deixa — pergunta no
  `at`, resposta no `v_at` ("Acha pela palavra exata?" → "Nível um"), duas trocas por item. Painel translúcido sobre a foto desfocada (passa no QA de área lisa).
- **Ranking grande** (`"grande": true`, 2.19, 21/10/2026): no 16:9 com 2–4 itens, linhas altas (175 px), barras grossas, rótulo 46 px e valor 74 px, bloco centrado no painel; com `log` deixa espaço para a régua. Use com `lw` ~430 e rótulos curtos (≤ 14 caracteres); valor longo com `txt` cai dentro da barra se ela encostar no fim, então aumente `max` para o valor ficar fora. Fonte curta (≤ 50 caracteres), senão passa por baixo do avatar. Primeiro uso: musk-humanoides v2.
- **Escala de potências de dez** (`ranking` com `"log": true`, 2.18, 21/10/2026): para comparar +30% com 1 milhão de vezes; barras em log10, régua `1× 10× 100× 10³…` embaixo; `txt` no item escreve o valor ("até 10^6×" vira expoente) e, se a barra encosta no fim, o valor vai dentro dela. Diga na fala ou na fonte que é escala log. Primeiro uso: musk-isaacson.
- **Série no tempo** (`colunas`, 15/10/2026): até ~30 barras verticais que sobem em sequência (ex.: focos 2003–2026); `itens` [{n, v, hl|alerta|mostra, rot, at}] — o `at` do item é a deixa em que ele acende (âmbar `hl`, vermelho `alerta`) e mostra o valor; `todos_rotulos` põe o ano em todas; `titulo`, `unid`, `dec`, `max`, `fonte`. Molde: `~/projetos/output/explica-queimadas-viral/visual/gerar_visual.py`.
- **Carimbo ao lado** (`carimbo` com `x`, 15/10/2026): em cena de gráfico/número o carimbo central cobre título, rótulo e barras (o `hyperframes check` reprova `content_overlap`). Use `x: 0.82` (área livre acima da caixa do avatar, y 0,22–0,50) e texto ≤ ~10 caracteres; carimbos com `keep` empilham — varie o `y`.
- **Mapa** (`mapa`): contornos reais locais (`mapa_geo.py`, us-atlas/world-atlas em `~/projetos/biblioteca-mapas`),
  `base` eua|mundo|brasil|brasil-uf (27 estados com nome completo, para acender Pará, Amazonas…; contornos em `biblioteca-mapas/brasil-uf/`), `camera` [{at, centro:[lon,lat], zoom}], `destaques` [{nome, at}] (estado dos EUA ganha os
  condados), `pinos` [{lon, lat, txt, at, sub, sub_at}]. O qa_viral não mede área lisa nos trechos de mapa.
- **Cor da imagem**: luz neutra, branco que parece branco, uma cor forte de destaque; nada de "paleta âmbar", "luz dourada" ou objeto dourado em toda cena (o gerador do Codex já puxa para o amarelo). O âmbar da marca fica só no texto e nas peças desenhadas. Depois de gerar: `refazvideo/ferramentas/cor_neutra.py corrigir media/*.png` (corrige amarelo > 18, guarda `-amarela`).
- **Recorte de leitura** (`foto` com `"leitura": true`, 2.22.11, 23/10/2026): print de tela do original (em inglês) + tradução PT grande desenhada na imagem (`src` 16:9 e `src_916`); vale o teto do gráfico (até 9 s), não os 2 s. Molde: `~/projetos/output/explica-vZD4PmureWM/media/recortar.py`.
- **Imagem** (`foto`): câmera PARADA desde a 2.28.11 (Nei 16/11/2026: zoom que entra e sai rápido na mesma imagem = tela tremida). Escala fixa = o menor valor de `zoom`, teto 1,06; `pontos` não movem mais a câmera (o destaque vai no texto/legenda). Movimento vem da troca de imagem, nunca de aproximar/afastar a mesma. Vinheta e grão continuam. Diagrama também sem câmera (foco só por opacidade). `qa_viral` reprova mais de 4 tremidas (`tremida.py`).
- **Avatar** (D8 do inema-design, 15/10/2026): **nunca em tela cheia** — no máximo meia tela. 16:9 = caixa no canto
  inferior direito; `rosto` cresce até a metade direita. 9:16 = metade de baixo; `rosto` = metade de baixo. Com
  `"avatar_916": "pip"` + `"pip_cena": N` na config: capa sem avatar → meio tamanho até a cena N → PiP pequeno no canto
  e a cena no quadro inteiro (1080×1920, classe `pipfull`). Versão **sem avatar** (2.23.11): `"sem_avatar": true` + `"pip_cena": 1`, sem shot `rosto`. `"capa_segura": true` deixa a capa parada uns segundos
  (texto inicial mais tempo aberto) sem o build acusar "sem mudança".
- **Imagens**: uma por momento, sem repetir; dado de lugar vira mapa real (satélite NASA HLS via GIBS, anotado).
- **Marca**: faixa fina no topo (INEMA · assunto · fonte do dado da vez). Legenda grande, 1–3 palavras, palavra
  falada em azul ou verde (2.47.22).
- Sem vídeo de terceiros nem b-roll pago por padrão (imagens locais/Codex). **Exceção (2.34.12, Nei 20/11/2026,
  EV#187–191):** o material do FATO que o pedido trouxe ou que a ficha captou (`bot/captar.py` → `material.json`:
  vídeo/foto do link que o Nei mandou, foto principal das notícias, com crédito) entra e manda no vídeo: ≥ 35% da tela,
  do começo ao fim (`checar_material.py`). Mesma foto em outro trecho = outro recorte (arquivo novo cortado com
  `ffmpeg -vf crop=…`), já que a câmera da `foto` é parada.

## Som
- **Sem efeitos no meio** (D7, 15/10/2026): `som_viral.py --sem-efeitos` = só voz + trilha baixa.
- Sem som de movimento de tela (13/10/2026, pedido do Nei): nada de whoosh nas trocas, pop nas palavras nem riser.
  Efeito só onde marca algo: carimbo, selo da capa, impacto do bignum/barra, capítulo (braam), cta (ding).
  Voz na frente: comprimida e levada a -13 LUFS, trilha abaixa sob a fala (sidechain), limitador no fim.
- Trilha baixa sob a voz e efeitos nos números: `som_viral.py --trilha=<nome>` usa a biblioteca local
  `~/projetos/biblioteca-sons` (6 trilhas MusicGen: noticia-urgente, tech-epico, tech-otimista, sombrio-pulso,
  inspirador, beat-viral; 30 efeitos sintetizados que giram). O buscador do inemavox (Pixabay/Freesound) não funciona
  sem FREESOUND_API_KEY.

## QA (`engine/v2/qa_viral.py`, reprova)
- **Apelo (2.33.12, Nei 19/11/2026), o portão mais importante:** nos primeiros 3 s, manchete em letras ENORMES que para o feed (pergunta, versus, número, nome forte; rótulo de conceito como "CUSTO POR ENTREGA" reprova); imagens que mostram o assunto de verdade (produto, demo, print, placar), nunca escritório/papel/calculadora genéricos; fala fraca exige visual impressionante e provocativo; pelo menos 2 de 4 públicos (canal, jovem, executivo, dona de casa) param; nota ≥ 7. Juiz `claude -p` sobre a folha dos 3 s e a do vídeo inteiro.
- Técnico (`engine/v2/qa_tecnico.py`, roda antes):
- Quadro com > 40% de área lisa (fundo vazio), amostra a cada 0,5 s: aviso. Quadros com > 60% somando mais de 50% do
  vídeo (fora de rosto/mapa/vfull): reprova no 16:9 (2.27.11, Retenção item 4).
- Avatar que se move (2.24.11; 2.41.16, Nei 04/12/2026: "tá muito ruim ele pulando para todo lado… só o fato de aumentar às vezes já ajuda"): o avatar **fica sempre no mesmo canto e só muda de tamanho**. 16:9: `"av"` no shot = `dir` (normal), `maior` (20 % maior) ou `mini`; as poses antigas de outro lado/altura caem no canto de baixo à direita. 9:16 com `"pip_move": true`: o PiP cresce 20 % no mesmo canto a cada 3 cenas e volta na seguinte (antes trocava de canto a cada cena). O tamanho grande continua com o `rosto`.
- Trecho > 2 s sem mudança visual (fora de gráfico; gráfico até 9 s).
- Folha de quadros (`verification/sheet-viral-*.jpg`) sempre gerada e olhada antes de entregar.

- **Capa com o avatar (`"capa_com_avatar": true`, Nei 27/12/2026):** no 9:16 com `"avatar_916": "pip"`, a capa não cobre o quadro: ela ocupa o palco 1080×1150 e o Nei aparece de meio corpo embaixo desde o quadro 0. O título fica entre y 110 e 950 (a legenda entra em y 1020). A arte tem de ser 1080×1150: arte 1080×1920 perde o topo.
- **Carimbo que cai na capa (`"selo_grande": true`, D49, Nei 28/12/2026):** no item da capa, com `"selo": "REPROVADO"`, `"selo_at": 0.9` e, se precisar, `"selo_x"`, `"selo_y"` (0–1) e `"selo_cor"`. Ele cai grande e torto sobre a cena e só ele treme. Sem a opção, o `selo` pequeno do canto continua igual.
