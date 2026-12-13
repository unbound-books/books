import sqlite3
import threading
from collections.abc import Mapping, Sequence
from pathlib import Path


class SqliteClient:
    """Read-only queries, with a connection for each thread that asks."""

    def __init__(self, database: Path):
        self._database = database
        self._local = threading.local()

    def query(self, sql: str, parameters: Sequence | Mapping = ()) -> list[tuple]:
        # fetching everything leaves no read open between queries
        return self._connection().execute(sql, parameters).fetchall()

    def query_in(self, sql: str, values: Sequence) -> list[tuple]:
        """Puts one placeholder in `{}` for each value, for `IN ({})`."""
        marks = ", ".join("?" * len(values))
        return self.query(sql.format(marks), values)

    def count(self, table: str, where: str, parameters: Sequence | Mapping = ()) -> int:
        """`table` and `where` are SQL, so user input only goes in `parameters`."""
        return self.query(f"SELECT count(*) FROM {table} {where}", parameters)[0][0]

    def _connection(self) -> sqlite3.Connection:
        if not hasattr(self._local, "connection"):
            connection = sqlite3.connect(self._database)
            connection.execute("PRAGMA query_only = ON")
            self._local.connection = connection
        return self._local.connection
