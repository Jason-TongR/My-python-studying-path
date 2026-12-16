"""Check your work: run  python check.py  in this folder.

Each test reports OK, FAIL (with what went wrong), or "not done yet" when the function it tests
has not been written. The tests of part 2 need scikit-learn.
"""
from collections.abc import Callable
from typing import Any

from data import COLUMNS, load_iris, one_against_the_rest
from perceptron import predict, train, train_epoch


def close(got: float, expected: float, tolerance: float = 1e-6) -> None:
    assert abs(got - expected) <= tolerance, f"expected {expected}, got {got}"


def close_list(got: list[float], expected: list[float]) -> None:
    assert len(got) == len(expected) and all(abs(g - e) <= 1e-6 for g, e in zip(got, expected)), \
        f"expected {expected}, got {[round(g, 4) for g in got]}"


def check(name: str, test: Callable[[], None]) -> None:
    try:
        test()
        print(f"  OK            {name}")
    except NotImplementedError as e:
        print(f"  not done yet  {name}   ({e} is not written yet)")
    except AssertionError as e:
        print(f"  FAIL          {name}   ({e})")
    except Exception as e:  # any other error in the code being checked
        print(f"  FAIL          {name}   (error: {type(e).__name__}: {e})")


# ------------------------------------------------------------------ part 1: the perceptron

OR = [([0.0, 0.0], 0), ([0.0, 1.0], 1), ([1.0, 0.0], 1), ([1.0, 1.0], 1)]


def predict_fires() -> None:
    assert predict([1.0, -1.0], 0.0, [2.0, 1.0]) == 1, "w·x + b = 1 is above 0: the output should be 1"
    assert predict([1.0, -1.0], -2.0, [2.0, 1.0]) == 0, "w·x + b = -1 is below 0: the output should be 0"


def predict_zero() -> None:
    assert predict([0.5, -1.0], 0.0, [2.0, 1.0]) == 0, "w·x + b = 0 is not above 0: the output should be 0"


def epoch_one_mistake() -> None:
    # the lecture's worked correction: w = (0.5, -1), b = 0, eta = 0.1, x = (2, 1), y = 1
    w = [0.5, -1.0]
    new_w, new_b, mistakes = train_epoch(w, 0.0, [([2.0, 1.0], 1)], 0.1)
    close_list(new_w, [0.7, -0.9])
    close(new_b, 0.1)
    assert mistakes == 1, f"expected 1 mistake, got {mistakes}"
    assert w == [0.5, -1.0], "train_epoch changed the list of weights it was given"


def epoch_no_mistake() -> None:
    new_w, new_b, mistakes = train_epoch([0.7, -0.9], 0.1, [([2.0, 1.0], 1)], 0.1)
    close_list(new_w, [0.7, -0.9])
    close(new_b, 0.1)
    assert mistakes == 0, f"expected no mistake, got {mistakes}"


def epoch_or() -> None:
    # the lecture's trace of OR, eta = 0.5: in epoch 1 only (0, 1) is a mistake
    new_w, new_b, mistakes = train_epoch([0.0, 0.0], 0.0, OR, 0.5)
    close_list(new_w, [0.0, 0.5])
    close(new_b, 0.5)
    assert mistakes == 1, f"expected 1 mistake, got {mistakes}"


def learn_or() -> None:
    w, b, mistakes = train(OR, 0.5)
    assert mistakes == [1, 2, 1, 0], f"expected mistakes per epoch [1, 2, 1, 0], got {mistakes}"
    close_list(w, [0.5, 0.5])
    close(b, 0.0)


def six_flowers() -> None:
    # the paper exercise: the first six flowers, petals only, setosa against the rest, eta = 1
    examples = one_against_the_rest(load_iris()[:6], "setosa", COLUMNS["petals"])
    w, b, mistakes = train_epoch([0.0, 0.0], 0.0, examples, 1.0)
    close_list(w, [-1.8, -0.9])
    close(b, 1.0)
    assert mistakes == 3, f"expected 3 mistakes, got {mistakes}"


def setosa_all() -> None:
    examples = one_against_the_rest(load_iris(), "setosa", COLUMNS["all"])
    _, _, mistakes = train(examples, 1.0)
    assert mistakes == [9, 0], f"expected mistakes per epoch [9, 0], got {mistakes}"


# ------------------------------------------------------------------ part 2: scikit-learn

class Fixed:
    """A stand-in for a trained model, whose answers are fixed."""
    def __init__(self, answers: list[int]) -> None:
        self.answers = answers

    def predict(self, X: Any) -> Any:
        import numpy as np
        return np.array(self.answers)


def split_sizes() -> None:
    import numpy as np
    from learn import split
    from main import iris_data
    X, y, _ = iris_data()
    X_train, X_test, y_train, y_test = split(X, y)
    assert X_train.shape == (112, 4) and X_test.shape == (38, 4), \
        f"expected 112 training and 38 test flowers, got {X_train.shape[0]} and {X_test.shape[0]}"
    assert len(y_train) == 112 and len(y_test) == 38, "X and y should be split together"
    counts = list(np.bincount(y_test))
    assert counts == [13, 13, 12], f"each species should get its share of the test set (stratify): got {counts}"
    again = split(X, y)[1]
    assert (again == X_test).all(), "the split should be the same every time (random_state=0)"


def models_made() -> None:
    from learn import make_models
    models = make_models((7, 5), 0.01)
    assert set(models) == {"perceptron", "network"}, f"expected the names perceptron and network, got {sorted(models)}"
    assert type(models["perceptron"]).__name__ == "Perceptron", "the perceptron should be a Perceptron"
    net = models["network"]
    assert type(net).__name__ == "MLPClassifier", "the network should be an MLPClassifier"
    assert tuple(net.hidden_layer_sizes) == (7, 5), f"hidden_layer_sizes should be hidden, got {net.hidden_layer_sizes}"
    assert net.learning_rate_init == 0.01, f"learning_rate_init should be learning_rate, got {net.learning_rate_init}"


def fit_score() -> None:
    import numpy as np
    from learn import fit_and_score, make_models
    X = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]] * 5)
    y = np.array([0, 1, 1, 1] * 5)
    model = make_models((4,), 0.01)["perceptron"]
    train_acc, test_acc = fit_and_score(model, X, y, X[:4], np.array([0, 1, 1, 0]))
    close(train_acc, 1.0)  # OR is linearly separable
    close(test_acc, 0.75)  # the test answers are XOR's: the last one cannot be right
    assert hasattr(model, "coef_"), "the model should be trained (fit) on the training set"


def confusion_counts() -> None:
    import numpy as np
    from learn import confusion
    cm = confusion(Fixed([0, 1, 1, 2, 2, 0]), np.zeros((6, 1)), np.array([0, 1, 2, 2, 2, 1]))
    expected = [[1, 0, 0], [1, 1, 0], [0, 1, 2]]
    assert cm.tolist() == expected, f"expected {expected}, got {cm.tolist()}"


def precision_recall_values() -> None:
    import numpy as np
    from learn import precision_recall
    cm = np.array([[1, 0, 0], [1, 1, 0], [0, 1, 2]])
    p, r = precision_recall(cm, 0)
    close(p, 0.5)
    close(r, 1.0)
    p, r = precision_recall(cm, 2)
    close(p, 1.0)
    close(r, 2 / 3)


if __name__ == "__main__":
    print("Part 1: the perceptron")
    check("predict: above 0 gives 1, below 0 gives 0", predict_fires)
    check("predict: exactly 0 gives 0", predict_zero)
    check("train_epoch: one correction (the lecture's example)", epoch_one_mistake)
    check("train_epoch: no change when the answer is right", epoch_no_mistake)
    check("train_epoch: the first epoch of OR", epoch_or)
    check("train: OR is learned in 4 epochs", learn_or)
    check("the six flowers of the paper exercise", six_flowers)
    check("setosa against the rest: 9 mistakes, then none", setosa_all)
    print("Part 2: scikit-learn")
    try:
        import sklearn  # type: ignore[import-untyped]  # noqa: F401
    except ImportError:
        print("  scikit-learn is not installed: run  python -m pip install scikit-learn")
    else:
        check("split: 112 + 38 flowers, each species in its share", split_sizes)
        check("make_models: a Perceptron and an MLPClassifier, with the settings", models_made)
        check("fit_and_score: trains, then scores on both sets", fit_score)
        check("confusion: rows are the true classes", confusion_counts)
        check("precision_recall: from the columns and the rows", precision_recall_values)
