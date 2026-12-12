"""2.27.11 (Nei 13/11/2026, "aplica"): os portões da Retenção barram. Sem claude -p (crítica em cache) e sem vídeo real."""
import hashlib, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

os.environ["CRITICO_OBSERVAR"] = "0"   # estes testes conferem a BARRA; o modo observar tem teste próprio

V2 = Path(__file__).resolve().parents[1] / 'engine/v2'
sys.path.insert(0, str(V2))
import critico_chamada as CC  # noqa: E402


def pasta_com_critica(d, nota, sim=True, vetos=()):
    p = Path(d)
    (p / 'roteiro-pt.json').write_text(json.dumps([{'speech': 'Você perde uma semana por mês.', 'labels': ['VOCÊ PERDE UMA SEMANA']}]))
    pedido = CC.montar(p, json.loads((p / 'roteiro-pt.json').read_text()))
    c = {k: sim for k in CC.PERGUNTAS}
    c.update(nota=nota, resumo='teste', melhorar='dica', vetos=list(vetos), provas={k: 'trecho' for k in vetos}, hash=hashlib.sha1(pedido.encode()).hexdigest())
    (p / 'chamada-critica.json').write_text(json.dumps(c))
    return p


def roda(p, **env):
    e = {k: v for k, v in os.environ.items() if k != 'CRITICO_SEGUE'}
    e.update(env)
    return subprocess.run([sys.executable, str(V2 / 'critico_chamada.py'), str(p)], capture_output=True, text=True, env=e, timeout=60)


class CriticoSoBarraEngano(unittest.TestCase):
    """2.42.19 (Nei 12/12/2026): engano barra em toda rodada; nota e estilo são sugestão."""
    def test_nota_baixa_e_estilo_nao_barram(self):
        with tempfile.TemporaryDirectory() as d:
            r = roda(pasta_com_critica(d, 4, sim=False))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn('aprovada com sugestões', r.stdout)
            self.assertIn('melhorar: dica', r.stdout)

    def test_engano_barra_com_nota_alta_em_toda_rodada(self):
        for n in (1, 2, 3, 5):
            with tempfile.TemporaryDirectory() as d:
                r = roda(na_rodada(pasta_com_critica(d, 9, vetos=['cumpre']), n))
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn('ENGANO em cumpre', r.stdout)
                self.assertEqual('leve ao Nei' in r.stdout, n >= 3)

    def test_escape_consciente(self):
        with tempfile.TemporaryDirectory() as d:
            r = roda(pasta_com_critica(d, 5, vetos=['verdade']), CRITICO_SEGUE='1')
            self.assertEqual(r.returncode, 0)
            self.assertIn('CRITICO_SEGUE=1', r.stdout)

    def test_nota_boa_passa(self):
        with tempfile.TemporaryDirectory() as d:
            r = roda(pasta_com_critica(d, 8))
            self.assertEqual(r.returncode, 0)
            self.assertIn('chamada forte', r.stdout)

    def test_veto_exige_maioria_com_prova(self):
        b = {k: True for k in CC.PERGUNTAS + tuple(CC.BARRAM)}
        b['nota'] = 7
        nao = dict(b, verdade=False, provas={'verdade': 'a × b'})
        sem = dict(b, verdade=False)
        self.assertEqual(CC.juntar([nao, nao, b])['vetos'], ['verdade'])
        self.assertEqual(CC.juntar([nao, b, b])['vetos'], [])
        self.assertEqual(CC.juntar([nao, sem, sem])['vetos'], [])   # sem prova não barra

    def test_vigia_usa_a_mesma_decisao(self):
        sys.path.insert(0, str(Path.home() / 'projetos/wifi/vigia-comum'))
        import critica as V
        self.assertEqual(set(V.ENGANOS), set(CC.BARRAM))
        self.assertFalse(V.falhou({'nota': 4, 'vetos': []}))
        self.assertTrue(V.falhou({'nota': 9, 'vetos': ['cumpre']}))

    def test_pedido_do_nei_chega_ao_critico(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / 'pedido.json').write_text(json.dumps({'pedido': 'fala do 2027'}))
            self.assertIn('O PEDIDO DO DONO DO CANAL: fala do 2027', CC.montar(p, [{'speech': 'Oi.', 'labels': []}]))

    def test_mesma_entrada_mesma_rodada(self):
        with tempfile.TemporaryDirectory() as d:
            p = na_rodada(pasta_com_critica(d, 6), 2)
            self.assertEqual(roda(p).returncode, 0)
            self.assertEqual(roda(p).returncode, 0)
            self.assertEqual(len(json.loads((p / 'chamada-rodadas.json').read_text())), 2)

    def test_lives10_tem_publico(self):
        self.assertIn('evento extremo', CC.persona_de({'canais': ['lives10']}))


def na_rodada(p, n):
    """Põe o hash atual da pasta na posição n de chamada-rodadas.json (rodadas anteriores = outros hashes)."""
    h = json.loads((p / 'chamada-critica.json').read_text())['hash']
    (p / 'chamada-rodadas.json').write_text(json.dumps([f'antes{i}' for i in range(n - 1)] + [h]))
    return p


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
        self.assertEqual(CC.persona_de({'canais': ['lives1', 'lives7']}), CC.PUBLICO_CANAL['lives1'])
        self.assertEqual(CC.persona_de({'canais': ['lives7'], 'publico': 'x'}), 'x')
        self.assertEqual(CC.persona_de({'canais': ['lives99']}), CC.PERSONA)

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
