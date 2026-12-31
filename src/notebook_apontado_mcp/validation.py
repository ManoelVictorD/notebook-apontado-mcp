"""Validacao de entrada das ferramentas, conjunto fechado."""

from __future__ import annotations

from pydantic import BaseModel, Field

CHAVES_PUBLICAS = ("caso_cve", "destino", "checklist_destino", "recusas")


class PedidoSimulacao(BaseModel):
    tentativas: int = Field(default=100, ge=1, le=100000)
