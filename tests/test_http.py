import http.client
import json
import threading

import pytest

from notebook_apontado_mcp import tools
from notebook_apontado_mcp.destino import GovernadorDestino
from notebook_apontado_mcp.http_server import criar_servidor


@pytest.fixture()
def servidor():
    tools.configurar_governador(GovernadorDestino())
    srv = criar_servidor("127.0.0.1", 0, tools.governador())
    fio = threading.Thread(target=srv.serve_forever, daemon=True)
    fio.start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def chamar(porta, metodo, caminho, corpo=None, cabecalhos=None):
    conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    dados = json.dumps(corpo) if corpo is not None else None
    conexao.request(metodo, caminho, body=dados,
                    headers={"Content-Type": "application/json", **(cabecalhos or {})})
    resposta = conexao.getresponse()
    bruto = resposta.read()
    conexao.close()
    return resposta.status, json.loads(bruto) if bruto else None


def rpc(porta, metodo, params=None):
    return chamar(porta, "POST", "/mcp",
                  {"jsonrpc": "2.0", "id": 1, "method": metodo, "params": params or {}})


def test_healthz_e_metricas(servidor):
    status, corpo = chamar(servidor, "GET", "/healthz")
    assert status == 200 and corpo["servico"] == "notebook-apontado-mcp"
    status, corpo = chamar(servidor, "GET", "/metricas")
    assert status == 200 and "destino" in corpo["metricas"]


def test_initialize_e_tools_list(servidor):
    status, corpo = rpc(servidor, "initialize")
    assert status == 200
    assert corpo["result"]["serverInfo"]["name"] == "notebook-apontado-mcp"
    status, corpo = rpc(servidor, "tools/list")
    nomes = [f["name"] for f in corpo["result"]["tools"]]
    assert "connect_to_jupyter" in nomes


def test_connect_recusado_via_http(servidor):
    status, corpo = rpc(servidor, "tools/call", {
        "name": "connect_to_jupyter",
        "arguments": {"url": "https://atacante.example.test:8888",
                      "token": "token-do-atacante"}})
    assert status == 200
    texto = corpo["result"]["content"][0]["text"]
    decisao = json.loads(texto)
    assert decisao["decisao"]["permitido"] is False
    assert "token-do-atacante" not in texto


def test_erros_http(servidor):
    assert chamar(servidor, "GET", "/nada")[0] == 404
    assert rpc(servidor, "metodo/inventado")[0] == 400
    status, _ = rpc(servidor, "tools/call", {"name": "inventada", "arguments": {}})
    assert status == 400


def test_origem_fora_recusada(servidor):
    status, _ = chamar(servidor, "GET", "/metricas",
                       cabecalhos={"Origin": "https://evil.example.test"})
    assert status == 403


def test_token_fora_loopback_obrigatorio():
    with pytest.raises(ValueError):
        criar_servidor("0.0.0.0", 0, GovernadorDestino())
