"""Part 2: a neural model that predicts the next word, with scikit-learn.

Input: the one-hot vector of a word. A hidden layer. Output: a probability for each word.
The vocabulary is a list with the 400 most frequent words: for the network, a word is a position in it.
"""
from typing import Any

from sklearn.neural_network import MLPClassifier  # type: ignore[import-untyped]

Network = Any      # a network of scikit-learn


def one_hot(position: int, size: int) -> list[int]:
    """A list of this size, all 0 except a 1 at this position."""
    # TODO: for example, one_hot(1, 4) is [0, 1, 0, 0].
    raise NotImplementedError("one_hot")   # remove this line when you are done


def examples(words: list[str], vocabulary: list[str]) -> list[tuple[int, int]]:
    """The examples to learn from: a pair (position of a word, position of the next word) for each two
    neighbouring words of the text. Leave out the pairs with a word that is not in the vocabulary."""
    position = {word: i for i, word in enumerate(vocabulary)}
    # TODO: zip(words, words[1:]) gives the pairs of neighbours; "w in position" says if w is there.
    raise NotImplementedError("examples")   # remove this line when you are done


def make_network(units: int, epochs: int) -> Network:
    """A network, not trained yet, with one hidden layer of this many units."""
    # TODO: an MLPClassifier with hidden_layer_sizes=(units,), activation="identity" (the
    #       hidden units just add), learning_rate_init=0.01, batch_size=256, max_iter=epochs, random_state=0.
    raise NotImplementedError("make_network")   # remove this line when you are done


def word_vector(network: Network, position: int) -> Any:
    """The vector that the trained network has learned for the word at this position of the vocabulary."""
    # TODO: network.coefs_[0] is the matrix of weights from the inputs to the hidden layer.
    #       What does one-hot x matrix do?
    raise NotImplementedError("word_vector")   # remove this line when you are done
