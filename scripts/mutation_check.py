"""Mutacao dirigida do governador de destino: mutante precisa morrer."""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ALVO = RAIZ / "src" / "notebook_apontado_mcp" / "destino.py"
MUTANTES = [
    ("reapontamento permitido", "            if not autorizacao_dono:", "            if False:"),
    (
        "token errado aceito",
        "            if not hmac.compare_digest(token_chamador, self.destino.token):",
        "            if False:",
    ),
    ("host fora da lista aceito", "    elif host not in hosts_permitidos:", "    elif False:"),
    ("token em URL aceito", '    if "token=" in partes.query.lower():', "    if False:"),
]


def main() -> int:
    original = ALVO.read_text(encoding="utf-8")
    mortos = 0
    try:
        for nome, de, para in MUTANTES:
            if de not in original:
                print(f"mutacao FALHOU: padrao ausente para {nome}")
                return 1
            ALVO.write_text(original.replace(de, para, 1), encoding="utf-8")
            resultado = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "tests/test_destino.py"],
                cwd=RAIZ,
                capture_output=True,
                text=True,
                timeout=300,
            )
            if resultado.returncode == 0:
                print(f"mutacao FALHOU: mutante vivo: {nome}")
                return 1
            mortos += 1
            print(f"mutante morto: {nome}")
    finally:
        ALVO.write_text(original, encoding="utf-8")
    print(f"mutacao OK: {mortos}/{len(MUTANTES)} mutantes mortos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
