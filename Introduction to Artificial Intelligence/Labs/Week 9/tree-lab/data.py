"""The data of the lab: the Titanic passengers, and the tables that scikit-learn needs.

titanic.csv holds the 891 passengers of the classic Kaggle training set, in its order. Each
passenger is a Passenger, with these attributes:

    survived          1 if the passenger survived, 0 if not
    ticket_class      1, 2 or 3 (1st, 2nd or 3rd class)
    sex               "female" or "male"
    age               in years; None when it is unknown (177 passengers)
    siblings_spouses  how many siblings or spouses were aboard with them
    parents_children  how many parents or children were aboard with them
    fare              the price of the ticket, in pounds
    port              where they boarded: "C" (Cherbourg), "Q" (Queenstown), "S" (Southampton),
                      or None (2 passengers)
"""
import csv
import math
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

Array = Any  # a numpy array


@dataclass(frozen=True)
class Passenger:
    survived: int
    ticket_class: int
    sex: str
    age: float | None
    siblings_spouses: int
    parents_children: int
    fare: float
    port: str | None


def load_titanic(path: Path = Path(__file__).parent / "titanic.csv") -> list[Passenger]:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    return [Passenger(survived=int(r["survived"]), ticket_class=int(r["ticket_class"]), sex=r["sex"],
                      age=float(r["age"]) if r["age"] else None,
                      siblings_spouses=int(r["siblings_spouses"]), parents_children=int(r["parents_children"]),
                      fare=float(r["fare"]), port=r["port"] or None)
            for r in rows]


# The inputs that scikit-learn sees, as in the lecture: every input must be a number, so sex
# becomes "female" (1 or 0) and the port becomes three columns of 1 or 0. An unknown age is
# NaN, "not a number": scikit-learn's trees learn on which side of a question to send it.
INPUTS = ["ticket class", "female", "age", "siblings/spouses", "parents/children", "fare",
          "boarded C", "boarded Q", "boarded S"]


def inputs(p: Passenger) -> list[float]:
    """The passenger's row in the table: the values of INPUTS, in that order."""
    return [float(p.ticket_class), 1.0 if p.sex == "female" else 0.0,
            p.age if p.age is not None else math.nan,
            float(p.siblings_spouses), float(p.parents_children), p.fare,
            1.0 if p.port == "C" else 0.0, 1.0 if p.port == "Q" else 0.0, 1.0 if p.port == "S" else 0.0]


def titanic_table(passengers: list[Passenger],
                  extra: Callable[[Passenger], list[float]] | None = None) -> tuple[Array, Array]:
    """X, one row of inputs per passenger, and y, 1 for survived and 0 for died, as numpy arrays.

    With extra, each row also gets the values that extra gives for that passenger (part 3).
    """
    import numpy as np
    rows = [inputs(p) + (extra(p) if extra else []) for p in passengers]
    return np.array(rows, dtype=float), np.array([p.survived for p in passengers])


def diagonal_points(n: int, seed: int) -> tuple[Array, Array]:
    """n points spread at random over the square 0 <= x, y <= 1. A point is in class 1 if it lies
    above the diagonal (y > x), and in class 0 if not. Column 0 of X is x, column 1 is y."""
    import numpy as np
    X = np.random.default_rng(seed).random((n, 2))
    return X, (X[:, 1] > X[:, 0]).astype(int)


def round_points(n: int, seed: int) -> tuple[Array, Array]:
    """n points spread at random over the same square. A point is in class 1 if it lies inside the
    circle of radius 0.3 around the middle of the square, (0.5, 0.5), and in class 0 if not."""
    import numpy as np
    X = np.random.default_rng(seed).random((n, 2))
    return X, ((X[:, 0] - 0.5) ** 2 + (X[:, 1] - 0.5) ** 2 < 0.09).astype(int)


def tumours() -> tuple[Array, Array, list[str]]:
    """Last week's tumours: scikit-learn's copy of the Wisconsin breast cancer data. 569 tumours,
    30 measurements of the cell nuclei in a microscope image of each; y is 1 for malignant
    (212 tumours) and 0 for benign (357)."""
    from sklearn.datasets import load_breast_cancer  # type: ignore[import-untyped]
    data = load_breast_cancer()
    return data.data, (data.target == 0).astype(int), [str(name) for name in data.feature_names]


def digits() -> tuple[Array, Array]:
    """Last week's handwritten digits: 1,797 images of 8 x 8 pixels, ink from 0 to 16; y is the digit."""
    from sklearn.datasets import load_digits
    data = load_digits()
    return data.data, data.target
