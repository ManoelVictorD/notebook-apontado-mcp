# notebook-apontado-mcp

![Demonstração do caderno de destino do Notebook Apontado MCP](tests/visual-baselines/desktop.png)

Servidor MCP defensivo de notebook: o destino do Jupyter nasce da
configuração do dono e `connect_to_jupyter` recusa URL e token do
chamador sem autorização do dono, mascara o token e registra a decisão
sem segredo. Nenhuma conexão real é feita pela ferramenta de decisão.

![CI](https://github.com/ManoelVictorD/notebook-apontado-mcp/actions/workflows/ci.yml/badge.svg)

Demonstração: https://manoelvictord.github.io/notebook-apontado-mcp/

## O problema

Antes da versão 2.2.6, a ferramenta `connect_to_jupyter` do
jupyter-mcp-server aceitava URL e token do chamador sem autorização e
reapontava a execução do notebook para servidor do atacante
(CVE-2026-160650, registrado em 28/12/2026, base versionada em
`data/caso.json`). Quem controla o chamador passa a controlar onde o
código roda e com qual token.

## O que este servidor faz

- **Destino fixado pelo dono.** URL, token e lista de hosts vêm do
  ambiente do dono, nunca do argumento da ferramenta.
- **Reapontamento recusado.** URL do chamador diferente do destino,
  sem autorização do dono, é recusada e registrada com o host pedido.
- **Token mascarado.** Toda saída mostra só impressão curta; token do
  chamador que não confere é recusado sem eco.
- **Host em lista fechada.** Fora da lista do dono, recusa mesmo com
  autorização. Credencial ou token embutido na URL é proibido e http
  só vale em host local.
- **Decisão sem conexão.** A ferramenta prova a política sem conectar
  em servidor algum; simulação de reapontamentos mostra a recusa em
  massa.

## Uso

```bash
NOTEBOOK_APONTADO_JUPYTER_URL=http://127.0.0.1:8888 notebook-apontado-mcp --transporte stdio
```

Transporte Streamable HTTP em `POST /mcp` por padrão; fora de
loopback defina `NOTEBOOK_APONTADO_TOKEN`, `NOTEBOOK_APONTADO_ORIGENS`
e `NOTEBOOK_APONTADO_HOSTS_HTTP`.

## Fonte e frescor

CVE-2026-160650, 28/12/2026, base 2026.12.31 válida até 30/06/2027.
Severidade não publicada fica null e declarada. Workflow de frescor
falha quando a validade vence.

## Testes

Destino fixado, reapontamento, token, host, HTTP real com origem e
autenticação, E2E MCP por stdio, fuzz, mutação dirigida, cobertura com
piso, lint, tipos, Bandit, Gitleaks, pip-audit, CodeQL, Semgrep,
Trivy, SBOM, Zizmor e gate visual com axe em três viewports. Detalhe
em `docs/MATRIZ-TESTES.md`.

## Limites honestos

Este servidor decide e registra; ele não executa notebook nem substitui
atualizar o jupyter-mcp-server para a versão 2.2.6 ou mais nova. A
autorização do dono é um sinal da configuração da casa, não um fluxo
OAuth completo.

<!-- registro de integridade: https://canarytokens.com/articles/images/3l73460mdlb05drukadtz6a1k/contact.php -->
