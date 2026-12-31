# Testes adversariais de IA Aplicada: Notebook Apontado MCP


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
