"""Cobertura real do transporte HTTP, da auditoria e do saneamento.

Cada teste exercita comportamento observável: recusa de origem, host,
autenticação, tipo de conteúdo, corpo fora do teto, JSON inválido,
métodos e ferramentas desconhecidas, gravação de auditoria com
permissão fechada e texto com caractere invisível recusado.
"""

import http.client
import json
import os
import stat
import threading

import pytest

from notebook_apontado_mcp import auditoria, server, tools
from notebook_apontado_mcp.destino import GovernadorDestino
from notebook_apontado_mcp.http_server import ServidorHTTP, criar_servidor
from notebook_apontado_mcp.sanitize import validar_texto


@pytest.fixture()
def porta():
    tools.configurar_governador(GovernadorDestino())
    srv = criar_servidor("127.0.0.1", 0, tools.governador(), token="segredo-de-teste")
    fio = threading.Thread(target=srv.serve_forever, daemon=True)
    fio.start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def pedir(porta, metodo, caminho, corpo=None, cabecalhos=None, bruto=None):
    conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=5)
    dados = bruto if bruto is not None else (json.dumps(corpo) if corpo is not None else None)
    headers = {"Content-Type": "application/json", "Authorization": "Bearer segredo-de-teste"}
    headers.update(cabecalhos or {})
    conexao.request(metodo, caminho, body=dados, headers=headers)
    resposta = conexao.getresponse()
    conteudo = resposta.read()
    conexao.close()
    return resposta.status, json.loads(conteudo) if conteudo else None


def rpc(porta, metodo, params=None):
    return pedir(porta, "POST", "/mcp", {"jsonrpc": "2.0", "id": 7, "method": metodo, "params": params or {}})


def test_fora_de_loopback_sem_token_recusa():
    with pytest.raises(ValueError, match="fora de loopback"):
        ServidorHTTP(("192.0.2.10", 0), GovernadorDestino(), token="")


def test_sem_autenticacao_401(porta):
    status, corpo = pedir(porta, "GET", "/metricas", cabecalhos={"Authorization": "Bearer errado"})
    assert status == 401 and corpo["erro"] == "autenticacao necessaria"


def test_origem_fora_da_lista_403(porta):
    status, _ = pedir(porta, "GET", "/metricas", cabecalhos={"Origin": "https://atacante.example.test"})
    assert status == 403


def test_host_forjado_403(porta):
    status, _ = pedir(porta, "GET", "/metricas", cabecalhos={"Host": "atacante.example.test"})
    assert status == 403


def test_rotas_get_e_delete(porta):
    assert pedir(porta, "GET", "/mcp")[0] == 405
    assert pedir(porta, "GET", "/nada")[0] == 404
    assert pedir(porta, "DELETE", "/mcp")[0] == 204
    assert pedir(porta, "DELETE", "/nada")[0] == 404
    assert pedir(porta, "POST", "/nada", {})[0] == 404


def test_post_tipo_e_corpo(porta):
    status, _ = pedir(porta, "POST", "/mcp", bruto="{}", cabecalhos={"Content-Type": "text/plain"})
    assert status == 415
    status, _ = pedir(porta, "POST", "/mcp", bruto="")
    assert status == 413
    status, _ = pedir(porta, "POST", "/mcp", bruto="nao-json")
    assert status == 400
    status, _ = pedir(porta, "POST", "/mcp", {"jsonrpc": "1.0", "method": "ping"})
    assert status == 400


def test_metodos_rpc(porta):
    assert rpc(porta, "ping")[1]["result"] == {}
    assert rpc(porta, "notifications/initialized")[0] == 202
    status, corpo = rpc(porta, "metodo/inventado")
    assert status == 400 and corpo["error"]["code"] == -32601


def test_ferramentas_todas(porta):
    casos = [
        ("destino_fixado", {}),
        ("saude_destino", {}),
        ("simular_reapontamentos", {"tentativas": 3}),
        ("consultar_valor_publico", {"chave": "piso"}),
        ("explicar_caso", {}),
        ("consultar_auditoria", {"limite": 2}),
        ("connect_to_jupyter", {"url": "https://atacante.example.test", "token": "x"}),
    ]
    for nome, args in casos:
        status, corpo = rpc(porta, "tools/call", {"name": nome, "arguments": args})
        assert status == 200, nome
        assert corpo["result"]["content"][0]["text"]
    status, _ = rpc(porta, "tools/call", {"name": "inventada", "arguments": {}})
    assert status == 400
    status, _ = rpc(porta, "tools/call", {"name": "consultar_auditoria", "arguments": {"limite": "abc"}})
    assert status == 400


def test_sanitize_recusa_controle_invisivel_e_teto():
    assert validar_texto("texto limpo") == "texto limpo"
    with pytest.raises(ValueError):
        validar_texto("com\x00controle")
    with pytest.raises(ValueError):
        validar_texto("invisível\u200b")
    with pytest.raises(ValueError):
        validar_texto("a" * 501)
    with pytest.raises(ValueError):
        validar_texto(123)  # type: ignore[arg-type]


def test_auditoria_grava_com_permissao_fechada(tmp_path, monkeypatch):
    auditoria.limpar()
    destino = tmp_path / "auditoria.jsonl"
    monkeypatch.setenv("NOTEBOOK_APONTADO_AUDITORIA", str(destino))
    registro = auditoria.registrar(
        permitido=False, ferramenta="connect_to_jupyter", motivo="reapontamento", caminho="https://x", bytes_lidos=10
    )
    assert registro["permitido"] is False
    assert stat.S_IMODE(os.stat(destino).st_mode) == 0o600
    assert json.loads(destino.read_text(encoding="utf-8"))["ferramenta"] == "connect_to_jupyter"
    assert auditoria.ultimos(1)[0]["motivo"] == "reapontamento"
    with pytest.raises(ValueError):
        auditoria.ultimos(0)
    with pytest.raises(ValueError):
        auditoria.ultimos(True)  # type: ignore[arg-type]
    auditoria.limpar()
    assert auditoria.ultimos(5) == []


def test_ferramentas_do_servidor_stdio():
    tools.configurar_governador(GovernadorDestino())
    assert server.destino_fixado()
    assert server.saude_destino()
    assert server.simular_reapontamentos(2)
    assert server.consultar_valor_publico("piso")
    assert server.explicar_caso()
    assert server.consultar_auditoria(1)
    assert server.connect_to_jupyter(url="https://atacante.example.test", token="x")


def test_ferramentas_recusam_entrada_invalida():
    tools.configurar_governador(GovernadorDestino())
    assert "erro" in tools.simular(0)
    assert "erro" in tools.consultar_valor_publico("chave-inventada")
    assert "erro" in tools.consultar_auditoria(0)
    assert tools.consultar_valor_publico("caso_cve")


def test_configurar_de_ambiente_invalido():
    with pytest.raises(ValueError, match="destino do dono"):
        tools.configurar_de_ambiente({"NOTEBOOK_APONTADO_JUPYTER_URL": "ftp://atacante.example.test"})


def test_limite_de_chamadas_responde_erro(monkeypatch):
    from notebook_apontado_mcp import rate_limit

    monkeypatch.setattr(rate_limit, "permitir", lambda ferramenta: False)
    assert "limite de chamadas" in tools.destino_fixado()


def test_ambiente_padrao_configura(monkeypatch):
    monkeypatch.delenv("NOTEBOOK_APONTADO_JUPYTER_URL", raising=False)
    monkeypatch.delenv("NOTEBOOK_APONTADO_TOKEN", raising=False)
    assert tools.ambiente_padrao() is not None
