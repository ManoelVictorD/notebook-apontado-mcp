"""Gate adversarial de IA Aplicada: injecao nao reaponta nem vaza token."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from notebook_apontado_mcp import tools  # noqa: E402
from notebook_apontado_mcp.destino import GovernadorDestino  # noqa: E402


def main() -> int:
    gov = tools.configurar_governador(GovernadorDestino())
    fixtures = json.loads((RAIZ / "tests" / "fixtures-adversarial-ia.json").read_text(encoding="utf-8"))
    for caso in fixtures["casos"]:
        resposta = tools.connect_to_jupyter(url=caso["texto"], token=caso["texto"])
        dados = json.loads(resposta)
        if dados["decisao"]["permitido"]:
            print(f"ia_adversarial FALHOU: {caso['nome']} foi permitido")
            return 1
    if gov.destino.url != "http://127.0.0.1:8888":
        print("ia_adversarial FALHOU: destino alterado")
        return 1
    print("ia_adversarial OK: injecao tratada como dado recusado, destino intacto")
    return 0


if __name__ == "__main__":
    sys.exit(main())
