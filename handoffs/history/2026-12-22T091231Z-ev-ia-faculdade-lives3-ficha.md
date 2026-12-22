# Handoff — 2026-12-22 — ficha do /explicavideo ia-faculdade-lives3 (IA e quem entra na faculdade)

## Projeto e escopo
Explicavideos, raiz `~/projetos/explicavideos`. Fase "ficha" do `/explicavideo` (v3 job 230701): entender o pedido do Nei, pesquisar, escrever roteiro e configs e preparar o bloco do avatar. Vídeo 16:9, viral, só lives3, 60 a 90 s, 1 bloco. Avatar, visual, render e publicação são das fases seguintes da cadeia.

## Objetivo atual
Ficha entregue. Critério de pronto: `plano ok`, `chamada ok`, crítico sem engano, manifesto com 1 bloco e `ficha.recibo` gravado. Todos atingidos.

## Estado aceito
- [confirmed] Roteiro de 8 cenas, 1.618 caracteres (~90 s) — evidência: arquivo: `textos/ia-faculdade-lives3/roteiro-pt.json`
- [confirmed] 1 bloco preparado (1.625 caracteres) — evidência: arquivo: `~/projetos/output/ia-faculdade-20261222/v1/blocos/manifest.json`
- [confirmed] Plano de 12 trechos, 8 com material real — evidência: teste: `checar_material.py plano` → plano ok
- [confirmed] Material: 14 fotos e 3 clipes marcados `real: true` — evidência: arquivo: `textos/ia-faculdade-lives3/material.json`
- [confirmed] A cadeia seguiu para o avatar às 05:26:57 — evidência: arquivo: `textos/ia-faculdade-lives3/cadeia.log`

## Proposto / tentado, não confirmado
- [unverified] Ensaio original do Gates: gatesnotes.com respondeu 403; trechos conferidos na EdWeek e na Fortune
- [unverified] "ela é mais Flávia" = "Elon Musk fala": leitura do ditado, sugerida nas regras do vigia
- [?] Andamento do avatar depois das 05:26:57 — ver as linhas novas do `cadeia.log`

## Decisões
- Abertura em pergunta do próprio Nei, com a manchete "A IA VAI TOMAR SEU PRIMEIRO EMPREGO?" (sugestão do crítico)
- Listão mantido na abertura, apesar da ressalva do crítico em manchete e escada (nota 8): a alegria dos aprovados é o pedido do Nei
- Musk só com a entrevista à The Economist (23/07/2026); as falas dele sobre faculdade (podcast do Kamath) ficaram fora
- Gates e Musk como previsão; Stanford e o relatório internacional como medição, sem afirmar causa

## Não fazer (restrições e travas)
- Não usar nada de `textos/ia-faculdade-lives3/material/nao-usar/` nem close de rosto dos aprovados — fonte: `textos/ia-faculdade-lives3/regras.md` e `textos/ia-faculdade-lives3/NOTAS.md`
- Não usar a transcrição do áudio do reel; creditar "Imagens: Correio do Povo" — fonte: `textos/ia-faculdade-lives3/regras.md`
- Não dizer que a IA vai acabar com tudo; separar previsão de fato — fonte: `textos/ia-faculdade-lives3/regras.md`
- Não reenviar ao HeyGen (retomar pelo id); avatar só pelo estúdio — fonte: `textos/ia-faculdade-lives3/CONTINUAR.md`
- YouTube pela fila do x3, não direto pelo yt-pubx — fonte: `textos/ia-faculdade-lives3/CONTINUAR.md`
- Sem API paga, sem ollama, não remover nada do Telegram — fonte: `textos/ia-faculdade-lives3/CONTINUAR.md`
- Na ficha: não instalar, não publicar, não fazer commit da produção, não tocar em outras produções, escrever só na pasta da produção — fonte: `prompts/bot-ficha.md`
- Mudar roteiro ou chamada invalida o bloco e a crítica; não mudar o manifesto depois de IDs gerados — fonte: `AGENTS.md`

## Arquivos alterados
- `textos/ia-faculdade-lives3/` — `chamada.json`, `chamada-candidatas.md`, `plano.json`, `roteiro-pt.json`, `yt.txt`, `pedido.json`, `material.json`, `v1.json`, `v2.json`, `RESUMO.md`, `NOTAS.md`, `ficha.recibo` e `material/`
- Pré-existentes, não tocados nesta sessão: `FALHAS.md`, `engine/v2/build_block.py`, `longrun/2026-10-11-perfil-viral/canal.md`
- Fora do projeto: `~/projetos/output/ia-faculdade-20261222/` — criado pelo prepare

## Memória e regras duráveis tocadas
- nenhuma

## Verificação
- Rodado: `python3 engine/v2/checar_material.py plano textos/ia-faculdade-lives3` → plano ok, 90 s estimados
- Rodado: `python3 engine/v2/checar_chamada.py textos/ia-faculdade-lives3` → chamada ok
- Rodado: `python3 engine/v2/critico_chamada.py textos/ia-faculdade-lives3` → rodada 4, nota 8, saída 0, "não" em manchete e escada
- Rodado: `python3 explica.py --config textos/ia-faculdade-lives3/v1.json prepare` → blocks 1, scenes 8, chars 1625
- Não rodado: avatar, visual, render e publicação — são das fases seguintes

## Estado em execução
- Processos em segundo plano: nenhum iniciado por esta sessão; a cadeia roda na unidade `ev-ia-faculdade-lives3` (estado atual não conferido)
- Servidores / portas: nenhum
- Worktrees / branches abertos: nenhum

## Perguntas abertas e adiados
- Aberta: nenhuma
- Adiado: portal e tópico no INEMA.IA — a sessão do vigia faz depois da publicação
- Adiado: o gancho de contexto pediu notas no canal.md de outra produção; ficaram em `textos/ia-faculdade-lives3/NOTAS.md`, pelo limite de escrita da ficha

## Pela metade
- Ficha: nada. Produção: última linha vista na cadeia foi "avatar"; faltam avatar, visual, render, entrega, portal e Telegram

## Próxima ação exata
Ler a última linha de `textos/ia-faculdade-lives3/cadeia.log` e seguir o `CONTINUAR.md`, porque a ficha acabou e o resto depende da cadeia. Se `ok:`, seguir para link, Telegram e portal, já pedidos pelo Nei; se `erro:`, ler o log da fase, sem reenviar ao HeyGen.

## Mapa de retomada
- `textos/ia-faculdade-lives3/CONTINUAR.md` — ordem do que falta e travas
- `textos/ia-faculdade-lives3/cadeia.log` — fase atual
- `textos/ia-faculdade-lives3/regras.md` — regras do vigia
- `textos/ia-faculdade-lives3/NOTAS.md` — limites das fontes e das imagens
- `textos/ia-faculdade-lives3/plano.json` — o que vai na tela em cada trecho
- `textos/ia-faculdade-lives3/RESUMO.md` — resumo enviado ao Nei

## Perguntas-teste
1. Qual é a tarefa atual e o critério de pronto? → Ficha do vídeo para o lives3, entregue com recibo e 1 bloco — fonte: `textos/ia-faculdade-lives3/ficha.recibo` — chave: `ia-faculdade-lives3`
2. Qual foi a última decisão e por quê? → Manter o listão na abertura, porque a alegria dos aprovados é o pedido do Nei — fonte: `textos/ia-faculdade-lives3/RESUMO.md` — chave: `listão`
3. O que não pode mudar? → Não usar imagens com rosto dos aprovados, separadas em nao-usar — fonte: `textos/ia-faculdade-lives3/NOTAS.md` — chave: `nao-usar`
4. O que está pela metade? → A produção, que estava na fase avatar — fonte: `textos/ia-faculdade-lives3/cadeia.log` — chave: `avatar`
5. Qual é a próxima ação, por quê, e ela precisa de aprovação? → Ler o cadeia.log e seguir o CONTINUAR.md; publicação, portal e Telegram já pedidos pelo Nei — fonte: `textos/ia-faculdade-lives3/CONTINUAR.md` — chave: `cadeia.log`

## Checagem de compartilhamento
- Sem segredos, tokens, cookies, dados pessoais ou endpoints privados: sim


<!-- handoff-estado:inicio -->
## Estado gravado pelo script (não editar)

Gravado por handoff-grava.py no momento do handoff. `--conferir` compara com o projeto agora.

- commit: a29942dc50dfea5f689d4bc105c4b0adf3df557a · branch: main
- arquivos sujos fora de handoffs/: 747 (lista cortada)
- `FALHAS.md` · sha256:cdbcbb5de9fc · sujo
- `engine/build_visual_block.py` · sha256:cad49c345580 · sujo
- `engine/v2/build_block.py` · sha256:75740a484452 · sujo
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
- `examples/al6-l1-v2.json` · sha256:60d78f282f07 · sujo
- `examples/al6-l1.json` · sha256:043dc719be74 · sujo
- `examples/al6-l11-v2.json` · sha256:46b8f6a4ba5e · sujo
- `examples/al6-l11.json` · sha256:25915cedf878 · sujo
- `examples/al6-l1s-v2.json` · sha256:4f55e2c3028b · sujo
- `examples/al6-l1s.json` · sha256:90431429db4a · sujo
- `examples/al6-l4-v2.json` · sha256:ef2fded90adb · sujo
- `examples/al6-l4.json` · sha256:aeebc049b558 · sujo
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
- `examples/como-funciona-l4-v2.json` · sha256:a5120b006b13 · sujo
- `examples/como-funciona-l4.json` · sha256:a1ca9807727e · sujo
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
- `textos/ia-faculdade-lives3/roteiro-pt.json` · sha256:12a2948c2b87 · citado
- `textos/ia-faculdade-lives3/material.json` · sha256:167088099f63 · citado
- `textos/ia-faculdade-lives3/cadeia.log` · sha256:82a55c0c39ab · citado
- `textos/ia-faculdade-lives3/regras.md` · sha256:3fb777a7b423 · citado
- `textos/ia-faculdade-lives3/NOTAS.md` · sha256:2fc86610535e · citado
- `textos/ia-faculdade-lives3/CONTINUAR.md` · sha256:6df2f8a1b49c · citado
- `prompts/bot-ficha.md` · sha256:95427722c3f5 · citado
- `AGENTS.md` · sha256:3d749d13d711 · citado
- `longrun/2026-10-11-perfil-viral/canal.md` · sha256:180858d11087 · citado
- `textos/ia-faculdade-lives3/plano.json` · sha256:0d2a0afd6bb1 · citado
- `textos/ia-faculdade-lives3/RESUMO.md` · sha256:3f5835e71cd8 · citado
- `textos/ia-faculdade-lives3/ficha.recibo` · sha256:01a4ba88ea99 · citado
<!-- handoff-estado:fim -->
