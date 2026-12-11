# 008 - Paralelismo, retries e trace

## Contexto
O cenário B2 exige que os testes rodem em paralelo sem colisão. O ambiente é público (sem carga) e instável: em 9 execuções paralelas da suíte foram observadas falhas de infraestrutura como `net::ERR_CONNECTION_CLOSED` no `goto`, `TimeoutError` de 30 s numa chamada da API e `/api/user` lento a ponto de estourar o `expect` do setup. Nenhuma falha foi colisão entre workers.

## Opções
- Workers: serial, `-n 2` fixo ou `-n auto`.
- Retries: nenhum, `--reruns 1` geral, `--only-rerun` filtrando erros de rede, `--rerun-except AssertionError`.
- Evidência: trace, screenshot, vídeo.

## Decisão
- `-n 2` no `pytest.ini`: prova o paralelismo com dois usuários e dois navegadores simultâneos sem pressionar o ambiente público.
- `--reruns 1` só no CI, com `-rR` para listar todo rerun no resumo. Localmente não há retry.
- `--tracing=retain-on-failure`: o trace já contém screenshot, DOM, rede e console de cada passo.
- Timeout de 15 s no `APIRequestContext`, para um travamento da API falhar rápido em vez de consumir 30 s.

Tentamos `--only-rerun` para repetir só erros de rede. A observação do ambiente mostrou falhas de infraestrutura que chegam como `net::ERR_CONNECTION_CLOSED` e como `AssertionError` no setup, indistinguíveis de asserções reais por tipo de exceção. Optamos por 1 retry geral só no CI, com reruns listados no relatório, e execução local sem retry para expor flakiness.

## Consequências
- Um bug real falha nas duas tentativas e fica vermelho; uma oscilação do ambiente passa na segunda e aparece como `R` no resumo.
- O retry cobre erros de setup e teardown, não só do corpo do teste (verificado na versão fixada).
- Quando o retry passa, o trace da tentativa que falhou continua em `test-results/` (`trace-1.zip` e `trace-2.zip`).
- Fixtures `session` rodam uma vez por worker: cada worker tem o próprio usuário, e a limpeza por autor continua isolada.
