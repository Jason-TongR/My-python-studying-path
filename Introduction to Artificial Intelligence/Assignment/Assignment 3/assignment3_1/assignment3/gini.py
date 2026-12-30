"""Exercise 2: how a decision tree chooses a question, in plain Python.

The question is "is this value at most the threshold?". It splits a group of examples in two, "yes"
and "no". A good question leaves two groups that are each as pure as possible.
"""


def gini(y: list[int]) -> float:
    """The Gini impurity of a group with the classes y: 1 - (p1^2 + ... + pk^2), where pi is the
    share of class i in the group. The impurity of an empty group is 0.

    Examples: gini([1, 1, 1]) is 0; gini([0, 1, 1, 0]) is 0.5."""
    # TODO: one term for each different class.
    raise NotImplementedError("gini")   # remove this line when you are done


def score(values: list[float], y: list[int], threshold: float) -> float:
    """How good the question "value <= threshold?" is, for the examples with these values and
    classes: the Gini impurity of the "yes" group and of the "no" group, averaged with weights
    given by their sizes. Lower is better."""
    # TODO: make the two groups of classes first.
    raise NotImplementedError("score")   # remove this line when you are done


def best_threshold(values: list[float], y: list[int]) -> tuple[float, float]:
    """The threshold with the lowest score, and its score. The thresholds to try are the midpoints
    between neighbouring different values. If several tie, take the lowest. You can assume that
    there are at least two different values."""
    # TODO: sorted(set(values)) gives the different values, in order.
    raise NotImplementedError("best_threshold")   # remove this line when you are done
