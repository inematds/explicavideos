"""D33 (28/11/2026): refazvideo foca na novidade da referência; o 'foco:' do pedido vence o ângulo próprio."""
import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine" / "v2"))
from checar_chamada import checar

ROT = [{"speech": "O novo Docker mudou o que você usa. Você vai ver o teste da fronteira agora."},
       {"speech": "O teste da fronteira mostra o que o agente vê."},
       {"speech": "Você já usa o novo Docker? Está grátis no inema ponto club."}]


def rodar(**ch):
    base = {"dor_ou_desejo": "desejo", "quem": "você", "nucleo": "o novo Docker muda o seu agente",
            "por_que_importa": "mudou em 19/11", "metodo": "teste da fronteira", "formato": "noticia",
            "publico_ja_sabe": "sim", "origem": "refazvideo",
            "noticia": "a Docker virou caixa para agentes em 19/11", "noticia_palavras": ["novo Docker"]}
    base.update(ch)
    with tempfile.TemporaryDirectory() as d:
        Path(d, "roteiro-pt.json").write_text(json.dumps(ROT))
        Path(d, "chamada.json").write_text(json.dumps({k: v for k, v in base.items() if v is not None}))
        Path(d, "yt.txt").write_text("O novo Docker e o teste da fronteira\n")
        return checar(d)


class D33(unittest.TestCase):
    def test_noticia_na_chamada_passa(self):
        e, _ = rodar()
        self.assertEqual(e, [])

    def test_refazvideo_sem_noticia_barra(self):
        e, _ = rodar(noticia=None, noticia_palavras=None)
        self.assertTrue(any("sem 'noticia'" in x for x in e), e)

    def test_noticia_fora_do_nucleo_barra(self):
        # o caso docker-do-agente: manchete sobre senhas, sem a novidade
        e, _ = rodar(nucleo="seu agente lê suas senhas")
        self.assertTrue(any("núcleo/manchete" in x for x in e), e)

    def test_noticia_fora_do_titulo_barra(self):
        e, _ = rodar(titulo_youtube="Seu agente lê suas senhas")
        self.assertTrue(any("titulo_youtube" in x for x in e), e)

    def test_noticia_sem_palavras_barra(self):
        e, _ = rodar(noticia_palavras=[])
        self.assertTrue(any("noticia_palavras" in x for x in e), e)

    def test_foco_do_pedido_fora_barra(self):
        e, _ = rodar(foco="o que mudou no Docker", foco_palavras=["Sandboxes"])
        self.assertTrue(any("o que o Nei pediu" in x for x in e), e)

    def test_fora_do_refazvideo_sem_noticia_passa(self):
        e, _ = rodar(origem=None, noticia=None, noticia_palavras=None)
        self.assertEqual(e, [])


if __name__ == "__main__":
    unittest.main()
