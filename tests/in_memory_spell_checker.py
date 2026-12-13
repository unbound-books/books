from unbound_books.core.domain.search import SearchText


class InMemorySpellChecker:
    def __init__(self, suggestions: dict[str, str] | None = None):
        self._suggestions = suggestions or {}

    def suggest(self, text: SearchText) -> SearchText | None:
        suggestion = self._suggestions.get(text.value)
        return SearchText(suggestion) if suggestion else None
