"""Part 3: designing better questions.

A tree asks about one input at a time. Give it a new input, computed from the others, and it can
ask a question it could not ask before.

numpy, for these functions: X[:, 0] is the first column of the table X (all rows, column 0), and
X[:, 1] the second; X[:, 1] - X[:, 0] subtracts them row by row, giving one number per row.
np.column_stack([X, c]) is the table X with the column c added on the right.
"""
from typing import Any

import numpy as np

from data import Passenger

Array = Any  # a numpy array


def with_difference(X: Array) -> Array:
    """The points of X (column 0: x, column 1: y) with a third column added: y - x."""
    raise NotImplementedError("with_difference")


# The names of the inputs that designed_inputs gives, in the same order. Add your own.
DESIGNED = ["family aboard", "woman or child"]


def designed_inputs(p: Passenger) -> list[float]:
    """The passenger's values of the DESIGNED inputs, in that order:

    family aboard:   how many relatives were aboard with them (siblings, spouses, parents, children)
    woman or child:  1.0 if the passenger is female, or is known to be under 16; 0.0 if not
    """
    raise NotImplementedError("designed_inputs")


def with_distance(X: Array) -> Array:
    """If you have time. The points of X with a third column added: the square of their distance
    from the middle of the square, (x - 0.5)² + (y - 0.5)²."""
    raise NotImplementedError("with_distance")
