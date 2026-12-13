import time

from fastapi.testclient import TestClient

from unbound_books.main import create_app
from tests.archives import FRANKENSTEIN, make_archive


def test_imports_in_the_background_after_startup(tmp_path):
    source = make_archive(tmp_path / "source.tar.bz2", FRANKENSTEIN)
    app = create_app(tmp_path / "books.db", tmp_path / "rdf.tar.bz2", source.as_uri())

    with TestClient(app) as client:
        deadline = time.monotonic() + 5
        while (state := client.get("/health").json()["import"])["state"] != "ready":
            assert time.monotonic() < deadline, state
            time.sleep(0.01)

        book = client.get("/books/84").json()
        found = client.get("/books", params={"q": "shelley"}).json()

    assert state["books_processed"] == 1
    assert book["title"].startswith("Frankenstein")
    assert found["total"] == 1
