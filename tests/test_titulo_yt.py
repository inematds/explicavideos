"""Título do YouTube: cabe em 100 caracteres, não corta palavra nem acento (22/12/2026)."""
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "bot"))
from titulo_yt import titulo_yt  # noqa: E402

PAINEL = "Você ainda só digita para o seu agente? Dê voz a ele com o Painel de Voz (guia e kit grátis)"


def test_o_caso_que_perdeu_o_video_cabe_inteiro():
    assert titulo_yt(PAINEL, "9x16") == PAINEL + " #shorts"


@pytest.mark.parametrize("fmt, titulo, esperado", [
    # sai o parêntese inteiro, nunca metade dele
    ("9x16", "Pare de torcer para a IA não apagar nada: MCP 2 na prática mostra ela perguntando antes (grátis)",
     "Pare de torcer para a IA não apagar nada: MCP 2 na prática mostra ela perguntando antes #shorts"),
    ("9x16", "Seu SaaS vai ser copiado: ensine a equipe e não vire plantão (kit consultoria evolução, grátis)",
     "Seu SaaS vai ser copiado: ensine a equipe e não vire plantão #shorts"),
    # termina na pausa e guarda o nome
    ("9x16", "Quer que o Google e as IAs saibam da sua empresa sem comprar link? Rede INEMA, guia e kit grátis",
     "Quer que o Google e as IAs saibam da sua empresa sem comprar link? Rede INEMA #shorts"),
    # sem pausa boa: corta entre palavras e não deixa preposição pendurada
    ("9x16", "Sua automação deveria parar aqui: o Portão das 5 perguntas confere o passo anterior antes do clique",
     "Sua automação deveria parar aqui: o Portão das 5 perguntas confere o passo anterior #shorts"),
    # a etiqueta não dobra
    ("9x16", "Quem confere o que a IA fez? Revisão cruzada para quem não programa (1 de 5 → 5 de 5) #shorts",
     "Quem confere o que a IA fez? Revisão cruzada para quem não programa (1 de 5 → 5 de 5) #shorts"),
    # 16:9 com 99 caracteres e acentos: antes saía cortado, cabe inteiro
    ("16x9", "O mesmo X, quatro sons: acerte a pronúncia pelo ouvido com o método Ouvir, Agrupar, Repetir, Testar",
     "O mesmo X, quatro sons: acerte a pronúncia pelo ouvido com o método Ouvir, Agrupar, Repetir, Testar"),
    ("16x9", "Título curto", "Título curto"),
])
def test_casos_reais(fmt, titulo, esperado):
    assert titulo_yt(titulo, fmt) == esperado


@pytest.mark.parametrize("n", range(80, 140))
def test_nunca_passa_do_limite_nem_quebra_acento(n):
    t = ("ação é grátis à noite, são três opções " * 6)[:n].strip()
    for fmt in ("16x9", "9x16"):
        r = titulo_yt(t, fmt)
        assert len(r) <= 100
        r.encode("utf-8")
        base = r.removesuffix(" #shorts")
        assert t.startswith(base)
        assert len(base) == len(t) or not t[len(base)].isalnum()   # o corte cai entre palavras


def test_uma_palavra_gigante_ainda_devolve_algo():
    assert 0 < len(titulo_yt("x" * 180, "9x16")) <= 100


def test_pela_linha_de_comando_como_o_entrega_sh_chama():
    r = subprocess.run([sys.executable, str(RAIZ / "bot/titulo_yt.py"), "9x16", PAINEL], capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout == PAINEL + " #shorts\n"


def test_o_entrega_sh_usa_o_titulo_yt_e_nao_o_cut():
    sh = (RAIZ / "bot/entrega.sh").read_text()
    assert "titulo_yt.py" in sh
    assert not [l for l in sh.splitlines() if "$TIT" in l and "cut -c" in l]
