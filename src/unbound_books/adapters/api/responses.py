"""What the API answers with, and how it is made from the domain."""

from typing import Self

from pydantic import BaseModel

from unbound_books.core.domain.book import Author, Book, BookList
from unbound_books.core.domain.page import Page


class AuthorResponse(BaseModel):
    id: int
    name: str
    birth_year: int | None
    death_year: int | None

    @classmethod
    def from_author(cls, author: Author) -> Self:
        return cls(
            id=author.id,
            name=author.name,
            birth_year=author.birth_year,
            death_year=author.death_year,
        )


class BookSummary(BaseModel):
    id: int
    title: str
    publication: str | None
    authors: list[AuthorResponse]
    languages: list[str]
    downloads: int
    genres: list[str]
    download_links: dict[str, str]

    @classmethod
    def from_book(cls, book: Book, **more) -> Self:
        """`more` is what a fuller response adds."""
        return cls(
            id=book.id,
            title=book.title,
            publication=book.publication,
            authors=[AuthorResponse.from_author(author) for author in book.authors],
            languages=book.languages,
            downloads=book.downloads,
            genres=book.genres,
            download_links={link.format: link.url for link in book.download_links},
            **more,
        )


class BookResponse(BookSummary):
    synopsis: str | None
    subjects: list[str]

    @classmethod
    def from_book(cls, book: Book) -> Self:
        return super().from_book(book, synopsis=book.synopsis, subjects=book.subjects)


class SearchResponse(BaseModel):
    results: list[BookSummary]
    total: int
    page: int
    page_size: int

    @classmethod
    def from_books(cls, found: BookList, page: Page) -> Self:
        return cls(
            results=[BookSummary.from_book(book) for book in found.books],
            total=found.total,
            page=page.number,
            page_size=page.size,
        )
