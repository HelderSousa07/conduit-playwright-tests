from playwright.sync_api import Page


class EditorPage:
    def __init__(self, page: Page):
        self.page = page
        # os campos não têm <label>; o placeholder é o único nome visível
        self.title = page.get_by_placeholder("Article Title")
        self.description = page.get_by_placeholder("What's this article about?")
        self.body = page.get_by_placeholder("Write your article (in markdown)")
        self.publish_button = page.get_by_role("button", name="Publish Article")

    def open(self):
        self.page.goto("/editor")

    def publish(self, article: dict):
        self.title.fill(article["title"])
        self.description.fill(article["description"])
        self.body.fill(article["body"])
        self.publish_button.click()

    def error(self, text: str):
        return self.page.get_by_text(text, exact=True)
