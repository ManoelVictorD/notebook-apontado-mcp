# Design e identidade: Notebook Apontado MCP


## Contexto

Quem chama nao escolhe onde o notebook executa: antes da versao 2.2.6, connect_to_jupyter do jupyter-mcp-server aceitava URL e token do chamador sem autorizacao e reapontava a execucao para servidor do atacante. Este servidor MCP defensivo fixa o destino na configuracao do dono, recusa reapontamento, mascara token e registra a decisao sem segredo, sem conectar em servidor algum.

Fonte e data: CVE-2026-160650, 28/12/2026; base 2026.12.31 valida ate 30/06/2027. Recorte declarado: o produto trabalha só com o que a fonte publica; o que a fonte não publica entra como não publicado, nunca como zero inventado. Frescor com validade declarada e gate que falha ao vencer, para ninguém usar regra vencida sem perceber.

## Regras do produto

- Destino nasce da configuracao do dono (NOTEBOOK_APONTADO_JUPYTER_URL e token), nunca do chamador.
- Reapontamento sem autorizacao do dono: recusado e registrado.
- Host fora da lista do dono: recusado mesmo com autorizacao.
- Token mascarado em toda saida; token ou credencial em URL: proibido.
- http so em host local; fora dele, https.
- A ferramenta decide sem conectar: nenhuma conexao real e feita.

## Stack e operação

Python 3.12, SDK MCP oficial, transporte Streamable HTTP com biblioteca padrao e stdio local, demonstracao estatica em caderno pautado com etiqueta de destino. Custo zero, código aberto MIT, português do Brasil, sem coleta de dado pessoal, sem segredo em código e sem rede desnecessária. Estados de carregamento, vazio e erro são tratados na interface; entrada extrema não quebra o fluxo e erro aparece em linguagem comum.

## Verificação

Testes automatizados, cobertura com piso medido, mutação dirigida quando o modelo a traz, fuzz de entradas, lint, typecheck, gate visual com console silencioso e acessibilidade, orçamento de performance e CI completo no GitHub. Detalhe executável em docs/MATRIZ-TESTES.md e vereditos em docs/ESPECIALISTAS.md.

## Arsenal aplicado: referência, decisão e evidência

Referências estudadas no arsenal de 851 referências (31/12/2026, incluindo a fila A108) e aplicadas neste produto. Referência é repertório, não molde: nenhum código foi copiado e a identidade é própria.

| Referência | Decisão que ela sustentou | Evidência no produto |
|---|---|---|
| modelcontextprotocol/python-sdk | Servidor MCP com ferramenta nomeada e argumento validado: destino de execução nunca vem solto do chamador. | Núcleo de política de destino e testes de reapontamento. |
| hashicorp/vault | Token tratado como segredo com dono e escopo: nunca ecoado, nunca aceito de origem não autorizada. | Mascaramento, recusa de token do chamador e trilha sem segredo. |
| semgrep/semgrep | Padrão perigoso como regra nomeada: connect sem autorização vira achado com correção. | Regras de detecção da configuração do servidor. |
| apache/hamilton | Fluxo testável e autodocumentado a partir de funções: decisão de destino como grafo inspecionável. | Pipeline de decisão com etapas nomeadas e testadas. |
