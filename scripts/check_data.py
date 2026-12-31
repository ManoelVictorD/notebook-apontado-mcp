"""Contrato da base do caso: CVE, fonte, validade e copias iguais."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COPIAS = [RAIZ / "data" / "caso.json",
          RAIZ / "src" / "notebook_apontado_mcp" / "data" / "caso.json",
          RAIZ / "docs" / "data" / "caso.json"]


def main() -> int:
    textos = [c.read_text(encoding="utf-8") for c in COPIAS]
    if len(set(textos)) != 1:
        print("check_data FALHOU: copias da base divergem")
        return 1
    caso = json.loads(textos[0])
    if caso.get("cve", {}).get("id") != "CVE-2026-160650":
        print("check_data FALHOU: CVE inesperado")
        return 1
    if caso.get("cve", {}).get("versao_corrigida") != "2.2.6":
        print("check_data FALHOU: versao corrigida inesperada")
        return 1
    if caso.get("cve", {}).get("severidade") is not None:
        print("check_data FALHOU: severidade nao publicada precisa ser null")
        return 1
    print("check_data OK: base do caso integra e copias iguais")
    return 0


if __name__ == "__main__":
    sys.exit(main())
