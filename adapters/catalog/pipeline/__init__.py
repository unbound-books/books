"""Fills the catalog database from the Project Gutenberg RDF archive."""

from collections.abc import Callable
from contextlib import closing
from pathlib import Path

from .download import download
from .load import connect, is_populated, load
from .parse import read_archive

# gutenberg.org blocks robots, but publishes this feed for programs to fetch.
# Book files must come from a mirror instead.
ARCHIVE_URL = "https://www.gutenberg.org/cache/epub/feeds/rdf-files.tar.bz2"


def run_pipeline(
    database: Path,
    archive: Path,
    url: str = ARCHIVE_URL,
    should_stop: Callable[[], bool] = lambda: False,
    on_progress: Callable[[int], None] = lambda count: None,
    on_downloaded: Callable[[], None] = lambda: None,
) -> int:
    """Import the catalog unless there is one already. Returns the books added."""
    with closing(connect(database)) as connection:
        if is_populated(connection):
            return 0
        download(url, archive, should_stop)
        on_downloaded()
        return load(connection, read_archive(archive), should_stop, on_progress)
