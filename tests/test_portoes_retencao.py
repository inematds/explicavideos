"""2.27.11 (Nei 13/11/2026, "aplica"): os portões da Retenção barram. Sem claude -p (crítica em cache) e sem vídeo real."""
import hashlib, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

os.environ["CRITICO_OBSERVAR"] = "0"   # estes testes conferem a BARRA; o modo observar tem teste próprio

V2 = Path(__file__).resolve().parents[1] / 'engine/v2'
sys.path.insert(0, str(V2))
import critico_chamada as CC  # noqa: E402


def pasta_com_critica(d, nota, sim=True):
    p = Path(d)
    (p / 'roteiro-pt.json').write_text(json.dumps([{'speech': 'Você perde uma semana por mês.', 'labels': ['VOCÊ PERDE UMA SEMANA']}]))
    pedido = CC.montar(p, json.loads((p / 'roteiro-pt.json').read_text()))
    c = {k: sim for k in CC.PERGUNTAS}
    c.update(nota=nota, resumo='teste', hash=hashlib.sha1(pedido.encode()).hexdigest())
    (p / 'chamada-critica.json').write_text(json.dumps(c))
    return p


def roda(p, **env):
    e = {k: v for k, v in os.environ.items() if k != 'CRITICO_SEGUE'}
    e.update(env)
    return subprocess.run([sys.executable, str(V2 / 'critico_chamada.py'), str(p)], capture_output=True, text=True, env=e, timeout=60)


class CriticoBarra(unittest.TestCase):
    def test_nota_baixa_barra(self):
        with tempfile.TemporaryDirectory() as d:
            r = roda(pasta_com_critica(d, 5))
            self.assertEqual(r.returncode, 1)
            self.assertIn('chamada fraca: reescreva com outro gatilho (ver PADRAO-VIRAL Retenção)', r.stdout)

    def test_pergunta_nao_barra(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(roda(pasta_com_critica(d, 8, sim=False)).returncode, 1)

    def test_escape_consciente(self):
        with tempfile.TemporaryDirectory() as d:
            r = roda(pasta_com_critica(d, 5), CRITICO_SEGUE='1')
            self.assertEqual(r.returncode, 0)
            self.assertIn('CRITICO_SEGUE=1', r.stdout)

    def test_nota_boa_passa(self):
        with tempfile.TemporaryDirectory() as d:
            r = roda(pasta_com_critica(d, 8))
            self.assertEqual(r.returncode, 0)
            self.assertIn('chamada forte', r.stdout)


def na_rodada(p, n):
    """Põe o hash atual da pasta na posição n de chamada-rodadas.json (rodadas anteriores = outros hashes)."""
    h = json.loads((p / 'chamada-critica.json').read_text())['hash']
    (p / 'chamada-rodadas.json').write_text(json.dumps([f'antes{i}' for i in range(n - 1)] + [h]))
    return p


class CriticoBarraPorRodada(unittest.TestCase):
    """2.40.15 (Nei 30/11/2026): 1ª rodada 7 + tudo sim, 2ª 6, 3ª em diante 5."""
    def test_seis_barra_na_primeira(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(roda(na_rodada(pasta_com_critica(d, 6), 1)).returncode, 1)

    def test_seis_passa_na_segunda_mesmo_com_nao(self):
        with tempfile.TemporaryDirectory() as d:
            r = roda(na_rodada(pasta_com_critica(d, 6, sim=False), 2))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn('abaixo da barra cheia', r.stdout)

    def test_cinco_barra_na_segunda_passa_na_terceira(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(roda(na_rodada(pasta_com_critica(d, 5), 2)).returncode, 1)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(roda(na_rodada(pasta_com_critica(d, 5), 3)).returncode, 0)

    def test_quatro_reprova_na_terceira(self):
        with tempfile.TemporaryDirectory() as d:
            r = roda(na_rodada(pasta_com_critica(d, 4), 3))
            self.assertEqual(r.returncode, 1)
            self.assertIn('precisa ≥ 5', r.stdout)

    def test_mesma_entrada_mesma_rodada(self):
        with tempfile.TemporaryDirectory() as d:
            p = na_rodada(pasta_com_critica(d, 6), 2)
            self.assertEqual(roda(p).returncode, 0)
            self.assertEqual(roda(p).returncode, 0)   # a fase avatar relê: continua na 2ª
            self.assertEqual(len(json.loads((p / 'chamada-rodadas.json').read_text())), 2)

    def test_lives10_tem_publico(self):
        self.assertIn('evento extremo', CC.persona_de({'canais': ['lives10']}))


class CriticoD23(unittest.TestCase):
    def test_abertura_ate_o_fim_da_frase(self):
        w = ('um ' * 44 + 'fim. depois vem mais').split()
        self.assertTrue(CC.abertura(w).endswith('fim.'))
        self.assertEqual(len(CC.abertura(('x ' * 100).split()).split()), 75)

    def test_maioria_e_mediana(self):
        base = {k: True for k in CC.PERGUNTAS}
        v = [dict(base, nota=7), dict(base, nota=8, importa=False), dict(base, nota=6, manchete=False)]
        c = CC.juntar(v)
        self.assertTrue(c['importa']) ; self.assertTrue(c['manchete']); self.assertEqual(c['nota'], 7)
        self.assertFalse(CC.juntar([dict(base, nota=8, escada=False)] * 2 + [dict(base, nota=8)])['escada'])

    def test_publico_por_canal(self):
        self.assertEqual(CC.persona_de({'canais': ['lives1', 'lives7']}), CC.PUBLICO_CANAL['lives7'])
        self.assertEqual(CC.persona_de({'canais': ['lives7'], 'publico': 'x'}), 'x')
        self.assertEqual(CC.persona_de({'canais': ['lives1']}), CC.PERSONA)

    def test_persona_do_pedido(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / 'pedido.json').write_text(json.dumps({'publico': 'um estudante universitário'}))
            self.assertIn('Você é um estudante universitário.', CC.montar(p, [{'speech': 'Oi.', 'labels': []}]))
            (p / 'pedido.json').unlink()
            self.assertIn(CC.PERSONA, CC.montar(p, [{'speech': 'Oi.', 'labels': []}]))


class QaAreaLisa(unittest.TestCase):
    """vídeo sintético: fundo preto com um retângulo de ruído (~1/4 da tela) que anda: não é 'vazio' (> 90%) nem
    'parado', mas ~75% do quadro é liso o tempo todo"""

    def video(self, d, w, h):
        f = Path(d) / f'liso-{w}x{h}.mp4'
        bw, bh = w // 2, h // 2
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=black:s={w}x{h}:d=8:r=10',
                        '-f', 'lavfi', '-i', f"nullsrc=s={bw}x{bh}:d=8:r=10,geq=lum='random(1)*255':cb=128:cr=128",
                        '-filter_complex', f"[0][1]overlay=x='mod(t*{w // 8},{w - bw})':y={h // 4}:shortest=1",
                        '-pix_fmt', 'yuv420p', str(f)], check=True)
        return f

    def test_liso_reprova_16x9_e_avisa_9x16(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(V2 / 'qa_tecnico.py'), str(self.video(d, 640, 360)), f'--saida={d}', '--tremida-max=999'],
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn('área lisa em', r.stdout)
            rel = json.loads(Path(d, 'qa-viral-liso-640x360.json').read_text())
            self.assertGreater(rel['liso_pct'], 0.5)
            r = subprocess.run([sys.executable, str(V2 / 'qa_tecnico.py'), str(self.video(d, 360, 640)), f'--saida={d}', '--tremida-max=999'],
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn('no 9:16 só avisa', r.stdout)


if __name__ == '__main__':
    unittest.main()
