#!/usr/bin/env python3
"""Título do YouTube a partir do título do pedido: cabe em 100 caracteres e termina em frase inteira.

Até 22/12/2026 o entrega.sh usava `cut -c1-91`, que conta BYTES: cada acento valia 2, o título saía no meio da palavra
("roda no seu computador, grát #shorts", 53 títulos em 30 dias) e, quando o corte caía dentro do acento, o x3 quebrava
com UnicodeEncodeError e o vídeo nem entrava na fila (dois Shorts perdidos em 20 e 21/12).

No 9:16, título inteiro vale mais que a etiqueta: se " #shorts" não couber, ela sai (o YouTube reconhece o Short pelo formato,
e a descrição já leva #Shorts), porque encurtar tiraria o nome do kit (D20). Só quando a mesma produção também tem o 16:9
(`par`) a etiqueta fica e o título encurta: é o que diferencia os dois no canal (o yt-pubx barra título repetido, FALHAS 07/11).

Uso: titulo_yt.py <16x9|9x16> "<título>" [par]
"""
import re
import sys

LIMITE = 100
ETIQUETA = " #shorts"
MINIMO = 50   # pausa antes disto jogaria fora título demais: melhor cortar entre palavras
# palavra que não pode ficar no fim de um título cortado
SOLTAS = set("a o as os um uma uns umas e ou que se de do da dos das em no na nos nas ao aos à às com sem por pelo pela "
             "pelos pelas para pra até entre sobre antes depois como quando seu sua seus suas mais não é the of and to "
             "in for with el la los las y del en".split())


def fechado(t):
    return t.count("(") == t.count(")") and t.count("“") == t.count("”") and t.count('"') % 2 == 0


def limpa(t, soltas=False):
    """Tira pontuação pendurada do fim; com `soltas`, também a preposição que ficou sem par."""
    while True:
        novo = re.sub(r"[\s,;:|·–—\-+/(]+$", "", t)
        ult = novo.rsplit(" ", 1)
        if soltas and len(ult) == 2 and ult[1].lower() in SOLTAS:
            novo = ult[0]
        if novo == t:
            return t
        t = novo


def encurta(t, limite):
    if len(t) <= limite:
        return t
    pausas = {m.start() for m in re.finditer(r" \(| \| | [·–—] |, |: |; ", t)} | {m.end() for m in re.finditer(r"[?!.](?= )", t)}
    boas = [limpa(t[:p]) for p in pausas if p <= limite]
    boas = [b for b in boas if len(b) >= MINIMO and fechado(b)]
    if boas:
        return max(boas, key=len)
    corte = t[:limite + 1].rsplit(" ", 1)[0][:limite]
    while not fechado(corte) and "(" in corte:   # parêntese que ficou aberto sai inteiro
        corte = corte[:corte.rindex("(")]
    return limpa(corte, soltas=True) or t[:limite]


def titulo_yt(titulo, formato, par=False):
    t = " ".join(str(titulo).split())
    if formato != "9x16":
        return encurta(t, LIMITE)
    t = re.sub(r"(\s*#shorts?\b)+\s*$", "", t, flags=re.I)
    if not par and len(t) > LIMITE - len(ETIQUETA):
        return encurta(t, LIMITE)
    return encurta(t, LIMITE - len(ETIQUETA)) + ETIQUETA


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or sys.argv[1] not in ("16x9", "9x16"):
        sys.exit(__doc__.strip().splitlines()[-1])
    print(titulo_yt(sys.argv[2], sys.argv[1], sys.argv[3:] == ["par"]))
