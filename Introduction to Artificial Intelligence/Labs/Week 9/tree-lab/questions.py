"""Part 1: questions about passengers, and how good each one is.

A question has a text and a test: a function that takes a passenger and answers True (yes) or
False (no). A tree splits a group of passengers in two with a question. A good question leaves
two groups that are each as pure as possible: nearly all survivors, or nearly all not.
"""
from collections.abc import Callable
from dataclasses import dataclass

from data import Passenger

Question = tuple[str, Callable[[Passenger], bool]]   # its text, and its test


def gini(labels: list[int]) -> float:
    """The Gini impurity of a group with these labels: 1 - (p1² + p2² + ... + pk²), where pi is the
    share of label i in the group. An empty group has impurity 0.

    Examples: gini([1, 1, 1]) is 0; gini([0, 1, 1, 0]) is 0.5; gini([0, 1, 2]) is 0.667.
    """
    raise NotImplementedError("gini")


def split(passengers: list[Passenger], question: Question) -> tuple[list[Passenger], list[Passenger]]:
    """The passengers for whom the question's test answers yes (True), and those for whom it
    answers no (False): two lists, each in the order of the passengers."""
    raise NotImplementedError("split")


def score(passengers: list[Passenger], question: Question) -> float:
    """How good the question is for this group, by survival: the Gini impurity of the "yes" group and
    of the "no" group, averaged with weights given by their sizes. Lower is better.

    Example: 10 passengers split into 4 (G = 0.5) and 6 (G = 0) score 4/10 × 0.5 + 6/10 × 0 = 0.2.
    """
    raise NotImplementedError("score")


def best(passengers: list[Passenger], questions: list[Question]) -> tuple[Question, float]:
    """The question with the lowest score for this group, and its score. When several questions
    tie for the lowest score, the first of them in the list."""
    raise NotImplementedError("best")


# ----------------------------------------------------------------- questions of different kinds

QUESTIONS: list[Question] = [
    # about a category
    ("sex is female", lambda p: p.sex == "female"),
    ("boarded at Cherbourg", lambda p: p.port == "C"),
    # about a category with an order
    ("ticket class is 1st", lambda p: p.ticket_class == 1),
    ("ticket class is 1st or 2nd", lambda p: p.ticket_class <= 2),
    # about a number, against a threshold
    ("fare is at most 10 pounds", lambda p: p.fare <= 10),
    ("3 or more siblings or spouses aboard", lambda p: p.siblings_spouses >= 3),
    # about a number that can be unknown
    ("age is known and at most 10", lambda p: p.age is not None and p.age <= 10),
    ("age is unknown", lambda p: p.age is None),
    # about two inputs at once
    ("travelling alone", lambda p: p.siblings_spouses + p.parents_children == 0),
]

# Exercise 3: your own questions. Each one is ("its text", lambda p: a test that gives True or False).
# Can you write one that beats "sex is female" for the first question of the tree?
MY_QUESTIONS: list[Question] = [
    # ("travelling with family", lambda p: p.siblings_spouses + p.parents_children > 0),
]


# ----------------------------------------------------------------- given: the questions a tree tries

NUMBER_COLUMNS = ["ticket_class", "age", "siblings_spouses", "parents_children", "fare"]


def at_most(column: str, threshold: float) -> Question:
    """The question "column <= threshold?". A passenger whose value is unknown (None) answers no."""
    def test(p: Passenger) -> bool:
        value = getattr(p, column)
        return value is not None and bool(value <= threshold)
    return f"{column} <= {threshold:.4g}", test


def boarded_at(port: str, town: str) -> Question:
    """The question "boarded at this port?". A passenger whose port is unknown answers no."""
    return f"boarded at {town}", lambda p: p.port == port


def number_questions(passengers: list[Passenger], column: str) -> list[Question]:
    """Every question "column <= t?" that splits this group, with t halfway between two neighbouring
    values of the column in the group, as scikit-learn does."""
    values = sorted({getattr(p, column) for p in passengers if getattr(p, column) is not None})
    return [at_most(column, (low + high) / 2) for low, high in zip(values, values[1:])]


def all_questions(passengers: list[Passenger]) -> list[Question]:
    """The questions that scikit-learn tries with the lecture's inputs: the sex, each port, and
    every threshold of every number column."""
    questions: list[Question] = [("sex is female", lambda p: p.sex == "female")]
    for port, town in (("C", "Cherbourg"), ("Q", "Queenstown"), ("S", "Southampton")):
        questions.append(boarded_at(port, town))
    for column in NUMBER_COLUMNS:
        questions += number_questions(passengers, column)
    return questions


# ----------------------------------------------------------------- given: growing a tree

@dataclass
class Node:
    """A tree, or a part of one: how many passengers reach it, how many of them survived, and,
    unless it is a leaf, its question and the trees for the "yes" and the "no" groups."""
    passengers: int
    survived: int
    question: Question | None = None
    yes: "Node | None" = None
    no: "Node | None" = None


def grow(passengers: list[Passenger], candidates: Callable[[list[Passenger]], list[Question]],
         depth: int) -> Node:
    """Grows a tree greedily, as scikit-learn does: ask the best of the candidate questions for this
    group, then grow a tree for each of the two groups, one level less deep. A group becomes a
    leaf at depth 0, when all its passengers share one fate, or when no question splits it."""
    survived = sum(p.survived for p in passengers)
    node = Node(len(passengers), survived)
    if depth == 0 or survived in (0, len(passengers)):
        return node
    question, _ = best(passengers, candidates(passengers))
    yes, no = split(passengers, question)
    if yes and no:
        node.question = question
        node.yes = grow(yes, candidates, depth - 1)
        node.no = grow(no, candidates, depth - 1)
    return node


def answer(node: Node, p: Passenger) -> int:
    """The tree's answer for a passenger: follow the questions down to a leaf, which answers with the
    fate of most of its passengers (1: survived, 0: died; a tie counts as died)."""
    while node.question is not None and node.yes is not None and node.no is not None:
        node = node.yes if node.question[1](p) else node.no
    return 1 if 2 * node.survived > node.passengers else 0


def accuracy(node: Node, passengers: list[Passenger]) -> float:
    """The fraction of the passengers whose fate the tree gets right."""
    return sum(answer(node, p) == p.survived for p in passengers) / len(passengers)
