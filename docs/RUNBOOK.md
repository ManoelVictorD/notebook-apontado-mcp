# Operação do Notebook Apontado MCP

Servidor MCP defensivo: o destino do Jupyter nasce da configuração
do dono e o chamador não reaponta a ferramenta para servidor dele,
nem recebe token no registro. Operar é manter o pacote Python, a
página de demonstração e o contrato das ferramentas expostas.

## Publicar pacote e demonstração

A demonstração sobe pelo Pages a partir da pasta de documentos. O
pacote é construído do `pyproject.toml` e a base do caso viaja
dentro dele, lida do arquivo versionado. Antes de publicar, a suíte
completa roda, incluindo o teste ponta a ponta por stdio e o
adversarial que tenta reapontar o destino com URL e token do
chamador.

## Saúde do servidor

Não há instância pública para monitorar: saúde é a demonstração no
ar pelo monitoramento horário, o security.txt respondendo e o
servidor local subindo com o destino do dono e recusando destino
estranho. Registro de decisão sai sem segredo, com token mascarado,
e ausência de registro em recusa é defeito, não silêncio aceitável.

## Chamador que consegue reapontar

Esse é o incidente grave deste produto. O diagnóstico reproduz a
chamada exata em teste, confere onde a validação do destino deixou
passar e corrige na fronteira, nunca no chamador. Token que aparece
em log ou resposta é tratado como vazado: gira-se a credencial do
dono e o registro antigo é descartado. Nenhuma conexão real é feita
pela ferramenta de decisão, então reapontamento bem-sucedido é falha
de validação, não de rede.

## Voltar uma versão

Rollback da demonstração republica o commit anterior. Rollback do
pacote é voltar à versão anterior fixada por quem instala, mantendo
a configuração do dono intacta. Se a versão nova afrouxou a recusa,
ela sai de circulação na hora e a correção volta com o teste
adversarial que a refuta.

## Escalação

Relato de reapontamento vai pelo canal privado de segurança, sem
token e sem URL interna no texto. O mantenedor registra a chamada
que passou, a validação corrigida e o teste que a prova; quem opera
o notebook confere, na própria configuração, que o destino continua
sendo o que o dono declarou.
