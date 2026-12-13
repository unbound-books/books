.PHONY: install dev run import test

install:
	uv sync

dev:
	uv run fastapi dev src/unbound_books/main.py

run:
	uv run fastapi run src/unbound_books/main.py

import:
	uv run python -m unbound_books.adapters.catalog.pipeline

test:
	uv run pytest
