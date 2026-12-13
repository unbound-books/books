"""Sample books, both as the pipeline reads them and as the core sees them."""

from unbound_books.adapters.catalog.pipeline.parse import AuthorRecord, BookRecord
from unbound_books.core.domain.book import Author, Book, DownloadLink, Format

SHELLEY = AuthorRecord(
    61, "Shelley, Mary Wollstonecraft", 1797, 1851, ("Shelley, Mary W.",)
)
BRONTE = AuthorRecord(408, "Brontë, Charlotte", 1816, 1855, ())


def record(book_id: int, title: str, **changes) -> BookRecord:
    values = dict(
        synopsis=None,
        publication=None,
        downloads=100,
        rights="Public domain in the USA.",
        kind="Text",
        languages=("en",),
        authors=(),
        subjects=(),
        bookshelves=(),
        has_epub=True,
        has_txt=True,
    )
    return BookRecord(id=book_id, title=title, **values | changes)


def _links(source: BookRecord) -> tuple[DownloadLink, ...]:
    folder = f"https://gutenberg.pglaf.org/cache/epub/{source.id}"
    epub = DownloadLink(Format.EPUB, f"{folder}/pg{source.id}-images-3.epub")
    txt = DownloadLink(Format.TXT, f"{folder}/pg{source.id}.txt")
    present = ((epub, source.has_epub), (txt, source.has_txt))
    return tuple(link for link, has_file in present if has_file)


def to_book(source: BookRecord) -> Book:
    return Book(
        id=source.id,
        title=source.title,
        synopsis=source.synopsis,
        publication=source.publication,
        downloads=source.downloads,
        languages=source.languages,
        authors=tuple(
            Author(a.id, a.name, a.birth_year, a.death_year, a.aliases)
            for a in source.authors
        ),
        subjects=source.subjects,
        bookshelves=source.bookshelves,
        download_links=_links(source),
    )


FRANKENSTEIN = record(
    84,
    "Frankenstein; or, The modern Prometheus",
    synopsis="A scientist creates a living being.",
    publication="London : Lackington, 1818.",
    downloads=500,
    authors=(SHELLEY,),
    subjects=("Gothic fiction", "Monsters -- Fiction"),
    bookshelves=("Movie Books",),
)
JANE_EYRE = record(1260, "Jane Eyre", downloads=400, authors=(BRONTE,), has_txt=False)
LAST_MAN = record(
    18247, "The Last Man", downloads=50, authors=(SHELLEY,), languages=("en", "it")
)
SAMPLE = (FRANKENSTEIN, JANE_EYRE, LAST_MAN)
