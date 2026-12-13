CREATE TABLE IF NOT EXISTS books (
    id        INTEGER PRIMARY KEY,  -- Gutenberg ebook number
    title     TEXT NOT NULL,
    synopsis  TEXT,
    publication TEXT,
    downloads INTEGER NOT NULL,
    has_epub  INTEGER NOT NULL,
    has_txt   INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS authors (
    id         INTEGER PRIMARY KEY,  -- Gutenberg agent number
    name       TEXT NOT NULL,
    birth_year INTEGER,
    death_year INTEGER,
    aliases    TEXT NOT NULL         -- JSON list
);

CREATE TABLE IF NOT EXISTS book_authors (
    book_id   INTEGER NOT NULL REFERENCES books (id),
    author_id INTEGER NOT NULL REFERENCES authors (id),
    PRIMARY KEY (book_id, author_id)
);

CREATE TABLE IF NOT EXISTS subjects (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('subject', 'bookshelf')),
    UNIQUE (name, kind)
);

CREATE TABLE IF NOT EXISTS book_subjects (
    book_id    INTEGER NOT NULL REFERENCES books (id),
    subject_id INTEGER NOT NULL REFERENCES subjects (id),
    PRIMARY KEY (book_id, subject_id)
);

CREATE TABLE IF NOT EXISTS book_languages (
    book_id  INTEGER NOT NULL REFERENCES books (id),
    language TEXT NOT NULL,
    PRIMARY KEY (book_id, language)
);

CREATE INDEX IF NOT EXISTS book_authors_author ON book_authors (author_id);
CREATE INDEX IF NOT EXISTS book_subjects_subject ON book_subjects (subject_id);
CREATE INDEX IF NOT EXISTS book_languages_language ON book_languages (language);
CREATE INDEX IF NOT EXISTS books_downloads ON books (downloads);

CREATE VIRTUAL TABLE IF NOT EXISTS books_fts USING fts5 (
    title,
    authors,
    subjects,
    tokenize = 'unicode61 remove_diacritics 2'
);

-- the words of the index, used to correct typos
CREATE VIRTUAL TABLE IF NOT EXISTS books_vocab USING fts5vocab (books_fts, row);
