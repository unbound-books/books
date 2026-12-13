from typing import Protocol

from .domain.book import Book
from .domain.search import SearchQuery, SearchResult, SearchText


class BookCatalog(Protocol):
    """The books on offer."""

    def search(self, query: SearchQuery) -> SearchResult: ...

    def get(self, book_id: int) -> Book | None: ...


class SpellChecker(Protocol):
    """Knows how the words in our books are spelled."""

    def suggest(self, text: SearchText) -> SearchText | None:
        """What may have been meant, or nothing if there is nothing to suggest."""
        ...
