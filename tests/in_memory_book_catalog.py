import re

from unbound_books.core.domain.book import Book, BookList
from unbound_books.core.domain.browse import BrowseQuery
from unbound_books.core.domain.page import Page
from unbound_books.core.domain.search import SearchQuery


class InMemoryBookCatalog:
    def __init__(self, *books: Book):
        self._books = {book.id: book for book in books}

    def get(self, book_id: int) -> Book | None:
        return self._books.get(book_id)

    def genres(self) -> tuple[str, ...]:
        return tuple(sorted({g for book in self._books.values() for g in book.genres}))

    def search(self, query: SearchQuery) -> BookList:
        words = query.text.value
        found = [b for b in self._kept(query) if _has_words(b, words)]
        return _page_of(found, query.page)

    def browse(self, query: BrowseQuery) -> BookList:
        return _page_of(self._kept(query), query.page)

    def _kept(self, query: SearchQuery | BrowseQuery) -> list[Book]:
        """Those in the language and genre asked for, most downloaded first."""
        return [
            book
            for book in sorted(self._books.values(), key=lambda b: (-b.downloads, b.id))
            if (query.language is None or query.language in book.languages)
            and (query.genre is None or query.genre in book.genres)
        ]


def _page_of(found: list[Book], page: Page) -> BookList:
    books = found[page.offset : page.offset + page.size]
    return BookList(books=tuple(books), total=len(found))


def _has_words(book: Book, text: str) -> bool:
    words = re.findall(r"[^\W_]+", text.lower())
    return bool(words) and all(word in _text(book) for word in words)


def _text(book: Book) -> str:
    names = [n for a in book.authors for n in (a.name, *a.aliases)]
    return " ".join([book.title, *names, *book.subjects, *book.genres]).lower()
