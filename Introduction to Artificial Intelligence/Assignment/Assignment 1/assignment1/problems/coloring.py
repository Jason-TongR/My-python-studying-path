"""Graph coloring: give each node of a graph one of k colors, so that no edge joins two nodes
of the same color. A candidate is a list of colors (0 to k - 1), one per node.
"""
import random

from core.optimization import GeneticProblem, OptimizationProblem

Coloring = list[int]


class GraphColoring(OptimizationProblem[Coloring], GeneticProblem[Coloring]):
    """The cost is the number of conflicts: edges whose two ends have the same color. The
    fitness is the number of edges without a conflict."""

    def __init__(self, n: int, edges: list[tuple[int, int]], k: int) -> None:
        self.n = n
        self.edges = edges
        self.k = k

    def conflicts(self, c: Coloring) -> int:
        conflict_count = 0
        for u, v in self.edges:
            if c[u] == c[v]:
                conflict_count += 1
        return conflict_count

    def cost(self, c: Coloring) -> float:
        return self.conflicts(c)

    def fitness(self, c: Coloring) -> float:
        return len(self.edges) - self.conflicts(c)

    def random_state(self) -> Coloring:
        return [random.randrange(self.k) for _ in range(self.n)]

    def neighbors(self, c: Coloring) -> list[Coloring]:
        # give one node another color: n * (k - 1) neighbors.
        coloring_neighbors = []
        for node in range(self.n):
            for color in range(self.k):
                if color != c[node]:
                    neighbor = c.copy()
                    neighbor[node] = color
                    coloring_neighbors.append(neighbor)
        return coloring_neighbors

    def random_individual(self) -> Coloring:
        return self.random_state()

    def crossover(self, parent1: Coloring, parent2: Coloring) -> Coloring:
        # uniform crossover: each node takes its color from either parent,
        # at random.
        return [random.choice([color1, color2]) for color1, color2 in zip(parent1, parent2)]

    def mutate(self, c: Coloring) -> Coloring:
        # give one random node a random color.
        random_node = random.randrange(self.n)
        new_color = random.randrange(self.k)
        new_coloring = c.copy()
        new_coloring[random_node] = new_color
        return new_coloring
