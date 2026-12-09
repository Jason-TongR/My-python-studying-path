"""A generic genetic algorithm for any GeneticProblem, and selection schemes."""
import random
from collections.abc import Callable

from core.optimization import GeneticProblem, T

Selection = Callable[[list[T], list[float]], T]   # (population, fitness scores) -> a parent


def tournament_selection(k: int) -> Selection[T]:
    """Tournaments of k: the fittest of k individuals chosen at random wins."""
    def select(population: list[T], scores: list[float]) -> T:
        contestants = random.sample(range(len(population)), k)
        return population[max(contestants, key=lambda i: scores[i])]
    return select


def roulette_selection(population: list[T], scores: list[float]) -> T:
    """Fitness-proportionate selection; the scores must not be negative, nor all zero."""
    return random.choices(population, weights=scores)[0]


def rank_selection(population: list[T], scores: list[float]) -> T:
    """Rank selection: rank the individuals from the worst (rank 1) to the best (rank N), and
    choose one with probability proportional to its rank. Works with any scores, including
    negative ones."""   
    population_with_scores = list(zip(population, scores))
    population_with_scores.sort(key=lambda x: x[1])
    population = [individual for individual, score in population_with_scores]
    return random.choices(population, weights=range(1, len(population) + 1))[0]


def evolve(problem: GeneticProblem[T], population_size: int, generations: int,
           select: Selection[T], mutation_rate: float, elite: int = 1) -> tuple[T, list[float]]:
    """Evolve a random population for the given number of generations. In each generation,
    the `elite` fittest individuals pass unchanged to the next one; every other child is the
    crossover of two selected parents, mutated with probability mutation_rate. Returns the
    best individual of the last generation, and the best fitness of each generation (from the
    initial population to the last one: generations + 1 values)."""
    # use only the four methods of GeneticProblem, so that the same evolve
    # works for every problem.
    population = [problem.random_individual() for _ in range(population_size)]
    best_fitness = []
    for _ in range(generations):
        scores = [problem.fitness(individual) for individual in population]
        population_with_scores = list(zip(population, scores))
        population_with_scores.sort(key=lambda x: x[1], reverse=True)
        elites = [individual for individual, score in population_with_scores][:elite]
        best_fitness.append(population_with_scores[0][1])
        next_gen_population = elites
        while len(next_gen_population) < population_size:
            parent1 = select(population, scores)
            parent2 = select(population, scores)
            children = problem.crossover(parent1, parent2)
            if random.random() < mutation_rate:
                children = problem.mutate(children)
            next_gen_population.append(children)
        population = next_gen_population
    scores = [problem.fitness(individual) for individual in population]
    population_with_scores = list(zip(population, scores))
    population_with_scores.sort(key=lambda x: x[1], reverse=True)
    best_fitness.append(population_with_scores[0][1])
    return population_with_scores[0][0], best_fitness