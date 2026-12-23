"""Encode payloads and combine them with their tree headers."""

from .builder import build
from .codes import codewords
from .frequencies import frequencies
from .header import bit2tree, tree2bits
from .trees import Tree, follow


def encode(text: str, codes: dict[str, str]) -> str:
    """Encode text using the given codewords.

    Args:
        text: The text to encode.
        codes: A dictionary with a binary codeword for every character in text.

    Returns:
        The codewords concatenated in the order of the characters in text.
    """
    # Return the bit string obtained by encoding text with codes.
    # require: codes has a codeword for every character of text.
    # ensure: the result concatenates those codewords in text order.
    
    encoded = ""

    for character in text:
        encoded += codes[character]
    
    return encoded

def decode(bits: str, tree: Tree) -> str:
    """Decode a payload by walking its code tree.

    Args:
        bits: A complete payload encoded using tree.
        tree: A code tree with at least two distinct leaves.

    Returns:
        The original text.
    """
    # Recover the text encoded in bits by walking tree.
    # require: tree is a code tree with at least two distinct leaves, and bits
    #          is a complete payload encoded using that tree.
    # ensure: the result is the original text and re-encodes to bits.
    
    decoded = ""
    current = tree

    for bit in bits:
        current = follow(current, bit)

        if isinstance(current, str):
            decoded += current
            current = tree
    
    return decoded


def compress(text: str) -> str:
    """Build the complete Huffman message for text.

    Args:
        text: A string of printable ASCII characters (codes 32 through 126)
            containing at least two distinct characters.

    Returns:
        The encoded Huffman tree header followed by the encoded payload.
    """
    # Return the complete Huffman message for text.
    # require: text contains only printable ASCII (codes 32 to 126) and
    #          contains at least two distinct characters.
    # ensure: the result is the Huffman tree header followed by the payload.
    #         Its length is (2*n - 1) + 7*n + B for n distinct characters and cost B.
    
    counts = frequencies(text)
    tree = build(counts)
    codes = codewords(tree)
    header = tree2bits(tree)
    payload = encode(text, codes)
    
    return header + payload


def decompress(bits: str) -> str:
    """Recover the original text from a complete Huffman message.

    Args:
        bits: The Huffman tree header and payload produced by compress.

    Returns:
        The text passed to compress.
    """
    # Recover the text from the complete Huffman message bits.
    # require: bits is the result of compress on an admissible text.
    # ensure: the result is that text.
    
    (tree, payload_start) = bit2tree(bits)
    payload = bits[payload_start:]
    
    return decode(payload, tree)
