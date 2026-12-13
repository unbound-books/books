from fastapi import FastAPI
from fastapi.testclient import TestClient

from unbound_books.adapters.api.books import add_error_handlers, books_router
from unbound_books.core.use_cases.get_book import GetBook
from unbound_books.core.use_cases.search_books import SearchBooks
from tests.books import FRANKENSTEIN, to_book
from tests.in_memory_book_catalog import InMemoryBookCatalog
from tests.in_memory_spell_checker import InMemorySpellChecker


FOLDER = "https://gutenberg.pglaf.org/cache/epub/84"
LINKS = {"epub": f"{FOLDER}/pg84-images-3.epub", "txt": f"{FOLDER}/pg84.txt"}


def client(ready: bool = True) -> TestClient:
    catalog = InMemoryBookCatalog(to_book(FRANKENSTEIN))
    app = FastAPI()
    search_books = SearchBooks(catalog, InMemorySpellChecker())
    router = books_router(search_books, GetBook(catalog), lambda: ready)
    app.include_router(router)
    add_error_handlers(app)
    return TestClient(app)


def test_searches():
    body = client().get("/books", params={"q": "frankenstein"}).json()

    assert body["total"] == 1
    assert [book["id"] for book in body["results"]] == [84]
    assert body["results"][0]["download_links"] == LINKS
    assert (body["page"], body["page_size"]) == (1, 20)


def test_gets_a_book():
    body = client().get("/books/84").json()

    assert body["title"] == "Frankenstein; or, The modern Prometheus"
    assert body["authors"][0]["name"] == "Shelley, Mary Wollstonecraft"
    assert body["download_links"] == LINKS


def test_an_unknown_book_is_404():
    assert client().get("/books/999").status_code == 404


def test_bad_requests_are_422():
    api = client()

    for url in ("/books", "/books?q=%20", "/books?q=a&page=0", "/books/abc"):
        assert api.get(url).status_code == 422, url


def test_is_503_while_the_catalog_loads():
    api = client(ready=False)

    for url in ("/books?q=frankenstein", "/books/84"):
        response = api.get(url)
        assert response.status_code == 503, url
        assert response.headers["Retry-After"] == "30"
