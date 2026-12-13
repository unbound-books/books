from unbound_books.core.domain.book import Book
from unbound_books.core.domain.errors import BookNotFound
from unbound_books.core.ports import BookCatalog


class GetBook:
    def __init__(self, catalog: BookCatalog):
        self._catalog = catalog

    def execute(self, book_id: int) -> Book:
        book = self._catalog.get(book_id)
        if book is None:
            raise BookNotFound(book_id)
        return book
