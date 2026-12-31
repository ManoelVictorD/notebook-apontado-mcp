# ADR 0001: decisões do Notebook Apontado MCP

Decisão: núcleo de regras puro e testável, interface separada, fonte e data em cada fato, frescor com gate, custo zero e identidade própria. Contexto: Quem chama nao escolhe onde o notebook executa: antes da versao 2.2.6, connect_to_jupyter do jupyter-mcp-server aceitava URL e token do chamador sem autorizacao e reapontava a execucao para servidor do atacante. Este servidor MCP defensivo fixa o destino na configuracao do dono, recusa reapontamento, mascara token e registra a decisao sem segredo, sem conectar em servidor algum.

Fonte e data: CVE-2026-160650, 28/12/2026; base 2026.12.31 valida ate 30/06/2027.
