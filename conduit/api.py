from playwright.sync_api import APIRequestContext, APIResponse


class ConduitApi:
    """Ações HTTP da API do Conduit. Não valida nada: devolve a resposta para o teste decidir."""

    def __init__(self, request: APIRequestContext, token: str | None = None):
        self.request = request
        self.token = token

    def _headers(self) -> dict:
        # a API usa o esquema "Token <jwt>", não "Bearer"
        return {"Authorization": f"Token {self.token}"} if self.token else {}

    def register(self, user: dict) -> APIResponse:
        return self.request.post("users", data={"user": user})

    def login(self, email: str, password: str) -> APIResponse:
        return self.request.post("users/login", data={"user": {"email": email, "password": password}})

    def list_articles(self, author: str) -> APIResponse:
        # o padrão da API é 20 por página; limit explícito para não depender dele
        return self.request.get("articles", params={"author": author, "limit": 100}, headers=self._headers())

    def get_article(self, slug: str) -> APIResponse:
        return self.request.get(f"articles/{slug}", headers=self._headers())

    def create_article(self, article: dict) -> APIResponse:
        return self.request.post("articles", data={"article": article}, headers=self._headers())

    def delete_article(self, slug: str) -> APIResponse:
        return self.request.delete(f"articles/{slug}", headers=self._headers())
