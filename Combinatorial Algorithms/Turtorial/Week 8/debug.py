import sys
import math
from knapsack import bruteforce, optimization

def main():

    W = 3
    w = [1,2,1]
    v = [2,1,2]

    B:set[int] = optimization(W, v, w)

    done = 1

if __name__ == "__main__":
    main()