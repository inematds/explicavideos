"""Modo observar dos críticos: um interruptor só para o crítico da chamada, o QA do apelo e a trava dos vigias.

Nei, 01/12/2026: "não temos críticos bloqueando por uns dias … deixar só registrar e aí depois eu avaliar".
Até OBSERVAR_ATE os críticos julgam e registram, mas não barram: o vídeo segue até publicar e o relatório da manhã
(bot/relatorio_criticos.py) mostra o link e as notas para o Nei avaliar. Passou a data, voltam a barrar sozinhos e o
relatório avisa em vermelho no v3. O QA técnico, o checar_chamada e o checar_material (código) continuam barrando.

Estender: mude OBSERVAR_ATE aqui (com commit) ou CRITICO_OBSERVAR_ATE=AAAA-MM-DD no ambiente. Desligar já:
CRITICO_OBSERVAR=0.
"""
import os
import time

OBSERVAR_ATE = os.environ.get("CRITICO_OBSERVAR_ATE", "2026-12-07")


def observando(hoje=None):
    return (hoje or time.strftime("%Y-%m-%d")) <= OBSERVAR_ATE and os.environ.get("CRITICO_OBSERVAR") != "0"


OBSERVAR = observando()
SIGA = (f"registrado, NÃO barra (modo observar até {OBSERVAR_ATE}, ordem do Nei): NÃO reescreva por causa desta nota; "
        "siga para o próximo passo até o fim")
