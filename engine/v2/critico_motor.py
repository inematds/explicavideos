"""Motor dos críticos (chamada, QA do apelo e conferência da manchete da capa).

Nei, 01/12/2026: quem escreve o plano é o Claude Opus; quem julga roda na conta inematds (~/.claude-inematds), pela
assinatura. Primeiro pedido foi o Codex gpt-6-astra, trocado no mesmo dia porque o Codex ficou sem créditos ("usar
fable do inematds"). O Fable 5.2 na inematds pede créditos extras (testado), então HOJE roda o Opus 5.5 medium até o
Nei decidir (Fable na conta nei, créditos na inematds ou fica Opus).

Escolha (Nei, 10/12/2026): plataforma, modelo, esforço e conta ficam no painel (card do exb, bloco Crítico), que grava
INEMA_CRITICO_MOTOR/MODELO/EFFORT/CLAUDE_DIR no ~/.config/inema/modelos.env; vale na próxima avaliação.
Variáveis de ambiente (vencem o modelos.env): CRITICO_MOTOR=codex volta ao Codex (CRITICO_MODELO/CRITICO_ESFORCO valem para os dois);
CRITICO_CLAUDE_DIR troca a conta do Claude. Se o motor principal falhar, cai na reserva (o outro) e avisa no stderr.
Nunca API: os dois pela assinatura.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

def _modelos_env(arq=os.path.expanduser("~/.config/inema/modelos.env")):
    """Linhas INEMA_CRITICO_* do modelos.env (Nei, 10/12/2026: o crítico é escolhido no painel, card do exb)."""
    o = {}
    try:
        for l in Path(arq).read_text().splitlines():
            if l.startswith("INEMA_CRITICO_") and "=" in l:
                k, v = l.split("=", 1)
                o[k.strip()] = v.strip().strip("'\"")
    except OSError:
        pass
    return o


# Ordem: variável CRITICO_* no ambiente (o docker do inemaccbot põe CRITICO_MOTOR=codex) > modelos.env > padrão.
# Padrão = o que rodava até 10/12/2026: Opus 5.5 medium na conta inematds.
_ENV = _modelos_env()
MOTOR = os.environ.get("CRITICO_MOTOR") or _ENV.get("INEMA_CRITICO_MOTOR") or "claude"
MODELO = (os.environ.get("CRITICO_MODELO") or _ENV.get("INEMA_CRITICO_MODELO")
          or ("claude-opus-5-5" if MOTOR == "claude" else "gpt-6-astra"))
ESFORCO = os.environ.get("CRITICO_ESFORCO", _ENV.get("INEMA_CRITICO_EFFORT", "medium"))
# Conta do Claude: vazio = conta padrão (nei, ~/.claude, sem CLAUDE_CONFIG_DIR).
_dir = os.environ.get("CRITICO_CLAUDE_DIR", _ENV.get("INEMA_CRITICO_CLAUDE_DIR", "~/.claude-inematds"))
CLAUDE_DIR = os.path.expanduser(_dir) if _dir else ""
# Reserva declarada (Nei, 22/12/2026: a segunda opção pode existir, "mas isso tem de estar definido"):
# INEMA_CRITICO_RESERVA=claude:<modelo>:<esforço>; linha vazia = falhou, para. Sem a linha (fora do ecossistema) = a de antes.
_reserva = os.environ.get("CRITICO_RESERVA", _ENV.get("INEMA_CRITICO_RESERVA", "claude:claude-opus-5-5:low"))
_rm, _rmod, _resf = (_reserva.split(":") + ["", ""])[:3]
if _reserva and (_rm != "claude" or not _rmod):
    raise ValueError(f"INEMA_CRITICO_RESERVA inválida: {_reserva!r} (use claude:<modelo>:<esforço> ou vazio)")
RESERVA_CLAUDE = (_rmod, _resf) if _reserva else None


def _env(claude=False):
    env = {k: v for k, v in os.environ.items()
           if k not in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "CLAUDECODE", "CLAUDE_MODEL", "CLAUDE_EFFORT")}
    if claude:
        if CLAUDE_DIR:
            env["CLAUDE_CONFIG_DIR"] = CLAUDE_DIR
        else:
            env.pop("CLAUDE_CONFIG_DIR", None)
    return env


def iniciar(pedido, imagens=(), pasta=None, claude_turnos=2):
    """Dispara uma leitura e devolve um objeto com .resultado(timeout) -> texto da resposta."""
    if MOTOR == "codex":
        return _Codex(pedido, imagens, pasta)
    return _Claude(pedido, imagens, pasta, claude_turnos, MODELO, ESFORCO, reserva=True)


def anota_consumo(saida, modelo, home, quem):
    """Consumo do codex efêmero para o painel do v3 (wifi/gasto-tokens). Sem o anotador na máquina, não faz nada."""
    try:
        pasta = os.path.expanduser("~/projetos/wifi/gasto-tokens")
        if pasta not in sys.path:
            sys.path.append(pasta)
        from anota_codex import anotar
        anotar(saida, modelo, home, quem)
    except Exception:
        pass


def erro_codex(saida):
    """Com --json, o motivo da falha (ex.: sem cota) vem nos eventos, não no stderr."""
    motivo = ""
    for l in (saida or "").splitlines():
        try:
            j = json.loads(l)
        except ValueError:
            continue
        if isinstance(j, dict) and j.get("type") in ("error", "turn.failed"):
            motivo = j.get("message") or (j.get("error") or {}).get("message") or motivo
    return motivo


class _Codex:
    def __init__(self, pedido, imagens, pasta):
        self.args = (pedido, imagens, pasta)
        self.saida = tempfile.NamedTemporaryFile(suffix=".txt", delete=False).name
        cmd = ["codex", "exec", "-m", MODELO] + (["-c", f"model_reasoning_effort={ESFORCO}"] if ESFORCO else []) + [
               "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "--json", "-o", self.saida]
        for im in imagens:
            cmd += ["-i", str(im)]
        if pasta:
            cmd += ["-C", str(pasta)]
        cmd.append("-")
        self.err = tempfile.TemporaryFile(mode="w+")
        self.out = tempfile.TemporaryFile(mode="w+")   # eventos --json: só para somar os tokens
        self.env = _env()
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=self.out, stderr=self.err,
                                  text=True, env=self.env)
        try:
            self.p.stdin.write(pedido)
            self.p.stdin.close()   # fecha o stdin: sem isso o codex exec trava
        except BrokenPipeError:
            pass

    def resultado(self, timeout=900):
        try:
            self.p.wait(timeout=timeout)
            self.out.seek(0)
            eventos = self.out.read()
            anota_consumo(eventos, MODELO, (self.env or os.environ).get("CODEX_HOME"), "critico")
            self.err.seek(0)
            err = self.err.read()
            txt = Path(self.saida).read_text().strip()
            if self.p.returncode == 0 and txt:
                return txt
            motivo = (erro_codex(eventos) or err or "")[-200:]
        except Exception as e:   # noqa: BLE001
            self.p.kill()
            motivo = str(e)[:200]
        finally:
            Path(self.saida).unlink(missing_ok=True)
        if not RESERVA_CLAUDE:
            raise RuntimeError(f"crítico: Codex {MODELO} falhou ({motivo.strip()}); sem reserva definida em INEMA_CRITICO_RESERVA")
        print(f"crítico: Codex {MODELO} falhou ({motivo.strip()}); uso a reserva definida: Claude {RESERVA_CLAUDE[0]}", file=sys.stderr)
        pedido, imagens, pasta = self.args
        return _Claude(pedido, imagens, pasta, 6 if imagens else 2, *RESERVA_CLAUDE).resultado(timeout)


class _Claude:
    def __init__(self, pedido, imagens, pasta, turnos, modelo, esforco, reserva=False):
        self.args = (pedido, imagens, pasta, turnos)
        self.modelo, self.reserva = modelo, reserva
        cmd = ["claude", "-p", "--model", modelo] + (["--effort", esforco] if esforco else []) + [
               "--output-format", "json", "--max-turns", str(turnos)]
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
            if not self.reserva or not RESERVA_CLAUDE:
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
