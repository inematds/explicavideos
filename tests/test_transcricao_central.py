"""Quem transcreve é INEMA_TRANSCRICAO_*; a Groq nunca entra por omissão e a reserva só vale se definida (Nei, 22/12/2026)."""
import importlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))


def _mod(tmp_path, monkeypatch, env="X=1", cfg=None, amb=None):
    for k in ("EXPLICA_TRANSCRITOR", "INEMA_TRANSCRICAO_MOTOR", "INEMA_TRANSCRICAO_MODELO", "INEMA_TRANSCRICAO_RESERVA"):
        monkeypatch.delenv(k, raising=False)
    (tmp_path / "m.env").write_text(env + "\n")
    (tmp_path / "c.json").write_text(json.dumps({"output": str(tmp_path), "source_repo": ".", "languages": {}, "min_words": 1, **(cfg or {})}))
    monkeypatch.setenv("INEMA_MODELOS_ENV", str(tmp_path / "m.env"))
    monkeypatch.setenv("EXPLICAVIDEOS_CONFIG", str(tmp_path / "c.json"))
    for k, v in (amb or {}).items():
        monkeypatch.setenv(k, v)
    import settings
    importlib.reload(settings)
    import transcribe_block
    t = importlib.reload(transcribe_block)
    (tmp_path / "verification").mkdir(exist_ok=True)
    monkeypatch.setattr(t.subprocess, "run", lambda *a, **k: None)
    return t


def test_config_antiga_sem_transcriber_fica_local(tmp_path, monkeypatch):
    assert _mod(tmp_path, monkeypatch).plano() == [("whisper-local", "large-v3")]


def test_a_variavel_central_vence_a_config(tmp_path, monkeypatch):
    t = _mod(tmp_path, monkeypatch, "INEMA_TRANSCRICAO_MOTOR=groq\nINEMA_TRANSCRICAO_MODELO=m1\nINEMA_TRANSCRICAO_RESERVA=whisper-local:large-v3",
             {"transcriber": "whisper-local"})
    assert t.plano() == [("groq", "m1"), ("whisper-local", "large-v3")]


def test_groq_sem_modelo_nao_herda_o_whisper_model(tmp_path, monkeypatch):
    t = _mod(tmp_path, monkeypatch, "INEMA_TRANSCRICAO_MOTOR=groq", {"whisper_model": "large-v3"})
    assert t.plano() == [("groq", "whisper-large-v3")]


def test_caixa_docker_continua_no_residente(tmp_path, monkeypatch):
    t = _mod(tmp_path, monkeypatch, "INEMA_TRANSCRICAO_MOTOR=groq", amb={"EXPLICA_TRANSCRITOR": "residente"})
    assert [m for m, _ in t.plano()] == ["residente"]


def _falha(*a):
    raise RuntimeError("sem memória")


def test_falhou_sem_reserva_para(tmp_path, monkeypatch, capsys):
    t = _mod(tmp_path, monkeypatch, "INEMA_TRANSCRICAO_RESERVA=")
    monkeypatch.setattr(t, "local", _falha)
    monkeypatch.setattr(t, "groq", lambda *a: pytest.fail("a Groq não foi definida"))
    with pytest.raises(RuntimeError):
        t.transcribe("b01", "pt")
    assert "sem reserva definida" in capsys.readouterr().err


def test_falhou_com_reserva_definida(tmp_path, monkeypatch):
    t = _mod(tmp_path, monkeypatch, "INEMA_TRANSCRICAO_RESERVA=groq:m2")
    monkeypatch.setattr(t, "local", _falha)
    monkeypatch.setattr(t, "groq", lambda a, l, m: {"text": m, "words": [{"word": "oi", "start": 0, "end": 1}]})
    assert t.transcribe("b01", "pt")["text"] == "m2"
    assert json.loads((tmp_path / "verification/transcript-b01.json").read_text())["text"] == "m2"


def test_gemini_como_reserva(tmp_path, monkeypatch):
    t = _mod(tmp_path, monkeypatch, "INEMA_TRANSCRICAO_RESERVA=gemini")
    assert t.plano()[1] == ("gemini", "gemini-transcribe-1")
    anot = [{"type": "word_info", "text": "oi", "start_offset": "0s", "end_offset": "0.450s"},
            {"type": "word_info", "text": "Nei", "start_offset": "0.5s", "end_offset": "1s"}]
    pedido = {}

    class R:
        status_code = 200
        json = staticmethod(lambda: {"status": "completed", "steps": [{"content": [{"annotations": anot}]}]})

    monkeypatch.setattr(t, "local", _falha)
    monkeypatch.setattr(t, "chave", lambda n: "x")
    monkeypatch.setattr(t.requests, "post", lambda url, **k: pedido.update(k["json"]) or R)
    (tmp_path / "assets").mkdir(exist_ok=True)
    (tmp_path / "assets/nei-b01.mp3").write_bytes(b"mp3")
    d = t.transcribe("b01", "pt")
    assert d["words"][0] == {"word": "oi", "start": 0.0, "end": 0.45} and d["transcriber"] == "gemini gemini-transcribe-1"
    assert pedido["generation_config"]["transcription_config"]["language_codes"] == ["pt-BR"]
