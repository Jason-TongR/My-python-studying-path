"""Exercises 3 and 4: decision trees and neural networks from scikit-learn, with settings to try.

A model of scikit-learn learns with model.fit(X, y), and model.score(X, y) is its accuracy: the
fraction of the images of X for which it gives the right answer, y.
"""
from typing import Any

from sklearn.neural_network import MLPClassifier  # type: ignore[import-untyped]
from sklearn.tree import DecisionTreeClassifier  # type: ignore[import-untyped]

Array = Any      # a numpy array
Model = Any      # a model of scikit-learn
Settings = dict[str, Any]


def make_tree(max_depth: int | None = None, min_samples_leaf: int = 1, criterion: str = "gini") -> Model:
    """A DecisionTreeClassifier, not trained yet, with these settings and random_state=0."""
    # TODO: one line.
    raise NotImplementedError("make_tree")   # remove this line when you are done


def make_network(hidden_layer_sizes: tuple[int, ...] = (32,), learning_rate_init: float = 0.001,
                 max_iter: int = 50, alpha: float = 0.0001) -> Model:
    """An MLPClassifier, not trained yet, with these settings and random_state=0."""
    # TODO: one line.
    raise NotImplementedError("make_network")   # remove this line when you are done


def try_model(model: Model, X_train: Array, y_train: Array, X_validation: Array, y_validation: Array) \
        -> tuple[float, float]:
    """Train the model on the training set. Returns its accuracy on the training set, and its
    accuracy on the validation set."""
    # TODO: fit, and then score twice.
    raise NotImplementedError("try_model")   # remove this line when you are done


# The settings to try: one line for each model. A setting that you leave out keeps its default value,
# above. Add your own lines: at least 8 trees and 8 networks in all.
TREES: list[Settings] = [
    {"max_depth": 2},
    {"max_depth": None},
    # TODO: your trees
]
NETWORKS: list[Settings] = [
    {"hidden_layer_sizes": (8,)},
    {"hidden_layer_sizes": (32,)},
    # TODO: your networks
]

# Your choice, one tree and one network: copy here the settings that you decided are the best.
BEST_TREE: Settings = {"max_depth": 2}   # TODO: your choice
BEST_NETWORK: Settings = {"hidden_layer_sizes": (8,)}   # TODO: your choice
