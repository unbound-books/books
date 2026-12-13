"""Where the files of our books can be downloaded."""

from unbound_books.core.domain.book import DownloadLink, Format

# a mirror, as gutenberg.org blocks automated downloads
MIRROR_URL = "https://gutenberg.pglaf.org/cache/epub"


def download_links(
    book_id: int, has_epub: bool, has_txt: bool
) -> tuple[DownloadLink, ...]:
    files = (
        (Format.EPUB, has_epub, f"pg{book_id}-images-3.epub"),
        (Format.TXT, has_txt, f"pg{book_id}.txt"),
    )
    return tuple(
        DownloadLink(book_format, f"{MIRROR_URL}/{book_id}/{file_name}")
        for book_format, present, file_name in files
        if present
    )
