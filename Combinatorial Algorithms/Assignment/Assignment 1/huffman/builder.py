"""Build an optimal prefix tree with the assignment's tie-breaking rule."""

from .trees import Tree


def build(freq: dict[str, int]) -> Tree:
    """Build an optimal Huffman tree from character frequencies.

    Create leaves in sorted character order. When weights are equal, choose
    the tree created earlier. In each merge, the first tree chosen becomes
    the left child.

    Args:
        freq: A dictionary with at least two single-character keys and
            positive counts.

    Returns:
        A Huffman tree with one leaf for each key in freq.
    """
    # Return the Huffman tree for the character frequencies in freq.
    # require: freq has at least two single-character keys with positive counts.
    # ensure: every key occurs as exactly one leaf, every internal node has
    #         two children, and the tree has minimum weighted path length.
    #         Ties prefer earlier creation, and the first choice becomes the left child.

    chars = list(freq)
    chars.sort()

    waiting = []
    order = 0

    for char in chars:
        waiting.append((freq[char], order, char))
        order += 1

    while len(waiting) > 1:
        waiting.sort()

        left_weight, _, left_tree = waiting.pop(0)
        right_weight, _, right_tree = waiting.pop(0)

        new_weight = left_weight + right_weight
        new_tree = (left_tree, right_tree)
        waiting.append((new_weight, order, new_tree))
        order += 1
        
    return waiting[0][2]