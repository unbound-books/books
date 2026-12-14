from unbound_books.core.domain.book import BookList
from unbound_books.core.domain.browse import BrowseQuery
from unbound_books.core.ports import BookCatalog


class BrowseBooks:
    def __init__(self, catalog: BookCatalog):
        self._catalog = catalog

    def execute(self, query: BrowseQuery) -> BookList:
        return self._catalog.browse(query)
