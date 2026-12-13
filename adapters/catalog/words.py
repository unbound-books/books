import re


def split_words(text: str) -> list[str]:
    """The words in a text, without punctuation."""
    return re.findall(r"[^\W_]+", text)
