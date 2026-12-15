"""Two treasures, for an experiment on exploration: a small one (+1) two moves to the left of
the start, and a big one (+10) four moves to the right. Moves cost nothing, and reaching either
treasure ends the episode."""
from gridworld import Cell, GridWorld

MAP = "T.S...G"   # T: the small treasure, S: the start, G: the big treasure


class Treasures(GridWorld):
    def __init__(self) -> None:
        super().__init__(0.0, MAP)

    def reward(self, cell: Cell) -> float:
        if cell == self.goal:
            return 10.0
        if cell == self.trap:
            return 1.0
        return 0.0
