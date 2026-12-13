.PHONY: install dev run

install:
	uv sync

dev:
	uv run fastapi dev main.py

run:
	uv run fastapi run main.py
