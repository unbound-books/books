from unbound_books.adapters.catalog.import_job import ImportJob, ImportState
from tests.archives import FRANKENSTEIN, make_archive


def test_goes_from_downloading_to_ready(tmp_path):
    source = make_archive(tmp_path / "source.tar.bz2", FRANKENSTEIN)
    job = ImportJob(tmp_path / "books.db", tmp_path / "rdf.tar.bz2", source.as_uri())
    assert job.status.state == ImportState.DOWNLOADING

    job.run()

    assert job.status.state == ImportState.READY
    assert job.status.books_processed == 1


def test_is_ready_at_once_when_the_database_has_books(tmp_path):
    source = make_archive(tmp_path / "source.tar.bz2", FRANKENSTEIN)
    paths = tmp_path / "books.db", tmp_path / "rdf.tar.bz2", source.as_uri()
    ImportJob(*paths).run()

    assert ImportJob(*paths).status.state == ImportState.READY


def test_reports_a_failure(tmp_path):
    missing = (tmp_path / "missing").as_uri()
    job = ImportJob(tmp_path / "books.db", tmp_path / "rdf.tar.bz2", missing)

    job.run()

    assert job.status.state == ImportState.FAILED
    assert job.status.error == "URLError"


def test_a_stopped_import_is_not_a_failure(tmp_path):
    source = make_archive(tmp_path / "source.tar.bz2", FRANKENSTEIN)
    job = ImportJob(tmp_path / "books.db", tmp_path / "rdf.tar.bz2", source.as_uri())
    job.stop()

    job.run()

    assert job.status.state == ImportState.DOWNLOADING
    assert job.status.error is None
