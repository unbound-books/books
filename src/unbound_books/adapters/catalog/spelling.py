"""Suggests, for misspelled words, the closest words that our books use."""

import unicodedata
from bisect import bisect_left
from collections.abc import Callable
from functools import cached_property

from symspellpy import SymSpell, Verbosity

from unbound_books.core.domain.search import MAX_TEXT_LENGTH, SearchText

from . import queries
from .sqlite_client import SqliteClient
from .words import split_words

MIN_LENGTH = 4


def read_vocabulary(client: SqliteClient) -> dict[str, int]:
    """Every indexed word, with the number of books that use it."""
    return dict(client.query(queries.VOCABULARY))


class SymSpellChecker:
    def __init__(self, load_words: Callable[[], dict[str, int]]):
        """`load_words` gives each known word with how often it appears."""
        self._load_words = load_words

    def suggest(self, text: SearchText) -> SearchText | None:
        words = split_words(text.value)
        suggested = [
            self._closest(word, is_last=position == len(words) - 1)
            for position, word in enumerate(words)
        ]
        value = " ".join(suggested)
        # longer words could take it past what we accept
        if suggested == words or len(value) > MAX_TEXT_LENGTH:
            return None
        return SearchText(value)

    # built on first use, as there are no words before the import finishes
    @cached_property
    def _index(self) -> SymSpell:
        index = SymSpell(max_dictionary_edit_distance=2)
        for word, count in self._load_words().items():
            index.create_dictionary_entry(word, count)
        return index

    @cached_property
    def _sorted_words(self) -> list[str]:
        return sorted(self._index.words)

    def _closest(self, word: str, is_last: bool) -> str:
        plain = _plain(word)
        if len(plain) < MIN_LENGTH or plain in self._index.words:
            return word
        # the last word may still be only half typed
        if is_last and self._starts_a_word(plain):
            return word

        # the fewest mistakes first, then the most common word
        matches = self._index.lookup(
            plain, Verbosity.TOP, max_edit_distance=1 if len(plain) < 7 else 2
        )
        return matches[0].term if matches else word

    def _starts_a_word(self, prefix: str) -> bool:
        words = self._sorted_words
        position = bisect_left(words, prefix)
        return position < len(words) and words[position].startswith(prefix)


def _plain(word: str) -> str:
    """Lower case without accents, as the full-text index stores words."""
    decomposed = unicodedata.normalize("NFKD", word.lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c))
