# Lab: dynamic programming and Q-learning

When the model of the world is known (the probabilities and rewards of every action), the
optimal values Q* can be **computed**. In part 1 you compute them in two ways, by recursion and
by dynamic programming, and compare what each costs on larger and larger grids. In part 2 you
**learn** the same values without the model, with Q-learning, and compare them with the ones
you computed.

You need Python 3.10 or later, and nothing else. Run the commands in this folder (on some
systems, type `python3` instead of `python`):

```
python check.py                   check the functions you have written

python main.py recursion          part 1: Q* by recursion, in the corridor and the grid world
python main.py dp                 part 1: Q* by dynamic programming, in the grid world
python main.py sizes              part 1: recursion against dynamic programming, on larger grids

python main.py corridor           part 2: the corridor's Q-table after each of the first episodes
python main.py grid               part 2: Q-learning on the grid world, against dynamic programming
python main.py grid slippery      part 2: the same, on a slippery grid

python main.py corridor watch     part 2: watch Q-learning learn the corridor, step by step
python main.py grid watch         part 2: watch it learn the grid world (add  slippery  for the slippery one)
```

If you already have this lab's folder from last week, with your own `planning.py` and
`qlearning.py`, you only need the new `main.py` and `watching.py`: copy them into it.

| File | What it contains | What you do |
|---|---|---|
| `environment.py` | what any agent can do with its world: `reset`, `actions`, `step` | read it |
| `mdp.py` | a world whose model is known: `states`, `is_terminal`, `transitions` | read it |
| `corridor.py`, `gridworld.py` | the lecture's corridor and grid world, as models | read them |
| `qtable.py` | the table of Q-values | read it |
| `planning.py` | Q* by recursion and by dynamic programming | write `v_recursive`, `q_recursive` and `q_iteration` |
| `qlearning.py` | ε-greedy action selection and Q-learning | write `epsilon_greedy` and the update in `q_learning` |
| `main.py` | the experiments; their settings are at the top | run it |
| `watching.py` | draws each step of an episode as text, while your `q_learning` learns | |
| `check.py` | tests for the functions you write | run it |
| `treasures.py`, `nim.py` | worlds for the extra exercises | |

The model of an action is a list of its possible outcomes, as triples (probability, next state,
reward): `GridWorld(slip=0.2).transitions((3, 0), "up")` gives
`[(0.8, (2, 0), -1.0), (0.1, (3, 0), -1.0), (0.1, (3, 0), -1.0)]`: up 80% of the time, and two
slides sideways that both hit something and stay in place.

## The Bellman equation, once more

Both ways of computing Q* use the equation of the lecture:

```
Q*(s, a) = sum over the outcomes (p, s', r) of a in s of   p * (r + γ V*(s'))
V*(s)    = max over the actions a of Q*(s, a),   and V*(s) = 0 if s is terminal
```

- **Recursion** applies it directly: Q* calls V* on the next states, which calls Q* again, and
  so on. A reward k steps ahead counts γᵏ times its value; once γᵏ is below a small number ε,
  everything that follows is negligible, and counts as 0. That, and terminal states, stop the
  recursion.
- **Dynamic programming** keeps a table of Q-values, starting at 0, and recomputes all of them
  with the equation, sweep after sweep, using the previous table, until they stop changing.

## Part 1: planning, with the model

1. **Recursion.** Write `v_recursive` and `q_recursive` in `planning.py`; test them with
   `python check.py`. Then run `python main.py recursion`.
   - In the corridor, why does Q(3, R) get its value at depth 1, Q(2, R) at depth 2, and
     Q(1, R) at depth 3? Compare with the lecture's worked example of Q-learning.
   - In each table, by about how much does the number of evaluations grow with each extra
     level of depth? Why these factors?
   - Why does V*(start) in the grid world stop changing once the depth reaches 7?
2. **Dynamic programming.** Write `q_iteration` in `planning.py`; test it with
   `python check.py`. Then run `python main.py dp`.
   - Compare the values and the arrows with the lecture's figures.
   - In the last table, why are the values of the recursion with depth k and of k sweeps the
     same? Why is dynamic programming so much cheaper?
   - Why does the slippery grid need more sweeps than the deterministic one?
3. **Larger grids.** Run `python main.py sizes`.
   - How does the cost of each method grow with the size of the grid? Why must the recursion
     look further ahead in larger grids?
   - Why is V*(start) negative in the larger grids, although the goal is worth +10?

## Part 2: learning, without the model

4. **Q-learning.** Write `epsilon_greedy`, and the update in `q_learning`, in `qlearning.py`;
   test them with `python check.py`. Then run `python main.py corridor`, and compare with the
   lecture's worked example. Run `python main.py corridor watch` to see the same five episodes
   step by step, with each update of the Q-table (press Enter between episodes).
   - Q(3, right) becomes 5, then 7.5, then 8.75...: why does it approach 10 only gradually,
     although the reward is always 10? Why does Q(2, right) change only from episode 2 on, and
     Q(1, right) from episode 3 on?
   - Compare your update with the computation in `q_iteration`. What replaces the sum over all
     the outcomes, and why does Q-learning need a learning rate?
5. **The grid world.** Run `python main.py grid watch`: it shows episodes 1, 2, 3, 51 and
   2001, learns the others without showing them, and shows below the grid what the agent has
   learned so far.
   - In episode 1 every Q-value is 0, and every move costs 1. Watch the line "Q here": why does
     the agent keep choosing moves it has not tried yet? (The best value of a cell is 0.0 while
     some move there is still untried.)
   - How do the values spread from the goal in episodes 1 to 3? When does the agent take the
     shortest route?

   Then run `python main.py grid` and `python main.py grid slippery`, which learn without
   showing it.
   - Compare Q-learning's values and arrows with those of dynamic programming. In which
     squares does Q-learning choose a worse action, and why there?
   - The slippery grid uses a smaller learning rate (0.1) and many more episodes. Why?

## If you have time

- **Recursion with a memory.** Give `v_recursive` a dictionary that remembers the values it
  has computed, keyed by (state, discount), and look a value up before computing it again. How
  many evaluations does V*(start) take now, for ε = 0.4? And for ε = 0.0001? How does this
  relate to dynamic programming?
- **Exploration.** Run `python main.py curves`: which ε collects the most reward while
  learning? Then `python main.py treasures`: why does ε = 0 get stuck here?
- **Nim.** Run `python main.py nim random` and `python main.py nim perfect`, and compare the
  learned moves with the minimax strategy of the adversarial search lab.
- **The discount.** Set `GAMMA` to 0.5, then to 0.99, at the top of `main.py`, and run
  `python main.py dp`. How do the values change? And the arrows?
