"""Motor dos críticos (chamada, QA do apelo e conferência da manchete da capa).

Nei, 01/12/2026: quem escreve o plano é o Claude Opus; quem julga roda na conta inematds (~/.claude-inematds), pela
assinatura. Primeiro pedido foi o Codex gpt-6-astra, trocado no mesmo dia porque o Codex ficou sem créditos ("usar
fable do inematds"). O Fable 5.2 na inematds pede créditos extras (testado), então HOJE roda o Opus 5.5 medium até o
Nei decidir (Fable na conta nei, créditos na inematds ou fica Opus).

Variáveis: CRITICO_MOTOR=codex volta ao Codex (CRITICO_MODELO/CRITICO_ESFORCO valem para os dois);
CRITICO_CLAUDE_DIR troca a conta do Claude. Se o motor principal falhar, cai na reserva (o outro) e avisa no stderr.
Nunca API: os dois pela assinatura.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MOTOR = os.environ.get("CRITICO_MOTOR", "claude")
# Fable 5.2 na conta inematds pede créditos extras (01/12/2026, testado); até o Nei decidir: Opus 5.5 medium nela.
MODELO = os.environ.get("CRITICO_MODELO", "claude-opus-5-5" if MOTOR == "claude" else "gpt-6-astra")
ESFORCO = os.environ.get("CRITICO_ESFORCO", "medium")
CLAUDE_DIR = os.path.expanduser(os.environ.get("CRITICO_CLAUDE_DIR", "~/.claude-inematds"))
RESERVA_CLAUDE = ("claude-opus-5-5", "low")


def _env(claude=False):
    env = {k: v for k, v in os.environ.items()
           if k not in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CLAUDECODE", "CLAUDE_MODEL", "CLAUDE_EFFORT")}
    if claude:
        env["CLAUDE_CONFIG_DIR"] = CLAUDE_DIR
    return env


def iniciar(pedido, imagens=(), pasta=None, claude_turnos=2):
    """Dispara uma leitura e devolve um objeto com .resultado(timeout) -> texto da resposta."""
    if MOTOR == "codex":
        return _Codex(pedido, imagens, pasta)
    return _Claude(pedido, imagens, pasta, claude_turnos, MODELO, ESFORCO, reserva=True)


class _Codex:
    def __init__(self, pedido, imagens, pasta):
        self.args = (pedido, imagens, pasta)
        self.saida = tempfile.NamedTemporaryFile(suffix=".txt", delete=False).name
        cmd = ["codex", "exec", "-m", MODELO, "-c", f"model_reasoning_effort={ESFORCO}", "-s", "read-only",
               "--skip-git-repo-check", "--ephemeral", "-o", self.saida]
        for im in imagens:
            cmd += ["-i", str(im)]
        if pasta:
            cmd += ["-C", str(pasta)]
        cmd.append("-")
        self.err = tempfile.TemporaryFile(mode="w+")
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=self.err,
                                  text=True, env=_env())
        try:
            self.p.stdin.write(pedido)
            self.p.stdin.close()   # fecha o stdin: sem isso o codex exec trava
        except BrokenPipeError:
            pass

    def resultado(self, timeout=900):
        try:
            self.p.wait(timeout=timeout)
            self.err.seek(0)
            err = self.err.read()
            txt = Path(self.saida).read_text().strip()
            if self.p.returncode == 0 and txt:
                return txt
            motivo = (err or "")[-200:]
        except Exception as e:   # noqa: BLE001
            self.p.kill()
            motivo = str(e)[:200]
        finally:
            Path(self.saida).unlink(missing_ok=True)
        print(f"crítico: Codex {MODELO} falhou ({motivo.strip()}); uso o Claude de reserva", file=sys.stderr)
        pedido, imagens, pasta = self.args
        return _Claude(pedido, imagens, pasta, 6 if imagens else 2, *RESERVA_CLAUDE).resultado(timeout)


class _Claude:
    def __init__(self, pedido, imagens, pasta, turnos, modelo, esforco, reserva=False):
        self.args = (pedido, imagens, pasta, turnos)
        self.modelo, self.reserva = modelo, reserva
        cmd = ["claude", "-p", "--model", modelo, "--effort", esforco, "--output-format", "json",
               "--max-turns", str(turnos)]
        if imagens:
            cmd += ["--allowedTools", "Read"]
        if pasta:
            cmd += ["--add-dir", str(pasta)]
        self.p = subprocess.Popen(cmd + ["--", pedido], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                  stdin=subprocess.DEVNULL, env=_env(claude=True))

    def resultado(self, timeout=900):
        try:
            out, err = self.p.communicate(timeout=timeout)
            res = json.loads(out)
            if res.get("is_error") or not str(res.get("result", "")).strip():
                raise RuntimeError(str(res.get("result") or err)[:200])
            return str(res["result"]).strip()
        except Exception as e:   # noqa: BLE001
            self.p.kill()
            if not self.reserva:
                raise
            print(f"crítico: Claude {self.modelo} falhou ({str(e)[:160]}); uso o {RESERVA_CLAUDE[0]} de reserva",
                  file=sys.stderr)
            pedido, imagens, pasta, turnos = self.args
            return _Claude(pedido, imagens, pasta, turnos, *RESERVA_CLAUDE).resultado(timeout)


def json_da_resposta(txt):
    """O 1º objeto JSON completo da resposta (ignora texto antes/depois)."""
    i = txt.index("{")
    obj, _ = json.JSONDecoder().raw_decode(txt[i:])
    return obj
