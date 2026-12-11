from playwright.sync_api import Page


class HomePage:
    def __init__(self, page: Page):
        self.page = page
        # as abas são <a> sem href: sem papel de link, o texto é o único nome
        self.global_feed_tab = page.get_by_text("Global Feed", exact=True)

    def open_global_feed(self):
        self.page.goto("/")
        self.global_feed_tab.click()

    def article(self, title: str):
        return self.page.get_by_role("heading", name=title, exact=True)
