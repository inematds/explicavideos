"""Crítico escolhido no painel (Nei, 10/12/2026): o critico_motor lê INEMA_CRITICO_* do modelos.env."""
import importlib
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine" / "v2"))


def _carregar(tmp_path, monkeypatch, linhas, ambiente=None):
    (tmp_path / ".config/inema").mkdir(parents=True)
    (tmp_path / ".config/inema/modelos.env").write_text("# x\n" + "\n".join(linhas) + "\n")
    monkeypatch.setenv("HOME", str(tmp_path))
    for k in ("CRITICO_MOTOR", "CRITICO_MODELO", "CRITICO_ESFORCO", "CRITICO_CLAUDE_DIR"):
        monkeypatch.delenv(k, raising=False)
    for k, v in (ambiente or {}).items():
        monkeypatch.setenv(k, v)
    import critico_motor
    return importlib.reload(critico_motor)


def test_le_o_modelos_env_e_conta_nei_tira_a_variavel(tmp_path, monkeypatch):
    c = _carregar(tmp_path, monkeypatch, ["INEMA_CRITICO_MOTOR=claude", "INEMA_CRITICO_MODELO=claude-sonnet-5-5",
                                          "INEMA_CRITICO_EFFORT=low", "INEMA_CRITICO_CLAUDE_DIR="],
                  {"CLAUDE_CONFIG_DIR": "/x/.claude-inematds"})
    assert (c.MOTOR, c.MODELO, c.ESFORCO, c.CLAUDE_DIR) == ("claude", "claude-sonnet-5-5", "low", "")
    assert "CLAUDE_CONFIG_DIR" not in c._env(claude=True)


def test_inematds_e_ambiente_vence(tmp_path, monkeypatch):
    c = _carregar(tmp_path, monkeypatch, ["INEMA_CRITICO_MOTOR=claude", "INEMA_CRITICO_CLAUDE_DIR=~/.claude-inematds"])
    assert c._env(claude=True)["CLAUDE_CONFIG_DIR"] == os.path.join(str(tmp_path), ".claude-inematds")
    c = _carregar(tmp_path / "b", monkeypatch, ["INEMA_CRITICO_MOTOR=claude"], {"CRITICO_MOTOR": "codex"})
    assert c.MOTOR == "codex" and c.MODELO == "gpt-6-astra"


def test_sem_linhas_fica_o_padrao_antigo(tmp_path, monkeypatch):
    c = _carregar(tmp_path, monkeypatch, [])
    assert (c.MOTOR, c.MODELO, c.ESFORCO) == ("claude", "claude-opus-5-5", "medium")
    assert c.CLAUDE_DIR.endswith(".claude-inematds")


def test_reserva_declarada(tmp_path, monkeypatch):
    monkeypatch.delenv("CRITICO_RESERVA", raising=False)
    assert _carregar(tmp_path / "a", monkeypatch, []).RESERVA_CLAUDE == ("claude-opus-5-5", "low")
    assert _carregar(tmp_path / "b", monkeypatch, ["INEMA_CRITICO_RESERVA=claude:claude-x:high"]).RESERVA_CLAUDE == ("claude-x", "high")
    assert _carregar(tmp_path / "c", monkeypatch, ["INEMA_CRITICO_RESERVA="]).RESERVA_CLAUDE is None
