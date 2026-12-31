# Auditoria especializada: Notebook Apontado MCP

Quem chama nao escolhe onde o notebook executa: antes da versao 2.2.6, connect_to_jupyter do jupyter-mcp-server aceitava URL e token do chamador sem autorizacao e reapontava a execucao para servidor do atacante. Este servidor MCP defensivo fixa o destino na configuracao do dono, recusa reapontamento, mascara token e registra a decisao sem segredo, sem conectar em servidor algum.

Fonte e data: CVE-2026-160650, 28/12/2026; base 2026.12.31 valida ate 30/06/2027.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design e personalidade | PASSA | Identidade portaria noturna em noite, papel, brasa e oliva, topo escuro e etiqueta com medidor, tokens em `docs/styles.css`, `docs/DESIGN.md` |
| AUD-02 Layout visual | PASSA | Screenshots desktop 1440x900, tablet 768x1024 e mobile 390x844 olhados, zero sobreposição, corte ou overflow, baselines versionadas |
| AUD-03 UX e navegação | PASSA | Tarefa principal é lotar a etiqueta: abrir decisão, avançar o relógio e ver teto, expiração e registro |
| AUD-04 Acessibilidade e performance visual | PASSA | Axe zero critical e serious, foco visível, alvo de toque de 44px, aria-live no veredito, orçamento de bytes medido |
| AUD-05 Front-end | PASSA | Sem innerHTML, texto por textContent, estados completos, console zero, interface abaixo de 500 linhas por arquivo |
| AUD-06 Back-end | PASSA | Decisão só no servidor: governador com teto, reapontamento, vida máxima e registro auditado, HTTP com autenticação, origem e host, suíte de carga nomeada |
| AUD-07 Full-stack | PASSA | E2E MCP real por stdio, simulador com as mesmas recusas, base sincronizada entre pacote e demonstração |
| AUD-08 Arsenal e referências | PASSA | Tabela referência, decisão e evidência em `docs/ARSENAL-2026-12-22.md` |
| AUD-09 Cético independente | PASSA | Segunda verificação tentando desprovar cada PASSA: carga novos tentados contra o governador, screenshots olhados, CI do HEAD ao vivo |
