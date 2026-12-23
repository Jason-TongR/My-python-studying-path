"""Build the complete report from source-matched execution evidence."""

import ast
import hashlib
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from report_sections import SPECS, ALGORITHMS, TEST_SPECS

ROOT = Path(__file__).resolve().parents[1]
evidence = json.loads((ROOT / 'report_work/execution_evidence.json').read_text())
test_evidence = json.loads((ROOT / 'report_work/test_evidence.json').read_text())
for filename, expected in evidence['source_sha256'].items():
    actual = hashlib.sha256((ROOT / filename).read_bytes()).hexdigest()
    assert actual == expected, f'Stale execution evidence: {filename}'
assert test_evidence['returncode'] == 0

# Reuse the inspected trace appendix's native Word formatting and captured tables.
template = (ROOT / 'report_work/make_trace_draft.py').read_text()
setup = template[:template.index("p('Huffman Coding: Execution Traces'")]
setup = setup.replace(
    'if index == 0 or (len(rows) <= 6 and index < len(t.rows) - 1):',
    'if index == 0 or index == len(t.rows) - 2 or (len(rows) <= 6 and index < len(t.rows) - 1):')
ns = {'__file__': str(ROOT / 'report_work/make_trace_draft.py')}
exec(compile(setup, 'trace_document_setup', 'exec'), ns)
doc, p, table = ns['doc'], ns['p'], ns['table']
doc.styles['Normal'].paragraph_format.keep_together = True
doc.core_properties.title = 'Huffman Coding: Assignment 1 Report'
doc.core_properties.subject = 'Combinatorial Algorithms: implementation, specifications and execution traces'
doc.core_properties.author = 'Rui Tang; Yucheng Wu'
doc.core_properties.keywords = 'Huffman coding, prefix codes, execution traces'
doc.core_properties.comments = ''

for name in ('Heading 3',):
    style = doc.styles[name]
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.bold = True
    style.paragraph_format.space_before = Pt(9)
    style.paragraph_format.space_after = Pt(4)
    style.paragraph_format.keep_with_next = True
    fonts = style.element.get_or_add_rPr().find(qn('w:rFonts'))
    if fonts is not None:
        for key in list(fonts.attrib):
            if key.endswith('Theme'):
                del fonts.attrib[key]
        for key in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
            fonts.set(qn('w:' + key), 'Times New Roman')

# Paragraph text stays at 12 pt. Tables use the existing readable 10 pt style.
def heading(text, level=1, page=False):
    para = doc.add_heading(text, level=level)
    if page:
        para.paragraph_format.page_break_before = True
    return para


def clause(label, reason):
    para = doc.add_paragraph()
    para.add_run(label + ' ').bold = True
    para.add_run(reason)
    return para


def diagram():
    # The arrows express permitted dependency direction, not fictitious imports.
    im = Image.new('RGB', (1950, 900), 'white')
    d = ImageDraw.Draw(im)
    regular = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
    bold = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
    label_font, name_font = ImageFont.truetype(bold, 39), ImageFont.truetype(regular, 39)
    rows = [
        ('Drivers', 'table.py     compress.py     decompress.py'),
        ('Codec', 'codec.py'), ('Header', 'header.py'), ('Codes', 'codes.py'),
        ('Builder', 'builder.py'), ('Trees', 'trees.py'), ('Frequencies', 'frequencies.py')
    ]
    x0, x1, y0, height, gap = 20, 1930, 12, 90, 37
    for index, (label, name) in enumerate(rows):
        y = y0 + index * (height + gap)
        d.rectangle((x0, y, x1, y + height), fill='#F3F3F3', outline='#666666', width=2)
        d.line((390, y, 390, y + height), fill='#BBBBBB', width=2)
        d.text((45, y + height / 2), label, font=label_font, anchor='lm', fill='black')
        d.text((420, y + height / 2), name, font=name_font, anchor='lm', fill='black')
        if index < len(rows) - 1:
            middle, end = 975, y + height + gap - 6
            d.line((middle, y + height + 4, middle, end - 10), fill='black', width=3)
            d.polygon([(middle - 9, end - 12), (middle + 9, end - 12), (middle, end)], fill='black')
    path = ROOT / 'report_work/module_layers.png'
    im.save(path)
    return path


p('Huffman Coding: Assignment 1 Report', 'Title')
p('Combinatorial Algorithms\nGuangdong Technion Israel Institute of Technology')
p('Our implementation counts character frequencies, builds a deterministic optimal prefix-code tree, '
  'and sends its description before the encoded text. The receiver reconstructs that tree and recovers the '
  'original text. This report explains the design and contracts, proves the coding principles, and records '
  'seven executions of the submitted implementation.')

heading('1. Team members and contributions')
table(['Member', 'Student ID', 'Contribution'], [
    ['Rui Tang', '999025489', 'codes.py, header.py, codec.py, compress.py and decompress.py; preparation of the report and all seven execution traces.'],
    ['Yucheng Wu', '999027949', 'frequencies.py, trees.py, builder.py and table.py; tests.py; review and simplification of the tree, header and codec implementations.'],
], [1.05, 1.05, 4.4])

heading('2. Design')
p('The implementation follows the layers specified in the assignment README, "Design: modules and layers". '
  'An upper layer may depend on any lower layer, including by skipping rows. Figure 1 shows that permitted '
  'direction; the actual dependencies are stated below.')
doc.add_picture(str(diagram()), width=Inches(6.5))
caption = p('Figure 1. Module layers, from command-line interaction to character counting.', 'Caption')
caption.paragraph_format.space_after = Pt(6)

heading('2.1 Responsibilities and placement', 2)
table(['Module', 'Responsibility and reason for placement'], [
    ['Drivers', 'table.py reads text, calls frequencies/build/codewords/cost/budget, and prints sorted rows and totals. compress.py and decompress.py call the corresponding codec functions. These scripts contain all command-line input and printing; they define no additional functions.'],
    ['codec.py', 'encode and decode transform payloads; compress and decompress compose the complete protocol. This highest package layer coordinates the lower layers without mixing command-line output into the algorithms.'],
    ['header.py', 'tree2bits and bit2tree serialize and parse the tuple tree. They define the transmission format independently of how the Huffman tree was built or how its payload is processed.'],
    ['codes.py', 'codewords reads paths; cost and budget measure variable- and fixed-length payloads; prefixfree checks the defining prefix property. These operations concern code tables, without depending on serialization or the protocol. collect_codes carries a path prefix during recursive traversal.'],
    ['builder.py', 'build implements the greedy merge rule and its tie policy. It consumes a frequency table and returns the common Tree representation, without performing encoding or formatting.'],
    ['trees.py', 'leaves, depths and follow inspect tree structure without frequencies or transmission details. _leaf_depths carries the current depth and yields character-depth pairs, which depths converts into a dictionary. Tree is a type alias, not a function.'],
    ['frequencies.py', 'frequencies counts characters while retaining first-appearance order. This bottom layer depends only on text and can be tested without any coding or tree module.'],
], [1.05, 5.45])
p('Actual package dependencies are codec -> frequencies, builder, codes, header and trees; builder -> trees '
  'and header -> trees (for the Tree type); and the driver dependencies described above. codec also reuses '
  'follow from trees for each decoding step. codes and frequencies import no other package module, '
  'and trees uses typing. All package imports '
  'obey the permitted downward direction. __init__.py marks the package and adds no algorithm.')

heading('2.2 Representation and independent functions', 2)
p("A leaf is a one-character string; an internal node is the immutable tuple (left, right). A frequency table "
  "maps characters to positive counts, a code table maps characters to binary strings, and the transmitted "
  "message is a string of '0' and '1', as required by the README. Bits are not packed into bytes.")
p('The two package helpers each supply one piece of recursive state: collect_codes carries the path and '
  '_leaf_depths carries the depth. Neither duplicates a complete pipeline operation. Package functions use '
  'local state, do not modify their arguments and perform no input or printing. A fresh waiting list is used '
  'for sorting and merging; dictionaries and result strings are built separately from the inputs. tests.py sits '
  'outside the package and may import standard-library testing and subprocess tools.')

heading('3. Function specifications and justifications', page=True)
p('The clauses below expand the require and ensure comments in the source, explaining each condition and '
  'guarantee. The package has 17 functions, including collect_codes and _leaf_depths. Contracts assume the '
  'stated argument types and the README representations. Complete compression accepts only printable ASCII '
  'with at least two distinct characters; structural helpers may also operate on a single-leaf subtree.')
p('As the README permits assuming valid inputs, the implementation does not add general input validation. '
  'An out-of-domain value can cause an exception or a meaningless result, but not every excluded value '
  'necessarily fails locally. Such domain-only restrictions are identified explicitly below.')
for number, (name, clauses) in enumerate(SPECS, 1):
    heading(f'3.{number} {name}', 2)
    for label, reason in clauses:
        clause(label, reason)

heading('4. Algorithms and correctness')
for number, (title, paragraphs) in enumerate(ALGORITHMS, 1):
    heading(f'4.{number} {title}', 2)
    for paragraph in paragraphs:
        p(paragraph)

heading('5. Execution traces')
p('These seven groups follow the numbered requirements in the README, "Execution traces: what is required". '
  'They were captured by tracing the actual Python calls and local variables, without adding prints to or '
  'changing the submitted package. The captured working-source snapshot is based on revision ' + evidence['commit'][:7] +
  '; the exact captured source-file hashes were checked again when generating this report. A trace demonstrates the '
  'specified run; the arguments in Section 4 justify the general correctness properties.')
p("Tables show states after the stated operation. Recursive calls appear in call-entry order; each return "
  "value is matched to its own call, even though nested calls finish first. A space is shown as ' ' so it "
  "remains visible. The chosen texts are 'a! a?a a' for frequency and tie traces and 'a! a?a' for the "
  "encoding, header and complete-message traces; neither uses the prohibited worked example.")

trace_body = template[template.index("h('1. Counting character frequencies')"):template.index("out = ROOT / 'output/documents/execution_traces_draft.docx'")]
trace_body = trace_body.replace('level=2', 'level=3')
trace_body = trace_body.replace("doc.add_heading('Length comparison and reflection evidence', level=3)",
                                "doc.add_heading('Length comparison', level=3)")
trace_body = trace_body[:trace_body.index("p('Repeating the text scales every frequency")]

def trace_heading(text, new_page=False):
    number, title = text.split('. ', 1)
    return heading(f'5.{number} Trace {number}: {title}', 2)

ns['h'] = trace_heading
exec(compile(trace_body, 'captured_execution_tables', 'exec'), ns)

heading('6. Reflection')
heading('6.1 Why sender and receiver must share the tree', 2)
p("A bit string does not identify characters without a code. With tree ('A', 'B'), bit 0 means A; with "
  "('B', 'A'), it means B. Frequencies alone would also require agreement on tie choices. Our header sends "
  "the actual tree structure and leaf labels, so the receiver can reconstruct exactly the sender's code "
  "without being given the original text, frequencies or a separate code table.")
heading('6.2 When the header outweighs the saving', 2)
p("For the six-character text 'a! a?a', Huffman uses an 11-bit payload rather than the 12-bit fixed-length "
  "payload. Its four-leaf tree needs a 35-bit header, however, making 46 transmitted bits. This exceeds "
  "both 42 bits of 7-bit ASCII and the 12-bit fixed-length payload baseline. A shorter payload alone does "
  "not guarantee a shorter complete message.")
p('Repeating that text r times multiplies all frequencies by the same positive factor, preserving every '
  'weight comparison, creation tie and thus the tree. Header length remains 35, while the payload becomes '
  '11r. The total 35 + 11r is less than 42r ASCII bits for integer r >= 2. Against the fixed-length payload '
  'baseline 12r, it is larger for 1 <= r <= 34, equal at r = 35, and smaller for r >= 36. The measured '
  '100-copy case is 1135 bits in total, compared with 4200 ASCII bits and 1200 fixed-length payload bits.')
p('The fixed-length baseline is exactly budget(freq), which excludes transmission of its character '
  'mapping. Thus that comparison follows the assignment but compares our complete message with a '
  'payload-only baseline. Also, length alone does not guarantee a saving over that baseline: for example, '
  "a text consisting of repeated 'AB' has one-bit Huffman and fixed-length codewords, so the 17-bit "
  'Huffman header remains an added cost at every repetition count. Header overhead becomes small relative '
  'to a long payload, but the frequency distribution determines the payload saving.')
heading('6.3 Why the code is not unique', 2)
p('In Trace 3, the two final subtrees both have weight 4. Reversing only that final equal-weight choice '
  'changes the first bit of every codeword and leaves all lengths unchanged, so the cost remains 14. '
  'More generally, minimum-weight tie choices remain optimal by the exchange argument, although they '
  'need not preserve each individual character length. The minimum numerical cost is fixed; the tree '
  'attaining it need not be unique. The specified tie rule selects one reproducible result.')

heading('7. Validation and reproducibility')
p('The submitted tests.py was run on ' + test_evidence['date'] + ' using Python ' + test_evidence['python'] +
  '. Command: python3 -B tests.py -v. All six test methods passed with exit status 0. The property method '
  'checks 353 valid texts: five explicit samples and all strings of lengths 2 through 5 over the three '
  "characters a, space and !, excluding single-character alphabets. The explicit samples include spaces, "
  'punctuation, quoting characters, a repeated two-symbol text and every printable ASCII character.')
table(['Check', 'Evidence in tests.py'], [
    ['Reference examples', 'Exact frequencies, tree, leaf/depth order, paths, codewords, costs, header and full-message strings.'],
    ['Command-line behavior', 'Exact stdout from all three drivers for both README driver examples, with successful exit and empty stderr.'],
    ['Prefix property', 'prefixfree(codewords(build(freq))) for every sample; explicit rejected prefix and duplicate-code cases.'],
    ['Round trips', 'Both decode(encode(text, codes), tree) and decompress(compress(text)) equal text.'],
    ['Tree/code agreement', 'Leaves equal the characters once each, and depths equal codeword lengths.'],
    ['Merge-cost identity', 'cost equals the sum of independently collected internal-node weights.'],
    ['Message length', 'Compressed length equals (2*n - 1) + 7*n + cost.'],
    ['Fixed-length bound', 'cost is no greater than budget for every sample.'],
    ['Parser boundaries', 'Header parsing also checks trailing bits and a nonzero starting position.'],
], [1.45, 5.05])
p('The traces and their length comparisons were additionally captured from direct function executions '
  'and checked against their returned values. The six-symbol run has five merges and 11 recursive '
  'collect_codes calls; the four-leaf header has seven serialization calls and seven parsing calls. '
  'The 11-bit payload decodes to the original six-character text. These finite checks support the '
  'implementation; they do not replace the optimality and inverse arguments in Section 4.')
p('An additional equivalence review compared the final simplified implementation with the earlier '
  'working version. All 1,089 frequency maps with two through six symbols and weights from 1 through 3 '
  'produced the same trees, including when dictionary insertion order was reversed. All 457 text cases '
  'produced identical code tables, payloads and complete messages and decoded correctly. The review also '
  'matched 255 header cases and 399 short prefix-code tables, checked that input arguments were preserved '
  'and package functions printed nothing, and checked Python 3.10 syntax and permitted import directions. '
  'This checks output equivalence; the execution traces above were captured anew from the final source.')
p("To reproduce the main short-text example, run table.py and compress.py with the argument 'a! a?a', "
  'then pass the printed bit string to decompress.py. The table ends with cost 11 fixed 12, the complete '
  'bit string has length 46, and decompression prints the original text. The three drivers print only '
  'their specified results. The required Python version is 3.10 or later, and the implementation uses '
  'only permitted standard-library imports inside the package.')

heading('Appendix A. Specifications of the optional test functions')
p('The eight functions and methods in tests.py are included here to cover every function in the submitted '
  'source. Each test returns None when its assertions pass; a failed assertion or subprocess check '
  'raises an exception. Every method receives the unittest case instance self, which supplies its '
  'assertion operations. The helpers return the values described below.')
for number, (name, req, ens) in enumerate(TEST_SPECS, 1):
    heading(f'A.{number} {name}', 2)
    for text in (req, ens):
        label, reason = text.split(': ', 1)
        para = clause(label + ':', reason)
        if text == req:
            para.paragraph_format.keep_with_next = True

heading('Source basis and scope', 2)
p('The requirements and notation are taken from the supplied README.md, especially "Design: modules and '
  'layers", "Algorithms", "Bonus Points: Tests" and "Submission". Function clauses, variable names '
  'and executions refer to the submitted huffman modules, the three drivers and tests.py. The report '
  'describes the current implementation and measured tests, rather than planned future test additions. '
  'No full source listing is included.')

out = ROOT / 'output/documents/report.docx'
out.parent.mkdir(parents=True, exist_ok=True)
doc.save(out)

# Independent content inventory for report maintenance; not part of the submission.
inventory = {
    'package_functions': [name for name, _ in SPECS],
    'test_functions': [name for name, _, _ in TEST_SPECS],
    'trace_groups': 7,
    'source_commit': evidence['commit'],
    'word_count': sum(len(par.text.split()) for par in doc.paragraphs) +
                  sum(len(cell.text.split()) for t in doc.tables for row in t.rows for cell in row.cells),
}
(ROOT / 'report_work/report_inventory.json').write_text(json.dumps(inventory, indent=2) + '\n')
print(out)
print(json.dumps({'package_functions': len(SPECS), 'test_functions': len(TEST_SPECS),
                  'trace_groups': 7, 'words': inventory['word_count']}))
