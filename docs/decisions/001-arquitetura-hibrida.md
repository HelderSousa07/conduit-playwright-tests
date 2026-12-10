# 001 - Arquitetura híbrida: cliente de API + Page Objects enxutos

## Contexto
O escopo tem 3 cenários de API e 3 de UI. O enunciado pede separação entre seletores, ações, massa de dados e asserções, mas a suíte precisa continuar enxuta.

## Opções
- POM puro: padrão conhecido, mas força a API a virar "página".
- Screenplay: escala bem em suítes grandes; para 6 cenários é boilerplate sem retorno.
- App Actions puro: setup rápido via API, mas espalha seletores nos testes.
- Híbrido: cliente HTTP para a API e Page Objects só para as telas usadas.

## Decisão
Híbrido.
- `conduit/api.py`: ações HTTP, usadas na parte A e no setup/teardown da parte B.
- `conduit/pages/`: seletores e ações de UI, uma classe por tela tocada pelos testes.
- Massa de dados em módulo próprio.
- Asserções ficam só nos testes. Page Objects e cliente de API devolvem locators e respostas, sem julgar o resultado.

## Consequências
- A mesma ação serve para cenários com resultados opostos: `EditorPage` publica no caminho feliz (B1) e na falha simulada (B3).
- O cliente devolve `APIResponse` crua, então o teste valida status e corpo, inclusive os de erro (A1, A3).
- Uma tela nova vira uma classe nova, sem tocar no que existe.
