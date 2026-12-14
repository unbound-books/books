import pytest

from unbound_books.core.domain.browse import BrowseQuery
from unbound_books.core.domain.errors import BookNotFound, InvalidRequest
from unbound_books.core.domain.page import Page
from unbound_books.core.domain.search import SearchQuery, SearchText
from unbound_books.core.use_cases.browse_books import BrowseBooks
from unbound_books.core.use_cases.get_book import GetBook
from unbound_books.core.use_cases.search_books import SearchBooks
from tests.books import FRANKENSTEIN, to_book
from tests.in_memory_book_catalog import InMemoryBookCatalog
from tests.in_memory_spell_checker import InMemorySpellChecker

CATALOG = InMemoryBookCatalog(to_book(FRANKENSTEIN))


def test_gets_a_book():
    assert GetBook(CATALOG).execute(84) == to_book(FRANKENSTEIN)


def test_an_unknown_book_is_an_error():
    with pytest.raises(BookNotFound):
        GetBook(CATALOG).execute(999)


def search(text, suggestions=None):
    search_books = SearchBooks(CATALOG, InMemorySpellChecker(suggestions))
    return search_books.execute(SearchQuery(SearchText(text)))


def test_searches_the_catalog():
    assert search("frankenstein").books == (to_book(FRANKENSTEIN),)


def test_searches_again_with_the_suggestion():
    result = search("frankenstien", {"frankenstien": "frankenstein"})

    assert result.books == (to_book(FRANKENSTEIN),)


def test_ignores_suggestions_when_the_search_finds_something():
    result = search("frankenstein", {"frankenstein": "dracula"})

    assert result.books == (to_book(FRANKENSTEIN),)


@pytest.mark.parametrize("suggestions", [{}, {"dracla": "dracula"}])
def test_finds_nothing_when_no_suggestion_helps(suggestions):
    result = search("dracla", suggestions)

    assert result.total == 0


@pytest.mark.parametrize("text", ["  ", "a" * 201])
def test_rejects_search_text_we_do_not_accept(text):
    with pytest.raises(InvalidRequest):
        SearchText(text)


@pytest.mark.parametrize("page", [{"number": 0}, {"size": 101}])
def test_rejects_pages_we_do_not_offer(page):
    with pytest.raises(InvalidRequest):
        Page(**page)


def test_a_page_knows_where_it_starts():
    assert Page(number=3, size=20).offset == 40


def test_browses_the_catalog():
    result = BrowseBooks(CATALOG).execute(BrowseQuery())

    assert result.books == (to_book(FRANKENSTEIN),)
