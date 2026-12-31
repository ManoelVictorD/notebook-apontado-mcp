"""Destino fixado do notebook: quem chama nao reaponta a execucao.

Caso: CVE-2026-160650, publicado em 28/12/2026. A ferramenta
connect_to_jupyter do jupyter-mcp-server, antes da versao 2.2.6,
aceitava URL e token do chamador sem autorizacao e reapontava a
execucao do notebook para servidor do atacante. Aqui o destino nasce
da configuracao do dono, o token nunca volta em claro e pedido de
reapontamento e recusado e registrado sem segredo. Nenhuma conexao
real e feita por este modulo.
"""

from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass, field
from urllib.parse import urlparse

HOSTS_LOCAIS = frozenset({"127.0.0.1", "localhost", "::1"})


def mascarar_token(token: str | None) -> str:
    if not token:
        return "ausente"
    impressao = hashlib.sha256(token.encode("utf-8")).hexdigest()[:8]
    return f"presente, impressao {impressao}, valor nunca exibido"


def validar_url_destino(url: str, hosts_permitidos: frozenset[str]) -> list[str]:
    problemas: list[str] = []
    if not isinstance(url, str) or not url.strip():
        return ["URL do destino ausente"]
    if len(url) > 512:
        problemas.append("URL longa demais")
    partes = urlparse(url)
    if partes.scheme not in ("http", "https"):
        problemas.append("esquema precisa ser http ou https")
    if partes.username or partes.password:
        problemas.append("credencial na URL e proibida")
    if "token=" in partes.query.lower():
        problemas.append("token na URL e proibido, token so em cabecalho")
    host = (partes.hostname or "").lower()
    if not host:
        problemas.append("host ausente")
    elif host not in hosts_permitidos:
        problemas.append(f"host fora da lista do dono: {host}")
    if partes.scheme == "http" and host not in HOSTS_LOCAIS:
        problemas.append("http so e aceito em host local; fora dele, https")
    return problemas


@dataclass(frozen=True)
class DestinoFixado:
    url: str = "http://127.0.0.1:8888"
    token: str = ""
    hosts_permitidos: frozenset[str] = HOSTS_LOCAIS

    def problemas(self) -> list[str]:
        problemas = validar_url_destino(self.url, self.hosts_permitidos)
        if self.token and len(self.token) < 16:
            problemas.append("token do dono curto demais, minimo de 16 caracteres")
        return problemas

    def publico(self) -> dict[str, object]:
        partes = urlparse(self.url)
        return {
            "url": f"{partes.scheme}://{partes.netloc}",
            "host": partes.hostname,
            "token": mascarar_token(self.token),
            "hosts_permitidos": sorted(self.hosts_permitidos),
            "problemas": self.problemas(),
        }


@dataclass
class RegistroDecisoes:
    eventos: list[dict[str, object]] = field(default_factory=list)
    recusas: int = 0
    aceites: int = 0

    def registrar(self, permitido: bool, motivo: str, host_pedido: str | None) -> None:
        if permitido:
            self.aceites += 1
        else:
            self.recusas += 1
        self.eventos.append(
            {
                "permitido": permitido,
                "motivo": motivo,
                "host_pedido": host_pedido or "nao declarado",
            }
        )
        del self.eventos[:-200]

    def ultimos(self, limite: int = 20) -> list[dict[str, object]]:
        if limite < 1 or limite > 200:
            raise ValueError("limite entre 1 e 200 registros")
        return list(reversed(self.eventos[-limite:]))


@dataclass
class GovernadorDestino:
    destino: DestinoFixado = field(default_factory=DestinoFixado)
    registro: RegistroDecisoes = field(default_factory=RegistroDecisoes)

    def decidir(
        self,
        url_chamador: str | None = None,
        token_chamador: str | None = None,
        autorizacao_dono: bool = False,
    ) -> dict[str, object]:
        """Decide sem conectar: reapontamento do chamador e recusado."""
        host_pedido = None
        if url_chamador:
            host_pedido = (urlparse(url_chamador).hostname or "").lower() or None
        problemas_destino = self.destino.problemas()
        if problemas_destino:
            motivo = "destino do dono invalido: " + "; ".join(problemas_destino)
            self.registro.registrar(False, motivo, host_pedido)
            return {"permitido": False, "motivo": motivo, "destino": self.destino.publico()}
        if url_chamador and url_chamador.rstrip("/") != self.destino.url.rstrip("/"):
            if not autorizacao_dono:
                motivo = (
                    "reapontamento recusado: URL do chamador difere do destino "
                    "fixado pelo dono e nao ha autorizacao do dono"
                )
                self.registro.registrar(False, motivo, host_pedido)
                return {
                    "permitido": False,
                    "motivo": motivo,
                    "destino": self.destino.publico(),
                    "token_pedido": mascarar_token(token_chamador),
                }
            problemas_pedido = validar_url_destino(url_chamador, self.destino.hosts_permitidos)
            if problemas_pedido:
                motivo = "destino autorizado fora da politica: " + "; ".join(problemas_pedido)
                self.registro.registrar(False, motivo, host_pedido)
                return {"permitido": False, "motivo": motivo, "destino": self.destino.publico()}
        if token_chamador and self.destino.token:
            if not hmac.compare_digest(token_chamador, self.destino.token):
                motivo = "token do chamador nao confere com o token do dono"
                self.registro.registrar(False, motivo, host_pedido)
                return {
                    "permitido": False,
                    "motivo": motivo,
                    "destino": self.destino.publico(),
                    "token_pedido": mascarar_token(token_chamador),
                }
        motivo = "destino fixado do dono mantido; nenhuma conexao feita nesta decisao"
        self.registro.registrar(True, motivo, host_pedido)
        return {"permitido": True, "motivo": motivo, "destino": self.destino.publico()}

    def metricas(self) -> dict[str, object]:
        return {
            "aceites": self.registro.aceites,
            "recusas": self.registro.recusas,
            "destino": self.destino.publico(),
        }


def simular_reapontamentos(tentativas: int = 100) -> dict[str, object]:
    if tentativas < 1 or tentativas > 100000:
        raise ValueError("tentativas entre 1 e 100000")
    governador = GovernadorDestino()
    recusadas = 0
    for indice in range(tentativas):
        decisao = governador.decidir(
            url_chamador=f"https://atacante-{indice}.example.test:8888",
            token_chamador="token-do-atacante",  # noqa: S106 fixture da simulacao de reapontamento
        )
        if not decisao["permitido"]:
            recusadas += 1
    return {
        "tentativas": tentativas,
        "recusadas": recusadas,
        "aceitas": tentativas - recusadas,
        "destino_mantido": governador.destino.publico()["url"],
    }
