import json

from unbound_books.core.domain.book import Author, Book, BookList
from unbound_books.core.domain.browse import BrowseQuery
from unbound_books.core.domain.page import Page
from unbound_books.core.domain.search import SearchQuery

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

    def genres(self) -> tuple[str, ...]:
        rows = self._client.query(queries.GENRES)
        return tuple(name for (name,) in rows)

    def search(self, query: SearchQuery) -> BookList:
        words = split_words(query.text.value)
        if not words:
            return BookList(books=(), total=0)

        return self._page_of(
            "books_fts",
            queries.MATCHING,
            queries.PAGE_OF_MATCHING_IDS,
            _filters(query) | _matching(words),
            query.page,
        )

    def browse(self, query: BrowseQuery) -> BookList:
        return self._page_of(
            "books b",
            queries.EVERY,
            queries.PAGE_OF_ALL_IDS,
            _filters(query),
            query.page,
        )

    def _page_of(
        self,
        table: str,
        where: str,
        ids_sql: str,
        parameters: dict,
        page: Page,
    ) -> BookList:
        total = self._client.count(table, where, parameters)
        window = {"limit": page.size, "offset": page.offset}
        rows = self._client.query(ids_sql, parameters | window)
        ids = [book_id for (book_id,) in rows]

        return BookList(self._load_books(ids), total)

    def _load_books(self, ids: list[int]) -> tuple[Book, ...]:
        """The books with these ids, in the same order. Unknown ids are left out."""
        rows = self._client.query_in(queries.BOOKS, ids)
        books = {book.id: book for book in (_to_book(*row) for row in rows)}
        return tuple(books[book_id] for book_id in ids if book_id in books)


def _filters(query: SearchQuery | BrowseQuery) -> dict:
    return {
        "language": query.language or None,
        "genre": query.genre or None,
    }


def _matching(words: list[str]) -> dict:
    """The values that say which words to look for."""
    # every word must be there, and the last may be half typed
    # quoting keeps words like OR from being read as operators
    match = " ".join(f'"{word}"' for word in words) + "*"
    return {"match": match, "title_or_author": f"{{title authors}} : ({match})"}


def _to_book(
    book_id, title, synopsis, publication, downloads, has_epub, has_txt,
    languages, authors, subjects, genres,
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
        genres=tuple(json.loads(genres)),
        download_links=download_links(book_id, has_epub, has_txt),
    )


def _to_author(author_id, name, birth_year, death_year, aliases) -> Author:
    return Author(author_id, name, birth_year, death_year, tuple(aliases))
