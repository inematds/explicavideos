import os, subprocess, sys, unittest
from pathlib import Path

V2 = Path(__file__).resolve().parents[1] / "engine/v2"


def observando(hoje, **env):
    e = {k: v for k, v in os.environ.items() if not k.startswith("CRITICO_OBSERVAR")}
    e.update(env)
    r = subprocess.run([sys.executable, "-c", f"import criticos_modo as m; print(m.observando('{hoje}'))"],
                       cwd=V2, env=e, capture_output=True, text=True)
    return r.stdout.strip() == "True"


class ModoObservar(unittest.TestCase):
    """Nei 01/12/2026: críticos só registram até a data; depois voltam a barrar sozinhos."""

    def test_ate_a_data_observa(self):
        self.assertTrue(observando("2026-12-01"))
        self.assertTrue(observando("2026-12-07"))

    def test_depois_da_data_barra(self):
        self.assertFalse(observando("2026-12-08"))

    def test_desligar_e_estender(self):
        self.assertFalse(observando("2026-12-01", CRITICO_OBSERVAR="0"))
        self.assertTrue(observando("2026-12-20", CRITICO_OBSERVAR_ATE="2026-12-31"))


if __name__ == "__main__":
    unittest.main()
