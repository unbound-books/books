from typing import Protocol

from .domain.book import Book, BookList
from .domain.browse import BrowseQuery
from .domain.search import SearchQuery, SearchText


class BookCatalog(Protocol):
    """The books on offer."""

    def search(self, query: SearchQuery) -> BookList: ...

    def browse(self, query: BrowseQuery) -> BookList:
        """The most downloaded come first."""
        ...

    def get(self, book_id: int) -> Book | None: ...

    def genres(self) -> tuple[str, ...]:
        """Every genre we have books of, in alphabetical order."""
        ...


class SpellChecker(Protocol):
    """Knows how the words in our books are spelled."""

    def suggest(self, text: SearchText) -> SearchText | None:
        """What may have been meant, or nothing if there is nothing to suggest."""
        ...
