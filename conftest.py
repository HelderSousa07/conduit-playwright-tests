import pytest
from playwright.sync_api import Playwright, expect

from conduit.api import ConduitApi
from conduit.data import new_user

API_URL = "https://conduit-api.bondaracademy.com/api/"  # barra final: as rotas do cliente são relativas


@pytest.fixture(scope="session")
def api_context(playwright: Playwright):
    context = playwright.request.new_context(base_url=API_URL)
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def user(api_context):
    """Um usuário por worker. Nenhum cenário altera o usuário, só cria artigos."""
    data = new_user()
    response = ConduitApi(api_context).register(data)
    expect(response).to_be_ok()
    return {**data, "token": response.json()["user"]["token"]}


@pytest.fixture
def api(api_context, user):
    return ConduitApi(api_context, user["token"])
