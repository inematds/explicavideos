# Handoff — 2026-12-16 — Ficha do Short 9:16 do guia Ideia compartilhável

## Projeto e escopo
Projeto `explicavideos` (~/projetos/explicavideos). A sessão foi a fase "ficha" do `/explicavideo` no bot: entender o pedido, plano, chamada, roteiro, configs e bloco do avatar de um Short promocional 9:16 (25 a 45 s) do guia Ideia compartilhável, canal lives24. Avatar, visual, render e publicação são das fases seguintes do bot.
Pasta da produção (P): ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short

## Objetivo atual
Ficha entregue: recibo gravado, portões ok, 1 bloco preparado. O objetivo do fluxo é o Short publicado no lives24, pelas fases do bot.

## Estado aceito
- [confirmed] Roteiro de 5 cenas, 739 caracteres (~41 s, teto 45) — evidência: teste: `checar_material.py plano` → `plano ok`, 9 trechos, 7 com material real
- [confirmed] Chamada aprovada — evidência: teste: `checar_chamada.py` → `chamada ok`; `critico_chamada.py` rodada 2 → nota 8, aprovada com sugestões
- [confirmed] Configs v1.json e v2-916.json e 1 bloco preparado (743 caracteres) — evidência: arquivo: ~/projetos/output/ideia-compartilhavel-short-20261216/v1/blocos/manifest.json
- [confirmed] Resumo e recibo gravados — evidência: arquivo: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/recibo-ficha.txt
- [confirmed] O fluxo do bot entrou na fase avatar às 18:12 de 16/12 — evidência: arquivo: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/fluxo.log

## Proposto / tentado, não confirmado
- [?] Resultado da fase avatar do Short — não conferido; ver fluxo.log e o log da fase avatar em P
- [unverified] O Short pode repetir a falha do explicativo do mesmo guia: às 18:10 o v1 dele falhou com CUDA out of memory, com o avatar já pronto (~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-explicativo/fase-avatar.log). Causa do consumo da GPU não investigada

## Decisões
- A fala diz "seis critérios", não "5 elementos" — o guia foi reescrito em 16/12 (commit bcfaf32 em ~/projetos/ideia-compartilhavel) e a página no ar traz 6 critérios
- Foto da livraria (quem-loja) só como entrega comum, nunca exemplo do método — saiu do guia em 16/12; a cópia está na pasta material de P
- Somadas imagens atuais do guia: banner da caixa-girassol, quem-presente, quem-festa
- Gancho pela perda, primeiro gancho do pedido; as outras candidatas estão em chamada-candidatas.md
- Aplicadas duas sugestões do crítico (explicar "pedido mestre"; manchete "SEU CLIENTE NÃO FILMA A SUA ENTREGA"); rejeitado mostrar truque concreto no fecho, para ficar curto e manter o fecho exato
- Slug próprio neste índice: `ev-ideia-compartilhavel-ficha` é da ficha do vídeo explicativo, outro trabalho

## Não fazer (restrições e travas)
- Na fase ficha: não publicar, não enviar, não mandar nada ao HeyGen, não instalar nada, não fazer commit, não tocar em outras produções, nenhuma API paga — fonte: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/prompt-ficha.md
- Não prometer viralização; fatos só do guia e do repo; nunca pedir palavra ou link; fecho exato "o guia e o kit estão grátis no inema.club, direto na internet" — fonte: pedido em pedido.json de P
- Não repetir submissão ambígua ao HeyGen nem alterar o manifesto depois de IDs gerados — fonte: `AGENTS.md`
- Não mexer no guia à mão — fonte: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/CONTINUAR.md
- Nesta gravação: sem push, sem mensagens, sem APIs, sem editar outros arquivos — fonte: dito no pedido de handoff em 16/12, só nesta conversa

## Arquivos alterados
- No projeto: nenhum além deste handoff; as demais alterações sujas do repo são pré-existentes
- Fora do projeto, em ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short: material.json e material/ (recaptados), chamada.json, chamada-candidatas.md, plano.json, roteiro-pt.json, yt.txt, pedido.json, v1.json, v2-916.json, RESUMO.md, recibo-ficha.txt; chamada-critica.json e chamada-rodadas.json gerados pelo crítico
- Fora do projeto: ~/projetos/output/ideia-compartilhavel-short-20261216 — criado pelo `prepare`

## Memória e regras duráveis tocadas
- nenhuma

## Verificação
- Rodado: `python3 engine/v2/checar_material.py plano P` → plano ok
- Rodado: `python3 engine/v2/checar_chamada.py P` → chamada ok
- Rodado: `python3 engine/v2/critico_chamada.py P` → nota 8, aprovada com sugestões ('não' em manchete e paga)
- Rodado: `python3 bot/configs.py P` → v1.json e v2-916.json
- Rodado: `python3 explica.py --config P/v1.json prepare` → 1 bloco, 5 cenas, 743 caracteres
- Não rodado: avatar, visual, render, QA e publicação — são das fases seguintes do bot

## Estado em execução
- Processos em segundo plano: nenhum iniciado por esta sessão; o fluxo do bot segue por conta própria (fase avatar desde 18:12)
- Servidores / portas: nenhum
- Worktrees / branches abertos: nenhum

## Perguntas abertas e adiados
- Aberta: nenhuma
- Adiado: falha de memória da GPU na fase avatar do explicativo — fora do escopo da ficha

## Pela metade
- nada na ficha; o fluxo do Short parou de ser observado no início da fase avatar

## Próxima ação exata
Ler fluxo.log de P e o log da fase avatar. Se seguiu, nada a fazer: o bot continua. Se falhou por memória da GPU depois do avatar pronto, retomar só a transcrição/montagem, sem reenviar ao HeyGen; reenvio de avatar exige ok do Nei.

## Mapa de retomada
- `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/plano.json` — o que está na tela em cada trecho
- `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/RESUMO.md` — resumo e mudanças do pedido
- `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/fluxo.log` — fase em que o bot está
- `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/roteiro-pt.json` — fala final
- `AGENTS.md` — regras do HeyGen e do perfil

## Perguntas-teste
1. Qual é a tarefa atual e o critério de pronto? → Ficha do Short 9:16 do guia, pronta com recibo e 1 bloco — fonte: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/recibo-ficha.txt — chave: `recibo-ficha`
2. Qual foi a última decisão e por quê? → Dizer seis critérios, porque o guia foi reescrito — fonte: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/RESUMO.md — chave: `critérios`
3. O que não pode mudar (restrição do usuário ou trava)? → Não prometer viralização e manter o fecho exato no inema.club — fonte: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/pedido.json — chave: `viralizar` | `inema.club`
4. O que está pela metade? → Nada na ficha; a fase avatar começou às 18:12 — fonte: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/fluxo.log — chave: `avatar`
5. Qual é a próxima ação, por quê, e ela precisa de aprovação? → Conferir o fluxo.log, pelo risco de falta de memória na GPU; leitura não precisa, reenvio ao HeyGen precisa — fonte: ~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/fluxo.log — chave: `fluxo.log`

## Checagem de compartilhamento
- Sem segredos, tokens, cookies, dados pessoais ou endpoints privados: sim


<!-- handoff-estado:inicio -->
## Estado gravado pelo script (não editar)

Gravado por handoff-grava.py no momento do handoff. `--conferir` compara com o projeto agora.

- commit: 2fae0a6f7a639bbe33a8610612ae75bb507b1888 · branch: main
- arquivos sujos fora de handoffs/: 694 (lista cortada)
- `FALHAS.md` · sha256:93388a6eeb19 · sujo
- `README.md` · sha256:41bf9c1d8fcf · sujo
- `engine/build_visual_block.py` · sha256:cad49c345580 · sujo
- `engine/v2/build_block.py` · sha256:eb10246f74d5 · sujo
- `examples/1AzRvvF3n5-v2.json` · sha256:2e008191171a · sujo
- `examples/1AzRvvF3n5.json` · sha256:8c5223f53b62 · sujo
- `examples/1DTViEDyv8-v2.json` · sha256:776670f438c4 · sujo
- `examples/1DTViEDyv8.json` · sha256:301cd758dd04 · sujo
- `examples/1DamuwTfJa-v2.json` · sha256:c35c0d100f41 · sujo
- `examples/1DamuwTfJa.json` · sha256:443bb5f65468 · sujo
- `examples/1KXMjGvJ3V-v2.json` · sha256:fea40c513394 · sujo
- `examples/1KXMjGvJ3V.json` · sha256:211be4f9d107 · sujo
- `examples/Ie1ryPkduPQ-v2.json` · sha256:ef755bcf647d · sujo
- `examples/Ie1ryPkduPQ.json` · sha256:0d8c8b24caf1 · sujo
- `examples/adeusag-l4s-v2.json` · sha256:d83bd1385676 · sujo
- `examples/adeusag-l4s.json` · sha256:7c6d408e2819 · sujo
- `examples/adeusag-l7-v2.json` · sha256:b489002d482a · sujo
- `examples/adeusag-l7.json` · sha256:8c65dc5b7dd5 · sujo
- `examples/adeusag-l7s-v2.json` · sha256:49122575c235 · sujo
- `examples/adeusag-l7s.json` · sha256:3d0e31a3ada1 · sujo
- `examples/agent-skills-addy-v2.json` · sha256:9ad0204762dc · sujo
- `examples/agent-skills-addy.json` · sha256:5c442c38f282 · sujo
- `examples/agente-so-short3-v2-916.json` · sha256:ea52521fdbd0 · sujo
- `examples/agente-so-short3.json` · sha256:33ccc17e0cf2 · sujo
- `examples/agente-so.json` · sha256:ef6b0e0b903a · sujo
- `examples/agentes-autoaprimoram-v2-916.json` · sha256:2c1923c98eee · sujo
- `examples/agentes-autoaprimoram-v2.json` · sha256:3d4e514cbc17 · sujo
- `examples/agentes-autoaprimoram.json` · sha256:ad131c05ebeb · sujo
- `examples/agentic-app-framework-v2-916.json` · sha256:4aa119ffcdd0 · sujo
- `examples/agentic-app-framework-v2.json` · sha256:139af6d17f17 · sujo
- `examples/agentic-app-framework.json` · sha256:9e2734a970f1 · sujo
- `examples/agentic-app-ideia-v2-916.json` · sha256:86020923fe2c · sujo
- `examples/agentic-app-ideia-v2.json` · sha256:18888b26ac25 · sujo
- `examples/agentic-app-ideia.json` · sha256:2468f5c9a821 · sujo
- `examples/agentic-app-v2.json` · sha256:c99f76d6c8f7 · sujo
- `examples/agentic-app.json` · sha256:94b0e4c2807b · sujo
- `examples/agvideo-andylo-v2-916.json` · sha256:2b4baedaf777 · sujo
- `examples/agvideo-andylo-v2.json` · sha256:00e1745dd05d · sujo
- `examples/agvideo-andylo.json` · sha256:0cda198740d0 · sujo
- `examples/agvideo-basico-v2-916.json` · sha256:da31d996f876 · sujo
- `examples/agvideo-basico-v2.json` · sha256:bf7e85b09cc7 · sujo
- `examples/agvideo-basico.json` · sha256:d3a01f1e3dbe · sujo
- `examples/ai-harness-en-v2.json` · sha256:b09427331b28 · sujo
- `examples/ai-harness-en.json` · sha256:7f55ecd84689 · sujo
- `examples/ai-harness-es-v2.json` · sha256:8c225a40ad85 · sujo
- `examples/ai-harness-es.json` · sha256:c1caae4e3c7e · sujo
- `examples/ai-harness-pro-en-v2.json` · sha256:6044d99333a0 · sujo
- `examples/ai-harness-pro-es-v2.json` · sha256:c46dcd225af0 · sujo
- `examples/ai-harness-pro-v2.json` · sha256:82a0cf7b27ce · sujo
- `examples/ai-harness-v2.json` · sha256:17615e01eecd · sujo
- `examples/ai-harness.json` · sha256:53a388c69613 · sujo
- `examples/ai2027-adiantado-v2-916.json` · sha256:ec73dff41d69 · sujo
- `examples/ai2027-adiantado-v2.json` · sha256:d6c46f3108ed · sujo
- `examples/ai2027-adiantado.json` · sha256:06089649c824 · sujo
- `examples/apagao-sem-gerador-v2-916.json` · sha256:d11be9da34b9 · sujo
- `examples/apagao-sem-gerador-v2.json` · sha256:dcc706677bed · sujo
- `examples/apagao-sem-gerador.json` · sha256:5b759516ea09 · sujo
- `examples/apocalipse-seguranca-v2-916.json` · sha256:a3db2de5e145 · sujo
- `examples/apocalipse-seguranca-v2.json` · sha256:f866ea2cabd2 · sujo
- `examples/apocalipse-seguranca.json` · sha256:53dbaf20c009 · sujo
- `examples/appsc-l3-v2.json` · sha256:9ed09001bbb3 · sujo
- `examples/appsc-l3.json` · sha256:e44b3ccb0d37 · sujo
- `examples/artefatos-claude-app-v2.json` · sha256:d0d7ec55a730 · sujo
- `examples/artefatos-claude-app.json` · sha256:d81466f1f73d · sujo
- `examples/artefatos-claude-short-v2-916.json` · sha256:f3b40f6e1576 · sujo
- `examples/artefatos-claude-short.json` · sha256:8bfd8a3108c6 · sujo
- `examples/artefatos-livres-kit-v2.json` · sha256:33e7361b0b03 · sujo
- `examples/artefatos-livres-kit.json` · sha256:2e95ef2877ba · sujo
- `examples/astra-caixa-preta-v2-916.json` · sha256:25464dede49f · sujo
- `examples/astra-caixa-preta-v2.json` · sha256:cf15c5357aa6 · sujo
- `examples/astra-caixa-preta.json` · sha256:eb4c6efd95d5 · sujo
- `examples/astra-espacial-v2.json` · sha256:e49f48c978be · sujo
- `examples/astra-espacial.json` · sha256:7772a46e131c · sujo
- `examples/atende-academia-promo-v2.json` · sha256:fead886d2dd7 · sujo
- `examples/atende-academia-promo.json` · sha256:7ff7e4c97848 · sujo
- `examples/atende-fisioterapia-promo-v2.json` · sha256:63b963dcff02 · sujo
- `examples/atende-fisioterapia-promo.json` · sha256:80f787091913 · sujo
- `examples/atende-leads-demo-v2-916.json` · sha256:a175f3e76db7 · sujo
- `examples/atende-leads-demo-v2.json` · sha256:0840bd1c893d · sujo
- `examples/atende-leads-demo.json` · sha256:84b23ed447c1 · sujo
- `examples/atende-leads-promo-v2-916.json` · sha256:c1d04ef36254 · sujo
- `examples/atende-leads-promo-v2.json` · sha256:d9546c0d96b5 · sujo
- `examples/atende-leads-promo.json` · sha256:f7ecd433457e · sujo
- `examples/atende-nutricao-promo-v2.json` · sha256:990e1b2b5929 · sujo
- `examples/atende-nutricao-promo.json` · sha256:d8abd91ee368 · sujo
- `examples/bigtech-boazinhas-v2.json` · sha256:73a6c6fc36a0 · sujo
- `examples/bigtech-boazinhas.json` · sha256:6e725dd88814 · sujo
- `examples/bigtech-paga-b-v2.json` · sha256:65316fd6e7cd · sujo
- `examples/bigtech-paga-v2.json` · sha256:191277923e1e · sujo
- `examples/bigtech-paga.json` · sha256:8ebefd1a9d24 · sujo
- `examples/brutal2028-l1-v2.json` · sha256:a036efd7b478 · sujo
- `examples/brutal2028-l1.json` · sha256:cfffb82e8f41 · sujo
- `examples/brutal2028-l11-v2.json` · sha256:d5530bc96ad4 · sujo
- `examples/brutal2028-l11.json` · sha256:a0d7cb2c5e44 · sujo
- `examples/brutal2028-l11s-v2.json` · sha256:2d097594f2c9 · sujo
- `examples/brutal2028-l11s.json` · sha256:2e9fac2df9fa · sujo
- `examples/brutal2028-l1s-v2.json` · sha256:2701bc329d65 · sujo
- `examples/brutal2028-l1s.json` · sha256:8e6ada664069 · sujo
- `examples/camada-contexto-v2.json` · sha256:2fdee0374316 · sujo
- `examples/camada-contexto.json` · sha256:d43a6c31b6ae · sujo
- `examples/camaterremoto-s10-v2.json` · sha256:913e1e3f0a82 · sujo
- `examples/camaterremoto-s10.json` · sha256:d65b318f7344 · sujo
- `examples/cao-jato-v2.json` · sha256:b55ec0f6cf69 · sujo
- `examples/cao-jato.json` · sha256:06f1a8e9e63a · sujo
- `examples/ccdashboard-reel-v2.json` · sha256:0c5d76cea62d · sujo
- `examples/ccdashboard-reel.json` · sha256:d838b9059038 · sujo
- `examples/cerebro-niveis-v2.json` · sha256:a95ad96a56b5 · sujo
- `examples/cerebro-niveis.json` · sha256:8d4ce7c43df9 · sujo
- `examples/cga-a1-v2.json` · sha256:91e0b46ce07e · sujo
- `examples/cga-a1.json` · sha256:260c4ce04c6a · sujo
- `examples/cga-a2-v2.json` · sha256:6ed4a1b200d6 · sujo
- `examples/cga-a2.json` · sha256:8bf12d77d988 · sujo
- `examples/cga-a3-v2.json` · sha256:c479e734495d · sujo
- `examples/cga-a3.json` · sha256:54b7b58d96fb · sujo
- `examples/cga-a4-v2.json` · sha256:48310a8f7b6e · sujo
- `examples/cga-a4.json` · sha256:1ec38bc6d4dd · sujo
- `examples/cga-a5-v2.json` · sha256:0825ac19fe22 · sujo
- `examples/cga-a5.json` · sha256:9f5a8b2ab6fb · sujo
- `examples/cga-a6-v2.json` · sha256:09358cb46bb0 · sujo
- `examples/cga-a6.json` · sha256:ef4d5bd66ec4 · sujo
- `examples/cga-a7-v2.json` · sha256:6f424c7a63ac · sujo
- `examples/cga-a7.json` · sha256:6e9b4d429bc4 · sujo
- `examples/cga-a8-v2.json` · sha256:588f87836979 · sujo
- `examples/cga-a8.json` · sha256:3a3ff44dfd05 · sujo
- `examples/chatgpt-16-ferramentas-v2-916.json` · sha256:55be535b713c · sujo
- `examples/chatgpt-16-ferramentas-v2.json` · sha256:03761b9b83f6 · sujo
- `examples/chatgpt-16-ferramentas.json` · sha256:93f2a412f3db · sujo
- `examples/cia-hackeada-short-v2-916.json` · sha256:1bf412d9b353 · sujo
- `examples/cia-hackeada-short.json` · sha256:f80d911812d1 · sujo
- `examples/cia-hackeada-v2.json` · sha256:64c2880471cd · sujo
- `examples/cia-hackeada.json` · sha256:f406037d377c · sujo
- `examples/clapp-l4-v2.json` · sha256:aa34fe2cbbc4 · sujo
- `examples/clapp-l4.json` · sha256:449b28f455fb · sujo
- `examples/claude-edita.json` · sha256:3966ab770014 · sujo
- `examples/claude-estudio-video-v2.json` · sha256:afdb9a0f9528 · sujo
- `examples/claude-estudio-video.json` · sha256:7d9da0be39b8 · sujo
- `examples/claude-gemini-l7-v2.json` · sha256:03951eaa03f7 · sujo
- `examples/claude-gemini-l7.json` · sha256:392cb8d47a36 · sujo
- `examples/claude-gemini-short7-v2-916.json` · sha256:44a0cdfcc96b · sujo
- `examples/claude-gemini-short7.json` · sha256:4e6a04d60579 · sujo
- `examples/clone-viral-hypit-v2.json` · sha256:c0dea4fb3de1 · sujo
- `examples/clone-viral-hypit.json` · sha256:2fffc442ec1d · sujo
- `examples/colab-gpu-gratis-l4-v2.json` · sha256:84676d64bcbb · sujo
- `examples/colab-gpu-gratis-l4.json` · sha256:8dbdc477a08e · sujo
- `examples/colab-p8z-l4-blender-v2.json` · sha256:06f11f86ed04 · sujo
- `examples/colab-p8z-l4-blender.json` · sha256:d5aba88e6a8e · sujo
- `examples/colab-p8z-l4-edicao-4k-v2.json` · sha256:9a7779ced3c4 · sujo
- `examples/colab-p8z-l4-edicao-4k.json` · sha256:109b4575c353 · sujo
- `examples/colab-p8z-l4-limpar-voz-v2.json` · sha256:202c7bf78802 · sujo
- `examples/colab-p8z-l4-limpar-voz.json` · sha256:be1e5200ab4d · sujo
- `examples/colab-p8z-l4-ocr-faturas-v2.json` · sha256:766510660b3d · sujo
- `examples/colab-p8z-l4-ocr-faturas.json` · sha256:3758d2eaf55d · sujo
- `examples/colab-p8z-l4-restaurar-video-v2.json` · sha256:8ef0fc1860b7 · sujo
- `examples/colab-p8z-l4-restaurar-video.json` · sha256:e8ba919324ee · sujo
- `examples/colab-p8z-l4-shorts-v2.json` · sha256:a4b8b564b92c · sujo
- `examples/colab-p8z-l4-shorts.json` · sha256:c6e5e0a0c827 · sujo
- `examples/colab-p8z-l4-v2.json` · sha256:0df515688fb0 · sujo
- `examples/colab-p8z-l4.json` · sha256:a38d8281a738 · sujo
- `examples/colapso-l1-v2.json` · sha256:0defa7d9d584 · sujo
- `examples/colapso-l1.json` · sha256:4c75a72e596c · sujo
- `examples/colapso-l12-v2.json` · sha256:7afd25482edd · sujo
- `examples/colapso-l12.json` · sha256:150a6570621a · sujo
- `examples/compmult-16-v2.json` · sha256:7a7bf9f26b32 · sujo
- `examples/compmult-16.json` · sha256:a86388b6f24b · sujo
- `examples/compmult-s4-v2.json` · sha256:72482c1bad4f · sujo
- `examples/compmult-s4.json` · sha256:813927d08a78 · sujo
- `examples/concat-anim-v2-916.json` · sha256:4a5a3aece349 · sujo
- `examples/concat-anim.json` · sha256:53c225fd0fad · sujo
- `examples/concat-viral-916-v2.json` · sha256:6ef93f48af79 · sujo
- `examples/concat-viral-916.json` · sha256:4791c7ce5b26 · sujo
- `examples/consultor-ia-2027-en-v2.json` · sha256:d1053f809fc7 · sujo
- `examples/consultor-ia-2027-en.json` · sha256:2b0c27df929b · sujo
- `examples/consultor-ia-2027-es-v2.json` · sha256:975981b70925 · sujo
- `examples/consultor-ia-2027-es.json` · sha256:0c3d5105d16a · sujo
- `examples/consultoria-01-ia-amplifica-v2.json` · sha256:a9f159cf163d · sujo
- `examples/consultoria-01-ia-amplifica.json` · sha256:80895c0efc60 · sujo
- `examples/consultoria-ia-caminhos-en-v2.json` · sha256:7872b51291be · sujo
- `examples/consultoria-ia-caminhos-en.json` · sha256:73df53a074b1 · sujo
- `examples/consultoria-ia-caminhos-es-v2.json` · sha256:2ea5d5ef3fc1 · sujo
- `examples/consultoria-ia-caminhos-es.json` · sha256:43e3531e09a2 · sujo
- `examples/consultoria-ia-na-pratica-en-v2.json` · sha256:9a4260a201c9 · sujo
- `examples/consultoria-ia-na-pratica-en.json` · sha256:dbc7168400f7 · sujo
- `examples/consultoria-ia-na-pratica-es-v2.json` · sha256:59ba851b7cdc · sujo
- `examples/consultoria-ia-na-pratica-es.json` · sha256:bf626e47b22c · sujo
- `examples/consultoria-ia-na-pratica-v2.json` · sha256:bf69082e5382 · sujo
- `examples/consultoria-ia-na-pratica.json` · sha256:e2e5b348ae67 · sujo
- `examples/contexto-portatil-v2.json` · sha256:78153674fb68 · sujo
- `examples/contexto-portatil.json` · sha256:8e71552e5c0e · sujo
- `examples/craft-anything-v2-916.json` · sha256:bcec22b2cea3 · sujo
- `examples/craft-anything-v2.json` · sha256:666a5c7a80e2 · sujo
- `examples/craft-anything.json` · sha256:9b853ae8f8b1 · sujo
- `examples/csm-a1-v2.json` · sha256:79f5be7a983a · sujo
- `examples/csm-a1.json` · sha256:6e94ee938289 · sujo
- `examples/csm-a2-v2.json` · sha256:e3a874ce18e4 · sujo
- `examples/csm-a2.json` · sha256:4c238de76063 · sujo
- `examples/csm-a3-v2.json` · sha256:eff2c2d11dea · sujo
- `examples/csm-a3.json` · sha256:683bccf051bd · sujo
- `examples/csm-a4-v2.json` · sha256:808e25435339 · sujo
- `examples/csm-a4.json` · sha256:8b1e8a863de6 · sujo
- `examples/csm-a5-v2.json` · sha256:bec2a40d2068 · sujo
- `AGENTS.md` · sha256:3d749d13d711 · citado
<!-- handoff-estado:fim -->
