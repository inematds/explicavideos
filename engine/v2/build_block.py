"""Explicavideos v2 — monta um bloco HyperFrames a partir do roteiro visual (visual-v2/<key>.json).

Uso:
  EXPLICAVIDEOS_CONFIG=examples/oswork-v2.json python3 engine/v2/build_block.py 1 [--strict]

Cada cena do roteiro visual é uma lista de shots; todo tempo é uma DEIXA FALADA (trecho da fala da cena)
que é resolvida para segundos pela transcrição real (Whisper/Groq), nunca um número digitado.
Legenda = texto do roteiro (grafia correta) com os tempos da transcrição.
"""
from pathlib import Path
import json, re, sys, shutil, difflib, unicodedata, html, os, bisect

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
CONFIG = Path(os.environ.get('EXPLICAVIDEOS_CONFIG', PROJECT / 'examples/oswork-v2.json')).resolve()
CFG = json.loads(CONFIG.read_text())
ROOT = Path(CFG['output'])
RUNTIME = HERE / 'runtime'
E = html.escape

# Proporção do quadro (2.3): "16:9" (padrão, 1920×1080) ou "9:16" (1080×1920, Reels/Shorts).
# No 9:16 as cenas continuam desenhadas em 1920×1080 (todos os primitivos intactos); a área útil
# x 90–1420 é escalada para a largura de 1080 no topo, o avatar ocupa a faixa de baixo e a legenda
# fica entre os dois (zona segura das redes). Coluna direita (CENA n/N, PARA LEVAR) não aparece.
ASPECTS = {'16:9': (1920, 1080), '9:16': (1080, 1920)}

# Perfil de reel (2.4): contrato único do makeshorts (reel-profiles.json). Proporção NÃO define reel:
# só vale quando a config traz "reel_profile" (divulgacao | tutorial | mini-aula). A chave "profile"
# já é o perfil do navegador do HeyGen — por isso o nome é outro.
REEL_PROFILES = '~/projetos/makeshorts/.claude/skills/makeshorts/references/reel-profiles.json'


def reel_of(cfg):
    name = cfg.get('reel_profile')
    if not name:
        return None
    data = json.loads(Path(os.path.expanduser(cfg.get('reel_profiles', REEL_PROFILES))).read_text())
    if name not in data['profiles']:
        raise BuildError(f'reel_profile inválido {name!r}; use ' + ', '.join(data['profiles']))
    return dict(data['common'], name=name, version=data['version'], duration=data['profiles'][name]['duration'])


def aspect_of(cfg):
    a = str(cfg.get('aspect', '16:9')).strip()
    if a not in ASPECTS:
        raise BuildError(f'aspect inválido {a!r}; use ' + ' ou '.join(ASPECTS))
    return a


def frame(cfg):
    """(largura, altura, classe CSS do modo) do quadro final."""
    a = aspect_of(cfg)
    w, h = ASPECTS[a]
    return w, h, ('v916' if a == '9:16' else '')

SHOT_TYPES = {'bullets', 'hub', 'pipeline', 'orbs', 'podium', 'statement', 'radar', 'lanes', 'compare', 'chat', 'terminal',
              'filetree', 'counter', 'steps', 'quiz', 'timeline', 'flow', 'fields', 'keyword', 'module_intro', 'svg',
              'hook', 'media', 'diagrama'}
# perfil viral (2.9, PADRAO-VIRAL.md): peças de tela cheia do runtime/viral.js
AV_POSES = {'dir', 'esq', 'mini', 'mini-esq', 'alto-dir', 'alto-esq', 'grande', 'grande-esq', 'meia', 'meia-esq', 'maior'}
# Nei 04/12/2026 ("tá muito ruim ele pulando para todo lado… só o fato de aumentar às vezes já ajuda"): o avatar não
# troca mais de lado nem de altura. Toda pose cai no canto de baixo à direita: normal (dir), menor (mini) ou maior.
AV_CANTO = {'esq': 'dir', 'alto-dir': 'dir', 'alto-esq': 'dir', 'mini-esq': 'mini',
            'grande': 'maior', 'grande-esq': 'maior', 'meia': 'maior', 'meia-esq': 'maior'}
VIRAL_TYPES = {'capa', 'foto', 'capitulo', 'bignum', 'escala', 'barra', 'carimbo', 'cinetica', 'rosto', 'cta', 'mapa', 'ranking', 'colunas', 'linha'}
SHOT_TYPES |= VIRAL_TYPES
# 2.17 (Nei 21/10/2026): a regra de 2 s vale para IMAGEM; gráfico animado pode ficar mais tempo para dar para ler
GRAFICOS = {'linha', 'colunas', 'ranking', 'barra', 'escala', 'mapa'}
GRAFICO_MAX_S = 9.0
LEGENDA_CORES = ['#38BDF8', '#4ADE80']   # palavra falada em azul ou verde, uma cor por frase (Nei 28/12/2026: "sem o amarelo na legenda, vire padrão")
CALMO_MAX_S = 6.0   # "ritmo": "calmo": teto de uma mesma imagem na tela (perfil viral)
GRAFICO_MIN_S = 6.0   # Nei 19/11/2026: gráfico não some rápido
CAPA_MIN_S = float(os.environ.get('CAPA_MIN_S', '4.0'))   # D30 (24/11) 3 s → 4 s e trava (Nei 01/12/2026: "a manchete não pode sumir rápido")
# perfil interface (2.15, AUTHORING.md "Perfil interface"): peças do runtime/interface.js. Valem em qualquer perfil;
# o build só carrega interface.css/js quando o perfil é "interface" ou alguma delas aparece (roteiro antigo não muda).
IFACE_TYPES = {'tokens', 'probs', 'arcos', 'etapas'}
SHOT_TYPES |= IFACE_TYPES
OPENERS = ('hook', 'capa')   # nascem visíveis no frame 0 ("@start")
MEDIA_EXT = {'.png', '.jpg', '.jpeg', '.webp'}
VIDEO_EXT = {'.mp4'}   # clipe mudo curto: vira <video> estático na cena (2.8, refazvideo QKdH9DhlB1c)


def norm(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode())


def stamp(t):
    ms = round(t * 1000)
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


class BuildError(Exception):
    pass


# O ASR escreve de outro jeito o que o roteiro escreve por extenso: a sigla "IA" vira "inteligência artificial",
# "pro" vira "para o", "inema ponto club" vira "inema.club". Antes de casar, o lado falado é reescrito na forma
# do roteiro (dividindo o tempo da palavra entre as partes) — assim essas palavras não ficam "interpoladas".
ALIASES = [(('inteligencia', 'artificial'), ('IA',)), (('para', 'o'), ('pro',)), (('para', 'a'), ('pra',)),
           (('inemaclub',), ('inema', 'ponto', 'club')), (('inema', 'club'), ('inema', 'ponto', 'club'))]


def expand_aliases(words):
    out, i = [], 0
    toks = [norm(w['word']) for w in words]
    while i < len(words):
        for src, dst in ALIASES:
            n = len(src)
            if tuple(toks[i:i + n]) == src:
                s0, e0 = words[i]['start'], words[i + n - 1]['end']
                step = (e0 - s0) / len(dst)
                out.extend({'word': d, 'start': round(s0 + j * step, 3), 'end': round(s0 + (j + 1) * step, 3)} for j, d in enumerate(dst))
                i += n
                break
        else:
            out.append(words[i]); i += 1
    return out


class Timing:
    """Mapeia cada palavra do roteiro (texto correto) para o tempo medido na transcrição."""

    def __init__(self, scenes, words):
        self.tokens = []          # (texto original, norm, índice da cena)
        self.bounds = []
        for k, s in enumerate(scenes):
            self.bounds.append(len(self.tokens))
            for w in s['speech'].split():
                self.tokens.append((w, norm(w), k))
        self.bounds.append(len(self.tokens))
        words = expand_aliases(words)
        spoken = [norm(w['word']) for w in words]
        m = difflib.SequenceMatcher(None, [t[1] for t in self.tokens], spoken, autojunk=False)
        # Whisper escreve números em dígitos ("83%") e o roteiro por extenso: trecho trocado com dígito
        # no lado falado conta como acerto, com o tamanho do lado do roteiro (igual ao v1).
        numops = [(a1, a2, b1, b2) for op, a1, a2, b1, b2 in m.get_opcodes()
                  if op == 'replace' and any(re.search(r'\d', words[i]['word']) for i in range(b1, b2))]
        nums = [(a2 - a1, b2 - b1) for a1, a2, b1, b2 in numops]
        numidx = {i for a1, a2, _, _ in numops for i in range(a1, a2)}   # número por extenso ouvido em dígitos: casou
        hit = sum(b.size for b in m.get_matching_blocks()) + sum(a for a, _ in nums)
        self.ratio = 2 * hit / (len(self.tokens) + len(spoken) - sum(b for _, b in nums) + sum(a for a, _ in nums))
        mp = {}
        for b in m.get_matching_blocks():
            for i in range(b.size):
                mp[b.a + i] = b.b + i
        for a1, a2, b1, b2 in numops:   # número por extenso ouvido em dígito, 1 para 1: usa o tempo do dígito
            if a2 - a1 == b2 - b1:
                for j in range(a2 - a1):
                    mp[a1 + j] = b1 + j
        keys = sorted(mp)
        # palavras do roteiro que o ASR não casou: o tempo delas é interpolado — fica no relatório, não some
        self.unmatched = [(self.tokens[i][2], self.tokens[i][0]) for i in range(len(self.tokens)) if i not in mp and i not in numidx]
        self.t = []
        for i in range(len(self.tokens)):
            if i in mp:
                self.t.append(words[mp[i]]['start'])
                continue
            k = bisect.bisect_left(keys, i)
            lo = keys[k - 1] if k > 0 else None
            hi = keys[k] if k < len(keys) else None
            if lo is None and hi is None:
                self.t.append(0.0)
            elif lo is None:
                self.t.append(max(0.0, words[mp[hi]]['start'] - 0.3 * (hi - i)))   # nunca antes do 0 da fala
            elif hi is None:
                self.t.append(words[mp[lo]]['end'] + 0.3 * (i - lo - 1))
            else:
                a, b = words[mp[lo]]['end'], words[mp[hi]]['start']
                self.t.append(a + (b - a) * (i - lo) / (hi - lo))
        for i in range(1, len(self.t)):
            self.t[i] = max(self.t[i], self.t[i - 1])


def find_cue(timing, k, cue, cursor):
    """Retorna o índice global da primeira ocorrência da deixa na cena k, a partir de cursor (global)."""
    lo, hi = timing.bounds[k], timing.bounds[k + 1]
    occ = 1
    m = re.match(r'^(.*)#(\d+)$', cue)
    if m:
        cue, occ = m.group(1), int(m.group(2))
    cw = [norm(w) for w in cue.split() if norm(w)]
    if not cw:
        raise BuildError(f'deixa vazia: {cue!r}')
    seq = [t[1] for t in timing.tokens]
    for start in ([max(cursor, lo)] + ([lo] if cursor > lo else [])):
        found = 0
        for j in range(start, hi - len(cw) + 1):
            if seq[j:j + len(cw)] == cw:
                found += 1
                if found == occ:
                    return j, start != max(cursor, lo)
    raise BuildError(f'deixa não encontrada na cena: {cue!r}')


def words_of(text):
    return [w for w in re.sub(r'\*\*|\+\+|~~', '', str(text)).split() if w]


def resolve_scene(timing, k, scene_start, spec, warnings, n, strict):
    """Troca todas as deixas (campos 'at' e '*_at') por segundos relativos à cena."""
    lo = timing.bounds[k]
    rel = lambda gi: round(max(0.0, timing.t[gi] - scene_start), 3)

    def cue_time(v, cursor, where):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            if strict:
                raise BuildError(f'cena {n}: {where} usa segundos ({v}); use uma deixa falada')
            return float(v), cursor
        gi, back = find_cue(timing, k, str(v), cursor)
        if back:
            warnings.append(f'cena {n}: deixa {v!r} ({where}) está antes da deixa anterior')
        return rel(gi), gi

    def walk(obj, cursor, where):
        if isinstance(obj, dict):
            for key in list(obj.keys()):
                val = obj[key]
                if (key == 'at' or key.endswith('_at')) and isinstance(val, (str, int, float)) and not isinstance(val, bool):
                    obj[key], _ = cue_time(val, cursor, f'{where}.{key}')
                elif key == 'swaps_at' and isinstance(val, list):
                    obj[key] = [cue_time(v, cursor, where)[0] for v in val]
                else:
                    walk(val, cursor, f'{where}.{key}')
        elif isinstance(obj, list):
            for i, it in enumerate(obj):
                walk(it, cursor, f'{where}[{i}]')

    shots = spec.get('shots', [])
    cursor = lo
    for i, sh in enumerate(shots):
        if sh.get('type') not in SHOT_TYPES:
            raise BuildError(f'cena {n}: shot {i} tipo inválido {sh.get("type")!r}')
        if 'at' not in sh:
            raise BuildError(f'cena {n}: shot {i} sem deixa "at"')
        raw = sh['at']
        if sh['type'] in OPENERS and raw in ('@start', 'start'):
            # abertura do reel: t = 0 da cena. Só o hook aceita o marcador — "start" continua deixa normal nos outros
            sh['at'], gi = 0.0, cursor
        else:
            sh['at'], gi = cue_time(raw, cursor, f'shot{i}.at')
            cursor = gi if not isinstance(raw, (int, float)) else cursor
        # palavras da frase no tempo da fala (statement/podium)
        for field, holder in (('text', sh), ('question', sh)):
            if sh['type'] in ('statement', 'podium') and field in holder and isinstance(holder[field], str):
                holder['wt'] = word_times(timing, k, holder[field], gi, scene_start)
        if sh['type'] == 'statement' and isinstance(sh.get('then'), dict):
            th = sh['then']
            tat = th.get('at')
            walk_then_cursor = gi
            if isinstance(tat, str):
                tgi, _ = find_cue(timing, k, tat, gi)
                walk_then_cursor = tgi
            th['wt'] = word_times(timing, k, th.get('text', ''), walk_then_cursor, scene_start)
        rest = {kk: vv for kk, vv in sh.items() if kk != 'at'}
        walk(rest, gi, f'shot{i}')
        sh.update(rest)
    ats = [sh['at'] for sh in shots]
    if any(b < a for a, b in zip(ats, ats[1:])):
        raise BuildError(f'cena {n}: shots fora de ordem temporal {ats}')
    return shots


def check_diagrama(sh, n, i, warnings):
    """diagrama (2.14): referências válidas e escala de vídeo. Erro só no próprio tipo novo (nada antigo muda)."""
    where = f'cena {n}: shot {i} (diagrama)'
    nos = sh.get('nos') or []
    if not nos:
        raise BuildError(f'{where}: sem "nos"')
    ids = [nd.get('id') for nd in nos]
    if any(not x for x in ids) or len(set(ids)) != len(ids):
        raise BuildError(f'{where}: todo nó precisa de "id" único ({ids})')
    if len(nos) > 6:
        warnings.append(f'{where}: {len(nos)} nós — acima de 6 a letra encolhe; divida em dois diagramas')
    for nd in nos:
        if len(re.sub(r'\*\*|\+\+|~~', '', str(nd.get('label', '')))) > 22:
            warnings.append(f'{where}: rótulo {nd.get("label")!r} > 22 caracteres (use "sub" para o detalhe)')
    pares = set()
    for ed in sh.get('ligacoes') or []:
        if ed.get('de') not in ids or ed.get('para') not in ids:
            raise BuildError(f'{where}: ligação {ed.get("de")!r}→{ed.get("para")!r} cita nó inexistente')
        pares.add((ed['de'], ed['para']))
    for k, ps in enumerate(sh.get('passos') or []):
        if 'at' not in ps:
            raise BuildError(f'{where}: passo {k} sem deixa "at"')
        foco = ps.get('foco')
        if foco not in (None, 'todos') and any(x not in ids for x in ([foco] if isinstance(foco, str) else foco)):
            raise BuildError(f'{where}: passo {k} foco em nó inexistente {foco!r}')
        pk = ps.get('pacote')
        if pk and (pk.get('de'), pk.get('para')) not in pares and (pk.get('para'), pk.get('de')) not in pares:
            raise BuildError(f'{where}: passo {k} pacote {pk.get("de")!r}→{pk.get("para")!r} sem ligação entre os dois')
        for key in ('estado',):
            for nid in (ps.get(key) or {}):
                if nid not in ids:
                    raise BuildError(f'{where}: passo {k} estado de nó inexistente {nid!r}')
        for key, campo in (('nota', 'no'), ('troca', 'no')):
            if ps.get(key) and ps[key].get(campo) not in ids:
                raise BuildError(f'{where}: passo {k} {key} em nó inexistente {ps[key].get(campo)!r}')
        if ps.get('nota') and len(str(ps['nota'].get('texto', ''))) > 70:
            warnings.append(f'{where}: passo {k} nota com {len(ps["nota"]["texto"])} caracteres (máx. 70: a tela não repete a fala)')


def _media_path(src):
    p = Path(os.path.expanduser(str(src or '')))
    return p if p.is_absolute() else ROOT / 'media' / p


def _cobre(box, el):
    """Quanto da caixa do elemento fica dentro do destaque (0–1); 0 se o destaque passa de 4× o elemento."""
    ix = max(0.0, min(box[0] + box[2], el[0] + el[2]) - max(box[0], el[0]))
    iy = max(0.0, min(box[1] + box[3], el[1] + el[3]) - max(box[1], el[1]))
    area = el[2] * el[3]
    if area <= 0 or box[2] * box[3] > 4 * area:
        return 0.0
    return ix * iy / area


def check_highlights(sh, n, i, warnings):
    """Destaques do shot media no lugar certo (2.41.17; Nei 07/12/2026: "quando marca os bots ele marca errado").
    Tela renderizada de HTML traz ao lado <imagem>.caixas.json ({id: [x, y, w, h]} 0–1, do render.mjs do telas_pt):
    o destaque {"el": id, "at": …} pega a caixa do próprio elemento. x/y/w/h digitados numa imagem que tem
    .caixas.json e que não cobrem ≥ 85% de nenhum elemento viram aviso — foi assim que a caixa dos bots
    ficou em cima do título no "Qual bot você vai usar?"."""
    hls = sh.get('highlights') or []
    if not hls:
        return
    where = f'cena {n}: shot {i} (media)'
    side = _media_path(sh.get('src')).with_suffix('.caixas.json')
    caixas = {}
    if side.exists():
        try:
            caixas = {k: [float(v) for v in b] for k, b in json.loads(side.read_text()).items()}
        except (ValueError, TypeError, AttributeError) as e:
            raise BuildError(f'{where}: {side.name} ilegível ({e})')
    if not caixas and re.search(r'/media/(pt|en|es)/', str(sh.get('src', ''))) and any(r.get('el') is None for r in hls):
        warnings.append(f'{where}: tela renderizada ({Path(str(sh["src"])).name}) com destaque em número e sem {side.name} — '
                        f'renderize com o render.mjs do telas_pt (data-caixa) e use "el"')
    for k, r in enumerate(hls):
        if r.get('el') is not None:
            if not caixas:
                raise BuildError(f'{where}: destaque {k} usa "el" mas não existe {side.name} (renderize a tela com o render.mjs do telas_pt)')
            if r['el'] not in caixas:
                raise BuildError(f'{where}: destaque {k} "el": {r["el"]!r} não está em {side.name} ({", ".join(sorted(caixas))})')
            x, y, w, h = caixas[r['el']]
            pd = float(r.get('pad', 0.012))   # folga: a borda âmbar não encosta no texto do elemento
            x0, y0, x1, y1 = max(0.0, x - pd), max(0.0, y - pd), min(1.0, x + w + pd), min(1.0, y + h + pd)
            r['x'], r['y'], r['w'], r['h'] = round(x0, 4), round(y0, 4), round(x1 - x0, 4), round(y1 - y0, 4)
            continue
        if any(r.get(c) is None for c in 'xywh'):
            raise BuildError(f'{where}: destaque {k} sem "el" nem x/y/w/h')
        if caixas:
            box = [float(r[c]) for c in 'xywh']
            melhor, nome = max((_cobre(box, b), nm) for nm, b in caixas.items())
            if melhor < 0.85:
                warnings.append(f'{where}: destaque {k} (deixa {r.get("at")!r}) em x/y/w/h digitado não cobre nenhum elemento '
                                f'da tela (melhor: {nome!r}, cobre {melhor:.0%}) — use "el": "<id>" de {side.name}')


def check_iface(sh, n, i, warnings):
    """Peças do perfil interface (2.15): estrutura mínima e escala de vídeo. Só os tipos novos (nada antigo muda)."""
    where = f'cena {n}: shot {i} ({sh["type"]})'
    t = sh['type']
    if t == 'tokens':
        linhas = sh.get('linhas') or [sh]
        if not 1 <= len(linhas) <= 3:
            raise BuildError(f'{where}: "linhas" de 1 a 3')
        for j, ln in enumerate(linhas):
            P = ln.get('pedacos') or ([ln['texto']] if ln.get('texto') else [])
            if not P:
                raise BuildError(f'{where}: linha {j} sem "pedacos" nem "texto"')
            if len(P) > 12:
                warnings.append(f'{where}: linha {j} com {len(P)} pedaços (acima de 12 a letra fica pequena demais)')
            if ln.get('ids') and len(ln['ids']) != len(P):
                raise BuildError(f'{where}: linha {j} tem {len(ln["ids"])} ids para {len(P)} pedaços')
            if ln.get('texto') and ln.get('pedacos') and ''.join(ln['pedacos']) != ln['texto']:
                raise BuildError(f'{where}: linha {j}: os pedaços juntos não formam o texto ({"".join(ln["pedacos"])!r} ≠ {ln["texto"]!r})')
    elif t == 'probs':
        O = sh.get('opcoes') or []
        if not 2 <= len(O) <= 5:
            raise BuildError(f'{where}: "opcoes" de 2 a 5')
        if any(not isinstance(o.get('p'), (int, float)) or not 0 <= o['p'] <= 1 for o in O):
            raise BuildError(f'{where}: toda opção precisa de "p" entre 0 e 1')
        if sum(o['p'] for o in O) > 1.001:
            raise BuildError(f'{where}: as probabilidades somam {sum(o["p"] for o in O):.2f} (> 1)')
        if len(str(sh.get('contexto', ''))) > 38:
            warnings.append(f'{where}: contexto com {len(sh["contexto"])} caracteres (máx. 38 para caber com a palavra nova)')
    elif t == 'arcos':
        frases = [sh.get('frase', '')] + [ps['frase'] for ps in sh.get('passos') or [] if ps.get('frase')]
        if not frases[0]:
            raise BuildError(f'{where}: sem "frase"')
        if not sh.get('passos'):
            raise BuildError(f'{where}: sem "passos" (cada passo acende uma palavra e desenha os arcos)')
        frase = frases[0]
        for k, ps in enumerate(sh['passos']):
            frase = ps.get('frase') or frase
            ws = [norm(w) for w in str(frase).split()]
            def tem(ref):
                return (isinstance(ref, int) and 0 <= ref < len(ws)) or (isinstance(ref, str) and any(w == norm(ref) or w.startswith(norm(ref)) for w in ws))
            if ps.get('foco') is not None and not tem(ps['foco']):
                raise BuildError(f'{where}: passo {k} foco {ps["foco"]!r} não está na frase {frase!r}')
            for a in ps.get('arcos') or []:
                if not tem(a.get('para')):
                    raise BuildError(f'{where}: passo {k} arco para {a.get("para")!r} não está na frase {frase!r}')
            if ps.get('nota') and len(str(ps['nota'])) > 70:
                warnings.append(f'{where}: passo {k} nota com {len(ps["nota"])} caracteres (máx. 70)')
        for f in frases:
            if len(str(f)) > 44:
                warnings.append(f'{where}: frase {f!r} com {len(f)} caracteres (máx. 44: a letra encolhe)')
    elif t == 'etapas':
        I = sh.get('itens') or []
        if not 2 <= len(I) <= 7:
            raise BuildError(f'{where}: "itens" de 2 a 7')
        if not isinstance(sh.get('atual'), int) or not 1 <= sh['atual'] <= len(I):
            raise BuildError(f'{where}: "atual" precisa ser de 1 a {len(I)}')
        for it in I:
            if len(str(it)) > 26:
                warnings.append(f'{where}: item {it!r} > 26 caracteres')


def word_times(timing, k, text, gi, scene_start):
    """Para cada palavra da frase, o tempo em que ela é falada (se estiver na fala logo adiante)."""
    hi = timing.bounds[k + 1]
    out, j, last = [], gi, timing.t[gi] - scene_start
    for w in words_of(text):
        nw = norm(w)
        hit = None
        for x in range(j, min(hi, j + 14)):
            if timing.tokens[x][1] == nw and nw:
                hit = x
                break
        if hit is not None:
            last = timing.t[hit] - scene_start
            j = hit + 1
        else:
            last = last + 0.14
        out.append(round(max(0.0, last), 3))
    return out


EFFECT_KEYS = {'punch_at', 'strike_at'}   # pulso/risco: efeito, não informação nova (não conta no ritmo do reel)


def all_times(shots, words=True, effects=True):
    ts = []

    def walk(o):
        if isinstance(o, dict):
            for kk, vv in o.items():
                if (kk == 'at' or kk.endswith('_at')) and isinstance(vv, (int, float)):
                    if effects or kk not in EFFECT_KEYS:
                        ts.append(float(vv))
                elif kk == 'wt' and isinstance(vv, list):
                    if words:
                        ts.extend(vv)
                else:
                    walk(vv)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(shots)
    return sorted(ts)


def srt(caps, min_cue, max_words=None):
    """SRT sem sobreposição: o cue dura ao menos min_cue, mas nunca passa do início do próximo."""
    cues = []   # [início, fim, texto] — grupos com início coincidente viram um cue só (nunca fim ≤ início)
    for g in caps:
        s0, text = g['s'], ' '.join(w['w'] for w in g['w'])
        if cues and s0 < cues[-1][0] + 0.05:
            if max_words and len((cues[-1][2] + ' ' + text).split()) > max_words:
                # 2.35.15 (27/11/2026, cofre casaresiliente): juntar passaria do teto de palavras do QA;
                # o grupo vira cue próprio, logo depois do anterior (metade da duração dele, até 0,4 s)
                s0 = cues[-1][0] + max(0.05, min(0.4, (cues[-1][1] - cues[-1][0]) / 2))
            else:
                cues[-1][2] += ' ' + text
                cues[-1][1] = max(cues[-1][1], g['e'])
                continue
        if cues:
            cues[-1][1] = min(cues[-1][1], s0)
        cues.append([s0, max(g['e'], s0 + min_cue), text])
    return '\n'.join(f'{i + 1}\n{stamp(a)} --> {stamp(max(b, a + 0.05))}\n{t}\n' for i, (a, b, t) in enumerate(cues))


def copy_media(src, dest, n, i, allow_video=False):
    """Mídia local (print/foto do produto) congelada dentro do bloco: assets/media/. Sem rede no render."""
    if not src:
        raise BuildError(f'cena {n}: shot {i} sem "src"')
    p = Path(os.path.expanduser(str(src)))
    if not p.is_absolute():
        p = ROOT / 'media' / p
    if not p.exists():
        raise BuildError(f'cena {n}: mídia não encontrada {p}')
    if p.suffix.lower() in VIDEO_EXT and allow_video:
        import hashlib, subprocess
        (dest / 'assets/media').mkdir(parents=True, exist_ok=True)
        name = hashlib.sha256(p.read_bytes()).hexdigest()[:10] + '-' + p.name
        shutil.copy2(p, dest / 'assets/media' / name)
        poster = name[:-4] + '.poster.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(p), '-frames:v', '1', str(dest / 'assets/media' / poster)], check=True)
        return f'assets/media/{poster}', f'assets/media/{name}'
    if p.suffix.lower() not in MEDIA_EXT:
        raise BuildError(f'cena {n}: mídia {p.name} — use imagem ({", ".join(sorted(MEDIA_EXT))}); vídeo ainda não é suportado')
    (dest / 'assets/media').mkdir(parents=True, exist_ok=True)
    import hashlib
    name = hashlib.sha256(p.read_bytes()).hexdigest()[:10] + '-' + p.name   # /a/print.png ≠ /b/print.png
    shutil.copy2(p, dest / 'assets/media' / name)
    return (f'assets/media/{name}', None) if allow_video else f'assets/media/{name}'


def image_size(p):
    import subprocess
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(p)],
                         capture_output=True, text=True).stdout.strip().split(',')
    try:
        return int(out[0]), int(out[1])
    except (ValueError, IndexError):
        raise BuildError(f'mídia ilegível: {p.name}')


def fallback_shots(scene):
    """Cena sem roteiro visual: lista dos rótulos (garante que o bloco monta; o relatório acusa)."""
    labels = [l.split('\n')[0] for l in scene.get('labels', [])][:5] or [scene['title']]
    return [{'type': 'bullets', 'at': 1.2, 'items': [{'text': l, 'at': 2 + i * 3} for i, l in enumerate(labels)]}]


def captions(timing, starts, scene_ids, dur, max_words=7, max_chars=None):
    groups, cur = [], []
    toks = timing.tokens
    for i, (w, nw, k) in enumerate(toks):
        cur.append(i)
        nxt = i + 1 if i + 1 < len(toks) else None
        end = w[-1] in '.?!'
        gap = nxt is not None and timing.t[nxt] - timing.t[i] > 0.9
        chars = sum(len(toks[j][0]) + 1 for j in cur) + (len(toks[nxt][0]) if nxt is not None else 0)
        full = len(cur) >= max_words or (max_chars and chars > max_chars)
        if nxt is None or full or end or (w[-1] in ',:;' and len(cur) >= min(3, max_words)) or gap or toks[nxt][2] != k:
            groups.append(cur)
            cur = []
    out = []
    for g in groups:
        ws = []
        for i in g:
            s = timing.t[i]
            e = timing.t[i + 1] if i + 1 < len(toks) else min(dur, s + 0.6)
            ws.append({'w': toks[i][0], 's': round(s, 3), 'e': round(min(e, s + 1.2), 3)})
        out.append({'s': ws[0]['s'], 'e': ws[-1]['e'], 'w': ws})
    return out


INDEX = '''<!doctype html>
<html lang="{LANG}"><head><meta charset="utf-8">
<link rel="stylesheet" href="assets/v2.css">
<script src="assets/gsap.min.js"></script><script src="assets/CustomEase.min.js"></script><script src="assets/v2.js"></script>
<script>window.CAPS=__CAPS__;</script>
</head><body>
<div id="root" class="__MODE__" data-composition-id="main" data-width="__W__" data-height="__H__" data-duration="__DUR__">
 <div id="bg" class="full"><div class="bg-grad"></div><div id="bg-grid-wrap" data-layout-allow-overflow><div id="bg-grid" style="transform:rotateX(62deg)"></div></div><svg id="stars" width="__W__" height="__H__" viewBox="0 0 __W__ __H__"></svg><div class="vignette"></div></div>
__HOSTS__
 <div class="pip" id="pip"><video id="nei-v" class="clip" src="assets/avatar.mp4" muted playsinline data-start="0" data-duration="__DUR__" data-track-index="2"></video></div>
 <div class="pip-tag"><b>NEI MALDANER</b> · INEMA</div>
 <audio id="vo" src="assets/avatar.mp4" data-start="0" data-duration="__DUR__" data-track-index="3"></audio>
 <div id="caps"></div>
</div>
<script>
(function(){
 const tl=gsap.timeline({paused:true}),D=__DUR__;
 let seed=__SEED__;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
 let s='';for(let i=0;i<140;i++){const r=rnd()*1.6+.3;s+=`<circle cx="${(rnd()*__W__).toFixed(1)}" cy="${(rnd()*620).toFixed(1)}" r="${r.toFixed(2)}" fill="#bcd4ff" opacity="${(rnd()*.5+.1).toFixed(2)}"/>`;}
 document.getElementById('stars').innerHTML=s;
 tl.fromTo('#stars',{x:0},{x:-Math.min(400,D*.6),duration:D,ease:'none'},0);
 tl.fromTo('#bg-grid',{backgroundPosition:'0px 0px'},{backgroundPosition:'0px '+Math.round(D*16)+'px',duration:D,ease:'none'},0);
 const box=document.getElementById('caps');const PAL=window.CAPCORES;let fr=0;if(PAL)document.getElementById('root').classList.add('legcores');
 CAPS.forEach((g,i)=>{
  const d=document.createElement('div');d.className='cap';
  g.w.forEach(w=>{const sp=document.createElement('span');sp.textContent=w.w;d.appendChild(sp);});box.appendChild(d);
  const next=CAPS[i+1]?CAPS[i+1].s:g.e+.6,out=Math.min(next,g.e+.9);
  tl.fromTo(d,{opacity:0,y:14},{opacity:1,y:0,duration:.16,ease:'power2.out'},g.s);
  tl.to(d,{opacity:0,duration:.1},Math.max(g.s+.18,out-.1));
  [...d.children].forEach((sp,k)=>{const w=g.w[k];tl.to(sp,{color:PAL?PAL[fr%PAL.length]:'#ffb638',duration:.06},w.s);tl.to(sp,{color:PAL?'#ffffff':'#eef3ff',duration:.18},Math.max(w.s+.07,w.e));});
  if(/[.?!:]$/.test(g.w[g.w.length-1].w))fr++;
 });
 window.__timelines["main"]=tl;
})();
</script>
</body></html>
'''

SCENE = '''<!doctype html>
<html lang="{LANG}"><body><template>
<div id="{id}-root" class="v2-scene {mode}" data-composition-id="{id}" data-width="{W}" data-height="{H}" data-duration="{dur}">
<div class="v2-fit" data-layout-allow-overflow><div class="v2-stage" data-layout-allow-overflow>{videos}</div></div>
<script>V2.scene("{id}", {spec});</script>
</div>
</template></body></html>
'''


def viral_index(idx, rostos, fontes, marca, selo, capa=None, pip_t=None, pip_moves=None, poses=None):
    """Perfil viral: runtime viral.css/js, faixa de marca no topo, fonte do dado e avatar em MEIA tela nos "rosto"
    (nunca tela cheia, Nei 15/10/2026). pip_t (9:16 com "avatar_916": "pip"): a partir dele o avatar vira PiP no canto
    e a cena ocupa o quadro inteiro; pip_moves ("pip_move": true): o PiP fica no
    canto direito e, a cada 3 desses tempos, cresce 20% no mesmo canto e volta no seguinte (Nei 04/12/2026)."""
    head = '<script src="assets/v2.js"></script>'
    idx = idx.replace(head, head + '<link rel="stylesheet" href="assets/viral.css"><script src="assets/viral.js"></script>')
    fts = ''.join(f'<div class="fonte" id="ft{i}">{html.escape("Fonte: " + f[2])}</div>' for i, f in enumerate(fontes))
    topo = f'<div id="topo"><span>{html.escape(marca)}</span>' + (f'<span class="ao">{html.escape(selo)}</span>' if selo else '') + fts + '</div>'
    rich = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<span class="hl">\1</span>', html.escape(t))
    rtx = ''.join(f'<div class="rtx" id="rt{i}">{rich(r[2])}</div>' for i, r in enumerate(rostos) if r[2])
    cc = f'<div id="capa-cheia" style="background-image:url(\'{capa[0]}\')"></div>' if capa else ''
    idx = idx.replace(' <div id="caps"></div>', cc + ' <div id="caps"></div>\n ' + topo + rtx)
    js = ('<script>(function(){const tl=window.__timelines["main"],R=%s,F=%s,v9=document.getElementById("root").classList.contains("v916");'
          'const W=+document.getElementById("root").dataset.width,H=+document.getElementById("root").dataset.height;'
          'const pc=getComputedStyle(document.getElementById("pip")),sm={left:parseFloat(pc.left),top:parseFloat(pc.top),width:parseFloat(pc.width),height:parseFloat(pc.height),borderRadius:parseFloat(pc.borderTopLeftRadius)};'
          'const big=v9?{left:0,top:H/2,width:W,height:H/2,borderRadius:0}:{left:W/2,top:0,width:W/2,height:H,borderRadius:0};'
          # Nei 04/12/2026 ("tá muito ruim ele pulando para todo lado… só o fato de aumentar às vezes já ajuda"): o PiP
          # não troca mais de canto; fica no canto direito e, a cada 3 cenas, cresce no mesmo canto e volta na seguinte;
          # o topo fica parado (crescer para cima cobria a tabela no teste de 04/12) e ele cresce para a esquerda e para baixo
          'const P=%s,MV=%s,pg={left:W-380,top:H-520,width:340,height:440,borderRadius:24},pgB={left:W-460,top:H-525,width:420,height:485,borderRadius:26};'
          'const bi=i=>i>=0&&i%%3==1,cn=t=>bi(MV.filter(m=>t>=m-1e-3).length-1)?pgB:pg;'
          'if(P!==null){tl.fromTo("#pip",Object.assign({},sm),Object.assign({duration:.6,ease:"expo.inOut",immediateRender:false},pg),P);'
          'tl.fromTo("#caps",{left:40,top:1020,width:1000},{left:40,top:H-330,width:W-440,duration:.4,immediateRender:false},P);'
          'tl.fromTo("#caps .cap",{width:1000,fontSize:84},{width:W-440,fontSize:64,duration:.4,immediateRender:false},P);'
          'MV.forEach((m,i)=>{const b0=bi(i-1),b1=bi(i);if(b0===b1)return;const a0=b0?pgB:pg,a1=b1?pgB:pg,w0=b0?W-540:W-440,w1=b1?W-540:W-440;'
          'tl.fromTo("#pip",Object.assign({},a0),Object.assign({duration:.8,ease:"sine.inOut",immediateRender:false},a1),m);'
          'tl.fromTo("#caps",{width:w0},{width:w1,duration:.8,ease:"sine.inOut",immediateRender:false},m);'
          'tl.fromTo("#caps .cap",{width:w0},{width:w1,duration:.8,ease:"sine.inOut",immediateRender:false},m);});}'
          'const PO=%s,PR={dir:sm,esq:{left:40,top:600,width:580,height:440,borderRadius:30},mini:{left:1580,top:780,width:300,height:240,borderRadius:22},'
          '"mini-esq":{left:40,top:780,width:300,height:240,borderRadius:22},"alto-dir":{left:1300,top:110,width:580,height:440,borderRadius:30},'
          '"alto-esq":{left:40,top:110,width:580,height:440,borderRadius:30},grande:{left:1040,top:230,width:840,height:810,borderRadius:30},'
          '"grande-esq":{left:40,top:230,width:840,height:810,borderRadius:30},meia:{left:W/2,top:0,width:W/2,height:H,borderRadius:0},"meia-esq":{left:0,top:0,width:W/2,height:H,borderRadius:0},maior:{left:1155,top:490,width:725,height:550,borderRadius:30}},'
          'CL={esq:660,"mini-esq":380,"alto-esq":60,"grande-esq":900,"meia-esq":1000},CW={maior:1065,dir:1220,mini:1480,"alto-dir":1220,grande:960,meia:880,esq:1220,"mini-esq":1480,"alto-esq":1220,"grande-esq":960,"meia-esq":880};'
          'const pz=t=>{let r=null;PO.forEach(([a,n])=>{if(a<=t+1e-3)r=n});return r};'
          'PO.forEach(([a,n],i)=>{const p0=i?PO[i-1][1]:"dir";tl.fromTo("#pip",Object.assign({},PR[p0]),Object.assign({duration:.8,ease:"sine.inOut",immediateRender:false},PR[n]),a);'
          'tl.fromTo("#caps",{left:CL[p0]||60,width:CW[p0]||1220},{left:CL[n]||60,width:CW[n]||1220,duration:.8,ease:"sine.inOut",immediateRender:false},a);});'
          'R.forEach(([a,b])=>{const s0=(P!==null&&a>=P)?cn(a):(pz(a)?PR[pz(a)]:sm);tl.fromTo("#pip",Object.assign({},s0),Object.assign({duration:.35,ease:"expo.out",immediateRender:false},big),a);'
          'tl.fromTo("#pip",Object.assign({},big),Object.assign({duration:.3,ease:"expo.inOut",immediateRender:false},s0),Math.max(a+.4,b-.3));});'
          'R.forEach(([a,b,t,ta],i)=>{if(!t)return;tl.fromTo("#rt"+i,{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.3,ease:"back.out(2)",immediateRender:false},ta);tl.to("#rt"+i,{opacity:0,duration:.2},Math.max(ta+.3,b-.25));});'
          + ('tl.fromTo("#capa-cheia",{opacity:1,scale:1},{scale:1.06,duration:%.3f,ease:"none",immediateRender:true},0);tl.to("#capa-cheia",{opacity:0,duration:.25},%.3f);' % (max(.3, capa[1] - .25), max(0, capa[1] - .25)) if capa else '')
          # Nei 19/11/2026 (lives11 "fim do capitalismo": "a legenda está sobre a manchete"): no 9:16, enquanto a capa
          # cheia está na tela, a legenda fica embaixo (y H-330), fora da manchete desenhada; volta ao lugar quando a capa sai
          + ('if(v9){tl.fromTo("#caps",{top:H-330},{top:1020,duration:.25,ease:"expo.inOut",immediateRender:true},%.3f);}' % max(0, capa[1] - .25) if capa else '') +
          'F.forEach(([a,b],i)=>{tl.fromTo("#ft"+i,{opacity:0,y:-8},{opacity:1,y:0,duration:.25},a);tl.to("#ft"+i,{opacity:0,duration:.2},Math.max(a+.3,b-.2));});'
          '})();</script>') % (json.dumps(rostos), json.dumps([[a, b] for a, b, _ in fontes]), json.dumps(pip_t), json.dumps(pip_moves or []), json.dumps(poses or []))
    return idx.replace('</body></html>', js + '\n</body></html>')


def build(part, strict=False, spec_path=None, out=None):
    lang = CFG['languages'][0]
    W, H, mode = frame(CFG)
    reel = reel_of(CFG)
    if reel:
        if aspect_of(CFG) != '9:16':
            raise BuildError(f'reel_profile {reel["name"]!r} exige "aspect": "9:16" na config (está {aspect_of(CFG)})')
        mode = (mode + ' reel').strip()
    viral = CFG.get('profile_visual') == 'viral'
    if CFG.get('ritmo') not in (None, 'viral', 'calmo'):
        raise BuildError(f'"ritmo" desconhecido: {CFG["ritmo"]!r} (use "viral", o padrão, ou "calmo")')
    if viral:
        mode = (mode + ' viral').strip()
    iface = CFG.get('profile_visual') == 'interface'
    if iface:
        mode = (mode + ' iface').strip()
    usa_iface = iface
    VW, VH = (1080, 1150) if (viral and aspect_of(CFG) == '9:16') else (1920, 1080)
    rostos, fontes, capa_cheia, mapas = [], [], None, []
    poses = []   # "av" no shot (16:9, 2.24.11, 27/10/2026): o avatar troca de posição/tamanho e fica até o próximo "av"
    # 9:16 "avatar_916": "pip" (Nei 15/10/2026): até a cena "pip_cena" o avatar fica em meio tamanho (palco 1080×1150);
    # dela em diante vira PiP no canto e o palco ocupa o quadro inteiro (1080×1920).
    pip916 = viral and aspect_of(CFG) == '9:16' and CFG.get('avatar_916') == 'pip'
    pip_cena, pip_t = int(CFG.get('pip_cena', 2)), None
    pip_moves = []   # "pip_move": true: tempos das cenas seguintes; o PiP cresce no mesmo canto a cada 3 (Nei 04/12/2026)
    key = f'{lang}-b{part:02d}'
    # Relatório velho não pode sobreviver a um build que falhou no meio: o produtor o leria como aprovado.
    (ROOT / 'verification' / f'build-v2-{key}.json').unlink(missing_ok=True)
    manifest = json.loads((ROOT / 'blocos/manifest.json').read_text())
    block = next(b for b in manifest if b['language'] == lang and b['part'] == part)
    lesson = json.loads((ROOT / f'docs/lesson-{lang}.json').read_text())
    scenes = [lesson[i - 1] for i in block['scenes']]
    words = json.loads((ROOT / f'verification/transcript-{key}.json').read_text())['words']
    dur = float(json.loads((ROOT / 'verification/blocos-downloads.json').read_text())[key]['duration'])
    align = json.loads((ROOT / f'align/{key}.json').read_text())   # starts oficiais (mesmos do v1)
    starts = list(align['starts'][:len(scenes)])
    timing = Timing(scenes, words)
    if timing.ratio <= 0.90:
        raise BuildError(f'{key}: alinhamento baixo {timing.ratio:.3f}')
    spec_file = Path(spec_path) if spec_path else ROOT / 'visual-v2' / f'{key}.json'
    spec = json.loads(spec_file.read_text()) if spec_file.exists() else {'scenes': {}}
    dest = Path(out) if out else ROOT / 'final' / key
    # As composições antigas só são trocadas depois de TODAS as cenas validarem (build que falha no meio
    # não deixa o bloco pela metade): as novas ficam em `pending` até o fim.
    pending = []
    (dest / 'compositions').mkdir(parents=True, exist_ok=True)
    (dest / 'assets').mkdir(exist_ok=True)
    for f in RUNTIME.iterdir():
        shutil.copy2(f, dest / 'assets' / f.name)
    av = dest / 'assets/avatar.mp4'
    src_av = (ROOT / 'assets' / f'nei-{key}.mp4').resolve()
    if reel:
        # pacote autossuficiente: cópia real do avatar (symlink quebra se a pasta v1 sumir)
        if av.is_symlink() or not av.exists() or av.stat().st_size != src_av.stat().st_size:
            if av.is_symlink() or av.exists():
                av.unlink()
            shutil.copy2(src_av, av)
    else:
        if av.is_symlink() or av.exists():
            av.unlink()
        av.symlink_to(src_av)
    CRIT = {'ia', 'nei', 'nao', 'sem', 'so', 'zero', 'gratis', 'club', 'inema'}
    warnings, report, hosts = [], {'key': key, 'ratio': round(timing.ratio, 4), 'scenes': [],
                                   'interpolated': [{'scene': k + 1, 'word': w} for k, w in timing.unmatched]}, []
    if reel:
        crit = [w for k, w in timing.unmatched if norm(w) in CRIT]
        if crit:
            warnings.append(f'palavras críticas não ouvidas na transcrição (tempo interpolado): {", ".join(crit[:8])}')
        if len(timing.unmatched) > 0.10 * max(1, len(timing.tokens)):
            warnings.append(f'{len(timing.unmatched)} de {len(timing.tokens)} palavras com tempo interpolado (> 10%)')
    total = len(lesson)
    for k, (n, sc) in enumerate(zip(block['scenes'], scenes)):
        s0 = starts[k]
        s1 = starts[k + 1] if k + 1 < len(starts) else dur
        sdur = round(s1 - s0, 3)
        sVH, smode = VH, mode
        if pip916 and n >= pip_cena:
            sVH, smode = 1920, mode + ' pipfull'
            if pip_t is not None and CFG.get('pip_move'):
                pip_moves.append(round(s0, 3))
            pip_t = round(s0, 3) if pip_t is None else pip_t
        entry = spec.get('scenes', {}).get(str(n))
        fb = entry is None or not entry.get('shots')
        if fb:
            if strict and reel:
                raise BuildError(f'cena {n}: sem roteiro visual (--strict não aceita fallback no reel)')
            warnings.append(f'cena {n}: sem roteiro visual (fallback)')
            shots = fallback_shots(sc)
        else:
            shots = resolve_scene(timing, k, s0, json.loads(json.dumps(entry)), warnings, n, strict)
            # Trava (Nei 01/12/2026): no viral a capa do quadro 0 fica ≥ CAPA_MIN_S. Shots que entrariam antes saem; o último
            # deles entra em CAPA_MIN_S (antes era só aviso, e a capa do Astra sumia no segundo 2).
            if viral and k == 0 and len(shots) > 1 and shots[0]['type'] in OPENERS:
                cedo = [sh for sh in shots[1:] if sh['at'] < CAPA_MIN_S - 0.05]
                if cedo:
                    cedo[-1]['at'] = CAPA_MIN_S
                    shots = [shots[0], cedo[-1]] + [sh for sh in shots[1:] if sh not in cedo]
                    warnings.append(f'cena {n}: capa segurada até {CAPA_MIN_S:.0f}s ({len(cedo) - 1} shot(s) antes disso saíram)')
            if sc.get('svg'):
                for sh in shots:
                    if sh['type'] == 'svg' and not sh.get('svg'):
                        sh['svg'] = sc['svg']
        for i, sh in enumerate(shots):
            if sh['type'] == 'diagrama':
                check_diagrama(sh, n, i, warnings)
            if sh['type'] in IFACE_TYPES:
                check_iface(sh, n, i, warnings)
                usa_iface = True
            if sh['type'] == 'media':
                check_highlights(sh, n, i, warnings)
                sh['src'], vid = copy_media(sh.get('src'), dest, n, i, allow_video=True)
                sh['iw'], sh['ih'] = image_size(dest / sh['src'])
                if vid:
                    sh['vid'], sh['vidid'] = vid, f'v{i}'
            if sh['type'] == 'statement' and sh.get('src'):   # 2.16: imagem ilustrativa atrás da frase
                sh['src'] = copy_media(sh['src'], dest, n, i)
            if sh['type'] == 'hook' and sh.get('src'):   # 2.43.19: abertura também aceita clipe .mp4 (o 1º quadro vira o pôster)
                sh['src'], vid = copy_media(sh['src'], dest, n, i, allow_video=True)
                if vid:
                    sh['vid'], sh['vidid'] = vid, f'v{i}'
            if sh['type'] in VIRAL_TYPES and sh.get('src'):
                if viral and aspect_of(CFG) == '9:16' and sh.get('src_916'):
                    sh['src'] = sh['src_916']
                sh.pop('src_916', None)
                if sh['type'] == 'foto' and Path(os.path.expanduser(str(sh['src']))).suffix.lower() in VIDEO_EXT:
                    # clipe .mp4 em tela cheia (voo 3D do mapa, 15/10/2026): o viral.js põe o <video> no lugar da imagem
                    sh['src'], vid = copy_media(sh['src'], dest, n, i, allow_video=True)
                    sh['vid'], sh['vidid'], sh['vfull'] = vid, f'v{i}', True
                else:
                    sh['src'] = copy_media(sh['src'], dest, n, i)
            if sh['type'] == 'mapa':
                import mapa_geo   # contornos locais → SVG (perfil viral)
                sh['geo'] = mapa_geo.geo(sh, VW, sVH)
        if viral:
            # trechos absolutos: avatar em tela cheia ("rosto") e fonte do dado na faixa do topo
            for i, sh in enumerate(shots):
                j = i + 1
                while j < len(shots) and shots[j].get('keep'):
                    j += 1
                a, b = s0 + sh['at'], s0 + (shots[j]['at'] if j < len(shots) else sdur)
                if sh['type'] == 'capa' and k == 0 and aspect_of(CFG) == '9:16' and not CFG.get('capa_com_avatar'):
                    capa_cheia = [sh['src'], round(b, 3)]   # 9:16: a capa cobre o quadro inteiro (sobre o avatar) até o 1º corte
                if sh['type'] == 'mapa' or sh.get('vfull'):   # voo 3D de satélite também é mapa (área sólida = conteúdo)
                    mapas.append([round(a, 3), round(b, 3)])
                if sh.get('av'):
                    if sh['av'] not in AV_POSES or aspect_of(CFG) == '9:16':
                        raise BuildError(f'cena {n} shot {i}: "av" {sh["av"]!r} inválido (16:9; use {sorted(AV_POSES)})')
                    poses.append([round(a, 3), AV_CANTO.get(sh['av'], sh['av'])])
                if sh['type'] == 'rosto':
                    rostos.append([round(a, 3), round(b, 3), sh.get('txt', ''), round(s0 + sh.get('txt_at', sh['at'] + 0.3), 3)])
                if sh.get('fonte'):
                    fontes.append([round(a, 3), round(b, 3), sh['fonte']])
        videos = ''
        for i, sh in enumerate(shots):
            if sh.get('vid'):
                j = i + 1
                while j < len(shots) and shots[j].get('keep'):
                    j += 1
                t0 = sh['at']; t1 = min(sdur, (shots[j]['at'] if j < len(shots) else sdur) + 0.7)
                if sh.get('vfull'):
                    videos += (f'<video id="scene-{n:03d}-clip{i}" class="clip vr-vid" data-vid="{sh["vidid"]}" src="{sh["vid"]}" muted playsinline data-start="{round(t0, 3)}" '
                               f'data-duration="{round(t1 - t0, 3)}" data-track-index="{10 + i}" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover"></video>\n')
                    continue
                lab = bool(sh.get('label')); Y = 150 if lab else 170; Hh = 700 if lab else 780; Wd = 1330; X = 90
                if sh['type'] == 'hook':   # mesma caixa do .hk-img (v2.css)
                    X, Y, Wd, Hh = 87, 117, 1336, 846
                if sh.get('calm') and sh.get('iw') and sh.get('ih'):
                    w2 = min(Wd, Hh * sh['iw'] / sh['ih']); X += (Wd - w2) / 2; Hh = w2 * sh['ih'] / sh['iw']; Wd = w2
                videos += (f'<video id="scene-{n:03d}-clip{i}" class="clip" data-vid="{sh["vidid"]}" src="{sh["vid"]}" muted playsinline data-start="{round(t0, 3)}" '
                           f'data-duration="{round(t1 - t0, 3)}" data-track-index="{10 + i}" style="position:absolute;left:{X + 3:.1f}px;top:{Y + 3}px;'
                           f'width:{Wd - 6:.1f}px;height:{Hh - 6:.1f}px;object-fit:cover;border-radius:{28 if sh["type"] == "hook" else 22}px;opacity:{1 if sh["type"] == "hook" and t0 <= 0.05 else 0}"></video>\n')
        if reel and k > 0 and shots and shots[0]['at'] > 0.5:
            warnings.append(f'cena {n}: topo vazio por {shots[0]["at"]}s até o 1º shot (use uma deixa do começo da fala)')
        if reel and k == 0 and not (shots and shots[0]['type'] in OPENERS and shots[0]['at'] <= 0.05):
            msg = f'cena {n}: reel precisa abrir com shot "hook" em "start" (frame 0 completo)'
            if strict:
                raise BuildError(msg)
            warnings.append(msg)
        if (not reel and part == 1 and k == 0 and not CFG.get('cold_open') and not CFG.get('allow_cold_start')
                and not (shots and shots[0]['type'] in OPENERS and shots[0]['at'] <= 0.05)):
            # 2.6.6: no 16:9 o frame 0 também não pode nascer vazio — shot com "at" 0 ainda entra animado e o 1º frame
            # sai só com o fundo (trilogia gestão de agentes, 08/10/2026). Só o "hook" nasce visível em t = 0.
            msg = (f'cena {n}: o vídeo abre sem gancho — 1º shot "hook" em "@start", ou "cold_open" na config (abertura com '
                   'thumb + frase de impacto montada depois); "allow_cold_start": true só se for de propósito')
            if strict:
                raise BuildError(msg)
            warnings.append(msg)
        if viral:
            # PADRAO-VIRAL: nunca > 2 s sem troca de conteúdo; "ritmo": "calmo" (Nei 28/12/2026) dá tempo de sentir a cena
            limit = CALMO_MAX_S if CFG.get('ritmo') == 'calmo' else 2.0
            ts = [0.0] + all_times(shots, words=False, effects=False) + [sdur]
            # clipe .mp4 em tela cheia (voo 3D) é movimento contínuo: conta como troca a cada 1 s enquanto aparece
            for i, sh in enumerate(shots):
                if sh.get('vfull'):
                    j = i + 1
                    while j < len(shots) and shots[j].get('keep'):
                        j += 1
                    fim = shots[j]['at'] if j < len(shots) else sdur
                    ts += [x / 10 for x in range(int(sh['at'] * 10), int(fim * 10), 10)]
            ts = sorted(ts)
        elif reel:
            # no reel conta só troca de conteúdo (at/*_at), não palavra aparecendo (wt); e a cauda inteira
            limit = reel['rhythm']['static_review_s']
            ts = [0.0] + all_times(shots, words=False, effects=False) + [sdur]
        else:
            limit = 10
            ts = [0.0] + all_times(shots) + [sdur - 2]
        gaps = [(round(a, 1), round(b - a, 1)) for a, b in zip(ts, ts[1:]) if b - a > limit]
        if viral and k == 0 and len(shots) > 1 and shots[0]['type'] in OPENERS and shots[1]['at'] < CAPA_MIN_S - 0.05:
            warnings.append(f'cena {n}: a capa fica só {shots[1]["at"]:.1f}s (mín. {CAPA_MIN_S:.0f}s, D30): ponha a deixa do 2º shot '
                            f'numa palavra dita depois de {CAPA_MIN_S:.0f}s')
        if viral and k == 0 and len(shots) > 1 and shots[0]['type'] in OPENERS and (CFG.get('capa_segura') or shots[0]['type'] == 'hook'):
            # "capa_segura" (Nei 15/10/2026: "o texto inicial tem que ficar mais segundos aberto"): a capa parada
            # de propósito não conta como trecho sem troca
            gaps = [(a, g) for a, g in gaps if a >= shots[1]['at'] - 0.05]
        if viral:
            # gráfico (linha/colunas/ranking/barra/escala/mapa) no ar: vale o teto do gráfico, não os 2 s da imagem
            def no_grafico(a):
                ativo = [sh for sh in shots if sh['at'] <= a + 0.05]
                # 2.22.11: foto com "leitura": true (recorte de tela com tradução, refazvideo 23/10/2026) = tempo de ler
                return bool(ativo) and (ativo[-1]['type'] in GRAFICOS or bool(ativo[-1].get('leitura')))
            gaps = [(a, g) for a, g in gaps if not (no_grafico(a) and g <= GRAFICO_MAX_S)]
        for a, g in gaps:
            warnings.append(f'cena {n}: {g}s sem mudança visual a partir de {a}s (limite {limit}s)')
        if viral:
            # Nei 19/11/2026 ("quando coloca um gráfico ele não pode sumir rápido; pode ficar no ar e os números
            # aparecerem embaixo"): gráfico/diagrama fica ≥ GRAFICO_MIN_S na tela (ou até o fim da cena); o ritmo vem
            # do que entra nele (itens, cont), não de trocar de tela
            for i, sh in enumerate(shots):
                if sh['type'] not in GRAFICOS | {'diagrama'} or sh.get('cont') or sh.get('keep'):
                    continue
                j = i + 1
                while j < len(shots) and (shots[j].get('cont') or shots[j].get('keep')):
                    j += 1
                fim = shots[j]['at'] if j < len(shots) else sdur
                if fim - sh['at'] < min(GRAFICO_MIN_S, sdur - sh['at']) - 0.05:
                    warnings.append(f'cena {n}: shot {i} ({sh["type"]}) fica só {fim - sh["at"]:.1f}s na tela (mín. {GRAFICO_MIN_S:.0f}s): '
                                    'deixe o gráfico no ar e faça os números entrarem nele, em vez de trocar de tela')
        sid = f'scene-{n:03d}'
        S = {'lang': lang, 'n': n, 'total': total, 'chapter': sc['chapter'], 'title': sc['title'], 'takeaway': sc.get('takeaway') if entry is None or entry.get('takeaway', True) is not False else None,
             'dur': sdur, 'shots': shots, 'reel': bool(reel), 'header': (entry or {}).get('header')}  # True liga no reel; False tira o cabeçalho da cena no 16:9 (2.13.10)
        if viral:
            S.update(viral=True, vw=VW, vh=sVH)
            if CFG.get('ritmo') == 'calmo':
                S['calmo'] = True
        if iface:
            S['iface'] = True
        if viral and entry and entry.get('fundo'):
            S['fundo'] = copy_media(entry['fundo'], dest, n, 'fundo')
        if entry and isinstance(entry.get('takeaway'), str):
            S['takeaway'] = entry['takeaway']
        pending.append((dest / 'compositions' / f'{sid}.html', SCENE.format(id=sid, dur=sdur, LANG=lang, W=W, H=H, mode=smode, videos=videos, spec=json.dumps(S, ensure_ascii=False).replace('</', '<\\/'))))
        hosts.append(f' <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{s0}" data-duration="{sdur}" data-track-index="1"></div>')
        report['scenes'].append({'scene': n, 'start': s0, 'dur': sdur, 'shots': [sh['type'] for sh in shots], 'fallback': fb, 'max_gap': max([b - a for a, b in zip(ts, ts[1:])] or [0])})
    for old in (dest / 'compositions').glob('*.html'):
        old.unlink()
    for path, content in pending:
        path.write_text(content)
    caps = captions(timing, starts, block['scenes'], dur,
                    max_words=3 if viral else (reel['captions']['max_words'] if reel else 7),
                    max_chars=(18 if aspect_of(CFG) == '9:16' else 24) if viral else (reel['captions']['max_chars'] if reel else None))
    idx = INDEX.replace('__CAPS__', json.dumps(caps, ensure_ascii=False)).replace('__DUR__', str(dur)).replace('__HOSTS__', '\n'.join(hosts)).replace('__SEED__', str(7 + part)).replace('{LANG}', lang)
    idx = idx.replace('__W__', str(W)).replace('__H__', str(H)).replace('__MODE__', mode)
    if usa_iface:
        head = '<script src="assets/v2.js"></script>'
        idx = idx.replace(head, head + '<link rel="stylesheet" href="assets/interface.css"><script src="assets/interface.js"></script>')
    legenda = CFG.get('legenda') or ('cores' if viral else 'amarela')   # 2.47.22: "cores" é o padrão do perfil viral; "amarela" = a de antes
    if legenda == 'cores':
        idx = idx.replace('<script>window.CAPS=', f'<script>window.CAPCORES={json.dumps(LEGENDA_CORES)};window.CAPS=', 1)
    elif legenda != 'amarela':
        raise BuildError(f'"legenda" desconhecida: {legenda!r} (use "cores" ou "amarela")')
    if viral:
        idx = viral_index(idx, rostos, fontes, CFG.get('marca', 'INEMA'), CFG.get('selo_topo', ''), capa_cheia, pip_t, pip_moves, poses)
    if CFG.get('sem_avatar'):
        # 2.23.11 (Nei, 23/10/2026: "uma versão sem avatar e outra com"): a voz do avatar fica, a imagem some;
        # legenda na largura toda. Não use shot "rosto" nesta versão (o build reprova).
        if rostos:
            raise BuildError('sem_avatar: o visual tem shot "rosto" (avatar em meia tela); troque por outra peça')
        idx = idx.replace('</head>', '<style>#pip,.pip,.pip-tag{display:none!important}'
                          '#caps{left:40px!important;width:1000px!important}#caps .cap{width:1000px!important}</style></head>', 1)
        report['sem_avatar'] = True
    report['aspect'] = aspect_of(CFG)
    report['rostos'] = [r[:2] for r in rostos]
    report['mapas'] = mapas   # o qa_viral não mede 'área lisa' em mapa (oceano/terra sólidos são informação)
    report['reel_profile'] = reel and {'name': reel['name'], 'contract_version': reel['version']}
    (dest / 'index.html').write_text(idx)
    (dest / 'captions.srt').write_text(srt(caps, reel['captions']['min_cue_s'] if reel else 0.5,
                                          max_words=3 if viral else (reel['captions']['max_words'] if reel else None)))
    (dest / 'alignment.json').write_text(json.dumps(align, indent=2))
    (dest / 'hyperframes.json').write_text(json.dumps({'$schema': 'https://hyperframes.heygen.com/schema/hyperframes.json', 'paths': {'blocks': 'compositions', 'assets': 'assets'}, 'media': {'autoProxy': True}, 'authoringSkill': 'general-video'}, indent=2))
    hv = CFG.get('hyperframes', '0.8.77')
    (dest / 'package.json').write_text(json.dumps({'name': f'explica-v2-{key}', 'private': True, 'type': 'module', 'scripts': {'check': f'npx --yes hyperframes@{hv} check', 'render': f'npx --yes hyperframes@{hv} render'}}, indent=2))
    report['warnings'] = warnings
    # O produtor exige isto no reel (render_guard.build_problem): strict rodado e nenhum aviso.
    report['validation'] = {'strict': bool(strict), 'ok': bool(strict) and not warnings}
    (ROOT / 'verification').mkdir(exist_ok=True)
    (ROOT / 'verification' / f'build-v2-{key}.json').write_text(json.dumps(report, indent=2, ensure_ascii=False))
    return report


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    strict = '--strict' in sys.argv
    opt = dict(a.split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
    try:
        r = build(int(args[0]), strict=strict, spec_path=opt.get('--spec'), out=opt.get('--out'))
    except BuildError as e:
        print('ERRO:', e)
        sys.exit(2)
    print(json.dumps({'key': r['key'], 'ratio': r['ratio'], 'scenes': len(r['scenes']), 'warnings': r['warnings']}, indent=1, ensure_ascii=False))
    # --strict no reel reprova de verdade: qualquer aviso bloqueia. Fora do reel mantém o comportamento
    # antigo (avisos não mudam o código de saída) para não quebrar as filas em produção.
    if strict and r['warnings'] and (r.get('reel_profile') or CFG.get('profile_visual') == 'viral'):
        print('REPROVADO (--strict): corrija os avisos acima')
        sys.exit(3)
