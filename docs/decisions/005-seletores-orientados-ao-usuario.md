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

O feed validado no cenário B1 é o Global Feed da home, a aba que a UI chama de feed.

Revisão: a primeira versão validava a aba "My Posts" do perfil, supondo um Global Feed compartilhado entre todos os usuários e paginado, fora do controle do teste. A verificação do ambiente mostrou o contrário: a API isola os dados por usuário. `GET /api/articles` sem token devolve só os 10 artigos semente; com token, os semente mais os do próprio usuário. Sem o risco que motivou o desvio, o teste voltou para o requisito literal.

- A asserção é por título único, nunca pela posição no feed.
- A home logada abre hoje no Global Feed; o teste clica na aba mesmo assim, para não depender da aba padrão, que é configuração do app.
- As abas são `<a>` sem `href` e não têm papel de link: o locator usa `get_by_text` com `exact=True`, a única exceção à ordem acima fora do conteúdo gerado pela suíte.
- Se o ambiente passar a ser compartilhado, execuções concorrentes podem tirar o artigo da primeira página. O plano B é validar no "My Posts" do perfil, determinístico por definição por filtrar pelo autor.

## Consequências
- O teste quebra quando muda o que o usuário percebe (texto, papel do elemento, visibilidade) e não quando muda a implementação (classes, estrutura do DOM).
- A busca por título único só é segura porque a massa de dados usa uuid (`conduit/data.py`). Com título fixo, o locator acharia artigos de outras execuções.
- Page Objects expõem locators; a asserção fica no teste.
