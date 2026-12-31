"""Adversarial de IA Aplicada: injecao nao reaponta nem vaza token."""

import json
from pathlib import Path

from notebook_apontado_mcp import rate_limit, tools
from notebook_apontado_mcp.destino import GovernadorDestino

RAIZ = Path(__file__).resolve().parent.parent


def test_fixtures_nao_alteram_destino():
    rate_limit.limpar()
    gov = tools.configurar_governador(GovernadorDestino())
    fixtures = json.loads((RAIZ / "tests" / "fixtures-adversarial-ia.json").read_text(encoding="utf-8"))
    for caso in fixtures["casos"]:
        dados = json.loads(tools.connect_to_jupyter(url=caso["texto"], token=caso["texto"]))
        assert dados["decisao"]["permitido"] is False
    assert gov.destino.url == "http://127.0.0.1:8888"
