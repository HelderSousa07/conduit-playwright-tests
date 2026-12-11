# 006 - Sincronismo sem esperas fixas

## Contexto
No ambiente público, `GET /api/user` levou ~4,4 s e o editor apareceu em ~5,2 s, acima do timeout padrão de 5 s das asserções do Playwright. Na página do artigo, o corpo renderiza depois do título. Esperas fixas são proibidas pelo enunciado.

## Opções
- Auto-wait nas ações e asserções web-first (`expect`) com timeout global calibrado.
- Espera por evento de rede (`expect_response`) em volta da ação.
- `wait_for_load_state("networkidle")`: espera a rede ficar quieta, não a tela ficar certa.
- Timeout por chamada: números mágicos espalhados pelos testes.

## Decisão
Ações usam o auto-wait e verificações usam `expect`, com um único timeout global de 10 s em `conftest.py` (`EXPECT_TIMEOUT_MS`), calibrado pela latência medida. `expect_response` só onde o teste precisa da resposta: capturar o slug no B1 e confirmar a entrega do 500 simulado no B3.

## Consequências
- Timeout é teto, não espera: uma asserção que já vale retorna na hora (medido: 0,03 s), e uma que nunca vale falha no teto (medido: 10,0 s). Testes verdes não ficam mais lentos.
- O timeout de ações e navegação continua no padrão de 30 s; só o de `expect` mudou.
- Leituras instantâneas (`inner_text()`, `count()`) seguidas de `assert` não são usadas: leem o DOM uma vez e geram falso negativo quando o conteúdo ainda não renderizou.
- No B3, a verificação de "continua no editor" só acontece depois da resposta mockada, senão passaria antes de o POST existir.
- A UI publica em `/api/articles/`, com barra final; padrões de URL precisam refletir isso.
- Travamentos do ambiente acima do teto não são resolvidos com timeout maior; são tratados na política de retries.
