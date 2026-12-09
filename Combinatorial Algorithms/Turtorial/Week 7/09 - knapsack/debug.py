import sys
import math
from knapsack import bruteforce

def main():

    W = 10
    v = [5, 3, 4, 2, 1]
    w = [1, 3, 5, 6, 4]

    B:set[int] = bruteforce(W, v, w)

    done = 1

if __name__ == "__main__":
    main()