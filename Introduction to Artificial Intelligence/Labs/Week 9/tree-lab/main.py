"""The lab's experiments. Run  python main.py  with one of the commands listed in README.md.

Part 1 needs nothing but Python; parts 2 to 4 need scikit-learn (python -m pip install scikit-learn).
"""
import sys
from collections.abc import Callable
from typing import Any

from data import (INPUTS, Passenger, digits, diagonal_points, load_titanic, round_points,
                  titanic_table, tumours)
from questions import (MY_QUESTIONS, NUMBER_COLUMNS, QUESTIONS, Node, Question, accuracy,
                       all_questions, best, gini, grow, number_questions, score, split)

# ---- settings: change them for the exercises
DEPTH = 3            # the depth of the trees grown when a command is given no depth
CRITERION = "gini"   # extra: "entropy" scores the questions by entropy instead of Gini impurity
MIN_LEAF = 1         # extra: the fewest examples that a leaf may hold

Array = Any  # a numpy array


# ======================================================================= printing trees

def show_tree(tree: Node, unit: str, positive: str, answers: tuple[str, str], levels: int = 99) -> None:
    """Prints a tree, one node per line: its question (or, for a leaf, its answer), how many examples
    reach it, and the share of them in class 1. Below `levels` levels, the questions are not shown."""
    rows: list[tuple[str, Node]] = []

    def walk(node: Node, lead: str, child_lead: str, level: int) -> None:
        if node.question is None or node.yes is None or node.no is None:
            rows.append((lead + (answers[1] if 2 * node.survived > node.passengers else answers[0]), node))
        elif level == levels:
            rows.append((lead + node.question[0] + "?  ...", node))
        else:
            rows.append((lead + node.question[0] + "?", node))
            walk(node.yes, child_lead + "|-- yes: ", child_lead + "|   ", level + 1)
            walk(node.no, child_lead + "`-- no:  ", child_lead + "    ", level + 1)

    walk(tree, "", "", 0)
    width = max(len(text) for text, _ in rows) + 3
    for text, node in rows:
        units = unit if node.passengers != 1 else unit[:-1]
        print(f"{text:<{width}}{node.passengers:>5} {units}, {node.survived / node.passengers:>4.0%} {positive}")
    if any(text.endswith("?  ...") for text, _ in rows):
        print("(...: more questions below, not shown)")


def from_library(tree: Any, names: list[str]) -> Node:
    """A scikit-learn tree (for two classes, 0 and 1) as a Node, to print it like the trees of part 1.
    Its questions read "input <= threshold": the "yes" branch is the left one."""
    t = tree.tree_

    def build(i: int) -> Node:
        n = int(t.n_node_samples[i])
        counts = t.value[i][0]
        in_class_1 = int(round(float(counts[1] / counts.sum()) * n))
        if t.children_left[i] == -1:
            return Node(n, in_class_1)
        question: Question = (f"{names[t.feature[i]]} <= {t.threshold[i]:.4g}", lambda p: False)
        return Node(n, in_class_1, question, build(int(t.children_left[i])), build(int(t.children_right[i])))

    return build(0)


def number(depth: int | None) -> str:
    return "no limit" if depth is None else str(depth)


# ======================================================================= part 1

GROUPS: dict[str, Callable[[Passenger], bool]] = {
    "all": lambda p: True,
    "men": lambda p: p.sex == "male",
    "women": lambda p: p.sex == "female",
}


def share(group: list[Passenger]) -> str:
    return f"{sum(p.survived for p in group) / len(group):.0%}" if group else "-"


def questions_table(group_name: str) -> None:
    """Every question of QUESTIONS and MY_QUESTIONS, and the best threshold of each number column,
    scored on the chosen group of passengers, best first."""
    group = [p for p in load_titanic() if GROUPS[group_name](p)]
    labels = [p.survived for p in group]
    print(f"{group_name}: {len(group)} passengers, {sum(labels)} of them survived ({sum(labels) / len(group):.1%}); "
          f"Gini impurity {gini(labels):.3f}\n")
    rows: list[tuple[Question, str]] = [(q, "") for q in QUESTIONS] + [(q, "yours") for q in MY_QUESTIONS]
    for column in NUMBER_COLUMNS:
        candidates = number_questions(group, column)
        if candidates:
            rows.append((best(group, candidates)[0], f"best of {len(candidates)}"))
    scored = []
    for question, note in rows:
        yes, no = split(group, question)
        scored.append((score(group, question), question[0], note, yes, no))
    scored.sort(key=lambda row: row[0])
    width = max(len(text) for _, text, _, _, _ in scored) + 2
    print(f"{'question':<{width}}{'':<14}{'yes':>15}{'no':>15}{'score':>9}")
    for s, text, note, yes, no in scored:
        print(f"{text:<{width}}{note:<14}{len(yes):>8} ({share(yes):>4}){len(no):>8} ({share(no):>4}){s:>9.3f}")
    print("\nyes, no: how many passengers answer yes and no, and (in brackets) the share of them who survived.")
    print("score: the Gini impurity of the two groups, averaged by size. Lower is better.")
    print("best of n: the best of the n thresholds tried for that column.")


def grow_tree(depth: int, mine: bool) -> None:
    passengers = load_titanic()

    def candidates(group: list[Passenger]) -> list[Question]:
        return all_questions(group) + (MY_QUESTIONS if mine else [])

    tree = grow(passengers, candidates, depth)
    print(f"A tree of depth {depth}, grown with your functions from all {len(passengers)} passengers. "
          f"At the top it tried {len(candidates(passengers))} questions{', yours included' if mine else ''}.\n")
    show_tree(tree, "passengers", "survived", ("DIED", "SURVIVED"))
    print(f"\nright on {accuracy(tree, passengers):.1%} of these passengers")


# ======================================================================= part 2

def library_tree(depth: int | None) -> None:
    from learn import cross_val, make_tree
    passengers = load_titanic()
    X, y = titanic_table(passengers)
    tree = make_tree(depth, CRITERION, MIN_LEAF)
    tree.fit(X, y)
    print(f"scikit-learn's tree, depth {number(depth)}: {tree.get_n_leaves()} leaves, grown from all {len(y)} passengers.")
    print(f"Its inputs: {', '.join(INPUTS)}.\n")
    show_tree(from_library(tree, INPUTS), "passengers", "survived", ("DIED", "SURVIVED"), levels=4)
    train, test = cross_val(make_tree(depth, CRITERION, MIN_LEAF), X, y)
    print(f"\nright on {tree.score(X, y):.1%} of these passengers")
    print(f"cross-validated: right on {train:.1%} of the training passengers, and on {test:.1%} of new passengers")


def depths() -> None:
    from learn import cross_val, make_tree
    X, y = titanic_table(load_titanic())
    print(f"Trees of every depth on the {len(y)} passengers, cross-validated (10 folds, 5 times).\n")
    print(f"{'depth':>8}{'leaves':>8}{'training':>11}{'new passengers':>17}")
    rows = []
    for depth in [*range(1, 16), None]:
        train, test = cross_val(make_tree(depth, CRITERION, MIN_LEAF), X, y)
        leaves = make_tree(depth, CRITERION, MIN_LEAF).fit(X, y).get_n_leaves()
        rows.append((depth, leaves, train, test))
    top = max(test for _, _, _, test in rows)
    for depth, leaves, train, test in rows:
        print(f"{number(depth):>8}{leaves:>8}{train:>11.1%}{test:>17.1%}{'   <- best' if test == top else ''}")
    print("\nleaves: the leaves of the tree grown from all the passengers.")


# ======================================================================= part 3

def draw_regions(tree: Any, transform: Callable[[Array], Array]) -> None:
    """The tree's answer all over the square, as text: # where it says class 1, . where it says 0."""
    import numpy as np
    width, height = 56, 18
    xs = (np.arange(width) + 0.5) / width
    ys = 1 - (np.arange(height) + 0.5) / height
    centres = np.array([[x, y] for y in ys for x in xs])
    answers = tree.predict(transform(centres)).reshape(height, width)
    print(f"  y=1 +{'-' * width}+")
    for row in answers:
        print("      |" + "".join("#" if a == 1 else "." for a in row) + "|")
    print(f"  y=0 +{'-' * width}+")
    print(f"       x=0{'':>{width - 6}}x=1")


def plane(kind: str, depth: int | None) -> None:
    from design import with_difference, with_distance
    from learn import make_tree
    if kind == "diagonal":
        points, design, name, rule = diagonal_points, with_difference, "y - x", "above the diagonal (y > x)"
    else:
        points, design, name, rule = round_points, with_distance, "squared distance", "inside the circle"
    X_train, y_train = points(400, 0)
    X_test, y_test = points(2000, 1)
    print("400 random points in the square, to grow the tree, and 2,000 new ones to test it.")
    print(f"Class 1: the points {rule}. Trees of depth {number(depth)}.")

    def unchanged(X: Array) -> Array:
        return X

    for transform, names in ((unchanged, ["x", "y"]), (design, ["x", "y", name])):
        tree = make_tree(depth, CRITERION, MIN_LEAF).fit(transform(X_train), y_train)
        print(f"\ninputs {', '.join(names)}: {tree.get_n_leaves()} leaves; right on {tree.score(transform(X_train), y_train):.1%} "
              f"of the training points and {tree.score(transform(X_test), y_test):.1%} of the new points")
        draw_regions(tree, transform)
        if len(names) == 3:
            print()
            show_tree(from_library(tree, names), "points", "in class 1", ("class 0", "class 1"), levels=4)


def designed(depth: int | None) -> None:
    from design import DESIGNED, designed_inputs
    from learn import cross_val, make_tree
    passengers = load_titanic()
    values = designed_inputs(passengers[0])
    if len(values) != len(DESIGNED):
        sys.exit(f"designed_inputs gives {len(values)} values, but DESIGNED names {len(DESIGNED)} inputs: they must match")
    X, y = titanic_table(passengers)
    X2, _ = titanic_table(passengers, designed_inputs)
    print(f"Accuracy on new passengers, cross-validated (10 folds, 5 times), without and with your inputs: "
          f"{', '.join(DESIGNED)}.\n")
    print(f"{'depth':>8}{'without':>10}{'with':>8}")
    for d in [1, 2, 3, 4, 5, 6, None]:
        without = cross_val(make_tree(d, CRITERION, MIN_LEAF), X, y)[1]
        with_them = cross_val(make_tree(d, CRITERION, MIN_LEAF), X2, y)[1]
        print(f"{number(d):>8}{without:>10.1%}{with_them:>8.1%}")
    tree = make_tree(depth, CRITERION, MIN_LEAF).fit(X2, y)
    print(f"\nThe tree of depth {number(depth)}, grown from all the passengers, with your inputs:\n")
    show_tree(from_library(tree, INPUTS + DESIGNED), "passengers", "survived", ("DIED", "SURVIVED"), levels=4)


# ======================================================================= part 4

def tumour_models(width: int) -> dict[str, Any]:
    from sklearn.ensemble import RandomForestClassifier  # type: ignore[import-untyped]
    from sklearn.neural_network import MLPClassifier  # type: ignore[import-untyped]
    from sklearn.pipeline import make_pipeline  # type: ignore[import-untyped]
    from sklearn.preprocessing import StandardScaler  # type: ignore[import-untyped]
    from learn import make_tree
    if width == 2:   # last week's network: one hidden layer of 8 units
        return {"tree, depth 2": make_tree(2), "tree, depth 3": make_tree(3),
                "network, 8 units": make_pipeline(StandardScaler(), MLPClassifier(
                    hidden_layer_sizes=(8,), activation="tanh", solver="lbfgs", alpha=1.0, max_iter=5000, random_state=0))}
    return {"tree, depth 1": make_tree(1), "tree, depth 3": make_tree(3), "tree, no limit": make_tree(None),
            "forest of 200 trees": RandomForestClassifier(n_estimators=200, random_state=0),
            "network, 32 units": make_pipeline(StandardScaler(), MLPClassifier(
                hidden_layer_sizes=(32,), max_iter=2000, random_state=0))}


def tumour_study() -> None:
    from sklearn.model_selection import train_test_split  # type: ignore[import-untyped]
    X, y, names = tumours()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
    print(f"{len(y)} tumours, {y.sum()} of them malignant. Last week's split: {len(y_train)} to train, "
          f"{len(y_test)} to test ({y_test.sum()} of them malignant). Malignant is the positive class.")
    for columns, title in (([0, 1], "Last week's two inputs: mean radius and mean texture"),
                           (list(range(X.shape[1])), f"All {X.shape[1]} measurements")):
        print(f"\n{title}:\n")
        print(f"{'model':<22}{'leaves':>7}{'training':>10}{'test':>8}{'precision':>11}{'recall':>8}"
              f"{'missed':>8}{'false alarms':>14}")
        for name, model in tumour_models(len(columns)).items():
            model.fit(X_train[:, columns], y_train)
            said = model.predict(X_test[:, columns])
            found = int(((said == 1) & (y_test == 1)).sum())
            alarms = int((said == 1).sum())
            missed = int(y_test.sum()) - found
            leaves = str(model.get_n_leaves()) if hasattr(model, "get_n_leaves") else "-"
            print(f"{name:<22}{leaves:>7}{model.score(X_train[:, columns], y_train):>10.1%}{(said == y_test).mean():>8.1%}"
                  f"{found / alarms if alarms else 0:>11.0%}{found / int(y_test.sum()):>8.0%}{missed:>8}{alarms - found:>14}")
    from learn import make_tree
    tree = make_tree(3).fit(X_train, y_train)
    print(f"\nThe tree of depth 3 on all {X.shape[1]} measurements, grown from the {len(y_train)} training tumours:\n")
    show_tree(from_library(tree, names), "tumours", "malignant", ("BENIGN", "MALIGNANT"))


# ======================================================================= extras

def digit_tree() -> None:
    from sklearn.model_selection import train_test_split
    from learn import make_tree
    X, y = digits()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
    tree = make_tree(None, CRITERION, MIN_LEAF).fit(X_train, y_train)
    wrong = int((tree.predict(X_test) != y_test).sum())
    print(f"A tree with no depth limit, grown from last week's {len(y_train)} training digits: depth {tree.get_depth()}, "
          f"{tree.get_n_leaves()} leaves.")
    print(f"Right on {tree.score(X_test, y_test):.1%} of the {len(y_test)} test digits ({wrong} wrong). "
          f"Last week's network: 98.0% (9 wrong).\n")
    t = tree.tree_
    order: list[int] = []
    print("Its first questions (pixel row, column: from 0 to 7, ink from 0 to 16):")

    def walk(i: int, indent: str, label: str, level: int) -> None:
        if t.children_left[i] == -1 or level == 3:
            return
        order.append(int(t.feature[i]))
        row, col = divmod(int(t.feature[i]), 8)
        text = f"{indent}{label}[{len(order)}] ink at pixel ({row}, {col}) <= {t.threshold[i]:.4g}?"
        print(f"{text:<52}{int(t.n_node_samples[i]):>6} digits")
        walk(int(t.children_left[i]), indent + "    ", "yes: ", level + 1)
        walk(int(t.children_right[i]), indent + "    ", "no:  ", level + 1)

    walk(0, "", "", 0)
    print("\nWhere those pixels are (a digit is drawn in this 8 x 8 square):")
    grid = [["." for _ in range(8)] for _ in range(8)]
    for k, pixel in enumerate(order, start=1):
        row, col = divmod(pixel, 8)
        if grid[row][col] == ".":
            grid[row][col] = str(k) if k < 10 else "+"
    for row_marks in grid:
        print("   " + " ".join(row_marks))


# ======================================================================= the commands

def depth_argument(args: list[str], default: int | None) -> int | None:
    if len(args) < 2:
        return default
    if args[1] in ("none", "no", "unlimited"):
        return None
    if not args[1].isdigit() or int(args[1]) < 1:
        sys.exit("give the depth as a whole number from 1 on, or  none  for no limit")
    return int(args[1])


def main(args: list[str]) -> None:
    command = args[0] if args else ""
    if command == "questions":
        group = args[1] if len(args) > 1 else "all"
        if group not in GROUPS:
            sys.exit(f"use one of: {', '.join(GROUPS)}")
        questions_table(group)
    elif command == "grow":
        depth = depth_argument([a for a in args if a != "mine"], DEPTH)
        grow_tree(depth if depth is not None else 99, "mine" in args)
    elif command == "tree":
        library_tree(depth_argument(args, DEPTH))
    elif command == "depths":
        depths()
    elif command in ("diagonal", "round"):
        plane(command, depth_argument(args, 4))
    elif command == "designed":
        designed(depth_argument(args, 2))
    elif command == "tumours":
        tumour_study()
    elif command == "digits":
        digit_tree()
    else:
        print(__doc__)
        print("commands: questions [all | men | women] | grow [depth] [mine] | tree [depth | none] | depths |\n"
              "          diagonal [depth] | designed [depth] | tumours | round [depth] | digits")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except NotImplementedError as e:
        sys.exit(f"{e} is not written yet (run  python check.py  to test your functions)")
    except ImportError as e:
        sys.exit(f"{e}: this part needs scikit-learn; install it with  python -m pip install scikit-learn")
