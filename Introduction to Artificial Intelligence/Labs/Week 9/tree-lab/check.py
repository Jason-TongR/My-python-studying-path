"""Check your work: run  python check.py  in this folder.

Each test reports OK, FAIL (with what went wrong), or "not done yet" when the function it tests
has not been written. The tests of parts 2 and 3 need scikit-learn.
"""
from collections.abc import Callable

from data import Passenger, load_titanic
from questions import QUESTIONS, all_questions, best, gini, grow, score, split, accuracy


def close(got: float, expected: float, tolerance: float = 1e-6) -> None:
    assert abs(got - expected) <= tolerance, f"expected {expected}, got {got}"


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


def person(survived: int, sex: str, age: float | None = 30.0) -> Passenger:
    return Passenger(survived=survived, ticket_class=3, sex=sex, age=age, siblings_spouses=0,
                     parents_children=0, fare=8.0, port="S")


# four women (2 survived) and six men (none survived)
TEN = [person(1, "female"), person(0, "male"), person(0, "female"), person(0, "male"), person(1, "female"),
       person(0, "male"), person(0, "female"), person(0, "male"), person(0, "male"), person(0, "male")]
FEMALE = QUESTIONS[0]


# ------------------------------------------------------------------ part 1: questions

def gini_values() -> None:
    close(gini([1, 1, 1]), 0.0)
    close(gini([0, 1, 1, 0]), 0.5)
    close(gini([0, 1, 2]), 2 / 3)
    close(gini([1, 0, 0, 0]), 0.375)


def gini_empty() -> None:
    close(gini([]), 0.0)


def split_groups() -> None:
    yes, no = split(TEN, FEMALE)
    assert yes == [TEN[i] for i in (0, 2, 4, 6)], "yes should hold the 4 women, in their order"
    assert no == [TEN[i] for i in (1, 3, 5, 7, 8, 9)], "no should hold the 6 men, in their order"


def score_ten() -> None:
    # 4 women, 2 survived (G = 0.5), and 6 men, none survived (G = 0): 0.4 × 0.5 + 0.6 × 0 = 0.2
    close(score(TEN, FEMALE), 0.2)


def score_no_split() -> None:
    # a question that everyone answers yes leaves the group as it was: its score is the group's G
    close(score(TEN, ("everyone", lambda p: True)), gini([p.survived for p in TEN]))


def best_lowest() -> None:
    nobody: tuple[str, Callable[[Passenger], bool]] = ("nobody", lambda p: False)
    question, s = best(TEN, [nobody, FEMALE])
    assert question[0] == "sex is female", f"expected sex is female (0.2), got {question[0]} ({s})"
    close(s, 0.2)


def best_first_of_ties() -> None:
    same = ("the same question, again", FEMALE[1])
    question, _ = best(TEN, [FEMALE, same])
    assert question[0] == "sex is female", "when questions tie, best should keep the first of them"


def titanic_root() -> None:
    passengers = load_titanic()
    question, s = best(passengers, all_questions(passengers))
    assert question[0] == "sex is female", f"expected sex is female as the first question, got {question[0]}"
    close(s, 0.333365, tolerance=1e-5)


def titanic_tree() -> None:
    passengers = load_titanic()
    tree = grow(passengers, all_questions, 3)
    close(accuracy(tree, passengers), 737 / 891)


# ------------------------------------------------------------------ part 2: scikit-learn

def tree_settings() -> None:
    from learn import make_tree
    tree = make_tree(4)
    assert type(tree).__name__ == "DecisionTreeClassifier", "make_tree should give a DecisionTreeClassifier"
    assert tree.max_depth == 4, f"max_depth should be the depth, got {tree.max_depth}"
    assert tree.criterion == "gini" and tree.min_samples_leaf == 1, "use criterion and min_leaf, as given"
    assert tree.random_state == 0, "random_state should be 0"
    other = make_tree(None, "entropy", 5)
    assert other.max_depth is None and other.criterion == "entropy" and other.min_samples_leaf == 5, \
        "make_tree(None, 'entropy', 5) should have no depth limit, entropy and min_samples_leaf=5"


def lecture_numbers() -> None:
    from data import titanic_table
    from learn import cross_val, make_tree
    X, y = titanic_table(load_titanic())
    train, test = cross_val(make_tree(3), X, y)
    close(train, 0.8278, tolerance=0.0005)
    close(test, 0.8164, tolerance=0.0005)  # the lecture: 81.6% on new passengers


# ------------------------------------------------------------------ part 3: designed questions

def difference_column() -> None:
    import numpy as np
    from design import with_difference
    X = np.array([[0.2, 0.5], [0.9, 0.1]])
    D = with_difference(X)
    assert D.shape == (2, 3), f"expected 2 rows and 3 columns, got the shape {D.shape}"
    assert np.allclose(D[:, :2], X), "the first two columns should be x and y, unchanged"
    assert np.allclose(D[:, 2], [0.3, -0.8]), f"the third column should be y - x: [0.3, -0.8], got {D[:, 2]}"


def designed_values() -> None:
    from design import designed_inputs
    passengers = load_titanic()
    # passenger 0: a man of 22 with 1 sibling or spouse; 1: a woman of 38; 7: a boy of 2 with 4 relatives
    for index, expected in ((0, [1.0, 0.0]), (1, [1.0, 1.0]), (7, [4.0, 1.0])):
        got = designed_inputs(passengers[index])[:2]
        assert got == expected, f"passenger {index}: expected {expected}, got {got}"
    unknown = designed_inputs(person(0, "male", age=None))[:2]
    assert unknown == [0.0, 0.0], f"a man of unknown age, travelling alone: expected [0.0, 0.0], got {unknown}"


def distance_column() -> None:
    import numpy as np
    from design import with_distance
    D = with_distance(np.array([[0.5, 0.5], [0.8, 0.1]]))
    assert D.shape == (2, 3), f"expected 2 rows and 3 columns, got the shape {D.shape}"
    assert np.allclose(D[:, 2], [0.0, 0.25]), f"the third column should be [0.0, 0.25], got {D[:, 2]}"


if __name__ == "__main__":
    print("Part 1: questions")
    check("gini: pure, half and half, three classes", gini_values)
    check("gini: an empty group", gini_empty)
    check("split: the yes and the no groups, in order", split_groups)
    check("score: 4 women (2 survived) and 6 men (none): 0.2", score_ten)
    check("score: a question that does not split", score_no_split)
    check("best: the lowest score", best_lowest)
    check("best: the first of tied questions", best_first_of_ties)
    check("the Titanic: the first question is sex is female, 0.333", titanic_root)
    check("the Titanic: the tree of depth 3 is right on 737 of 891", titanic_tree)
    print("Parts 2 and 3: scikit-learn")
    try:
        import sklearn  # type: ignore[import-untyped]  # noqa: F401
    except ImportError:
        print("  scikit-learn is not installed: run  python -m pip install scikit-learn")
    else:
        check("make_tree: a DecisionTreeClassifier with the settings", tree_settings)
        check("cross_val: the lecture's 81.6% for depth 3", lecture_numbers)
        check("with_difference: the column y - x", difference_column)
        check("designed_inputs: family aboard, woman or child", designed_values)
        check("with_distance (if you have time): the squared distance", distance_column)
