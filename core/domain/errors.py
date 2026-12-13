class BookNotFound(Exception):
    def __init__(self, book_id: int):
        super().__init__(f"There is no book {book_id}")


class InvalidRequest(Exception):
    """The client asks for something we don't offer."""
