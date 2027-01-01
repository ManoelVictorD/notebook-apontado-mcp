# Modelo de ameaças: notebook-apontado-mcp

Caso de referência: CVE-2026-160650, jupyter-mcp-server, registrado em
28/12/2026, base 2026.12.31 válida até 30/06/2027 em `data/caso.json`.
Antes da versão 2.2.6, connect_to_jupyter aceitava URL e token do
chamador sem autorização e reapontava a execução do notebook.

Ativo principal: onde o código do notebook executa e com qual token.
Ativos secundários: token do dono, integridade da decisão registrada e
disponibilidade do servidor MCP. Fronteira de confiança: tudo que chega
como argumento de ferramenta é entrada não confiável, inclusive vindo
de agente com IA Aplicada. O dono configura destino, token, hosts,
origens e token HTTP por ambiente.

| Ameaça | Defesa | Evidência |
|---|---|---|
| Chamador reaponta execução para servidor do atacante | destino fixado pelo dono, reapontamento sem autorização recusado | teste de destino e simulação em massa |
| Token do atacante substitui o do dono | comparação em tempo constante, token mascarado, sem eco | teste de token errado sem vazamento |
| Host autorizado fora da política da casa | lista fechada de hosts do dono | teste autorizado fora da lista |
| Token ou credencial embutido na URL vaza em log | proibição declarada na validação da URL | testes de validação |
| http fora de host local expõe token em trânsito | http só em host local, https fora dele | testes de validação |
| Origem web chama o servidor local | Origin em lista fechada e Host conferido | HTTP real com origem recusada |
| Corpo gigante ou tipo errado trava o processo | teto de 65536 bytes e Content-Type conferido | HTTP real |
| Decisão registrada vaza segredo | registro só com motivo e host pedido, token mascarado | teste de auditoria sem segredo |

Fora de escopo declarado: execução real de notebook, OAuth completo e
atualização do jupyter-mcp-server, que segue sendo a correção de base.

<!-- registro de integridade: https://canarytokens.com/articles/images/3l73460mdlb05drukadtz6a1k/contact.php -->

## Catálogo de ameaças A57 a A64 e matriz de testes A65 (correção 2026-12-31)

Matriz viva deste produto (servidor MCP defensivo em que o destino do Jupyter nasce da configuração do dono), revisada na correção da
auditoria de 2026-12-31. Ameaça central: chamador reapontando o notebook para servidor dele e token vazado no registro. Dados em jogo:
destino configurado pelo dono e pedido de conexão do chamador.

| Item | Leitura neste repo | Prevenção e detecção com evidência |
|---|---|---|
| A57 catálogo autoritativo | OWASP Top 10 e API Security lidos contra src/notebook_apontado_mcp/destino.py | entrada validada no núcleo, teste em tests/test_destino.py, SAST e varredura de segredos no CI |
| A58 ASVS por risco | nível proporcional ao dado tratado, sem login nem pagamento | validação, CSP e cabeçalhos conferidos no gate; achado mapeado para CWE no registro |
| A59 LLM, agente e MCP | conteúdo externo é entrada não confiável neste produto | nenhuma instrução vinda de dado colado é executada; recusa registrada sem segredo |
| A60 KEV e inventário | dependências inventariadas em lockfile e SBOM | Dependabot, auditoria de dependências e SBOM no CI; match exige correção na mesma passada |
| A61 SLSA e proveniência | release com atestação quando houver corte público | workflow de release com SBOM; sem corte, fica registrado como não aplicável por ausência de release |
| A62 superfícies | superfície real declarada no desenho do produto | trilha própria só onde a superfície existe; ausência nomeada, nunca por improbabilidade |
| A63 humano | golpe social é parte da dor que o produto treina ou expõe | orientação de conferência por canal conhecido dentro da própria interface |
| A64 detecção e resposta | plano em INCIDENT-RESPONSE.md e drill de rollback | exercício datado no repositório, log sem dado pessoal, MTTR registrado quando houver incidente |

Matriz de testes A65: unidade e componente em tests/test_destino.py, integração
ponta a ponta do fluxo principal, contrato de entrada e saída do núcleo,
E2E e UI nos três tamanhos, acessibilidade com axe, regressão visual com
baseline, performance com orçamento medido, SAST, DAST, SCA, segredos,
fuzz e mutação dirigida. Camada sem superfície neste produto entra como
não aplicável nomeada na matriz, com o motivo escrito, e camada com
superfície sem teste reprova na auditoria recorrente.
