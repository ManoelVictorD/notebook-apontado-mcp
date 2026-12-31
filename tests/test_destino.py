import pytest

from notebook_apontado_mcp.destino import (
    DestinoFixado, GovernadorDestino, mascarar_token, simular_reapontamentos,
    validar_url_destino,
)

HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


def test_reapontamento_sem_autorizacao_recusado():
    g = GovernadorDestino()
    d = g.decidir(url_chamador="https://atacante.example.test:8888",
                  token_chamador="token-do-atacante")
    assert d["permitido"] is False
    assert "reapontamento recusado" in d["motivo"]
    assert d["destino"]["url"] == "http://127.0.0.1:8888"
    assert "token-do-atacante" not in str(d)


def test_sem_pedido_mantem_destino():
    d = GovernadorDestino().decidir()
    assert d["permitido"] is True


def test_pedido_igual_ao_destino():
    d = GovernadorDestino().decidir(url_chamador="http://127.0.0.1:8888/")
    assert d["permitido"] is True


def test_autorizado_fora_da_lista_recusado():
    d = GovernadorDestino().decidir(
        url_chamador="https://fora.example.test:8888", autorizacao_dono=True)
    assert d["permitido"] is False
    assert "fora da politica" in d["motivo"]


def test_autorizado_na_lista_permitido():
    d = GovernadorDestino().decidir(
        url_chamador="http://localhost:9999", autorizacao_dono=True)
    assert d["permitido"] is True


def test_token_errado_recusado_sem_vazar():
    destino = DestinoFixado(token="token-do-dono-bem-longo")
    d = GovernadorDestino(destino=destino).decidir(token_chamador="token-errado-longo")
    assert d["permitido"] is False
    assert "token-errado-longo" not in str(d)
    assert "token-do-dono-bem-longo" not in str(d)


def test_token_certo_permitido():
    destino = DestinoFixado(token="token-do-dono-bem-longo")
    d = GovernadorDestino(destino=destino).decidir(token_chamador="token-do-dono-bem-longo")
    assert d["permitido"] is True


def test_destino_invalido_recusa_tudo():
    destino = DestinoFixado(url="https://fora.example.test:8888")
    d = GovernadorDestino(destino=destino).decidir()
    assert d["permitido"] is False
    assert "destino do dono invalido" in d["motivo"]


def test_validar_url():
    assert validar_url_destino("http://127.0.0.1:8888", HOSTS) == []
    assert validar_url_destino("", HOSTS)
    assert validar_url_destino("ftp://127.0.0.1", HOSTS)
    assert validar_url_destino("http://user:pass@127.0.0.1:8888", HOSTS)
    assert validar_url_destino("http://127.0.0.1:8888/?token=abc", HOSTS)
    assert validar_url_destino("http://localhost:8888", HOSTS) == []
    assert validar_url_destino("https://127.0.0.1:8888", HOSTS) == []


def test_mascarar_token():
    assert mascarar_token(None) == "ausente"
    assert mascarar_token("") == "ausente"
    mascara = mascarar_token("segredo-longo")
    assert "segredo" not in mascara and "impressao" in mascara


def test_simulacao_recusa_tudo():
    r = simular_reapontamentos(50)
    assert r["recusadas"] == 50 and r["aceitas"] == 0
    with pytest.raises(ValueError):
        simular_reapontamentos(0)
    with pytest.raises(ValueError):
        simular_reapontamentos(100001)


def test_registro_sem_segredo_e_limite():
    g = GovernadorDestino()
    g.decidir(url_chamador="https://atacante.example.test", token_chamador="segredo")
    eventos = g.registro.ultimos(10)
    assert "segredo" not in str(eventos)
    assert eventos[0]["host_pedido"] == "atacante.example.test"
    with pytest.raises(ValueError):
        g.registro.ultimos(0)
    assert g.metricas()["recusas"] == 1
