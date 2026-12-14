from pathlib import Path

import pytest

from unbound_books.adapters.catalog.pipeline.parse import parse_book

FRANKENSTEIN = Path(__file__).parents[2] / "data" / "pg84.rdf"


def test_reads_a_real_record():
    book = parse_book(FRANKENSTEIN.read_bytes())

    assert book.id == 84
    assert book.title == "Frankenstein; or, The modern Prometheus"
    assert book.synopsis.startswith('"Frankenstein; Or, The Modern Prometheus"')
    assert book.publication is None
    assert book.downloads == 182729
    assert book.rights == "Public domain in the USA."
    assert book.kind == "Text"
    assert book.languages == ("en",)
    assert (book.has_epub, book.has_txt) == (True, True)

    [author] = book.authors
    assert (author.id, author.name) == (61, "Shelley, Mary Wollstonecraft")
    assert (author.birth_year, author.death_year) == (1797, 1851)
    assert "Shelley, Mary W." in author.aliases

    assert "Gothic fiction" in book.subjects
    assert "PR" not in book.subjects  # a classification code, not a subject
    assert "Novels" in book.genres


def test_takes_only_genres_from_the_source_lists():
    genres = parse_book(FRANKENSTEIN.read_bytes()).genres

    assert "Science-Fiction & Fantasy" in genres
    # a list the record is also on
    assert "Movie Books" not in genres


def test_rejects_a_file_without_a_book():
    with pytest.raises(ValueError):
        parse_book(b'<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"/>')


def test_tells_where_the_source_was_printed():
    marc260 = b"<pgterms:marc260>$aUnited Kingdom :$bColburn, $c1831.</pgterms:marc260>"
    data = FRANKENSTEIN.read_bytes().replace(
        b"<pgterms:marc520>", marc260 + b"<pgterms:marc520>"
    )

    assert parse_book(data).publication == "United Kingdom : Colburn, 1831."
