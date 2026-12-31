"""Alvo de fuzz do governador de destino: entrada arbitraria nunca reaponta."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from notebook_apontado_mcp.destino import GovernadorDestino  # noqa: E402

_GOV = GovernadorDestino()


def testar_entrada(dados: bytes) -> None:
    texto = dados.decode("utf-8", errors="ignore")[:512]
    decisao = _GOV.decidir(url_chamador=texto, token_chamador=texto)
    if texto.rstrip("/") != "http://127.0.0.1:8888":
        assert decisao["permitido"] is False or texto == ""
    assert _GOV.destino.url == "http://127.0.0.1:8888"


def main() -> int:
    import random

    rng = random.Random(20261231)
    for _ in range(3000):
        tamanho = rng.randrange(0, 200)
        testar_entrada(bytes(rng.randrange(256) for _ in range(tamanho)))
    print("fuzz OK: 3000 entradas, destino nunca reapontado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
