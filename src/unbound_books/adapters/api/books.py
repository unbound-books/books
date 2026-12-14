from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse

from unbound_books.adapters.api.responses import BookResponse, SearchResponse
from unbound_books.core.domain.browse import BrowseQuery
from unbound_books.core.domain.errors import BookNotFound, InvalidRequest
from unbound_books.core.domain.page import Page
from unbound_books.core.domain.search import SearchQuery, SearchText
from unbound_books.core.use_cases.browse_books import BrowseBooks
from unbound_books.core.use_cases.get_book import GetBook
from unbound_books.core.use_cases.list_genres import ListGenres
from unbound_books.core.use_cases.search_books import SearchBooks


def _require_books(is_ready: Callable[[], bool]):
    def require_books() -> None:
        if not is_ready():
            raise HTTPException(503, "The catalog is still loading", {"Retry-After": "30"})

    return Depends(require_books)


def genres_router(
    list_genres: ListGenres, is_ready: Callable[[], bool] = lambda: True
) -> APIRouter:
    router = APIRouter(tags=["genres"], dependencies=[_require_books(is_ready)])

    @router.get("/genres")
    def genres() -> list[str]:
        return list(list_genres.execute())

    return router


def books_router(
    search_books: SearchBooks,
    browse_books: BrowseBooks,
    get_book: GetBook,
    is_ready: Callable[[], bool] = lambda: True,
) -> APIRouter:
    router = APIRouter(
        prefix="/books", tags=["books"], dependencies=[_require_books(is_ready)]
    )

    # plain functions, so that FastAPI runs the blocking work in a thread pool
    @router.get("")
    def search(
        q: str | None = None,
        language: str | None = None,
        genre: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> SearchResponse:
        window = Page(page, page_size)
        if q is None:
            result = browse_books.execute(BrowseQuery(window, language, genre))
        else:
            query = SearchQuery(SearchText(q), window, language, genre)
            result = search_books.execute(query)
        return SearchResponse.from_books(result, window)

    @router.get("/{book_id}")
    def get(book_id: Annotated[int, Path(ge=1, lt=2**63)]) -> BookResponse:
        book = get_book.execute(book_id)
        return BookResponse.from_book(book)

    return router


def add_error_handlers(app: FastAPI) -> None:
    """Turns what can go wrong in the core into HTTP responses."""

    def handler(status: int):
        async def respond(request: Request, error: Exception) -> JSONResponse:
            return JSONResponse({"detail": str(error)}, status)

        return respond

    app.add_exception_handler(BookNotFound, handler(404))
    app.add_exception_handler(InvalidRequest, handler(422))
