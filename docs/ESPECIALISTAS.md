# Especialistas: Notebook Apontado MCP

Quem chama nao escolhe onde o notebook executa: antes da versao 2.2.6, connect_to_jupyter do jupyter-mcp-server aceitava URL e token do chamador sem autorizacao e reapontava a execucao para servidor do atacante. Este servidor MCP defensivo fixa o destino na configuracao do dono, recusa reapontamento, mascara token e registra a decisao sem segredo, sem conectar em servidor algum.

Fonte e data: CVE-2026-160650, 28/12/2026; base 2026.12.31 valida ate 30/06/2027.

| Especialista | Disciplina | Veredito | Evidência ou motivo |
|---|---|---|---|
| ESP-01 | Produto/requisitos | PASSA | dor da decisão MCP sem teto nem prazo acumulando até derrubar o servidor, produto em `docs/PRODUTO.md`, caso versionado com validade |
| ESP-02 | Arquitetura de software | PASSA | governador, transporte HTTP, ferramentas e servidor separados, decisão em `docs/ARQUITETURA.md` e ADR 0001 |
| ESP-03 | UX/UI/design system | PASSA | identidade portaria noturna em papel e oliva com tokens em `docs/styles.css`, hierarquia e contraste AA, `docs/DESIGN.md` |
| ESP-04 | Front-end | PASSA | demonstração sem innerHTML, CSP restritiva, estados completos, console zero, interface sem monolito |
| ESP-05 | Back-end/API | PASSA | contrato em `docs/API.md`, Streamable HTTP governado, decisão com teto e prazo e tetos |
| ESP-06 | Dados/BI | PASSA | base do caso versionada com fonte e validade, dicionário em `docs/DICIONARIO-DE-DADOS.md` e workflow de frescor; decisão em memória com métrica, estado é auditoria e arquivo opcional do dono |
| ESP-07 | Mobile/PWA | PASSA | demonstração web responsiva nos três viewports, toque de 44px e safe-area; aplicativo nativo e PWA instalável N/A em `docs/MOBILE.md` |
| ESP-08 | Desktop | N/A | sem app desktop: superfície inexistente, servidor local do operador com demonstração estática no Pages |
| ESP-09 | IoT/embarcados | N/A | sem firmware nem hardware: superfície inexistente |
| ESP-10 | Cloud/DevOps/SRE | PASSA | workflows por SHA com actions.lock e concurrency, SLO em `docs/SLO.md`, rollback em `docs/ROLLBACK.md` e drill de rollback exercitado com RTO medido em `docs/DRILL-ROLLBACK.md`, script `scripts/drill_rollback.py` rodando no CI (passada ESP-08 a ESP-14 de 22/12/2026, 13:30) |
| ESP-11 | Segurança ofensiva | PASSA | carga concorrente de initialize, corrida no teto exercitada, testes adversariais de IA e canário A49 |
| ESP-12 | Segurança defensiva/AppSec | PASSA | teto e prazo no governador, token Bearer, Origin e Host conferidos, ZAP na demonstração |
| ESP-13 | Privacidade/LGPD/governança de IA Aplicada | PASSA | sem telemetria, auditoria sem identificador de decisão em claro, `PRIVACY.md` |
| ESP-14 | QA/testes | PASSA | unidade, propriedade, E2E, coverage com ratchet, mutação, fuzz e matriz em `docs/MATRIZ-TESTES.md` |
| ESP-15 | Performance | PASSA | orçamento de bytes medido, carga k6 provando 200 dentro do teto e 429 acima, `lighthouserc.json` |
| ESP-16 | Acessibilidade | PASSA | axe, skip link com âncora, foco visível, aria-live, alvo de toque, movimento reduzido e teclado em `scripts/teclado-check.py` |
| ESP-17 | Código limpo/higiene | PASSA | lint, formato, tipos e Bandit no CI, módulos pequenos por responsabilidade, português do Brasil conferido no render |
| ESP-18 | Documentação/DX | PASSA | README com screenshot, modelo de ameaças, matriz, API, arquitetura e design no repositório |
| ESP-19 | Release/supply chain | PASSA | pins por versão e SHA, lock de workflows, SBOM, Dependabot com cooldown e release fechada em `.github/workflows/release.yml` |
| ESP-20 | Observabilidade/incidente | PASSA | auditoria de cada decisão, `INCIDENT-RESPONSE.md` exercitado, canário A49 e SLO |
| ESP-21 | Dados/ML/IA Aplicada | PASSA | superfície de agente e MCP com testes adversariais de IA, saída de modelo tratada como não confiável e segunda verificação sobre evidência bruta |
- ESP-08 Desktop: N/A, sem aplicativo desktop empacotado: superfície inexistente.
- ESP-09 IoT/embarcado: N/A, sem firmware nem hardware: superfície inexistente.
- ESP-10 Cloud/DevOps/SRE: sem servidor próprio nem nuvem paga; IaC,
- ESP-11 Segurança ofensiva: superfície mapeada e ameaças em
- ESP-12 AppSec: OWASP SAMM como referência de maturidade; SCA com
- ESP-14 QA: pirâmide declarada em `docs/MATRIZ-TESTES.md` (muita
- ESP-11 (superfície deste repositório): abuso aqui é initialize em massa e decisão retida: classe de teste central da suíte de carga; concorrência, teto por cliente, reapontamento, vida máxima e registro exercitados contra governador e HTTP real; vazamento contido por erro genérico e auditoria sem identificador.
- ESP-13 Privacidade/LGPD/governança de IA Aplicada: sem telemetria, auditoria sem identificador de decisão em claro, retenção do registro sob controle do dono com permissão 0600, base legal como ausência de tratamento de dado pessoal em `PRIVACY.md`; governança de IA Aplicada: quem chama é agente não confiável e o servidor é decisão do dono, sem decisão automatizada sobre pessoa; Shadow AI inventariado como superfície: servidor MCP novo do operador entra pelo mesmo governador de decisão, nunca por fora dela.
- ESP-15 Performance: aplicado. Orçamento medido no CI e
- ESP-16 Acessibilidade: aplicado e verificado. Skip link com âncora
- ESP-17 Código limpo: aplicado. `.editorconfig` e `.gitattributes`
- ESP-18 Documentação e DX: aplicado. README com o que é, por que,
- ESP-19 Release e supply chain: aplicado. Tag SemVer com release e
- ESP-20 Observabilidade: aplicado. Fronteira de erro acessível na
- ESP-21 Dados, ML e IA Aplicada: aplicado: cartão de modelo em `docs/MODEL-CARD.md` e cartão do conjunto de dados em `docs/DATASET-CARD.md`; avaliação dourada e adversarial no CI, precisão medida pela suíte, viés e deriva declarados, saída tratada como não confiável, alternativa sem automação e humano decidindo. Avaliação humana amostral com rubrica e avaliador independente declarada nos cartões.
- ESP-15 Performance: PASSA. `scripts/perf-budget.mjs` no CI, carga k6 provando 200 dentro do teto e 429 acima, `lighthouserc.json`.
- ESP-16 Acessibilidade: PASSA. axe no job gate visual, console zero, axe, regressao 3 viewports e performance, teclado em `scripts/teclado-check.py`.
- ESP-17 Codigo limpo e higiene: PASSA. job build + testes + lint verde, ruff, formato, tipos e Bandit.
- ESP-18 Documentacao e DX: PASSA. README com exemplo executavel em
- ESP-19 Release e supply chain: PASSA. `.github/workflows/release.yml` com SBOM SPDX e attestations write, job SBOM (Syft) verde e drill de rollback com RTO medido no CI.
- ESP-20 Observabilidade e incidente: PASSA. `.github/workflows/uptime.yml`, `docs/SLO.md`, `docs/RUNBOOK.md`, `INCIDENT-RESPONSE.md` e security.txt publicado.
- ESP-21 Dados, ML e IA Aplicada: PASSA: superficie de agente e MCP com job adversarial de IA (injecao e exfiltracao) verde, `docs/MODEL-CARD.md` e `docs/DATASET-CARD.md`, saida de modelo tratada como nao confiavel.
- ESP-01 Produto: PASSA. JTBD, North Star e guarda já existiam; árvore de oportunidade e solução (OST) e classificação de Kano como hipótese sem amostra aplicados nesta passada em `docs/PRODUTO.md`. Nenhuma telemetria de uso é coletada.
- ESP-02 Arquitetura: PASSA. `docs/ARQUITETURA.md`, `docs/architecture.md` e ADR 0001 conferidos.
- ESP-03 UX/UI: PASSA. `docs/DESIGN.md` com referências adotadas, rejeitadas e anti-referências e identidade própria conferidos.
- ESP-04 Front-end: PASSA. schema.org, Open Graph e sitemap já existiam; canonical e og:url aplicados nesta passada em `docs/index.html`.
- ESP-05 Back-end/API: PASSA. Contrato das ferramentas MCP e do transporte Streamable HTTP em `docs/API.md` conferido.
- ESP-06 Dados/BI: PASSA. `docs/DICIONARIO-DE-DADOS.md` e base do caso com fonte e validade conferidos.
- ESP-07 Mobile/PWA: N/A justificado para PWA instalável em `docs/MOBILE.md`, página de demonstração sem uso em tela inicial, sem estado local e sem entrada compartilhada; responsividade conferida.
| Codigo | Catalogo para decisao | Veredito e evidencia |
|---|---|---|
| ESP-08 Desktop | Electron endurecido e particao de decisao por contexto (inserido em 2026-12-22, documentacao do Electron, session e clearStorageData) | N/A justificado: sem aplicativo desktop empacotado, superficie inexistente |
| ESP-09 IoT/embarcados | Validacao de todo dado de entrada do dispositivo por tamanho, estrutura e conteudo (inserido em 2026-12-22, ETSI EN 303 645, provisao 5.13) | N/A justificado: sem firmware, sensor ou hardware proprio, superficie inexistente |
| ESP-10 Cloud/DevOps/SRE | SLO com orcamento de erro, rollback exercitado e postmortem sem culpa (inserido em 2026-12-22, Google SRE Book, capitulo 15) | PASSA: `docs/SLO.md`, `docs/ROLLBACK.md` e `docs/RUNBOOK.md` conferidos, com postmortem sem culpa registrado onde faltava nesta passada |
| ESP-11 Seguranca ofensiva | Engano de cache web e confusao de caminho pelo caminho real (inserido em 2026-12-22, OWASP Cheat Sheet Series, Web Cache Security) | PASSA aplicado nesta passada: teste em `tests/test_http.py` prova que `/mcp.css` e `/metricas.css` com credencial respondem 404 com Cache-Control no-store e que o initialize autenticado responde no-store, sem decisao em cache compartilhado |
| ESP-12 Seguranca defensiva/AppSec | DAST ZAP com fail_action e instalacao Python com verificacao de hash onde houver requirements (inserido em 2026-12-22, documentacao oficial do pip, Secure installs) | PASSA: PASSA aplicado nesta passada: `requirements.txt` e `requirements-dev.txt` regenerados com todas as transitivas fixadas e hashes sha256 do PyPI, instalacao no CI com --require-hashes; ZAP com fail_action true conferido |
| ESP-13 Privacidade/LGPD/governanca de IA Aplicada | Plano de comunicacao de incidente com dado pessoal (inserido em 2026-12-22, LGPD artigo 48 e Resolucao CD/ANPD 15/2024) | PASSA aplicado nesta passada em `INCIDENT-RESPONSE.md`: avaliacao de risco, comunicacao em ate tres dias uteis quando o criterio legal se aplicar e registro de todo incidente por no minimo cinco anos; `PRIVACY.md` conferido |
| ESP-14 QA todas as camadas | Teste de confirmacao e de regressao apos correcao de defeito (inserido em 2026-12-22, ISTQB CTFL v4.0, secao 2.2.3) | PASSA aplicado nesta passada em `docs/MATRIZ-TESTES.md`, com conferencia de zero GAP aberto real na matriz |
- ESP-15 Performance: PASSA: orçamento de performance executável no
- ESP-16 Acessibilidade: CORRIGIDO nesta passada (fila A167, WCAG 3.3.3): o campo de teto da demonstração ajustava valor fora da faixa em silêncio; agora marca aria-invalid e sugere junto do campo o inteiro de 1 a 24 com exemplo, em `docs/app.js` e `docs/index.html`. Axe e teclado seguem no CI.
- ESP-17 Código limpo e higiene: PASSA: lint e tipos reais no CI
- ESP-18 Documentação e DX: PASSA: README com uso executável,
- ESP-19 Release e supply chain: PASSA: `.github/workflows/release.yml`
- ESP-20 Observabilidade e incidente: CORRIGIDO nesta passada: `docs/RUNBOOK.md` era o texto genérico idêntico ao de outros repositórios e ainda descrevia a superfície errada; reescrito específico do servidor MCP Streamable HTTP, com sinais de ocupação, expiração, registro e recusa de porta, incidentes próprios, taxa de queima, rollback com drill e postmortem sem culpa. Uptime, SLO e security.txt conferidos.
- ESP-21 Dados, ML e IA Aplicada: PASSA: job adversarial de IA, `docs/DATASET-CARD.md` e `docs/MODEL-CARD.md` conferidos; sem modelo treinado. Divisão treino e teste da fila A167 é N/A por superfície inexistente.
