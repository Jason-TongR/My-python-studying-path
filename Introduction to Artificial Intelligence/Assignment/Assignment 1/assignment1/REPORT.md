# Assignment 1: report

## Team

**Team/Group number: 12**

| Name | Student ID | Main contributions |
|---|---|---|
| Rui Tang | 999025489 | Problem A, B |
| Yue Jiang | 999027808 | Problem C, Report A, B, C |
| Boxuan Song | 999025455 | Problem D, B4, Report D |

## Part A: search algorithms

Briefly describe how your `ida_star_search` and `bidirectional_search` work, and any design
decisions you made. Do all the tests of part A pass?

In `ida_star_search`, we will first limit the bound to h(initial state). During the process of DFS, we will set the bound of the smallest f among the pruned node. From the process of allowing new node, we can find whether we can reach the terminal. We only allow the smallest bound so that it ensures optimal. No solution smaller than the answer (bound) exists.

In `bidirectional_search`, we define a helper function to join two paths. And a search function to start from beginning and the end, one by one. As long as they meet, the helper function will join two paths.

All the tests of part A pass.

## Part B: the pancake problem

### Experiments, unit cost

Paste here the tables printed by `python experiments.py --team N --part pancakes`.

```
$ python experiments.py --team 12 --part pancakes
=== Pancakes, every flip costs 1

small stack: 6 4 3 1 2 5 7
  algorithm                        cost  flips     expanded  seconds
  breadth-first search                4      4          635     0.00
  iterative deepening                 4      4          193     0.01
  uniform-cost search                 4      4          635     0.01
  greedy, gap                         5      5            6     0.00
  A*, gap                             4      4            6     0.00
  A*, your heuristic                  4      4            9     0.00
  weighted A* (w = 2), gap            4      4            6     0.00
  IDA*, gap                           4      4            6     0.00
  bidirectional search                4      4           14     0.00

small stack: 5 1 6 2 7 4 3
  algorithm                        cost  flips     expanded  seconds
  breadth-first search                6      6        3,640     0.04
  iterative deepening                 6      6        4,255     0.07
  uniform-cost search                 6      6        3,640     0.04
  greedy, gap                         7      7            8     0.00
  A*, gap                             6      6           13     0.00
  A*, your heuristic                  6      6          266     0.00
  weighted A* (w = 2), gap            7      7            8     0.00
  IDA*, gap                           6      6           13     0.00
  bidirectional search                6      6           74     0.00

small stack: 1 5 4 2 3 6 7
  algorithm                        cost  flips     expanded  seconds
  breadth-first search                4      4          304     0.00
  iterative deepening                 4      4           82     0.00
  uniform-cost search                 4      4          304     0.00
  greedy, gap                         4      4            4     0.00
  A*, gap                             4      4            9     0.00
  A*, your heuristic                  4      4           45     0.00
  weighted A* (w = 2), gap            4      4            4     0.00
  IDA*, gap                           4      4            6     0.00
  bidirectional search                4      4           14     0.00

medium stack: 4 8 5 7 1 2 6 3
  algorithm                        cost  flips     expanded  seconds
  breadth-first search                7      7       20,156     0.29
  uniform-cost search                 7      7       20,156     0.31
  greedy, gap                        10     10           13     0.00
  A*, gap                             7      7           19     0.00
  A*, your heuristic                  8      8        2,256     0.04
  weighted A* (w = 2), gap            8      8           12     0.00
  IDA*, gap                           7      7           12     0.00
  bidirectional search                7      7          351     0.00

medium stack: 3 8 2 4 7 6 1 5
  algorithm                        cost  flips     expanded  seconds
  breadth-first search                7      7       20,340     0.31
  uniform-cost search                 7      7       20,340     0.32
  greedy, gap                         9      9            9     0.00
  A*, gap                             7      7           21     0.00
  A*, your heuristic                  7      7          562     0.01
  weighted A* (w = 2), gap            7      7           11     0.00
  IDA*, gap                           7      7           11     0.00
  bidirectional search                7      7          351     0.00

large stack: 1 10 12 2 6 13 3 5 7 4 9 11 8 14
  algorithm                        cost  flips     expanded  seconds
  greedy, gap                        16     16           21     0.00
  A*, gap                            13     13           44     0.00
  A*, your heuristic                              > 200,000    13.48
  weighted A* (w = 2), gap           14     14           18     0.00
  IDA*, gap                          13     13           22     0.00

large stack: 13 4 10 1 7 5 2 6 8 14 12 9 3 11
  algorithm                        cost  flips     expanded  seconds
  greedy, gap                        16     16           20     0.00
  A*, gap                            14     14          210     0.01
  A*, your heuristic                              > 200,000    13.66
  weighted A* (w = 2), gap           16     16           20     0.00
  IDA*, gap                          14     14          115     0.01
```

### Proofs

**B2. The gap heuristic is admissible and consistent (unit cost).**

Define s as sequence $[s_0, s_1, ..., s_{n-1}, (s_n=n  + 1)]$

Number of gap $h(s)$ is the number $len({i: |s_i - s_{i+1}| > 1})$

Consistency: 

For every steps, we may flip k, so $s_0, s_1, .. , s_{k-1}$ flips to $s_{k-1}, s_{k-2}, .., s_0$. And the sequence will be $[s_{k-1}, s_{k-2}, .., s_0, s_k, s_k+1, ... s_{n-1}, s_n]$

So, the gap may only change from $s_0, s_k$ and $s_{k-1}, s_k$. So each flip may affect the gap by 0 or 1.

Also, for each flip, it costs 1.

Consider the new sequence after flip $s'$. 
The $h(s) \le c(s, a, s') + h(s') \iff h(s) - h(s') \le c(s, a, s') = 1$.

So it is consistent.

Admissible: It is admissible because it is consistent. (Theorem in lecture, by induction)


**B3. Your heuristic.** Define it, and say whether it is admissible and consistent, with a proof or a counterexample.

Define s as $s_0, s_1, ..., s_{n-1}$
Number of $h(s)$ is $len({i: s[i] \ne {i + 1}})$

It is not admissible and consistent.

It is wrong for a counterexample sequence s [8 7 6 5 4 3 2 1]. h(s) is 8 while only need for one flip. So it is not admissible because $8 = h(s) > h^*(s) = 1$. It is not consistent since it is not admissible.

**B4. The flip-cost heuristic.** Is the gap heuristic still admissible when flipping k pancakes costs k? Define your heuristic, and prove that it is admissible.

Gap heuristic is still admissible: 

Gap heuristic is admissible for unit cost. 

Consider the consitency, Need to prove $h(s) \le c(s, a, s') + h(s') \iff h(s) - h(s') \le c(s, a, s')$

Since $c(s, a, s') \ge 2$, $h(s)-h(s') \le 1$ works.

Flip-cost heruistic:

Define s as $s_0, s_1, ..., s_{n-1}$
Number of $h(s)$ is $2 * len({i: |s_i - s_{i+1}| > 1}) + (n \text{ if } s_{n-1} \ne n \text{ else } 0) $

Consider the consistency, Need to prove $h(s) \le c(s, a, s') + h(s') \iff h(s) - h(s') \le c(s, a, s')$

Case 1: Filp $2 - (n-1)$, It will at most reduce one gap (proven above). Since $c(s, a, s') \ge 2$. We can consider taking 2 per move. $h(s) - h(s') \le 2 \le c(s,a,s')=k$

Case 2: Flip n: It will not change any interval gaps and will change the gap with the last $s_n = n + 1$. Since $c(s, a, s') = n$ So $h(s) - h(s') \le n = c(s,a,s')$

It is admissible due to consistency.

### Experiments, flip costs

Paste here the tables printed by `python experiments.py --team N --part flip-cost`.

```
$ python experiments.py --team 12 --part flip-cost
=== Pancakes, flipping k pancakes costs k

stack: 6 4 3 1 2 5 7
  algorithm                        cost  flips     expanded  seconds
  uniform-cost search                17      4          481     0.01
  A*, gap                            17      4          126     0.00
  A*, flip-cost heuristic            17      4           37     0.00
  IDA*, flip-cost heuristic          17      4          105     0.00
  bidirectional search               17      4           14     0.00

stack: 5 1 6 2 7 4 3
  algorithm                        cost  flips     expanded  seconds
  uniform-cost search                27      7        4,230     0.06
  A*, gap                            27      7        1,792     0.03
  A*, flip-cost heuristic            27      7          140     0.00
  IDA*, flip-cost heuristic          27      7          415     0.01
  bidirectional search               32      6           74     0.00

stack: 1 5 4 2 3 6 7
  algorithm                        cost  flips     expanded  seconds
  uniform-cost search                13      4          120     0.00
  A*, gap                            13      4           40     0.00
  A*, flip-cost heuristic            13      4           15     0.00
  IDA*, flip-cost heuristic          13      4           36     0.00
  bidirectional search               13      4           14     0.00

stack: 4 8 5 7 1 2 6 3
  algorithm                        cost  flips     expanded  seconds
  uniform-cost search                33      7       29,348     0.54
  A*, gap                            33      7        9,356     0.19
  A*, flip-cost heuristic            33      7          495     0.01
  IDA*, flip-cost heuristic          33      7        1,950     0.04
  bidirectional search               33      7          351     0.00

stack: 3 8 2 4 7 6 1 5
  algorithm                        cost  flips     expanded  seconds
  uniform-cost search                32      7       25,506     0.57
  A*, gap                            32      7        7,541     0.16
  A*, flip-cost heuristic            32      7          394     0.01
  IDA*, flip-cost heuristic          32      8        1,366     0.03
  bidirectional search               32      7          351     0.01
```

### Questions 1 to 4

Question 1: Pancakes, unit cost. Which algorithms found optimal solutions, and why? Compare the numbers of states expanded. Why does iterative deepening sometimes expand fewer states than breadth-first search, and sometimes more?

BFS, Iterative deepening, UCS, A*(gap), IDA*(gap) and bidirectional search gives optimal solutions. 

BFS and iterative deepening gives optimal solution because every flip has unit cost 1. Minimal cost is equivalent to minimal depth. BFS and iterative deepening ensure minimum depth. So they give optimal solution.

UCS maintains a priority queue to ensure minimum costs. Nodes with minimum costs will be first to get. So as long as it detects the solution, it is the one with minimum costs.

For A*(gap) and IDA*(gap), the gap heruistic is admissible and consistent. Since the one with the optimal solution is in the frontier. So it is also optimal.

For bidirectional search, it calculates the least depth, thus the least cost.

For BFS, it will expand the nodes in the layer d+1 and adds into the queue until it meets the right answer in the layer d. However, for iterative deepening it will stop at layer d. So sometimes iterative deepening is better than BFS.

For greedy, it does not gurantee the route is overall optimal. It only goes through the current best route, which can be not optimal.

For weighted A*, it inflates h(n), so it does not prove admissible to a optimal path.

For A* (our heuristic), it is proven wrong thus not optiamal.

Meanwhile, BFS has a global dictionary `reached` that will record all the path that has been taken. For iterative deepening, it only maintains `on_path` so that it won't go cyclic. However, different paths (of the searching tree) may result in the same result. Under this case, it will go through the same route repeatly. So sometimes BFS is better than iterative deepening.


Question 2: Weighted A*. Are its solutions within the bound you expect? Which bound, and why?

Yes. All solutions are within the bound 2 * optimal solutions. 

We have $C = f(n_{goal}) \le f(n) = g(n) + w * h(n) \le g(n) + w * h^*(n) \le w * (g(n) + h^*(n)) = w * C^*$ for $n$ is the node that is in the optimal path. $f(n)$ is defined as the evaluation function.

With w equals to 2, so it is in the bound of 2 * optimal solutions. 


Question 3: Your heuristic. What did A* with your heuristic return, compared with the gap heuristic? Explain the results with your analysis of B3.

It returns a lot more expansions than the gap heuristic. 

The algorithm may penalize the solution that is close to the right solution more for example "8 7 6 5 4 3 2 1" (one flip). 

Also, it will go through suboptimal path and may not provide a correct solution.


Question 4: Pancakes, flip costs. Compare uniform-cost search, A* with the gap heuristic and A* with your flip-cost heuristic. Why does bidirectional search sometimes return a more expensive solution in this variant?

Uniform-cost search has the most expansions, A* with the gap heuristic is in the middle and A* with the flip-cost heuristic has the least expansion.


Bidirectional algorithm return a more expensive solution because it only selects the first path that connects from both side. However, it ignores whether the cost is the smallest. 

The example is
```
  IDA*, flip-cost heuristic          27      7          415     0.01
  bidirectional search               32      6           74     0.00
```

Bidirectional search has one less flip, but with more costs.

## Part C: local search and genetic algorithms

Paste here the tables printed by `python experiments.py --team N --part knapsack` and
`--part coloring`.

```
$ python experiments.py --team 12 --part knapsack
=== Knapsack: 40 items, capacity 461; the optimum is 1651

  algorithm                                                    result  seconds
  hill climbing                                          1278 (77.4%)     0.00
  stochastic hill climbing                               1289 (78.1%)     0.00
  random restart, 30 hill climbings                      1454 (88.1%)     0.01
  random restart, 30 stochastic                          1447 (87.6%)     0.02
  local beam search, k = 5                               1446 (87.6%)     0.01
  local beam search, k = 20                              1603 (97.1%)     0.02
  evolve, tournaments of 3                               1645 (99.6%)     0.15
  evolve, rank selection                                 1641 (99.4%)     0.50

$ python experiments.py --team 12 --part coloring
=== Graph coloring: 40 nodes, 158 edges, 4 colors

  algorithm                                                    result  seconds
  hill climbing                                           2 conflicts     0.01
  stochastic hill climbing                                1 conflicts     0.03
  random restart, 30 hill climbings                       1 conflicts     0.30
  random restart, 30 stochastic                           1 conflicts     0.79
  local beam search, k = 5                                2 conflicts     0.04
  local beam search, k = 20                               3 conflicts     0.24
  evolve, tournaments of 3                                3 conflicts     0.38
  evolve, rank selection                                  3 conflicts     0.71
```

### Questions 5 and 6

Question 5: Which algorithms worked best on your instances, and why? What do random restarts change? A beam of 5 against a beam of 20? Tournament against rank selection?

For knapsack problem, the algorithm `evolve, tournaments of 3` works best on my instance. In knapsack problem, the algorithm `hill climbing` does not work well because it is highly likely stuck at local best because its neighbors will either remove one (become worse) or add one (exceed the weight). Genetic algorithm will prevent being stuck at local best state from crossover.

For graph coloring problem, the algorithm `stochastic hill climbing`, `random restart, 30 hill climbings` and `random restart, 30 stochastic` works best on my instance. Hill climbing works well because it has a wide neighborhood to choose from. With random choices on hill climbing, it will not easily stuck at the most local best. Crossover will completely destroy the relationship among edges so it does not work well.

Random starts changes the starting point. So it will not stuck at the local best near the starting point.

A beam of 5 against a beam of 20 changes. It will include 5 or 20 numbers of best current result.

Tournament will choose the random k fittest. Rank selection chooses all at random with the weight of ranks.


Question 6: Overweight knapsack selections get a negative fitness. Why is that useful? Could roulette selection be used with this fitness?

Answer 6:   
Because the selection is based on the weight of ranks.  For every possble answer, it will get a postive weight. For every impossible answer, it will get a negative weight. Under the ranks, all impossible answer get lower ranks.

Roulette selection cannot be used with this fitness because its random weight is directly related to score. And `random.choice` cannot have a negative weight.

## Part D: logic programming

### Question 7

- `solve([3,1,2,4], Moves)` recurses infinitely (and stack overflows):

    ```text
    ?- solve([3,1,2,4], Moves).
    ERROR: Stack limit (1.0Gb) exceeded
    ERROR:   Stack sizes: local: 0.5Gb, global: 0.4Gb, trail: 32.9Mb
    ERROR:   Stack depth: 1,437,915, last-call: 0%, Choice points: 1,437,905
    ERROR:   In:
    ERROR:     [1,437,915] system:length(_109291494, 2)
    ERROR:     [1,437,914] user:flip(2, [length:4], _109291518)
    ERROR:     [1,437,913] user:move([length:4], <compound flip/1>, _109291546)
    ERROR:     [1,437,912] user:solve([length:4], [length:1|_109291590])
    ERROR:     [1,437,911] user:solve([length:4], [length:2|_109291622])
    ERROR: 
    ERROR: Use the --stack_limit=size[KMG] command line option or
    ERROR: ?- set_prolog_flag(stack_limit, 2_147_483_648). to double the limit.
    ```

    Because `solve/2` now doesn't record visited states, and thus falls into `flip(2) -> flip(2)` loops. `solve/2` is a naive DFS that tries `flip(2)` first, and each pair of `flip(2) -> flip(2)` makes the pancakes return the original state. Since `flip(2)` doesn't sort `[3,1,2,4]` (gets unsorted `[1,3,2,4]`), this is a loop and the recursion never reaches the base case. Actually `solve/2` now can only return `[]` (no flips) or `[flip(2)]` (a single `flip(2)`).

- `solve_id/2` terminates and returns the fewest flips because it iteratively tries DFS with increasing number of moves (recursion depth) N = 0, 1, 2, ... With limited depth, DFS is finite, so for each N the search either fails (and tries the next N) or succeeds (and returns the answer). In both cases it terminates. And pancake stacks are sortable, so there must be some N that succeeds. Since we try N increasingly, the first successful N is the smallest, which is the smallest number of flips.

- `flip(2, X, [1,3,2])` computes `[3,1,2]`, the stack before flipping the first two (and the flip is symmetric). It is possible because `flip/3`, `length/2`, `reverse/2` and `append/3` are all relations instead of functions. With `Stack` unknown and `Flipped` known, Prolog unifies backwards (for Top instead of for FTop).

## Use of AI tools

Which AI tools did you use, and for what? If you did not use any, say so.

Antigravity. Gemini for providing examples.