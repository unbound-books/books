# Unbound Books

A catalog of public domain books with an HTTP API: search, browse by genre and
language, and get the links to download each book. The book data comes from
Project Gutenberg.

[Unbound Audiobooks](https://github.com/unbound-books/audiobooks) is built on it.

## Requirements

- [uv](https://docs.astral.sh/uv/), which also takes care of Python 3.13
- An internet connection for the first start
- A few hundred megabytes of disk space for the catalog

## Getting started

```bash
make install
make dev
```

The API is now at http://127.0.0.1:8000, with interactive documentation at
http://127.0.0.1:8000/docs.

### The first start

With an empty catalog, the server downloads the book records and imports them in
the background. This takes a while, and there are no books to ask for until it
is done. To see how far it is:

```bash
curl http://127.0.0.1:8000/health
```

The catalog is kept in `data/`, so later starts are ready at once. You can also
run the import on its own, without the server, with `make import`.

## The API

| Request | What you get |
|---|---|
| `GET /books` | The books, the most downloaded first |
| `GET /books?q=dracula` | A search, which forgives typos |
| `GET /books/{id}` | One book, with its synopsis and download links |
| `GET /genres` | The genres there are |
| `GET /health` | Whether the server is up, and how the import is going |

`/books` also takes `genre`, `language`, `page` and `page_size` (up to 100).

The [Bruno](https://www.usebruno.com/) collection in `etc/bruno/` has example
requests.

## Running it for others

```bash
make run
```

This listens on port 8000 on every network interface. There is no
authentication, so keep it on a network you trust.

## Development

```bash
make test
```

The rules the code follows are in [AGENTS.md](AGENTS.md).
