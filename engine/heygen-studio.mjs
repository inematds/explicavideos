// Gera o vídeo de avatar no estúdio do HeyGen por SCRIPT — sem agente.
//
//   node scripts/heygen-estudio.mjs --titulo A32-jovens-v1 \
//     --fala-arquivo /tmp/fala.txt --perfil <dir> [--template TEMPLATE-AVATAR] [--seco]
//
// Faz o mesmo caminho que o prompt `fase-navega-avatar.md` descreve ao agente:
// busca o template, `Editar como Novo`, renomeia ANTES de tudo, troca a fala,
// `Gerar` e confirma no modal. As quatro diferenças que só um script consegue:
//
//  1. **Igualdade exata no nome do template.** A busca traz `TEMPLATE-AVATAR9`
//     e `-16` junto; o prompt manda o agente PARAR nesse caso porque ele não
//     tem como decidir. Aqui a decisão é `===`.
//  2. **O modal.** "Gerar" só ABRE a confirmação (resolução/formato/fps); quem
//     dispara é o "Enviar". Sem ele o vídeo fica `draft` para sempre e a fase
//     `baixar` espera 1h30 por um vídeo que nunca vem. Medido em 2026-08-06.
//  3. **Acento.** `type()` passa pelo CDP e escreve certo no tiptap — some toda
//     a receita de xclip/xdotool/ctrl+2/visibilityState, que era a maior seção
//     do prompt e a causa nº 1 de falha silenciosa.
//  4. **A fala vem de ARQUIVO**, nunca de argumento: texto acentuado dentro de
//     aspas de shell é a mesma classe de bug que a receita antiga tentava
//     evitar.
//
// Sai 0 com `RESULT: <titulo>` na última linha; 3 com `ERRO: <motivo>`;
// 4 com `ERRO: nada enviado` quando a página não abriu nem depois das repetições (pode religar);
// 5 com `ERRO: COTA_DIARIA` quando o HeyGen recusou o Gerar com 429 (cota diária do estúdio esgotada, 20/12/2026):
// nada foi gerado, o card fica Draft, o vigia heygen-cota é avisado e testa até voltar. Pode religar depois.
import { readFileSync } from 'node:fs';
import { chromium } from '/home/nmaldaner/projetos/inemaccbot/node_modules/playwright/index.mjs';
import { abrirPerfil } from './heygen-perfil.mjs';
import { criarBusca, anotarDemora, recomecarDepois, PaginaLenta, SEM_ENVIO } from './heygen-busca.mjs';

const arg = (n, d) => {
  const i = process.argv.indexOf(`--${n}`);
  return i > 0 && process.argv[i + 1] ? process.argv[i + 1] : d;
};
const TITULO = arg('titulo');
const PERFIL = arg('perfil');
const TEMPLATE = arg('template', 'TEMPLATE-AVATAR');
const SECO = process.argv.includes('--seco');   // para tudo antes do "Enviar"
const FALA = (() => {
  const f = arg('fala-arquivo');
  // fala SEMPRE em uma linha: com quebras o estúdio narra só o 1º bloco (Falso Gemini 22/11 = 18,9 s; tcj integrais 23/11 = 11 s)
  return f ? readFileSync(f, 'utf8').replace(/\s+/g, ' ').trim() : '';
})();

if (!TITULO || !PERFIL || !FALA) {
  console.error('ERRO: uso: --titulo <t> --perfil <dir> --fala-arquivo <arq> [--template <t>] [--seco]');
  process.exit(3);
}

const passo = (m) => console.log(`${new Date().toISOString().slice(11, 19)} ${m}`);
if(FALA.length>4500){console.error("ERRO: bloco excede teto local de4500 caracteres");process.exit(3);}
let ctx;
// Prova por envio (20/10/2026): capturas com o título no nome, para um envio não apagar a prova do outro.
const PROVA = `${process.env.HOME}/.cache/inemaccbot/heygen-prova/${new Date().toISOString().slice(0, 16).replace(/[:T]/g, '')}-${TITULO.replace(/[^\w.-]+/g, '_')}`;
const foto = async (nome) => {
  try { (await import('node:fs')).mkdirSync(PROVA, { recursive: true }); await pg.screenshot({ path: `${PROVA}/${nome}.png` }); } catch {}
};
const morrer = async (m) => {
  try { await pg.screenshot({ path: '/tmp/heygen-erro.png' }); } catch {}   // o que estava na tela quando parou (pg pode ainda não existir)
  await foto('erro');
  console.error(`PROVA: ${PROVA}`);
  await ctx?.close().catch(() => {});
  console.error(`ERRO: ${m}`);
  process.exit(3);
};

// COM JANELA sempre que houver uma tela — nem que a tela seja um Xvfb que
// ninguém olha.
//
// Custou o C#77: o HeyGen passou a barrar navegador headless. Ele não redireciona
// para o login — carrega a app INTEIRA, com avatar e nome da conta, e joga o
// modal "Continuar com o Google" por cima. Como a prova de sessão daqui é a
// barra de busca da tela de Projetos, o script lia isso como "não está logada
// neste perfil", e a fase morria acusando a credencial — que estava certa o
// tempo todo. Medido lado a lado no MESMO perfil: `headless: true` → modal de
// login; `headless: false` → logado, tanto na tela real quanto no Xvfb.
//
// Sem `DISPLAY` (VPS pelada, CI) cai no headless de antes: melhor tentar e
// falhar com a mensagem de sempre do que não rodar.
const COM_TELA = Boolean(process.env.DISPLAY);
passo(COM_TELA ? `com janela (DISPLAY=${process.env.DISPLAY})` : 'sem DISPLAY — headless');
ctx = await abrirPerfil(chromium, PERFIL, {
  headless: !COM_TELA,
  // `--password-store=basic`: é assim que o Chromium do snap cifra os cookies.
  // Sem isto a sessão do HeyGen parece deslogada.
  args: ['--password-store=basic', '--no-first-run', '--no-default-browser-check'],
  viewport: { width: 1440, height: 900 },
}, `envio "${arg('titulo')}"`);
const pg = ctx.pages()[0] ?? await ctx.newPage(); for(const extra of ctx.pages().slice(1))await extra.close();
pg.setDefaultTimeout(45_000);
const BUSCA = 'input[placeholder*="esquisar" i], input[placeholder*="earch" i]';

// A BUSCA agora nasce ESCONDIDA atrás de uma lupa.
//
// O HeyGen redesenhou a tela de Projetos (visto em 2026-08-26): a barra de
// busca virou um ícone, e o DOM passou a ter DOIS inputs com o mesmo
// placeholder — o `[0]` fica invisível para sempre e o `[1]` só aparece depois
// do clique. O script pegava `.first()`, ou seja, sempre o fantasma: o `fill`
// esperava 45s por um elemento que nunca ficaria visível e a fase morria com
// `locator.fill: Timeout`. Foi assim que as 36 fases do C#110 falharam de uma
// vez, com a sessão perfeitamente logada.
//
// Por isso `:visible` em vez de `.first()`: o que importa não é existir, é
// poder ser usado. E o clique na lupa é condicional — se um dia a barra voltar
// a nascer aberta, este código continua servindo.
const buscaVisivel = () => pg.locator(`${BUSCA}`).filter({ visible: true }).first();

async function abrirBusca() {
  if (await buscaVisivel().count()) return;
  const lupa = pg.getByRole('button', { name: /^(search|buscar|pesquisar)$/i }).first();
  if (!(await lupa.count())) await morrer('não achei a busca nem o botão de lupa na tela de Projetos');
  await lupa.click();
  await pg.waitForTimeout(1_500);
  if (!(await buscaVisivel().count())) await morrer('cliquei na lupa e a busca não apareceu');
}

async function buscar(termo) {
  await abrirBusca();
  const campo = buscaVisivel();
  await campo.fill('');
  await campo.fill(termo);
}
// Oferta de troca de plano ("Switch to Creator", "Your new plan"): o Nei NUNCA troca de plano.
// Só clica em "Keep my plan"/fechar; nunca no botão de aceitar. (09/10/2026)
async function recusarPlano() {
  const txt = (await pg.locator('[role=dialog]').allTextContents().catch(() => [])).join(' ');
  // Convite "Meet Avatar 6" (07/11/2026): manter o modelo atual, nunca "Try Avatar 6" (muda o modelo/custo).
  const manterModelo = pg.getByText(/^Keep current model$/i).first();
  if (await manterModelo.count().catch(() => 0)) {
    await manterModelo.click(); passo('convite Avatar 6 recusado (Keep current model)'); await pg.waitForTimeout(1_500);
  }
  // "The draft is being edited" (rascunho ainda aberto por uma sessão anterior): editar aqui. (07/11/2026)
  if (/draft is being edited/i.test(txt) || await pg.getByText(/The draft is being edited/i).count().catch(() => 0)) {
    await pg.getByRole('button', { name: /^Edit here$/i }).first().click(); passo('rascunho retomado (Edit here)'); await pg.waitForTimeout(2_000);
  }
  if (!/new plan|Switch to|Keep my plan/i.test(txt)) return;
  const manter = pg.getByRole('button', { name: /^(Keep my plan|Manter (meu )?plano)$/i }).first();
  if (await manter.count()) { await manter.click(); passo('oferta de troca de plano recusada'); }
  else { await pg.keyboard.press('Escape'); passo('oferta de troca de plano fechada (Esc)'); }
  await pg.waitForTimeout(1_500);
}
const CAMPO_TITULO = 'input[placeholder*="sem título" i], input[placeholder*="Untitled" i]';

const projetos = criarBusca({
  pg, titulo: TITULO, buscar, recusarPlano, passo,
  lupaOuBusca: async () => (await buscaVisivel().count()) || (await pg.getByRole('button', { name: /^(search|buscar|pesquisar)$/i }).count()),
  deslogado: () => morrer('a sessão do HeyGen não está logada neste perfil'),
});

try {
  passo('abrindo Projetos');
  await projetos.abrirProjetos();

  // Retomada: um rascunho com ESTE título é uma tentativa anterior que renomeou
  // e não gerou. Continuar dele evita deixar um segundo rascunho homônimo.
  const jaExiste = await projetos.contar(TITULO);   // zero só com a busca respondida: senão nasceria um 2º rascunho
  const rascunho = pg.getByText(TITULO, { exact: true }).first();
  const retomando = jaExiste > 0;
  if (retomando) {
    passo(`rascunho "${TITULO}" existe — continuando dele`);
    await rascunho.locator('xpath=ancestor::*[.//img or .//video][1]').click();
    await pg.waitForURL(/create-v4|editor/, { timeout: 60_000 });
    await pg.waitForTimeout(5_000); await recusarPlano();
  } else {
    passo(`buscando "${TEMPLATE}"`);
    const n = await projetos.contar(TEMPLATE);
    const alvo = pg.getByText(TEMPLATE, { exact: true });
    if (n !== 1) await morrer(`${n} cards com o nome exato "${TEMPLATE}" (esperado 1)`);

    const card = alvo.first().locator('xpath=ancestor::*[.//img or .//video][1]');
    const item = pg.getByText(/Editar como Novo|Edit as New/i).first();
    for (let t = 1; t <= 3 && !(await item.count()); t++) {  // o menu às vezes não abre no 1º clique (saudeviral 11/10)
      if (t > 1) { await pg.keyboard.press('Escape'); await pg.waitForTimeout(1_500); }
      await card.hover();
      await card.locator('button').first().click();     // o ⋮ do CARD
      await pg.waitForTimeout(1_200 * t);
    }
    if (!(await item.count())) await morrer('o menu do card não tem "Editar como Novo"');
    passo('Editar como Novo');
    await item.click();
    await pg.waitForURL(/create-v4|editor/, { timeout: 60_000 });
  }
  await pg.waitForTimeout(6_000);
  await recusarPlano();

  // O editor às vezes demora mais que os 6 s: espera até 60 s e recarrega o MESMO rascunho uma vez (nunca clona outro).
  const editorPronto = () => pg.locator(retomando ? '[contenteditable="true"] [data-node-view-content-react]' : CAMPO_TITULO).first();
  if (!(await editorPronto().count())) {
    const t0 = Date.now();
    await editorPronto().waitFor({ state: 'attached', timeout: 60_000 }).catch(async () => {
      passo('o editor não carregou em 60 s: recarregando o mesmo rascunho');
      await pg.reload({ waitUntil: 'domcontentloaded', timeout: 90_000 });
      await editorPronto().waitFor({ state: 'attached', timeout: 60_000 }).catch(() => {});
    });
    anotarDemora(TITULO, 'abrir o editor', Date.now() - t0 + 6_000, 1, (await editorPronto().count()) ? 'passou' : 'desistiu');
    await pg.waitForTimeout(3_000);
    await recusarPlano();
  }

  // TÍTULO PRIMEIRO: o clone nasce com o nome do template, e enquanto não
  // renomear existem dois `TEMPLATE-AVATAR` — a busca da rodada seguinte fica
  // ambígua e o passo do `!== 1` acima recusaria o fluxo inteiro.
  // Rascunho retomado já tem este título; o input "Untitled" fica escondido e o
  // clique estourava 45 s (reel REA 12/10). Só renomeia o clone novo.
  if (!retomando) {
    passo('renomeando');
    const campo = pg.locator(CAMPO_TITULO).first();
    if (!(await campo.count())) await morrer('campo de título não encontrado no estúdio');
    await campo.click();
    await campo.fill(TITULO);
    await campo.press('Tab');
    await pg.waitForTimeout(1_500);
  }

  passo('trocando a fala');
  const editor = pg.locator('[contenteditable="true"]').first();
  if (!(await editor.count())) await morrer('editor de script não encontrado');
  await editor.locator('[data-node-view-content-react]').first().click();
  await editor.press('ControlOrMeta+a');
  await editor.press('Backspace');
  await pg.keyboard.insertText(FALA);
  if (retomando) await editor.evaluate((e) => e.blur());  // sem o input do título visível
  else { const campo = pg.locator(CAMPO_TITULO).first(); await campo.click(); await campo.press('Tab'); }
  await pg.waitForTimeout(10000);
  await pg.waitForTimeout(2_000);

  // Conferência pelo DOM, não por screenshot: `read_page` mostra o placeholder
  // do título, não o valor.
  const conferido = await pg.evaluate((sel) => ({
    titulo: document.querySelector(sel)?.value ?? null,
    texto: Array.from(document.querySelectorAll('[contenteditable="true"] [data-node-view-content-react]')).map(x=>x.textContent).join(' ').trim(),
  }), CAMPO_TITULO);
  if (conferido.titulo !== TITULO) await morrer(`título ficou "${conferido.titulo}"`);
  console.log(JSON.stringify({url:pg.url(),chars:conferido.texto.length,ui:(await pg.locator('body').innerText()).slice(-1800)}));
  if (conferido.texto.replace(/\s+/g,' ').trim() !== FALA.replace(/\s+/g,' ').trim()) await morrer('a fala não entrou no editor');

  if (SECO) { console.log(JSON.stringify({url:pg.url(),ui:(await pg.locator('body').innerText()).slice(-1200),chars:conferido.texto.length})); await pg.screenshot({path:'/tmp/astra-studio-draft.png'}); passo('--seco: parando antes de gerar'); await ctx.close(); process.exit(0); }

  // 14/10: depois de trocar a fala o painel lateral às vezes fica em "Edit Voice" e esconde o Motion Engine;
  // volta para o painel Avatar (botão da barra direita) antes de conferir.
  if(!(await pg.locator('body').innerText()).includes('Avatar III')){
    // seta "←" à esquerda do título "Edit Voice" (não clicar em botão do painel: o último é "Update default settings")
    const ev=await pg.getByText('Edit Voice',{exact:true}).first().boundingBox().catch(()=>null);
    if(ev)await pg.mouse.click(ev.x-16,ev.y+ev.height/2);
    await pg.waitForTimeout(1_500);
    if(!(await pg.locator('body').innerText()).includes('Avatar III')){await pg.getByText('Avatar',{exact:true}).last().click({force:true}).catch(()=>{});await pg.waitForTimeout(2_500);}
  }
  if(!(await pg.locator('body').innerText()).includes('Avatar III'))await morrer('Avatar III não confirmado');
  // 14/10 (oscoach): com o painel "Edit Voice" aberto o Generate não envia e o rascunho fica parado.
  // Fecha o painel lateral antes de gerar, mesmo quando o Avatar III já aparece.
  if (await pg.getByText('Edit Voice', { exact: true }).first().isVisible().catch(() => false)) {
    const ev = await pg.getByText('Edit Voice', { exact: true }).first().boundingBox().catch(() => null);
    if (ev) await pg.mouse.click(ev.x - 16, ev.y + ev.height / 2);
    await pg.waitForTimeout(1_500);
    if (await pg.getByText('Edit Voice', { exact: true }).first().isVisible().catch(() => false)) {
      await pg.keyboard.press('Escape'); await pg.waitForTimeout(1_500);
    }
    if (await pg.getByText('Edit Voice', { exact: true }).first().isVisible().catch(() => false)) await morrer('painel Edit Voice não fechou antes do Gerar');
  }
  // Enviado de verdade = a página sai do editor OU o card em Projetos não é mais Draft.
  async function confirmarEnvio() {
    await sairSeCota();
    for (let i = 0; i < 15 && /create-v4|editor/.test(pg.url()); i++) await pg.waitForTimeout(2_000);
    if (!/create-v4|editor/.test(pg.url())) return;
    passo('ainda no editor: conferindo o card em Projetos');
    const urlEditor = pg.url();
    // aqui o Gerar já foi clicado: só CONFERE, com repetição; nunca reenvia.
    let achou;
    try { await projetos.abrirProjetos(); achou = await projetos.contar(TITULO); }
    catch (e) { if (e instanceof PaginaLenta) await morrer(`depois do Gerar não deu para conferir o card "${TITULO}" (página lenta): olhe Projetos no estúdio antes de reenviar`); throw e; }
    const t = pg.getByText(TITULO, { exact: true }).first();
    if (!achou) await morrer(`card "${TITULO}" não apareceu em Projetos depois do Gerar`);
    const txt = await t.locator('xpath=ancestor::*[.//img or .//video][1]').innerText().catch(() => '');
    if (/\b(Draft|Rascunho)\b/i.test(txt)) {
      // alerta vermelho no bot v3 com o nome do rascunho: o Nei gera à mão no estúdio (Nei, 19/10/2026)
      if (!SECO) {
        const { spawnSync } = await import('node:child_process');
        const r = spawnSync('python3', [`${process.env.HOME}/projetos/wifi/heygen-aviso/rascunho.py`, TITULO, urlEditor],
          { encoding: 'utf8', timeout: 150_000 });
        console.log('ALERTA RASCUNHO', r.status === 0 ? 'enviado ao v3' : `falhou: ${(r.stderr || r.error || '').toString().slice(-200)}`);
      }
      await morrer(`card "${TITULO}" ficou Draft: o Generate não enviou`);
    }
  }
  // Observação do envio (20/10/2026): erros de rede/console e avisos na tela entre o Gerar e a saída do editor.
  const avisosTela = async () => (await pg.locator('[role=alert], [role=status], [data-sonner-toast], [class*=toast i], [role=dialog]')
    .allInnerTexts().catch(() => [])).map((s) => s.replace(/\s+/g, ' ').trim()).filter(Boolean).join(' | ').slice(0, 600);
  // Cota diária (20/12/2026): o estúdio responde 429 no POST .../text_draft.generate e o aviso some antes da foto.
  // Antes o robô esperava 90 s, chamava de "Draft" e o chamador gravava o ID do RASCUNHO como vídeo (baixador 2 h à toa).
  let cotaDiaria = '';
  pg.on('response', (r) => {
    if (r.status() >= 400 && /heygen/.test(r.url())) console.log(`REDE ${r.status()} ${r.request().method()} ${r.url().slice(0, 160)}`);
    if (r.status() === 429 && r.request().method() === 'POST' && /text_draft\.generate/i.test(r.url())) {
      cotaDiaria = r.url().slice(0, 160);
      r.text().then((t) => console.log(`COTA corpo do 429: ${t.replace(/\s+/g, ' ').slice(0, 300)}`)).catch(() => {});
    }
  });
  // Teste sem gastar nada: HEYGEN_SIMULA_COTA=1 responde 429 no Gerar sem o pedido sair do navegador.
  if (process.env.HEYGEN_SIMULA_COTA === '1') await pg.route('**/text_draft.generate**', (rt) => rt.fulfill({ status: 429, contentType: 'application/json', body: '{"simulado":"cota diaria"}' }));
  const sairSeCota = async () => {
    if (!cotaDiaria) return;
    // Só é "nada gerado" se a página ficou no editor; se saiu, o envio pode ter pegado: segue a conferência normal.
    if (!/create-v4|editor/.test(pg.url())) { console.log(`COTA 429 visto, mas a página saiu do editor: conferência normal (${cotaDiaria})`); cotaDiaria = ''; return; }
    await foto('cota-diaria');
    console.log(`COTA 429 em ${cotaDiaria}`);
    const { spawnSync } = await import('node:child_process');
    const r = spawnSync('python3', [`${process.env.HOME}/projetos/wifi/scripts/heygen-cota-confere.py`, '--bloqueio', TITULO],
      { encoding: 'utf8', timeout: 120_000 });
    console.log('VIGIA COTA', r.status === 0 ? (r.stdout || '').trim().split('\n').pop() : `falhou: ${(r.stderr || r.error || '').toString().slice(-200)}`);
    console.log(`PROVA: ${PROVA}`);
    await ctx.close().catch(() => {});
    console.error(`ERRO: COTA_DIARIA — o HeyGen recusou o Gerar de "${TITULO}" (429, cota diária do estúdio esgotada); nada foi gerado, o card ficou Draft; religar quando o vigia avisar que voltou`);
    process.exit(5);
  };
  pg.on('console', (m) => { if (m.type() === 'error') console.log(`CONSOLE ${m.text().slice(0, 200)}`); });
  pg.on('pageerror', (e) => console.log(`PAGEERROR ${String(e).slice(0, 200)}`));
  await foto('01-antes-gerar');
  passo('Gerar');
  const gerar = pg.getByRole('button', { name: /^(Gerar|Generate)/i }).first();
  if (!(await gerar.count())) await morrer('botão Gerar não encontrado');
  await gerar.click();
  await pg.waitForTimeout(4_000);
  await sairSeCota();
  await foto('02-depois-gerar');
  await recusarPlano();
  // o modal pode demorar; e se vier outro aviso (ex.: "voice engine" da voz), ele aparece no erro
  for (let i = 0; i < 10 && !(await pg.getByRole('button', { name: /^(Enviar|Submit)$/i }).count()); i++) { await sairSeCota(); await pg.waitForTimeout(2_000); }
  // Desde 12/10 ~19:30 o Generate envia direto, sem modal: os 8 vídeos que "morreram" aqui foram gerados.
  const enviar = pg.getByRole('button', { name: /^(Enviar|Submit)$/i }).first();
  if (!(await enviar.count())) {
    await pg.screenshot({ path: '/tmp/heygen-submit-fim.png' }).catch(() => {});
    await foto('03-sem-modal');
    console.log('SEM MODAL: conferindo se o Generate enviou', pg.url(), `avisos=${await avisosTela()}`, `PROVA: ${PROVA}`);
    await confirmarEnvio();
    await ctx.close(); console.log(`RESULT: ${TITULO}`); process.exit(0);
  }
  console.log('MODAL', (await pg.locator('[role=dialog]').allTextContents()).join(' | ').slice(0,4000));
  await foto('03-antes-enviar');
  passo('Enviar');
  await enviar.click();
  // 90 s olhando a tela: foto a cada 5 s + avisos, até sair do editor (só então vai a Projetos).
  for (let i = 1; i <= 18; i++) {
    await pg.waitForTimeout(5_000);
    await sairSeCota();
    await foto(`04-obs-${String(i).padStart(2, '0')}`);
    console.log(`OBS ${i * 5}s url=${pg.url().slice(0, 90)} submit=${await enviar.isVisible().catch(() => false)} avisos=${await avisosTela()}`);
    if (!/create-v4|editor/.test(pg.url())) break;
    if (i === 2 && (await enviar.isVisible().catch(() => false))) break;   // modal ainda aberto: segue para as tentativas abaixo
  }
  // O Submit às vezes não pega e o card fica Draft (01/10, 11/10, 12/10): conferir que o modal fechou.
  for (let t = 2; t <= 3 && (await enviar.isVisible().catch(() => false)); t++) {
    console.log('MODAL AINDA ABERTO', (await pg.locator('[role=dialog]').allInnerTexts()).join(' | ').slice(0, 600));
    await pg.screenshot({ path: `/tmp/heygen-submit-${t}.png` }).catch(() => {});
    passo(`Enviar (tentativa ${t})`);
    await enviar.click({ force: true });
    await pg.waitForTimeout(8_000);
    await sairSeCota();
  }
  await pg.screenshot({ path: '/tmp/heygen-submit-fim.png' }).catch(() => {});
  await foto('05-fim');
  console.log('DEPOIS', pg.url(), (await pg.locator('body').innerText()).replace(/\s+/g, ' ').slice(0, 300));
  console.log(`PROVA: ${PROVA}`);
  await confirmarEnvio();

  await ctx.close();
  console.log(`RESULT: ${TITULO}`);
} catch (e) {
  // Só chega aqui como PaginaLenta antes do "Editar como Novo"/Gerar: nada foi criado nem enviado.
  if (e instanceof PaginaLenta) {
    try { await pg.screenshot({ path: '/tmp/heygen-erro.png' }); } catch {}
    await foto('erro-lento');
    await ctx.close().catch(() => {});
    const rc = await recomecarDepois(passo, e.message);
    if (rc === SEM_ENVIO && Number(process.env.HEYGEN_RODADA || 1) >= 3) console.error(`ERRO: nada enviado: a página do HeyGen não carregou em 3 rodadas (${e.message}); pode religar`);
    process.exit(rc);
  }
  await morrer((e && e.message ? e.message : String(e)).split('\n')[0].slice(0, 200));
}
