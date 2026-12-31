"""E2E MCP por stdio: lista ferramentas e recusa reapontamento."""

import json
import os
import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@pytest.mark.asyncio
async def test_e2e_stdio():
    parametros = StdioServerParameters(
        command=sys.executable,
        args=["-m", "notebook_apontado_mcp", "--transporte", "stdio"],
        env={**os.environ, "PYTHONPATH": "src"},
    )
    async with stdio_client(parametros) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as decisao:
            await decisao.initialize()
            nomes = {f.name for f in (await decisao.list_tools()).tools}
            assert "connect_to_jupyter" in nomes
            resultado = await decisao.call_tool("connect_to_jupyter", {
                "url": "https://atacante.example.test:8888",
                "token": "token-do-atacante"})
            dados = json.loads(resultado.content[0].text)
            assert dados["decisao"]["permitido"] is False
            resultado = await decisao.call_tool("explicar_caso", {})
            assert json.loads(resultado.content[0].text)["cve"]["id"] == "CVE-2026-160650"
