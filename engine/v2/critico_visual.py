#!/usr/bin/env python3
"""CRÍTICO VISUAL: a imagem e o layout do vídeo pronto (Nei, 01/12/2026). SÓ REGISTRA, nunca barra.

"Quem decide o texto narrativo e o layout do vídeo, imagens e manchetes?" Na conferência de 30/11 ninguém julgava
se a imagem ficou boa nem se o layout ficou bom: 14,5% das críticas do Nei foram imagem e 13% layout
(wifi/ANALISE-RECUSAS-PUBLICACAO-2026-11-30.md). O qa_viral.py julga o APELO (manchete que para, assunto visível,
impacto) em quadros pequenos; este julga o ACABAMENTO em quadros grandes, com a lista tirada das críticas do Nei
(wifi/revisor-falhas.md) e de inema-design/video/style.md.

Roda FORA do caminho da entrega: o bot/relatorio_criticos.py chama sobre os vídeos do dia antes do relatório da manhã.
Sai sempre 0 (só registra); 2 só se não achou o vídeo.

Uso: critico_visual.py <video.mp4> [--pasta=<produção com pedido.json e roteiro-pt.json>] [--saida=<pasta>]
Grava <saida>/visual-<nome>.json, os quadros em <saida>/visual-quadros/ e uma linha em
explicavideos/registro-critico-visual.jsonl. VISUAL_VOTOS leituras (padrão 1: custa 1 `claude -p` por vídeo, pela
assinatura). Mesmo vídeo já julgado (hash dos quadros) não chama de novo.

RÉGUA 2 (Nei, 22/12/2026: "às vezes o escurecido não tem impacto algum, é imagem em tons mais escuros, que humanos nem
notariam"): só é defeito o que uma pessoa notaria vendo uma vez no celular. Com a régua 1, 52 de 53 vídeos saíam com "texto
ilegível"; das 24 anotações sorteadas, 9 uma pessoa notaria. Cada quadro virou um par (t e t+0,7 s) na mesma imagem: o que
só aparece num dos dois é transição. O registro leva "regua" para as duas séries não se misturarem.
"""
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

V2 = Path(__file__).resolve().parent
REGISTRO = V2.parents[1] / "registro-critico-visual.jsonl"
VOTOS = max(1, int(os.environ.get("VISUAL_VOTOS", "1")))
QUADROS = 10
REGUA = 2
PAR = 0.7   # segundos entre os dois momentos de cada imagem

PONTOS = {
    "texto_legivel": "dá para ler no celular tudo o que a pessoa PRECISA ler (manchete, legenda e o trecho que a fala ou "
                     "a marcação amarela aponta), e nenhuma palavra sai cortada na borda",
    "sem_sobreposicao": "nenhuma letra cai em cima de outra letra a ponto de atrapalhar a leitura, nem cobre o rosto do "
                        "avatar ou o ponto da imagem de que a fala trata",
    "manchete_curta": "manchete e títulos na tela são curtos (até ~3 linhas), não um parágrafo com cara de texto",
    "imagem_acompanha": "a imagem de cada momento mostra o que a fala diz ali (a foto acompanha a fala; não é "
                        "genérica nem de outro assunto)",
    "imagem_sem_defeito": "as imagens não têm defeito de IA (mãos, rostos ou objetos deformados, letras inventadas ou "
                          "com erro de grafia, cara de CGI) nem tom amarelado ou sépia",
    "real_e_real": "imagem gerada não se passa por foto de pessoa real ou de fato real (rosto de pessoa real, "
                   "'foto' de notícia inventada)",
    "tela_com_assunto": "nenhuma tela fica só com texto ou só com fundo vazio por muito tempo, nem repete a mesma "
                        "imagem e o mesmo layout por vários quadros seguidos",
    "avatar_no_lugar": "o avatar do Nei nunca ocupa a tela cheia: no máximo meia tela (9:16 embaixo, 16:9 à direita) "
                       "ou pequeno no canto (se não há avatar, true)",
    # as 4 perguntas do que o Nei julga (12/12/2026, wifi/revisor-falhas-analise-2026-12-12.md)
    "oferta_clara": "só pelo 1º quadro e pelo título dá para dizer o que o vídeo oferece, para quem e qual é o ganho",
    "imagem_especifica": "as imagens mostram ESTE assunto; se serviriam para qualquer outro vídeo (executivo genérico, "
                         "robô genérico, fundo tecnológico) = false",
    "gancho_do_pedido": "o 1º quadro mantém o elemento central do pedido do dono (nome, ano, produto, gancho); pedido "
                        "não informado = true",
    "gratis_comprovado_claro": "nada na tela ou na fala dá a entender que é grátis, disponível ou comprovado algo que "
                               "não é (ex.: 'grátis no inema.club' logo depois do produto de outra empresa = false)",
    "capa_combina": "o primeiro quadro (capa) tem a manchete e combina com o título do vídeo",
}

PEDIDO = """Você confere o ACABAMENTO VISUAL de um vídeo curto pronto para publicar: imagem e layout, não o roteiro.
O dono do canal já reprovou vídeos por texto cortado, texto por cima da etiqueta, manchete com cara de parágrafo, foto que
não acompanha a fala, cena de IA num fato real e capa que não combina com a chamada.

RÉGUA DO DONO, vale para todos os pontos: só é defeito o que uma pessoa NOTARIA vendo o vídeo uma vez, no celular, em
velocidade normal. Julgue como quem assiste, não como quem procura erro.
- NÃO é defeito: imagem em tom mais escuro, fundo apagado, foto ou print escurecido atrás da manchete, texto pequeno de
  fundo que ninguém precisa ler.
- É defeito: não dar para ler justamente o que a fala ou a marcação amarela está apontando; letra em cima de letra;
  palavra cortada; imagem errada, deformada ou com letras inventadas.
- Cada imagem traz DOIS momentos do vídeo com 0,7 s de diferença ({ordem}). Só conta o que aparece nos dois. Telas
  misturadas, texto pela metade ou fundo preto num deles é transição ou animação: ignore.
- Na dúvida se a pessoa notaria, não anote. Vídeo sem problema tem a lista vazia.

Leia com a ferramenta Read cada imagem abaixo (o segundo do vídeo está no nome do arquivo):
{quadros}
Formato: {formato}, {dur:.0f} s. Título: {titulo}

O PEDIDO DO DONO: {pedido}

O QUE A FALA DIZ (pode faltar; use para julgar se a imagem acompanha):
{fala}

Antes dos pontos, em "oferta", diga em uma frase, sem copiar o título: o que o vídeo oferece, para quem e o ganho.
Responda true/false para cada ponto:
{pontos}

Liste os problemas que uma pessoa notaria, cada um com o segundo, o que está errado e como corrigir (concreto).
Nota 0–10 para o acabamento visual (4 = o visual faz a pessoa largar o vídeo, 6 = ela nota defeito mais de uma vez,
8 = no máximo um defeito pequeno, 10 = nada a notar).

Responda SÓ com JSON numa linha:
{{"oferta": "<uma frase>", {campos}, "problemas": [{{"t": <s>, "ponto": "<chave>", "o_que": "...", "corrigir": "..."}}], "nota": 0-10, "resumo": "<uma frase>"}}"""


def sh(*a):
    return subprocess.run(list(a), capture_output=True, text=True)


def quadros(video, saida):
    dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)).stdout)
    wh = sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
            str(video)).stdout.strip().split(",")
    vertical = int(wh[1]) > int(wh[0])
    pasta = saida / "visual-quadros"
    pasta.mkdir(parents=True, exist_ok=True)
    escala = "scale=540:-2" if vertical else "scale=960:-2"   # legível: o qa_viral usa ~180 px no 9:16
    junta = "hstack" if vertical else "vstack"   # o par vira uma imagem só: mais Reads estourariam o --max-turns
    ts = [0.5] + [dur * (i + 0.5) / (QUADROS - 1) for i in range(QUADROS - 1)]
    arqs = []
    for t in ts:
        a = pasta / f"q-{t:05.1f}s.jpg"
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video),
           "-ss", f"{max(0, min(t + PAR, dur - 0.1)):.2f}", "-i", str(video), "-filter_complex",
           f"[0:v]{escala}[a];[1:v]{escala}[b];[a][b]{junta}=inputs=2[o]", "-map", "[o]", "-frames:v", "1",
           "-q:v", "3", str(a))
        if a.exists():
            arqs.append(a)
    return arqs, dur, vertical


def fala_de(pasta):
    try:
        cenas = json.loads((Path(pasta) / "roteiro-pt.json").read_text())
        cenas = cenas.get("scenes", cenas) if isinstance(cenas, dict) else cenas
        return " ".join(str(c.get("speech") or "") for c in cenas)[:3000]
    except (OSError, ValueError, AttributeError, TypeError):
        return "(sem roteiro)"


def julgar(pedido, pasta):
    cmd = os.environ.get("VISUAL_CMD")
    base = cmd.split() if cmd else ["claude", "-p", "--output-format", "json", "--max-turns", "15",
                                    "--allowedTools", "Read", "--add-dir", str(pasta), "--"]
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}   # só pela assinatura
    procs = [subprocess.Popen(base + [pedido], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                              stdin=subprocess.DEVNULL, env=env) for _ in range(VOTOS)]
    votos, erros = [], []
    for pr in procs:
        try:
            out, _ = pr.communicate(timeout=900)
            res = json.loads(out)["result"].strip() if out.lstrip().startswith("{\"") and "\"result\"" in out else out
            v = json.loads(res[res.index("{"): res.rindex("}") + 1])
            int(v["nota"])
            votos.append(v)
        except Exception as e:
            pr.kill()
            erros.append(str(e)[:160])
    if not votos:
        raise RuntimeError("; ".join(erros) or "sem resposta")
    c = {k: sum(bool(v.get(k)) for v in votos) * 2 > len(votos) for k in PONTOS}
    c["nota"] = int(statistics.median(int(v["nota"]) for v in votos))
    duro = min(votos, key=lambda v: int(v["nota"]))
    c["oferta"] = duro.get("oferta") or ""
    c["problemas"], c["resumo"] = duro.get("problemas") or [], duro.get("resumo") or ""
    c["votos"] = [{k: v.get(k) for k in tuple(PONTOS) + ("nota",)} for v in votos]
    return c


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = {a.split("=")[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
    if not args or not Path(args[0]).is_file():
        print("uso: critico_visual.py <video.mp4> [--pasta=…] [--saida=…]")
        sys.exit(2)
    video = Path(args[0]).resolve()
    saida = Path(opt.get("--saida", video.parent))
    saida.mkdir(parents=True, exist_ok=True)
    pasta = Path(opt["--pasta"]) if opt.get("--pasta") else video.parent.parent
    ped = {}
    if (pasta / "pedido.json").exists():
        ped = json.loads((pasta / "pedido.json").read_text())
    arqs, dur, vertical = quadros(video, saida)
    h = hashlib.sha1(b"".join(a.read_bytes() for a in arqs)).hexdigest()
    arq = saida / f"visual-{video.stem}.json"
    c = json.loads(arq.read_text()) if arq.exists() else {}
    if c.get("hash") != h:
        pedido = PEDIDO.format(quadros="\n".join(f"- {a}" for a in arqs), dur=dur,
                               formato="vertical 9:16" if vertical else "horizontal 16:9",
                               ordem="à esquerda o primeiro, à direita o seguinte" if vertical else
                                     "em cima o primeiro, embaixo o seguinte",
                               titulo=ped.get("titulo") or video.stem,
                               pedido=str(ped.get("pedido") or "(não informado)")[:2000], fala=fala_de(pasta),
                               pontos="\n".join(f"{i}. {k}: {t}?" for i, (k, t) in enumerate(PONTOS.items(), 1)),
                               campos=", ".join(f'"{k}": true|false' for k in PONTOS))
        try:
            c = julgar(pedido, saida)
        except Exception as e:
            print(f"crítico visual sem resposta (só registra, não barra): {str(e)[:240]}")
            sys.exit(0)
        c["hash"], c["regua"] = h, REGUA
        arq.write_text(json.dumps(c, ensure_ascii=False, indent=1))
        try:
            with open(REGISTRO, "a") as f:
                f.write(json.dumps({"data": time.strftime("%Y-%m-%d %H:%M:%S"), "video": str(video), "id": ped.get("id"),
                                    "regua": REGUA, "nota": c["nota"], "oferta": c["oferta"], **{k: c.get(k) for k in PONTOS},
                                    "problemas": c["problemas"], "resumo": c["resumo"]}, ensure_ascii=False) + "\n")
        except OSError:
            pass
    nao = [k for k in PONTOS if not c.get(k)]
    print(f"crítico visual: nota {c['nota']} · não em: {', '.join(nao) or 'nenhum'} — {c.get('resumo', '')} (só registra)")
    for p in (c.get("problemas") or [])[:6]:
        print(f"  {p.get('t')} s · {p.get('ponto')}: {p.get('o_que')} → {p.get('corrigir')}")
    sys.exit(0)


if __name__ == "__main__":
    main()
