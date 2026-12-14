from dataclasses import dataclass
from enum import StrEnum


class Format(StrEnum):
    EPUB = "epub"
    TXT = "txt"


@dataclass(frozen=True)
class Author:
    id: int
    name: str
    birth_year: int | None = None
    death_year: int | None = None
    aliases: tuple[str, ...] = ()


@dataclass(frozen=True)
class DownloadLink:
    format: Format
    url: str


@dataclass(frozen=True)
class Book:
    id: int
    title: str
    synopsis: str | None
    # the printing it was copied from, which tells editions apart
    publication: str | None
    downloads: int
    languages: tuple[str, ...]
    authors: tuple[Author, ...]
    subjects: tuple[str, ...]
    genres: tuple[str, ...]
    download_links: tuple[DownloadLink, ...]


@dataclass(frozen=True)
class BookList:
    """Some of the books that were asked for."""

    books: tuple[Book, ...]
    total: int
