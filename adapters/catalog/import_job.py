"""Runs the pipeline and keeps track of how far it got."""

import logging
import threading
from contextlib import closing
from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import Path

from .pipeline import ARCHIVE_URL, run_pipeline
from .pipeline.errors import ImportCancelled
from .pipeline.load import connect, is_populated

logger = logging.getLogger(__name__)


class ImportState(StrEnum):
    DOWNLOADING = "downloading"
    IMPORTING = "importing"
    READY = "ready"
    FAILED = "failed"


@dataclass(frozen=True)
class ImportStatus:
    state: ImportState
    books_processed: int = 0
    error: str | None = None


class ImportJob:
    """One import. The status lives in memory, the database is what lasts."""

    def __init__(self, database: Path, archive: Path, url: str = ARCHIVE_URL):
        self._database = database
        self._archive = archive
        self._url = url
        self._stop = threading.Event()
        with closing(connect(database)) as connection:
            populated = is_populated(connection)
        state = ImportState.READY if populated else ImportState.DOWNLOADING
        # replaced as a whole, so other threads never see half an update
        self.status = ImportStatus(state)

    def run(self) -> None:
        """Blocks until the import ends, so call it from its own thread."""
        if self.status.state == ImportState.READY:
            return
        try:
            run_pipeline(
                self._database,
                self._archive,
                self._url,
                should_stop=self._stop.is_set,
                on_downloaded=lambda: self._update(state=ImportState.IMPORTING),
                on_progress=lambda count: self._update(books_processed=count),
            )
        except ImportCancelled:
            logger.info("Import stopped, it will start again next time")
        except Exception as error:
            logger.exception("Import failed")
            # the details stay in the log, as clients can read this
            self._update(state=ImportState.FAILED, error=type(error).__name__)
        else:
            self._update(state=ImportState.READY)

    def stop(self) -> None:
        self._stop.set()

    def _update(self, **changes) -> None:
        self.status = replace(self.status, **changes)
