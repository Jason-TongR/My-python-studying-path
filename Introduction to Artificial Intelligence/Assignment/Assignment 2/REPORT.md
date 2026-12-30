# Assignment 2: report

## Team

**Team number:** 12

| Name | Student ID | Main contributions |
|---|---|---|
| Yue Jiang | 999027808 | Report B, C, Evaluation function B |
| Rui Tang | 999025489 | Part B, Part C |
| Boxuan Song | 999025455 | Part A, Part D, Report A, D |

## Part A: the game

Briefly describe how your `slide_row` and `slide` work, and any design decisions you made. Do
all the tests of part A pass?

- `slide_row`: First it filters the row, keeping the tiles in order without the empty cells (i.e. only non-zero tiles). Then it iterates the non-zero tiles, checks if the tile equals the next, merges them (to the end of a new list `merged` and also to the sum `points`) and skips both if so, and just copies the tile to `merged` if not. Finally it returns the `merged` list padded on the right to the length of the row, along with the `points`. Here we decide to copy the tiles to a new list instead of merge them in place to keep the clarity of code and to avoid multiple pointers with different meanings working on a same list.

- `slide`: Based on the `directions`, it does similar but different actions:
  - `left`: Just slide each rows, collect the slid rows and sum the points.
  - `right`: Slide each reversed rows (`r[::-1]`), collect the slid rows, reverse them back and sum the points.
  - `up`: Transpose the board (`zip(*b)`), slide each transposed rows, collect the slid rows, transpose them back and sum the points.
  - `down`: Transpose the board (`zip(*b)`), slide each reversed transposed rows (`r[::-1]`), collect the slid rows, transpose and reverse them back, and sum the points.

  Here we use `zip` heavily, for two things:
  1. To collect the pairwise return value `(row, point)` of `slide_row` into two tuples `rows` and `points`. `(slide_row(r) for r in b)` generates `(row_1, point_1), ..., (row_n, point_n)`,
  and `*` spreads these pairs into the arguments of `zip`, so `zip` zips the first (row) and the second (point) into two tuples.
  2. To transpose the board. The board `b` is just a tuple of rows, so `*b` spreads the rows into the arguments of `zip` (as `zip(row_1, ..., row_n)`). Then `zip` zips each column into a tuple in order, which is exactly the transpose.

All the tests of part A pass.

```
> python3 -m unittest tests.test_game
...............
----------------------------------------------------------------------
Ran 15 tests in 0.001s

OK
```

### Proofs

**A3 (a).** After any legal move of the player, the board has an empty cell.

Proof. By definition, a legal move must change the board.

- If there was an empty cell before the move, then there must be an empty cell after the move, since the player's move doesn't add new tiles.

- If there wasn't any empty cell before the move, then the only possible legal move for the player is to merge two identical tiles (otherwise all the tiles have nowhere to go and are all stuck, so the board doesn't change). And after the merge, there must be one more empty cell.

Thus, after a legal move of the player, the board must have an empty cell.

**A3 (b).** Every game ends, whatever the players do.

Proof. Let's consider the sum of all tiles on the board $S$. After every turn (with a player's move and a computer's move), the sum must increase at least 2, since the player's move doesn't change the sum and the computer's move puts a new tile of 2 or 4, which increases the sum at least 2. Consider a board that has $N=R \times C$ cells. We claim that, any tile on the board $t \le 2^{N+1}$.

> Claim: At least $k$ cells are needed to generate a tile $t=2^{k+1}$. More precisely, during any sequence of moves that generates a tile $t=2^{k+1}$, there exists a moment such that at least $k$ cells on the board are occupied. ($k \ge 1$)
>
> Proof: By induction on $k$.
> - Base case: At least 1 cell is needed to put a tile 4.
> - Inductive step: Assume the inductive hypothesis that, at least $k_0 \ge 1$ cells are needed to generate a tile $t_0=2^{k_0+1}$. A tile valued $t_1=2^{k_0+2}$ must be merged from two tiles $A,B$ valued $t_0$, since $t_1=2^{k_0+2} \ge 8$ can only be from a merge. Since a tile can only participate in one merge, the ancestors of $A$ and the ancestors of $B$ are completely disjoint sets of tiles. By the inductive hypothesis, there are time $T_A, T_B$ such that at least $k_{0}$ cells are occupied by the ancestors of $A,B$. Without loss of generality, assume $T_A \le T_B$. Then at time $T_B$, there are at least $k_0$ cells occupied by ancestors of $B$, and at least one more cell occupied by $A$ or its ancestors. Therefore, at least $k_0+1$ cells are needed to generate a tile $t_1=2^{k_0+2}$.
>
> Thus, by induction, at least $k$ cells are needed to generate a tile $t=2^{k+1}$.

Since there are only $N$ cells on the board, any tile on the board $t \le 2^{N+1}$. And thus, $S \le N \times 2^{N+1}$. Since $S$ increases at least 2 each turn, and it is bounded above, the game must end.

## Part B: adversarial search

Briefly describe your implementation of alpha-beta and of the ordering. Do all the tests of
part B pass?

In alpha-beta, we will get all possible actions. In the process of doing actions, we will prune the actions if alpha $\ge$ beta for max doing. As MIN will not let choose way, it can already choose a way of beta (smalle than alpha). Similarly, we will prune the actions if beta $\le$ alpha as MAX can choose a way of alpha (greater than beta).

In the ordering, instead of performing actions in a default order, we define the order to be one depth best (or worse) based on evaluation for MAX (or MIN).

All the tests of part B pass.

**Your evaluation function.** Define it, and explain your choices.

We define the evaluation function as: `corner_bonus(state) * 0.2 + empty_cells_evaluation(state) * 0.7 - cannotmergeppunish(state) * 0.4 - monocitypunish(state) * 0.5`

`corner_bonus` is 1 if one of the maximum value of the board is in the corner or 0 otherwise.

`empty_cells_evaluation` is the percentage of empty cells in the graph.

`cannotmergeppunish` is a punishment of all the adjacent cells that cannot merge with each other. It is calculated as $\sum \frac{abs(log_2 \text{(adjacent value 1)} - log_2 \text{(adjacent value 2)})}{\text{greatest value} * \text{all possible pairs}} $, if both two values are not zero.

`monotonypunish` is a punishment for a row or a column not in monotony. For example, `64 2 32 0`.

It is calculated as:

Each row:
```python
for j in range(cols - 1):
    a = 0 if b[i][j] == 0 else math.log2(b[i][j])
    c = 0 if b[i][j + 1] == 0 else math.log2(b[i][j + 1])
    inc_cost += max(0, a - c)
    dec_cost += max(0, c - a)
p += min(inc_cost, dec_cost)
```
Each column:

```python
for i in range(rows - 1):
    a = 0 if b[i][j] == 0 else math.log2(b[i][j])
    c = 0 if b[i + 1][j] == 0 else math.log2(b[i + 1][j])
    inc_cost += max(0, a - c)
    dec_cost += max(0, c - a)
p += min(inc_cost, dec_cost)
```

With answer `p / greatest_value / pairs / 0.5`. A division of 0.5 comes from `min(inc_cost, dec_cost)`. Only less than half of the pairs is added. 

All four fucntions are in the interval of [0, 1]. So it is guranteed that the evaluation function is in (-1, 1)

### Experiments

Paste here the tables printed by `python experiments.py --team N --part search`.

```
D:\GTIIT\winter2026\introtoai\assignment\intro-to-ai-assignment-2>python experiments.py --team 12 --part search
== Part B: minimax and alpha-beta on your team's positions (4x4, to 2048) ==

position 1         position 2         position 3         position 4         
128   2   .   .     16   4   2   .    128   8   2   .    64  8  4  4        
 64   .   .   .     16  32   2   .      8   .   .   .    16  4  .  .        
 16  16   .   .    128   4   .   .     16   .   2   .     2  .  .  .        
  4   2   4   2    128   2   2   .     32   .   .   .     .  4  .  .        

States generated (in total, for the four positions), and time. 'Agree': the three searches
return the same values, and minimax and alpha-beta the same moves.

evaluation: empty cells
depth             minimax          alpha-beta             ordered  agree
    1          16   0.00s          16   0.00s          16   0.00s  yes
    2         280   0.01s         111   0.00s          98   0.00s  yes
    3       1,241   0.01s         307   0.00s         435   0.01s  yes
    4      16,927   0.44s       2,224   0.06s       2,132   0.05s  yes
    5      73,892   0.77s       5,629   0.07s       6,639   0.12s  yes
    6                   -      42,513   1.10s      44,876   1.06s  yes

evaluation: yours
depth             minimax          alpha-beta             ordered  agree
    1          16   0.00s          16   0.00s          16   0.00s  yes
    2         280   0.01s         163   0.01s         110   0.00s  yes
    3       1,241   0.03s         450   0.01s         503   0.01s  yes
    4      16,927   0.65s       3,593   0.13s       2,653   0.10s  yes
    5      73,892   1.48s      10,476   0.22s       9,550   0.28s  yes
    6                   -      85,667   3.20s      59,837   2.19s  yes
```

Paste here the table printed by `python experiments.py --team N --part games`.

```
D:\GTIIT\winter2026\introtoai\assignment\intro-to-ai-assignment-2>python experiments.py --team 12 --part games
== Part B: games on 4x4 boards, to 2048 ==

Each line: 10 games, from the same 10 start boards. The largest tile of each game
(from the best game to the worst), and the averages of the score and of the number of moves.

player                    computer              largest tiles                                         score  moves    time
alpha-beta 1, empty cells random                512 512 256 256 256 256 256 256 128 64                 3453    278    0.2s
alpha-beta 1, empty cells nasty, p = 0.35       512 256 256 256 128 128 128 128 128 64                 1993    164    0.4s
alpha-beta 1, empty cells alpha-beta 2, yours   128 128 128 128 64 64 64 32 32 32                       842     83    0.7s
alpha-beta 2, empty cells random                1024 512 512 512 256 256 256 256 256 256               5381    394    2.0s
alpha-beta 2, empty cells nasty, p = 0.35       512 512 512 512 256 256 128 128 128 64                 3335    241    1.6s
alpha-beta 2, empty cells alpha-beta 2, yours   128 128 128 128 64 64 64 64 64 64                       972     91    1.2s
alpha-beta 3, empty cells random                1024 1024 512 512 512 512 512 512 512 512              7734    507    4.6s
alpha-beta 3, empty cells nasty, p = 0.35       1024 512 512 512 512 256 256 256 128 128               4823    313    3.3s
alpha-beta 3, empty cells alpha-beta 2, yours   128 128 128 128 128 128 128 128 128 128                1364    114    1.9s
alpha-beta 1, yours       random                1024 1024 1024 1024 1024 1024 1024 1024 512 512       13720    828    1.0s
alpha-beta 1, yours       nasty, p = 0.35       1024 512 512 256 256 256 256 256 256 128               4208    286    0.9s
alpha-beta 1, yours       alpha-beta 2, yours   256 128 64 64 64 64 64 64 64 64                         718     69    0.7s
alpha-beta 2, yours       random                2048 2048 2048 1024 1024 1024 512 512 512 256         13678    778    8.3s
alpha-beta 2, yours       nasty, p = 0.35       1024 512 512 512 512 512 256 256 256 128               5851    374    4.7s
alpha-beta 2, yours       alpha-beta 2, yours   512 512 512 512 512 512 512 128 64 64                  5924    319    3.7s
alpha-beta 3, yours       random                2048 2048 2048 2048 2048 2048 2048 1024 512 512       17663    903   18.9s
alpha-beta 3, yours       nasty, p = 0.35       1024 1024 512 512 512 512 512 512 256 256              7053    434   10.0s
alpha-beta 3, yours       alpha-beta 2, yours   256 256 256 256 256 256 256 256 128 128                2594    176    4.7s
```

### Questions 1 to 4

#### Question 1: Alpha-beta. Compare the states generated by minimax and by alpha-beta on your positions. How do the savings change with the depth? Why do both return the same values, and the same moves?

Savings increases as the depth increases. 

They return the same value because alpha-beta only prunes that will not be chosen by min_player or max_player. They have a better path to choose from. 

From lecture notes,

> At a MIN node, as soon as its value drops to alpha or below, MAX will never let the game come here: Skip its other moves. At a MAX node, as soon as its value reaches beta or above, MIN will avoid it: skip its other moves.

Both minimax and alpha-beta choose the best plan, which is the same, so the same value and moves.


#### Ordering. Did ordering the children reduce the number of states generated? With which evaluation, and at which depths? Explain, considering what ordering costs, and what the empty-cells evaluation says about the computer's placements.

It is not guranteed that ordering reduce the number of states generated. For empty cell evaluation, at depth 2 and 4, ordering is better, while at depth 3, 5 and 6, ordering performs worse than alpha-beta. For our evaluation, it is better at depth 2, 4, 5, 6, worse at depth 3.

Ordering will choose based on evaluation, best or worst depending on max to move or min to move. It needs to visit the all the possible actions for depth 1, which may be pruned. Also the given evaluation function does not work well for not merging, which is wasteful.

#### Evaluation and depth. Describe your evaluation function, and why you designed it so. How do the evaluation and the depth change the games? Is the search worth its time?

Definition is defined above.

`corner_bonus` is because we want large numbers stay at the corner in prevention of stuck in the middle of two numbers. For example,  `2 64 2`.

``empty_cells_evaluation`` is because we want more spaces in prevention of dead due to no space available. 

`cannotmergeppunish` is a punishment for two adjacent cells that cannot merge with each other, in preventing the lots of cells that cannot merge exist in the graph.

`monotonypunish` is a punishment for a line or a row not in monotony, and encourages two cells to merge as soon as possible. 

For `32 0 0 32`, it will be punished because the opponent may change the style if not merged in advance.

For `32 2 32 0`, it will be punished because it is hard to get rid of the small number from two large numbers, preventing large numbers from merging, which occupies empty space.

We can find a general improvement as the depth increases. And evaluation can greatly affect the score from depth 1, while the difference is small as depth increases.

For random choices, the search worth the time for reaching the winning state.

For nasty or alpha-beta choices, which the opponent is competitive, the search can generally improve greatly. So it is worth its time.

#### Opponents. Which computer was the hardest, and why? A minimax player assumes that the computer always makes its best move: is that a good assumption against the random computer? Against the alpha-beta computer?
,
The alpha-beta 2 computer was the hardest. Because it knows how our computer performs and can choose a choice that is worse that is designed for our algorithm. 

It is not a good assumption for random computer. Because the opponent will not choose the least solution. So a solution that is generally good by random is ignored due to one case extremely bad.

It is a good assumption for alpha-beta computer. Because it always choose the best route that the other smart alpha-beta computer cannot let it smaller than its consideration.

## Part C: planning

Paste here the tables printed by `python experiments.py --team N --part solve` and
`--part planning`.

```
D:\GTIIT\winter2026\introtoai\assignment\intro-to-ai-assignment-2>python experiments.py --team 12 --part solve   
== Part C: solving small boards exactly ==

2x2      2x3      
2 2      . . 2    
. .      2 . .    

The value of the start board (the player to move) with perfect play, for each target. Solve:
the states in the table, and the states generated. Minimax and alpha-beta without a depth
limit (and without a table): the states generated, up to 200,000.

board  target  value     table  generated    time              minimax           alpha-beta
2x2         8     +1       131        272   0.00s        4,653   0.03s          284   0.00s
2x2        16     -1       375        824   0.01s            > 200,000        4,655   0.04s
2x2        32     -1       731      1,520   0.01s            > 200,000       10,632   0.11s
2x3         8     +1     1,071      2,964   0.02s            > 200,000       17,314   0.17s
2x3        16     +1     5,911     16,284   0.09s            > 200,000            > 200,000
2x3        32     -1    19,531     51,234   0.33s            > 200,000            > 200,000
2x3        64     -1    46,323    115,508   0.75s            > 200,000            > 200,000

The largest tile the player can force: 2x2: 8; 2x3: 16
```
```
D:\GTIIT\winter2026\introtoai\assignment\intro-to-ai-assignment-2>python experiments.py --team 12 --part planning
== Part C: planning against your team's computer (nasty with probability p = 0.35) ==

Value iteration, with the states in two orders. The win probability is the expected value
of the start boards, with the optimal policy.

board  target   states  order      sweeps     time      win
2x2        16      254  forward        10    0.00s   0.8557
2x2        16      254  backward        2    0.00s   0.8557
2x3        64   29,322  forward        43    3.24s   0.7492
2x3        64   29,322  backward        2    0.18s   0.7492

The optimal win probability against computers more or less nasty (2x3, to 64):

     p     0.00      0.25      0.35*     0.50      0.75      1.00    (* yours)
   win   0.9393    0.8036    0.7492    0.6715    0.5706    0.4862 

Policies against your team's computer (2x3, to 64): their exact win probabilities.

optimal (value iteration)                      0.7492
first legal move (up, down, left, right)       0.0004  (0.1s)
alpha-beta 1, empty cells                      0.0009  (0.6s)
alpha-beta 2, empty cells                      0.1072  (3.1s)
alpha-beta 1, yours                            0.0614  (1.0s)
alpha-beta 2, yours                            0.2007  (4.8s)

A computer that is always nasty (p = 1), on 2x3 to 32:
the optimal policy wins with probability 0.9988
```

### Questions 5 to 7

#### Question 5: Solving. What is the largest tile the player can force on 2 × 2 and 2 × 3 boards? Why does solve need so many fewer states than minimax and alpha-beta without a depth limit? Could the 4 × 4 game be solved this way?

The largest tile the player can force on 2 x 2 is 8.

The largest tile the player can force on 2 x 3 is 16.

Because solve records the state that is has already go through, and it can use the recorded result without going through again. Minimax and alpha-beta often go through the same states multiple times, and for each time, it iterates to the end.

For 4 x 4 game, it depends on the target. For target 8, it can be solved for around 4e7 states (approximately by $(log_2 8)^{4*4}$) However, for larger target, we are hard to save all the states in the memory. For example, for 16, it will require to save around 4e9 (around $4^{16}$) states. It will be more hard and nearly impossible to store for targets bigger. For the target 2048, $11^{16}$ is far from what one computer can calculate.

#### Question 6: Value iteration. Why does the order of the states matter so much when the values are updated in place? Prove that in the backward order, the first sweep already computes the exact optimal values (so value iteration stops after the second). How many sweeps would the version of the lab, which computes a new table in each sweep, need? How does the win probability depend on how nasty the computer is?

```
    Q(s, a) = sum over the outcomes (p, s', r) of a in s of  p * (r + gamma * V(s'))
    V*(s)   = max over the actions a of Q*(s, a)     and V(s) = 0 if s is terminal
```
Because Q(s, a) and V*(s) is a recursive definition. So if the V*(s) hasn't been acquired in the order. It has to wait for following sweep until V*(s) is updated.

For every move, the computer adds a 2 or a 4 to the board. So we cannot return to the current state with any moves (the total value of the board is added). So, the graph from the beginning to the end is a DAG. By going in a backward order, boards with the larger sum number apppears first in the list. 

1. For every s' that wins or loses, V(s) = 0 directly. 
2. For every s that we get, for s', the total sum of s' is larger than s, which V(s') is calculated already. So V(s) can be calculated.

By induction, all the number are calculated during the first sweep.

It may be slightly more than to the the steps of the forward search. The forward search is the steps of discoveries new states (by bfs). The lab version only propagates from one move. So it is the largest moves to reach the goal. The BFS sometimes may benefit from adding 4, which speeds up the propagation. So the lab version may be similar or slightly bigger than forward's version.

```
     p     0.00      0.25      0.35*     0.50      0.75      1.00    (* yours)
   win   0.9393    0.8036    0.7492    0.6715    0.5706    0.4862 

```
According to our data, the win probability decreases as the computer becomes more nasty.

#### Question 7: Planning against search. Against your team's computer, the alpha-beta players win much less often than the optimal policy. Why? Against which computer would they be the better choice? On 2 × 3 boards, a perfect computer prevents the player from making 32 (C1); yet the optimal policy against the always-nasty computer (p = 1) makes 32 with probability 0.9988. How is that possible?

Because alpha-beta players has limited depth. So it is does not follow the optimal solution. It follows the solution that is best in depth 1 or 2. It is based on evaluation rather than real calculation for every steps. Also, it is only trained for opponent that always choose the worst to play rather than random to play.

Optimal solution will be a better choice for what it is trained for.

Alpha-beta solution is best for opponent who will always choose the worst solution.

Because the always-nasty computer only selects the action that is the least at current state, in which is can be merged or become better with a few more steps. Also, the optimal policy is trained for nasty computers. While the alpha-beta computer will always leads to computer to a universally worse solution that is hard to win.

## Part D: Q-learning

Paste here the tables printed by `python experiments.py --team N --part learning`.

```
== Part D: Q-learning against your team's computer (p = 0.35) ==

alpha = 0.2, epsilon = 0.1, gamma = 1. After every 10% of the episodes:
- greedy: the exact win probability of the greedy policy of the Q-table (by policy evaluation);
- while learning: the fraction of the episodes won while learning, since the previous line;
- visited: the number of states in the Q-table.

2x2 to 16, initial Q-values 0 (the optimal policy wins with probability 0.8557; 196 states are not terminal)

  episodes    greedy  while learning   visited
     2,000    0.8175           0.652       171
     4,000    0.8221           0.720       178
     6,000    0.8554           0.725       181
     8,000    0.8506           0.728       181
    10,000    0.8557           0.731       183
    12,000    0.8536           0.741       183
    14,000    0.8476           0.728       183
    16,000    0.8557           0.724       184
    18,000    0.8557           0.725       185
    20,000    0.8515           0.738       187
(1s)

2x2 to 16, initial Q-values 1 (the optimal policy wins with probability 0.8557; 196 states are not terminal)

  episodes    greedy  while learning   visited
     2,000    0.8415           0.675       180
     4,000    0.8509           0.709       190
     6,000    0.8556           0.724       194
     8,000    0.8300           0.710       194
    10,000    0.8556           0.722       195
    12,000    0.8504           0.732       195
    14,000    0.8513           0.736       195
    16,000    0.8528           0.740       195
    18,000    0.8507           0.723       196
    20,000    0.8556           0.733       196
(1s)

2x3 to 64, initial Q-values 0 (the optimal policy wins with probability 0.7492; 24,282 states are not terminal)

  episodes    greedy  while learning   visited
    20,000    0.0004           0.000     8,475
    40,000    0.0004           0.000     9,801
    60,000    0.0004           0.000    10,648
    80,000    0.0004           0.000    11,212
   100,000    0.0004           0.000    11,646
   120,000    0.0004           0.000    12,013
   140,000    0.0004           0.000    12,300
   160,000    0.0004           0.000    12,535
   180,000    0.0004           0.000    12,736
   200,000    0.0004           0.000    12,929
(17s)

2x3 to 64, initial Q-values 1 (the optimal policy wins with probability 0.7492; 24,282 states are not terminal)

  episodes    greedy  while learning   visited
    20,000    0.2126           0.038    14,262
    40,000    0.3351           0.138    16,191
    60,000    0.3924           0.190    17,149
    80,000    0.4829           0.228    17,737
   100,000    0.5291           0.257    18,172
   120,000    0.5882           0.287    18,514
   140,000    0.6284           0.303    18,796
   160,000    0.6322           0.320    19,000
   180,000    0.6496           0.318    19,151
   200,000    0.6825           0.332    19,286
(30s)

```

### Question 8

On 2x2 to 16 both initializations work: initial 1 learns slightly faster early on and visits all 196 non-terminal states, while initial 0 visits 187/196; both end near the optimal 0.8557. On 2x3 to 64, initial 0 never learns (greedy 0.0004, while-learning 0.000, 12,929/24,282 states visited): since the reward is 1 only when a 64 tile is made and 0 otherwise, with all Q-values 0 the target is also 0, so losses give no update and the table stays all zero until a very rare random win. Initial 1 is optimistic: every unvisited action looks like a certain win (value 1), so losses produce a negative TD error that propagates backwards while unvisited actions keep value 1 and stay attractive. This exploration pressure lets it improve steadily (greedy 0.2126 to 0.6825, while-learning 0.038 to 0.332, 19,286/24,282 visited), approaching the optimal 0.7492.

"While learning" is lower than "greedy" because it is the win rate of the epsilon-greedy behavior policy actually used during training (epsilon = 0.1, so 10% of moves are random and can spoil good games, and the Q-table is still changing), whereas "greedy" is the exact win probability of the pure greedy policy of the current Q-table evaluated separately.

Number of states learning visited:

- 2x2 to 16 (196 non-terminal, 254 including terminal):
  - Initial 0: 187 / 196 = 95.4%
  - Initial 1: 196 / 196 = 100%
- 2x3 to 64 (24282 non-terminal, 29322 including terminal):
  - Initial 0: 12929 / 24282 = 53.2%
  - Initial 1: 19286 / 24282 = 79.4%

## Use of AI tools

Which AI tools did you use, and for what? If you did not use any, say so.
Gemini, for examples.
