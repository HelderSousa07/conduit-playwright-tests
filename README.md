# Conduit: testes de API e UI com Playwright

[![CI](https://github.com/HelderSousa07/conduit-playwright-tests/actions/workflows/ci.yml/badge.svg)](https://github.com/HelderSousa07/conduit-playwright-tests/actions/workflows/ci.yml)

Suíte enxuta que valida a integração entre a UI e a API REST do [Conduit](https://conduit.bondaracademy.com): 3 cenários de API e 3 de UI, em Python com Playwright e pytest.

## Cenários

| Cenário | Teste |
|---|---|
| A1. Cadastro e login com token JWT; senha inválida rejeitada | [tests/api/test_auth.py](tests/api/test_auth.py) |
| A2. Criação de artigo com status 201 e contrato da resposta | [tests/api/test_articles.py](tests/api/test_articles.py), `test_criar_artigo_retorna_201_e_respeita_contrato` |
| A3. Exclusão sem token bloqueada com 401 | [tests/api/test_articles.py](tests/api/test_articles.py), `test_excluir_artigo_sem_token_retorna_401` |
| B1. Login pela API, publicação pela UI, artigo na página e no Global Feed | [tests/e2e/test_publish.py](tests/e2e/test_publish.py) |
| B2. Dados únicos e exclusão do artigo após cada teste | fixtures `user` e `cleanup_articles` em [conftest.py](conftest.py), massa em [conduit/data.py](conduit/data.py) |
| B3. Erro 500 simulado na publicação sem quebrar a tela | [tests/e2e/test_publish_failure.py](tests/e2e/test_publish_failure.py) |

## Instalação

Requer Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium      # no Linux, acrescente --with-deps
```

## Execução

```bash
pytest                      # headless, 2 workers em paralelo, trace só dos testes que falham
pytest --headed             # com o navegador visível
pytest tests/api            # só os cenários de API
pytest -k global_feed       # um teste pelo nome
pytest --reruns 1 -rR       # exatamente como no CI: 1 retry e reruns listados no resumo
```

O modo headless é o padrão do pytest-playwright. As opções fixas ficam no [pytest.ini](pytest.ini). Localmente não há retry, para uma instabilidade aparecer em vez de ser absorvida.

## CI

O [workflow](.github/workflows/ci.yml) roda a cada push na `main`, em pull requests e manualmente pela aba Actions. Ele verifica que o código não tem esperas fixas (`wait_for_timeout`, `sleep(`), instala dependências e Chromium, roda `pytest --reruns 1 -rR` e publica a pasta `test-results/` como artifact sempre que ela existir. A pasta só é criada quando algum teste falha, inclusive na primeira tentativa de um teste que passou no retry.

### Como ler uma falha

1. Na aba Actions, abra a execução vermelha e baixe o artifact `test-results` (requer login no GitHub).
2. Abra o `trace-1.zip` do teste com `playwright show-trace <arquivo>` ou arraste-o para [trace.playwright.dev](https://trace.playwright.dev). O trace fica no navegador, sem envio para servidor.
3. Na lista de ações, veja em qual passo o teste parou. Na aba Network, veja a rede: `ECONNRESET`, timeout ou 5xx indicam ambiente; rede saudável indica erro do teste ou da aplicação, que o snapshot do passo mostra.

Exemplo: [execução com falha proposital](https://github.com/HelderSousa07/conduit-playwright-tests/actions/runs/48808487769), feita para demonstrar o artifact. Cada pasta tem dois traces: `trace-1.zip` com o navegador e `trace-2.zip` com as chamadas de API do teardown, que mostram o artigo sendo apagado mesmo com o teste falhando. A documentação de cada painel está no [guia do Trace Viewer](https://playwright.dev/python/docs/trace-viewer).

## Decisões contra flakiness

- **Dados únicos por execução:** títulos e usuários com sufixo uuid; asserções por título único, nunca por posição ou contagem. [ADR 005](docs/decisions/005-seletores-orientados-ao-usuario.md)
- **Isolamento em paralelo:** um usuário por worker e limpeza por autor após cada teste, que roda mesmo com falha. [ADR 002](docs/decisions/002-setup-e-teardown-com-fixtures.md)
- **Login sem tela:** token da API injetado no `localStorage` antes da primeira página; a fixture confirma a sessão antes do teste. [ADR 004](docs/decisions/004-login-por-storage-state.md)
- **Seletores orientados ao usuário:** papel e nome, placeholder e texto; nada de CSS ou XPath. [ADR 005](docs/decisions/005-seletores-orientados-ao-usuario.md)
- **Sem esperas fixas:** auto-wait e asserções com retry, com timeout global de 10 s calibrado pela latência medida do ambiente. [ADR 006](docs/decisions/006-sincronismo-sem-esperas-fixas.md)
- **Falha simulada sem tocar o servidor:** `route.fulfill` intercepta só o POST de publicação. [ADR 007](docs/decisions/007-falha-simulada-com-route-fulfill.md)
- **Paralelismo, retry e evidência:** 2 workers, para não pressionar o ambiente público; 1 retry só no CI, com reruns listados; trace só das falhas. [ADR 008](docs/decisions/008-paralelismo-retries-e-trace.md)

Arquitetura e contrato: [ADR 001](docs/decisions/001-arquitetura-hibrida.md) (cliente de API e Page Objects) e [ADR 003](docs/decisions/003-contrato-com-pydantic.md) (pydantic em modo strict).

## Achados

Comportamentos do ambiente verificados por requisição direta e no navegador em 11/12/2026.

**1. A API usa três formatos de erro, e a UI só exibe um.**
- Esperado: um formato de erro consistente, exibido ao usuário.
- Observado: `{"status": "error", "message": ...}` no 401, `{"message": ...}` no 403 e `{"errors": {"campo": [...]}}` no 422. Com um 500 simulado em cada formato, a tela só mostra mensagem no formato `errors`; com corpo vazio ou nos outros dois, o usuário clica em publicar e nada acontece. A tela continua utilizável e sem erro de JavaScript.
- Na suíte: o B3 usa o formato `errors`, o único que exercita a exibição do erro.

**2. Login inválido responde 403, igual para senha errada e e-mail inexistente.**
- Enunciado: aceita 401 ou 403.
- Observado: 403 com `{"errors": {"email or password": ["is invalid"]}}` nos dois casos. A resposta idêntica não revela se o e-mail está cadastrado.
- Na suíte: o teste fixa o 403, para acusar uma mudança de comportamento.

**3. As listagens são isoladas por usuário.**
- Observado: `GET /api/articles` sem token devolve os 10 artigos semente; com token, os semente mais os do próprio usuário. O filtro `?author=` também só enxerga artigos de quem pergunta. A leitura por slug é pública, como esperado num blog, e a exclusão por outro usuário é bloqueada com 403.
- Na suíte: o B1 valida o Global Feed por título único (a revisão está no ADR 005). A limpeza lista os artigos com o token do autor; sem ele, não encontraria nada.

**4. Usuários de teste não podem ser apagados.**
- Observado: `DELETE /api/user` responde 404; a API não tem essa operação.
- Na suíte: um usuário por worker, em vez de um por teste. Os usuários se acumulam no banco, mas não aparecem nas listagens de ninguém.

**5. As abas de feed não são acessíveis pelo teclado.**
- Observado: "Your Feed" e "Global Feed" são `<a>` sem `href`. Percorrendo a home com Tab, o foco passa pelo menu, pelos artigos e pelo rodapé, mas nunca pelas abas.
- Na suíte: sem papel de link, o locator usa o texto da aba (exceção registrada no ADR 005).

**6. O ambiente oscila.**
- 10–11/12: em 9 execuções paralelas locais, 4 tiveram erro de infraestrutura (`net::ERR_CONNECTION_CLOSED`, timeout de 30 s na API, `/api/user` lento no setup).
- 11/12: em 4 execuções locais com o comando do CI, 2 tiveram erro de infraestrutura (`ECONNRESET` no TLS da API, perfil sem artigos por 10 s).
- 11/12, 13h: 5 execuções seguidas com o comando do CI, 30 de 30 testes aprovados, nenhum rerun.
- Latência de `GET /api/user`: ~4,4 s medidos em 10/12 e 0,31 s em 11/12.
- No CI, a instalação de pacotes do sistema chegou a levar 12 min por lentidão do espelho apt.
- Na suíte: timeout de asserções de 10 s, timeout de 15 s nas chamadas de API e 1 retry no CI (ADRs 006 e 008).

## Limitações

- O corpo de um 500 real deste servidor é desconhecido: nenhuma requisição legítima o provocou, e forçar o servidor não faz sentido num ambiente público.
- A mensagem validada no B3 é a definida pelo mock; o teste prova que a UI exibe erros nesse formato, não o texto que o servidor enviaria.
- A suíte roda só no Chromium.
- A limpeza por autor só é segura porque cada worker tem um usuário exclusivo e roda seus testes em série (ADR 002).
