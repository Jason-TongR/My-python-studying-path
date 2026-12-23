"""Report prose and per-clause specifications for the submitted implementation."""

SPECS = [
('frequencies(text)', [
('Require: text is nonempty.', "This is the assignment's input domain. The loop itself returns {} for an empty string, but build({}) has no tree to return. Nonemptiness makes the counting result usable as a frequency table; the complete pipeline separately requires two distinct characters."),
('Ensure: keys are exactly the text characters, in first-appearance order.', 'Every observed character needs an entry for subsequent tree construction. Insertion order makes the result match the specified interface. It does not control build ties, since build separately sorts the characters.'),
('Ensure: each value counts its key.', 'build uses these counts as weights, and cost multiplies them by codeword lengths. Incorrect counts could select the wrong tree or report the wrong payload length.'),
('Ensure: counts sum to len(text).', 'This states that every input position is counted once. Together with the individual counts, it accounts for the entire text without omissions or double counting.')]),
('leaves(tree)', [
('Require: tree is a valid tree.', "Internal nodes must contain two subtrees and leaves must be single characters. A malformed node such as ('A',) cannot be unpacked into left and right."),
('Ensure: list every leaf occurrence from left to right.', 'The result exposes the contents and order of the tree for structural checks. A list preserves repeated leaf labels, so this function does not need a distinct-label condition.')]),
('depths(tree)', [
('Require: a valid tree with distinct leaf characters.', "Invalid internal nodes can break traversal. Distinct labels are needed because the result is a dictionary: in ('A', ('B', 'A')), the later depth for A would overwrite the earlier one."),
('Ensure: keys are leaves in left-to-right order.', 'Each character receives an entry, and the dictionary order agrees with the required traversal order and with codewords.'),
('Ensure: values count root-to-leaf edges.', 'Each edge contributes one bit. This relates tree depths to codeword lengths, which the property tests compare, and to weighted encoding cost.')]),
('_leaf_depths(tree, depth)', [
('Require: tree is a valid nested-tuple binary tree.', 'The helper yields directly at a character leaf and otherwise unpacks two children. A malformed internal tuple cannot support that recursion.'),
('Require: depth is the depth of this subtree root in the whole tree.', 'An incorrect starting value shifts every reported depth. Starting the whole tree at 1 instead of 0 overcounts every leaf depth by one.'),
('Ensure: yield one (leaf, leaf_depth) pair per leaf occurrence, left to right.', 'depths consumes this sequence to construct its dictionary. Left-first recursion preserves the required insertion order.'),
('Ensure: depths are measured from the whole-tree root.', 'Passing depth + 1 into each child preserves the accumulated distance. The result must not restart at zero for each subtree.')]),
('follow(tree, bits)', [
('Require: tree uses the valid binary nested-tuple representation.', 'Indices 0 and 1 must select the left and right children. An empty internal tuple, for example, raises an indexing error when traversed.'),
('Require: bits contains only 0 and 1.', "The code converts each character to an index. 'x' fails integer conversion, and '2' attempts to select a nonexistent third child."),
('Require: the path never goes below a leaf.', "Leaves have no child subtrees. In ('A', ('B', 'C')), path '01' reaches A and then raises an indexing error on the next step."),
('Ensure: return the subtree reached by the path.', 'This states the correspondence between bit paths and tree structure. In particular, following a codeword reaches the character that it encodes.'),
('Ensure: an empty path returns the input tree.', 'Traversing no edges leaves the position at the supplied root, including when that root is already a leaf.')]),
('build(freq)', [
('Require: at least two keys.', 'With no keys, waiting is empty and there is no result tree. With one key, the tree is a single leaf and its codeword is empty, so the compression format cannot distinguish different repetition counts.'),
('Require: keys are single characters.', "A leaf labelled 'AB' would give a code for 'AB', while encode processes A and B separately. Such a label also cannot be passed to ord when writing a single-character header field."),
('Require: all counts are positive.', 'Weights represent occurrences of characters present in the text. A negative count is impossible; zero describes an absent character. Some such inputs still run, but no longer represent the intended alphabet and frequency model. Positive weights justify removing unary nodes with a strict cost reduction in the optimality proof.'),
('Ensure: every key occurs as exactly one leaf.', 'codewords must provide one path for every character. Missing leaves leave characters unencodable; repeated labels overwrite dictionary entries.'),
('Ensure: every internal node has two children.', 'Tree traversals and header serialization rely on the pair representation. Both possible bit directions then have defined children at internal nodes.'),
('Ensure: minimum weighted path length.', 'This is the Huffman optimality guarantee. codewords produces, and cost measures, the minimum possible payload length among binary prefix codes for the given frequencies.'),
('Ensure: equal weights prefer earlier creation.', 'Sorted initial characters receive increasing creation numbers; every merge receives a later number. This fixes otherwise ambiguous equal-weight choices, so the exact tree is reproducible.'),
('Ensure: the first pop becomes the left child.', 'Left means 0 and right means 1. Fixing merge orientation fixes the actual codewords, not just their lengths.')]),
('collect_codes(tree, prefix)', [
('Require: a valid tree with distinct leaf characters.', 'Missing children can cause indexing errors. Distinct labels prevent insertion into result from overwriting one leaf path with another.'),
('Require: prefix is binary or empty.', "The helper prepends prefix to each path it collects. A prefix such as 'x' therefore produces nonbinary codewords. Empty prefix supports starting at the whole-tree root."),
('Ensure: keys are leaves in left-to-right order.', 'Every leaf receives an entry. Copying left_codes entries before right_codes entries into result preserves the order promised by codewords.'),
('Ensure: each code is prefix followed by the local root-to-leaf path.', 'The helper must retain the path already traversed. Starting it with an empty prefix gives the complete paths needed by codewords.')]),
('codewords(tree)', [
('Require: a valid tree with distinct leaf characters.', 'Traversal depends on valid child pairs, and repeated labels would overwrite entries. For example, two A leaves cannot both retain their different paths in one dictionary.'),
('Ensure: keys are leaves in left-to-right order.', 'This covers every character and provides the ordering specified for the code table.'),
('Ensure: values are root-to-leaf paths, 0 left and 1 right.', 'encode emits these paths and decode interprets bits in the same directions. Their agreement is necessary for round-trip correctness; path lengths also agree with depths.')]),
('cost(freq, codes)', [
('Require: codes covers every key of freq.', "The loop accesses codes[char] for every frequency entry. freq = {'A': 2} with codes = {} raises KeyError."),
('Ensure: sum freq[c] * len(codes[c]) over all c in freq.', 'Each occurrence contributes its codeword length, so this is the exact payload length for the supplied frequencies. The table driver and length comparisons rely on it. It excludes the header.')]),
('budget(freq)', [
('Require: at least two keys.', "The loop starts at b = 1. For the out-of-domain input {'A': 3}, zero bits would satisfy the minimal-capacity formula, but the implementation would return 3 instead of 0."),
('Ensure: b is the smallest width with 2**b >= len(freq).', 'The capacity condition provides enough distinct binary patterns, and minimality avoids wasting bits per character. The loop reaches this width by doubling capacity.'),
('Ensure: return b * sum(freq.values()).', 'Every occurrence uses b bits. This gives the fixed-length payload baseline used by table.py and by the cost <= budget property.')]),
('prefixfree(codes)', [
('Require: codewords are binary strings, possibly empty.', 'Strings support startswith; nonstring values may fail that operation. The binary alphabet is the assignment domain. The implementation tests prefix relationships and does not separately validate the alphabet.'),
('Ensure: True exactly when no different character has a codeword extending another, including equality.', "This is the prefix-code property used to identify boundaries without separators. Both {'A': '0', 'B': '01'} and {'A': '0', 'B': '0'} must return False. An empty codeword also conflicts with any other codeword.")]),
('tree2bits(tree)', [
('Require: a valid tree with 7-bit ASCII leaf characters.', "Missing children break recursion, and ord requires one character. A character such as 'é' has value 233: bin(ascii_code)[2:] produces eight digits, and the zero-padding loop does not shorten them. A parser expecting seven bits would therefore lose alignment."),
('Ensure: internal node = 0 + left header + right header.', 'bit2tree uses the zero marker to parse exactly two successive subtrees in the same order.'),
('Ensure: leaf = 1 + its seven ASCII bits.', 'The leaf marker distinguishes a character from a branch, and the fixed seven-bit field lets bit2tree recover the character and its exact end position.'),
('Ensure: length is (2*n - 1) + 7*n for n leaves.', 'A full tree has 2*n - 1 node markers and n character fields. compress and the length property use this exact header overhead.')]),
('bit2tree(bits, i=0)', [
('Require: i is nonnegative.', 'Python accepts negative indices as positions measured from the end, which is not the intended forward parsing offset. For example, starting the valid A header 11000001 at -1 reads its final marker-like bit and then slices the wrong character field.'),
('Require: a valid tree description starts at i; trailing bits are allowed.', "The parser assumes enough bits for each marker and character field. For example, bit2tree('1') has an empty ASCII field and fails; a shorter nonempty field can be misread without an explicit check. Allowing trailing bits is essential because decompress passes the header and payload together."),
('Ensure: return the tree described starting at i.', 'This makes parsing the inverse of tree2bits, so the receiver reconstructs the same code tree.'),
('Ensure: return next_index immediately after that description.', 'A parent stores the left parse end in right_start and starts its right subtree there. At the top level, decompress stores the returned boundary in payload_start and slices bits[payload_start:] to obtain the payload without a separator or length field.')]),
('encode(text, codes)', [
('Require: codes covers every character of text.', "Each iteration looks up codes[character]. Encoding 'AB' with only an A entry raises KeyError when it reaches B."),
('Ensure: concatenate codewords in text order.', 'Preserving order allows decode to recover the original sequence, including repeated letters, spaces and punctuation. It also makes payload length agree with cost for the text frequencies.')]),
('decode(bits, tree)', [
('Require: tree is a code tree with at least two distinct leaves.', 'Distinct leaves identify characters unambiguously, and an internal root gives every codeword at least one bit. A single-leaf empty code cannot distinguish A from repeated copies of A; the tree walk therefore requires this nondegenerate tree.'),
('Require: bits is a complete encoding under this tree.', "The tree must be the one used to encode the text. A partial path is not a complete codeword: with tree = ('A', ('B', 'C')), bits = '1' ends at an internal node and the function returns an empty text, whose re-encoding is not '1'. Nonbinary input is also outside the domain."),
('Ensure: recover the encoded text; re-encoding gives bits.', 'decompress relies on recovering exactly the original characters. Re-encoding checks that the entire payload was accounted for. In the compression pipeline the tree has at least two leaves; a one-leaf empty code cannot determine repetition counts.')]),
('compress(text)', [
('Require: printable ASCII characters, codes 32 through 126.', 'This is the permitted text domain and guarantees that every header character fits seven bits. Characters above 127 would break the fixed-width header. Nonprintable 7-bit characters may be representable but are excluded by the assignment, rather than by an explicit validation step.'),
('Require: at least two distinct characters.', 'Empty input gives no tree; one-character alphabets yield empty codewords and lose multiplicity. At least two leaves give a nonempty path to every character.'),
('Ensure: Huffman tree header followed by encoded payload.', 'The receiver first rebuilds the exact tree and then decodes the remaining bits with it. The tree comes from build, so it uses the specified tie rule.'),
('Ensure: length is (2*n - 1) + 7*n + B.', 'The tree contributes its header length and encode contributes the payload cost B. This enables exact size comparisons and the corresponding property test.')]),
('decompress(bits)', [
('Require: bits was produced by compress on a valid text.', "This supplies a complete header and a payload encoded with that tree. Empty input, for example, fails at the first header-marker lookup. Arbitrary or corrupted input need not decode correctly; validation is not required by the assignment."),
('Ensure: return the original text.', 'This is the end-to-end lossless-compression guarantee. Header reconstruction and tree-walking decoding together establish decompress(compress(text)) == text.')]),
]

ALGORITHMS = [
('Counting and structural traversal', [
'frequencies starts with an empty dictionary. After each iteration, dictionary contains exactly the counts in the processed prefix of text. get(character, 0) supplies zero for a first occurrence, and adding one accounts for the next position. Updating an existing key does not change its insertion order. At loop termination the invariant gives the required counts and first-appearance order.',
'leaves handles a leaf directly and otherwise concatenates the left and right recursive results. Structural induction gives every leaf occurrence in left-to-right order. _leaf_depths uses the same traversal while adding one per edge; depths starts it at zero and explicitly inserts each yielded (leaf, depths) pair into its local result dictionary. follow maintains current at the endpoint of the bits processed so far and selects the next child by its bit index.'
]),
('The sorted waiting list and the greedy choice', [
'build stores waiting trees as (weight, creation number, tree). It copies the keys to chars, sorts that list and appends leaves with increasing order values. Each merge begins with waiting.sort(); two pop(0) calls then remove the least entries. Their weights form new_weight, their trees form new_tree, and append adds (new_weight, order, new_tree) before order is incremented. The appended entry is not necessarily in sorted position, so sorting is repeated at the next iteration. Unique creation numbers resolve equal weights without comparing string leaves with tuple subtrees. Each merge reduces the waiting count by one, preserves the leaves and their total weight, and creates one two-child internal node. Starting with n leaves takes n - 1 merges.',
'To justify the greedy choice, consider an optimal binary prefix-code tree. We may assume every internal node has two children: removing a unary node shortens the paths below it and strictly reduces cost because all frequencies are positive. Choose a leaf of maximum depth. Its sibling is also a leaf; otherwise the sibling would have a deeper descendant.',
'Let x and y be two minimum weights, and choose that deepest sibling pair at depth D. Relabel leaves to place x and y there. Swapping a smaller weight x at depth d with a weight w >= x at depth D changes the cost by (x - w)(D - d), which is at most zero. Place the two chosen weights in the pair in turn, leaving an already placed one fixed. Thus some optimal tree has the two lightest characters as deepest siblings.',
'Contract this sibling pair to a virtual character of weight x + y. Re-expanding it adds exactly x + y to the cost, since every occurrence under the pair needs one additional edge. This added cost does not depend on the rest of the tree. If the contracted tree were not optimal, replacing it with a better contracted tree and expanding the pair would improve the original optimum, a contradiction.',
'The reduced problem is another positive-weight prefix-code problem. Induction, with two characters as the base case, proves that repeatedly merging two minimum weights is optimal. The argument applies to virtual characters representing earlier subtrees as well as to original leaves.'
]),
('Codewords, cost, fixed width and prefix checks', [
"collect_codes carries the path already taken in prefix. A leaf returns {tree: prefix}; an internal call appends 0 on the left and 1 on the right, then copies left_codes and right_codes into a fresh result dictionary using two loops. Distinct leaf characters prevent overwriting. codewords starts this traversal with ''. This gives exactly one root-to-leaf path per character in left-to-right order.",
"Characters occur only at leaves. If one character's codeword were a prefix of another's, its leaf would lie on the path to the second character and would have a descendant. That contradicts being a leaf, so the code is prefix-free. prefixfree independently checks the definition by examining each ordered pair of different character keys with startswith. Equal strings also satisfy startswith and are correctly rejected for different keys.",
'cost adds frequency times codeword length. After each iteration, total is the contribution of the frequency entries processed so far. budget maintains capacity = 2**b, starting at b = 1 and capacity = 2. While capacity is insufficient it doubles capacity and increases b. For at least two characters, the first sufficient width is the smallest possible one; multiplying it by the number of occurrences gives the fixed-length payload cost. Such a fixed-length code is a prefix code, so Huffman optimality implies cost <= budget.'
]),
('Why cost equals the sum of internal-node weights', [
"A character at depth d contributes its frequency d times, once for each internal node on its root-to-leaf path. At an internal node, the characters whose paths pass through it are exactly its descendant leaves. Their frequencies sum to that node's weight. Counting by internal nodes therefore counts the same bits as counting frequency times depth by characters.",
'Each Huffman merge creates one internal node with weight equal to the sum of its children. Thus the payload cost also equals the sum of all merge weights. Trace 2 has merge weights 14, 25, 30, 55 and 100, which sum to 224 bits. Independently, its codewords give 45*1 + 12*3 + 13*3 + 5*4 + 9*4 + 16*3 = 224.'
]),
('Encoding and decoding without separators', [
"encode appends codes[character] to encoded in text order, so encoded is always the encoding of the processed prefix. decode walks the tree: current represents the path since the last completed codeword, and decoded contains the characters already completed. For each bit, follow(current, bit) selects one child. Reaching a leaf appends its character to decoded and resets current to tree. Reusing follow keeps path selection in the tree layer; decode does not search a code table.",
'Because the code is prefix-free, reaching a leaf identifies a complete codeword and no longer codeword can extend it. No separator is needed before starting the next walk. For a valid payload, the final bit completes a codeword, so the walk ends at the root after its reset. This establishes the inverse relationship with encode. Spaces in the original text are encoded as ordinary characters; they are not separators in the payload.'
]),
('The header and its self-delimiting structure', [
'tree2bits writes a preorder description: a leaf contributes a 1 marker and seven ASCII bits, while an internal node contributes 0 followed by its two subtree descriptions. A full tree with n leaves has n - 1 internal nodes: its edge count is both twice the internal-node count and one less than the total node count. There are therefore 2*n - 1 marker bits and 7*n character bits, giving 9*n - 1 header bits.',
'At a leaf, tree2bits calculates ascii_code, takes bin(ascii_code)[2:] as binary_digits and prepends zeros until there are seven digits. bit2tree reverses this by setting next_index = i + 8, slicing ascii_bits after the marker, and converting those bits to ascii_code and then character. At an internal marker, it parses the left subtree at i + 1, stores its end in right_start, parses the right subtree there and returns next_index. By structural induction, each call rebuilds exactly one tree and returns the first unread position.',
'This recursive grammar determines its own end: a leaf has fixed size, and an internal node has exactly two complete descriptions. Consequently, a following payload cannot be mistaken for another required subtree after the root parse has finished. The returned position separates the header from the payload without a separator or explicit header-length field.'
]),
('The complete protocol and equal-weight choices', [
'compress composes the lower-level operations: count, build, derive codes, serialize the tree and encode the text. Its result is header + payload. decompress parses one tree, stores the boundary in payload_start, takes bits[payload_start:] and decodes it with the reconstructed tree. Since header parsing reverses serialization and decoding reverses encoding, the composition recovers the original valid text.',
'Different tie rules may produce different trees and codewords. Any rule that still selects two minimum-weight trees satisfies the same exchange argument and reaches the same minimum cost. The assignment additionally fixes sorted leaf creation, earlier-creation priority and left-child orientation to make the exact output reproducible. With a fixed number of leaves, different optimal trees also have the same header length under this format.'
])
]

TEST_SPECS = [
('merge_weights(tree, freq)',
 'Require: tree is valid and freq covers every leaf. Invalid tuples break recursion; a missing frequency raises KeyError during the descendant sum.',
 'Ensure: return the descendant-frequency sums at internal nodes. Summing this list supplies an independent structural calculation for the cost identity, rather than just repeating the cost formula.'),
('driver_output(script, argument)',
 'Require: script names a local driver and argument is valid for it. A nonexistent script or invalid input can make the subprocess exit unsuccessfully.',
 'Ensure: on normal return, the driver exited successfully with empty stderr, and its stdout is returned. The example tests can therefore check exact output, including spaces and final newlines; failures raise an exception.'),
('test_frequencies(self)',
 'Require: self is a HuffmanTests instance. The method uses unittest assertion methods; an unrelated object may not provide them.',
 'Ensure: normal completion verifies the reference counts and first-appearance order. An assertion failure identifies a frequency-table regression.'),
('test_tree_and_code_examples(self)',
 'Require: self is a HuffmanTests instance, so unittest assertions are available.',
 'Ensure: normal completion verifies the stated tree, leaf/depth order, followed paths, codewords, costs and positive/negative prefix cases. These cover the required representation and exact tie rule.'),
('test_header_example(self)',
 'Require: self is a HuffmanTests instance, so unittest assertions are available.',
 'Ensure: normal completion verifies serialization, parsing, trailing bits and nonzero start positions. These checks protect both tree recovery and the returned boundary position.'),
('test_abracadabra(self)',
 'Require: self is a HuffmanTests instance, so unittest assertions are available.',
 'Ensure: normal completion verifies the reference tree, payload, full message and all three driver outputs. This checks agreement across modules and exact command-line formatting.'),
('test_phrase_drivers(self)',
 'Require: self is a HuffmanTests instance, so unittest assertions are available.',
 'Ensure: normal completion verifies all three reference outputs for the phrase with spaces. This checks that a space is a normal encoded character and that driver output remains exact.'),
('test_properties(self)',
 'Require: self is a HuffmanTests instance, so unittest assertions and subtests are available.',
 'Ensure: normal completion verifies all six assignment properties on each admissible sample. The varied samples exercise consequences of the coding principles beyond the fixed examples; finite tests support, but do not replace, the proofs.')
]
