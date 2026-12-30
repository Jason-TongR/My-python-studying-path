"""Given: the texts and the word vectors. You do not need to change this file."""
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).parent


def sentences(name: str) -> list[list[str]]:
    return [line.split() for line in (HERE / name).read_text(encoding="utf-8").splitlines()]


def wikipedia() -> list[str]:
    """The words of 39,000 sentences of Wikipedia, one after another."""
    return [word for sentence in sentences("wikipedia.txt") for word in sentence]


def new_sentences() -> list[list[str]]:
    """1,000 sentences from other articles, that no model has learned from."""
    return sentences("new-sentences.txt")


def frequent(words: list[str], size: int) -> list[str]:
    """The most frequent words of the text, without the punctuation."""
    return [w for w, _ in Counter(w for w in words if w[0].isalnum()).most_common(size)]


def word_vectors() -> dict[str, Any]:
    """The vectors of part 3: 100 numbers for each word."""
    with np.load(HERE / "words.npz") as data:
        return dict(zip(data["words"].tolist(), data["vectors"].astype(np.float32)))
