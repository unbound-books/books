from fastapi import FastAPI
from fastapi.testclient import TestClient

from unbound_books.adapters.api.health import health_router


def test_reports_the_import_progress():
    app = FastAPI()
    app.include_router(
        health_router(lambda: {"state": "importing", "books_processed": 500})
    )

    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "import": {"state": "importing", "books_processed": 500, "error": None},
    }
