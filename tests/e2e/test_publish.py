import pytest
from playwright.sync_api import Page, expect

from conduit.data import new_article
from conduit.pages.article_page import ArticlePage
from conduit.pages.editor_page import EditorPage
from conduit.pages.profile_page import ProfilePage


@pytest.mark.usefixtures("cleanup_articles")
def test_artigo_publicado_aparece_na_pagina_e_no_perfil(authed_page: Page, user):
    page = authed_page
    article = new_article()
    editor = EditorPage(page)
    editor.open()

    editor.publish(article)

    article_page = ArticlePage(page)
    expect(article_page.title(article["title"])).to_be_visible()
    expect(article_page.body(article["body"])).to_be_visible()
    profile = ProfilePage(page)
    profile.open(user["username"])
    expect(profile.article(article["title"])).to_be_visible()
