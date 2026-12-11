# 005 - Seletores orientados ao usuário

## Contexto
O app não tem `data-testid` e não pode ser alterado. Os campos do editor não têm `<label>`, apenas placeholder. Links da navbar têm um caractere de ícone no nome acessível. O botão "Delete Article" aparece duas vezes na página do artigo.

## Opções
- CSS por classe ou estrutura: quebra com qualquer mudança de layout.
- `data-testid`: inexistente no app.
- Locators orientados ao usuário: role e nome, placeholder, texto.
- XPath: frágil e ilegível.

## Decisão
Locators orientados ao usuário, nesta ordem: `get_by_role` com nome, `get_by_placeholder` para campos sem label, `get_by_text` só para conteúdo gerado pela suíte. Textos únicos usam `exact=True`; nomes com ícone não.

O feed validado no cenário B1 é a aba "My Posts" do perfil, não o Global Feed: o Global Feed é um ambiente compartilhado e paginado que o teste não controla, então a escolha foi por um feed determinístico.

## Consequências
- O teste quebra quando muda o que o usuário percebe (texto, papel do elemento, visibilidade) e não quando muda a implementação (classes, estrutura do DOM).
- A busca por título único só é segura porque a massa de dados usa uuid (`conduit/data.py`). Com título fixo, o locator acharia artigos de outras execuções.
- Page Objects expõem locators; a asserção fica no teste.
