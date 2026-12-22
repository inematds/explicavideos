// Controle ÚNICO da cota diária do estúdio HeyGen (Nei, 20/12/2026). Importado pelos três robôs de envio:
// explicavideos/engine/heygen-studio.mjs, rtex/heygen/heygen-studio.mjs e r7ex/heygen/heygen-studio.mjs.
//
// 1. travaAntesDeAbrir(titulo): com um bloqueio de cota aberto (estado central
//    ~/.cache/inemaccbot/heygen-cota.json, sem "liberado"), sai com código 5 ANTES de abrir o navegador:
//    ninguém mais bate no estúdio até o vigia ver a cota voltar. Só passam os TESTE-COTA-* do próprio vigia.
//    Bloqueio com mais de 24 h é ignorado (o vigia pode ter morrido; melhor tentar do que parar tudo).
// 2. ligarDetector(pg, ...): o estúdio responde 429 no POST .../text_draft.generate quando a cota acaba e o aviso
//    some da tela antes da foto. Visto o 429 com a página ainda no editor, sai com código 5 e chama
//    `heygen-cota-confere.py --bloqueio <titulo>` (aviso 🟥 no v3 + retomada no continua). HEYGEN_SIMULA_COTA=1
//    responde o 429 dentro do navegador, para testar sem gastar nada.
// 3. teto de LOTE (Nei, 22/12/2026): no máximo 75 envios de lote em 24 h; o resto da cota fica para as edições diárias, que
//    nunca são barradas aqui. Conta e regra em ~/projetos/wifi/scripts/heygen_teto.py; os barrados voltam pelo continua.
// Código 5 = "nada foi gerado, pode religar quando a cota voltar". Escape: HEYGEN_COTA_IGNORA=1 pula as travas.
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';

const HOME = process.env.HOME;
const ESTADO = `${HOME}/.cache/inemaccbot/heygen-cota.json`;
const VIGIA = `${HOME}/projetos/wifi/scripts/heygen-cota-confere.py`;
const TETO = `${HOME}/projetos/wifi/scripts/heygen_teto.py`;
const VALIDADE_S = 24 * 3600;

export function bloqueioAberto() {
  try {
    const e = JSON.parse(readFileSync(ESTADO, 'utf8'));
    if (!e.bloqueio || e.liberado) return null;
    if (Date.now() / 1000 - e.bloqueio > VALIDADE_S) return null;
    return e;
  } catch { return null; }
}

function avisarVigia(titulo) {
  const r = spawnSync('python3', [VIGIA, '--bloqueio', titulo], { encoding: 'utf8', timeout: 120_000 });
  return r.status === 0 ? (r.stdout || '').trim().split('\n').pop() : `falhou: ${(r.stderr || r.error || '').toString().slice(-200)}`;
}

export function travaAntesDeAbrir(titulo) {
  if (titulo.startsWith('TESTE-COTA-') || process.env.HEYGEN_COTA_IGNORA === '1') return;
  const e = bloqueioAberto();
  if (!e) return barrarLoteAcimaDoTeto(titulo);
  console.log('VIGIA COTA', avisarVigia(titulo));
  console.error(`ERRO: COTA_DIARIA — cota diária do estúdio HeyGen esgotada desde ${e.bloqueio_txt || '?'}; "${titulo}" nem foi aberto, nada enviado; o vigia avisa 🟥 no v3 quando voltar, aí pode religar`);
  process.exit(5);
}

// Só o código 5 barra: sem o script, com erro ou demora, o envio segue como antes.
let reservado = '';
function barrarLoteAcimaDoTeto(titulo) {
  if (process.argv.includes('--seco')) return;   // ensaio não envia: não gasta vaga
  const r = spawnSync('python3', [TETO, 'pode', titulo, String(process.pid)], { encoding: 'utf8', timeout: 90_000 });
  if (r.status === 0) {   // vaga reservada; se o robô parar antes do Gerar (login, editor), ela volta
    reservado = titulo;
    process.on('exit', () => { if (reservado) spawnSync('python3', [TETO, 'solta', reservado, String(process.pid)], { timeout: 15_000 }); });
  }
  if (r.status !== 5) return;
  console.error(`ERRO: ${(r.stdout || 'TETO_LOTE').trim().replace(/\n/g, '; ')}; "${titulo}" nem foi aberto, nada enviado`);
  process.exit(5);
}

// Devolve `checar()`: chame depois de cada espera entre o Gerar e o fim. Sai com 5 se viu a cota.
export async function ligarDetector(pg, { titulo, antesDeSair = async () => {} }) {
  let visto = '';
  pg.on('response', (r) => {
    if (r.status() === 429 && r.request().method() === 'POST' && /text_draft\.generate/i.test(r.url())) {
      visto = r.url().slice(0, 160);
      r.text().then((t) => console.log(`COTA corpo do 429: ${t.replace(/\s+/g, ' ').slice(0, 300)}`)).catch(() => {});
    }
  });
  if (process.env.HEYGEN_SIMULA_COTA === '1') {
    await pg.route('**/text_draft.generate**', (rt) => rt.fulfill({ status: 429, contentType: 'application/json', body: '{"simulado":"cota diaria"}' }));
  }
  return async () => {
    reservado = '';   // chamado depois do clique no Gerar: pode ter pegado, a vaga fica contada
    if (!visto) return;
    // Só é "nada gerado" se a página ficou no editor; se saiu, o envio pode ter pegado: segue a conferência normal.
    if (!/create-v4|editor/.test(pg.url())) { console.log(`COTA 429 visto, mas a página saiu do editor: conferência normal (${visto})`); visto = ''; return; }
    console.log(`COTA 429 em ${visto}`);
    console.log('VIGIA COTA', avisarVigia(titulo));
    await antesDeSair();
    console.error(`ERRO: COTA_DIARIA — o HeyGen recusou o Gerar de "${titulo}" (429, cota diária do estúdio esgotada); nada foi gerado, o card ficou Draft; religar quando o vigia avisar que voltou`);
    process.exit(5);
  };
}
