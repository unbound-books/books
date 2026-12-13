.PHONY: install dev run import test

install:
	uv sync

dev:
	uv run fastapi dev main.py

run:
	uv run fastapi run main.py

import:
	uv run python -m adapters.catalog.pipeline

test:
	uv run pytest
