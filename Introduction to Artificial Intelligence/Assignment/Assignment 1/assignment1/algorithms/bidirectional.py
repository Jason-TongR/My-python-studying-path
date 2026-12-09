from collections.abc import Callable, Iterable
from typing import Optional

from core.node import Node
from core.reversible import ReversibleSearchProblem
from core.search_problem import S


def bidirectional_search(problem: ReversibleSearchProblem[S]) -> Optional[Node[S]]:
    """Bidirectional breadth-first search: one search forward from the initial state, and
    one backward from the goal state, expanding one complete layer at a time (always the
    side with the smaller layer) until they meet. Returns a goal node whose path has the
    fewest possible steps, or None if there is no solution."""

    # 1. initialize the start point and the goal point

    start = Node(problem.get_initial_state())
    goal = Node(problem.get_goal_state())

    # is the start point = goal point , then we are done
    if start.state == goal.state:
        return start

    # this is the candidate of the choosing node
    forward_layer = [start]
    backward_layer = [goal]

    # this is the map , store the reached node , (node state , node)
    # why we store the node ? because we need the node to find the path
    forward_reached = {start.state: start}
    backward_reached = {goal.state: goal}




    # helper function , to join two path together
    def join_paths(meeting_state: S) -> Node[S]:
 
        result = forward_reached[meeting_state]

        backward_node = backward_reached[meeting_state]

        while backward_node.parent is not None:
            next_node = backward_node.parent
            action = backward_node.action

            assert action is not None

            cost = problem.get_action_cost(
                result.state, action, next_node.state
            )

            result = Node(
                state=next_node.state,
                parent=result,
                action=action,
                path_cost=result.path_cost + cost,
                depth=result.depth + 1,
            )

            backward_node = next_node

        return result




    # 2. main loop , choose one side to expand

    # two sides both can expand 
    while forward_layer and backward_layer:
        next_layer: list[Node[S]] = []
        meetings: list[S] = []

        # choose the least node side , if equal then choose the positive way
        if len(forward_layer) <= len(backward_layer):

            # positive side expand

            for node in forward_layer:
                for child in node.expand(problem):

                    
                    
                    if child.state in forward_reached:
                        continue

                    forward_reached[child.state] = child
                    next_layer.append(child)

                    
                    
                    if child.state in backward_reached:
                        meetings.append(child.state)

            
            forward_layer = next_layer

        else:

            # inverse side expand

            for node in backward_layer:
                for previous_state, action in problem.get_predecessors(
                    node.state
                ):
                    if previous_state in backward_reached:
                        continue

                    # predecessors reurn：
                    # previous_state --action--> node.state
                    cost = problem.get_action_cost(
                        previous_state, action, node.state
                    )

                    # in inverse side：
                    # parent is the node more close to the goal
                    # action is the movment to goal
                    # path_cost is the cose tho the goal
                    child = Node(
                        state=previous_state,
                        parent=node,
                        action=action,
                        path_cost=node.path_cost + cost,
                        depth=node.depth + 1,
                    )

                    backward_reached[previous_state] = child
                    next_layer.append(child)

                    if previous_state in forward_reached:
                        meetings.append(previous_state)

            backward_layer = next_layer




        # 3. finish expand , check whether meeting?

        if meetings:

           
            meeting_state = min(
                meetings,
                key=lambda state: (
                    forward_reached[state].depth
                    + backward_reached[state].depth
                ),
            )

            # join the paths together
            return join_paths(meeting_state)

    # no solution
    return None
