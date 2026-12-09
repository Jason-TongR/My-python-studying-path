"""Nim with one pile, as in lecture 5: each player in turn takes 1, 2 or 3 sticks, and whoever
takes the last stick wins. The agent learns to play against a fixed opponent, whose replies
happen inside step: for the agent, the opponent is simply part of the environment."""
import random
from collections.abc import Callable

from environment import Environment

Opponent = Callable[[int], int]   # sticks left -> sticks taken


def random_opponent(sticks: int) -> int:
    return random.randint(1, min(3, sticks))


def perfect_opponent(sticks: int) -> int:
    """The minimax strategy: leave a multiple of 4 whenever possible."""
    return sticks % 4 if sticks % 4 else random.randint(1, min(3, sticks))


class Nim(Environment[int, int]):
    """A state is the number of sticks left when it is the agent's turn. Rewards: +1 when the
    agent takes the last stick, -1 when the opponent does, 0 otherwise."""

    def __init__(self, opponent: Opponent, max_sticks: int = 20) -> None:
        self.opponent = opponent
        self.max_sticks = max_sticks

    def reset(self) -> int:
        """Every episode starts from a random number of sticks, so that every state is visited."""
        return random.randint(1, self.max_sticks)

    def actions(self, state: int) -> list[int]:
        return [take for take in (1, 2, 3) if take <= state]

    def step(self, state: int, action: int) -> tuple[int, float, bool]:
        left = state - action
        if left == 0:
            return 0, 1.0, True               # the agent took the last stick
        left -= self.opponent(left)
        if left == 0:
            return 0, -1.0, True              # the opponent took the last stick
        return left, 0.0, False
