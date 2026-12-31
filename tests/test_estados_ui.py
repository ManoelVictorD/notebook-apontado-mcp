"""Estados da demonstracao: simulador, veredito e base do caso."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HTML = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
JS = (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")


def test_controles_do_simulador():
    for trecho in ["campo-url", "campo-autorizacao", "botao-decidir",
                   "botao-limpar", "veredito", "fichas"]:
        assert trecho in HTML
    assert "Reapontamento recusado" in JS
    assert "127.0.0.1:8888" in JS


def test_estados_vazio_erro_carregando():
    assert "Registro vazio" in HTML
    assert "Carregando a base do caso" in JS
    assert "Não foi possível carregar" in JS
