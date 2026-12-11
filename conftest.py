import pytest
from playwright.sync_api import Playwright, expect

from conduit.api import ConduitApi
from conduit.data import new_user

API_URL = "https://conduit-api.bondaracademy.com/api/"  # barra final: as rotas do cliente são relativas

# /api/user medido em ~4,4 s e editor em ~5,2 s no ambiente público; ~2x de margem sobre o padrão de 5 s
EXPECT_TIMEOUT_MS = 10_000
expect.set_options(timeout=EXPECT_TIMEOUT_MS)


@pytest.fixture(scope="session")
def api_context(playwright: Playwright):
    # a API pública já travou 30 s numa chamada; 15 s falha antes e deixa o retry do CI agir
    context = playwright.request.new_context(base_url=API_URL, timeout=15_000)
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


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, base_url, user):
    # sessão injetada na criação do contexto: a primeira página já carrega logada
    session = {"origin": base_url, "localStorage": [{"name": "jwtToken", "value": user["token"]}]}
    return {**browser_context_args, "storage_state": {"cookies": [], "origins": [session]}}


@pytest.fixture
def authed_page(page, user):
    """Home aberta com a sessão injetada; se o app não reconhecer o token, falha como ERROR no setup."""
    page.goto("/")
    # pré-condição de infraestrutura, não tela sob teste: por isso o locator fica aqui e não em um Page Object
    expect(page.get_by_role("link", name=user["username"])).to_be_visible()
    return page


@pytest.fixture
def cleanup_articles(api, user):
    """Após cada teste, apaga todos os artigos do usuário do worker.

    Seguro só porque o usuário é exclusivo do worker e os testes do worker rodam em série:
    se o escopo de `user` mudar, esta limpeza passa a apagar artigos de outros testes.
    """
    yield
    response = api.list_articles(user["username"])
    expect(response).to_be_ok()
    # apaga todos antes de conferir, para um DELETE com erro não impedir os outros
    statuses = {a["slug"]: api.delete_article(a["slug"]).status for a in response.json()["articles"]}
    assert all(status == 204 for status in statuses.values()), f"limpeza incompleta: {statuses}"
