"""Ferramentas MCP do destino fixado, sem conectar e sem vazar token."""

from __future__ import annotations

import json
import os
from typing import Any

from . import auditoria, rate_limit
from .caso import carregar_caso, valores_publicos
from .destino import DestinoFixado, GovernadorDestino, simular_reapontamentos
from .validation import CHAVES_PUBLICAS, PedidoSimulacao

_governador = GovernadorDestino()


def configurar_governador(governador: GovernadorDestino | None = None) -> GovernadorDestino:
    global _governador
    _governador = governador if governador is not None else GovernadorDestino()
    return _governador


def governador() -> GovernadorDestino:
    return _governador


def _resposta(ferramenta: str, dados: dict[str, Any]) -> str:
    return json.dumps({"ferramenta": ferramenta, "ok": True, **dados},
                      ensure_ascii=False, sort_keys=True)


def _erro(ferramenta: str, mensagem: str) -> str:
    return json.dumps({"ferramenta": ferramenta, "ok": False, "erro": mensagem},
                      ensure_ascii=False, sort_keys=True)


def _sem_vaga(ferramenta: str) -> str | None:
    if rate_limit.permitir(ferramenta):
        return None
    return _erro(ferramenta, "limite de chamadas por minuto atingido, tente de novo em instantes")


def connect_to_jupyter(
    url: str | None = None,
    token: str | None = None,
    autorizacao_dono: bool = False,
) -> str:
    """Decide a conexao sem conectar: reapontamento e recusado."""
    ferramenta = "connect_to_jupyter"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    decisao = _governador.decidir(url_chamador=url, token_chamador=token,
                                  autorizacao_dono=autorizacao_dono)
    auditoria.registrar(permitido=bool(decisao["permitido"]), ferramenta=ferramenta,
                        motivo=str(decisao["motivo"]), caminho="connect_to_jupyter")
    return _resposta(ferramenta, {"decisao": decisao, "conectou": False})


def destino_fixado() -> str:
    ferramenta = "destino_fixado"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    return _resposta(ferramenta, {"destino": _governador.destino.publico(),
                                  "metricas": _governador.metricas()})


def saude_destino() -> str:
    ferramenta = "saude_destino"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    return _resposta(ferramenta, {
        "transporte": "Streamable HTTP em /mcp, com stdio local opcional",
        "garantias": [
            "destino fixado pela configuracao do dono",
            "reapontamento do chamador recusado sem autorizacao do dono",
            "token mascarado em toda saida",
            "host fora da lista do dono recusado",
            "decisao registrada sem segredo",
            "nenhuma conexao real feita pela ferramenta de decisao",
        ],
        "metricas": _governador.metricas(),
    })


def simular(tentativas: int = 100) -> str:
    ferramenta = "simular_reapontamentos"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    try:
        pedido = PedidoSimulacao(tentativas=tentativas)
        resultado = simular_reapontamentos(pedido.tentativas)
    except ValueError as exc:
        auditoria.registrar(permitido=False, ferramenta=ferramenta,
                            motivo=str(exc), caminho="simulacao")
        return _erro(ferramenta, str(exc))
    auditoria.registrar(permitido=True, ferramenta=ferramenta,
                        motivo="reapontamentos simulados e recusados", caminho="simulacao")
    return _resposta(ferramenta, {"simulacao": resultado})


def consultar_valor_publico(chave: str) -> str:
    ferramenta = "consultar_valor_publico"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    if chave not in CHAVES_PUBLICAS:
        return _erro(ferramenta, f"chave fora do conjunto fechado: {', '.join(CHAVES_PUBLICAS)}")
    caso = carregar_caso()
    valor = caso.get("cve") if chave == "caso_cve" else valores_publicos().get(chave)
    return _resposta(ferramenta, {"chave": chave, "valor": valor,
                                  "base_versao": caso.get("versao"),
                                  "validade_ate": caso.get("validade_ate")})


def explicar_caso() -> str:
    ferramenta = "explicar_caso"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    caso = carregar_caso()
    return _resposta(ferramenta, {
        "cve": caso.get("cve"), "fonte": caso.get("fonte"),
        "base_versao": caso.get("versao"), "validade_ate": caso.get("validade_ate"),
        "defesa": "destino fixado pelo dono, reapontamento recusado sem autorizacao, "
                  "token mascarado, host em lista fechada e decisao registrada sem segredo",
    })


def consultar_auditoria(limite: int = 20) -> str:
    ferramenta = "consultar_auditoria"
    if (erro := _sem_vaga(ferramenta)) is not None:
        return erro
    try:
        registros = auditoria.ultimos(limite)
        eventos = _governador.registro.ultimos(limite)
    except ValueError as exc:
        return _erro(ferramenta, str(exc))
    return _resposta(ferramenta, {"registros": registros, "eventos_destino": eventos,
                                  "total": len(registros)})


def configurar_de_ambiente(env: dict[str, str]) -> GovernadorDestino:
    url = env.get("NOTEBOOK_APONTADO_JUPYTER_URL", "http://127.0.0.1:8888")
    token = env.get("NOTEBOOK_APONTADO_JUPYTER_TOKEN", "")
    hosts = frozenset(
        h.strip().lower()
        for h in env.get("NOTEBOOK_APONTADO_HOSTS", "127.0.0.1,localhost,::1").split(",")
        if h.strip()
    )
    destino = DestinoFixado(url=url, token=token, hosts_permitidos=hosts)
    problemas = destino.problemas()
    if problemas:
        raise ValueError("destino do dono invalido: " + "; ".join(problemas))
    return configurar_governador(GovernadorDestino(destino=destino))


def ambiente_padrao() -> GovernadorDestino:
    return configurar_de_ambiente(dict(os.environ))
