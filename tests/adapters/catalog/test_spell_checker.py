from contextlib import closing
from functools import partial

import pytest

from unbound_books.adapters.catalog.pipeline.load import connect, load
from unbound_books.adapters.catalog.spelling import SymSpellChecker, read_vocabulary
from unbound_books.adapters.catalog.sqlite_client import SqliteClient
from unbound_books.core.domain.search import SearchText
from tests.books import SAMPLE
from tests.in_memory_spell_checker import InMemorySpellChecker


def sym_spell_checker(tmp_path):
    database = tmp_path / "books.db"
    with closing(connect(database)) as connection:
        load(connection, SAMPLE)
    return SymSpellChecker(partial(read_vocabulary, SqliteClient(database)))


@pytest.fixture(params=["in_memory", "symspell"])
def spell_checker(request, tmp_path):
    if request.param == "in_memory":
        return InMemorySpellChecker({"frankenstien": "frankenstein"})
    return sym_spell_checker(tmp_path)


def test_suggests_for_a_typo(spell_checker):
    suggestion = spell_checker.suggest(SearchText("frankenstien"))

    assert suggestion == SearchText("frankenstein")


def test_has_no_suggestion_for_a_known_word(spell_checker):
    assert spell_checker.suggest(SearchText("frankenstein")) is None


@pytest.mark.parametrize(
    "text, expected", [("jane eyer", "jane eyre"), ("Shelly", "shelley")]
)
def test_suggests_for_each_word(tmp_path, text, expected):
    suggestion = sym_spell_checker(tmp_path).suggest(SearchText(text))

    assert suggestion == SearchText(expected)


@pytest.mark.parametrize("text", ["xylophone", "jane ey", "?!"])
def test_has_no_suggestion_when_it_cannot_or_should_not(tmp_path, text):
    assert sym_spell_checker(tmp_path).suggest(SearchText(text)) is None
