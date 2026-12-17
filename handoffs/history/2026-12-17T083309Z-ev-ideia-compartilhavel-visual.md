# Handoff — 2026-12-17 — Fase visual do short "Ideia compartilhável" concluída e liberada para o render

## Projeto e escopo
Projeto `~/projetos/explicavideos`. Produção `guia-ideia-short`, id `ideia-compartilhavel-short-20261216`, só 9:16, canal lives24. O pedido foi executar a fase "visual" do `/explicavideo`: roteiro visual v2 seguindo `plano.json`, imagens, strict, check, portão do material, `VISUAL.md`, `VISUAL-OK` e recibo. Render e publicação são da fase `entrega`.
Pasta da ficha: `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short`. Saída: `~/projetos/output/ideia-compartilhavel-short-20261216`.

## Objetivo atual
Fase visual entregue. Critério de pronto: strict com 0 avisos, `hyperframes check` com 0 erros, `visual ok` no portão do material e recibo gravado. Cumprido.

## Estado aceito
- [confirmed] Roteiro visual com 25 shots em 5 cenas, avatar de 44,4 s — arquivo: `~/projetos/output/ideia-compartilhavel-short-20261216/v2-916/visual-v2/pt-b01.json`
- [confirmed] Strict, portão do material e check aprovados na versão final — teste: `visual/passa.sh` → `warnings: []`, `visual ok`, `Check passed`
- [confirmed] Recibo, resumo e liberação gravados — arquivo: `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/recibo-visual.txt` (mais `VISUAL.md` e `VISUAL-OK` na mesma pasta)
- [confirmed] 4 imagens geradas no Codex em tentativa anterior, 0 falhas; 3 usadas, `cliente-celular.png` ficou de fora — arquivo: `~/projetos/output/ideia-compartilhavel-short-20261216/media/imagens.log`

## Proposto / tentado, não confirmado
- [?] Andamento da fase `entrega` (render e publicação no lives24) — não verificado nesta sessão; checar `fluxo.log` na pasta da ficha
- [unverified] Nota de apelo da versão final — o juiz deu 5 (meta 7) antes das três correções de legibilidade e não foi rodado de novo

## Decisões
- Capa com a foto real da confeiteira e a manchete "SEU CLIENTE NÃO FILMA A SUA ENTREGA" — regra da foto real na capa
- Em "gente nova" entra a imagem gerada dos amigos vendo o vídeo, em vez de repetir o bolo — casa com a fala; o plano previa só material real nesse trecho
- "NINGUÉM GARANTE VIRAL" virou "SEM GARANTIA DE VIRAL" — a última linha ficava atrás do avatar
- Nome do guia subiu para y 1030 e o rodapé do print do pedido mestre escurece — não encostar no avatar nem ficar sob a legenda
- Não refazer por causa da nota de apelo — o próprio `qa_viral.py` informa que é sugestão e não barra (ordem do Nei de 16/12/2026)

## Não fazer (restrições e travas)
- Não instalar, atualizar nem remover nada na máquina — fonte: pedido desta fase, `prompt-visual.md` na pasta da ficha
- Na fase visual: não renderizar o vídeo final, não publicar, não enviar, não commitar — fonte: `prompt-visual.md`
- Nada ao HeyGen; não mexer no `v1/` nem em outras produções — fonte: `prompt-visual.md`
- Imagens só pelo Codex da assinatura, nenhuma API paga — fonte: `prompt-visual.md`
- Não dizer "5 elementos": o guia atual tem 6 critérios — fonte: `pedido.json` na pasta da ficha
- Não apresentar a livraria como exemplo do método, nem prometer viralização — fonte: `plano.json` e `pedido.json`
- Nunca pedir palavra ou link no vídeo; manter o fecho exato do pedido — fonte: `pedido.json`

## Arquivos alterados
- Dentro do projeto: nenhum por esta sessão além deste handoff; as alterações sujas do repositório já existiam
- Fora do projeto: `~/projetos/output/ideia-compartilhavel-short-20261216/visual/gerar_visual.py` — troca do shot "gente nova", do print e da manchete
- Fora do projeto: `~/projetos/output/ideia-compartilhavel-short-20261216/visual/compor.py` — posição do nome do guia e rodapé escuro do print
- Fora do projeto: `~/projetos/output/ideia-compartilhavel-short-20261216/media/` — `gente-nova-topo.png` e `guia-pedido-mestre-fade.png`
- Fora do projeto: `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/` — `VISUAL.md`, `VISUAL-OK`, `recibo-visual.txt` e recortes refeitos em `material/`

## Memória e regras duráveis tocadas
- nenhuma

## Verificação
- Rodado: `bash ~/projetos/output/ideia-compartilhavel-short-20261216/visual/passa.sh` (versão final) → strict `warnings: []`; material real 65%, último real 44,4 s, maior trecho sem real 9,3 s, 21 imagens distintas, `visual ok`; check com 0 erros, 0 avisos, 1 info de sobreposição em 12,6 s, contraste 33/33
- Rodado: `python3 engine/v2/qa_viral.py --previa=<saída>/v2-916/final/pt-b01 --pasta=<ficha>` (antes das correções) → nota 5, 1 de 4 públicos para, registrado como observação que não barra
- Rodado: `hyperframes snapshot` em 27 instantes e depois em 8 instantes corrigidos → quadros olhados; os três defeitos de legibilidade sumiram
- Não rodado: render do MP4 e QA do MP4 — são da fase `entrega`
- Não rodado: nova prévia de apelo após as correções — a nota não barra

## Estado em execução
- Processos em segundo plano: nenhum desta sessão (os três que iniciei terminaram com código 0)
- Servidores / portas: nenhum
- Worktrees / branches abertos: nenhum

## Perguntas abertas e adiados
- Aberta: nenhuma que bloqueie
- Adiado: críticas do juiz (abertura parada; anuncia 3 truques sem mostrar nenhum) — sugestão, não barra

## Pela metade
- nada na fase visual

## Próxima ação exata
Nenhuma na fase visual. O fluxo do bot segue com a `entrega`, que renderiza e publica no lives24. Se for retomar, primeiro ler `fluxo.log` na pasta da ficha para saber em que ponto ela está. Este handoff não autoriza render nem publicação manual.

## Mapa de retomada
- `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/plano.json` — o plano que guiou o visual
- `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/VISUAL.md` — resumo entregue
- `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/fluxo.log` — andamento das fases
- `~/projetos/output/ideia-compartilhavel-short-20261216/visual/gerar_visual.py` — fonte do roteiro visual
- `engine/v2/PADRAO-VIRAL.md` — regras do perfil

## Perguntas-teste
1. Qual é a tarefa atual e o critério de pronto? → fase visual do short, com strict, check e portão do material aprovados; concluída — fonte: `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/VISUAL.md` — chave: `strict ok`
2. Qual foi a última decisão e por quê? → trocar a manchete para "SEM GARANTIA DE VIRAL", porque a anterior ficava atrás do avatar — fonte: `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/VISUAL.md` — chave: `SEM GARANTIA`
3. O que não pode mudar (restrição do usuário ou trava)? → o guia tem 6 critérios, não 5 elementos — fonte: `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/pedido.json` — chave: `6 critérios`
4. O que está pela metade? → nada na fase visual; render e publicação são da entrega — fonte: `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/prompt-visual.md` — chave: `entrega`
5. Qual é a próxima ação, por quê, e ela precisa de aprovação? → ler o andamento da entrega antes de qualquer coisa; leitura não precisa de aprovação, render ou publicação manual precisam — fonte: `~/projetos/output/guia-videos/guia-ideia-compartilhavel/ev-short/fluxo.log` — chave: `fluxo.log`

## Checagem de compartilhamento
- Sem segredos, tokens, cookies, dados pessoais ou endpoints privados: sim


<!-- handoff-estado:inicio -->
## Estado gravado pelo script (não editar)

Gravado por handoff-grava.py no momento do handoff. `--conferir` compara com o projeto agora.

- commit: 7cddba4f413042ec43d50821a9e2932c5561a566 · branch: main
- arquivos sujos fora de handoffs/: 712 (lista cortada)
- `FALHAS.md` · sha256:39ab8ecb97be · sujo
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
- `examples/csm-a1-v2.json` · sha256:79f5be7a983a · sujo
- `examples/csm-a1.json` · sha256:6e94ee938289 · sujo
- `examples/csm-a2-v2.json` · sha256:e3a874ce18e4 · sujo
- `examples/csm-a2.json` · sha256:4c238de76063 · sujo
- `examples/csm-a3-v2.json` · sha256:eff2c2d11dea · sujo
- `examples/csm-a3.json` · sha256:683bccf051bd · sujo
- `examples/csm-a4-v2.json` · sha256:808e25435339 · sujo
- `engine/v2/PADRAO-VIRAL.md` · sha256:b059c7afddb8 · citado
<!-- handoff-estado:fim -->
