"""Capture execution evidence without changing the submitted Huffman package."""

import ast
import hashlib
import inspect
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from huffman.builder import build
from huffman.codec import compress, decompress, decode, encode
from huffman.codes import budget, codewords, cost
from huffman.frequencies import frequencies
from huffman.header import bit2tree, tree2bits


def position(function, fragment):
    lines, start = inspect.getsourcelines(function)
    return next(start + i for i, line in enumerate(lines) if fragment in line)


def capture(function, *args):
    events, frames, serial = [], {}, 0

    def tracer(frame, event, result):
        nonlocal serial
        if Path(frame.f_code.co_filename).parent != ROOT / 'huffman':
            return None
        if event == 'call':
            serial += 1
            frames[id(frame)] = serial
        values = {key: repr(value) for key, value in frame.f_locals.items()
                  if not callable(value)}
        if event in ('call', 'line', 'return'):
            events.append({'id': frames[id(frame)], 'function': frame.f_code.co_name,
                           'event': event, 'line': frame.f_lineno, 'locals': values,
                           'result': repr(result) if event == 'return' else None})
        if event == 'return':
            frames.pop(id(frame))
        return tracer

    previous = sys.gettrace()
    try:
        sys.settrace(tracer)
        result = function(*args)
    finally:
        sys.settrace(previous)
    return result, events


def select(events, name, event='line', line=None):
    return [item for item in events if item['function'] == name
            and item['event'] == event and (line is None or item['line'] == line)]


def calls(events, name):
    starts = select(events, name, 'call')
    ends = {item['id']: item for item in select(events, name, 'return')}
    return [{'arguments': item['locals'], 'result': ends[item['id']]['result'],
             'final_locals': ends[item['id']]['locals'],
             'states': [event['locals'] for event in events
                        if event['id'] == item['id'] and event['event'] == 'line']}
            for item in starts]


def build_evidence(freq):
    tree, events = capture(build, freq)
    snapshots = select(events, 'build', line=position(build, 'while len(waiting)'))
    sorted_snapshots = select(events, 'build',
                             line=position(build, 'left_weight, _, left_tree ='))
    states = [ast.literal_eval(item['locals']['waiting']) for item in snapshots]
    iterations = []
    for sorted_state, after in zip(sorted_snapshots, snapshots[1:]):
        ordered = ast.literal_eval(sorted_state['locals']['waiting'])
        values = after['locals']
        first, second = ordered[:2]
        iterations.append({'first': repr(first), 'second': repr(second),
                           'sorted_waiting': repr(ordered),
                           'new_weight': values['new_weight'], 'new_tree': values['new_tree'],
                           'waiting': values['waiting'], 'order': values['order']})
    return {'freq': repr(freq), 'tree': repr(tree), 'initial': repr(states[0]),
            'chars': snapshots[0]['locals']['chars'], 'initial_order': snapshots[0]['locals']['order'],
            'iterations': iterations, 'events': events}


def main():
    long_text, short_text = 'a! a?a a', 'a! a?a'
    freq, freq_events = capture(frequencies, long_text)
    freq_steps = select(freq_events, 'frequencies',
                        line=position(frequencies, 'for character in text:'))
    freq_steps = [event['locals'] for event in freq_steps if 'character' in event['locals']]
    assert len(freq_steps) == len(long_text)
    assert list(freq) == list(dict.fromkeys(long_text)) and sum(freq.values()) == len(long_text)

    fixed_freq = {'a': 45, 'b': 13, 'c': 12, 'd': 16, 'e': 9, 'f': 5}
    fixed_build = build_evidence(fixed_freq)
    tie_build = build_evidence(freq)
    fixed_tree = ast.literal_eval(fixed_build['tree'])
    codes, code_events = capture(codewords, fixed_tree)
    assert cost(fixed_freq, codes) == 224

    tree = build(frequencies(short_text))
    short_codes = codewords(tree)
    payload, encode_events = capture(encode, short_text, short_codes)
    encode_steps = [item['locals'] for item in select(encode_events, 'encode',
                    line=position(encode, 'for character in text:')) if 'character' in item['locals']]
    recovered, decode_events = capture(decode, payload, tree)
    reached = select(decode_events, 'decode', line=position(decode, 'if isinstance(current, str):'))
    after = [item for item in select(decode_events, 'decode',
             line=position(decode, 'for bit in bits:')) if 'bit' in item['locals']]
    assert len(reached) == len(after) == len(payload)
    decode_steps = []
    for end, next_step in zip(reached, after):
        values = end['locals']
        decode_steps.append({'bit': values['bit'], 'current': values['current'],
                             'decoded': next_step['locals']['decoded'],
                             'reset': isinstance(ast.literal_eval(values['current']), str)})
    assert recovered == short_text

    header, write_events = capture(tree2bits, tree)
    parsed, read_events = capture(bit2tree, header)
    assert parsed == (tree, 35) and len(header) == 35
    packed, compress_events = capture(compress, short_text)
    original, decompress_events = capture(decompress, packed)
    assert original == short_text and len(packed) == 46 and len(payload) == 11

    comparisons = []
    for copies in (1, 10, 100):
        text = short_text * copies
        f = frequencies(text)
        t = build(f)
        comparisons.append({'copies': copies, 'characters': len(text),
                            'header': len(tree2bits(t)), 'payload': cost(f, codewords(t)),
                            'total': len(compress(text)), 'ascii7': len(text) * 7,
                            'fixed': budget(f)})

    files = list((ROOT / 'huffman').glob('*.py')) + [ROOT / name for name in
              ('table.py', 'compress.py', 'decompress.py', 'tests.py', 'README.md')]
    output = {'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT,
                                                text=True).strip(),
              'source_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in files},
              'trace1': {'text': long_text, 'steps': freq_steps, 'result': repr(freq)},
              'trace2': fixed_build, 'trace3': {'text': long_text, **tie_build},
              'trace4': {'tree': repr(fixed_tree), 'result': repr(codes),
                         'calls': calls(code_events, 'collect_codes')},
              'trace5': {'text': short_text, 'tree': repr(tree), 'codes': repr(short_codes),
                         'payload': payload, 'encode_steps': encode_steps, 'decode_steps': decode_steps},
              'trace6': {'tree': repr(tree), 'header': header,
                         'write_calls': calls(write_events, 'tree2bits'),
                         'read_calls': calls(read_events, 'bit2tree')},
              'trace7': {'text': short_text, 'packed': packed,
                         'compress': select(compress_events, 'compress', 'return')[0]['locals'],
                         'decompress': select(decompress_events, 'decompress', 'return')[0]['locals'],
                         'comparisons': comparisons}}
    path = ROOT / 'report_work' / 'execution_evidence.json'
    path.write_text(json.dumps(output, indent=2, ensure_ascii=False) + '\n')
    print('Seven trace groups captured from the unmodified package.')
    print('Source commit:', output['commit'])
    print('Trace 1 steps:', len(freq_steps), '; build iterations:', len(fixed_build['iterations']), len(tie_build['iterations']))
    print('Recursive code calls:', len(output['trace4']['calls']), '; decoded bits:', len(decode_steps))
    print('Header recursive calls:', len(output['trace6']['write_calls']), len(output['trace6']['read_calls']))
    print('Header / payload / total:', len(header), len(payload), len(packed))


if __name__ == '__main__':
    main()
