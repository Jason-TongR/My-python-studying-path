# The Traveling Salesman Problem
#
# This file is part of the Winter 2025 edition of the Combinatorial Algorithms
# course taught at the Guangdong Technion Israel Institute of Technology, Shantou, China
#
# copyright (C) 2026 Valentin Cassano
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

import math
from lexorder import unrank

from typing import Final
from collections.abc import Callable

type Graph = list[list[int]]
type Path  = list[int]
type Bound = Callable[[Path,Graph],int]


import sys
INFTY:Final = sys.maxsize


def cost(pi:Path, G:Graph) -> int:

    c:int = 0
    n:int = len(pi)

    for i in range(n-1):

        c += G[pi[i]][pi[i+1]]

    return c

def dist(pi:Path, G:Graph) -> int:

    c:int = INFTY
    n:int = len(G)

    if len(pi) == n:

        c = cost(pi, G) + G[pi[-1]][pi[0]]

    return c

def tour(pi:Path, G:Graph) -> bool:

    return dist(pi, G) < INFTY

def bruteforce(G:Graph) -> Path:

    beta:list[int] = []
    b:int          = INFTY

    n:int = len(G)

    for i in range(math.factorial(n-1)):

        pi:list[int] = [0] + [ p+1 for p in unrank(i, n-1)]
        d:int        = dist(pi, G)

        if d < b:

            beta = pi
            b    = d

    return beta

def candidates(pi:Path, n:int) -> list[Path]:

    V:set[int] = set(pi)
    N:set[int] = set(range(n))

    C:list[list[int]] = []

    for u in N-V:    # unvisited cities

        C += [pi+[u]]

    return C

def choices(pi:Path, G:Graph) -> list[Path]:

    n:int      = len(G)
    V:set[int] = set(pi)
    N:set[int] = set(range(n))

    C:list[list[int]] = []

    for u in N-V:    # unvisited cities

        if G[pi[-1]][u] < INFTY:

            C += [pi+[u]]

    return C

def backtrack(G:Graph, pi:Path = [0]) -> tuple[Path,int]:

    b:int     = dist(pi, G)
    beta:Path = [] if b == INFTY else pi

    C:list[Path] = choices(pi, G)

    for chi in C:

        if mincost(chi, G) < b:

            tau, t = backtrack(G, chi)

            if t < b:

                beta = tau
                b    = t

    return beta, b
