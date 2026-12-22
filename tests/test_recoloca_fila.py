"""Vídeo pronto que falhou ao entrar na fila do x3 volta; recusa de verdade e conteúdo com data, não (22/12/2026)."""
import json
import os
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bot"))
import recoloca_fila as rf  # noqa: E402

ACENTO = "UnicodeEncodeError: 'utf-8' codec can't encode character '\\udcc3' in position 88: surrogates not allowed"
CODEX = "adiado: Codex não escreveu os textos: RuntimeError: codex encerrou com código 1; verifique cota/login/modelo"


@pytest.fixture
def mundo(tmp_path, monkeypatch):
    x3 = tmp_path / "x3"
    (x3 / "canais").mkdir(parents=True)
    (x3 / "canais/lives1.yaml").write_text("ativo: true\n")
    cli = x3 / "yt-pub-x3"
    cli.write_text("#!/usr/bin/env python3\nimport json,sys,pathlib\np=pathlib.Path(__file__).with_name('chamadas.jsonl')\n"
                   "open(p,'a').write(json.dumps(sys.argv[1:])+'\\n')\nf=pathlib.Path(__file__).with_name('resposta.txt')\n"
                   "print(f.read_text() if f.exists() else 'na fila: item 777 do lives1')\n")
    cli.chmod(0o755)
    monkeypatch.setattr(rf, "OUT", tmp_path / "output")
    monkeypatch.setattr(rf, "X3", cli)
    monkeypatch.setattr(rf, "EV", tmp_path / "ev")

    def video(pid, erro, horas=5, canal="lives1", **ped):
        d = tmp_path / "output" / pid
        (d / "entrega").mkdir(parents=True)
        (d / "entrega" / f"{pid}-916.mp4").write_bytes(pid.encode())
        (d / "pedido.json").write_text(json.dumps({"id": pid, "titulo": "Você ainda só digita? Dê voz a ele (kit grátis)",
                                                   "contexto_yt": "contexto", **ped}))
        log = d / f"publicar-{canal}-9x16.log"
        log.write_text("Traceback\n" + erro + "\n")
        t = time.time() - horas * 3600
        os.utime(log, (t, t))
        return d
    video.x3 = x3
    return video


def chamadas(m):
    f = m.x3 / "chamadas.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []


def test_volta_para_a_fila_com_os_argumentos_do_entrega_sh(mundo):
    d = mundo("painel-short", ACENTO)
    assert [i for _, i in rf.rodada()] == ["777"]
    c = chamadas(mundo)[0]
    assert c[c.index("--titulo") + 1] == "Você ainda só digita? Dê voz a ele (kit grátis) #shorts"
    assert c[c.index("--quando") + 1] == "fila" and c[c.index("--origem") + 1] == "explicavideo/painel-short-9x16"
    assert (d / "x3-item-lives1-9x16.txt").read_text().strip() == "777"
    assert ACENTO in (d / "publicar-lives1-9x16.log.falhou").read_text()   # o erro original fica guardado
    assert "recolocado" in (d / "BOT-FIM.md").read_text()
    assert rf.orfaos(minimo=0) == [] and rf.rodada() == []                      # não entra duas vezes


@pytest.mark.parametrize("pid, erro, extra", [
    ("clima-da-semana", CODEX, {}),                       # tem data: passou o dia, não volta
    ("ev-x", CODEX, {"ref": "radar-viral"}),
    ("ev-y", "recusado: formato não aceito", {}),         # recusa de verdade: alguém precisa ver
])
def test_o_que_nao_volta_sozinho_so_aparece_na_lista(mundo, pid, erro, extra):
    mundo(pid, erro, **extra)
    assert rf.rodada() == [] and chamadas(mundo) == []
    assert [o["id"] for o in rf.orfaos()] == [pid]


def test_entrega_em_curso_e_erro_velho_ficam_quietos(mundo):
    mundo("agora-mesmo", CODEX, horas=0.1)
    mundo("mes-passado", CODEX, horas=24 * 20)
    assert rf.orfaos() == []


def test_codex_sem_credito_para_na_segunda_e_nao_perde_o_motivo(mundo):
    for i in range(4):
        mundo(f"ev-{i}", CODEX, horas=5 + i)
    (mundo.x3 / "resposta.txt").write_text(CODEX)
    assert rf.rodada() == []
    assert len(chamadas(mundo)) == 2
    assert len(rf.orfaos()) == 4                     # os que acabaram de falhar continuam no aviso da mesma manhã


def test_descricao_pronta_dispensa_o_codex(mundo):
    mundo("com-texto", CODEX)
    assert rf.recoloca(rf.orfaos()[0], "Descrição escrita à mão", "ia,inema") == "777"
    c = chamadas(mundo)[0]
    assert c[c.index("--descricao") + 1] == "Descrição escrita à mão" and c[c.index("--tags") + 1] == "ia,inema"
