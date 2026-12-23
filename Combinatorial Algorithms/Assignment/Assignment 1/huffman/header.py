"""Convert between binary trees and preorder bit strings."""

from .trees import Tree


def tree2bits(tree: Tree) -> str:
    """Encode a binary tree as a preorder bit string.

    Write an internal node as `0`, then encode its left and right subtrees
    in that order. Write a leaf as `1` followed by the seven-bit ASCII code
    for its character.

    Args:
        tree: The tree or subtree to visit such that each leaf must contain a
              character with an ASCII code from 0 through 127.

    Returns:
        Return the preorder header for tree.
    """

    # require: tree is a binary tree with nested tuple representation whose
    #          leaf character has ASCII codes from 0 to 127.
    # ensure: Each internal node is encoded as 0, then its left subtree,
    #         then its right subtree. Each leaf is encoded as 1 followed by
    #         seven ASCII bits. For n leaves, the result has (2*n - 1) + 7*n bits.

    if isinstance(tree, str):
        ascii_code = ord(tree)

        # Skip the "0b" prefix that bin() adds.
        binary_digits = bin(ascii_code)[2:]

        # Add leading zeros so the leaf always stores seven character bits.
        while len(binary_digits) < 7:
            binary_digits = "0" + binary_digits

        result = "1" + binary_digits

    else:
        (left, right) = tree
        result = "0" + tree2bits(left) + tree2bits(right)

    return result


def bit2tree(bits: str, i: int = 0) -> tuple[Tree, int]:
    """Decode one preorder bit string to a binary tree. Read one preorder 
       bit string starting at the position i.

    Args:
        bits: A string of 0s and 1s containing a complete tree header
        starting at index i. Other bits may follow the header.
        i: The zero-based index of the first header bit. Must be
            nonnegative. Defaults to 0.

    Returns:
        A pair `(tree, next_index)`, where `tree` is the decoded binary tree.
        `next_index` points to the first bit after the preorder bit string, or equals
        `len(bits)` if the header uses all the remaining bits.
    """

    # require: i is nonnegative. A complete tree header starts at bits[i],
    #          and other bits may follow it.
    # ensure: Return (tree, next_index), where next_index is the index
    #         immediately after the tree header.

    if bits[i] == "1":

        # A leaf uses one marker bit and seven character bits.
        next_index = i + 8

        # Skip the marker. The slice ends just before next_index.
        ascii_bits = bits[i + 1:next_index]
        ascii_code = int(ascii_bits, 2)
        character = chr(ascii_code)

        return (character, next_index)

    else:

        # Skip the internal-node marker and read the entire left subtree.
        (left, right_start) = bit2tree(bits, i + 1)

        # The right subtree starts where the left subtree ends.
        (right, next_index) = bit2tree(bits, right_start)

        return ((left, right), next_index)
