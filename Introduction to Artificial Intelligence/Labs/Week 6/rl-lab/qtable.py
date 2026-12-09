"""The table of Q-values, used both by planning (part 1) and by Q-learning (part 2)."""
import random
from typing import Generic

from environment import A, S


class QTable(Generic[S, A]):
    """The table of Q-values Q(s, a); a value never set is 0."""

    def __init__(self) -> None:
        self.values: dict[tuple[S, A], float] = {}

    def get(self, state: S, action: A) -> float:
        return self.values.get((state, action), 0.0)

    def set(self, state: S, action: A, value: float) -> None:
        self.values[(state, action)] = value

    def best_value(self, state: S, actions: list[A]) -> float:
        """max over the actions of Q(state, a): the value of state if we act greedily."""
        return max(self.get(state, a) for a in actions)

    def best_action(self, state: S, actions: list[A]) -> A:
        """An action with the highest Q-value (ties broken at random): the greedy action."""
        best = self.best_value(state, actions)
        return random.choice([a for a in actions if self.get(state, a) == best])
