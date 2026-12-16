"""The perceptron: one unit with a weight for each input and a bias, that learns from its mistakes.

    output:   1 if w₁x₁ + ... + wₙxₙ + b > 0, else 0
    learning: after a mistake on example (x, y), with error = y - output,
              wᵢ ← wᵢ + η · error · xᵢ   and   b ← b + η · error
"""
from data import Example


def predict(w: list[float], b: float, x: list[float]) -> int:
    """The perceptron's output for input x: 1 if the weighted sum plus the bias is above 0, else 0."""
    raise NotImplementedError("predict")


def train_epoch(w: list[float], b: float, examples: list[Example], eta: float) -> tuple[list[float], float, int]:
    """One pass over the examples, in their order, correcting the weights and the bias after each mistake.

    Returns the new weights, the new bias and the number of mistakes made during the pass.
    Do not change the list w that you are given: build a new one.
    """
    raise NotImplementedError("train_epoch")


def train(examples: list[Example], eta: float = 1.0, max_epochs: int = 1000) -> tuple[list[float], float, list[int]]:
    """Given. From w = 0 and b = 0, repeats train_epoch until a pass without mistakes, or max_epochs passes.

    Returns the final weights and bias, and the number of mistakes in each epoch.
    """
    w, b = [0.0] * len(examples[0][0]), 0.0
    mistakes_per_epoch: list[int] = []
    for _ in range(max_epochs):
        w, b, mistakes = train_epoch(w, b, examples, eta)
        mistakes_per_epoch.append(mistakes)
        if mistakes == 0:
            break
    return w, b, mistakes_per_epoch


def accuracy(w: list[float], b: float, examples: list[Example]) -> float:
    """Given. The fraction of the examples that the perceptron gets right."""
    return sum(predict(w, b, x) == y for x, y in examples) / len(examples)
