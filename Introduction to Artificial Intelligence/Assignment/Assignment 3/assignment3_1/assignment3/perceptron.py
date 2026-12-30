"""Exercise 1: the perceptron, in plain Python.

    output:    1 if w1*x1 + ... + wn*xn + b > 0, else 0
    learning:  after a mistake on an example (x, y), with error = y - output,
               wi <- wi + eta * error * xi    and    b <- b + eta * error
"""


def predict(w: list[float], b: float, x: list[float]) -> int:
    """The output of the perceptron with weights w and bias b for the inputs x."""
    # TODO: the first formula above.
    raise NotImplementedError("predict")   # remove this line when you are done


def train(X: list[list[float]], y: list[int], eta: float, max_epochs: int) -> tuple[list[float], float, list[int]]:
    """Train a perceptron on the examples (X[i], y[i]).

    Start with all the weights and the bias at 0. In each epoch, go through the examples in
    their order, and correct the weights and the bias after each mistake. Stop after an epoch
    without mistakes, or after max_epochs epochs. Do not change X nor y.

    Returns the weights, the bias, and the list with the number of mistakes of each epoch."""
    # TODO: two nested loops, over the epochs and over the examples.
    raise NotImplementedError("train")   # remove this line when you are done
