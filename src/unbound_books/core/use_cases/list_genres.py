from unbound_books.core.ports import BookCatalog


class ListGenres:
    def __init__(self, catalog: BookCatalog):
        self._catalog = catalog

    def execute(self) -> tuple[str, ...]:
        return self._catalog.genres()
