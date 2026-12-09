"""The 0/1 knapsack problem: choose items of greatest total value whose total weight does not
exceed the capacity. A candidate is a list of 0s and 1s, one per item: 1 means "take it".
"""
import random

from core.optimization import GeneticProblem, OptimizationProblem

Selection = list[int]


class Knapsack(OptimizationProblem[Selection], GeneticProblem[Selection]):
    """For local search, the cost is minus the fitness."""

    def __init__(self, weights: list[int], values: list[int], capacity: int) -> None:
        self.weights = weights
        self.values = values
        self.capacity = capacity

    def total_weight(self, s: Selection) -> int:
        return sum(w for w, take in zip(self.weights, s) if take)

    def total_value(self, s: Selection) -> int:
        return sum(v for v, take in zip(self.values, s) if take)

    def fitness(self, s: Selection) -> float:
        """The total value if the items fit; if they do not, minus the excess weight, so that
        any candidate that fits beats any candidate that does not."""
        w = self.total_weight(s)
        if w <= self.capacity:
            return self.total_value(s)
        else:
            return self.capacity - w   # negative

    def cost(self, s: Selection) -> float:
        return -self.fitness(s)

    def random_state(self) -> Selection:
        # each item taken with probability 1/2.
        selected = [random.choice([0, 1]) for _ in self.weights]
        return selected

    def neighbors(self, s: Selection) -> list[Selection]:
        # take or leave one item more: one neighbor per item.
        neighbors = []
        for i in range(len(s)):
            neighbor = s.copy()
            neighbor[i] = 1 - neighbor[i]  # flip the selection of item i
            neighbors.append(neighbor)
        return neighbors

    def random_individual(self) -> Selection:
        return self.random_state()

    def crossover(self, parent1: Selection, parent2: Selection) -> Selection:
        # one-point crossover.
        cut = random.randrange(1, len(parent1))
        return parent1[:cut] + parent2[cut:]

    def mutate(self, s: Selection) -> Selection:
        # take or leave one random item.
        element_to_mutate = random.randrange(len(s))
        new_s = s.copy()
        new_s[element_to_mutate] = 1 - new_s[element_to_mutate]
        return new_s
