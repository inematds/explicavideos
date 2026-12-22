"""Imagem do bot: o Codex falhou → reserva definida, e só para imagem sem texto (Nei, 22/12/2026)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bot"))
import imagens


@pytest.fixture
def cmd(tmp_path, monkeypatch):
    c = tmp_path / "reserva.sh"
    c.write_text('#!/bin/sh\n[ -n "$INEMA_IMAGEM_RESERVA" ] || exit 4\ncat >/dev/null; echo png > "$2"\n')
    c.chmod(0o755)
    monkeypatch.setattr(imagens, "RESERVA", c)
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    codex = tmp_path / "codex"
    codex.write_text("#!/bin/sh\necho 'sem cota' >&2; exit 1\n")
    codex.chmod(0o755)
    monkeypatch.setattr(imagens, "ENV", {"PATH": f"{tmp_path}:/usr/bin:/bin"})
    return c


def test_sem_reserva_falha(cmd, tmp_path, monkeypatch):
    monkeypatch.setenv("INEMA_IMAGEM_RESERVA", "")
    assert imagens.gera(tmp_path, "cena1", {"cena": "uma ponte"})[1].startswith("FALHOU")


def test_com_reserva_so_sem_texto(cmd, tmp_path, monkeypatch):
    monkeypatch.setenv("INEMA_IMAGEM_RESERVA", "agnes")
    assert imagens.gera(tmp_path, "cena1", {"cena": "uma ponte"}) == ("cena1", "OK pela reserva")
    assert (tmp_path / "cena1.png").exists()
    for nome, item in (("capa", {"cena": "x"}), ("c2", {"cena": 'placa com "PARE"'}), ("c3", {"cena": "x", "manchete": "M"})):
        assert imagens.gera(tmp_path, nome, item)[1].startswith("FALHOU")
