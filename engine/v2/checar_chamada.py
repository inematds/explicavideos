#!/usr/bin/env python3
"""Portão da CHAMADA do explicavideo (D20, Nei 12/11/2026): clareza + atenção antes do avatar.

Regra: ~/projetos/inema-design/regras/chamada.md. "Não adianta estar claro e correto se não chama atenção, não mexe na
dor ou desejo." Caso: escrita-e-engenharia (lives3, 12/11) abriu com "Imagina…", não disse o nome do método, título de
inventário ("8 frases") e CTA "Comenta PROVA".

Uso: checar_chamada.py <pasta>   (lê <pasta>/roteiro-pt.json, <pasta>/yt.txt e <pasta>/chamada.json)
     refazvideo: checar_chamada.py $OUT --roteiro $OUT/roteiro/pt.json --sem-titulo
Saída: linhas "erro: …" / "aviso: …" e "chamada ok" na última linha; sai 1 se houver erro.
"""
import json
import re
import sys
from pathlib import Path

VALE_DESDE = 1794499200 # 2026-11-12 13:00 BRT: ficha anterior a isto (em andamento) sem chamada.json só recebe aviso
PAL_15S = 45         # ~15 s de fala a ~180 palavras/min
PAL_25S = 75          # ~25 s: a dor/desejo em "você" tem de aparecer até aqui (erro); até 15 s é o ideal (aviso)
PAL_METODO = 60       # ~20 s: o nome do método (quando houver) é dito até aqui
FORMATOS = {"acusacao", "promessa", "perda", "contrario", "numero", "estatistica", "pergunta", "nome", "noticia",
            "terceiro", "provocacao", "produto",   # produto: D30, Nei 24/11/2026
            "fim_da_perda", "autoridade"}          # D32 (D20 revista), Nei 27/11/2026
DOR_DESCRITA = {"acusacao", "perda"}   # com publico_ja_sabe=sim só entram com por_que_dor (chamada.md §2f)
VOCE = re.compile(r"\b(voc[eê]s?|seus?|suas?|te|teu|tua|contigo)\b", re.I)
ABERTURA_PROIBIDA = re.compile(r"^\W*(imagin[ae]|pense|neste v[ií]deo|nesse v[ií]deo|hoje (vamos|eu vou)|voc[eê] sabia|"
                               r"sabia que|eu fiz|eu criei|eu testei|ent[aã]o\b|neste momento)", re.I)
NESTE_VIDEO = re.compile(r"\bne(st|ss)e v[ií]deo\b", re.I)
NUM = (r"\d+|um|uma|dois|duas|tr[eê]s|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|quinze|vinte|trinta|cinquenta|cem")
INVENTARIO = re.compile(rf"\b({NUM})\s+(frases|t[eé]cnicas|dicas|solu[cç][oõ]es|passos|coisas|ferramentas|prompts|truques|"
                        r"segredos|erros|formas|jeitos|motivos|regras|li[cç][oõ]es|recursos|comandos|habilidades|skills|"
                        r"m[eé]todos|maneiras|h[aá]bitos|ideias|apps|sites)\b", re.I)
CTA_PALAVRA = re.compile(r"\b[Cc]oment[ae]\s+(a\s+palavra\s+)?[\"'“]?[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}\b")   # "Comenta PROVA"
CTA_PROIBIDO = re.compile(r"\bcoment[ae]\s+a\s+palavra\b|\bme\s+pe[cd]e\s+o\s+link\b|\bpe[cd]e\s+o\s+link\b|"
                          r"\blink\s+na\s+bio\b|\b(te|lhe)\s+(mando|envio|passo)\b|\bno\s+(direct|privado)\b|\bna\s+dm\b|"
                          r"\bfixad[oa]\b|\bcoment[ae]\s+\S+\s+que\s+(eu\s+)?(te\s+)?(mando|envio|passo)\b", re.I)
INEMA = re.compile(r"inema\s*(\.|ponto)\s*club", re.I)


SABE_CANAL = {"lives1": True, "lives4": True, "lives7": True,
              "lives2": False, "lives8": False, "lives12": False, "lives24": False}   # D32; lives3/lives11 pelo assunto


def _canais(p):
    try:
        return json.loads((Path(p) / "pedido.json").read_text()).get("canais") or []
    except (OSError, ValueError):
        return []


def _padrao_canal(p):
    return next((SABE_CANAL[c] for c in _canais(p) if c in SABE_CANAL), None)


def norm(s):
    return re.sub(r"\s+", " ", s.lower()).strip()


def checar(pasta, roteiro=None, sem_titulo=False):
    p = Path(pasta)
    erros, avisos = [], []
    rot = Path(roteiro) if roteiro else p / "roteiro-pt.json"
    if not rot.exists():
        return [f"sem {rot}"], []
    cenas = json.loads(rot.read_text())
    falas = [str(c.get("speech") or "") for c in cenas]
    tudo = " ".join(falas)
    pal = tudo.split()

    # 1. bloco CHAMADA
    cj = p / "chamada.json"
    ch = {}
    rec = p / "ficha.recibo"
    if not cj.exists() and rec.exists() and rec.stat().st_mtime < VALE_DESDE:
        avisos.append("ficha feita antes da regra da chamada (12/11/2026 13h): sem chamada.json, só avisa")
        return [], avisos
    if not cj.exists():
        erros.append("falta chamada.json (dor_ou_desejo, quem, nucleo, por_que_importa, metodo, formato) — "
                     "regra inema-design/regras/chamada.md §1; escreva antes do roteiro")
    else:
        ch = json.loads(cj.read_text())
        for k in ("dor_ou_desejo", "quem", "nucleo", "por_que_importa", "formato"):
            if not str(ch.get(k) or "").strip():
                erros.append(f"chamada.json sem '{k}'")
        if ch.get("dor_ou_desejo") and ch["dor_ou_desejo"] not in ("dor", "desejo"):
            erros.append("chamada.dor_ou_desejo: 'dor' ou 'desejo'")
        if ch.get("formato") and ch["formato"] not in FORMATOS:
            erros.append(f"chamada.formato '{ch['formato']}': um de {sorted(FORMATOS)}")
        # D32 (27/11/2026): quem já sabe do assunto não precisa ouvir a dor descrita; a dor vem pelo outro lado
        sabe = str(ch.get("publico_ja_sabe") or "").strip().lower().replace("ã", "a")
        if not sabe:
            avisos.append("chamada.json sem 'publico_ja_sabe' (sim|nao): quem assiste já vive o assunto? "
                          "com 'sim', abra pela perda virada (chamada.md §2f)")
        elif sabe in ("sim", "nao") and _padrao_canal(p) not in (None, sabe == "sim"):
            avisos.append(f"publico_ja_sabe='{sabe}' contraria o padrão do canal ({_canais(p)}): confira (chamada.md §2f)")
        if sabe and sabe not in ("sim", "nao"):
            erros.append("chamada.publico_ja_sabe: 'sim' ou 'nao'")
        if sabe == "sim" and (ch.get("dor_ou_desejo") == "dor" or ch.get("formato") in DOR_DESCRITA) \
                and not str(ch.get("por_que_dor") or "").strip():
            erros.append("público já sabe do assunto e a chamada descreve a dor (dor_ou_desejo=dor ou formato "
                         f"'{ch.get('formato')}'): pegue a dor pelo outro lado — fim_da_perda ('Pare de perder tokens'), "
                         "contrario ('você ainda usa do jeito antigo') ou autoridade — ou justifique em 'por_que_dor' "
                         "(chamada.md §2f, D32)")
        if ch.get("nucleo") and INVENTARIO.search(ch["nucleo"]):
            erros.append(f"chamada.nucleo é inventário ('{INVENTARIO.search(ch['nucleo']).group(0)}'): diga o que a "
                         "pessoa ganha ou deixa de perder, não quantas peças tem")

    # 1b. FOCO (D33, Nei 28/11/2026: "provar é bom, mas é só uma parte; o foco é o interesse do público. Quando
    # dou o ângulo, temos de focar nisso"). Refazvideo: a NOVIDADE da referência é o foco; "foco:" do pedido vence.
    # Cada palavra-chave tem de estar no núcleo/manchete, no título (se houver) e na fala até ~25 s.
    if ch:
        if str(ch.get("origem") or "").lower() == "refazvideo" and not str(ch.get("noticia") or "").strip():
            erros.append("refazvideo sem 'noticia' no chamada.json: escreva a novidade da referência em 1 frase + "
                         "'noticia_palavras' (o ângulo próprio só complementa; D33)")
        topo = norm(" ".join(str(ch.get(k) or "") for k in ("nucleo", "manchete")))
        tit_ch = norm(str(ch.get("titulo_youtube") or ""))
        ab = norm(" ".join(pal[:PAL_25S]))
        for campo, chave in (("noticia", "noticia_palavras"), ("foco", "foco_palavras")):
            if not str(ch.get(campo) or "").strip():
                continue
            palavras = [str(x).strip() for x in (ch.get(chave) or []) if str(x).strip()]
            if not palavras:
                erros.append(f"chamada.{campo} sem '{chave}' (1–3 palavras que a chamada tem de dizer; D33)")
                continue
            for w in palavras:
                faltou = [onde for onde, txt in (("núcleo/manchete", topo), ("titulo_youtube", tit_ch),
                                                  ("fala até ~25 s", ab)) if txt and norm(w) not in txt]
                if faltou:
                    erros.append(f"o {campo} ('{w}') não está em {', '.join(faltou)}: a chamada tem de falar do "
                                 f"{'que o Nei pediu' if campo == 'foco' else 'que a referência trouxe de novo'} (D33)")

    # 2. abertura: sem fórmula proibida, dor/desejo em "você" cedo
    frase1 = re.split(r"(?<=[.!?])\s", (falas[0] if falas else "").strip())[0]
    if ABERTURA_PROIBIDA.search(frase1):
        erros.append(f"abertura proibida na 1ª frase ('{frase1[:70]}'): comece pela dor/desejo ou pelo fato mais forte "
                     "(texto.md: nada de 'Imagine…', 'Neste vídeo…', 'Você sabia…')")
    ab15, ab25 = " ".join(pal[:PAL_15S]), " ".join(pal[:PAL_25S])
    if not VOCE.search(ab25):
        erros.append("até ~25 s a fala não fala com a pessoa ('você/seu/sua'): a dor ou o desejo dela tem de aparecer já")
    elif not VOCE.search(ab15):
        avisos.append("o 'você' só aparece depois de ~15 s: o ideal é a dor/desejo da pessoa nos primeiros 15 s")
    if NESTE_VIDEO.search(ab15):
        avisos.append("'neste vídeo' nos primeiros 15 s: troque pela promessa direta ('no fim você sai com…')")

    # 3. método nomeado
    met = str(ch.get("metodo") or "").strip()
    if met:
        n = norm(tudo).count(norm(met))
        if norm(met) not in norm(" ".join(pal[:PAL_METODO])):
            erros.append(f"o nome do método '{met}' não é dito até ~20 s (a pessoa tem de saber o nome da solução cedo)")
        if n < 2:
            erros.append(f"o nome do método '{met}' aparece {n}× na fala: diga pelo menos 2× (abertura e fecho)")

    # 4. título (yt.txt, 1ª linha)
    yt = p / "yt.txt"
    tit = yt.read_text().splitlines()[0].strip() if yt.exists() and yt.read_text().strip() else ""
    if sem_titulo and not tit:
        avisos.append("sem título ainda (--sem-titulo): confira na publicação que ele sai do núcleo, sem inventário")
    elif not tit:
        erros.append("sem título (yt.txt, 1ª linha)")
    else:
        if INVENTARIO.search(tit):
            erros.append(f"título com contagem de inventário ('{INVENTARIO.search(tit).group(0)}'): o título leva a "
                         "dor/desejo e o nome do método; número só de FATO (nota, resultado medido)")
        if met and norm(met) not in norm(tit) and not VOCE.search(tit):
            avisos.append(f"título sem o nome do método ('{met}') e sem 'você/sua/seu': confira se a chamada está nele")

    # 5. CTA (última cena): engajamento natural, sem pedir palavra nem link
    cta = falas[-1] if falas else ""
    m = CTA_PALAVRA.search(cta) or CTA_PROIBIDO.search(cta)
    if m:
        erros.append(f"CTA pede palavra/link/recompensa ('{m.group(0)}'): faça uma pergunta de verdade e diga que está "
                     "no inema.club, direto na internet (chamada.md §4)")
    ult = cenas[-1] if cenas else {}
    tela = " · ".join([*(str(x) for x in (ult.get("labels") or [])), str(ult.get("takeaway") or ""), str(ult.get("title") or "")])
    m = CTA_PALAVRA.search(tela) or CTA_PROIBIDO.search(tela)
    if m:
        erros.append(f"tela do fecho (labels/takeaway) pede palavra/link ('{m.group(0)}'): a tela leva a pergunta ou o inema.club")
    if yt.exists():
        m = CTA_PALAVRA.search(yt.read_text()) or CTA_PROIBIDO.search(yt.read_text())
        if m:
            erros.append(f"yt.txt pede palavra/link ('{m.group(0)}'): a descrição termina com a pergunta do fecho, sem pedir palavra")
    if "?" not in cta:
        erros.append("CTA sem pergunta: o fecho pergunta algo da vida/opinião da pessoa, ligado à dor/desejo")
    if not INEMA.search(cta):
        erros.append("CTA sem 'inema ponto club' (onde está o kit/conteúdo, grátis se for verdade)")
    return erros, avisos


def main():
    import argparse
    ap = argparse.ArgumentParser(description="portão da chamada (D20)")
    ap.add_argument("pasta")
    ap.add_argument("--roteiro", help="roteiro fora da pasta (refazvideo: $OUT/roteiro/pt.json)")
    ap.add_argument("--sem-titulo", action="store_true", help="título ainda não existe (só avisa)")
    a = ap.parse_args()
    erros, avisos = checar(a.pasta, a.roteiro, a.sem_titulo)
    for a in avisos:
        print(f"aviso: {a}")
    for e in erros:
        print(f"erro: {e}")
    if erros:
        print(f"chamada reprovada: {len(erros)} erro(s) — regra ~/projetos/inema-design/regras/chamada.md")
        sys.exit(1)
    print("chamada ok")


if __name__ == "__main__":
    main()
