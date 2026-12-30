#!/usr/bin/env python3
"""Relatório da manhã dos críticos: UMA mensagem por dia no v3.

Nei, 22/12/2026, sobre as 12 mensagens com 53 vídeos: "eleger apenas o que eu daria conta, o que seria útil para você, e
claro uma estatística de tudo". A mensagem leva:
  1. três vídeos curtos que ainda estão na fila, para ele dizer se publicaria, sem ver a nota dos críticos (teste às cegas);
  2. a estatística do dia inteiro em poucas linhas;
  3. só o que precisa de alguém: vídeo pronto que ficou fora da fila e o que os vigias deixaram parado.
A ficha de cada vídeo (link, o que os três críticos disseram) continua, no arquivo do dia, em
~/.local/share/explicavideos/relatorios/AAAA-MM-DD.md. Sem vídeo para julgar e sem alerta, não manda nada.

Antes de montar: tenta de novo os vídeos que falharam ao entrar na fila (recoloca_fila.py) e roda o crítico visual nos
que ainda não têm nota, com hora para acabar (em 21/12 foram 79, um por vez, e o limite de 1 h matou o relatório).

O voto dele volta pelo v3 (skill votos-criticos) e fica em relatorios/votos.jsonl ao lado do que os críticos disseram.

Uso: relatorio_criticos.py [--horas=24] [--sem-envio] [--sem-visual] [--sem-fila] [--hoje=AAAA-MM-DD]
         --sem-envio mostra a mensagem e grava em <dia>.ensaio.md; não toca no arquivo do dia nem na fila
     relatorio_criticos.py --voto="1 sim, 2 não confuso, 3 sim" [--dia=AAAA-MM-DD]   (aceita também o nº da msg do v3)
     relatorio_criticos.py --placar
"""
import datetime as dt
import glob
import hashlib
import json
import os
import re
import signal
import sqlite3
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EV = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EV / "engine/v2"), str(EV / "bot")]
import recoloca_fila  # noqa: E402
from criticos_modo import OBSERVAR_ATE  # noqa: E402

OUT = Path.home() / "projetos/output"
WIFI = Path.home() / "projetos/wifi"
X3 = Path.home() / "projetos/yt-pub-x3/data/x3.db"
GUARDA = Path.home() / ".local/share/explicavideos/relatorios"
LIMITE_MSG = 3800
PARALELO, ORCAMENTO, TETO = 1, 35 * 60, 300   # críticos visuais ao mesmo tempo (2 só depois de medir: em 21/12 o pico foi 1,9 de 2 GB); segundos para começar o último; teto de cada um
CURTO = 60        # segundos: até aqui o vídeo cabe na manhã do Nei
META_VOTOS = 30   # teste às cegas pedido em wifi/revisor-falhas-analise-2026-12-12.md


def opt(nome, padrao=None):
    for a in sys.argv[1:]:
        if a == f"--{nome}":
            return True
        if a.startswith(f"--{nome}="):
            return a.split("=", 1)[1]
    return padrao


def ler(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


def aviso_prazo(hoje):
    ate = dt.date.fromisoformat(OBSERVAR_ATE)
    falta = (ate - hoje).days
    arq = "explicavideos/engine/v2/criticos_modo.py (OBSERVAR_ATE)"
    if falta < 0:
        return "Só barram engano na chamada e defeito técnico; as notas (chamada e apelo) são sugestão (Nei 12 e 16/12/2026)."
    if falta <= 1:
        quando = "HOJE" if falta == 0 else "AMANHÃ"
        return (f"🟥 O modo só registra vence {quando} ({ate:%d/%m}). Depois disso os críticos voltam a barrar. "
                f"Para estender, mude a data em {arq}.")
    return f"Críticos só registrando, sem barrar, até {ate:%d/%m} (faltam {falta} dias)."


def links(pasta):
    out = []
    for f in sorted(pasta.glob("youtube-*.txt")):
        vid = f.read_text().strip().split()[0] if f.read_text().strip() else ""
        if vid:
            fmt = f.stem.rsplit("-", 1)[-1]
            canal = f.stem.split("-")[1]
            url = vid if vid.startswith("http") else (f"https://youtube.com/shorts/{vid}" if "916" in fmt or "9x16" in fmt
                                                       else f"https://www.youtube.com/watch?v={vid}")
            out.append(f"{canal}: {url}")
    for f in sorted(pasta.glob("x3-item-*.txt")):
        item = "".join(ch for ch in f.read_text() if ch.isdigit())
        canal = f.stem.split("-")[2] if f.stem.count("-") >= 3 else "?"
        if not item:
            continue
        url = None
        try:
            con = sqlite3.connect(f"file:{X3}?mode=ro", uri=True)
            r = con.execute("SELECT url FROM entregas WHERE item_id=? AND status='feito' AND url LIKE '%youtu%' "
                            "ORDER BY concluido_em DESC LIMIT 1", (int(item),)).fetchone()
            con.close()
            url = r[0] if r else None
        except sqlite3.Error:
            pass
        out.append(f"{canal}: {url}" if url else f"{canal}: na fila do x3 (item {item}), sem link ainda")
    return out


def notas_chamada():
    """id da produção → última linha do registro do crítico da chamada (a pasta do registro é a do bot)."""
    m = {}
    reg = EV / "registro-critico-chamada.jsonl"
    if not reg.exists():
        return m
    desde = time.strftime("%Y-%m-%d", time.localtime(time.time() - 4 * 86400))
    for lin in reg.read_text().splitlines():
        try:
            d = json.loads(lin)
        except ValueError:
            continue
        if (d.get("data") or "") < desde:
            continue
        pid = ler(Path(d.get("pasta", "")) / "pedido.json").get("id") or Path(d.get("pasta", "")).name
        m[pid] = d
    return m


def arq_visual(mp4):
    return mp4.parent / "visual" / f"visual-{mp4.stem}.json"


def um_visual(mp4):
    pr = subprocess.Popen([sys.executable, str(EV / "engine/v2/critico_visual.py"), str(mp4), f"--pasta={mp4.parent.parent}",
                           f"--saida={arq_visual(mp4).parent}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                          start_new_session=True)
    try:
        pr.wait(timeout=TETO)
    except subprocess.TimeoutExpired:   # leva junto o `claude -p` que ele abriu
        os.killpg(pr.pid, signal.SIGKILL)
        pr.wait()


def roda_visual(mp4s):
    """Roda os que faltam até a hora acabar; o relatório sai com o que deu tempo."""
    fim = time.time() + ORCAMENTO
    falta = [m for m in mp4s if not arq_visual(m).exists()]
    with ThreadPoolExecutor(PARALELO) as ex:
        list(ex.map(lambda m: um_visual(m) if time.time() < fim else None, falta))
    return sum(not arq_visual(m).exists() for m in falta)


def parados(desde):
    out = []
    for f in glob.glob(str(WIFI / "vigia-*/vistos.json")):
        vigia = Path(f).parent.name
        for ref, v in ler(f).items():
            if v.get("estado") == "falhou" and (v.get("quando") or "") >= desde:
                out.append((vigia, ref, v.get("canal", "?"), (v.get("resultado") or "")[:220]))
    return out


def x3(sql, *args):
    try:
        con = sqlite3.connect(f"file:{X3}?mode=ro", uri=True)
        r = con.execute(sql, args).fetchall()
        con.close()
        return r
    except sqlite3.Error:
        return []


def bot_do_video(mp4):
    """Bot em que o vídeo chegou: ytbot desde 30/12/2026 (Nei: "os vídeos prontos vão para o ytbot"); recibo antigo, sem o campo, é do v3."""
    for f in (mp4.with_name(f"{mp4.stem}-720p.mp4.envio-v3.json"), mp4.with_name(f"{mp4.name}.envio-v3.json")):
        if ler(f).get("message_id"):
            return ler(f).get("bot") or "v3"
    return "v3"


def msg_v3(mp4):
    """Número da mensagem em que o vídeo chegou, no bot de bot_do_video (é por ele que o Nei acha o vídeo)."""
    for f in (mp4.with_name(f"{mp4.stem}-720p.mp4.envio-v3.json"), mp4.with_name(f"{mp4.name}.envio-v3.json")):
        if ler(f).get("message_id"):
            return ler(f)["message_id"]
    return None


def estado(mp4):
    """("no ar" | "na fila" | "de fora" | "terminando", item do x3)"""
    pasta, fmt = mp4.parent.parent, "9x16" if mp4.stem.endswith("-916") else "16x9"
    if any(f.stat().st_size for f in pasta.glob(f"youtube-*-{fmt}.txt")):
        return "no ar", None
    itens = ["".join(c for c in f.read_text() if c.isdigit()) for f in pasta.glob(f"x3-item-*-{fmt}.txt")]
    itens = [int(i) for i in itens if i]
    if not itens:   # sem BOT-FIM a entrega ainda está rodando; se faz horas, ela parou no meio (QA, queda)
        parou = (pasta / "BOT-FIM.md").exists() or time.time() - mp4.stat().st_mtime > 3 * 3600
        return ("de fora" if parou else "terminando"), None
    feito = x3("SELECT 1 FROM entregas WHERE item_id=? AND destino='youtube' AND status='feito'", itens[0])
    return ("no ar" if feito else "na fila"), itens[0]


def de_fora(videos):
    """Quem ficou fora da fila, com o motivo: os que o recoloca_fila conhece e os que nem chegaram a tentar publicar."""
    fora = recoloca_fila.orfaos()
    for v in videos:
        if v["estado"] == "de fora" and v["id"] not in {o["id"] for o in fora}:
            fim = Path(v["mp4"]).parents[1] / "BOT-FIM.md"
            m = re.search(r"NÃO publicado \((.+)\)", fim.read_text(errors="replace")) if fim.exists() else None
            fora.append({"id": v["id"], "titulo": v["titulo"], "canal": ", ".join(v["canais"]), "datado": False,
                         "motivo": m.group(1) if m else "a entrega parou antes de publicar"})
    return fora


def duracao(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                       capture_output=True, text=True).stdout.strip()
    return float(r) if re.fullmatch(r"[\d.]+", r) else 0.0


def dados(mp4, cham):
    pasta = mp4.parent.parent
    ped = ler(pasta / "pedido.json")
    pid = ped.get("id") or pasta.name
    c, q, v = cham.get(pid) or {}, apelo(mp4, pasta), ler(arq_visual(mp4))
    est, item = estado(mp4)
    return {"id": pid, "mp4": str(mp4), "titulo": ped.get("titulo") or pid, "canais": ped.get("canais") or [],
            "assunto": ped.get("marca") or pid, "dur": duracao(mp4), "msg": msg_v3(mp4), "bot": bot_do_video(mp4), "estado": est, "item": item,
            "notas": {n: f["nota"] for n, f in (("texto", c), ("apelo", q), ("visual", v)) if f.get("nota") is not None},
            "problemas": v.get("problemas") or [] if v.get("regua", 1) >= 2 else [], "regua": v.get("regua", 1) if v else None}


def elege(videos, hoje, n=3):
    """Os que o Nei julga: curtos, ainda na fila (o voto muda o que sai), que ele consegue abrir no v3, um por assunto. Entram
    o que os críticos acham melhor, o pior e um do meio, em ordem sorteada: assim o voto mostra se a nota separa alguma coisa."""
    cand = [v for v in videos if v["msg"] and v["estado"] == "na fila" and 0 < v["dur"] <= CURTO and v["notas"]]
    cand.sort(key=lambda v: (sum(v["notas"].values()) / len(v["notas"]), v["id"]))
    um = list({v["assunto"]: v for v in cand}.values())
    um.sort(key=cand.index)
    if len(um) > n:
        um = [um[0], um[len(um) // 2], um[-1]][:n]
    return sorted(um, key=lambda v: hashlib.sha1(f"{hoje}{v['id']}".encode()).hexdigest())


def votos():
    f = GUARDA / "votos.jsonl"
    linhas = [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []
    return list({(v["dia"], v["n"]): v for v in linhas}.values())   # voto repetido: vale o último


COMUM = {"sem_sobreposicao": "letra em cima de letra", "texto_legivel": "texto que não dá para ler",
         "manchete_curta": "manchete longa", "imagem_acompanha": "imagem que não acompanha a fala",
         "imagem_sem_defeito": "imagem com defeito", "tela_com_assunto": "tela parada ou vazia",
         "capa_combina": "capa que não combina", "imagem_especifica": "imagem genérica"}


def curto(t, n=80):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(" ,;:—-|(") + "…"


def mensagem(hoje, videos, eleitos, fora, par, voltaram, sem_visual=0):
    """A mensagem do dia, ou None quando não há nada que precise do Nei."""
    if not eleitos and not fora and not par:
        return None
    L = []
    if eleitos:
        L += [f"🟨 {len(eleitos)} vídeo{'s' * (len(eleitos) > 1)} para você julgar ({hoje:%d/%m})", "",
              "Você publicaria? Responda aqui, por exemplo:", "votos 1 sim, 2 não confuso, 3 sim", ""]
        for i, v in enumerate(eleitos, 1):
            L += [f"{i}) {curto(v['titulo'], 110)}", f"    {v['dur']:.0f} s · {', '.join(v['canais'])} · {v.get('bot') or 'v3'} msg {v['msg']}"]
        L += ["", "Ainda estão na fila: com um \"não\", o vídeo para até você decidir. Não mostro a nota dos críticos, para não "
              "te influenciar.", ""]
    else:
        L += [f"🟨 Vídeos: o que precisa de atenção ({hoje:%d/%m})", ""]
    n = [(e, sum(v["estado"] == e for v in videos)) for e in ("no ar", "na fila", "terminando", "de fora")]
    L.append(f"Últimas 24 h: {len(videos)} vídeos, {sum(v['dur'] for v in videos) / 60:.0f} min · "
             + (", ".join(f"{q} {e}" for e, q in n if q) or "nenhum"))
    vistos = [v for v in videos if v["regua"] and v["regua"] >= 2]
    if vistos:
        com = [v for v in vistos if v["problemas"]]
        pontos = [k for v in com for k in {p.get("ponto") for p in v["problemas"]} if k in COMUM]
        top = max(set(pontos), key=lambda k: (pontos.count(k), k)) if pontos else None
        L.append(f"Com defeito que uma pessoa notaria: {len(com)} de {len(vistos)}"
                 + (f" (mais comum: {COMUM[top]}, {pontos.count(top)})" if top else "")
                 + (f"; {sem_visual} não deu tempo de olhar" if sem_visual else ""))
    entra = x3("SELECT COUNT(*) FROM itens WHERE tipo='video' AND date(criado_em)>=date(?,'-7 days') AND date(criado_em)<?", f"{hoje}", f"{hoje}")
    sai = x3("SELECT COUNT(*) FROM entregas e JOIN itens i ON i.id=e.item_id WHERE i.tipo='video' AND e.destino='youtube' AND "
             "e.status='feito' AND date(e.concluido_em)>=date(?,'-7 days') AND date(e.concluido_em)<?", f"{hoje}", f"{hoje}")
    espera = x3("SELECT COUNT(*) FROM entregas e JOIN itens i ON i.id=e.item_id WHERE i.tipo='video' AND e.destino='youtube' AND e.status='aguardando'")
    if entra and sai and espera:
        L.append(f"Fila do YouTube: entram {entra[0][0] / 7:.0f} por dia, saem {sai[0][0] / 7:.0f}; {espera[0][0]} esperando")
    if voltaram:
        L.append(f"Recoloquei na fila {len(voltaram)} que tinha{'m' * (len(voltaram) > 1)} ficado de fora")
    for o in fora[:4]:
        L.append(f"⚠️ De fora da fila: {curto(o['titulo'], 60)} ({o['canal']}): {porque(o)}")
    if len(fora) > 4:
        L.append(f"⚠️ E mais {len(fora) - 4} de fora da fila")
    if par:
        L.append("Parado nos vigias: " + "; ".join(f"{ref} ({canal})" for _, ref, canal, _ in par[:3]) + (f" e mais {len(par) - 3}" if len(par) > 3 else ""))
    if votos():
        L.append(f"Seus votos até agora: {len(votos())} de {META_VOTOS}")
    return "\n".join(L)[:LIMITE_MSG]


def porque(o):
    if o.get("datado"):
        return "conteúdo com data, passou o dia"
    if re.search("codex|out of credits", o["motivo"], re.I):
        return "o Codex não escreveu a descrição; tento de novo amanhã"
    return curto(o["motivo"], 90)


def main():
    if opt("placar"):
        return placar()
    if opt("voto"):
        return registra_voto(opt("voto"), opt("dia"))
    hoje = dt.date.fromisoformat(opt("hoje")) if opt("hoje") else dt.date.today()
    horas, ensaio = float(opt("horas", 24)), bool(opt("sem-envio"))
    corte = time.time() - horas * 3600
    desde_txt = time.strftime("%Y-%m-%d %H:%M", time.localtime(corte))
    voltaram = [] if ensaio or opt("sem-fila") else recoloca_fila.rodada(limite_total=240)

    mp4s = sorted((Path(p) for p in glob.glob(str(OUT / "*/entrega/*.mp4"))
                   if "-720p" not in p and "-rodada" not in p and os.path.getmtime(p) >= corte
                   and (Path(p).parents[1] / "pedido.json").exists()), key=os.path.getmtime)   # sem pedido = peça solta de outro projeto
    sem_visual = 0 if opt("sem-visual") else roda_visual(mp4s)
    cham, blocos, videos = notas_chamada(), [], []
    for i, mp4 in enumerate(mp4s, 1):
        try:   # um vídeo com problema não derruba o relatório
            videos.append(dados(mp4, cham))
            blocos.append(bloco(i, mp4, cham))
        except Exception as e:
            blocos.append(f"{i}) {mp4.name}\n   erro ao ler as notas: {str(e)[:160]}")
    par = parados(desde_txt)
    eleitos = elege(videos, hoje)
    texto = mensagem(hoje, videos, eleitos, de_fora(videos), par, voltaram, sem_visual)
    guarda(hoje, texto, blocos, par, eleitos, ensaio)
    if ensaio:
        print(texto or "(nada para mandar hoje)")
    elif texto:
        manda(texto)
    else:
        print("nada que precise do Nei hoje; nenhuma mensagem enviada")


def guarda(hoje, texto, blocos, par, eleitos, ensaio):
    GUARDA.mkdir(parents=True, exist_ok=True)
    ficha = [texto or "(nenhuma mensagem enviada)", "", "---", f"Lista completa · {aviso_prazo(hoje)}", "",
             "\n\n".join(blocos) or "Nenhum vídeo entregue no período."]
    if par:
        ficha += ["", "Parados nos vigias:"] + [f"• {v} · {r} · {c}: {m}" for v, r, c, m in par]
    (GUARDA / f"{hoje}{'.ensaio' if ensaio else ''}.md").write_text("\n".join(ficha) + "\n")
    if eleitos and not ensaio:
        (GUARDA / f"{hoje}.votar.json").write_text(json.dumps(eleitos, ensure_ascii=False, indent=1))


def manda(texto):
    for tentativa in range(2):
        r = subprocess.run(["bash", str(WIFI / "scripts/avisa-v3.sh"), texto], capture_output=True, text=True, timeout=60)
        if "HTTP 200" in (r.stdout or ""):
            print(f"relatório enviado ao v3 ({len(texto)} caracteres); lista completa em {GUARDA}")
            return
        if "guardado no registro" in (r.stdout or ""):   # o filtro de avisos segurou: não é falha de envio, mas o Nei não viu
            break
        time.sleep(0 if tentativa else 60)
    print(f"Falhou: a mensagem não chegou ao v3 ({(r.stdout or r.stderr or '').strip()[:160]}); cópia em {GUARDA}")
    sys.exit(1)


def le_voto(texto):
    """'1 sim, 2 não confuso; 6192 sim' → [(1, True, ''), (2, False, 'confuso'), (6192, True, '')]"""
    achados = re.findall(r"(\d+)\s*[).:=-]?\s*(sim|s|não|nao|n)\b[\s,.:;()-]*((?:(?!\d+\s*[).:=-]?\s*(?:sim|s|não|nao|n)\b).)*)", texto, re.I | re.S)
    return [(int(n), r.lower().startswith("s"), " ".join(m.split()).strip(" ,.;:()-")) for n, r, m in achados]


def registra_voto(texto, dia=None):
    arqs = sorted(GUARDA.glob("*.votar.json"), reverse=True)
    do_dia = GUARDA / f"{dia}.votar.json" if dia else (arqs[0] if arqs else None)
    lista, lidos = ler(do_dia) if do_dia else [], le_voto(str(texto))
    if not lista or not lidos:
        sys.exit("não achei os vídeos desse dia" if not lista else 'não entendi o voto; formato: "1 sim, 2 não confuso, 3 sim"')
    por_msg = {v["msg"]: (a.name[:10], k, v) for a in reversed(arqs) for k, v in enumerate(ler(a), 1)}   # nº da mensagem vale de qualquer dia
    for n, publicaria, motivo in lidos:
        achado = (do_dia.name[:10], n, lista[n - 1]) if 1 <= n <= len(lista) else por_msg.get(n)
        if not achado:
            print(f"{n}: não achei (a lista de {do_dia.name[:10]} vai de 1 a {len(lista)}, ou msg {', '.join(str(v['msg']) for v in lista)})")
            continue
        d, i, v = achado
        with open(GUARDA / "votos.jsonl", "a") as f:
            f.write(json.dumps({"dia": d, "n": i, "id": v["id"], "msg": v["msg"], "item": v["item"], "publicaria": publicaria,
                                "motivo": motivo, "notas": v["notas"], "regua": v["regua"], "problemas": v["problemas"],
                                "quando": time.strftime("%Y-%m-%d %H:%M:%S")}, ensure_ascii=False) + "\n")
        print(f"{i}) {curto(v['titulo'], 60)}: {'publicaria' if publicaria else 'não publicaria'}{f' ({motivo})' if motivo else ''}"
              + (f" · {segura(v['item'])}" if not publicaria and v["item"] else ""))
    print(f"votos guardados: {len(votos())} de {META_VOTOS}")


def segura(item):
    """O "não" do dono pausa o vídeo no x3 (reversível: yt-pub-x3 retomar <entrega>)."""
    ids = [str(r[0]) for r in x3("SELECT id FROM entregas WHERE item_id=? AND status='aguardando'", item)]
    ok = [i for i in ids if subprocess.run([str(X3.parents[1] / "yt-pub-x3"), "pausar", i], capture_output=True, timeout=60).returncode == 0]
    if not ids:
        return "já não estava esperando na fila, não pausei"
    return f"pausado na fila (item {item}); para soltar: yt-pub-x3 retomar {' e '.join(ok)}" if len(ok) == len(ids) else f"NÃO consegui pausar o item {item}"


def placar():
    """Quanto a nota dos críticos concorda com o Nei. Com poucos votos é só contagem, não conclusão."""
    vs = votos()
    print(f"{len(vs)} de {META_VOTOS} votos · publicaria {sum(v['publicaria'] for v in vs)}, não publicaria {sum(not v['publicaria'] for v in vs)}")
    for nome in ("texto", "apelo", "visual"):
        s, n = ([v["notas"][nome] for v in vs if v["publicaria"] is r and nome in v["notas"]] for r in (True, False))
        if s or n:
            media = lambda l: f"{sum(l) / len(l):.1f}" if l else "—"
            print(f"{nome}: nota média {media(s)} nos que ele publicaria e {media(n)} nos que não")


def apelo(mp4, pasta):
    """Veredito completo do qa_viral (com as perguntas) da verification; senão o resumo do <mp4>.qa.json."""
    for f in list(pasta.glob(f"v2*/verification/viral-{mp4.stem}.json")) + list(pasta.glob(f"v2*/verification/qa-viral-{mp4.stem}.json")):
        q = ler(f)
        q = q.get("viral", q)
        if q.get("nota") is not None:
            return q
    return ler(Path(str(mp4) + ".qa.json")).get("viral") or {}


# Nei 01/12/2026: o relatório julga o vídeo em 3 partes. (crítico, ponto, o que falhou em palavras)
PARTES = {
    "Chamada": [("texto", "problema", "o problema não fica claro nos 15 s"), ("texto", "comigo", "não é com o público"),
                ("texto", "importa", "não diz o que a pessoa ganha ou perde"), ("texto", "manchete", "manchete confusa"),
                ("texto", "virada", "não pega quem já sabe pelo outro lado"),
                ("apelo", "manchete_3s", "sem manchete enorme nos 3 s"), ("apelo", "manchete_para", "a manchete não faz parar"),
                ("apelo", "assunto_visivel", "a imagem não mostra o assunto"), ("apelo", "impacto_visual", "imagem sem impacto"),
                ("visual", "texto_legivel", "texto ilegível ou cortado"), ("visual", "sem_sobreposicao", "texto sobreposto"),
                ("visual", "manchete_curta", "manchete longa"), ("visual", "capa_combina", "capa não combina com o título")],
    "Conteúdo": [("texto", "escada", "a abertura desvia"), ("texto", "entrega", "o corpo não entrega nada novo"),
                 ("apelo", "retencao", "não segura até o fim"), ("apelo", "compensa", "fala fraca e visual morno"),
                 ("visual", "imagem_acompanha", "a imagem não acompanha a fala"),
                 ("visual", "imagem_sem_defeito", "imagem com defeito de IA ou amarelada"),
                 ("visual", "real_e_real", "imagem gerada passando por foto real"),
                 ("visual", "tela_com_assunto", "tela vazia ou repetida"), ("visual", "avatar_no_lugar", "avatar fora do lugar")],
    "Fecho": [("texto", "paga", "o fecho não responde à chamada"), ("apelo", "engajamento", "sem pergunta para comentar")],
}
PARTE_DO_PONTO = {k: parte for parte, itens in PARTES.items() for crit, k, _ in itens if crit == "visual"}


def parte_txt(parte, fontes, v):
    tem = [(crit, k, txt) for crit, k, txt in PARTES[parte] if fontes.get(crit) and k in fontes[crit]]
    if not tem:
        return f"{parte}: sem nota"
    falhas = [txt for crit, k, txt in tem if fontes[crit].get(k) is False]
    ap = fontes.get("apelo") or {}
    if parte == "Chamada" and isinstance(ap.get("publicos"), dict):
        n = sum(bool(x) for x in ap["publicos"].values())
        if n < 2:
            falhas.append(f"só {n} de 4 públicos param")
    prob = next((x for x in (v.get("problemas") or []) if PARTE_DO_PONTO.get(x.get("ponto")) == parte), None)
    ex = f" (ex.: {prob.get('t')} s, {str(prob.get('o_que', ''))[:120]})" if prob and falhas else ""
    return f"{parte}: ✅" if not falhas else f"{parte}: ⚠️ {'; '.join(falhas)}{ex}"


def bloco(i, mp4, cham):
    pasta = mp4.parent.parent
    ped = ler(pasta / "pedido.json")
    pid = ped.get("id") or pasta.name
    titulo = ped.get("titulo") or pid
    lk = links(pasta) or ["não publicado (sem link nem item na fila)"]
    c = cham.get(pid) or {}
    q = apelo(mp4, pasta)
    v = ler(arq_visual(mp4))
    fontes = {"texto": c, "apelo": q, "visual": v}
    notas = " · ".join(f"{n} {f.get('nota')}" if f.get("nota") is not None else f"{n} —"
                       for n, f in (("texto", c), ("apelo", q), ("visual", v)))
    return (f"{i}) {titulo}\n   {(ped.get('ref') or '')[:40]} · {', '.join(ped.get('canais') or [])} · {mp4.name}\n"
            + "".join(f"   ▶ {x}\n" for x in lk)
            + "".join(f"   {parte_txt(parte, fontes, v)}\n" for parte in PARTES) + f"   Notas: {notas}")


if __name__ == "__main__":
    main()
