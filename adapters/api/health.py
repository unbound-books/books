from collections.abc import Callable
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field


class ImportProgress(BaseModel):
    state: Literal["downloading", "importing", "ready", "failed"]
    books_processed: int
    error: str | None = None


class Health(BaseModel):
    status: Literal["ok"] = "ok"
    # "import" is a reserved word in Python
    catalog_import: ImportProgress = Field(serialization_alias="import")


def health_router(read_import: Callable[[], dict]) -> APIRouter:
    router = APIRouter()

    @router.get("/health")
    async def health() -> Health:
        """Answers 200 during the import too, as the server itself is fine."""
        return Health(catalog_import=ImportProgress(**read_import()))

    return router
