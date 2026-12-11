from playwright.sync_api import Page


class ProfilePage:
    """Aba "My Posts": lista só os artigos do usuário, isolada do Global Feed compartilhado."""

    def __init__(self, page: Page):
        self.page = page

    def open(self, username: str):
        self.page.goto(f"/profile/{username}")

    def article(self, title: str):
        return self.page.get_by_role("heading", name=title, exact=True)
