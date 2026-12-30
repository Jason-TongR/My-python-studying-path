"""Part 1: k-gram models, by counting. A text is a list of words; punctuation marks count as words.

A model says, for each context of k - 1 words, how many times each word comes next. A context is a tuple:
    counts[("the", "united")]["states"] is how many times "states" comes after "the united" (for k = 3).
"""
import random
from collections import Counter, defaultdict

Context = tuple[str, ...]
Model = dict[Context, Counter[str]]


def train(words: list[str], k: int) -> Model:
    """Count every k-gram of the text: its first k - 1 words are the context, the last one comes next."""
    counts: Model = defaultdict(Counter)
    # TODO: for each position i where a k-gram fits, add 1 to counts[context][next word].
    #       words[i:j] is the part of the list from i to j - 1; tuple(...) turns it into a tuple.
    #       When k is 1, the context is the empty tuple, ().
    raise NotImplementedError("train")   # remove this line when you are done


def probability(counts: Model, context: Context, word: str) -> float:
    """P(word | context): of the times that the context was seen, in which share did the word come next?
    If the context was never seen, the answer is 0."""
    # TODO: sum(counts[context].values()) is how many times the context was seen.
    raise NotImplementedError("probability")   # remove this line when you are done


def next_word(counts: Model, context: Context) -> str:
    """A word to come next, chosen at random according to its probability."""
    # TODO: random.choices(a list, their weights)[0] chooses one element of the list.
    raise NotImplementedError("next_word")   # remove this line when you are done
