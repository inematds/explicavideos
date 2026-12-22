#!/usr/bin/env python3
"""Vídeo pronto que falhou ao entrar na fila do x3: acha e tenta de novo (22/12/2026).

O entrega.sh tenta uma vez só. Se o Codex não escreve a descrição (cota, login, queda) ou o título vai quebrado, ele
anota "NÃO publicado" no BOT-FIM.md e ninguém volta: três Shorts prontos ficaram de fora em 19, 20 e 21/12.
O relatorio_criticos.py chama isto toda manhã, antes de montar a mensagem; o que continuar de fora aparece nela.

Só repete falha passageira de quem já tinha ordem de publicar (existe publicar-<canal>-<formato>.log) num canal do x3.
Recusa de verdade (arquivo sem áudio, formato errado…) só é listada. Conteúdo com data (clima, radar, alerta) nunca volta
depois do dia (Nei 16 e 20/12/2026).

Uso: recoloca_fila.py                      lista o que está de fora
     recoloca_fila.py --aplicar            tenta de novo cada um
     recoloca_fila.py --aplicar --so=<id> --descricao=<arquivo.txt> [--tags=a,b]   descrição pronta (sem o Codex)
"""
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

EV = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EV / "bot"))
from titulo_yt import titulo_yt  # noqa: E402

OUT = Path(os.environ.get("RECOLOCA_OUT", Path.home() / "projetos/output"))
X3 = Path(os.environ.get("X3_CLI", Path.home() / "projetos/yt-pub-x3/yt-pub-x3"))
DIAS = 7
PASSAGEIRA = re.compile(r"surrogates not allowed|codex encerrou|Codex não escreveu|IA falhou há pouco|database is locked|"
                        r"out of credits|usage limit|timed out|Temporary failure", re.I)
REPETIDO = re.compile(r"recusado: arquivo repetido")
COM_DATA = re.compile(r"clima|previs[aã]o|radar|alerta|\bevx\b|eventosextremos|-diari[oa]\b|top\d+-dia", re.I)


def ler(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


def motivo_de(log):
    linhas = [l.strip() for l in log.read_text(errors="replace").splitlines() if l.strip()]
    return linhas[-1][:200] if linhas else "sem registro do erro"


def orfaos(dias=DIAS, agora=None, minimo=1800):
    """Vídeos com tentativa de publicação registrada e nem item na fila nem link."""
    agora, saida = agora or time.time(), []
    for log in OUT.glob("*/publicar-*.log"):
        m = re.fullmatch(r"publicar-(\w+)-(16x9|9x16)\.log", log.name)
        idade = agora - log.stat().st_mtime
        if not m or idade > dias * 86400 or idade < minimo:   # < 30 min: a entrega pode estar rodando
            continue
        canal, fmt = m.groups()
        pasta = log.parent
        if any(f.exists() and f.stat().st_size for f in (pasta / f"x3-item-{canal}-{fmt}.txt", pasta / f"youtube-{canal}-{fmt}.txt")):
            continue
        if not (X3.parent / f"canais/{canal}.yaml").exists():
            continue
        ped = ler(pasta / "pedido.json")
        vid = pasta / "entrega" / f"{ped.get('id') or pasta.name}{'-916' if fmt == '9x16' else ''}.mp4"
        if vid.exists() and item_do_arquivo(vid, canal):   # já está no x3 (outra sessão pôs, ou a marca sumiu)
            continue
        texto = log.read_text(errors="replace")
        if re.search(r"na fila: item \d+", texto):   # entrou; só não gravou a marca
            continue
        datado = bool(COM_DATA.search(f"{ped.get('id') or pasta.name} {ped.get('ref') or ''}"))
        saida.append({"id": ped.get("id") or pasta.name, "titulo": ped.get("titulo") or pasta.name, "canal": canal, "fmt": fmt,
                      "pasta": pasta, "video": vid, "log": log, "motivo": motivo_de(log), "datado": datado,
                      "repete": vid.exists() and not datado and bool(PASSAGEIRA.search(texto) or REPETIDO.search(texto))})
    return sorted(saida, key=lambda o: o["log"].stat().st_mtime)


def item_do_arquivo(video, canal):
    h = hashlib.sha256()
    with open(video, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    try:
        con = sqlite3.connect(f"file:{X3.parent / 'data/x3.db'}?mode=ro", uri=True)
        r = con.execute("SELECT id FROM itens WHERE canal=? AND sha256=?", (canal, h.hexdigest())).fetchone()
        con.close()
        return r and r[0]
    except sqlite3.Error:
        return None


def contexto_extra(pid):
    for p in (EV / "textos").glob("*/pedido.json"):
        if ler(p).get("id") == pid and (p.parent / "yt.txt").exists():
            return ["--contexto-arquivo", str(p.parent / "yt.txt")]
    return []


def recoloca(o, descricao=None, tags="", limite=300):
    """Mesmos argumentos do entrega.sh. Devolve o número do item, ou None e deixa o motivo novo no log."""
    ped, marca = ler(o["pasta"] / "pedido.json"), o["pasta"] / f"x3-item-{o['canal']}-{o['fmt']}.txt"
    item = item_do_arquivo(o["video"], o["canal"])   # outra sessão pode ter posto na fila sem gravar a marca
    if not item:
        antigo = o["log"].with_name(o["log"].name + ".falhou")
        if not antigo.exists():
            antigo.write_bytes(o["log"].read_bytes())
        capa = o["pasta"] / "entrega/thumb.jpg"
        cmd = [str(X3), "enviar-arquivo", str(o["video"]), "--canal", o["canal"], "--titulo", titulo_yt(o["titulo"], o["fmt"], len(ped.get("formatos") or []) > 1),
               "--contexto", str(ped.get("contexto_yt") or ""), *contexto_extra(o["id"]), "--quando", "fila",
               "--origem", f"explicavideo/{o['id']}-{o['fmt']}"]
        cmd += ["--capa", str(capa)] if o["fmt"] == "16x9" and capa.exists() else []
        cmd += ["--descricao", descricao, "--tags", tags] if descricao else []
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=limite)
            texto = (r.stdout + r.stderr).strip()
        except subprocess.TimeoutExpired:
            texto = f"timed out: o x3 não respondeu em {limite} s"
        quando = o["log"].stat().st_mtime
        o["log"].write_text(texto + "\n")
        os.utime(o["log"], (quando, quando))   # a idade é a da 1ª falha: senão ele some do aviso e nunca sai da janela de 7 dias
        achado = re.search(r"na fila: item (\d+)", texto)
        item = achado and achado.group(1)
        o["motivo"] = motivo_de(o["log"])
    if item:
        marca.write_text(f"{item}\n")
        with open(o["pasta"] / "BOT-FIM.md", "a") as f:
            f.write(f"- {o['fmt']} · {o['canal']}: recolocado na fila do x3 em {time.strftime('%d/%m/%Y')}, item {item}\n")
    return item or None


def rodada(limite_total=600):
    """Tenta de novo os que têm falha passageira. Duas falhas seguidas do Codex param a rodada: não é o vídeo."""
    fim, voltou, codex = time.time() + limite_total, [], 0
    for o in orfaos():
        if not o["repete"] or time.time() > fim or codex >= 2:
            continue
        item = recoloca(o)
        if item:
            voltou.append((o, item))
            codex = 0
        elif re.search("codex", o["motivo"], re.I):
            codex += 1
    return voltou


def main():
    op = {a.split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else True for a in sys.argv[1:]}
    if "--so" in op:
        alvo = [o for o in orfaos(dias=30, minimo=0) if o["id"] == op["--so"]]
        desc = Path(op["--descricao"]).read_text().strip() if op.get("--descricao") else None
        for o in alvo:
            item = recoloca(o, desc, op.get("--tags") or "") if op.get("--aplicar") else None
            print(f"{o['id']} · {o['canal']} {o['fmt']}: " + (f"item {item}" if item else o["motivo"]))
        sys.exit(0 if alvo else "nenhum vídeo de fora com esse id")
    if op.get("--aplicar"):
        for o, item in rodada():
            print(f"recolocado: {o['id']} · {o['canal']} {o['fmt']} → item {item}")
    for o in orfaos():
        print(f"de fora: {o['id']} · {o['canal']} {o['fmt']} · {'tenta de novo' if o['repete'] else 'com data, não volta' if o['datado'] else 'ver'} · {o['motivo']}")


if __name__ == "__main__":
    main()
