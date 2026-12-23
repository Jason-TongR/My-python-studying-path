"""Decode the compressed bits supplied as the first command-line argument."""

import sys

from huffman.codec import decompress

bits = sys.argv[1]
text = decompress(bits)
print(text)
