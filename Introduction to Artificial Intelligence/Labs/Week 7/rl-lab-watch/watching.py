"""Watching Q-learning learn: the world drawn as text after every step of an episode, with the
update that the step made to the Q-table, and what the agent has learned so far.

Watching wraps an environment: it passes reset and step on unchanged, and draws each step on
the way. So it works with YOUR q_learning, unchanged: main.py gives it a Watching environment
instead of the real one, for the episodes it shows. Nothing to write here.
"""
import os
import sys
import time
from collections.abc import Callable

from environment import A, Environment, S
from gridworld import ARROWS, Cell, GridWorld
from qtable import QTable


def frame(text: str, delay: float) -> None:
    """Show one picture of an animation: in a terminal, in place of the previous one."""
    if sys.stdout.isatty():
        if os.name == "nt":
            os.system("")             # lets Windows' console understand the escape codes below
        sys.stdout.write("\033[2J\033[H" + text + "\n")
    else:
        sys.stdout.write(text + "\n\n")
    sys.stdout.flush()
    time.sleep(delay)


def beside(left: list[str], right: list[str], gap: int = 4) -> list[str]:
    """Two blocks of text side by side."""
    width = max((len(line) for line in left), default=0) + gap
    height = max(len(left), len(right))
    left = left + [""] * (height - len(left))
    right = right + [""] * (height - len(right))
    return [f"{a:{width}}{b}".rstrip() for a, b in zip(left, right)]


def q_line(q: QTable[S, A], state: S, actions: list[A]) -> str:
    """The Q-values of state, the greedy action's in brackets (the first, if several are equal)."""
    best = max(actions, key=lambda a: q.get(state, a))
    return "  ".join(f"[{a} {q.get(state, a):.2f}]" if a == best else f"{a} {q.get(state, a):.2f}" for a in actions)


class Watching(Environment[S, A]):
    """Passes everything on to env, and draws every step: the picture of the world, the action,
    its reward, how the step before changed the Q-table q (Q-learning updates after step
    returns, so the update is shown at the next step), and the table given by `learned`.
    The first `slow` steps of an episode are shown for `delay` seconds each, the others for
    `fast` seconds."""

    def __init__(self, env: Environment[S, A], q: QTable[S, A], title: str, picture: Callable[[S], list[str]],
                 learned: Callable[[], list[str]], delay: float, fast: float, slow: int = 12) -> None:
        self.env, self.q, self.title = env, q, title
        self.picture, self.learned = picture, learned
        self.delay, self.fast, self.slow = delay, fast, slow
        self.last: tuple[S, A, float] | None = None
        self.where: S | None = None
        self.steps = 0
        self.total = 0.0

    def draw(self, state: S, heading: str, notes: list[str], delay: float) -> None:
        lines = [heading, ""] + beside(self.picture(state), notes) + [""] + self.learned()
        frame("\n".join(lines), delay)

    def reset(self) -> S:
        state = self.env.reset()
        self.last, self.steps, self.total = None, 0, 0.0
        actions = self.env.actions(state)
        self.draw(state, f"{self.title}, start", ["", "", "Q here:  " + q_line(self.q, state, actions)], self.delay)
        return state

    def actions(self, state: S) -> list[A]:
        return self.env.actions(state)

    def step(self, state: S, action: A) -> tuple[S, float, bool]:
        update = ""
        if self.last is not None:
            s, a, before = self.last
            update = f"last update:  Q({s}, {a})  {before:.2f} -> {self.q.get(s, a):.2f}"
        nxt, reward, done = self.env.step(state, action)
        self.where = nxt
        self.steps += 1
        self.total += reward
        self.last = (state, action, self.q.get(state, action))
        notes = [f"action: {action}, reward {reward:g}", f"total so far: {self.total:g}", "", update]
        notes.append("the episode is over" if done else "Q here:  " + q_line(self.q, nxt, self.env.actions(nxt)))
        faster = self.steps > self.slow and not done
        heading = f"{self.title}, step {self.steps}" + ("  (faster now)" if faster else "")
        self.draw(nxt, heading, notes, self.fast if faster else self.delay)
        return nxt, reward, done

    def end(self) -> None:
        """After the episode: its last update, which no step showed."""
        if self.last is None or self.where is None:
            return
        s, a, before = self.last
        notes = [f"{self.steps} steps, total reward {self.total:g}", "",
                 f"last update:  Q({s}, {a})  {before:.2f} -> {self.q.get(s, a):.2f}"]
        self.draw(self.where, f"{self.title}, over", notes, 0.0)


# ------------------------------------------------------------------ the corridor

def corridor_picture(cell: int) -> list[str]:
    """The corridor with the agent (A) in cell."""
    marks = ["A" if c == cell else ("G" if c == 4 else " ") for c in (1, 2, 3, 4)]
    return ["+---+---+---+---+", "| " + " | ".join(marks) + " |", "+---+---+---+---+", "  1   2   3   4"]


def corridor_learned(q: QTable[int, str]) -> Callable[[], list[str]]:
    def table() -> list[str]:
        lines = ["the Q-table so far:", f"{'':10}{'Q(left)':>9}{'Q(right)':>10}"]
        lines += [f"cell {c:<5}{q.get(c, 'left'):9.3f}{q.get(c, 'right'):10.3f}" for c in (1, 2, 3)]
        return lines
    return table


# ------------------------------------------------------------------ the grid world

def grid_picture(world: GridWorld) -> Callable[[Cell], list[str]]:
    """The grid with the agent (A): S the start, G the goal, T the trap, ### a wall."""
    def picture(cell: Cell) -> list[str]:
        border = "+" + "---+" * len(world.rows[0])
        lines = [border]
        for r, row in enumerate(world.rows):
            marks = []
            for c, ch in enumerate(row):
                if (r, c) == cell:
                    marks.append(" A ")
                elif ch == "#":
                    marks.append("###")
                else:
                    marks.append(f" {ch if ch in 'SGT' else ' '} ")
            lines += ["|" + "|".join(marks) + "|", border]
        return lines
    return picture


def grid_learned(world: GridWorld, q: QTable[Cell, str]) -> Callable[[], list[str]]:
    """What the agent has learned so far: in each cell, its largest Q-value and the action that
    has it (a dot where no Q-value has changed yet)."""
    def table() -> list[str]:
        lines = ["what the agent has learned so far: the best Q-value of each cell, and its action"]
        for r, row in enumerate(world.rows):
            cells = []
            for c, ch in enumerate(row):
                cell = (r, c)
                if ch == "#":
                    cells.append("   #   ")
                elif cell == world.goal:
                    cells.append("  +10  ")
                elif cell == world.trap:
                    cells.append("  -10  ")
                elif all(q.get(cell, a) == 0 for a in world.actions(cell)):
                    cells.append("   .   ")
                else:
                    best = max(world.actions(cell), key=lambda a: q.get(cell, a))
                    cells.append(f"{q.get(cell, best):5.1f} {ARROWS[best]}")
            lines.append(" ".join(cells))
        return lines
    return table
