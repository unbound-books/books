"""What every BookCatalog has to do."""

from contextlib import closing

import pytest

from unbound_books.adapters.catalog.catalog import SqliteBookCatalog
from unbound_books.adapters.catalog.pipeline.load import connect, load
from unbound_books.adapters.catalog.sqlite_client import SqliteClient
from unbound_books.core.domain.browse import BrowseQuery
from unbound_books.core.domain.page import Page
from unbound_books.core.domain.search import SearchQuery, SearchText
from tests.books import FRANKENSTEIN, SAMPLE, to_book
from tests.in_memory_book_catalog import InMemoryBookCatalog


@pytest.fixture(params=["in_memory", "sqlite"])
def make_catalog(request, tmp_path):
    def make():
        if request.param == "in_memory":
            return InMemoryBookCatalog(*map(to_book, SAMPLE))
        database = tmp_path / "books.db"
        with closing(connect(database)) as connection:
            load(connection, SAMPLE)
        return SqliteBookCatalog(SqliteClient(database))

    return make


def query(text, **options):
    return SearchQuery(SearchText(text), **options)


def ids(catalog, text, **options):
    return [book.id for book in catalog.search(query(text, **options)).books]


def test_gets_a_book_with_everything_about_it(make_catalog):
    assert make_catalog().get(84) == to_book(FRANKENSTEIN)


def test_an_unknown_id_gives_nothing(make_catalog):
    assert make_catalog().get(999) is None


def test_finds_by_title_author_and_subject(make_catalog):
    catalog = make_catalog()

    assert ids(catalog, "frankenstein") == [84]
    assert sorted(ids(catalog, "shelley")) == [84, 18247]
    assert ids(catalog, "gothic shelley") == [84]
    assert ids(catalog, "dracula") == []


def test_ignores_punctuation(make_catalog):
    catalog = make_catalog()

    assert ids(catalog, "jane, eyre!") == [1260]
    assert ids(catalog, '"gothic" (shelley)') == [84]
    assert ids(catalog, "frankenstein_prometheus") == [84]


def test_finds_nothing_without_any_word(make_catalog):
    assert ids(make_catalog(), "?!.") == []


def test_filters_by_language(make_catalog):
    assert ids(make_catalog(), "shelley", language="it") == [18247]


def test_pages_through_results(make_catalog):
    catalog = make_catalog()
    first = catalog.search(query("shelley", page=Page(size=1)))
    second = catalog.search(query("shelley", page=Page(2, 1)))

    assert (first.total, second.total) == (2, 2)
    assert {first.books[0].id, second.books[0].id} == {84, 18247}


def browse(catalog, **options):
    result = catalog.browse(BrowseQuery(**options))
    return [book.id for book in result.books], result.total


def test_browses_the_most_downloaded_first(make_catalog):
    assert browse(make_catalog()) == ([84, 1260, 18247], 3)


def test_keeps_to_a_genre(make_catalog):
    catalog = make_catalog()

    assert browse(catalog, genre="Horror") == ([84], 1)
    assert browse(catalog, genre="Gothic fiction") == ([], 0)
    assert ids(catalog, "shelley", genre="Horror") == [84]


def test_filters_and_pages_while_browsing(make_catalog):
    catalog = make_catalog()

    assert browse(catalog, language="it") == ([18247], 1)
    assert browse(catalog, page=Page(2, 1)) == ([1260], 3)


def test_lists_the_genres(make_catalog):
    assert make_catalog().genres() == ("Horror",)
