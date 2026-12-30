"""Part 2: trees from a library, scikit-learn.

Every classifier in scikit-learn is used in the same way, as in last week's lab:

    tree = DecisionTreeClassifier(max_depth=3, random_state=0)   create it (max_depth=None: no limit)
    tree.fit(X, y)                                                grow it from examples
    tree.predict(X)                                               its answers for new rows
    tree.score(X, y)                                              the fraction of the rows it gets right

X has one row per example and one column per input; y has one answer per row.

Cross-validation, as in the lecture: shuffle the passengers and cut them into 10 folds; grow a
tree on 9 folds and test it on the tenth, 10 times, so that every passenger is tested once, by
a tree that never saw them. Do it all again with 5 different shuffles, and average the 50
scores. scikit-learn does all of this in one call:

    results = cross_validate(model, X, y, cv=CV, return_train_score=True)

results["train_score"] holds the 50 accuracies on the training folds, results["test_score"]
the 50 accuracies on the test folds; .mean() averages them.
"""
from typing import Any

from sklearn.model_selection import RepeatedStratifiedKFold, cross_validate  # type: ignore[import-untyped]
from sklearn.tree import DecisionTreeClassifier  # type: ignore[import-untyped]

Array = Any  # a numpy array

CV = RepeatedStratifiedKFold(n_splits=10, n_repeats=5, random_state=0)


def make_tree(depth: int | None, criterion: str = "gini", min_leaf: int = 1) -> Any:
    """A tree, not grown yet: a DecisionTreeClassifier with max_depth=depth (None: no limit),
    criterion=criterion (how questions are scored: "gini", or "entropy"), min_samples_leaf=min_leaf
    (the fewest examples a leaf may hold) and random_state=0 (the same tree every time)."""
    raise NotImplementedError("make_tree")


def cross_val(model: Any, X: Array, y: Array) -> tuple[float, float]:
    """The model's accuracy under the cross-validation CV: the mean over the 50 training sets, and
    the mean over the 50 test sets (examples the model never saw), in that order."""
    raise NotImplementedError("cross_val")
