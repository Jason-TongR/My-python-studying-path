"""The lab's experiments. Run  python main.py  with one of the commands listed in README.md.

Part 1 needs nothing but Python; part 2 needs scikit-learn (python -m pip install scikit-learn).
"""
import sys
from typing import Any

from data import COLUMNS, FEATURES, SPECIES, Example, load_iris, one_against_the_rest
from perceptron import accuracy, predict, train, train_epoch

# ---- settings: change them for the exercises
ETA = 1.0              # part 1: the perceptron's learning rate
MAX_EPOCHS = 1000      # part 1: the most passes over the flowers
HIDDEN = (32,)         # part 2: the network's hidden layers: (32,) is one layer of 32 units, (32, 16) two layers
LEARNING_RATE = 0.001  # part 2: the network's learning rate (its step size)
TRAIN_SIZE = 0         # part 2: train on only this many training examples (0: all of them)


# ======================================================================= part 1

def show_numbers(values: list[float]) -> str:
    return "(" + ", ".join(f"{v:g}" for v in values) + ")"


def hand() -> None:
    """The first six flowers, petals only, setosa against the rest, eta = 1: one step at a time."""
    flowers = load_iris()[:6]
    examples = one_against_the_rest(flowers, "setosa", COLUMNS["petals"])
    w, b = [0.0, 0.0], 0.0
    print("Setosa (1) against the rest (0), inputs: petal length, petal width; eta = 1, start w = (0, 0), b = 0\n")
    print(f"{'flower':<24}{'x':<14}{'y':>3}{'output':>8}{'error':>7}    new w, new b")
    for (measurements, species), (x, y) in zip(flowers, examples):
        output = predict(w, b, x)
        w, b, _ = train_epoch(w, b, [(x, y)], 1.0)
        change = f"{show_numbers([round(v, 2) for v in w])}, {round(b, 2):g}" if output != y else "no change"
        print(f"{species:<24}{show_numbers(x):<14}{y:>3}{output:>8}{y - output:>7}    {change}")


def ascii_plot(examples: list[Example], w: list[float], b: float, names: list[str], label: str) -> None:
    """The examples of a 2-input problem as text: o (output should be 1), x (should be 0), and the line w·x + b = 0 as dots."""
    width, height = 64, 20
    xs = [x[0] for x, _ in examples]
    ys = [x[1] for x, _ in examples]
    x0, x1 = min(xs) - 0.3, max(xs) + 0.3
    y0, y1 = min(ys) - 0.2, max(ys) + 0.2

    def centre(col: int, row: int) -> list[float]:
        return [x0 + (col + 0.5) * (x1 - x0) / width, y1 - (row + 0.5) * (y1 - y0) / height]

    side = [[predict(w, b, centre(c, r)) for c in range(width)] for r in range(height)]
    grid = [[" "] * width for _ in range(height)]
    for r in range(height):
        for c in range(width):
            if (c + 1 < width and side[r][c] != side[r][c + 1]) or (r + 1 < height and side[r][c] != side[r + 1][c]):
                grid[r][c] = "·"
    for x, y in examples:
        c = min(width - 1, int((x[0] - x0) / (x1 - x0) * width))
        r = min(height - 1, int((y1 - x[1]) / (y1 - y0) * height))
        mark = "o" if y == 1 else "x"
        grid[r][c] = mark if grid[r][c] in (" ", "·", mark) else "#"
    print(f"\n{names[1]} (up) against {names[0]} (across): o = {label}, x = the others, # = both, ··· the perceptron's line")
    print(f"{y1:5.1f} +" + "-" * width + "+")
    for r in range(height):
        print("      |" + "".join(grid[r]) + "|")
    print(f"{y0:5.1f} +" + "-" * width + "+")
    print(f"      {x0:<6.1f}{'':{width - 10}}{x1:>6.1f}")


def one_species(species: str, which: str) -> None:
    columns = COLUMNS[which]
    examples = one_against_the_rest(load_iris(), species, columns)
    names = [FEATURES[c] for c in columns]
    w, b, mistakes = train(examples, ETA, MAX_EPOCHS)
    print(f"{species} (1) against the other two species (0); inputs: {', '.join(names)}; eta = {ETA:g}\n")
    shown = mistakes if len(mistakes) <= 12 else mistakes[:10]
    print("mistakes in each epoch: " + ", ".join(str(m) for m in shown) + (" ..." if len(mistakes) > 12 else ""))
    if len(mistakes) > 12:
        print(f"  ... and in the last epochs: {', '.join(str(m) for m in mistakes[-5:])}")
        print(f"  fewest in any epoch: {min(mistakes)}, most: {max(mistakes)}, total: {sum(mistakes):,}")
    if mistakes[-1] == 0:
        print(f"learned in {len(mistakes)} epochs, after {sum(mistakes):,} corrections in all")
    else:
        print(f"still making mistakes after {len(mistakes)} epochs")
    print(f"final weights {show_numbers([round(v, 2) for v in w])}, bias {round(b, 2):g}; "
          f"right on {accuracy(w, b, examples):.0%} of the 150 flowers")
    if len(columns) == 2:
        ascii_plot(examples, w, b, names, species)


# ======================================================================= part 2

def iris_data() -> tuple[Any, Any, list[str]]:
    import numpy as np
    flowers = load_iris()
    X = np.array([m for m, _ in flowers])
    y = np.array([SPECIES.index(s) for _, s in flowers])
    return X, y, SPECIES


def digits_data() -> tuple[Any, Any, list[str]]:
    from sklearn.datasets import load_digits  # type: ignore[import-untyped]
    digits = load_digits()
    return digits.data, digits.target, [str(d) for d in range(10)]


def prepare(X: Any, y: Any) -> tuple[Any, Any, Any, Any]:
    """Splits with your split, keeps TRAIN_SIZE training examples if set, and rescales every input
    to mean 0 and spread 1, using the training set's means and spreads."""
    from learn import split
    X_train, X_test, y_train, y_test = split(X, y)
    if TRAIN_SIZE:
        X_train, y_train = X_train[:TRAIN_SIZE], y_train[:TRAIN_SIZE]
    mean, spread = X_train.mean(axis=0), X_train.std(axis=0)
    spread[spread == 0] = 1.0
    return (X_train - mean) / spread, (X_test - mean) / spread, y_train, y_test


def print_matrix(cm: Any, names: list[str]) -> None:
    w = max(4, max(len(n) for n in names) + 1)
    print(" " * 12 + "predicted:")
    print(f"{'true':<12}" + "".join(f"{n[:w - 1]:>{w}}" for n in names))
    for name, row in zip(names, cm):
        print(f"{name:<12}" + "".join(f"{v:>{w}}" for v in row))


def compare(dataset: str) -> None:
    from learn import confusion, fit_and_score, make_models, precision_recall
    X, y, names = iris_data() if dataset == "iris" else digits_data()
    X_train, X_test, y_train, y_test = prepare(X, y)
    print(f"{dataset}: {len(X)} examples, {X.shape[1]} inputs, {len(names)} classes; "
          f"{len(X_train)} for training, {len(X_test)} for testing")
    print(f"network: hidden layers {HIDDEN}, learning rate {LEARNING_RATE:g}\n")
    models = make_models(HIDDEN, LEARNING_RATE)
    print(f"{'':<12}{'training':>10}{'test':>8}")
    for name, model in models.items():
        train_acc, test_acc = fit_and_score(model, X_train, y_train, X_test, y_test)
        print(f"{name:<12}{train_acc:>10.1%}{test_acc:>8.1%}")
    for name, model in models.items():
        cm = confusion(model, X_test, y_test)
        print(f"\nconfusion matrix of the {name}, on the test set:")
        print_matrix(cm, names)
    print(f"\n{'':<12}" + "".join(f"{name:>22}" for name in models))
    print(f"{'class':<12}" + f"{'precision':>11}{'recall':>11}" * len(models))
    cms = [confusion(m, X_test, y_test) for m in models.values()]
    for k, name in enumerate(names):
        print(f"{name:<12}" + "".join(f"{p:>11.0%}{r:>11.0%}" for p, r in (precision_recall(cm, k) for cm in cms)))


def mistakes() -> None:
    """The test digits that the network gets wrong, drawn as text."""
    from learn import make_models
    X, y, _ = digits_data()
    X_train, X_test, y_train, y_test = prepare(X, y)
    from learn import split
    raw_test = split(X, y)[1]
    model = make_models(HIDDEN, LEARNING_RATE)["network"]
    model.fit(X_train, y_train)
    predicted = model.predict(X_test)
    wrong = [i for i in range(len(y_test)) if predicted[i] != y_test[i]]
    print(f"The network gets {len(wrong)} of the {len(y_test)} test digits wrong. "
          f"Each is an 8 x 8 image, with ink from 0 (blank) to 16 (@):\n")
    shades = " .:-=+*#%@"
    for start in range(0, len(wrong), 4):
        group = wrong[start:start + 4]
        print("   ".join(f"is {y_test[i]}, said {predicted[i]}".ljust(16) for i in group))
        for r in range(8):
            print("   ".join("".join(shades[min(9, int(v * 10 / 17))] * 2 for v in raw_test[i][r * 8:r * 8 + 8])
                           for i in group))
        print()


# ======================================================================= the commands

def main(args: list[str]) -> None:
    command = args[0] if args else ""
    if command == "hand":
        hand()
    elif command in SPECIES:
        which = args[1] if len(args) > 1 else "all"
        if which not in COLUMNS:
            sys.exit(f"use one of: {', '.join(COLUMNS)}")
        one_species(command, which)
    elif command in ("iris", "digits"):
        compare(command)
    elif command == "mistakes":
        mistakes()
    else:
        print(__doc__)
        print("commands: hand | setosa, versicolor or virginica [all | petals | sepals] | iris | digits | mistakes")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except NotImplementedError as e:
        sys.exit(f"{e} is not written yet (run  python check.py  to test your functions)")
    except ImportError as e:
        sys.exit(f"{e}: part 2 needs scikit-learn; install it with  python -m pip install scikit-learn")
