"""Part 2: classifiers from a library, scikit-learn.

Every classifier in scikit-learn is used the same way:

    model = SomeClassifier(settings...)     create it
    model.fit(X_train, y_train)             learn from examples: X holds one row per example, y the answers
    model.predict(X)                        its answers for new rows
    model.score(X, y)                       the fraction of the rows of X it gets right

X is a table (a numpy array) with one row per example and one column per input; y has one
answer per row.
"""
from typing import Any

import numpy as np
from sklearn.linear_model import Perceptron  # type: ignore[import-untyped]
from sklearn.metrics import confusion_matrix  # type: ignore[import-untyped]
from sklearn.model_selection import train_test_split  # type: ignore[import-untyped]
from sklearn.neural_network import MLPClassifier  # type: ignore[import-untyped]

Array = np.ndarray[Any, Any]


def split(X: Array, y: Array) -> tuple[Array, Array, Array, Array]:
    """Splits the examples into a training set (75%) and a test set (25%).

    Returns X_train, X_test, y_train, y_test. Use train_test_split with test_size=0.25,
    stratify=y (each class gets the same share in both sets) and random_state=0 (the same
    split every time you run it).
    """
    raise NotImplementedError("split")


def make_models(hidden: tuple[int, ...], learning_rate: float) -> dict[str, Any]:
    """Two classifiers, not yet trained, by name:

    "perceptron": a Perceptron(random_state=0): one perceptron per class, each learning
                  "this class or not", as in part 1; the answer is the class whose
                  perceptron gives the largest weighted sum.
    "network":    an MLPClassifier, a multi-layer perceptron, with
                  hidden_layer_sizes=hidden, learning_rate_init=learning_rate,
                  max_iter=2000 and random_state=0.
    """
    raise NotImplementedError("make_models")


def fit_and_score(model: Any, X_train: Array, y_train: Array, X_test: Array, y_test: Array) -> tuple[float, float]:
    """Trains the model on the training set; returns its accuracy on the training set and on the test set."""
    raise NotImplementedError("fit_and_score")


def confusion(model: Any, X_test: Array, y_test: Array) -> Array:
    """The confusion matrix of a trained model on the test set: row = true class, column = predicted class.

    Use the model's predict and sklearn's confusion_matrix(true answers, predicted answers).
    """
    raise NotImplementedError("confusion")


def precision_recall(cm: Array, k: int) -> tuple[float, float]:
    """The precision and the recall of class k, from a confusion matrix cm (rows: true, columns: predicted).

    precision: of the examples predicted to be k, the fraction that really are k
    recall:    of the examples that really are k, the fraction predicted to be k
    (cm[i, j] is the entry in row i and column j; cm[:, k] is column k, cm[k, :] row k.)
    """
    raise NotImplementedError("precision_recall")
