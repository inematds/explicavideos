#!/usr/bin/env python3
"""Imagens de uma produção do bot pelo Codex image_gen (assinatura, nunca API). Molde: thwaites-juizo-final/media/gerar.py.

Uso: python3 bot/imagens.py <pasta-de-media> <itens.json>
itens.json = {"capa": {"fmt": "16x9", "cena": "..."}, "capa-v": {"fmt": "9x16", "cena": "..."}, ...}
Grava <pasta-de-media>/<nome>.png (pula as que já existem), 3 de cada vez, e corrige o amarelado
(refazvideo/ferramentas/cor_neutra.py). Última linha: FIM_IMAGENS ok=N falhou=M.
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = ("Use a ferramenta de geração de imagem (image_gen) para criar UMA imagem {fmt}. Estilo: fotojornalismo documental "
        "fotorrealista, dramático, luz NEUTRA, balanço de branco neutro, NUNCA amarelado, dourado ou sépia, sem cara de CGI. "
        "Todo texto na imagem em PORTUGUÊS DO BRASIL, com acentos corretos, letras grandes e legíveis, sem erros de grafia; "
        "nenhum outro texto além do pedido. Nenhum logotipo, nenhuma marca d'água, nenhuma pessoa reconhecível. "
        "Salve o arquivo final exatamente como ./arte.png neste diretório e responda só 'ok'.\n\nCena: {cena}")
FMT = {"16x9": "horizontal 16:9 (1536x864 ou próximo)", "9x16": "vertical 9:16 (864x1536 ou próximo)"}
ENV = {**os.environ, "PATH": f"{Path.home()}/.npm-global/bin:{os.environ.get('PATH', '')}"}


RESERVA = Path(os.environ.get("INEMA_IMAGEM_CMD") or Path.home() / "projetos/wifi/scripts/inema-imagem")


def reserva(nome, item, out):
    """O Codex falhou: usa a reserva DEFINIDA em INEMA_IMAGEM_RESERVA (Nei, 22/12/2026). "" = não há reserva para esta imagem.
    Só imagem sem texto: capa, manchete e cena com texto entre aspas continuam só no Codex (os outros geradores erram letra)."""
    if nome.startswith("capa") or item.get("manchete") or re.search(r'["\u201c\u201d]', item["cena"]) or not RESERVA.exists():
        return ""
    r = subprocess.run([str(RESERVA), "-o", str(out), "--formato", item.get("fmt", "16x9")],
                       input="Fotojornalismo documental fotorrealista, luz neutra. " + item["cena"], capture_output=True, text=True, timeout=2400)
    if r.returncode:
        print(f"{nome}: {(r.stderr or r.stdout).strip()[-200:]}", flush=True)
        return ""
    return "OK pela reserva"


def gera(media, nome, item):
    out = media / f"{nome}.png"
    if out.exists():
        return nome, "já existe"
    d = media / "work" / nome
    d.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run(["codex", "exec", "--skip-git-repo-check", "--dangerously-bypass-approvals-and-sandbox", "-"],
                           input=BASE.format(fmt=FMT[item.get("fmt", "16x9")], cena=item["cena"]), cwd=d,
                           capture_output=True, text=True, timeout=1500, env=ENV)
    except subprocess.TimeoutExpired:
        return nome, reserva(nome, item, out) or "FALHOU (25 min sem imagem)"
    if (d / "arte.png").exists():
        os.replace(d / "arte.png", out)
        return nome, "OK"
    return nome, reserva(nome, item, out) or "FALHOU " + (r.stderr or r.stdout)[-300:].replace("\n", " ")


# Trava (Nei, 01/12/2026: "NÃO TROQUE NO ESCURO… isso não vende para ninguém"): antes de desenhar a capa, o crítico
# (Claude Fable 5.2 high da conta inematds, engine/v2/critico_motor.py) confere a manchete pela Regra da manchete e pelo banco de chamadas;
# reprovou → a capa sai com a manchete que ele sugeriu. Registro em <media>/manchete-conferida.json. MANCHETE_CONFERIR=0 desliga.
BANCO = Path.home() / "projetos/inema-design/regras/banco-chamadas.md"
CONFERE = """Você confere a MANCHETE da capa de um vídeo antes de ela ser desenhada. Siga a "Regra da manchete" e o gosto do
Nei no banco abaixo. A manchete passa só se um leigo entende em 1 segundo o PRODUTO ou ator (com o nome) + o que ele faz
com a pessoa, sem metáfora, sem conselho vago e sem ordem sem sujeito, e se é verdadeira para o assunto.

ASSUNTO DO VÍDEO: {titulo}
CONTEXTO: {contexto}
MANCHETE PROPOSTA: {manchete}

Responda SÓ com JSON numa linha: {{"ok": true|false, "manchete": "<se ok, a mesma; se não, a melhor manchete em
MAIÚSCULAS, até 7 palavras, com o nome do produto/ator>", "motivo": "<uma frase>"}}

BANCO DE CHAMADAS:
{banco}"""


def manchete_de(item):
    if item.get("manchete"):
        return str(item["manchete"])
    m = re.search(r'EXATO[^"\u201c]*["\u201c]([^"\u201d]+)["\u201d]', item.get("cena", ""))
    return m.group(1) if m else ""


def conferir_capas(media, itens):
    if os.environ.get("MANCHETE_CONFERIR") == "0":
        return
    ped = media.parent / "pedido.json"
    p = json.loads(ped.read_text()) if ped.exists() else {}
    titulo, contexto = p.get("titulo", ""), (p.get("contexto_yt") or p.get("pedido") or "")[:600]
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine/v2"))
    import critico_motor
    reg = {}
    for nome, item in itens.items():
        if not nome.startswith("capa") or (media / f"{nome}.png").exists():
            continue
        velha = manchete_de(item)
        if not velha:
            continue
        try:
            r = critico_motor.json_da_resposta(critico_motor.iniciar(CONFERE.format(
                titulo=titulo, contexto=contexto, manchete=velha,
                banco=BANCO.read_text()[:9000] if BANCO.exists() else "")).resultado(timeout=600))
        except Exception as e:   # noqa: BLE001  crítico fora do ar não trava a imagem
            print(f"{nome}: manchete não conferida ({str(e)[:120]})", flush=True)
            continue
        nova = (r.get("manchete") or "").strip()
        reg[nome] = {"proposta": velha, "ok": bool(r.get("ok")), "final": velha, "motivo": r.get("motivo", "")}
        if not r.get("ok") and nova and nova != velha:
            if velha in item.get("cena", ""):
                item["cena"] = item["cena"].replace(velha, nova)
            else:
                item["cena"] = item.get("cena", "") + f' O ÚNICO texto grande da imagem é: "{nova}".'
            item["manchete"] = reg[nome]["final"] = nova
            print(f"{nome}: manchete trocada pelo crítico: {velha!r} → {nova!r} ({r.get('motivo', '')})", flush=True)
        else:
            print(f"{nome}: manchete aprovada pelo crítico: {velha!r}", flush=True)
    if reg:
        (media / "manchete-conferida.json").write_text(json.dumps(reg, ensure_ascii=False, indent=1))


def main():
    if len(sys.argv) != 3:
        sys.exit("uso: imagens.py <pasta-de-media> <itens.json>")
    media = Path(sys.argv[1]).resolve()
    media.mkdir(parents=True, exist_ok=True)
    itens = json.loads(Path(sys.argv[2]).read_text())
    conferir_capas(media, itens)
    Path(sys.argv[2]).write_text(json.dumps(itens, ensure_ascii=False, indent=2))
    ok = falhou = 0
    with ThreadPoolExecutor(3) as ex:
        for nome, st in ex.map(lambda kv: gera(media, *kv), itens.items()):
            print(nome, st, flush=True)
            falhou += st.startswith("FALHOU")
            ok += not st.startswith("FALHOU")
    novas = [str(media / f"{n}.png") for n in itens if (media / f"{n}.png").exists()]
    cor = Path.home() / "projetos/refazvideo/ferramentas/cor_neutra.py"
    if novas and cor.exists():
        subprocess.run([sys.executable, str(cor), "corrigir", *novas], check=False)
    print(f"FIM_IMAGENS ok={ok} falhou={falhou}")


if __name__ == "__main__":
    main()
