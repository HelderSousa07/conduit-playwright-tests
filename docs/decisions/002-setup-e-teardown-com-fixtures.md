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
