"""Reference examples and property tests for the Huffman package."""

import subprocess
import sys
import unittest
from itertools import product
from pathlib import Path

from huffman.builder import build
from huffman.codec import compress, decode, decompress, encode
from huffman.codes import budget, codewords, cost, prefixfree
from huffman.frequencies import frequencies
from huffman.header import bit2tree, tree2bits
from huffman.trees import Tree, depths, follow, leaves


def merge_weights(tree: Tree, freq: dict[str, int]) -> list[int]:
    # Return one weight per internal node of tree using leaf counts in freq.
    # require: tree is a tree and freq contains every leaf.
    # ensure: the result lists the sums of descendant leaf counts at internal nodes.
    if isinstance(tree, str):
        return []
    left, right = tree
    weight = sum(freq[character] for character in leaves(tree))
    return [weight] + merge_weights(left, freq) + merge_weights(right, freq)


def driver_output(script: str, argument: str) -> str:
    # Run the driver named by script with argument and return its output.
    # require: script names a local driver and argument is valid for it.
    # ensure: the driver exits successfully without stderr and stdout is returned.
    path = Path(__file__).with_name(script)
    result = subprocess.run(
        [sys.executable, "-B", str(path), argument],
        check=True, capture_output=True, text=True,
    )
    if result.stderr:
        raise AssertionError(result.stderr)
    return result.stdout


class HuffmanTests(unittest.TestCase):
    def test_frequencies(self) -> None:
        # Check the frequency example using the unittest case self.
        # require: self is a HuffmanTests instance.
        # ensure: first-appearance order and all counts match the example.
        expected = [("a", 5), ("b", 2), ("r", 2), ("c", 1), ("d", 1)]
        self.assertEqual(list(frequencies("abracadabra").items()), expected)

    def test_tree_and_code_examples(self) -> None:
        # Check the six-symbol example and prefix tests using self.
        # require: self is a HuffmanTests instance.
        # ensure: the stated tree, traversals, codewords and costs are verified.
        freq = {"a": 45, "b": 13, "c": 12, "d": 16, "e": 9, "f": 5}
        tree = build(freq)
        self.assertEqual(tree, ("a", (("c", "b"), (("f", "e"), "d"))))
        self.assertEqual(leaves(tree), ["a", "c", "b", "f", "e", "d"])
        self.assertEqual(list(depths(tree).items()), [
            ("a", 1), ("c", 3), ("b", 3), ("f", 4), ("e", 4), ("d", 3),
        ])
        self.assertEqual(follow(tree, "1101"), "e")
        self.assertEqual(follow(tree, "11"), (("f", "e"), "d"))
        codes = codewords(tree)
        self.assertEqual(list(codes.items()), [
            ("a", "0"), ("c", "100"), ("b", "101"), ("f", "1100"),
            ("e", "1101"), ("d", "111"),
        ])
        self.assertEqual((cost(freq, codes), budget(freq)), (224, 300))
        self.assertTrue(prefixfree({"a": "0", "b": "10", "c": "11"}))
        self.assertFalse(prefixfree({"a": "0", "b": "01"}))
        self.assertFalse(prefixfree({"a": "0", "b": "0"}))

    def test_header_example(self) -> None:
        # Check the header example and offset behavior using self.
        # require: self is a HuffmanTests instance.
        # ensure: serialization, parsing, trailing bits and start offsets are verified.
        tree = ("a", ("b", "c"))
        bits = "01110000101110001011100011"
        self.assertEqual(tree2bits(tree), bits)
        self.assertEqual(bit2tree(bits), (tree, 26))
        self.assertEqual(bit2tree(bits + "101"), (tree, 26))
        self.assertEqual(bit2tree("11" + bits + "101", 2), (tree, 28))

    def test_abracadabra(self) -> None:
        # Check the abracadabra pipeline and driver example using self.
        # require: self is a HuffmanTests instance.
        # ensure: the tree, payload, full message and three stdout values are verified.
        text = "abracadabra"
        tree = build(frequencies(text))
        self.assertEqual(tree, ("a", (("c", "d"), ("b", "r"))))
        payload = "01101110100010101101110"
        bits = "0111000010011100011111001000111000101111001001101110100010101101110"
        self.assertEqual(encode(text, codewords(tree)), payload)
        self.assertEqual(decode(payload, tree), text)
        self.assertEqual(decode("", tree), "")
        self.assertEqual(compress(text), bits)
        self.assertEqual(decompress(bits), text)
        expected = "'a' 5 0\n'b' 2 110\n'c' 1 100\n'd' 1 101\n'r' 2 111\ncost 23 fixed 33\n"
        self.assertEqual(driver_output("table.py", text), expected)
        self.assertEqual(driver_output("compress.py", text), bits + "\n")
        self.assertEqual(driver_output("decompress.py", bits), text + "\n")

    def test_phrase_drivers(self) -> None:
        # Check all driver results for the phrase with spaces using self.
        # require: self is a HuffmanTests instance.
        # ensure: the three stdout results match the phrase example exactly.
        text = "to be or not to be"
        table = (
            "' ' 5 10\n'b' 2 010\n'e' 2 011\n'n' 1 1100\n"
            "'o' 4 00\n'r' 1 1101\n't' 3 111\ncost 47 fixed 54\n"
        )
        bits = (
            "001110111101110001011100101010100000001110111011110010111101001110"
            "0100100111000110110110000111101110010010011"
        )
        self.assertEqual(driver_output("table.py", text), table)
        self.assertEqual(driver_output("compress.py", text), bits + "\n")
        self.assertEqual(driver_output("decompress.py", bits), text + "\n")

    def test_properties(self) -> None:
        # Check the assignment's properties over varied inputs using self.
        # require: self is a HuffmanTests instance.
        # ensure: each admissible sample meets all six property checks.
        samples = ["a! a?a", "  !?  ", "\"A\\B\" -- 'ok'?", "01" * 128]
        samples.append("".join(chr(code) for code in range(32, 127)))
        for length in range(2, 6):
            samples.extend("".join(chars) for chars in product("a !", repeat=length)
                           if len(set(chars)) >= 2)
        for text in samples:
            with self.subTest(text=text):
                freq = frequencies(text)
                tree = build(freq)
                codes = codewords(tree)
                bits = compress(text)
                size = cost(freq, codes)
                n = len(freq)
                self.assertTrue(prefixfree(codes))
                self.assertEqual(decode(encode(text, codes), tree), text)
                self.assertEqual(decompress(bits), text)
                self.assertEqual(sorted(leaves(tree)), sorted(freq))
                self.assertEqual(depths(tree), {c: len(word) for c, word in codes.items()})
                self.assertEqual(size, sum(merge_weights(tree, freq)))
                self.assertEqual(len(bits), (2 * n - 1) + 7 * n + size)
                self.assertLessEqual(size, budget(freq))


if __name__ == "__main__":
    unittest.main()
