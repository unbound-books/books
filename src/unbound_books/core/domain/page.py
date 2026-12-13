from dataclasses import dataclass

from .errors import InvalidRequest

MAX_NUMBER = 1000
MAX_SIZE = 100


@dataclass(frozen=True)
class Page:
    number: int = 1
    size: int = 20

    def __post_init__(self):
        if not 1 <= self.number <= MAX_NUMBER:
            raise InvalidRequest(f"page must be between 1 and {MAX_NUMBER}")
        if not 1 <= self.size <= MAX_SIZE:
            raise InvalidRequest(f"page_size must be between 1 and {MAX_SIZE}")

    @property
    def offset(self) -> int:
        return (self.number - 1) * self.size
