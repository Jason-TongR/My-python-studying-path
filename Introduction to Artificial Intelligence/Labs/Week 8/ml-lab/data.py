"""The iris flowers, read from iris.csv, and the examples made from them.

Each flower is a pair (measurements, species): the four measurements, in centimetres, are
sepal length, sepal width, petal length and petal width. The file lists the 150 flowers in a
fixed shuffled order, the one used in the lecture.
"""
import csv
from pathlib import Path

FEATURES = ["sepal length", "sepal width", "petal length", "petal width"]
SPECIES = ["setosa", "versicolor", "virginica"]

# which measurements to use: their positions in the list of four
COLUMNS = {"all": [0, 1, 2, 3], "petals": [2, 3], "sepals": [0, 1]}

Flower = tuple[list[float], str]
Example = tuple[list[float], int]


def load_iris(path: Path = Path(__file__).parent / "iris.csv") -> list[Flower]:
    with open(path, newline="") as f:
        rows = list(csv.reader(f))[1:]
    return [([float(v) for v in row[:4]], row[4]) for row in rows]


def one_against_the_rest(flowers: list[Flower], species: str, columns: list[int]) -> list[Example]:
    """The examples for "is it this species?": the chosen measurements, and 1 for this species, 0 for the others."""
    return [([m[c] for c in columns], 1 if s == species else 0) for m, s in flowers]
