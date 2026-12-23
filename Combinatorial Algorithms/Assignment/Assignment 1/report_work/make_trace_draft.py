"""Prepare an editable trace appendix from captured execution evidence."""

import ast
import json
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'report_work/execution_evidence.json').read_text())
doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Inches(8.5), Inches(11)
section.top_margin = section.bottom_margin = section.left_margin = section.right_margin = Inches(1)
for name in ('Normal', 'Title', 'Heading 1', 'Heading 2', 'Caption', 'Header', 'Footer'):
    style = doc.styles[name]
    style.font.name = 'Times New Roman'
    style.font.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    if fonts is not None:
        for key in list(fonts.attrib):
            if key.endswith('Theme'):
                del fonts.attrib[key]
        for key in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
            fonts.set(qn('w:' + key), 'Times New Roman')
doc.styles['Normal'].font.size = Pt(12)
doc.styles['Normal'].paragraph_format.line_spacing = 1.1
doc.styles['Normal'].paragraph_format.space_after = Pt(6)
doc.styles['Title'].font.size = Pt(18)
for name, size in [('Heading 1', 15), ('Heading 2', 12)]:
    doc.styles[name].font.size = Pt(size)
    doc.styles[name].paragraph_format.space_before = Pt(12)
    doc.styles[name].paragraph_format.space_after = Pt(6)
    doc.styles[name].paragraph_format.keep_with_next = True
for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):
    border.set(qn('w:val'), 'nil')

footer = section.footer.paragraphs[0]
footer.alignment = 1
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)


def p(text, style=None):
    return doc.add_paragraph(text, style)


def h(text, new_page=False):
    doc.add_heading(text, level=1)


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.autofit = False
    for col, width in zip(t.columns, widths):
        col.width = Inches(width)
    for cell, width, text in zip(t.rows[0].cells, widths, headers):
        cell.width = Inches(width)
        cell.text = str(text)
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), 'E7E7E7')
        cell._tc.get_or_add_tcPr().append(shading)
        cell.paragraphs[0].runs[0].bold = True
    repeat = OxmlElement('w:tblHeader')
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for values in rows:
        cells = t.add_row().cells
        for cell, value, width in zip(cells, values, widths):
            cell.width = Inches(width)
            cell.text = str(value)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        item = OxmlElement('w:' + edge)
        item.set(qn('w:val'), 'single')
        item.set(qn('w:sz'), '4')
        item.set(qn('w:color'), 'D9D9D9')
        borders.append(item)
    t._tbl.tblPr.append(borders)
    for index, row in enumerate(t.rows):
        no_split = OxmlElement('w:cantSplit')
        row._tr.get_or_add_trPr().append(no_split)
        for cell in row.cells:
            cell.vertical_alignment = 0
            for para in cell.paragraphs:
                para.paragraph_format.space_after = Pt(1.5)
                para.paragraph_format.space_before = Pt(1.5)
                para.paragraph_format.line_spacing = 1.0
                if index == 0 or (len(rows) <= 6 and index < len(t.rows) - 1):
                    para.paragraph_format.keep_with_next = True
                for run in para.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(10)
    spacer = p('')
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = Pt(3)
    return t


p('Huffman Coding: Execution Traces', 'Title')
p('Working draft for the Assignment 1 report')
p('Rui Tang (999025489) and Yucheng Wu (999027949)')
p('These seven trace groups were captured from the actual package at commit ' + data['commit'][:7] +
  '. The submitted algorithm files were not instrumented or modified. The draft uses the variable names in those files. '
  'It is an execution-trace appendix, not the complete report: module design, full specification justifications, '
  'correctness arguments and the final contribution statement still need to be integrated.')
p('Tables show states after the stated operation. Recursive-call tables are listed in call-entry order; '
  'each returned result is matched to that same call, even though nested calls finish first. '
  'A space character is written as \' \' so it remains visible.')

h('1. Counting character frequencies')
t = data['trace1']
p("Call: frequencies(" + repr(t['text']) + '). The input has eight characters and repeats both a and the space. '
  'It demonstrates insertion of new keys, updating existing counts, and preservation of first-appearance order.')
rows = []
previous = {}
for i, step in enumerate(t['steps'], 1):
    character = ast.literal_eval(step['character'])
    current = ast.literal_eval(step['dictionary'])
    old = previous.get(character, 0)
    explanation = (f'First occurrence: get returns 0; insert count 1.' if old == 0 else
                   f'Existing count {old}; add one to obtain {old + 1}. Key order is unchanged.')
    rows.append([i, step['character'], step['dictionary'], explanation])
    previous = current
table(['#', 'character', 'dictionary after the update', 'Why this state occurs'], rows, [.4, .85, 2.85, 2.4])
p('Returned value: ' + t['result'] + '. The keys are a, !, space, ? in first-appearance order; '
  'the counts 4 + 1 + 2 + 1 sum to 8. This checks every part of the frequencies ensure clause.')


def build_section(number, record, explanation):
    h(f'{number}. Building a Huffman tree' + (' with ties' if number == 3 else ''), True)
    p('Call: build(' + record['freq'] + '). ' + explanation)
    p('Each entry in waiting is (weight, creation number, tree). chars = ' + record['chars'] +
      '; the initial leaf-creation loop appends one entry per character and leaves order = ' + record['initial_order'] +
      '. Each merge begins with waiting.sort(), so weight is compared first and the unique creation number '
      'breaks ties. Two waiting.pop(0) calls assign left_weight, left_tree and right_weight, right_tree. '
      'The new entry is appended at the end; the next iteration sorts again. These are actual list states, '
      'including the unsorted initial state and the states immediately after each append.')
    doc.add_heading('Initial waiting state', level=2)
    initial = ast.literal_eval(record['initial'])
    table(['List index', 'Entry in waiting'], list(enumerate(map(repr, initial))), [.7, 5.8])
    for index, step in enumerate(record['iterations'], 1):
        first, second = ast.literal_eval(step['first']), ast.literal_eval(step['second'])
        doc.add_heading(f'Iteration {index}', level=2)
        p('After waiting.sort(), before either pop: ' + step['sorted_waiting'] + '.')
        p('First pop: ' + step['first'] + '. Second pop: ' + step['second'] + '.').paragraph_format.keep_with_next = True
        if first[0] == second[0]:
            reason = (f'The weights are both {first[0]}, so creation number {first[1]} is selected before '
                      f'{second[1]}. This is the required earlier-creation tie rule.')
        else:
            reason = f'These are the two lightest available trees; weight {first[0]} is selected before {second[0]}.'
        p(reason + ' The first pop becomes left and the second becomes right. '
          f'new_weight = {first[0]} + {second[0]} = ' + step['new_weight'] + '. '
          'new_tree = ' + step['new_tree'] + '. Append (new_weight, order, new_tree), using order = ' +
          str(int(step['order']) - 1) + '; then increment order to ' + step['order'] + '.')
        waiting = ast.literal_eval(step['waiting'])
        table(['List index', 'waiting after this iteration'], list(enumerate(map(repr, waiting))), [.7, 5.8])
    p('Returned tree: ' + record['tree'] + '. Only one tree remains. Each input character occurs once, '
      'because each merge combines disjoint sets of leaves without discarding any leaf. '
      'Every new internal node has exactly two children. The total weight is preserved at every iteration.')
    if number == 2:
        p('There are six leaves, so five merges are performed. Their weights are 14, 25, 30, 55 and 100; '
          'the sum is 224, equal to cost for the returned tree. The optimality guarantee requires the exchange '
          'argument in the report; observing this one execution alone is not a proof of global optimality.')
    else:
        p('Input text for this call: ' + repr(record['text']) + '. It has eight characters. '
          'The first iteration ties ! and ? at weight 1; the second ties the existing space leaf with a newly '
          'merged tree at weight 2; the last ties a with a newly merged tree at weight 4. '
          'This tests both leaf ties and ties between an older leaf and a newer internal tree.')
        p('For example, choosing the later-created tree first only in the final tie would swap the two root '
          'children. Every codeword would change its first bit, but its length would stay the same. '
          'The payload cost would therefore remain 14 bits. The submitted implementation uses the required '
          'earlier-created tree first, so this alternative is explanatory only.')


build_section(2, data['trace2'], 'This is the six-character frequency map required by the assignment. '
              'It exercises all five merges and gives the reference tree used in Trace 4.')
build_section(3, data['trace3'], 'The map comes from frequencies(' + repr(data['trace3']['text']) +
              '). It was chosen to produce equal-weight decisions at three successive merges.')

h('4. Reading codewords from the tree', True)
t = data['trace4']
p('Call: codewords(' + t['tree'] + '). This is exactly the tree returned in Trace 2. '
  "codewords calls collect_codes(tree, '') and returns its dictionary. The helper appends '0' on the left "
  "and '1' on the right; reaching a leaf returns {tree: prefix}. Internal calls combine left_codes and right_codes "
  'by copying their entries into result with two loops, left first. The table includes every helper call.')
rows = []
for i, call in enumerate(t['calls'], 1):
    args = call['arguments']
    leaf = isinstance(ast.literal_eval(args['tree']), str)
    rows.append([i, args['tree'], args['prefix'], call['result'],
                 'Leaf: return its path.' if leaf else 'Recurse; copy left_codes, then right_codes into result.'])
table(['#', 'tree', 'prefix', 'Returned dictionary', 'Operation'], rows, [.35, 1.7, .65, 2.25, 1.55])
p('Returned by codewords: ' + t['result'] + '. The keys are a, c, b, f, e, d in left-to-right leaf order. '
  'Each value records the root-to-leaf path, which checks the ensure clause. '
  'The longest paths have four bits; their final dictionaries are returned through the calls that visited their ancestors.')

h('5. Encoding and decoding a short text', True)
t = data['trace5']
p('Chosen text: ' + repr(t['text']) + '. It contains a letter, a space and two punctuation marks. '
  'There are four distinct characters, so its tree can also be reused for Trace 6. '
  'Tree: ' + t['tree'] + '. Codes: ' + t['codes'] + '.')
doc.add_heading('Encoding', level=2)
p('Call: encode(' + repr(t['text']) + ', ' + t['codes'] + '). Initially encoded is the empty string. '
  'Each iteration appends codes[character] to encoded; repeated characters are visited again in text order.')
codes = ast.literal_eval(t['codes'])
table(['Step', 'character', 'codes[character] appended', 'encoded after this iteration'],
      [[i, row['character'], repr(codes[ast.literal_eval(row['character'])]), row['encoded']]
       for i, row in enumerate(t['encode_steps'], 1)], [.5, .85, 1.7, 3.45])
p('Returned value: ' + repr(t['payload']) + '. Concatenating the six selected codewords in text order '
  'produces this exact 11-bit string, checking the encode ensure clause.')
doc.add_heading('Decoding', level=2)
p('Call: decode(' + repr(t['payload']) + ', ' + t['tree'] + '). Initially current = tree and decoded is empty. '
  'For each bit, current = follow(current, bit) moves one edge. If current is a string, '
  'the function appends that leaf to decoded and resets current to tree. Otherwise it continues from the subtree. '
  'The helper follow selects current[int(bit)], so this is still a tree walk, not a code-table search.')
rows = []
for i, row in enumerate(t['decode_steps'], 1):
    rows.append([i, row['bit'], row['current'], row['decoded'],
                 'Yes: append the leaf, then current = tree.' if row['reset'] else
                 'No: this is an internal node; continue from it.'])
table(['Bit #', 'bit', 'current before reset', 'decoded after this bit', 'Return to root?'], rows,
      [.45, .4, 1.8, 1.1, 2.75])
p('Returned value: ' + repr(t['text']) + '. Re-encoding it yields ' + repr(t['payload']) +
  ', checking the decode ensure clause. The resets show how complete codewords are recognized without separators.')

h('6. Writing and reading the header', True)
t = data['trace6']
p('Chosen tree: ' + t['tree'] + '. Its four leaves satisfy the required minimum. '
  'The deeper right subtree checks that the parser uses returned positions rather than assuming every subtree '
  'has a fixed size. The space leaf also exercises zero-padding in 7-bit ASCII.')
doc.add_heading('tree2bits recursion', level=2)
p('Call: tree2bits(' + t['tree'] + '). An internal call unpacks left and right and sets result to '
  "'0' + tree2bits(left) + tree2bits(right). A leaf obtains ascii_code with ord, removes the 0b prefix "
  'from bin(ascii_code), and prepends zeros to binary_digits until its length is seven. '
  'Its result is the 1 marker followed by binary_digits. The table shows every recursive call.')
rows = []
for i, call in enumerate(t['write_calls'], 1):
    tree = ast.literal_eval(call['arguments']['tree'])
    why = (('ascii_code = ' + call['final_locals']['ascii_code'] +
            '; binary_digits = ' + call['final_locals']['binary_digits'] + '.') if isinstance(tree, str)
           else 'result: 0, then recursive left and right headers.')
    rows.append([i, repr(tree), call['result'], why])
table(['#', 'tree', 'Returned bits', 'Why'], rows, [.4, 1.55, 2.75, 1.8])
p('Returned header: ' + repr(t['header']) + '. Its length is 35 = (2 * 4 - 1) + 7 * 4 bits: '
  'seven node markers plus four 7-bit characters. This checks the serialization ensure clause.')
padding_rows = []
for call in t['write_calls']:
    leaf = ast.literal_eval(call['arguments']['tree'])
    if isinstance(leaf, str):
        states = []
        for state in call['states']:
            if 'binary_digits' in state and (not states or states[-1] != state['binary_digits']):
                states.append(state['binary_digits'])
        padding_rows.append([repr(leaf), ' -> '.join(states),
                             'No iteration: already seven bits.' if len(states) == 1 else
                             'One iteration: prepend 0; seven bits reached.'])
table(['Leaf', 'binary_digits: initial and after each padding iteration', 'Why the loop stops'],
      padding_rows, [.6, 3.25, 2.65])
doc.add_heading('bit2tree recursion', level=2)
p('Call: bit2tree(' + repr(t['header']) + ', 0). The same bits string is passed into all seven calls below. '
  'A leaf sets next_index = i + 8. An internal call parses the left child at i + 1, '
  'uses the returned right_start to parse the right child, and returns next_index after that child.')
rows = []
for n, call in enumerate(t['read_calls'], 1):
    i = ast.literal_eval(call['arguments']['i'])
    tree, end = ast.literal_eval(call['result'])
    v = call['final_locals']
    explanation = ('ascii_bits = ' + v['ascii_bits'] + '; ascii_code = ' + v['ascii_code'] +
                   f'; next_index = {i} + 8.' if isinstance(tree, str) else
                   'left starts at ' + str(i + 1) + '; right_start = ' + v['right_start'] +
                   '; next_index = ' + v['next_index'] + '.')
    rows.append([n, i, t['header'][i], repr(tree), end, explanation])
table(['#', 'i', 'bits[i]', 'Returned tree', 'next_index', 'Variables and operation'], rows,
      [.3, .3, .5, 1.4, .85, 3.15])
p('Final returned pair: (' + t['tree'] + ', 35). The reconstructed tree equals the original and position 35 '
  'is immediately after its description. A payload appended to this header would start at 35; '
  'the parser needs no separator or explicit header length.')

h('7. Compressing and decompressing the complete message', True)
t = data['trace7']
p('Chosen text: ' + repr(t['text']) + ', the same text as Trace 5. This connects the individual operations '
  'and makes the header overhead visible on a short message.')
doc.add_heading('Compression', level=2)
p('Call: compress(' + repr(t['text']) + '). The following values were captured from the actual call. '
  'Each row is the value produced by the corresponding assignment in compress.')
v = t['compress']
operations = [('counts', 'frequencies(text): count characters.'),
              ('tree', 'build(counts): choose the required Huffman tree.'),
              ('codes', 'codewords(tree): derive the encoding table.'),
              ('header', 'tree2bits(tree): serialize the tree.'),
              ('payload', 'encode(text, codes): encode the original text.')]
table(['Variable', 'Actual value', 'Operation'], [[name, v[name], reason] for name, reason in operations],
      [.85, 3.45, 2.2])
p('Returned header + payload: ' + repr(t['packed']) + '. The header is 35 bits and the payload is 11 bits, '
  'so the full message is 46 bits. This equals (2 * 4 - 1) + 7 * 4 + 11, as required by compress.ensure.')
doc.add_heading('Decompression', level=2)
p('Call: decompress(' + repr(t['packed']) + ').')
v = t['decompress']
table(['Step', 'Actual result', 'Explanation'], [
    ['tree, payload_start = bit2tree(bits)', '(' + v['tree'] + ', ' + v['payload_start'] + ')', 'Rebuild the tree and locate the end of the header.'],
    ['payload = bits[payload_start:]', v['payload'], 'Keep only the bits starting at position 35.'],
    ['decode(payload, tree)', repr(t['text']), 'Walk the restored tree and return the original text.'],
], [1.55, 2.85, 2.1])
p('The returned text equals the input to compress, checking the decompress ensure clause. '
  'The complete message contains all information needed to decode it; no separately supplied tree is used.')
doc.add_heading('Length comparison and reflection evidence', level=2)
table(['Copies', 'Text length', 'Header bits', 'Payload bits', 'Total bits', '7-bit ASCII', 'Fixed-length payload'],
      [[r[k] for k in ('copies', 'characters', 'header', 'payload', 'total', 'ascii7', 'fixed')]
       for r in t['comparisons']], [.8, .75, .75, .8, .75, .85, 1.8])
p('For one copy, the compressed message uses 46 bits, exceeding both 42 bits for 7-bit ASCII and 12 bits '
  'for the fixed-length payload. The Huffman payload itself uses only 11 bits; it is the 35-bit header '
  'that reverses the saving on this short text. The fixed-length comparison here is the assignment\'s '
  'budget baseline and does not include a transmitted fixed-length codebook.')
p('Repeating the text scales every frequency by the same factor, preserving the tree and its 35-bit header. '
  'For r copies, the complete message uses 35 + 11r bits, versus 42r ASCII bits and 12r fixed-length payload bits. '
  'It is shorter than ASCII for integer r >= 2, and shorter than the fixed-length payload baseline for r >= 36 '
  '(equal at r = 35). At 100 copies the measured totals are 1135, 4200 and 1200 bits respectively.')

out = ROOT / 'output/documents/execution_traces_draft.docx'
out.parent.mkdir(parents=True, exist_ok=True)
doc.save(out)
print(out)
