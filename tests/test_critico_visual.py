"""Crítico visual, régua 2 (Nei 22/12/2026): tom escuro não é defeito e cada quadro mostra dois momentos."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine/v2"))
import critico_visual as cv  # noqa: E402


def tamanho(img):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(img)],
                       capture_output=True, text=True).stdout.strip().split(",")
    return int(r[0]), int(r[1])


@pytest.fixture
def video(tmp_path):
    def faz(w, h, dur=6):
        p = tmp_path / "peca" / "entrega" / "peca.mp4"
        p.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc=size={w}x{h}:rate=10:duration={dur}",
                        "-pix_fmt", "yuv420p", str(p)], check=True)
        (tmp_path / "peca/pedido.json").write_text(json.dumps({"id": "peca", "titulo": "Título", "pedido": "Pedido do dono"}))
        return p
    return faz


@pytest.mark.parametrize("w, h, esperado", [(180, 320, (1080, 960)), (320, 180, (960, 1080))])
def test_cada_quadro_traz_dois_momentos_numa_imagem(video, tmp_path, w, h, esperado):
    arqs, dur, vertical = cv.quadros(video(w, h), tmp_path / "saida")
    assert len(arqs) == cv.QUADROS and vertical == (h > w)      # nem no fim do vídeo falta o segundo momento
    assert {tamanho(a) for a in arqs} == {esperado}


def test_roda_inteiro_com_a_regua_do_dono_e_marca_a_versao(video, tmp_path, monkeypatch, capsys):
    v = video(180, 320)
    falso = tmp_path / "falso.py"
    resp = {**{k: True for k in cv.PONTOS}, "oferta": "o que oferece", "problemas": [], "nota": 8, "resumo": "nada a notar"}
    falso.write_text(f"import sys,pathlib\npathlib.Path({str(tmp_path / 'pedido.txt')!r}).write_text(sys.argv[-1])\nprint({json.dumps(resp)!r})\n")
    monkeypatch.setenv("VISUAL_CMD", f"{sys.executable} {falso}")
    monkeypatch.setattr(cv, "REGISTRO", tmp_path / "registro.jsonl")
    monkeypatch.setattr(sys, "argv", ["x", str(v), f"--saida={tmp_path / 'visual'}"])
    with pytest.raises(SystemExit) as fim:
        cv.main()
    assert fim.value.code == 0
    pedido = (tmp_path / "pedido.txt").read_text()
    assert "NOTARIA" in pedido and "tom mais escuro" in pedido and "à esquerda o primeiro" in pedido
    assert "{" not in pedido.split("Responda SÓ com JSON")[0]    # nenhum campo ficou sem preencher
    dado = json.loads((tmp_path / "visual/visual-peca.json").read_text())
    linha = json.loads((tmp_path / "registro.jsonl").read_text())
    assert dado["regua"] == linha["regua"] == cv.REGUA == 2 and dado["nota"] == 8
