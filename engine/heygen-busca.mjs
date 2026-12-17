// Espera inteligente da tela de Projetos do HeyGen (Nei, 17/12/2026: "sim pode fazer e sempre q demorar anota").
//
// Antes: espera fixa de 4 s, uma olhada só, e "0 cards com o nome exato" com a página ainda carregando.
// Agora: olha a tela até 20 s e segue assim que a busca responde; não respondeu, recarrega e repete (3 vezes).
// Só vale ANTES do Gerar: nada aqui cria, gera ou reenvia vídeo.
// O mesmo arquivo existe em explicavideos/engine (original), r7ex, rtex, depoviral e gitbombando (heygen/).
import { existsSync } from 'node:fs';
import { homedir } from 'node:os';
import { spawn, spawnSync } from 'node:child_process';

const URL_PROJETOS = 'https://app.heygen.com/projects';
export const TETO_MS = 20_000;          // por tentativa
const PAUSAS = [10_000, 30_000];        // entre as 3 tentativas
const LENTO_MS = 8_000;                 // o normal é 1 a 3 s; acima disso fica anotado
export const SEM_ENVIO = 4;             // código de saída: a página não abriu, NADA foi enviado (pode religar)

export class PaginaLenta extends Error {}

// Uma linha por dia no LIMITES.md do wifi (só nesta máquina; sem o script, segue calado).
export function anotarDemora(titulo, onde, ms, tentativas, desfecho) {
  console.log(`LENTO ${onde}: ${(ms / 1000).toFixed(0)} s, ${tentativas} tentativa(s), ${desfecho}`);
  const s = process.env.HEYGEN_ANOTA || `${homedir()}/projetos/wifi/heygen-aviso/anota_demora.py`;
  if (existsSync(s)) spawnSync('python3', [s, titulo, onde, String(Math.round(ms / 1000)), String(tentativas), desfecho], { timeout: 30_000 });
}

export function criarBusca({ pg, titulo, buscar, lupaOuBusca, recusarPlano, passo, deslogado }) {
  const pausa = (ms) => pg.waitForTimeout(ms);
  const corpo = () => pg.locator('body').innerText().catch(() => '');

  async function abrir() {
    await pg.goto(URL_PROJETOS, { waitUntil: 'domcontentloaded', timeout: 90_000 });
    for (const fim = Date.now() + TETO_MS; Date.now() < fim; await pausa(500)) {
      if (await lupaOuBusca()) { await pausa(1_500); await recusarPlano(); return; }
      if (/\/login|\/signin/.test(pg.url()) || /(Continue with|Continuar com o) Google/i.test(await corpo())) await deslogado();
    }
    throw new PaginaLenta('a tela de Projetos não carregou');
  }

  // Quantos cards têm EXATAMENTE este nome. Zero só com prova de que a busca respondeu.
  async function umaBusca(termo) {
    let respondeu = 0;
    const ouvir = (r) => {
      try {
        const u = new URL(r.url());
        if (u.pathname.endsWith('/project/items') && u.searchParams.get('name_filter') === termo && r.ok()) respondeu = Date.now();
      } catch {}
    };
    pg.on('response', ouvir);
    try {
      const t0 = Date.now();
      await buscar(termo);
      while (Date.now() - t0 < TETO_MS) {
        await pausa(500);
        const txt = await corpo();
        const carregando = /(•\s*){3,}/.test(txt);      // quadros cinza: só sobram os pontinhos
        if (carregando) continue;
        const n = await pg.getByText(termo, { exact: true }).count();
        if (respondeu && Date.now() - respondeu > 700) {
          if (n) return n;
          if (/found matching/i.test(txt) && txt.includes(termo)) return 0;
          if (Date.now() - respondeu > 4_000) return 0;
        }
        // se o HeyGen mudar o endereço da busca, a tela parada por 6 s com o card à vista ainda vale
        if (!respondeu && n && Date.now() - t0 > 6_000) return n;
      }
    } finally { pg.off('response', ouvir); }
    throw new PaginaLenta(`a busca por "${termo}" não respondeu`);
  }

  async function comRepeticao(onde, fn, recarregar) {
    const t0 = Date.now();
    for (let t = 1; ; t++) {
      try {
        if (t > 1 && recarregar) await abrir();
        const r = await fn();
        const ms = Date.now() - t0;
        if (t > 1 || ms > LENTO_MS) anotarDemora(titulo, onde, ms, t, 'passou');
        return r;
      } catch (e) {
        const lenta = e instanceof PaginaLenta || /Timeout|net::ERR/i.test(e?.message ?? '');
        if (!lenta) throw e;
        if (t > PAUSAS.length) { anotarDemora(titulo, onde, Date.now() - t0, t, 'desistiu'); throw new PaginaLenta(`${onde}: ${e.message.split('\n')[0]} (${t} tentativas)`); }
        passo(`${onde}: ${e.message.split('\n')[0]}; repito em ${PAUSAS[t - 1] / 1000} s (${t + 1}/${PAUSAS.length + 1})`);
        await pausa(PAUSAS[t - 1]);
      }
    }
  }

  return {
    abrirProjetos: () => comRepeticao('abrir Projetos', abrir, false),
    contar: (termo) => comRepeticao(termo === titulo ? 'buscar o título' : 'buscar o modelo', () => umaBusca(termo), true),
  };
}

// 3 tentativas não bastaram e nada foi enviado: fecha o navegador (solta a fila para os outros) e
// recomeça do zero 10 min depois, até 2 vezes. Para quem chamou é um envio só, no mesmo log.
export async function recomecarDepois(passo, motivo) {
  const rodada = Number(process.env.HEYGEN_RODADA || 1);
  const min = Number(process.env.HEYGEN_RODADA_MIN || 10);
  if (rodada >= 3) return SEM_ENVIO;
  passo(`${motivo}. Nada foi enviado; recomeço em ${min} min (rodada ${rodada + 1}/3)`);
  await new Promise((r) => setTimeout(r, min * 60_000));
  const filho = spawn(process.execPath, process.argv.slice(1), { stdio: 'inherit', env: { ...process.env, HEYGEN_RODADA: String(rodada + 1) } });
  for (const s of ['SIGTERM', 'SIGINT', 'SIGHUP']) process.prependListener(s, () => filho.kill(s));
  return new Promise((r) => filho.on('exit', (c) => r(c ?? 3)));
}
