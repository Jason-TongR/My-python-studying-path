import sys
import math
from sat import parse, dnf, read

def main():

    # if len(sys.argv) < 2:
    #         print("usage: debug.py <n>")
    # else:
        # n = int(sys.argv[1])

    
    with open('phi.py') as phi: psi = phi.read()

    psi = read(psi)

    done = 1

if __name__ == "__main__":
    main()