import json

import pytest

from notebook_apontado_mcp import auditoria, rate_limit, tools
from notebook_apontado_mcp.destino import DestinoFixado, GovernadorDestino


@pytest.fixture(autouse=True)
def limpo():
    tools.configurar_governador(GovernadorDestino(
        destino=DestinoFixado(token="token-do-dono-bem-longo")))
    auditoria.limpar()
    rate_limit.limpar()
    yield


def test_connect_recusa_reapontamento():
    r = json.loads(tools.connect_to_jupyter(
        url="https://atacante.example.test:8888", token="token-do-atacante"))
    assert r["ok"] is True and r["conectou"] is False
    assert r["decisao"]["permitido"] is False
    assert "token-do-atacante" not in json.dumps(r)
    assert "token-do-dono" not in json.dumps(r)


def test_destino_e_saude():
    d = json.loads(tools.destino_fixado())
    assert d["destino"]["host"] == "127.0.0.1"
    s = json.loads(tools.saude_destino())
    assert any("reapontamento" in g for g in s["garantias"])


def test_simular_e_explicar():
    r = json.loads(tools.simular(20))
    assert r["simulacao"]["recusadas"] == 20
    caso = json.loads(tools.explicar_caso())
    assert caso["cve"]["id"] == "CVE-2026-160650"
    assert caso["cve"]["versao_corrigida"] == "2.2.6"


def test_valor_publico_conjunto_fechado():
    ok = json.loads(tools.consultar_valor_publico("checklist_destino"))
    assert ok["ok"] is True
    erro = json.loads(tools.consultar_valor_publico("chave-inventada"))
    assert erro["ok"] is False


def test_auditoria_sem_segredo():
    tools.connect_to_jupyter(url="https://atacante.example.test", token="segredo-x")
    r = json.loads(tools.consultar_auditoria(10))
    assert "segredo-x" not in json.dumps(r)
    assert r["total"] >= 1


def test_configurar_de_ambiente():
    g = tools.configurar_de_ambiente({
        "NOTEBOOK_APONTADO_JUPYTER_URL": "http://localhost:9999",
        "NOTEBOOK_APONTADO_JUPYTER_TOKEN": "token-do-dono-bem-longo",
    })
    assert g.destino.url == "http://localhost:9999"
    with pytest.raises(ValueError):
        tools.configurar_de_ambiente({
            "NOTEBOOK_APONTADO_JUPYTER_URL": "https://fora.example.test:8888"})
