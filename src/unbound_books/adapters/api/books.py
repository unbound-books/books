from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from unbound_books.core.domain.book import Book
from unbound_books.core.domain.errors import BookNotFound, InvalidRequest
from unbound_books.core.domain.page import Page
from unbound_books.core.domain.search import SearchQuery, SearchText
from unbound_books.core.use_cases.get_book import GetBook
from unbound_books.core.use_cases.search_books import SearchBooks


class AuthorResponse(BaseModel):
    id: int
    name: str
    birth_year: int | None
    death_year: int | None


class BookSummary(BaseModel):
    id: int
    title: str
    publication: str | None
    authors: list[AuthorResponse]
    languages: list[str]
    downloads: int
    download_links: dict[str, str]


class BookResponse(BookSummary):
    synopsis: str | None
    subjects: list[str]
    bookshelves: list[str]


class SearchResponse(BaseModel):
    results: list[BookSummary]
    total: int
    page: int
    page_size: int


def _summary(book: Book) -> dict:
    return {
        "id": book.id,
        "title": book.title,
        "publication": book.publication,
        "authors": [
            AuthorResponse(
                id=a.id, name=a.name, birth_year=a.birth_year, death_year=a.death_year
            )
            for a in book.authors
        ],
        "languages": book.languages,
        "downloads": book.downloads,
        "download_links": {link.format: link.url for link in book.download_links},
    }


def books_router(
    search_books: SearchBooks,
    get_book: GetBook,
    is_ready: Callable[[], bool] = lambda: True,
) -> APIRouter:
    def require_books() -> None:
        if not is_ready():
            raise HTTPException(503, "The catalog is still loading", {"Retry-After": "30"})

    router = APIRouter(
        prefix="/books", tags=["books"], dependencies=[Depends(require_books)]
    )

    # plain functions, so that FastAPI runs the blocking work in a thread pool
    @router.get("")
    def search(
        q: str, language: str | None = None, page: int = 1, page_size: int = 20
    ) -> SearchResponse:
        result = search_books.execute(
            SearchQuery(SearchText(q), Page(page, page_size), language)
        )
        return SearchResponse(
            results=[BookSummary(**_summary(book)) for book in result.books],
            total=result.total,
            page=page,
            page_size=page_size,
        )

    @router.get("/{book_id}")
    def get(book_id: Annotated[int, Path(ge=1, lt=2**63)]) -> BookResponse:
        book = get_book.execute(book_id)
        return BookResponse(
            **_summary(book),
            synopsis=book.synopsis,
            subjects=book.subjects,
            bookshelves=book.bookshelves,
        )

    return router


def add_error_handlers(app: FastAPI) -> None:
    """Turns what can go wrong in the core into HTTP responses."""

    def handler(status: int):
        async def respond(request: Request, error: Exception) -> JSONResponse:
            return JSONResponse({"detail": str(error)}, status)

        return respond

    app.add_exception_handler(BookNotFound, handler(404))
    app.add_exception_handler(InvalidRequest, handler(422))
