import re

import pytest
from playwright.sync_api import Page, Route, expect

from conduit.data import new_article
from conduit.pages.editor_page import EditorPage

# a UI publica em /api/articles/ (com barra); a regex aceita as duas formas
ARTICLES_URL = re.compile(r"/api/articles/?$")
# formato dos erros de validação da API (422), o único que o front exibe como "<chave> <mensagem>"
ERROR_BODY = '{"errors": {"server": ["indisponível"]}}'


def fail_publish(route: Route):
    if route.request.method == "POST":
        route.fulfill(status=500, content_type="application/json", body=ERROR_BODY)
    else:
        route.fallback()


# a limpeza apaga o artigo caso o mock deixe de casar e o POST real passe
@pytest.mark.usefixtures("cleanup_articles")
def test_erro_500_ao_publicar_mantem_editor_utilizavel(authed_page: Page):
    page = authed_page
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(error))
    page.route(ARTICLES_URL, fail_publish)
    article = new_article()
    editor = EditorPage(page)
    editor.open()

    with page.expect_response(lambda r: r.request.method == "POST" and ARTICLES_URL.search(r.url)) as response:
        editor.publish(article)

    assert response.value.status == 500
    expect(page).to_have_url(re.compile(r"/editor$"))
    expect(editor.title).to_have_value(article["title"])
    expect(editor.description).to_have_value(article["description"])
    expect(editor.body).to_have_value(article["body"])
    expect(editor.error("server indisponível")).to_be_visible()
    expect(editor.publish_button).to_be_enabled()
    assert page_errors == []
