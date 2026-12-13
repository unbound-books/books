import re

from unbound_books.core.domain.book import Book
from unbound_books.core.domain.search import SearchQuery, SearchResult


class InMemoryBookCatalog:
    def __init__(self, *books: Book):
        self._books = {book.id: book for book in books}

    def get(self, book_id: int) -> Book | None:
        return self._books.get(book_id)

    def search(self, query: SearchQuery) -> SearchResult:
        words = re.findall(r"[^\W_]+", query.text.value.lower())
        found = [
            book
            for book in sorted(self._books.values(), key=lambda b: (-b.downloads, b.id))
            if words
            and all(word in _text(book) for word in words)
            and (query.language is None or query.language in book.languages)
        ]
        page = found[query.page.offset : query.page.offset + query.page.size]
        return SearchResult(books=tuple(page), total=len(found))


def _text(book: Book) -> str:
    names = [n for a in book.authors for n in (a.name, *a.aliases)]
    return " ".join([book.title, *names, *book.subjects, *book.bookshelves]).lower()
