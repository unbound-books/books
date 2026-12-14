from dataclasses import dataclass

from .page import Page


@dataclass(frozen=True)
class BrowseQuery:
    """The books to look through, with no words to match."""

    page: Page = Page()
    language: str | None = None
    genre: str | None = None
