"""Compress the text supplied as the first command-line argument."""

import sys

from huffman.codec import compress

text = sys.argv[1]
bits = compress(text)
print(bits)
