"""Read codewords from trees, measure their length, and check prefix freedom."""


def collect_codes(tree, prefix: str) -> dict[str, str]:
    # Purpose: collect codewords from a subtree using the path already taken.
    # Arguments: tree is the subtree; prefix is the path to its root.
    # Returns: a dictionary mapping leaf characters to full codewords.
    # require: tree is a valid tree with distinct leaf characters;
    #          prefix contains only '0' and '1', or is empty
    # ensure: keys are the leaves from left to right; each codeword is prefix
    #         followed by the path from this subtree's root to that leaf
    if isinstance(tree, str):
        return {tree: prefix}

    left_codes = collect_codes(tree[0], prefix + '0')
    right_codes = collect_codes(tree[1], prefix + '1')
    result = {}
    for character in left_codes:
        result[character] = left_codes[character]
    for character in right_codes:
        result[character] = right_codes[character]
    return result


def codewords(tree) -> dict[str, str]:
    # Purpose: read the code table from a tree.
    # Arguments: tree is the full code tree.
    # Returns: a dictionary mapping leaf characters to codewords.
    # require: tree is a valid tree with distinct leaf characters
    # ensure: keys are the leaves from left to right; each codeword is the
    #         root-to-leaf path, with '0' for left and '1' for right
    return collect_codes(tree, '')


def cost(freq: dict[str, int], codes: dict[str, str]) -> int:
    # Purpose: calculate the number of bits needed to encode the text.
    # Arguments: freq maps characters to counts; codes maps them to codewords.
    # Returns: the total number of payload bits.
    # require: codes has a codeword for every key of freq
    # ensure: the result is the sum of freq[c] * len(codes[c]) for all c in freq
    total = 0
    for char in freq:
        total = total + freq[char] * len(codes[char])
    return total


def budget(freq: dict[str, int]) -> int:
    # Purpose: calculate the total bits needed by a fixed-length code.
    # Arguments: freq maps characters to their occurrence counts.
    # Returns: the total number of fixed-length encoding bits.
    # require: freq has at least two keys
    # ensure: the result is b * sum(freq.values()), where b is the smallest
    #         number of bits such that 2**b >= len(freq)
    kinds = len(freq)
    b = 1
    capacity = 2
    while capacity < kinds:
        b = b + 1
        capacity = capacity * 2
    return b * sum(freq.values())


def prefixfree(codes: dict[str, str]) -> bool:
    # Purpose: check that no character's codeword prefixes another's.
    # Arguments: codes maps characters to codewords.
    # Returns: whether the code is prefix-free.
    # require: codewords are strings of '0' and '1', possibly empty
    # ensure: the result is True exactly when no codeword is a prefix of
    #         the codeword of a different character, including equal codewords
    for first in codes:
        for second in codes:
            if first != second:
                if codes[second].startswith(codes[first]):
                    return False
    return True
