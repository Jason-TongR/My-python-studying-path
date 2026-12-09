import math
from collections.abc import Callable
from typing import Optional

from algorithms.uninformed import graph_search
from core.frontier import PriorityFrontier
from core.node import Node
from core.search_problem import S, SearchProblem

Heuristic = Callable[[S], float]


def best_first_search(problem: SearchProblem[S], f: Callable[[Node[S]], float]) -> Optional[Node[S]]:
    """Graph search that always expands the node with the lowest f."""

    # by the definition of Best_first_search ， we can use the class PriorityFrontier and apply f in it
    return graph_search(problem , PriorityFrontier(f))


def greedy_search(problem: SearchProblem[S], h: Heuristic[S]) -> Optional[Node[S]]:
    """Greedy best-first search: f(n) = h(n)."""

    return best_first_search( problem , lambda node : h(node.state) ) 


def a_star_search(problem: SearchProblem[S], h: Heuristic[S]) -> Optional[Node[S]]:
    """A*: f(n) = g(n) + h(n)."""

    return best_first_search(problem , lambda node : node.path_cost + h(node.state)) 


def weighted_a_star_search(problem: SearchProblem[S], h: Heuristic[S], w: float) -> Optional[Node[S]]:
    """Weighted A*: f(n) = g(n) + w * h(n), with w >= 1."""

    #precondition 
    if w < 1 :
        raise ValueError("your w must be >= 1 !")

    return best_first_search(problem , lambda node : node.path_cost + w*h(node.state))


def ida_star_search(problem: SearchProblem[S], h: Heuristic[S]) -> Optional[Node[S]]:
    """Iterative deepening A*: a series of depth-first searches, each limited by a bound on
    f = g + h. The first bound is h(initial state); each new bound is the smallest f that
    exceeded the previous one. Like depth_limited_search, it skips states already on the
    current path. Returns a goal node, or None if there is no solution."""
    
    root = Node(problem.get_initial_state())    # initialize the root of the problem
    bound = h(root.state)                       # in the root case , f of root = h , beacause g(root) = 0

    # This is the helper function , this funciton will do DFS from "node"
    def search(node, bound):
        f = node.path_cost + h(node.state)

        # Case 1 : f(node) bigger than bound , we don't need it continuos , stop!
        if f > bound:
            return f

        # Case 2 : f(node) smaller or eq than bound , and the "node" is the goal node , return the "node"
        if problem.is_goal(node.state):
            return node

        # Case 3 : search the children of "node"

        smallest = math.inf         # this record the smallest f from each children of the "node"

        for child in node.expand(problem):
            # This avoid the cycle
            if node.on_path(child.state):
                continue

            result = search(child, bound)   # do search of the child

            # result is Node , it means we found the goal
            if isinstance(result, Node):
                return result

            # result is number , we update the smallest f
            smallest = min(smallest, result)

        # after checking all the children , we return the smallese f
        return smallest

    
    while True:
        result = search(root, bound)

        # found the goal node , return the Node
        if isinstance(result, Node):
            return result

        # the result isn't node , is a number , it means we didn't find the goal
        if result == math.inf:
            return None

        # update the bound , start from root again
        bound = result