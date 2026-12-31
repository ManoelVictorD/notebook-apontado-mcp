# Matriz de testes: Notebook Apontado MCP

Quem chama nao escolhe onde o notebook executa: antes da versao 2.2.6, connect_to_jupyter do jupyter-mcp-server aceitava URL e token do chamador sem autorizacao e reapontava a execucao para servidor do atacante. Este servidor MCP defensivo fixa o destino na configuracao do dono, recusa reapontamento, mascara token e registra a decisao sem segredo, sem conectar em servidor algum.

Fonte e data: CVE-2026-160650, 28/12/2026; base 2026.12.31 valida ate 30/06/2027.

| Camada | Ferramenta real | Comando | Nascimento |
|---|---|---|---|
| Unidade e carga | pytest | `pytest -q tests/test_decisoes.py` | teto global e por cliente, reapontamento, vida máxima, registro auditado, concorrência |
| Ferramentas | pytest | `pytest -q tests/test_tools.py` | métrica, simulação, caso, auditoria sem identificador em claro |
| E2E MCP real | cliente MCP por stdio | `pytest -q tests/test_e2e_mcp.py` | lista as seis ferramentas, simulação prova o limite, caso confere |
| Adversarial de IA | fixtures de injeção | `python scripts/ia_adversarial_check.py` | injeção não muda teto nem vaza decisão |
| Coverage com threshold | pytest-cov e coverage | `pytest -q --cov=notebook_apontado_mcp` | medido no nascimento, `fail_under` ratchet em `pyproject.toml` |
| Mutação com break | mutação dirigida do governador | `python scripts/mutation_check.py` | 5 mutantes, todos precisam morrer, workflow agendado |
| Fuzz | atheris | `python fuzz/fuzz_validate.py` | entrada arbitrária nunca passa do teto, workflow agendado |
| Lint, formato e tipos | ruff, mypy, bandit | comandos no CI | bloqueante |
| Segredo | Gitleaks | workflow no CI | histórico completo |
| Dependência | pip-audit, Trivy, Dependabot com cooldown de 7 dias | workflows no CI | bloqueante |
| SAST | CodeQL security-extended e Semgrep | workflows no CI | SARIF no code scanning |
| SBOM | Syft SPDX | workflow no CI | artefato de 30 dias |
| Axe | axe-core com jsdom | `node scripts/axe-check.mjs` | zero critical e serious |
| Regressão visual | Playwright, 3 viewports | `python scripts/visual_regression.py` | baselines versionadas, tolerância 2% entre ambientes |
| Console silencioso | Playwright ouvindo console e pageerror | `python scripts/check_console.py` | zero mensagens nos 3 viewports |
| Performance | orçamento de bytes da demonstração | `node scripts/perf-budget.mjs` | medido e teto em `scripts/perf-budget.json` |
| Carga | k6 contra o servidor local | `k6 run tests/carga.k6.js` | initialize 200 dentro do teto ou 429 acima, nunca 5xx; carga concorrente também no pytest |
| Frescor de dados | validade da base e workflow agendado | `python scripts/check_frescor.py` | base 2026.12.22 válida até 21/01/2027 |
| Canário A49 | trava por decisão de arquivo | workflow `canary-trava` | URL no README e no THREAT-MODEL, nunca acessada |
