from datetime import datetime

from pydantic import BaseModel, ConfigDict


class _Strict(BaseModel):
    # strict: sem conversão de tipos; "123" não passa como int, 42 não passa como str
    model_config = ConfigDict(strict=True)


class Author(_Strict):
    username: str


class Article(_Strict):
    slug: str
    title: str
    description: str
    body: str
    author: Author
    createdAt: datetime


class ArticleResponse(_Strict):
    article: Article
