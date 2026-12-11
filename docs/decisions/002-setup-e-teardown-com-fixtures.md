# 002 - Setup e teardown com fixtures do pytest

## Contexto
Os testes precisam de pré-condições (contexto HTTP, usuário autenticado) e de limpeza garantida, mesmo quando falham, para rodar em paralelo sem colisão. O enunciado descreve isso como `afterEach`, termo do Playwright TS e do Cypress.

## Opções
- `setup_method`/`teardown_method`: tradução literal do beforeEach/afterEach, mas exige classes e roda para todos os testes da classe.
- Fixtures `autouse`: implícitas, rodam até onde não são necessárias.
- Fixtures explícitas com `yield`: o teste declara o que precisa pelos parâmetros.
- Funções auxiliares no corpo do teste: limpeza depende de `try/finally` repetido em cada teste.

## Decisão
Fixtures explícitas com `yield` no `conftest.py`. O código após o `yield` é o equivalente ao `afterEach` e roda mesmo com o teste falhando.

| Fixture | Escopo | Motivo |
|---|---|---|
| `api_context` | session | recurso caro; criado e descartado uma vez por worker |
| `user` | session | um usuário por worker; nenhum cenário altera o usuário |
| `api` | function | cliente autenticado barato de criar |

## Consequências
- Menos usuários criados na base pública, que não expõe endpoint para removê-los.
- O isolamento entre testes vem do título único de cada artigo, não do usuário. Nenhuma asserção depende de contagem, então um artigo que sobre de uma limpeza falha não quebra outro teste.
- Com pytest-xdist, fixtures `session` rodam uma vez por worker, não uma vez no total.
- Se um cenário futuro alterar o usuário (perfil, senha, seguir autores), ele precisa de um usuário próprio com escopo `function`.

## Teardown: limpeza pelo autor
No B1 o artigo é criado pela UI, então a fixture não conhece o slug de antemão. Registrar slugs no teste falharia justamente quando o teste quebra antes de capturá-lo.

A fixture `cleanup_articles` não confia no teste: após o `yield`, ela pergunta ao servidor o que o usuário do worker criou (`GET /articles?author=`) e executa `DELETE /articles/:slug` para cada artigo, garantindo isolamento mesmo quando o teste falha antes de conhecer o slug.

- Invariante: só é seguro porque o usuário é exclusivo do worker e os testes do worker rodam em série. Se o escopo de `user` mudar, a limpeza passa a apagar artigos de outros testes e o registro explícito de slugs volta a ser a opção correta.
- Todos os DELETEs são executados antes da verificação; qualquer status diferente de 204 aparece como `ERROR at teardown`, sem esconder uma limpeza incompleta.
- Limite conhecido: se o teste morrer com o POST ainda em andamento, a listagem pode rodar antes de o artigo existir. Com dados únicos isso não causa colisão, apenas deixa um artigo órfão.
