import sqlite3
from pathlib import Path

import pytest

from unbound_books.adapters.catalog.pipeline import run_pipeline
from unbound_books.adapters.catalog.pipeline.errors import ImportCancelled
from tests.archives import FRANKENSTEIN, make_archive, variant

def query(database: Path, sql: str) -> list[tuple]:
    connection = sqlite3.connect(database)
    try:
        return connection.execute(sql).fetchall()
    finally:
        connection.close()


@pytest.fixture
def database(tmp_path: Path) -> Path:
    return tmp_path / "books.db"


def test_imports_books_with_their_relations(tmp_path, database):
    archive = make_archive(tmp_path / "rdf.tar.bz2", FRANKENSTEIN, variant(85))

    assert run_pipeline(database, archive) == 2

    assert query(database, "SELECT id FROM books ORDER BY id") == [(84,), (85,)]
    assert query(database, "SELECT count(*) FROM authors") == [(1,)]
    assert query(database, "SELECT count(*) FROM book_authors") == [(2,)]
    assert query(database, "SELECT language FROM book_languages") == [("en",)] * 2
    match = "SELECT rowid FROM books_fts WHERE books_fts MATCH 'shelley gothic'"
    assert query(database, match) == [(84,), (85,)]


def test_leaves_out_ineligible_and_broken_records(tmp_path, database):
    archive = make_archive(
        tmp_path / "rdf.tar.bz2",
        FRANKENSTEIN,
        variant(1, b">en</rdf:value>", b">fr</rdf:value>"),
        variant(2, b"Public domain in the USA.", b"Copyrighted."),
        variant(3, b">Text</rdf:value>", b">Sound</rdf:value>"),
        b"not xml",
    )

    assert run_pipeline(database, archive) == 1
    assert query(database, "SELECT id FROM books") == [(84,)]


def test_a_stopped_import_leaves_nothing(tmp_path, database):
    archive = make_archive(tmp_path / "rdf.tar.bz2", FRANKENSTEIN, variant(85))
    answers = iter([False, True])

    with pytest.raises(ImportCancelled):
        run_pipeline(database, archive, should_stop=lambda: next(answers))

    assert query(database, "SELECT count(*) FROM books") == [(0,)]
    assert query(database, "SELECT count(*) FROM books_fts") == [(0,)]


def test_does_nothing_when_already_populated(tmp_path, database):
    archive = make_archive(tmp_path / "rdf.tar.bz2", FRANKENSTEIN)
    run_pipeline(database, archive)

    assert run_pipeline(database, tmp_path / "missing", url="file:///nope") == 0


def test_downloads_the_archive_when_missing(tmp_path, database):
    source = make_archive(tmp_path / "source.tar.bz2", FRANKENSTEIN)
    archive = tmp_path / "data" / "rdf.tar.bz2"

    assert run_pipeline(database, archive, url=source.as_uri()) == 1
    assert archive.read_bytes() == source.read_bytes()
