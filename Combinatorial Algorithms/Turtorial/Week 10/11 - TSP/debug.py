import sys
import math
from tsp import INFTY, bruteforce, backtrack

def main():

    G:list[list[int]] = \
    [\
    	[INFTY, 1, 3, 4],
        [1, INFTY, INFTY, 2],
        [3, INFTY, INFTY, 5],
        [4, 2, 5, INFTY]
    ]

    beta, b = backtrack(G)

    done = 1

if __name__ == "__main__":
    main()