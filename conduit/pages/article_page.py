from playwright.sync_api import Page


class ArticlePage:
    def __init__(self, page: Page):
        self.page = page

    def title(self, text: str):
        return self.page.get_by_role("heading", level=1, name=text, exact=True)

    def body(self, text: str):
        return self.page.get_by_text(text, exact=True)
