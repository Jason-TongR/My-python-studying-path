"""Planning: computing the optimal values when the model is known.

Both ways of computing Q* below apply the Bellman equation of the lecture:

    Q*(s, a) = sum over the outcomes (p, s', r) of a in s of  p * (r + gamma * V*(s'))
    V*(s)    = max over the actions a of Q*(s, a),    and V*(s) = 0 if s is terminal

The recursive version applies it directly, from one state; dynamic programming fills a table
with the values of every state at once.
"""
from environment import A, S
from mdp import MDP
from qtable import QTable


def q_recursive(mdp: MDP[S, A], state: S, action: A, gamma: float, epsilon: float,
                discount: float = 1.0) -> float:
    """Q*(state, action), computed recursively with the Bellman equation.

    discount is how much the rewards of this step count in the total: gamma**k when this step
    is k steps ahead of the first call. Call the function with the default, 1.0; in the
    recursive calls, pass the discount of the next step."""
    # TODO: for each outcome (p, next_state, reward) of action in state, add up
    #       p * (reward + gamma * V(next_state)), with V(next_state) computed by v_recursive.
    #       The rewards of the next step count gamma times less than this step's.
    raise NotImplementedError("q_recursive")   # remove this line when you are done


def v_recursive(mdp: MDP[S, A], state: S, gamma: float, epsilon: float, discount: float = 1.0) -> float:
    """V*(state), the largest Q*(state, a), computed recursively.

    The base cases stop the recursion: a terminal state is worth 0, since nothing happens after
    it; and when discount is below epsilon, everything that happens from state on counts so
    little in the total that it is negligible: it counts as 0."""
    # TODO: the two base cases, then the largest q_recursive(...) over the
    #       actions of state, with the same discount.
    raise NotImplementedError("v_recursive")   # remove this line when you are done


def q_iteration(mdp: MDP[S, A], gamma: float, tolerance: float = 1e-9,
                max_sweeps: int = 100_000) -> tuple[QTable[S, A], int]:
    """Q*, computed by dynamic programming (Q-value iteration).

    Start from a table where Q(s, a) = 0 everywhere. In each sweep, compute a NEW table: for every
    non-terminal state s and every action a,

        Q_new(s, a) = sum over the outcomes (p, s', r) of a in s of  p * (r + gamma * V(s')),

    where V(s') is the largest Q(s', a') of the PREVIOUS table, or 0 if s' is terminal. Stop when
    no value changed by more than tolerance, or after max_sweeps sweeps. Returns the last table and
    the number of sweeps made."""
    # TODO: with QTable's get, set and best_value. Compute every new value from
    #       the previous table, never from the one being filled in.
    raise NotImplementedError("q_iteration")   # remove this line when you are done


def state_values(mdp: MDP[S, A], q: QTable[S, A]) -> dict[S, float]:
    """The value of every state according to q: its largest Q-value (0 for terminal states)."""
    return {s: 0.0 if mdp.is_terminal(s) else q.best_value(s, mdp.actions(s)) for s in mdp.states()}


def greedy_policy(mdp: MDP[S, A], q: QTable[S, A]) -> dict[S, A]:
    """The best action of every non-terminal state according to q (ties: the first action)."""
    policy: dict[S, A] = {}
    for s in mdp.states():
        if not mdp.is_terminal(s):
            policy[s] = max(mdp.actions(s), key=lambda a: q.get(s, a))
    return policy
