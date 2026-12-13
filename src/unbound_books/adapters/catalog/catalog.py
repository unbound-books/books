import json

from unbound_books.core.domain.book import Author, Book
from unbound_books.core.domain.page import Page
from unbound_books.core.domain.search import SearchQuery, SearchResult

from . import queries
from .mirror import download_links
from .sqlite_client import SqliteClient
from .words import split_words


class SqliteBookCatalog:
    def __init__(self, client: SqliteClient):
        self._client = client

    def get(self, book_id: int) -> Book | None:
        books = self._load_books([book_id])
        return books[0] if books else None

    def search(self, query: SearchQuery) -> SearchResult:
        words = split_words(query.text.value)
        if not words:
            return SearchResult(books=(), total=0)

        total = self._count(words, query.language)
        ids = self._find_ids(words, query.language, query.page)

        return SearchResult(self._load_books(ids), total)

    def _count(self, words: list[str], language: str | None) -> int:
        parameters = _parameters(words, language)
        return self._client.count("books_fts", queries.MATCHING, parameters)

    def _find_ids(
        self, words: list[str], language: str | None, page: Page
    ) -> list[int]:
        parameters = _parameters(words, language)
        parameters |= {"limit": page.size, "offset": page.offset}
        rows = self._client.query(queries.PAGE_OF_IDS, parameters)
        return [book_id for (book_id,) in rows]

    def _load_books(self, ids: list[int]) -> tuple[Book, ...]:
        """The books with these ids, in the same order. Unknown ids are left out."""
        rows = self._client.query_in(queries.BOOKS, ids)
        books = {book.id: book for book in (_to_book(*row) for row in rows)}
        return tuple(books[book_id] for book_id in ids if book_id in books)


def _parameters(words: list[str], language: str | None) -> dict:
    """The values for the search queries."""
    # every word must be there, and the last may be half typed
    # quoting keeps words like OR from being read as operators
    match = " ".join(f'"{word}"' for word in words) + "*"
    return {
        "match": match,
        "title_or_author": f"{{title authors}} : ({match})",
        "language": language or None,
    }


def _to_book(
    book_id, title, synopsis, publication, downloads, has_epub, has_txt,
    languages, authors, subjects, bookshelves,
) -> Book:  # fmt: skip
    return Book(
        id=book_id,
        title=title,
        synopsis=synopsis,
        publication=publication,
        downloads=downloads,
        languages=tuple(json.loads(languages)),
        authors=tuple(_to_author(*author) for author in json.loads(authors)),
        subjects=tuple(json.loads(subjects)),
        bookshelves=tuple(json.loads(bookshelves)),
        download_links=download_links(book_id, has_epub, has_txt),
    )


def _to_author(author_id, name, birth_year, death_year, aliases) -> Author:
    return Author(author_id, name, birth_year, death_year, tuple(aliases))
