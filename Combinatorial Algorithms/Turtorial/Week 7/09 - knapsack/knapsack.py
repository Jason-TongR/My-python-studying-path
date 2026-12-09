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

def backtracking(W:int, v:list[int], w:list[int], p:list[bool]=[]) -> set[int]:

    n = len(v)    # number of items to carry
    i = len(p)    # current level of the recursion

    B:set[int] = set()

    if n == i:

        B = support(p, len(v))

    else:

        pass

    return B