"""Given: the experiments of the assignment, on your team's images. They print what you need for answers.py:

    python experiments.py --team 7                      everything but the final test
    python experiments.py --team 7 --part perceptron    only one part: perceptron, gini, trees, networks
    python experiments.py --team 7 --part final         your best tree and network on the test set: at the end
"""
import argparse
import time
import warnings
from collections.abc import Callable

from clothes import KINDS, draw, pair_examples, team_pairs, team_sets
from models import Model, Settings

LEARN, NEW, EPOCHS = 600, 400, 50


def perceptron_part(team: int) -> None:
    from perceptron import predict, train
    print("== Exercise 1: the perceptron ==\n")
    print(f"Telling two kinds of clothes apart: {LEARN} images to learn from, {NEW} new ones; at most {EPOCHS} epochs.\n")
    weights: list[list[float]] = []
    for first, second in team_pairs(team):
        X, y, new_X, new_y = pair_examples(team, (first, second), LEARN, NEW)
        print(f"{KINDS[first]} (0) or {KINDS[second]} (1)?")
        for eta in (1.0, 0.01):
            w, b, mistakes = train(X, y, eta, EPOCHS)
            right = [sum(predict(w, b, x) == k for x, k in zip(A, c)) / len(c) for A, c in ((X, y), (new_X, new_y))]
            shown = ", ".join(map(str, mistakes[:6])) + (f" ... {mistakes[-1]}" if len(mistakes) > 6 else "")
            print(f"  eta = {eta:<5g} epochs: {len(mistakes):<4} mistakes in each epoch: {shown}")
            print(f"  {'':<12}accuracy: {right[0]:.1%} on the images it learned from, {right[1]:.1%} on the new ones")
            if eta == 1.0:
                weights.append(w)
        print()
    first, second = team_pairs(team)[0]
    print(f"The weights of the first perceptron, as an image: + pushes towards {KINDS[second]}, - towards {KINDS[first]}\n")
    largest = max(abs(v) for v in weights[0]) or 1.0
    for r in range(14):
        row = weights[0][14 * r:14 * r + 14]
        print("   " + " ".join("." if abs(v) < largest / 6 else "+" if v > 0 else "-" for v in row))


def gini_part(team: int) -> None:
    from sklearn.tree import DecisionTreeClassifier  # type: ignore[import-untyped]

    from gini import best_threshold, gini
    print("== Exercise 2: the first question of a tree ==\n")
    print(f"The best question about each of the 196 pixels, for the same {LEARN} images, and the best of all.\n")
    for first, second in team_pairs(team):
        X, y, _, _ = pair_examples(team, (first, second), LEARN, 0)
        found = []
        for pixel in range(196):
            values = [x[pixel] for x in X]
            if len(set(values)) > 1:
                threshold, s = best_threshold(values, y)
                found.append((s, pixel, threshold))
        s, pixel, threshold = min(found)
        print(f"{KINDS[first]} (0) or {KINDS[second]} (1)?   impurity before any question: {gini(y):.3f}")
        print(f"  best question: is pixel (row {pixel // 14}, column {pixel % 14}) <= {threshold:.3f}?   score: {s:.3f}")
        for name, group in (("yes", [k for x, k in zip(X, y) if x[pixel] <= threshold]),
                            ("no", [k for x, k in zip(X, y) if x[pixel] > threshold])):
            print(f"  {name:<4}{group.count(0):>5} {KINDS[first]}, {group.count(1)} {KINDS[second]}")
        library = DecisionTreeClassifier(max_depth=1, random_state=0).fit(X, y).tree_
        size, impurity = library.weighted_n_node_samples, library.impurity
        print(f"  scikit-learn's first question has the score {(size[1] * impurity[1] + size[2] * impurity[2]) / size[0]:.3f}\n")


def settings_table(title: str, make: Callable[..., Model], candidates: list[Settings], team: int) -> None:
    from models import try_model
    X_train, y_train, X_validation, y_validation, _, _ = team_sets(team)
    print(f"== {title} ==\n")
    print("All ten kinds of clothes: 4,000 images to train, 1,000 for validation.\n")
    print(f"{'training':>9}{'validation':>12}{'time':>8}   settings")
    for settings in candidates:
        start = time.time()
        training, validation = try_model(make(**settings), X_train, y_train, X_validation, y_validation)
        print(f"{training:>9.1%}{validation:>12.1%}{time.time() - start:>7.1f}s   "
              + ", ".join(f"{name} = {value}" for name, value in settings.items()), flush=True)


def trees_part(team: int) -> None:
    from models import TREES, make_tree
    settings_table("Exercise 3: decision trees", make_tree, TREES, team)


def networks_part(team: int) -> None:
    from models import NETWORKS, make_network
    settings_table("Exercise 4: neural networks", make_network, NETWORKS, team)


def final_part(team: int) -> None:
    from models import BEST_NETWORK, BEST_TREE, make_network, make_tree, try_model
    X_train, y_train, X_validation, y_validation, X_test, y_test = team_sets(team)
    print("== The final test ==\n")
    print("Your best tree and your best network, on 1,000 test images that you have not used until now.\n")
    print(f"{'':<9}{'training':>9}{'validation':>12}{'test':>8}   settings")
    said = {}
    for name, model, settings in (("tree", make_tree(**BEST_TREE), BEST_TREE),
                                  ("network", make_network(**BEST_NETWORK), BEST_NETWORK)):
        training, validation = try_model(model, X_train, y_train, X_validation, y_validation)
        said[name] = model.predict(X_test)
        print(f"{name:<9}{training:>9.1%}{validation:>12.1%}{(said[name] == y_test).mean():>8.1%}   "
              + ", ".join(f"{key} = {value}" for key, value in settings.items()))
    print("\nBy kind: how many of its test images each model gets right, and the network's most common mistake.\n")
    print(f"{'':<12}{'images':>7}{'tree':>7}{'network':>9}")
    for k, kind in enumerate(KINDS):
        these = y_test == k
        wrong = [int(a) for a in said["network"][these] if a != k]
        worst = max(sorted(set(wrong)), key=wrong.count) if wrong else None
        print(f"{kind:<12}{these.sum():>7}{(said['tree'][these] == k).mean():>7.0%}{(said['network'][these] == k).mean():>9.0%}   "
              + (f"{wrong.count(worst)} taken for {KINDS[worst]}" if worst is not None else "no mistakes"))
    errors = [i for i in range(len(y_test)) if said["network"][i] != y_test[i]][:3]
    print("\nThree of the network's mistakes:\n")
    print("   ".join(f"{KINDS[y_test[i]] + ', it said ' + KINDS[said['network'][i]]:<28}" for i in errors).rstrip())
    for lines in zip(*(draw(X_test[i]) for i in errors)):
        print("   ".join(lines).rstrip())


PARTS = {"perceptron": perceptron_part, "gini": gini_part, "trees": trees_part, "networks": networks_part,
         "final": final_part}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the experiments of assignment 3.")
    parser.add_argument("--team", type=int, required=True, help="your team number")
    parser.add_argument("--part", choices=list(PARTS), help="run only this part")
    args = parser.parse_args()
    # scikit-learn warns when a network stops at max_iter while its error is still falling: expected here
    warnings.filterwarnings("ignore", message=".*Maximum iterations.*")
    for name, part in PARTS.items():
        if args.part == name or (args.part is None and name != "final"):
            try:
                part(args.team)
            except NotImplementedError as e:
                print(f"not written yet: {e}")
            print()


if __name__ == "__main__":
    main()
