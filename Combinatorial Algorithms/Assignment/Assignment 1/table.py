"""Print the Huffman code table for a command-line text."""

import sys

from huffman.builder import build
from huffman.codes import budget, codewords, cost
from huffman.frequencies import frequencies

if __name__ == "__main__":
    freq = frequencies(sys.argv[1])
    codes = codewords(build(freq))
    for character in sorted(freq):
        print(repr(character), freq[character], codes[character])
    print("cost", cost(freq, codes), "fixed", budget(freq))
