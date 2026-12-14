"""Turns the RDF files of the Gutenberg archive into records."""

import logging
import re
import tarfile
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

NS = {
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "dcterms": "http://purl.org/dc/terms/",
    "dcam": "http://purl.org/dc/dcam/",
    "pgterms": "http://www.gutenberg.org/2009/pgterms/",
}
ABOUT = f"{{{NS['rdf']}}}about"
RESOURCE = f"{{{NS['rdf']}}}resource"
LCSH = "http://purl.org/dc/terms/LCSH"
# how the source tells a genre from its other lists
GENRE_MARK = "Category: "


@dataclass(frozen=True)
class AuthorRecord:
    id: int
    name: str
    birth_year: int | None
    death_year: int | None
    aliases: tuple[str, ...]


@dataclass(frozen=True)
class BookRecord:
    id: int
    title: str
    synopsis: str | None
    publication: str | None
    downloads: int
    rights: str
    kind: str
    languages: tuple[str, ...]
    authors: tuple[AuthorRecord, ...]
    subjects: tuple[str, ...]
    genres: tuple[str, ...]
    has_epub: bool
    has_txt: bool


def read_archive(path: Path) -> Iterator[BookRecord]:
    """Yield the books in a .tar.bz2 of RDF files, without extracting it."""
    with tarfile.open(path, mode="r|bz2") as archive:
        for member in archive:
            if not (member.isfile() and member.name.endswith(".rdf")):
                continue
            data = archive.extractfile(member).read()
            try:
                yield parse_book(data)
            except (ET.ParseError, ValueError) as error:
                logger.warning("Skipping %s: %s", member.name, error)


def parse_book(data: bytes) -> BookRecord:
    """Parse one RDF file. Raises ValueError if it does not describe a book."""
    ebook = ET.fromstring(data).find("pgterms:ebook", NS)
    if ebook is None:
        raise ValueError("no ebook element")

    title = _one_line(ebook.findtext("dcterms:title", "", NS))
    if not title:
        raise ValueError("no title")

    files = [
        file.get(ABOUT, "")
        for file in ebook.iterfind("dcterms:hasFormat/pgterms:file", NS)
    ]
    synopsis = "\n\n".join(
        element.text.strip()
        for element in ebook.iterfind("pgterms:marc520", NS)
        if element.text
    )

    return BookRecord(
        id=_number(ebook.get(ABOUT, "")),
        title=title,
        synopsis=synopsis or None,
        publication=_publication(ebook.findtext("pgterms:marc260", "", NS)),
        downloads=int(ebook.findtext("pgterms:downloads", "0", NS)),
        rights=ebook.findtext("dcterms:rights", "", NS).strip(),
        kind=ebook.findtext("dcterms:type/rdf:Description/rdf:value", "", NS),
        languages=_values(ebook, "dcterms:language"),
        authors=tuple(
            _parse_author(agent)
            for agent in ebook.iterfind("dcterms:creator/pgterms:agent", NS)
        ),
        subjects=_values(ebook, "dcterms:subject", member_of=LCSH),
        genres=_genres(ebook),
        has_epub=any(url.endswith(".epub3.images") for url in files),
        has_txt=any(url.endswith(".txt.utf-8") for url in files),
    )


def _publication(marc260: str) -> str | None:
    """Where the source was first printed. "$a", "$b"... separate its parts."""
    return _one_line(re.sub(r"\$[a-z]", " ", marc260)) or None


def _parse_author(agent: ET.Element) -> AuthorRecord:
    birth = agent.findtext("pgterms:birthdate", None, NS)
    death = agent.findtext("pgterms:deathdate", None, NS)
    return AuthorRecord(
        id=_number(agent.get(ABOUT, "")),
        name=_one_line(agent.findtext("pgterms:name", "", NS)),
        birth_year=int(birth) if birth else None,
        death_year=int(death) if death else None,
        aliases=tuple(
            _one_line(alias.text)
            for alias in agent.iterfind("pgterms:alias", NS)
            if alias.text
        ),
    )


def _values(
    ebook: ET.Element, tag: str, member_of: str | None = None
) -> tuple[str, ...]:
    values = []
    for description in ebook.iterfind(f"{tag}/rdf:Description", NS):
        if member_of is not None:
            member = description.find("dcam:memberOf", NS)
            if member is None or member.get(RESOURCE) != member_of:
                continue
        value = _one_line(description.findtext("rdf:value", "", NS))
        if value:
            values.append(value)
    # a repeated value would break the primary keys of the link tables
    return tuple(dict.fromkeys(values))


def _genres(ebook: ET.Element) -> tuple[str, ...]:
    """The source mixes genres with other lists, and marks which are which."""
    labels = _values(ebook, "pgterms:bookshelf")
    return tuple(
        label.removeprefix(GENRE_MARK)
        for label in labels
        if label.startswith(GENRE_MARK)
    )


def _number(about: str) -> int:
    """'ebooks/84' and '2009/agents/61' end in the Gutenberg number."""
    return int(about.rsplit("/", 1)[-1])


def _one_line(text: str) -> str:
    return " ".join(text.split())
