from contextlib import closing

import pytest

from unbound_books.adapters.catalog.catalog import SqliteBookCatalog
from unbound_books.adapters.catalog.pipeline.load import connect, load
from unbound_books.adapters.catalog.sqlite_client import SqliteClient
from unbound_books.core.domain.search import SearchQuery, SearchText
from tests.books import SAMPLE, record


@pytest.fixture
def catalog(tmp_path):
    database = tmp_path / "books.db"
    about = record(1, "A study of novels", subjects=("Frankenstein",), downloads=9000)
    with closing(connect(database)) as connection:
        load(connection, (*SAMPLE, about))
    return SqliteBookCatalog(SqliteClient(database))


def search(catalog, text):
    result = catalog.search(SearchQuery(SearchText(text)))
    return [book.id for book in result.books]


def test_ignores_accents(catalog):
    assert search(catalog, "bronte") == [1260]


def test_completes_the_last_word(catalog):
    assert search(catalog, "jane ey") == [1260]


def test_ranks_by_popularity_among_title_and_author_matches(catalog):
    assert search(catalog, "shelley") == [84, 18247]


def test_ranks_a_title_match_above_a_popular_subject_match(catalog):
    assert search(catalog, "frankenstein") == [84, 1]


@pytest.mark.parametrize("text", ['"', "AND OR NOT", "a*b", "(jane", "title:x", "!!!"])
def test_takes_search_syntax_as_plain_words(catalog, text):
    catalog.search(SearchQuery(SearchText(text)))
