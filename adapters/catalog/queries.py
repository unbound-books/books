"""The SQL behind the catalog."""

VOCABULARY = "SELECT term, doc FROM books_vocab"

# the books with every word, in the given language if there is one
MATCHING = """
WHERE books_fts MATCH :match
  AND (:language IS NULL OR EXISTS (
        SELECT 1 FROM book_languages l
        WHERE l.book_id = books_fts.rowid AND l.language = :language))
"""

# books named by title or author come first, then the most downloaded
PAGE_OF_IDS = f"""
SELECT b.id
FROM books_fts JOIN books b ON b.id = books_fts.rowid
{MATCHING}
ORDER BY
    b.id IN (SELECT rowid FROM books_fts WHERE books_fts MATCH :title_or_author) DESC,
    b.downloads DESC,
    b.id
LIMIT :limit OFFSET :offset
"""

# one row for each book, with its lists as JSON
BOOKS = """
SELECT
    b.id, b.title, b.synopsis, b.publication, b.downloads, b.has_epub, b.has_txt,

    (SELECT json_group_array(language ORDER BY rowid)
     FROM book_languages
     WHERE book_id = b.id),

    (SELECT json_group_array(
         json_array(a.id, a.name, a.birth_year, a.death_year, json(a.aliases))
         ORDER BY ba.rowid)
     FROM book_authors ba JOIN authors a ON a.id = ba.author_id
     WHERE ba.book_id = b.id),

    (SELECT json_group_array(s.name ORDER BY bs.rowid)
     FROM book_subjects bs JOIN subjects s ON s.id = bs.subject_id
     WHERE bs.book_id = b.id AND s.kind = 'subject'),

    (SELECT json_group_array(s.name ORDER BY bs.rowid)
     FROM book_subjects bs JOIN subjects s ON s.id = bs.subject_id
     WHERE bs.book_id = b.id AND s.kind = 'bookshelf')

FROM books b
WHERE b.id IN ({})
"""
