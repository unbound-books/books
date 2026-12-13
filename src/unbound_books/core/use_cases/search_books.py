from unbound_books.core.domain.search import SearchQuery, SearchResult
from unbound_books.core.ports import BookCatalog, SpellChecker


class SearchBooks:
    def __init__(self, catalog: BookCatalog, spell_checker: SpellChecker):
        self._catalog = catalog
        self._spell_checker = spell_checker

    def execute(self, query: SearchQuery) -> SearchResult:
        result = self._catalog.search(query)
        if result.total:
            return result

        suggestion = self._spell_checker.suggest(query.text)
        if suggestion is None:
            return result

        return self._catalog.search(query.with_text(suggestion))
