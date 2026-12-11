# 007 - Falha de servidor simulada com route.fulfill

## Contexto
O cenário B3 exige interceptar `POST /api/articles` com 500 e validar que a UI trata a falha sem quebrar. A UI publica em `/api/articles/`, com barra final. A tela de edição também faz requisições que não devem ser afetadas.

## Opções
- `page.route` com `route.fulfill(status=500)`: a requisição não chega ao servidor.
- `route.abort()`: simula queda de rede, não 500.
- `route.fetch()` e troca do status: a requisição chega ao servidor e cria um artigo real.
- Servidor de mock ou HAR: estrutura desproporcional para uma rota.

## Decisão
`page.route` com regex ancorada (`/api/articles/?$`). O handler responde 500 só para POST e repassa os demais métodos com `route.fallback()`. O corpo segue o formato de erro de validação da API (`{"errors": {...}}`), para exercitar o caminho de exibição de erro do app.

Asserções, todas após a resposta mockada:
1. a resposta foi 500, prova de que o mock foi usado;
2. a URL continua em `/editor`;
3. título, descrição e corpo mantêm os valores digitados;
4. a mensagem de erro aparece;
5. o botão de publicar continua habilitado;
6. nenhum erro de JavaScript não tratado (`pageerror`).

## Consequências
- Nenhum dado real é criado no caminho feliz do teste. Se a regex deixar de casar, o POST real passa, o teste falha esperando a resposta e a limpeza por autor remove o artigo criado (verificado com um mutante da regex).
- A API usa três formatos de erro (`{status, message}` no 401, `{message}` no 403, `{errors}` no 422) e o front só exibe o último; com corpo vazio ou nos outros formatos, a tela não quebra mas não mostra mensagem nenhuma. Registrado em "Achados" no README, sem cenário adicional.
- A mensagem validada é a que o mock define, no formato `<chave> <mensagem>` que o front monta.
