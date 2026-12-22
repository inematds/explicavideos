"""Relatório da manhã: uma mensagem, 3 vídeos às cegas, estatística e o que precisa de alguém (Nei 22/12/2026)."""
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / p) for p in ("bot", "engine/v2")]
import relatorio_criticos as rc  # noqa: E402

HOJE = dt.date(2026, 12, 23)


def video(i, **k):
    return {"id": f"v{i}", "mp4": f"/x/v{i}/entrega/v{i}-916.mp4", "titulo": f"Título do vídeo número {i} com o nome do kit",
            "canais": ["lives3"], "assunto": f"INEMA · KIT {i}", "dur": 30.0, "msg": 6000 + i, "estado": "na fila", "item": 5000 + i,
            "notas": {"texto": 8, "apelo": 5, "visual": 5}, "problemas": [], "regua": 2, **k}


@pytest.fixture(autouse=True)
def isolado(tmp_path, monkeypatch):
    monkeypatch.setattr(rc, "GUARDA", tmp_path)
    monkeypatch.setattr(rc, "x3", lambda sql, *a: [(70,)] if "COUNT" in sql else [(9001,), (9002,)])
    pausas = []
    class R: returncode = 0
    monkeypatch.setattr(rc.subprocess, "run", lambda cmd, **k: pausas.append(cmd) or R())
    return pausas


def test_60_videos_cabem_numa_mensagem_sem_nota_e_o_filtro_do_v3_deixa_passar():
    vs = [video(i, problemas=[{"ponto": "sem_sobreposicao", "t": 3}] if i % 4 == 0 else []) for i in range(60)]
    fora = [{"titulo": f"Vídeo de fora {i}", "canal": "lives1", "motivo": "RuntimeError: codex encerrou com código 1"} for i in range(9)]
    m = rc.mensagem(HOJE, vs, rc.elege(vs, HOJE), fora, [("vigia-x", "abc", "lives12", "motivo")] * 7, [1, 2])
    assert len(m) < 1800 and m.count("· msg ") == 3
    assert "Com defeito que uma pessoa notaria: 15 de 60 (mais comum: letra em cima de letra, 15)" in m
    assert "o Codex não escreveu a descrição" in m and "E mais 5 de fora" in m and "e mais 4" in m
    corpo = m.lower()
    assert not any(p in corpo for p in ("apelo", "nota 5", "visual 5", "melhor", "pior"))      # nada que influencie o voto
    sys.path.insert(0, str(Path.home() / "projetos/wifi/scripts"))
    av = pytest.importorskip("aviso_relevante")
    assert av.classifica(m, av.carregar())[0]
    sem_voto = rc.mensagem(HOJE, vs, [], fora, [], [])
    assert av.classifica(sem_voto, av.carregar())[0]


def test_so_manda_se_houver_algo_para_o_nei():
    assert rc.mensagem(HOJE, [video(1, estado="no ar")], [], [], [], []) is None


def test_elege_curtos_da_fila_um_por_assunto_com_os_dois_extremos():
    vs = [video(i, notas={"texto": 8, "apelo": 5, "visual": 4 + i % 3}) for i in range(9)]
    vs += [video(20, notas={"visual": 10}, estado="no ar"), video(21, notas={"visual": 10}, dur=200.0), video(22, notas={"visual": 1}, msg=None),
           video(23, notas={"visual": 9}, assunto="A"), video(24, notas={"visual": 9}, assunto="A"), video(25, notas={"visual": 2})]
    e = rc.elege(vs, HOJE)
    ids = {v["id"] for v in e}
    assert len(e) == 3 and "v25" in ids and len(ids & {"v23", "v24"}) == 1
    assert [v["id"] for v in rc.elege(vs, HOJE)] == [v["id"] for v in e]     # a ordem não muda se rodar de novo


@pytest.mark.parametrize("texto, esperado", [
    ("1 sim, 2 não confuso, 3 sim", [(1, True, ""), (2, False, "confuso"), (3, True, "")]),
    ("votos 1 s 2 n 3 s", [(1, True, ""), (2, False, ""), (3, True, "")]),
    ("6089 sim; 6194 não, letra em cima de letra; 6192 sim", [(6089, True, ""), (6194, False, "letra em cima de letra"), (6192, True, "")]),
    ("1) Sim\n2) Nao: muito escuro\n3) sim", [(1, True, ""), (2, False, "muito escuro"), (3, True, "")]),
    ("gostei de todos", []),
])
def test_le_o_voto_do_jeito_que_ele_escreve(texto, esperado):
    assert rc.le_voto(texto) == esperado


def test_voto_fica_guardado_com_as_notas_e_o_nao_pausa_na_fila(tmp_path, isolado, capsys):
    (tmp_path / "2026-12-23.votar.json").write_text(json.dumps([video(1), video(2), video(3)]))
    rc.registra_voto("1 sim, 6002 não confuso")
    vs = rc.votos()
    assert [(v["n"], v["publicaria"], v["motivo"]) for v in vs] == [(1, True, ""), (2, False, "confuso")]
    assert vs[1]["notas"] == {"texto": 8, "apelo": 5, "visual": 5} and vs[1]["dia"] == "2026-12-23"
    assert [c[-2:] for c in isolado] == [["pausar", "9001"], ["pausar", "9002"]]
    rc.registra_voto("2 sim")                                                  # mudou de ideia: vale o último
    assert len(rc.votos()) == 2 and rc.votos()[1]["publicaria"]
    assert "2 de 30" in capsys.readouterr().out


def test_voto_que_nao_da_para_entender_nao_grava_nada(tmp_path):
    (tmp_path / "2026-12-23.votar.json").write_text(json.dumps([video(1)]))
    with pytest.raises(SystemExit):
        rc.registra_voto("legal")
    rc.registra_voto("8 sim")
    assert rc.votos() == []


def test_critico_visual_tem_hora_para_acabar(tmp_path, monkeypatch):
    rodou = []
    monkeypatch.setattr(rc, "um_visual", rodou.append)
    ms = [tmp_path / f"v{i}/entrega/v{i}.mp4" for i in range(5)]
    monkeypatch.setattr(rc, "ORCAMENTO", 60)
    rc.roda_visual(ms)
    assert len(rodou) == 5
    monkeypatch.setattr(rc, "ORCAMENTO", -1)
    assert rc.roda_visual(ms) == 5 and len(rodou) == 5     # a hora acabou: não começa mais nenhum e diz quantos faltaram


def test_ensaio_nao_mexe_no_arquivo_do_dia(tmp_path):
    (tmp_path / "2026-12-23.md").write_text("original")
    rc.guarda(HOJE, "m", ["b"], [], [video(1)], True)
    assert (tmp_path / "2026-12-23.md").read_text() == "original" and not (tmp_path / "2026-12-23.votar.json").exists()


def test_de_fora_diz_o_motivo_e_entrega_em_curso_nao_e_alarme(tmp_path, monkeypatch):
    import os, time
    monkeypatch.setattr(rc.recoloca_fila, "orfaos", lambda: [])
    def peca(nome, horas, fim=None):
        mp4 = tmp_path / nome / "entrega" / f"{nome}-916.mp4"
        mp4.parent.mkdir(parents=True)
        mp4.write_bytes(b"x")
        os.utime(mp4, (time.time() - horas * 3600,) * 2)
        if fim:
            (tmp_path / nome / "BOT-FIM.md").write_text(fim)
        return video(1, id=nome, titulo=nome, mp4=str(mp4), estado=rc.estado(mp4)[0])
    vs = [peca("rodando", 1), peca("parou", 5), peca("falhou", 1, "Falhou em parte\n- 9x16 · lives1: NÃO publicado (sem cota)\n")]
    assert [v["estado"] for v in vs] == ["terminando", "de fora", "de fora"]
    assert {o["id"]: o["motivo"] for o in rc.de_fora(vs)} == {"parou": "a entrega parou antes de publicar", "falhou": "sem cota"}


def test_voto_pelo_numero_da_mensagem_vale_para_lista_de_outro_dia(tmp_path):
    (tmp_path / "2026-12-22.votar.json").write_text(json.dumps([video(1), video(2)]))
    (tmp_path / "2026-12-23.votar.json").write_text(json.dumps([video(7), video(8)]))
    rc.registra_voto("6002 sim, 1 sim")
    assert [(v["dia"], v["n"], v["id"]) for v in rc.votos()] == [("2026-12-22", 2, "v2"), ("2026-12-23", 1, "v7")]


def test_critico_travado_e_morto_com_os_filhos(tmp_path, monkeypatch):
    import os, subprocess, time
    monkeypatch.undo()                                   # aqui o subprocess tem de ser o de verdade
    (tmp_path / "engine/v2").mkdir(parents=True)
    (tmp_path / "engine/v2/critico_visual.py").write_text(
        "import subprocess, sys, pathlib\nf = subprocess.Popen(['sleep', '60'])\n"
        f"pathlib.Path({str(tmp_path / 'filho')!r}).write_text(str(f.pid))\nf.wait()\n")
    monkeypatch.setattr(rc, "EV", tmp_path)
    monkeypatch.setattr(rc, "TETO", 1.5)
    t0 = time.time()
    rc.um_visual(tmp_path / "v/entrega/v.mp4")
    assert time.time() - t0 < 10
    time.sleep(0.3)
    estado = subprocess.run(["ps", "-o", "stat=", "-p", (tmp_path / "filho").read_text()], capture_output=True, text=True).stdout.strip()
    assert estado in ("", "Z") or estado.startswith("Z")   # o neto (o claude -p) não fica rodando sozinho
