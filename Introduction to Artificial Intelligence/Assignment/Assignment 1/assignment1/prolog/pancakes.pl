% The pancake problem in Prolog. A stack is a list of pancake sizes, the top first:
% [3, 1, 2] has pancake 3 on top. It is sorted when the sizes increase downwards.

% flip(K, Stack, Flipped): Flipped is Stack with its top K pancakes in reverse order.
% flip(+K, ?Stack, ?Flipped).
flip(K, Stack, Flipped) :-
    length(Top, K),
    reverse(Top, FTop),
    append(Top, Bottom, Stack),
    append(FTop, Bottom, Flipped).

% move(Stack, flip(K), Next): Next is Stack after flipping its top K pancakes, for
% every K from 2 to the number of pancakes.
% move(+Stack, ?Move, -Next).
move(Stack, flip(K), Next) :-
    length(Stack, N),       % N is the number of pancakes
    between(2, N, K),       % K from 2 to N
    flip(K, Stack, Next).   % Next is Stack with its top K pancakes flipped

% sorted_stack(Stack): the sizes increase from the top down.
sorted_stack(Stack) :- msort(Stack, Stack).

% solve(Stack, Moves): Moves is a list of moves that sorts Stack (depth-first).
% solve(+Stack, ?Moves).
solve(Stack, []) :- sorted_stack(Stack).
solve(Stack, [Move|Moves]) :- move(Stack, Move, NStack), solve(NStack, Moves).

% solve_id(Stack, Moves): like solve, but trying shorter lists of moves first
% (iterative deepening).
% solve_id(+Stack, ?Moves).
solve_id(Stack, Moves) :- from(0, N), solve_N(N, Stack, Moves).

% Auxiliaries
% from(+N, -X).h
from(N, N).
from(N, X) :- N1 is N + 1, from(N1, X).

% solve_N(+N, +Stack, ?Moves).
solve_N(N, Stack, []) :- N >= 0, sorted_stack(Stack).
solve_N(N, Stack, [Move|Moves]) :-
    N >= 0,
    move(Stack, Move, NStack),
    N1 is N - 1,
    solve_N(N1, NStack, Moves).

% gaps(Stack, G): G is the number of gaps in Stack, with the plate counting as a
% pancake of size N + 1 under the stack: the gap heuristic of part B.
% gaps(+Stack, -G).
gaps(Stack, G) :- gaps_N(0, Stack, G).

% Auxiliary
% gaps_N(+N, +Stack, -G).
% N is only for counting the length of Stack.
gaps_N(_, [], 0).                   % No pair
gaps_N(N1, [N], 0) :- N1 =:= N - 1. % Only pair is (N, N+1)
gaps_N(N1, [N], 1) :- N1 =\= N - 1. % Only pair is not (N, N+1)
gaps_N(N, [X|[Y|Ys]], G) :- abs(X - Y) > 1, N1 is N + 1, gaps_N(N1, [Y|Ys], G1), G is G1 + 1.
gaps_N(N, [X|[Y|Ys]], G) :- abs(X - Y) =< 1, N1 is N + 1, gaps_N(N1, [Y|Ys], G).
