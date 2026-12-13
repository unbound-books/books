import logging
from pathlib import Path

from . import run_pipeline

DATA = Path("data")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
added = run_pipeline(
    DATA / "books.db",
    DATA / "rdf-files.tar.bz2",
    on_progress=lambda count: logging.info("%d books so far", count),
)
if not added:
    logging.info("The database already has books, nothing to do")
