"""Small archives built from the Frankenstein record."""

import io
import tarfile
from pathlib import Path

FRANKENSTEIN = (Path(__file__).parent / "data" / "pg84.rdf").read_bytes()


def variant(book_id: int, old: bytes = b"", new: bytes = b"") -> bytes:
    """Frankenstein under another number, with one thing changed."""
    data = FRANKENSTEIN.replace(b'"ebooks/84"', f'"ebooks/{book_id}"'.encode())
    return data.replace(old, new) if old else data


def make_archive(path: Path, *files: bytes) -> Path:
    with tarfile.open(path, "w:bz2") as archive:
        for number, data in enumerate(files):
            info = tarfile.TarInfo(f"cache/epub/{number}/pg{number}.rdf")
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return path
