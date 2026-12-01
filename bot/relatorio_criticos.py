#!/usr/bin/env python3
"""Relatório da manhã dos críticos (Nei, 01/12/2026): "vou acompanhar todo dia de manhã um relatório destes dois".

Para cada vídeo entregue nas últimas 24 h (~/projetos/output/*/entrega/*.mp4): link de publicação (YouTube ou item
da fila do x3, resolvido no banco do x3), nota do crítico da chamada (texto), do QA do apelo e do crítico visual
(que este script roda nos vídeos ainda sem nota visual, fora do caminho da entrega). Lista também o que os vigias
deixaram parado. Manda ao v3 (scripts/avisa-v3.sh) e guarda em ~/.local/share/explicavideos/relatorios/AAAA-MM-DD.md.

O topo diz até quando os críticos só registram (engine/v2/criticos_modo.py). Na véspera, no dia e depois do prazo a
linha sai em vermelho 🟥, dizendo o que mudar.

Uso: relatorio_criticos.py [--horas=24] [--sem-envio] [--sem-visual] [--hoje=AAAA-MM-DD (teste do aviso)]
"""
import datetime as dt
import glob
import json
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

EV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EV / "engine/v2"))
from criticos_modo import OBSERVAR_ATE, observando  # noqa: E402

OUT = Path.home() / "projetos/output"
WIFI = Path.home() / "projetos/wifi"
X3 = Path.home() / "projetos/yt-pub-x3/data/x3.db"
GUARDA = Path.home() / ".local/share/explicavideos/relatorios"
LIMITE_MSG = 3800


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
        return (f"🟥 VENCEU em {ate:%d/%m}: os críticos VOLTARAM A BARRAR (chamada, apelo e a trava dos vigias). "
                f"Para eles só registrarem de novo, mude a data em {arq}.")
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


def visual(mp4, pasta, rodar):
    saida = mp4.parent / "visual"
    arq = saida / f"visual-{mp4.stem}.json"
    if not arq.exists() and rodar:
        subprocess.run([sys.executable, str(EV / "engine/v2/critico_visual.py"), str(mp4), f"--pasta={pasta}",
                        f"--saida={saida}"], capture_output=True, text=True, timeout=1200)
    return ler(arq)


def parados(desde):
    out = []
    for f in glob.glob(str(WIFI / "vigia-*/vistos.json")):
        vigia = Path(f).parent.name
        for ref, v in ler(f).items():
            if v.get("estado") == "falhou" and (v.get("quando") or "") >= desde:
                out.append(f"• {vigia} · {ref} · {v.get('canal', '?')}: {(v.get('resultado') or '')[:220]}")
    return out


def main():
    hoje = dt.date.fromisoformat(opt("hoje")) if opt("hoje") else dt.date.today()
    horas = float(opt("horas", 24))
    corte = time.time() - horas * 3600
    desde_txt = time.strftime("%Y-%m-%d %H:%M", time.localtime(corte))
    rodar_visual = not opt("sem-visual")
    cham = notas_chamada()

    mp4s = sorted((Path(p) for p in glob.glob(str(OUT / "*/entrega/*.mp4"))
                   if "-720p" not in p and "-rodada" not in p and os.path.getmtime(p) >= corte), key=os.path.getmtime)
    blocos = []
    for i, mp4 in enumerate(mp4s, 1):
        try:   # um vídeo com problema não derruba o relatório
            blocos.append(bloco(i, mp4, cham, rodar_visual))
        except Exception as e:
            blocos.append(f"{i}) {mp4.name}\n   erro ao ler as notas: {str(e)[:160]}")
    fazer_resto(blocos, mp4s, hoje, horas, desde_txt)


def apelo(mp4, pasta):
    q = ler(Path(str(mp4) + ".qa.json")).get("viral") or {}
    if not q:   # o veredito também fica na verification do formato (qa-viral-<nome>.json ou viral-<nome>.json)
        for f in list(pasta.glob(f"v2*/verification/qa-viral-{mp4.stem}.json")) + list(pasta.glob(f"v2*/verification/viral-{mp4.stem}.json")):
            q = ler(f)
            q = q.get("viral", q)
            if q.get("nota") is not None:
                break
    return q


def bloco(i, mp4, cham, rodar_visual):
    if True:
        pasta = mp4.parent.parent
        ped = ler(pasta / "pedido.json")
        pid = ped.get("id") or pasta.name
        titulo = ped.get("titulo") or pid
        lk = links(pasta) or ["não publicado (sem link nem item na fila)"]
        c = cham.get(pid)
        if c:
            nao = [k for k in ("problema", "comigo", "importa", "nome", "manchete", "escada", "paga", "entrega", "virada")
                   if c.get(k) is False]
            t_txt = f"Texto {c.get('nota')}/10" + (f" (não em: {', '.join(nao)})" if nao else "")
        else:
            t_txt = "Texto: sem nota"
        q = apelo(mp4, pasta)
        a_txt = (f"Apelo {q.get('nota')}/10" + (f" ({'; '.join(q.get('motivos') or [])})" if q.get("motivos") else "")
                 if q else "Apelo: sem nota")
        v = visual(mp4, pasta, rodar_visual)
        if v:
            probs = v.get("problemas") or []
            v_txt = f"Visual {v.get('nota')}/10" + (f": {probs[0].get('t')} s, {probs[0].get('o_que', '')[:140]}"
                                                    if probs else "")
        else:
            v_txt = "Visual: sem nota"
        return (f"{i}) {titulo}\n   {(ped.get('ref') or '')[:40]} · {', '.join(ped.get('canais') or [])} · {mp4.name}\n"
                      + "".join(f"   ▶ {x}\n" for x in lk) + f"   {t_txt}\n   {a_txt}\n   {v_txt}")


def fazer_resto(blocos, mp4s, hoje, horas, desde_txt):
    par = parados(desde_txt)
    topo = [f"🟨 Críticos: relatório da manhã ({hoje:%d/%m})", aviso_prazo(hoje),
            f"{len(mp4s)} vídeo(s) entregue(s) nas últimas {horas:.0f} h" + (f", {len(par)} parado(s)" if par else "") + "."]
    corpo = "\n\n".join(blocos) if blocos else "Nenhum vídeo entregue no período."
    fim = ("\nParados nos vigias:\n" + "\n".join(par)) if par else ""
    texto = "\n".join(topo) + "\n\n" + corpo + fim + ("\n\nAvalie e me diga quais você aprova ou critica: isso calibra os "
                                                       "críticos." if blocos else "")

    GUARDA.mkdir(parents=True, exist_ok=True)
    (GUARDA / f"{hoje:%Y-%m-%d}.md").write_text(texto + "\n")
    if opt("sem-envio"):
        print(texto)
        return
    partes, atual = [], ""
    for pedaco in texto.split("\n\n"):
        if len(atual) + len(pedaco) + 2 > LIMITE_MSG and atual:
            partes.append(atual)
            atual = ""
        atual = (atual + "\n\n" + pedaco) if atual else pedaco[:LIMITE_MSG]
    partes.append(atual)
    falhas = 0
    for p in partes:
        r = subprocess.run(["bash", str(WIFI / "scripts/avisa-v3.sh"), p], capture_output=True, text=True, timeout=60)
        falhas += "HTTP 200" not in (r.stdout or "")
    if falhas:
        print(f"Falhou: {falhas} de {len(partes)} mensagem(ns) não chegaram ao v3; cópia em {GUARDA}")
        sys.exit(1)
    print(f"relatório enviado ao v3 em {len(partes)} mensagem(ns); cópia em {GUARDA / f'{hoje:%Y-%m-%d}.md'}"
          + ("" if observando(hoje.isoformat()) else " · prazo do modo observar vencido"))


if __name__ == "__main__":
    main()
