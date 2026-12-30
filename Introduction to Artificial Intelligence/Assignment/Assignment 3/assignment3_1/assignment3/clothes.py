"""Given: the images of clothes, and your team's part of them. You do not need to change this file.

data/fashion.npz holds 10,000 images of Fashion-MNIST, of 14 x 14 pixels and ten kinds of clothes. An
image is a row of 196 numbers, one for each pixel, from 0 (black) to 1 (white).
"""
import random
from pathlib import Path
from typing import Any

import numpy as np

Array = Any   # a numpy array

KINDS = ["T-shirt", "trousers", "pullover", "dress", "coat", "sandal", "shirt", "sneaker", "bag", "ankle boot"]
EASY_PAIRS = [(1, 8), (0, 5), (3, 8), (4, 5), (8, 9)]
HARD_PAIRS = [(0, 6), (2, 4), (4, 6), (2, 6)]


def load() -> tuple[Array, Array]:
    """All the images, one per row, and their kinds, as positions in KINDS."""
    with np.load(Path(__file__).parent / "data" / "fashion.npz") as data:
        return data["images"].reshape(-1, 196) / 255.0, data["labels"].astype(int)


def team_sets(team: int) -> tuple[Array, Array, Array, Array, Array, Array]:
    """Your team's images: 4,000 to train, 1,000 for validation and 1,000 to test.
    Returns X_train, y_train, X_validation, y_validation, X_test, y_test."""
    X, y = load()
    chosen = random.Random(f"clothes {team}").sample(range(len(X)), 6000)
    a, b, c = chosen[:4000], chosen[4000:5000], chosen[5000:]
    return X[a], y[a], X[b], y[b], X[c], y[c]


def team_pairs(team: int) -> list[tuple[int, int]]:
    """Your team's two pairs of kinds, for exercises 1 and 2."""
    rng = random.Random(f"pairs {team}")
    return [rng.choice(EASY_PAIRS), rng.choice(HARD_PAIRS)]


def pair_examples(team: int, pair: tuple[int, int], n: int, new: int) \
        -> tuple[list[list[float]], list[int], list[list[float]], list[int]]:
    """n images of these two kinds to learn from, and new others, as plain lists. The class is 0 for
    the first kind of the pair, and 1 for the second."""
    X, y = load()
    positions = [i for i in range(len(y)) if y[i] in pair]
    random.Random(f"examples {team} {pair}").shuffle(positions)
    rows = [[float(v) for v in X[i]] for i in positions[:n + new]]
    classes = [int(y[i] == pair[1]) for i in positions[:n + new]]
    return rows[:n], classes[:n], rows[n:], classes[n:]


def draw(image: Array) -> list[str]:
    """An image as 14 lines of text."""
    shades = " .:-=+*#%@"
    return ["".join(shades[min(9, int(v * 10))] * 2 for v in row) for row in np.reshape(image, (14, 14))]
