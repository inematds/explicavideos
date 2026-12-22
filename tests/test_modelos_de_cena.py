"""Preparo sem os modelos de cena derrubava a montagem horas depois (scene-01.html ausente). Usa o preparo e o gerador de verdade."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class ModelosDeCena(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.t = Path(tmp.name)
        cenas = [{'title': f'Cena {i}', 'chapter': 'TESTE', 'speech': 'Uma fala curta para o teste.', 'labels': ['a', 'b'],
                  'source': 'x', 'svg': None, 'kind': 'steps', 'takeaway': 'a'} for i in (1, 2, 3)]
        (self.t / 'cenas.json').write_text(json.dumps(cenas))
        (self.t / 'config.json').write_text(json.dumps({'id': 'teste', 'output': str(self.t / 'saida'), 'source_repo': str(self.t),
                                                        'languages': ['pt'], 'scene_files': {'pt': str(self.t / 'cenas.json')},
                                                        'max_chars': 4400}))
        self.pasta = self.t / 'saida/templates/pt'

    def roda(self, *cmd):
        r = subprocess.run([sys.executable, *cmd], cwd=RAIZ / 'engine', capture_output=True, text=True, timeout=60,
                           env={**os.environ, 'EXPLICAVIDEOS_CONFIG': str(self.t / 'config.json')})
        self.assertEqual(r.returncode, 0, r.stderr[-800:])

    def test_prepare_sozinho_ja_deixa_os_modelos(self):
        self.roda('prepare.py')
        self.assertEqual(sorted(f.name for f in self.pasta.iterdir()), ['scene-01.html', 'scene-02.html', 'scene-03.html'])
        self.assertIn('data-composition-id="scene-01"', (self.pasta / 'scene-01.html').read_text())

    def test_completa_o_que_falta_sem_mexer_na_cena_ajustada(self):
        self.roda('prepare.py')
        (self.pasta / 'scene-02.html').write_text('ajustada à mão')
        (self.pasta / 'scene-03.html').unlink()
        quadro = self.t / 'saida/STORYBOARD-PT.md'
        quadro.write_text('ajustado à mão')
        self.roda('-c', 'from build_scene_templates import gerar; gerar(so_faltantes=True)')
        self.assertEqual((self.pasta / 'scene-02.html').read_text(), 'ajustada à mão')
        self.assertTrue((self.pasta / 'scene-03.html').exists())
        self.assertEqual(quadro.read_text(), 'ajustado à mão')


if __name__ == '__main__':
    unittest.main()
