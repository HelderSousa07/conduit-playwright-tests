# 003 - Validação de contrato com pydantic em modo strict

## Contexto
O cenário A2 exige validar estrutura e tipagem de `slug`, `title`, `description`, `body`, `author` e `createdAt` na resposta de `POST /articles`. Status 201 não detecta campo renomeado, tipo alterado ou data em formato diferente.

## Opções
- Asserts manuais: sem dependência, mas param no primeiro erro e exigem código à parte para validar data.
- JSON Schema com `jsonschema`: padrão independente de linguagem, mas `format: date-time` só é validado com `FormatChecker` e pacote extra.
- pydantic: contrato como classe, valida data e objeto aninhado, reporta todos os erros de uma vez.

## Decisão
pydantic com `strict=True`, validando a partir do JSON bruto (`model_validate_json`). O envelope `{"article": ...}` faz parte do contrato.

## Consequências
- Sem `strict`, o pydantic aceitaria `createdAt` numérico como timestamp e o contrato deixaria passar a troca de ISO 8601 por número. Com `strict`, a troca falha.
- A validação a partir do JSON é obrigatória em modo strict: em modo Python, string ISO não é aceita como `datetime`.
- Campos extras na resposta são ignorados: o contrato cobre o que o front consome, sem quebrar quando a API acrescenta campos.
- Igualdade de conteúdo (título, descrição e corpo enviados) é asserção do teste, não do contrato.
