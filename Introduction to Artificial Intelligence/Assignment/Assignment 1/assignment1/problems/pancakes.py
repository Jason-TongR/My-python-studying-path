"""The pancake problem: sort a stack of pancakes by repeatedly flipping the top k of them.

The pancakes have sizes 1, ..., n; a stack lists them from the top down, and it is sorted
when the smallest is on top: (1, 2, ..., n). Flipping k pancakes (2 <= k <= n) reverses
the order of the top k. Flips are their own inverse: flipping the same k twice undoes it.
"""
from collections.abc import Iterable

from core.reversible import ReversibleSearchProblem
from core.search_state import SearchState


class PancakeState(SearchState):
    """A stack of pancakes, from the top down."""

    def __init__(self, stack: tuple[int, ...]) -> None:
        self.stack = stack

    def key(self) -> tuple[int, ...]:
        return self.stack

    def __str__(self) -> str:
        return " ".join(str(p) for p in self.stack)


class PancakeProblem(ReversibleSearchProblem[PancakeState]):
    """Sort a stack with flips. Action names are "flip k".

    flip_cost=False: every flip costs 1. flip_cost=True: flipping k pancakes costs k.
    """

    def __init__(self, stack: tuple[int, ...], flip_cost: bool = False) -> None:
        self.stack = stack
        self.flip_cost = flip_cost

    def get_initial_state(self) -> PancakeState:
        return PancakeState(self.stack)

    def get_goal_state(self) -> PancakeState:

        # to know how many pancakes we have. E.g. (1,3,2) -> 3
        n = len(self.stack)

        # construct (1,2,...,n)  this is the goal state , is what we want
        goal_stack = tuple(range(1, n + 1))

        return PancakeState(goal_stack)


    def is_goal(self, state: PancakeState) -> bool:
        
         return state == self.get_goal_state()

    def get_successors(self, state: PancakeState) -> Iterable[tuple[PancakeState, str]]:
        # take out the stack of the input state
        stack = state.stack

        #create a succesors list 
        successors = []

        # try to flip 2,3,...,n pancakes
        for k in range(2, len(stack) + 1):

            # flip the pancakes
            flipped = stack[:k][::-1] + stack[k:] 

            next_state = PancakeState(flipped)
            successors.append((next_state, f"flip {k}"))

        # after fliping all the case of pancakes , return the successors list
        return successors

    def get_predecessors(self, state: PancakeState) -> Iterable[tuple[PancakeState, str]]:
        
        # pancakes flip has property is that : flipping is invertible ( a is succ of b <==> b is succ of a ) 
        return self.get_successors(state)

    def get_action_cost(self, state: PancakeState, action: str, next_state: PancakeState) -> float:
        # if self.flip_cost is false then is 1
        if not self.flip_cost:
            return 1

        # else , 
        k = int(action.split()[1])
        return k


def gap_heuristic(state: PancakeState) -> float:
    """The number of gaps: pairs of adjacent pancakes whose sizes differ by more than 1.
    The plate counts as a pancake of size n + 1 under the stack."""
    
    n = len(state.stack)

    # plate
    stack_with_plate = state.stack + (n + 1,)

    gaps = 0

    # compare the element i and element i+1
    for i in range(len(stack_with_plate) - 1):
        difference = abs(
            stack_with_plate[i] - stack_with_plate[i + 1]
        )

        if difference > 1:
            gaps += 1

    return gaps


def my_heuristic(state: PancakeState) -> float:
    """A heuristic of your own design, for unit-cost flips. In the report, say whether it is
    admissible and consistent, with a proof or a counterexample."""

    """
    My heuristic function is to statistic :
                        how many pancakes are not in the correct place ?
    """

    stack = state.stack

    misplaced = 0

    for i in range(len(stack)):
        # index i correspodn to corrtect pancake is  i + 1
        if stack[i] != i + 1:
            misplaced += 1

    return misplaced 


def flip_cost_heuristic(state: PancakeState) -> float:
    """An admissible heuristic for the variant where flipping k pancakes costs k, better
    informed than gap_heuristic. Prove its admissibility in the report."""
    # The cheapest flip that can remove a gap costs at least 2 - flipping 2 pancakes.
    # The only flip that can remove the gap between the bottom pancake and the plate
    # is to flip the whole n pancakes.
    gaps = 0
    n = len(state.stack)

    # count the gaps
    for i in range(n - 1):
        difference = abs(state.stack[i] - state.stack[i + 1])

        if difference > 1:
            gaps += 1

    return gaps * 2 + (n if state.stack[n - 1] != n else 0)
