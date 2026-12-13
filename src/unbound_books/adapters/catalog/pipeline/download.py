import logging
from collections.abc import Callable
from pathlib import Path
from urllib.request import Request, urlopen

from .errors import ImportCancelled

logger = logging.getLogger(__name__)

CHUNK_SIZE = 64 * 1024


def download(
    url: str, destination: Path, should_stop: Callable[[], bool] = lambda: False
) -> None:
    """Save url to destination, reusing the file if it is already there."""
    if destination.exists():
        logger.info("Using the archive already at %s", destination)
        return

    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    logger.info("Downloading %s", url)

    request = Request(url, headers={"User-Agent": "unbound-books"})
    with urlopen(request, timeout=60) as response, partial.open("wb") as file:
        while chunk := response.read(CHUNK_SIZE):
            if should_stop():
                raise ImportCancelled
            file.write(chunk)
        expected = response.headers.get("Content-Length")

    # a dropped connection can end the response early without raising
    if expected is not None and partial.stat().st_size != int(expected):
        raise OSError(f"Incomplete download of {url}")
    partial.replace(destination)
