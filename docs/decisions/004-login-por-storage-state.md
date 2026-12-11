# 004 - Login na UI por storage_state

## Contexto
Os cenários de UI exigem login via API com o token injetado no navegador antes de a home carregar, sem passar pela tela de login. O front do Conduit lê a sessão de `localStorage.jwtToken` ao iniciar e envia `Authorization: Token <jwt>` nas chamadas.

## Opções
- Login pela tela: proibido pelo enunciado, lento e acoplado ao formulário.
- `storage_state` no contexto: localStorage pronto na criação do contexto, antes de qualquer página.
- `add_init_script`: reinjeta o token em toda carga de documento.
- `goto`, gravar o token e `reload`: a primeira carga acontece deslogada.

## Decisão
`storage_state` montado na fixture `browser_context_args`, com o token do usuário do worker e a origem vinda de `base_url` (`pytest.ini`).

## Consequências
- O token é estado inicial. Se o app apagar o token (logout, sessão expirada), nada o restaura, então esse comportamento continua observável. Com `add_init_script` ele seria mascarado a cada `goto` ou `reload`.
- `browser_context_args` tem escopo session no pytest-playwright, igual à fixture `user`: um token por worker, e cada teste recebe um contexto novo já autenticado.
- Testes de API não pedem `page`, então não abrem navegador nem resolvem essa fixture.
- A URL da UI fica só no `pytest.ini`, e `page.goto("/")` usa caminho relativo.
- A fixture `authed_page` abre a home e confirma o usuário na navbar antes de entregar a página. Se a sessão não for reconhecida, o pytest reporta `ERROR at setup` em vez de um timeout no editor, apontando a causa e não o sintoma. O locator fica no `conftest.py` por ser pré-condição de infraestrutura, não tela sob teste. Custo medido: ~2 s de setup por teste de UI.
