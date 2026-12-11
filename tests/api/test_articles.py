import pytest
from playwright.sync_api import expect

from conduit.api import ConduitApi
from conduit.contracts import ArticleResponse
from conduit.data import new_article


@pytest.mark.usefixtures("cleanup_articles")
def test_criar_artigo_retorna_201_e_respeita_contrato(api, user):
    sent = new_article()

    response = api.create_article(sent)

    assert response.status == 201
    article = ArticleResponse.model_validate_json(response.text()).article
    assert (article.title, article.description, article.body) == (sent["title"], sent["description"], sent["body"])
    assert article.author.username == user["username"]


@pytest.mark.usefixtures("cleanup_articles")
def test_excluir_artigo_sem_token_retorna_401(api, api_context):
    created = api.create_article(new_article())
    expect(created).to_be_ok()
    slug = created.json()["article"]["slug"]

    response = ConduitApi(api_context).delete_article(slug)

    assert response.status == 401
    assert api.get_article(slug).status == 200  # o bloqueio não apagou o artigo
