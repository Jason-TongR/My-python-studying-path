"""Check your work: run  python check.py  in this folder."""
import random
from collections.abc import Callable

import numpy as np

import kgrams
import network
import vectors

TEXT = "the cat sleeps . the cat eats . the dog eats .".split()


def check(name: str, test: Callable[[], None]) -> None:
    try:
        test()
        print(f"  OK            {name}")
    except NotImplementedError as e:
        print(f"  not done yet  {name}   ({e} is not written yet)")
    except AssertionError as e:
        print(f"  FAIL          {name}   ({e})")
    except Exception as e:      # any other error in the code being checked
        print(f"  FAIL          {name}   (error: {type(e).__name__}: {e})")


def equal(got: object, expected: object) -> None:
    assert got == expected, f"expected {expected}, got {got}"


def close(got: float, expected: float) -> None:
    assert abs(got - expected) < 1e-6, f"expected {expected:.4f}, got {got}"


def train_pairs() -> None:
    counts = kgrams.train(TEXT, 2)
    equal(dict(counts[("the",)]), {"cat": 2, "dog": 1})
    equal(sum(sum(c.values()) for c in counts.values()), 11)


def train_others() -> None:
    equal(kgrams.train(TEXT, 1)[()]["the"], 3)
    equal(dict(kgrams.train(TEXT, 3)[("the", "cat")]), {"sleeps": 1, "eats": 1})


def probabilities() -> None:
    counts = kgrams.train(TEXT, 2)
    close(kgrams.probability(counts, ("the",), "cat"), 2 / 3)
    close(kgrams.probability(counts, ("dog",), "sleeps"), 0)
    close(kgrams.probability(counts, ("horse",), "eats"), 0)


def sampling() -> None:
    random.seed(1)
    counts = kgrams.train(TEXT, 2)
    share = [kgrams.next_word(counts, ("the",)) for _ in range(3000)].count("cat") / 3000
    assert 0.6 < share < 0.73, f"cat should come after the about 2/3 of the time, not {share:.0%}"


def one_hots() -> None:
    equal(network.one_hot(1, 4), [0, 1, 0, 0])
    equal(network.one_hot(0, 3), [1, 0, 0])


def pairs() -> None:
    equal(network.examples(TEXT, ["the", "cat", "eats"]), [(0, 1), (0, 1), (1, 2)])


def networks() -> None:
    m = network.make_network(5, 7)
    equal((m.hidden_layer_sizes, m.activation, m.learning_rate_init, m.batch_size, m.max_iter, m.random_state),
          ((5,), "identity", 0.01, 256, 7, 0))


def a_row() -> None:
    class Trained:
        coefs_ = [np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])]
    equal([float(x) for x in network.word_vector(Trained(), 1)], [3.0, 4.0])


SPACE = {"china": np.array([1.0, 0.0]), "chinese": np.array([1.0, 1.0]), "italy": np.array([3.0, 0.0]), "italian": np.array([3.0, 1.1])}


def cosines() -> None:
    close(vectors.similarity(np.array([3.0, 0.0]), np.array([5.0, 0.0])), 1)
    close(vectors.similarity(np.array([1.0, 0.0]), np.array([0.0, 2.0])), 0)
    close(vectors.similarity(np.array([1.0, 1.0]), np.array([2.0, 0.0])), 0.5 ** 0.5)


def analogies() -> None:
    equal([float(x) for x in vectors.analogy(SPACE, "chinese", "china", "italy")], [3.0, 1.0])


def closests() -> None:
    found = vectors.closest(SPACE, np.array([3.0, 1.0]), ["chinese", "china"], 2)
    equal([w for _, w in found], ["italian", "italy"])
    close(found[1][0], 3 / 10 ** 0.5)


if __name__ == "__main__":
    print("Part 1: k-grams")
    check("train: pairs", train_pairs)
    check("train: k = 1 and k = 3", train_others)
    check("probability", probabilities)
    check("next_word", sampling)
    print("Part 2: a neural model")
    check("one_hot", one_hots)
    check("examples", pairs)
    check("make_network", networks)
    check("word_vector", a_row)
    print("Part 3: arithmetic with words")
    check("similarity", cosines)
    check("analogy", analogies)
    check("closest", closests)
