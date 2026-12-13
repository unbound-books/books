import asyncio
from contextlib import asynccontextmanager
from dataclasses import asdict
from functools import partial
from pathlib import Path

from fastapi import FastAPI

from unbound_books.adapters.api.books import add_error_handlers, books_router
from unbound_books.adapters.api.health import health_router
from unbound_books.adapters.catalog.catalog import SqliteBookCatalog
from unbound_books.adapters.catalog.import_job import ImportJob, ImportState
from unbound_books.adapters.catalog.pipeline import ARCHIVE_URL
from unbound_books.adapters.catalog.spelling import SymSpellChecker, read_vocabulary
from unbound_books.adapters.catalog.sqlite_client import SqliteClient
from unbound_books.core.use_cases.get_book import GetBook
from unbound_books.core.use_cases.search_books import SearchBooks

DATA = Path("data")


def create_app(
    database: Path = DATA / "books.db",
    archive: Path = DATA / "rdf-files.tar.bz2",
    archive_url: str = ARCHIVE_URL,
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.import_job = job = ImportJob(database, archive, archive_url)
        task = asyncio.create_task(asyncio.to_thread(job.run))
        try:
            yield
        finally:
            job.stop()
            await task

    app = FastAPI(title="Unbound Books", lifespan=lifespan)
    app.include_router(health_router(lambda: asdict(app.state.import_job.status)))

    client = SqliteClient(database)
    catalog = SqliteBookCatalog(client)
    spell_checker = SymSpellChecker(partial(read_vocabulary, client))
    app.include_router(
        books_router(
            SearchBooks(catalog, spell_checker),
            GetBook(catalog),
            is_ready=lambda: app.state.import_job.status.state == ImportState.READY,
        )
    )
    add_error_handlers(app)
    return app


app = create_app()
