from dataclasses import dataclass, replace

from .book import Book
from .errors import InvalidRequest
from .page import Page

MAX_TEXT_LENGTH = 200


@dataclass(frozen=True)
class SearchText:
    value: str

    def __post_init__(self):
        if not self.value.strip():
            raise InvalidRequest("The search text is empty")
        if len(self.value) > MAX_TEXT_LENGTH:
            raise InvalidRequest(
                f"Search text is limited to {MAX_TEXT_LENGTH} characters"
            )


@dataclass(frozen=True)
class SearchQuery:
    text: SearchText
    page: Page = Page()
    language: str | None = None

    def with_text(self, text: SearchText) -> "SearchQuery":
        """The same search, with another text."""
        return replace(self, text=text)


@dataclass(frozen=True)
class SearchResult:
    books: tuple[Book, ...]
    total: int
