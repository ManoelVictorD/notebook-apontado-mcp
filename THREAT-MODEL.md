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
