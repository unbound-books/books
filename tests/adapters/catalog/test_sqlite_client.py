import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest

from unbound_books.adapters.catalog.sqlite_client import SqliteClient


@pytest.fixture
def client(tmp_path):
    database = tmp_path / "numbers.db"
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("CREATE TABLE numbers (n INTEGER)")
        connection.execute("INSERT INTO numbers VALUES (1)")
    return SqliteClient(database)


def test_answers_on_any_thread(client):
    sql = "SELECT n FROM numbers"
    assert client.query(sql) == [(1,)]

    with ThreadPoolExecutor(max_workers=1) as other_thread:
        assert other_thread.submit(client.query, sql).result() == [(1,)]


def test_takes_a_list_of_values(client):
    sql = "SELECT n FROM numbers WHERE n IN ({})"

    assert client.query_in(sql, [1, 2, 3]) == [(1,)]
    assert client.query_in(sql, []) == []


def test_counts_the_rows_that_match(client):
    assert client.count("numbers", "WHERE n = ?", [1]) == 1
    assert client.count("numbers", "WHERE n = ?", [2]) == 0


def test_cannot_write(client):
    with pytest.raises(sqlite3.OperationalError):
        client.query("DELETE FROM numbers")
