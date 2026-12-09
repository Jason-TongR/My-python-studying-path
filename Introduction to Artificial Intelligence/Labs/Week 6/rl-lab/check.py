"""Check your work: run  python check.py  in this folder.

Each test reports OK, FAIL (with what went wrong), or "not done yet" when the function it tests
has not been written. A test that uses the model more than main.BUDGET times is stopped.
"""
import random
from collections.abc import Callable

from corridor import Corridor
from gridworld import GridWorld
from main import CountingMDP, OutOfBudget
from planning import q_iteration, q_recursive, v_recursive
from qlearning import epsilon_greedy, q_learning
from qtable import QTable

GAMMA = 0.9


def close(got: float, expected: float, tolerance: float = 1e-6) -> None:
    assert abs(got - expected) <= tolerance, f"expected {expected}, got {got:.4f}"


def check(name: str, test: Callable[[], None]) -> None:
    try:
        test()
        print(f"  OK            {name}")
    except NotImplementedError as e:
        print(f"  not done yet  {name}   ({e} is not written yet)")
    except AssertionError as e:
        print(f"  FAIL          {name}   ({e})")
    except OutOfBudget:
        print(f"  FAIL          {name}   (it uses the model too often: does the recursion stop?)")
    except RecursionError:
        print(f"  FAIL          {name}   (the recursion never stops: check the base cases)")
    except Exception as e:  # any other error in the code being checked
        print(f"  FAIL          {name}   (error: {type(e).__name__}: {e})")


# ------------------------------------------------------------------ part 1: recursion

def recursion_corridor_goal() -> None:
    close(q_recursive(CountingMDP(Corridor()), 3, "right", GAMMA, 0.5), 10)


def recursion_corridor_right() -> None:
    corridor = CountingMDP(Corridor())
    close(q_recursive(corridor, 2, "right", GAMMA, 0.5), 9)
    close(q_recursive(corridor, 1, "right", GAMMA, 0.5), 8.1)


def recursion_corridor_left() -> None:
    close(q_recursive(CountingMDP(Corridor()), 1, "left", GAMMA, 0.5), 7.29)


def recursion_negligible() -> None:
    # with epsilon 0.95, the next step (discount 0.9) is already negligible: only one step counts
    corridor = CountingMDP(Corridor())
    close(q_recursive(corridor, 2, "right", GAMMA, 0.95), 0)
    close(q_recursive(corridor, 3, "right", GAMMA, 0.95), 10)


def recursion_terminal() -> None:
    close(v_recursive(CountingMDP(Corridor()), 4, GAMMA, 0.5), 0)


def recursion_grid() -> None:
    world = GridWorld()
    close(v_recursive(CountingMDP(world), world.start, GAMMA, 0.5), 0.62882, 1e-4)


# ------------------------------------------------------------------ part 1: dynamic programming

def dp_corridor() -> None:
    q, _ = q_iteration(CountingMDP(Corridor()), GAMMA)
    expected = {(1, "left"): 7.29, (1, "right"): 8.1, (2, "left"): 7.29, (2, "right"): 9,
                (3, "left"): 8.1, (3, "right"): 10}
    for (state, action), value in expected.items():
        close(q.get(state, action), value)


def dp_one_sweep() -> None:
    world = GridWorld(slip=0.2)
    q, _ = q_iteration(CountingMDP(world), GAMMA, max_sweeps=1)
    for state in world.states():
        if not world.is_terminal(state):
            for action in world.actions(state):
                one_step = sum(p * r for p, _, r in world.transitions(state, action))
                assert abs(q.get(state, action) - one_step) < 1e-9, (
                    f"after one sweep, Q({state}, {action}) should be the expected reward of one step, "
                    f"{one_step:.2f}, but it is {q.get(state, action):.2f}: is every new value computed "
                    f"from the PREVIOUS table?")


def dp_equals_recursion() -> None:
    world = GridWorld()
    q, _ = q_iteration(CountingMDP(world), GAMMA, max_sweeps=5)
    after_5_sweeps = q.best_value(world.start, world.actions(world.start))
    depth_5 = v_recursive(CountingMDP(world), world.start, GAMMA, GAMMA ** 4.5)
    close(after_5_sweeps, depth_5)
    close(after_5_sweeps, -4.0951)


def dp_slippery() -> None:
    world = GridWorld(slip=0.2)
    q, sweeps = q_iteration(CountingMDP(world), GAMMA)
    close(q.best_value((0, 3), world.actions((0, 3))), 9.5122, 1e-3)
    close(q.best_value(world.start, world.actions(world.start)), -1.1873, 1e-3)
    assert isinstance(sweeps, int) and sweeps > 1, f"the number of sweeps should be returned, not {sweeps}"


# ------------------------------------------------------------------ part 2: Q-learning

def greedy_choice() -> None:
    q: QTable[int, str] = QTable()
    q.set(1, "b", 5.0)
    for _ in range(50):
        assert epsilon_greedy(q, 1, ["a", "b", "c"], 0.0) == "b", "with epsilon 0, it must take the best action"


def random_choice() -> None:
    random.seed(0)
    q: QTable[int, str] = QTable()
    q.set(1, "b", 5.0)
    seen = {epsilon_greedy(q, 1, ["a", "b", "c"], 1.0) for _ in range(200)}
    assert seen == {"a", "b", "c"}, f"with epsilon 1, every action should be chosen sometimes, not only {seen}"


def learning_corridor() -> None:
    random.seed(0)
    history: list[float] = []
    q = q_learning(Corridor(), 2000, 0.5, GAMMA, 0.3, history=history)
    assert len(history) == 2000, f"history should have one total per episode: 2000, not {len(history)}"
    expected = {(1, "left"): 7.29, (1, "right"): 8.1, (2, "left"): 7.29, (2, "right"): 9,
                (3, "left"): 8.1, (3, "right"): 10}
    for (state, action), value in expected.items():
        close(q.get(state, action), value, 0.01)


def learning_grid() -> None:
    random.seed(1)
    world = GridWorld()
    q = q_learning(world, 2000, 0.5, GAMMA, 0.1)
    close(q.best_value(world.start, world.actions(world.start)), 0.62882, 0.05)


if __name__ == "__main__":
    print("\nPart 1, recursion (planning.py)")
    check("q_recursive: Q(3, right) = 10 in the corridor", recursion_corridor_goal)
    check("q_recursive: Q(2, right) = 9 and Q(1, right) = 8.1", recursion_corridor_right)
    check("q_recursive: Q(1, left) = 7.29", recursion_corridor_left)
    check("v_recursive: a terminal state is worth 0", recursion_terminal)
    check("v_recursive: with epsilon 0.95, only the first step counts", recursion_negligible)
    check("v_recursive: V*(start) = 0.63 in the grid world", recursion_grid)
    print("\nPart 1, dynamic programming (planning.py)")
    check("q_iteration: the corridor's Q*", dp_corridor)
    check("q_iteration: one sweep gives the expected reward of one step", dp_one_sweep)
    check("q_iteration: 5 sweeps give the recursion's values of depth 5", dp_equals_recursion)
    check("q_iteration: the slippery grid world", dp_slippery)
    print("\nPart 2, Q-learning (qlearning.py)")
    check("epsilon_greedy: with epsilon 0, the best action", greedy_choice)
    check("epsilon_greedy: with epsilon 1, any action", random_choice)
    check("q_learning: the corridor's Q* after 2,000 episodes", learning_corridor)
    check("q_learning: V(start) = 0.63 in the grid world", learning_grid)
    print()
