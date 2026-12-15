"""A grid world: walk from S to the goal G (+10) without falling into the trap T (-10).
Every move costs 1 (a reward of -1). Walls (#) and the edges of the grid stop the agent.

In a slippery grid, a move goes in the intended direction with probability 1 - slip, and
sideways (to the left or the right of the intended direction) with probability slip / 2 each.
"""
from mdp import MDP

Cell = tuple[int, int]   # (row, col)

MAP = """
....G
.#.#T
.....
S#...
"""

MOVES = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
SIDEWAYS = {"up": ("left", "right"), "down": ("left", "right"), "left": ("up", "down"), "right": ("up", "down")}
ARROWS = {"up": "^", "down": "v", "left": "<", "right": ">"}


def square_map(n: int) -> str:
    """An n x n grid without walls (n >= 2): the start in the bottom-left corner, the goal in the
    top-right corner, and the trap just below the goal. The shortest route takes 2(n - 1) moves."""
    rows = [["."] * n for _ in range(n)]
    rows[n - 1][0] = "S"
    rows[0][n - 1] = "G"
    rows[1][n - 1] = "T"
    return "\n".join("".join(row) for row in rows)


class GridWorld(MDP[Cell, str]):
    def __init__(self, slip: float = 0.0, text: str = MAP) -> None:
        self.rows = text.strip("\n").split("\n")
        self.slip = slip
        self.start = self.find("S")
        self.goal = self.find("G")
        self.trap = self.find("T")

    def find(self, symbol: str) -> Cell:
        for r, line in enumerate(self.rows):
            if symbol in line:
                return (r, line.index(symbol))
        raise ValueError(symbol)

    def states(self) -> list[Cell]:
        """Every cell that is not a wall."""
        return [(r, c) for r, line in enumerate(self.rows) for c, ch in enumerate(line) if ch != "#"]

    def is_terminal(self, cell: Cell) -> bool:
        return cell in (self.goal, self.trap)

    def move(self, cell: Cell, direction: str) -> Cell:
        """Where a move in direction leads: the next cell, or the same one if a wall or the edge
        is in the way."""
        dr, dc = MOVES[direction]
        r, c = cell[0] + dr, cell[1] + dc
        if 0 <= r < len(self.rows) and 0 <= c < len(self.rows[0]) and self.rows[r][c] != "#":
            return (r, c)
        return cell

    def reward(self, cell: Cell) -> float:
        """The reward for arriving in cell."""
        if cell == self.goal:
            return 10.0
        if cell == self.trap:
            return -10.0
        return -1.0

    def transitions(self, cell: Cell, action: str) -> list[tuple[float, Cell, float]]:
        """The model, which a learning agent does NOT know: (probability, next cell, reward)."""
        left, right = SIDEWAYS[action]
        result: list[tuple[float, Cell, float]] = []
        for direction, p in ((action, 1 - self.slip), (left, self.slip / 2), (right, self.slip / 2)):
            if p > 0:
                nxt = self.move(cell, direction)
                result.append((p, nxt, self.reward(nxt)))
        return result

    def reset(self) -> Cell:
        return self.start

    def actions(self, state: Cell) -> list[str]:
        return list(MOVES)


def show(world: GridWorld, values: dict[Cell, float], policy: dict[Cell, str]) -> str:
    """The grid with the value and the action of every cell."""
    lines = []
    for r, line in enumerate(world.rows):
        cells = []
        for c, ch in enumerate(line):
            if ch == "#":
                cells.append("   #   ")
            elif (r, c) == world.goal:
                cells.append("  +10  ")
            elif (r, c) == world.trap:
                cells.append("  -10  ")
            else:
                cells.append(f"{values[(r, c)]:5.1f} {ARROWS[policy[(r, c)]]}")
        lines.append(" ".join(cells))
    return "\n".join(lines)
