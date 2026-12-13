"""Writes book records into the SQLite catalog."""

import json
import logging
import sqlite3
from collections.abc import Callable, Iterable
from pathlib import Path

from .errors import ImportCancelled
from .parse import BookRecord

logger = logging.getLogger(__name__)

SCHEMA = Path(__file__).parent.parent / "schema.sql"
PUBLIC_DOMAIN = "Public domain in the USA."
PROGRESS_EVERY = 500


def connect(database: Path) -> sqlite3.Connection:
    """Open the database, creating it and its tables if needed."""
    database.parent.mkdir(parents=True, exist_ok=True)
    # transactions are opened and closed explicitly
    connection = sqlite3.connect(database, isolation_level=None)
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA.read_text())
    return connection


def is_populated(connection: sqlite3.Connection) -> bool:
    return connection.execute("SELECT 1 FROM books LIMIT 1").fetchone() is not None


def is_eligible(book: BookRecord) -> bool:
    return (
        book.rights == PUBLIC_DOMAIN and book.kind == "Text" and "en" in book.languages
    )


def load(
    connection: sqlite3.Connection,
    books: Iterable[BookRecord],
    should_stop: Callable[[], bool] = lambda: False,
    on_progress: Callable[[int], None] = lambda count: None,
) -> int:
    """Insert the eligible books in one transaction. Returns how many."""
    count = 0
    connection.execute("BEGIN IMMEDIATE")
    try:
        for book in books:
            if should_stop():
                raise ImportCancelled
            if not is_eligible(book):
                continue
            _insert(connection, book)
            count += 1
            if count % PROGRESS_EVERY == 0:
                on_progress(count)
        if count == 0:
            raise ValueError("The archive has no eligible books")
        connection.execute("COMMIT")
    except BaseException:
        connection.execute("ROLLBACK")
        raise
    on_progress(count)
    logger.info("Imported %d books", count)
    return count


def _insert(connection: sqlite3.Connection, book: BookRecord) -> None:
    connection.execute(
        "INSERT INTO books"
        " (id, title, synopsis, publication, downloads, has_epub, has_txt)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            book.id,
            book.title,
            book.synopsis,
            book.publication,
            book.downloads,
            book.has_epub,
            book.has_txt,
        ),
    )

    for author in book.authors:
        connection.execute(
            "INSERT OR IGNORE INTO authors VALUES (?, ?, ?, ?, ?)",
            (
                author.id,
                author.name,
                author.birth_year,
                author.death_year,
                json.dumps(author.aliases, ensure_ascii=False),
            ),
        )
        connection.execute(
            "INSERT OR IGNORE INTO book_authors VALUES (?, ?)", (book.id, author.id)
        )

    for kind, names in (("subject", book.subjects), ("bookshelf", book.bookshelves)):
        for name in names:
            connection.execute(
                "INSERT OR IGNORE INTO subjects (name, kind) VALUES (?, ?)",
                (name, kind),
            )
            connection.execute(
                "INSERT INTO book_subjects"
                " SELECT ?, id FROM subjects WHERE name = ? AND kind = ?",
                (book.id, name, kind),
            )

    connection.executemany(
        "INSERT INTO book_languages VALUES (?, ?)",
        [(book.id, language) for language in book.languages],
    )

    author_names = [n for a in book.authors for n in (a.name, *a.aliases)]
    connection.execute(
        "INSERT INTO books_fts (rowid, title, authors, subjects) VALUES (?, ?, ?, ?)",
        (
            book.id,
            book.title,
            "\n".join(author_names),
            "\n".join(book.subjects + book.bookshelves),
        ),
    )
