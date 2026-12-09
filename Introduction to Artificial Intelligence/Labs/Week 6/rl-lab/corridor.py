"""A tiny corridor, for the step-by-step example of the lecture: cells 1, 2 and 3, then the
goal, cell 4. The agent starts in cell 1. Reaching the goal gives a reward of +10 and ends the
episode; every other move gives 0. Moving left from cell 1 leaves the agent where it is."""
from mdp import MDP


class Corridor(MDP[int, str]):
    def states(self) -> list[int]:
        return [1, 2, 3, 4]

    def is_terminal(self, state: int) -> bool:
        return state == 4

    def transitions(self, state: int, action: str) -> list[tuple[float, int, float]]:
        nxt = min(state + 1, 4) if action == "right" else max(state - 1, 1)
        return [(1.0, nxt, 10.0 if nxt == 4 else 0.0)]

    def reset(self) -> int:
        return 1

    def actions(self, state: int) -> list[str]:
        return ["left", "right"]

    def step(self, state: int, action: str) -> tuple[int, float, bool]:
        """Every move is certain here, so there is nothing to draw at random."""
        _, nxt, reward = self.transitions(state, action)[0]
        return nxt, reward, self.is_terminal(nxt)
