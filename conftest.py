import uuid

import pytest
from playwright.sync_api import Playwright, expect

from conduit.api import ConduitApi

API_URL = "https://conduit-api.bondaracademy.com/api/"  # barra final: as rotas do cliente são relativas


@pytest.fixture(scope="session")
def api_context(playwright: Playwright):
    context = playwright.request.new_context(base_url=API_URL)
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def user(api_context):
    """Um usuário por worker. Nenhum cenário altera o usuário, só cria artigos."""
    suffix = uuid.uuid4().hex[:8]
    data = {"username": f"qa{suffix}", "email": f"qa{suffix}@example.com", "password": "Senha123!"}
    response = ConduitApi(api_context).register(data)
    expect(response).to_be_ok()
    return {**data, "token": response.json()["user"]["token"]}


@pytest.fixture
def api(api_context, user):
    return ConduitApi(api_context, user["token"])
