# The Knapsack Problem
#
# This file is part of the Winter 2025 edition of the Combinatorial Algorithms
# course taught at the Guangdong Technion Israel Institute of Technology, Shantou, China
#
# copyright (C) 2025 Valentin Cassano
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

from math import sumprod
from lexorder import unrank, chi, support

def bruteforce(W:int, v:list[int], w:list[int]) -> set[int]:
    """
    brute force solution to the 01-knapsack
    """
    B:set[int] = set()
    b:int      = 0

    n:int = len(v)

    for i in range(2**n):

        A:set[int] = unrank(i, n)

        if sumprod(chi(A, n), w) <= W:    # is A feasible?

            a:int = int(sumprod(chi(A, n), v))

            if a > b:

                B = A
                b = a

    return B

def optimization(W:int, v:list[int], w:list[int], p:list[bool]=[]) -> tuple[set[int], int]:
    """
    feasibility pruning solution to the 01-knapsack
    """
    n = len(v)    # number of items to carry
    i = len(p)    # current level of the recursion

    B:set[int] = set()
    b:int      = 0

    if n == i: # base case

        B = support(p, len(v))
        b = int(sumprod(chi(B, n), v))

    else: # recursive case
        
        if W >= w[i]: # item i fits

            B, b = optimization(W-w[i], v, w, p+[True])

        C, c = optimization(W, v, w, p+[False])

        if c >= b: # improve best

            B = C
            b = c

    return B, b

def value(W:int, v:list[int], w:list[int], p:list[bool]=[]) -> int:
    """
    value solution to the 01-knapsack
    """
    n:int = len(v)    # number of items to carry
    i:int = len(p)    # current level of the recursion

    b:int = 0

    if n == i: # base case

        b = int(sumprod(support(p, len(v)), v))

    else: # recursive case
        
        if W >= w[i]: # item i fits

            b = value(W-w[i], v, w, p+[True])

        c:int = value(W, v, w, p+[False])

        b = max(b, c)

    return b

def fractional(W:int, v:list[int], w:list[int]) -> list[float]:
    """
    greedy solution to fractional knapsack

    ! require: v,w are sorted decreasingly according to value/weight
    ! ensure:  r is the solution to the problem
    """
    n:int = len(v)         # number of items
    c:int = W              # current capacity of the backpack

    r:list[float] = [0]*n  # result

    i:int = 0              # current item

    while (c > 0) and (i < n):

        r[i] = min(1, c/w[i])
        c   -= w[i]

        i += 1

    return r

def bound(W:int, v:list[int], w:list[int]) -> float:
    """
    value solution to fractional knapsack

    ! require: v,w are sorted decreasingly according to value/weight
    ! ensure:  r is the solution to the problem
    """
    n:int = len(v)         # number of items
    c:int = W              # current capacity of the backpack

    r:float = 0  # result

    i:int   = 0              # current item

    while (c > 0) and (i < n):

        r += v[i] * min(1, c/w[i])
        c -= w[i]

        i += 1

    return r

def branchnbound(W:int, v:list[int], w:list[int], p:list[bool] = [], s:int = 0) -> tuple[set[int], int]:
    """
    feasibility pruning solution to the 01-knapsack
    """
    n = len(v)    # number of items to carry
    i = len(p)    # current level of the recursion

    B:set[int] = set()
    b:int      = 0


    if n == i: # base case

        B = support(p, len(v))
        b = int(sumprod(chi(B, n), v))

    else: # recursive case

        x:list[int] = v[i:]    # tail of v
        y:list[int] = w[i:]    # tail if w

        V = sum([ v[j] for j in range(i) if p[j] ]) + bound(W, x, y)

        if s < V:
        
            if W >= w[i]: # item i fits

                B, b = branchnbound(W-w[i], v, w, p+[True], s)

            C, c = branchnbound(W, v, w, p+[False], max(s, b))

            if c >= b: # improve best

                B = C
                b = c

    return B, b
