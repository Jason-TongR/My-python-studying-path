"""Local search for any OptimizationProblem: hill climbing and its variants. Each function
returns the best state found and the number of moves (or steps) it made."""
import random
from collections.abc import Callable
from typing import Optional

from core.optimization import OptimizationProblem, T


def hill_climbing(problem: OptimizationProblem[T], start: Optional[T] = None) -> tuple[T, int]:
    """Steepest descent: move to the best neighbor (ties broken at random) as long as it is
    better than the current state. Starts from start, or from a random state."""
    current = problem.random_state() if start is None else start
    moves = 0
    while True:
        candidates = problem.neighbors(current)
        costs = [problem.cost(c) for c in candidates]
        least = min(costs)
        if least >= problem.cost(current):
            return current, moves
        current = random.choice([c for c, k in zip(candidates, costs) if k == least])
        moves += 1


def stochastic_hill_climbing(problem: OptimizationProblem[T], start: Optional[T] = None) -> tuple[T, int]:
    """Move to a neighbor chosen at random among those better than the current state, until
    no neighbor is better."""
    current = problem.random_state() if start is None else start
    moves = 0
    while True:
        candidates = problem.neighbors(current)
        better_candidates = [c for c in candidates if problem.cost(c) < problem.cost(current)]
        if not better_candidates:
            return current, moves
        current = random.choice(better_candidates)
        moves += 1


def random_restart(problem: OptimizationProblem[T],
                   search: Callable[[OptimizationProblem[T]], tuple[T, int]],
                   restarts: int) -> tuple[T, int]:
    """Run search (which starts from a random state) up to `restarts` times and keep the best
    result; stop early if a state of cost 0 is found. Returns the best state and the total
    number of moves of all the runs."""
    best_state = None
    best_cost = float('inf')
    total_moves = 0
    for _ in range(restarts):
        state, moves = search(problem)
        total_moves += moves
        cost = problem.cost(state)
        if cost < best_cost:
            best_state = state
            best_cost = cost
        if best_cost == 0: # stop early if a state of cost 0 is found
            return best_state, total_moves
    return best_state, total_moves


def local_beam_search(problem: OptimizationProblem[T], k: int, max_steps: int = 1000) -> tuple[T, int]:
    """Local beam search: start from k random states; at each step, keep the k best states
    among all the neighbors of the current k (without duplicates). Stop when the best of them
    is no better than the best state found so far, or after max_steps steps. Returns the best
    state found and the number of steps."""
    # states may be lists, which cannot be put in a set; to remove
    # duplicates, you can compare their tuple(...) versions.
    states = [problem.random_state() for _ in range(k)]
    states.sort(key=problem.cost) # ensure max_steps = 0 or the first step is the best one
    steps = 0
    for _ in range(max_steps):
        neighbors = []
        for state in states:
            neighbors.extend(problem.neighbors(state))
        unique_neighbors = []
        seen = set()
        for n in neighbors:
            t = tuple(n) if isinstance(n, list) else n  # convert to tuple for hashing
            if t not in seen:
                seen.add(t)
                unique_neighbors.append(n)
        unique_neighbors.sort(key=problem.cost)
        new_states = unique_neighbors[:k]
        if not new_states or problem.cost(new_states[0]) >= problem.cost(states[0]):
            return states[0], steps
        states = new_states
        steps += 1
    best_state = states[0]
    return best_state, steps