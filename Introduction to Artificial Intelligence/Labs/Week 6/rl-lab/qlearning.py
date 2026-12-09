"""Q-learning, for any Environment: learning without the model."""
import random

from environment import A, Environment, S
from qtable import QTable


def epsilon_greedy(q: QTable[S, A], state: S, actions: list[A], epsilon: float) -> A:
    """With probability epsilon, a random action (exploration); otherwise the greedy action
    (exploitation)."""
    # TODO: random.random() < epsilon happens with probability epsilon;
    #       random.choice(actions) is a random action, and q.best_action(...) the greedy one.
    raise NotImplementedError("epsilon_greedy")   # remove this line when you are done


def q_learning(env: Environment[S, A], episodes: int, alpha: float, gamma: float, epsilon: float,
               q: QTable[S, A] | None = None, history: list[float] | None = None,
               max_steps: int = 1000) -> QTable[S, A]:
    """Learn Q-values by trial and error, for the given number of episodes.

    alpha: the learning rate; gamma: the discount factor; epsilon: the exploration rate.
    q: a table to continue learning from (by default, a new one, all zeros).
    history: if given, the total reward of each episode is appended to it.
    An episode ends when the environment says so, or after max_steps steps."""
    if q is None:
        q = QTable()
    for _ in range(episodes):
        state = env.reset()
        total = 0.0
        for _ in range(max_steps):
            # TODO: choose an action with epsilon_greedy, and take it with
            #       env.step. Then move Q(state, action) toward the target, by alpha times the
            #       difference: the target is reward + gamma * max_a' Q(next_state, a'), or just
            #       the reward when the episode is over. It is the same formula as in
            #       q_iteration, with ONE observed outcome instead of the sum over all of them.
            #       Finally, add the reward to total, and stop if the episode is over.
            raise NotImplementedError("q_learning")   # remove this line when you are done
        if history is not None:
            history.append(total)
    return q


def evaluate(env: Environment[S, A], q: QTable[S, A], episodes: int, max_steps: int = 1000) -> float:
    """The average total reward of the greedy policy (no exploration, no learning)."""
    totals = 0.0
    for _ in range(episodes):
        state = env.reset()
        for _ in range(max_steps):
            next_state, reward, done = env.step(state, q.best_action(state, env.actions(state)))
            totals += reward
            if done:
                break
            state = next_state
    return totals / episodes
