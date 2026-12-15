"""Run the lab's experiments.

Part 1, planning with the model:
    python main.py recursion          Q* by recursion, in the corridor and in the grid world
    python main.py dp                 Q* by dynamic programming, in the grid world
    python main.py sizes              recursion against dynamic programming, on larger and larger grids

Part 2, learning without the model:
    python main.py corridor           the Q-table of the corridor after each of the first episodes
    python main.py grid               Q-learning on the grid world, compared with dynamic programming
    python main.py grid slippery      the same, on a slippery grid

Watching Q-learning learn, step by step (press Enter between the parts):
    python main.py corridor watch     the corridor's first episodes: the lecture's worked example
    python main.py grid watch         the grid world: a few episodes shown, the others learned silently
    python main.py grid watch slippery    the same, on the slippery grid

If you have time:
    python main.py curves             learning curves for several exploration rates
    python main.py treasures          when exploring pays off: a small and a big treasure
    python main.py nim random         learn Nim against a random opponent
    python main.py nim perfect        learn Nim against a perfect (minimax) opponent
"""
import itertools
import random
import sys
import time
from collections.abc import Callable
from typing import TypeVar

from corridor import Corridor
from environment import A, S
from gridworld import Cell, GridWorld, show, square_map
from mdp import MDP
from nim import Nim, perfect_opponent, random_opponent
from planning import greedy_policy, q_iteration, q_recursive, state_values, v_recursive
from qlearning import evaluate, q_learning
from qtable import QTable
from treasures import Treasures
from watching import Watching, corridor_learned, corridor_picture, grid_learned, grid_picture

# Settings: change them and see what happens.
ALPHA, GAMMA, EPSILON = 0.5, 0.9, 0.1      # for the grid world
NIM_EPSILON = 0.1                          # exploration while learning Nim
WATCH_DELAY, WATCH_FAST = 0.6, 0.08        # seconds per picture when watching: the first steps, the others
BUDGET = 3_000_000                         # the most evaluations of the model one computation may use

R = TypeVar("R")


# ---------------------------------------------------------------- measuring the cost of planning

class OutOfBudget(Exception):
    pass


class CountingMDP(MDP[S, A]):
    """An MDP that counts how often its model is used: the calls to transitions, one for every
    Q-value computed. It stops the computation once BUDGET is exceeded."""

    def __init__(self, mdp: MDP[S, A]) -> None:
        self.mdp = mdp
        self.evaluations = 0

    def states(self) -> list[S]:
        return self.mdp.states()

    def is_terminal(self, state: S) -> bool:
        return self.mdp.is_terminal(state)

    def transitions(self, state: S, action: A) -> list[tuple[float, S, float]]:
        self.evaluations += 1
        if self.evaluations > BUDGET:
            raise OutOfBudget()
        return self.mdp.transitions(state, action)

    def reset(self) -> S:
        return self.mdp.reset()

    def actions(self, state: S) -> list[A]:
        return self.mdp.actions(state)


def measure(compute: Callable[[], R], counting: CountingMDP[S, A]) -> tuple[R | None, str, float]:
    """Run compute; return its result (None if it went over BUDGET), the number of evaluations
    of the model it used, and the time it took."""
    start = time.perf_counter()
    try:
        result: R | None = compute()
        evaluations = f"{counting.evaluations:,}"
    except OutOfBudget:
        result, evaluations = None, f"> {BUDGET:,}"
    return result, evaluations, time.perf_counter() - start


def depth(gamma: float, epsilon: float) -> int:
    """How many steps ahead the recursion looks: the first k with gamma**k < epsilon."""
    return next(k for k in itertools.count(1) if gamma ** k < epsilon)


def epsilon_for(gamma: float, steps: int) -> float:
    """An epsilon that makes the recursion look exactly `steps` steps ahead."""
    return float(gamma ** (steps - 0.5))


# ---------------------------------------------------------------- part 1: planning

def recursion() -> None:
    corridor = Corridor()
    pairs = [(s, a) for s in (1, 2, 3) for a in ("left", "right")]
    print(f"Q* in the corridor (gamma {GAMMA}), computed recursively. The lecture's values: Q(1,L) = 7.29,")
    print("Q(1,R) = 8.1, Q(2,L) = 7.29, Q(2,R) = 9, Q(3,L) = 8.1, Q(3,R) = 10 (L: left, R: right).\n")
    print(f"{'epsilon':>8}{'depth':>6} " + "".join(f"{f'Q({s},{a[0].upper()})':>8}" for s, a in pairs)
          + f"{'evaluations':>14}{'seconds':>9}")
    for epsilon in (0.95, 0.85, 0.75, 0.7, 0.5, 0.2, 0.1, 0.05):
        counting = CountingMDP(corridor)
        values, evaluations, seconds = measure(
            lambda: [q_recursive(counting, s, a, GAMMA, epsilon) for s, a in pairs], counting)
        shown = "".join(f"{v:8.2f}" for v in values) if values is not None else f"{'(too expensive)':>48}"
        print(f"{epsilon:8}{depth(GAMMA, epsilon):6} {shown}{evaluations:>14}{seconds:9.2f}")

    world = GridWorld()
    print(f"\nV*(start) in the grid world (gamma {GAMMA}), computed recursively. The lecture's value: 0.63\n")
    print(f"{'epsilon':>8}{'depth':>6}{'V*(start)':>11}{'evaluations':>14}{'seconds':>9}")
    for epsilon in (0.75, 0.6, 0.5, 0.45, 0.4, 0.3):
        grid_counting = CountingMDP(world)
        value, evaluations, seconds = measure(
            lambda: v_recursive(grid_counting, world.start, GAMMA, epsilon), grid_counting)
        shown_value = f"{value:11.2f}" if value is not None else f"{'-':>11}"
        print(f"{epsilon:8}{depth(GAMMA, epsilon):6}{shown_value}{evaluations:>14}{seconds:9.2f}")


def dp() -> None:
    for slip in (0.0, 0.2):
        world = GridWorld(slip)
        counting = CountingMDP(world)
        start = time.perf_counter()
        q, sweeps = q_iteration(counting, GAMMA)
        seconds = time.perf_counter() - start
        name = "slippery grid world" if slip else "grid world"
        print(f"Q* in the {name} (gamma {GAMMA}), by dynamic programming: {sweeps} sweeps, "
              f"{counting.evaluations:,} evaluations, {seconds:.3f} seconds")
        print(show(world, state_values(world, q), greedy_policy(world, q)))
        print()

    world = GridWorld()
    print("V(start) looking k steps ahead, in the grid world: the recursion with depth k, and")
    print("dynamic programming after k sweeps.\n")
    print(f"{'k':>3}{'recursion':>12}{'evaluations':>14}{'k sweeps':>12}{'evaluations':>14}")
    for k in range(1, 10):
        rec = CountingMDP(world)
        value, rec_evaluations, _ = measure(
            lambda: v_recursive(rec, world.start, GAMMA, epsilon_for(GAMMA, k)), rec)
        dyn = CountingMDP(world)
        table, _ = q_iteration(dyn, GAMMA, max_sweeps=k)
        shown_value = f"{value:12.4f}" if value is not None else f"{'-':>12}"
        print(f"{k:3}{shown_value}{rec_evaluations:>14}"
              f"{table.best_value(world.start, world.actions(world.start)):12.4f}{dyn.evaluations:>14,}")


def sizes() -> None:
    print(f"Square grids (gamma {GAMMA}): the start in the bottom-left corner, the goal in the top-right")
    print("corner, the trap just below the goal.\n")
    print("Recursion, for V*(start) alone, looking just far enough ahead to see the goal:\n")
    print(f"{'grid':>8}{'depth':>7}{'V*(start)':>11}{'evaluations':>14}{'seconds':>9}")
    for n in range(2, 9):
        world = GridWorld(text=square_map(n))
        steps = 2 * (n - 1)
        counting = CountingMDP(world)
        value, evaluations, seconds = measure(
            lambda: v_recursive(counting, world.start, GAMMA, epsilon_for(GAMMA, steps)), counting)
        shown_value = f"{value:11.2f}" if value is not None else f"{'-':>11}"
        print(f"{f'{n} x {n}':>8}{steps:7}{shown_value}{evaluations:>14}{seconds:9.2f}")
        if value is None:
            print(f"{'':8}  (larger grids need even more)")
            break

    print("\nDynamic programming, for the whole table Q*:\n")
    print(f"{'grid':>8}{'states':>8}{'sweeps':>8}{'evaluations':>14}{'seconds':>9}{'V*(start)':>11}")
    for n in (2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 30):
        world = GridWorld(text=square_map(n))
        counting = CountingMDP(world)
        start = time.perf_counter()
        q, sweeps = q_iteration(counting, GAMMA)
        seconds = time.perf_counter() - start
        value = q.best_value(world.start, world.actions(world.start))
        print(f"{f'{n} x {n}':>8}{len(world.states()):8}{sweeps:8}{counting.evaluations:>14,}{seconds:9.2f}{value:11.2f}")


# ---------------------------------------------------------------- part 2: learning

def corridor_demo() -> None:
    random.seed(1)
    env = Corridor()
    q: QTable[int, str] = QTable()
    for episode in range(1, 6):
        history: list[float] = []
        q_learning(env, 1, ALPHA, GAMMA, 0.3, q, history)
        print(f"after episode {episode}:")
        for cell in (1, 2, 3):
            print(f"   cell {cell}:  Q(left) = {q.get(cell, 'left'):6.3f}   Q(right) = {q.get(cell, 'right'):6.3f}")


def grid(slippery: bool) -> None:
    random.seed(1)
    world = GridWorld(slip=0.2 if slippery else 0.0)
    alpha, episodes = (0.1, 20000) if slippery else (ALPHA, 2000)
    q = q_learning(world, episodes, alpha, GAMMA, EPSILON)
    best, _ = q_iteration(world, GAMMA)
    learned = greedy_policy(world, q)
    print(f"Q-learning, {episodes} episodes (alpha {alpha}, gamma {GAMMA}, epsilon {EPSILON}):")
    print(show(world, state_values(world, q), learned))
    print("\ndynamic programming (it knows the model):")
    print(show(world, state_values(world, best), greedy_policy(world, best)))
    wrong = [c for c, a in learned.items() if best.get(c, a) < best.best_value(c, world.actions(c)) - 1e-9]
    print(f"\nQ-learning's action is not optimal in {len(wrong)} of {len(learned)} cells: {wrong}")


# ---------------------------------------------------------------- watching Q-learning learn

def pause(text: str) -> None:
    try:
        input(f"\n{text}  (press Enter)")
    except EOFError:
        print()


def corridor_watch() -> None:
    random.seed(1)                       # the same episodes as  python main.py corridor
    env = Corridor()
    q: QTable[int, str] = QTable()
    print(f"Q-learning in the corridor (alpha {ALPHA}, gamma {GAMMA}, epsilon 0.3): every Q-value starts at 0.")
    for episode in range(1, 6):
        pause(f"watch episode {episode}?")
        watched = Watching(env, q, f"episode {episode}", corridor_picture, corridor_learned(q),
                           WATCH_DELAY, WATCH_FAST)
        q_learning(watched, 1, ALPHA, GAMMA, 0.3, q)
        watched.end()


def grid_watch(slippery: bool) -> None:
    random.seed(1)
    world = GridWorld(slip=0.2 if slippery else 0.0)
    alpha, episodes = (0.1, 20000) if slippery else (ALPHA, 2000)
    q: QTable[Cell, str] = QTable()
    name = "the slippery grid world" if slippery else "the grid world"
    print(f"Q-learning in {name} (alpha {alpha}, gamma {GAMMA}, epsilon {EPSILON}): every Q-value starts at 0.")
    print("A is the agent; every move costs 1, the goal G gives +10 and the trap T -10.")
    shown = [1, 2, 3, 51, episodes + 1]
    done = 0
    for episode in shown:
        if episode - 1 > done:
            silent = episode - 1 - done
            pause(f"learn episodes {done + 1} to {episode - 1} without showing them?")
            history: list[float] = []
            start = time.perf_counter()
            q_learning(world, silent, alpha, GAMMA, EPSILON, q, history)
            seconds = time.perf_counter() - start
            print(f"\nepisodes {done + 1} to {episode - 1} took {seconds:.2f} seconds; "
                  "average reward per episode:")
            edges = [round(k * silent / 5) for k in range(6)]
            for a, b in zip(edges, edges[1:]):
                if b > a:
                    print(f"{f'{done + 1 + a}-{done + b}':>13}{sum(history[a:b]) / (b - a):9.2f}")
            print("\n" + "\n".join(grid_learned(world, q)()))
            done = episode - 1
        pause(f"watch episode {episode}?")
        watched = Watching(world, q, f"episode {episode}", grid_picture(world), grid_learned(world, q),
                           WATCH_DELAY, WATCH_FAST)
        q_learning(watched, 1, alpha, GAMMA, EPSILON, q)
        watched.end()
        done = episode
    best, _ = q_iteration(world, GAMMA)
    print("\nand dynamic programming, which knows the model:")
    print(show(world, state_values(world, best), greedy_policy(world, best)))


def curves() -> None:
    world = GridWorld()
    print("average reward per episode, over 20 runs, by blocks of 50 episodes")
    print("episodes  " + "".join(f"epsilon {e:<5}" for e in (0.0, 0.1, 0.3)))
    results = {}
    for epsilon in (0.0, 0.1, 0.3):
        totals = [0.0] * 500
        for run in range(20):
            random.seed(run)
            history: list[float] = []
            q_learning(world, 500, ALPHA, GAMMA, epsilon, history=history)
            totals = [t + h for t, h in zip(totals, history)]
        results[epsilon] = [t / 20 for t in totals]
    for block in range(0, 500, 50):
        row = [sum(results[e][block:block + 50]) / 50 for e in (0.0, 0.1, 0.3)]
        print(f"{block + 1:4}-{block + 50:<4} " + "".join(f"{v:13.2f}" for v in row))


def treasures() -> None:
    env = Treasures()
    print("reward per episode while learning, averaged over 20 runs")
    print(f"{'':12}{'episodes 1-200':>15}{'801-1000':>11}{'1801-2000':>11}   runs that learned the big treasure")
    for epsilon in (0.0, 0.1, 0.3):
        totals = [0.0] * 2000
        learned = 0
        for run in range(20):
            random.seed(run)
            q: QTable[tuple[int, int], str] = QTable()
            history: list[float] = []
            for _ in range(10):
                q_learning(env, 200, ALPHA, GAMMA, epsilon, q, history)
                greedy = evaluate(env, q, 1)
            learned += greedy == 10
            totals = [t + h for t, h in zip(totals, history)]
        average = [t / 20 for t in totals]
        blocks = [sum(average[a:b]) / (b - a) for a, b in ((0, 200), (800, 1000), (1800, 2000))]
        print(f"epsilon {epsilon:<4}" + "".join(f"{v:11.1f}" for v in blocks) + f"      {learned} of 20")


def nim(opponent_name: str) -> None:
    random.seed(1)
    opponent = perfect_opponent if opponent_name == "perfect" else random_opponent
    env = Nim(opponent)
    q = q_learning(env, 50000, 0.1, 1.0, NIM_EPSILON)
    print(f"Q-learning against a {opponent_name} opponent, 50000 episodes:")
    print("sticks  Q(take 1)  Q(take 2)  Q(take 3)  learned move  minimax move")
    for sticks in range(1, 21):
        actions = env.actions(sticks)
        values = "".join(f"{q.get(sticks, a):10.2f}" if a in actions else f"{'':10}" for a in (1, 2, 3))
        learned = max(actions, key=lambda a: q.get(sticks, a))
        perfect = str(sticks % 4) if sticks % 4 else "(lost)"
        print(f"{sticks:6} {values}  {learned:12}  {perfect:>12}")
    for name, opp in (("random", random_opponent), ("perfect", perfect_opponent)):
        rate = (evaluate(Nim(opp), q, 4000) + 1) / 2
        print(f"the learned greedy player wins {100 * rate:.0f}% of games against a {name} opponent")


if __name__ == "__main__":
    args = sys.argv[1:]
    commands: dict[tuple[str, ...], Callable[[], None]] = {
        ("recursion",): recursion, ("dp",): dp, ("sizes",): sizes,
        ("corridor",): corridor_demo, ("grid",): lambda: grid(False), ("grid", "slippery"): lambda: grid(True),
        ("curves",): curves, ("treasures",): treasures,
        ("nim", "random"): lambda: nim("random"), ("nim", "perfect"): lambda: nim("perfect"),
        ("corridor", "watch"): corridor_watch, ("grid", "watch"): lambda: grid_watch(False),
        ("grid", "watch", "slippery"): lambda: grid_watch(True),
    }
    try:
        commands.get(tuple(args), lambda: print(__doc__))()
    except NotImplementedError as e:
        print("not implemented yet:", e)
    except KeyboardInterrupt:
        print()
