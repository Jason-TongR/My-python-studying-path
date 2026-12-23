"""Audit the simplified package against the source used for the first report."""

import ast
import contextlib
import copy
import hashlib
import importlib
import io
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
BASELINE = 'c3b52a1'


def main():
    with tempfile.TemporaryDirectory(prefix='huffman-equivalence-') as directory:
        parent = Path(directory)
        package = parent / 'huffman_reference'
        package.mkdir()
        for path in (ROOT / 'huffman').glob('*.py'):
            source = subprocess.check_output(
                ['git', 'show', BASELINE + ':huffman/' + path.name], cwd=ROOT)
            (package / path.name).write_bytes(source)
        sys.path.insert(0, directory)
        old = {name: importlib.import_module('huffman_reference.' + name)
               for name in ('frequencies', 'trees', 'builder', 'codes', 'header', 'codec')}
        new = {name: importlib.import_module('huffman.' + name) for name in old}

        maps = 0
        for count in range(2, 7):
            chars = 'abcdef'[:count]
            for weights in itertools.product((1, 2, 3), repeat=count):
                freq = dict(zip(chars, weights))
                before = list(freq.items())
                expected = old['builder'].build(freq)
                assert new['builder'].build(freq) == expected
                assert new['builder'].build(dict(reversed(before))) == expected
                assert list(freq.items()) == before
                maps += 1

        samples = ['a! a?a', '  !?  ', '"A\\B" -- \'ok\'?', '01' * 128,
                   ''.join(chr(code) for code in range(32, 127))]
        for length in range(2, 6):
            samples.extend(''.join(chars) for chars in itertools.product('a !', repeat=length)
                           if len(set(chars)) >= 2)
        assert len(samples) == 353
        rng = random.Random(20261203)
        samples.extend(['a' * 10000 + '!', ' !?' * 333, samples[4] * 10, 'AB' * 500])
        for _ in range(100):
            text = ''.join(rng.choice(samples[4]) for _ in range(rng.randrange(2, 301)))
            if len(set(text)) < 2:
                text += 'a' if text[0] != 'a' else '!'
            samples.append(text)

        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            for text in samples:
                freq = new['frequencies'].frequencies(text)
                assert list(freq.items()) == list(old['frequencies'].frequencies(text).items())
                freq_before = copy.deepcopy(freq)
                tree = new['builder'].build(freq)
                assert tree == old['builder'].build(freq)
                codes = new['codes'].codewords(tree)
                codes_before = copy.deepcopy(codes)
                assert list(codes.items()) == list(old['codes'].codewords(tree).items())
                assert new['trees'].leaves(tree) == old['trees'].leaves(tree)
                assert list(new['trees'].depths(tree).items()) == list(old['trees'].depths(tree).items())
                assert list(new['trees']._leaf_depths(tree, 4)) == list(old['trees']._leaf_depths(tree, 4))
                assert new['trees'].follow(tree, '') == tree
                for char, bits in codes.items():
                    assert new['trees'].follow(tree, bits) == char
                assert new['codes'].prefixfree(codes)
                for method in ('cost', 'budget'):
                    args = (freq, codes) if method == 'cost' else (freq,)
                    assert getattr(new['codes'], method)(*args) == getattr(old['codes'], method)(*args)
                payload = new['codec'].encode(text, codes)
                assert payload == old['codec'].encode(text, codes)
                assert new['codec'].decode(payload, tree) == text
                packed = new['codec'].compress(text)
                assert packed == old['codec'].compress(text)
                assert new['codec'].decompress(packed) == text
                assert freq == freq_before and codes == codes_before
        assert printed.getvalue() == ''

        header_cases = [chr(code) for code in range(128)]
        header_cases += [(chr(code), chr(code + 1)) for code in range(127)]
        for tree in header_cases:
            bits = new['header'].tree2bits(tree)
            assert bits == old['header'].tree2bits(tree)
            assert new['header'].bit2tree(bits) == (tree, len(bits))
            assert new['header'].bit2tree('11' + bits + '101', 2) == (tree, len(bits) + 2)

        # Exhaustively compare short prefix tables, including empty and duplicate words.
        words = ['', '0', '1', '00', '01', '10', '11']
        prefix_cases = 0
        for count in range(1, 4):
            for values in itertools.product(words, repeat=count):
                codes = dict(zip('ABC', values))
                assert new['codes'].prefixfree(codes) == old['codes'].prefixfree(codes)
                prefix_cases += 1

    levels = {'frequencies': 0, 'trees': 1, 'builder': 2, 'codes': 3, 'header': 4, 'codec': 5}
    functions = []
    for path in (ROOT / 'huffman').glob('*.py'):
        source = path.read_text()
        parsed = ast.parse(source, feature_version=(3, 10))
        for node in ast.walk(parsed):
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    assert levels[node.module] < levels[path.stem], (path.name, node.module)
                else:
                    assert node.module in {'bisect', 'heapq', 'sys', 'typing'}
            if isinstance(node, ast.Import):
                assert all(alias.name in {'bisect', 'heapq', 'sys', 'typing'} for alias in node.names)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in {'print', 'input'}
            if isinstance(node, ast.FunctionDef):
                segment = ast.get_source_segment(source, node)
                assert '# require:' in segment and '# ensure:' in segment, node.name
                functions.append(node.name)
    assert len(functions) == 17
    result = {'baseline': BASELINE, 'current_base_commit': subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'frequency_maps': maps, 'reverse_insertion_also_checked': True,
        'text_cases': len(samples), 'header_cases': len(header_cases),
        'prefix_tables': prefix_cases, 'package_functions': len(functions),
        'python_3_10_syntax': 'passed', 'layering_and_imports': 'passed',
        'argument_preservation_and_no_printing': 'passed', 'result': 'passed',
        'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (ROOT / 'huffman').glob('*.py')}}
    (ROOT / 'report_work/equivalence_evidence.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'source_sha256'}, indent=2))


if __name__ == '__main__':
    main()
