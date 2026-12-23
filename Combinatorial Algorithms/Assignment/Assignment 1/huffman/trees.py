"""Tree representation and structural operations."""

from typing import Iterator, TypeAlias

Tree: TypeAlias = str | tuple["Tree", "Tree"]


def _leaf_depths(tree: Tree, depth: int) -> Iterator[tuple[str, int]]:
    """Yield each leaf and its depth from left to right, starting at the given depth.

    Args:
        tree: The tree or subtree to visit.
        depth: The depth of the root of tree, measured from the root of
            the whole tree. Pass 0 when starting at the whole tree's root.

    Yields:
        A pair (leaf, leaf_depth) for each leaf, where leaf_depth represent
        the depth of current leaf.
    """

    # require: tree is a binary tree with nested tuple representation
    #          depth is the depth of its root within the whole tree
    # ensure: yield (leaf, leaf_depth) pairs in left-to-right order,
    #         with every leaf depth measured from the whole tree's root.

    # tree only contains a leaf.
    if isinstance(tree, str):
        yield (tree, depth)
    
    #  tree is a tuple representing a node with two subtrees.
    else:

        # left: the first element of tree, representing the left subtree.
        # right: the second element of tree, representing the right subtree.
        (left, right) = tree

        yield from _leaf_depths(left, depth + 1)
        yield from _leaf_depths(right, depth + 1)


def leaves(tree: Tree) -> list[str]:
    """Returns the leaf characters in left-to-right order.

    Args:
        tree: The tree or subtree to visit.

    Returns:
        A list containing one character per leaf. If multiple leaves have the
        same character, that character appears once for each of those leaves.
    """

    # Return the leaf characters of tree as a list.
    # require: tree is a tree.
    # ensure: the result lists every leaf occurrence from left to right.
    
    result = []

    if isinstance(tree, str):
        result.append(tree)
    
    else:
        (left, right) = tree
        result.extend(leaves(left))
        result.extend(leaves(right))
    
    return result


def depths(tree: Tree) -> dict[str, int]:
    """Returns the depth of each leaf, keyed by its character.

    Args:
        tree: The tree or subtree to visit.

    Returns:
        A dictionary whose keys follow the leaves' left-to-right order. Each
        value is the number of edges from the root to the corresponding leaf.
        A leaf that is also the root has depth 0.
    """

    # require: tree has distinct leaf characters.
    # ensure: keys are in left-to-right leaf order, and values are depths
    #         measured from the root.
    
    # Map each leaf character to its depth from the root.
    result = {}

    # Start at depth 0 and insert leaves in left-to-right order.
    for (leaf, depths) in _leaf_depths(tree,0):
        result[leaf] = depths

    return result


def follow(tree: Tree, bits: str) -> Tree:
    """Return the part of the tree reached after following bits.

    Args:
        tree: The tree or subtree to visit.
        bits: A string of '0' and '1' characters, where '0' selects the left child and 
            '1' selects the right child. The path may be empty and must never continue 
            past a leaf.

    Returns:
        The subtree at the end of the path, which may be a leaf. This is a single-character
        string at a leaf or a pair of subtrees at an internal node.
        If bits is empty, returns tree.
    """
    
    # require: tree is a binary tree with nested tuple representation. 
    #          bits contains only the character '0' and '1'.
    #          bits is a path that never goes below a leaf.
    # ensure: Return the subtree reached by following bits from the root of tree. An empty 
    #         path returns the input tree.
    
    current = tree

    for bit in bits:

        current = current[int(bit)]

    return current
