import uuid


def _suffix() -> str:
    # shortcut: 8 hex = 32 bits, colisão só vira risco na casa das dezenas de milhares de registros; usar uuid4().hex inteiro se a escala crescer
    return uuid.uuid4().hex[:8]


def new_user() -> dict:
    s = _suffix()
    return {"username": f"qa{s}", "email": f"qa{s}@example.com", "password": "Senha123!"}


def new_article() -> dict:
    s = _suffix()
    return {"title": f"Artigo {s}", "description": f"Descrição {s}", "body": f"Corpo do artigo {s}", "tagList": []}
