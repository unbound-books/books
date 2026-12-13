import asyncio
from contextlib import asynccontextmanager
from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI

from adapters.api.health import health_router
from adapters.catalog.import_job import ImportJob
from adapters.catalog.pipeline import ARCHIVE_URL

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
    return app


app = create_app()
