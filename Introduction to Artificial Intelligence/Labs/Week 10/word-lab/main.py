"""The experiments of the lab. README.md says when to run each one; this file is given."""
import pickle
import random
import re
import sys
import time
import warnings
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

import data

UNITS, EPOCHS, SIZE = 24, 5, 400      # the network of part 2: change them if you have time
SAVED = Path(__file__).parent / "network.pkl"


# ------------------------------------------------------------------ part 1

def show(words: list[str]) -> str:
    return re.sub(r" ([.,;:!?])", r"\1", " ".join(words))


def after(*context: str) -> None:
    """after the united"""
    from kgrams import probability, train
    words = tuple(w.lower() for w in " ".join(context or ("the", "united")).split())
    counts = train(data.wikipedia(), len(words) + 1)
    seen = sum(counts[words].values()) if words in counts else 0
    print(f"'{' '.join(words)}' was seen {seen:,} times, with {len(counts[words]) if seen else 0:,} different next words")
    for word, n in counts[words].most_common(8) if seen else []:
        print(f"  {word:<14} {n:>6,} times   {probability(counts, words, word):>6.1%}")


def longest_copy(words: list[str], book: str) -> int:
    """The length of the longest piece of a generated sentence that is copied word by word."""
    best = 0
    for i in range(len(words)):
        while i + best < len(words) and f" {' '.join(words[i:i + best + 1])} " in book:
            best += 1
    return best


def write(k: str = "", *start: str) -> None:
    """write; write 3; write 3 the city"""
    from kgrams import next_word, train
    text = data.wikipedia()
    book, given = " " + " ".join(text) + " ", [w.lower() for w in start]
    for size in [int(k)] if k else [1, 2, 3, 4, 5]:
        counts = train(text, size)
        # begin as a sentence of the text does; with the given words, if there are any
        n = max(size - 1, len(given))
        begins = [text[i + 1:i + 1 + n] for i, w in enumerate(text[:-n - 1]) if w == "." and text[i + 1:i + 1 + len(given)] == given]
        print(f"k = {size}")
        for _ in range(3 if k else 2):
            out = list(random.choice(begins or [given]))
            while out[-1:] != ["."] and len(out) < 40:
                context = tuple(out[len(out) - size + 1:])
                if context not in counts:
                    print("   (stopped: this context was never seen)")
                    break
                out.append(next_word(counts, context))
            print(f"   {show(out)}\n      [{len(out)} words; the longest piece copied from the text has {longest_copy(out, book)}]")
        print()


def unseen() -> None:
    from kgrams import probability, train
    text, new = data.wikipedia(), data.new_sentences()
    print("k-grams of 1,000 new sentences, for a model that has read 39,000 others\n")
    print(f"{'k':>3}{'never seen':>13}{'sentences with probability 0':>32}")
    for k in range(1, 6):
        counts = train(text, k)
        zeros = [[probability(counts, tuple(s[i:i + k - 1]), s[i + k - 1]) == 0 for i in range(len(s) - k + 1)] for s in new]
        print(f"{k:>3}{sum(map(sum, zeros)) / sum(map(len, zeros)):>13.1%}{sum(map(any, zeros)) / len(new):>32.0%}")


# ------------------------------------------------------------------ part 2

def table(pairs: list[tuple[int, int]], size: int) -> Any:
    """The one-hot vectors of the first words, one per row. Most numbers are 0, so only the 1s are stored."""
    from scipy.sparse import csr_matrix  # type: ignore[import-untyped]
    return csr_matrix(([1.0] * len(pairs), (range(len(pairs)), [a for a, _ in pairs])), shape=(len(pairs), size))


def network() -> None:
    from network import examples, make_network
    text = data.wikipedia()
    vocabulary = data.frequent(text, SIZE)
    pairs, new = examples(text, vocabulary), [p for s in data.new_sentences() for p in examples(s, vocabulary)]
    print(f"{len(pairs):,} examples to learn from; {SIZE} inputs, {UNITS} hidden units, {SIZE} outputs")
    print("training (from ten seconds to a minute) ...", end=" ", flush=True)
    start = time.time()
    model = make_network(UNITS, EPOCHS)
    warnings.filterwarnings("ignore")
    model.fit(table(pairs, SIZE), [b for _, b in pairs])
    print(f"done in {time.time() - start:.0f} seconds")
    SAVED.write_bytes(pickle.dumps((model, vocabulary)))
    # the comparison with counting, on the new sentences
    counts: dict[int, dict[int, int]] = {}
    for a, b in pairs:
        row = counts.setdefault(a, {})
        row[b] = row.get(b, 0) + 1
    learned = model.predict_proba(table([(a, 0) for a in range(SIZE)], SIZE))
    column = {int(c): i for i, c in enumerate(model.classes_)}
    p_net = [float(learned[a, column[b]]) if b in column else 0.0 for a, b in new]
    p_count = [counts.get(a, {}).get(b, 0) / max(1, sum(counts.get(a, {}).values())) for a, b in new]
    zeros = [q for p, q in zip(p_count, p_net) if p == 0]
    print(f"\n{len(new):,} pairs of neighbours in the new sentences:")
    print(f"  never seen before: {len(zeros)} ({len(zeros) / len(new):.1%})")
    if zeros:
        print(f"  counting gives each of them probability 0; the network, {min(zeros):.4%} or more, and typically {sorted(zeros)[len(zeros) // 2]:.2%}")
    print(f"  (with no knowledge at all, every word would have 1/{SIZE} = {1 / SIZE:.2%})\n")
    print("Now try:  python main.py like two      python main.py compare he")


def saved() -> tuple[Any, list[str]]:
    if not SAVED.exists():
        sys.exit("Train the network first:  python main.py network")
    model, vocabulary = pickle.loads(SAVED.read_bytes())
    return model, vocabulary


def known(word: str, vocabulary: list[str]) -> int:
    if word not in vocabulary:
        sys.exit(f"{word} is not one of the {len(vocabulary)} words of the network, which are:\n{' '.join(sorted(vocabulary))}")
    return vocabulary.index(word)


def like(*words: str) -> None:
    from network import word_vector
    from vectors import closest
    model, vocabulary = saved()
    space = {w: word_vector(model, i) for i, w in enumerate(vocabulary)}
    print(f"The closest words, in the {len(space[vocabulary[0]])} numbers of the hidden layer:")
    for word in words or ("two", "he", "north", "august", "could", "song"):
        known(word, vocabulary)
        print(f"  {word:<10} " + "  ".join(f"{w} {s:.2f}" for s, w in closest(space, space[word], [word], 7)))


def compare(word: str = "he") -> None:
    model, vocabulary = saved()
    from network import examples
    a = known(word, vocabulary)
    nexts = Counter(vocabulary[b] for first, b in examples(data.wikipedia(), vocabulary) if first == a)
    learned = model.predict_proba(table([(a, 0)], len(vocabulary)))[0]
    p_net = {vocabulary[int(c)]: float(p) for c, p in zip(model.classes_, learned)}
    best = sorted(p_net, key=lambda w: -p_net[w])
    print(f"After '{word}', among the {len(vocabulary)} words:\n{'':>18}{'counting':>10}{'network':>10}")
    for w in best[:8]:
        print(f"   {word + ' ' + w:<15}{nexts[w] / nexts.total():>10.1%}{p_net[w]:>10.1%}")
    never = [w for w in best if nexts[w] == 0][:5]
    print(f"Never seen in the text ({sum(nexts[w] == 0 for w in vocabulary)} words), but the most likely ones for the network:")
    print("   " + "   ".join(f"{word} {w} {p_net[w]:.2%}" for w in never))


# ------------------------------------------------------------------ part 3

def look_up(vectors: dict[str, Any], words: list[str]) -> None:
    missing = [w for w in words if w not in vectors]
    if missing:
        sys.exit(f"Not among the {len(vectors):,} words: {', '.join(missing)}")


def near(*words: str) -> None:
    from vectors import closest
    vectors = data.word_vectors()
    for word in map(str.lower, words or ("dumplings", "beijing", "apple")):
        look_up(vectors, [word])
        print(f"{word}:  " + "  ".join(f"{w} {s:.2f}" for s, w in closest(vectors, vectors[word], [word], 8)))


def words(*sum_of_words: str, skip_them: bool = True) -> None:
    """words chinese - china + italy"""
    from vectors import analogy, closest
    line = " ".join(sum_of_words or ("chinese - china + italy",))
    parts = line.lower().replace("+", " + ").replace("-", " - ").split()
    if len(parts) % 2 == 0 or any((p in "+-") != (i % 2 == 1) for i, p in enumerate(parts)):
        sys.exit("Write words with + and - between them, for example:  python main.py words chinese - china + italy")
    vectors = data.word_vectors()
    look_up(vectors, parts[::2])
    if len(parts) == 5 and parts[1::2] == ["-", "+"]:
        target = analogy(vectors, parts[0], parts[2], parts[4])
    else:
        target = vectors[parts[0]]
        for sign, word in zip(parts[1::2], parts[2::2]):
            target = target + vectors[word] if sign == "+" else target - vectors[word]
    print(" ".join(parts) + "  =")
    for s, w in closest(vectors, target, parts[::2] if skip_them else [], 8):
        print(f"   {w:<14} {s:.2f}")


def raw(*sum_of_words: str) -> None:
    words(*(sum_of_words or ("dumplings - china + korea",)), skip_them=False)


def quiz(group: str = "") -> None:
    from vectors import ANALOGIES, analogy, closest
    vectors = data.word_vectors()
    first = five = total = 0
    for name, rows in ANALOGIES.items():
        if group and group != name.split()[0]:
            continue
        print(f"\n{name}" + ("" if rows else ": add yours in vectors.py"))
        for a, b, c, expected in rows:
            missing = [w for w in (a, b, c, expected) if w not in vectors]
            if missing:
                print(f"         {a} - {b} + {c}: not among the words: {', '.join(missing)}")
                continue
            found = [w for _, w in closest(vectors, analogy(vectors, a, b, c), [a, b, c], 5)]
            mark = "  yes " if found[0] == expected else f"  no. {found.index(expected) + 1}" if expected in found else "   -  "
            first, five, total = first + (found[0] == expected), five + (expected in found), total + 1
            print(f"{mark}  {a} - {b} + {c} = {', '.join(found)}" + ("" if found[0] == expected else f"      (expected: {expected})"))
    if total:
        print(f"\n{first} of {total} right at the first place, {five} among the first five")


GROUPS = {"#e8590c": "dumplings noodles tofu kimchi sushi pasta pizza", "#1c6fc4": "beijing shanghai guangzhou chengdu wuhan shantou",
          "#6d28d9": "chinese japanese korean italian french argentine", "#2b8a3e": "piano violin guitar cello flute",
          "#495057": "judo karate wushu taekwondo badminton", "#c2255c": "mother father brother sister aunt uncle"}


def map_of_words() -> None:
    """Draw some words in two dimensions (the two main directions of their vectors), in map.html."""
    from sklearn.decomposition import PCA  # type: ignore[import-untyped]
    vectors = data.word_vectors()
    chosen = [(w, color) for color, group in GROUPS.items() for w in group.split()]
    look_up(vectors, [w for w, _ in chosen])
    points = PCA(2).fit_transform([vectors[w] for w, _ in chosen])
    low, high = points.min(axis=0), points.max(axis=0)
    marks = ""
    used: list[tuple[float, float]] = []
    for (x, y), (word, color) in sorted(zip(((points - low) / (high - low)).tolist(), chosen), key=lambda p: -p[0][1]):
        px, py = 60 + 960 * x, 640 - 580 * y
        text = py + 7
        while any(abs(px - ux) < 11 * max(len(word), 8) and abs(text - uy) < 22 for ux, uy in used):
            text += 4      # move the word down until it covers no other
        used.append((px, text))
        marks += (f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{px + 18:.0f}" y2="{text - 7:.0f}" stroke="{color}"/>'
                  f'<circle cx="{px:.0f}" cy="{py:.0f}" r="6" fill="{color}"/>'
                  f'<text x="{px + 20:.0f}" y="{text:.0f}" font-size="20" fill="{color}">{word}</text>')
    file = Path(__file__).parent / "map.html"
    file.write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>Words</title><svg width="1160" height="760">{marks}</svg>', encoding="utf-8")
    print(f"Open {file.name} in your browser. Change GROUPS in main.py to draw other words.")


COMMANDS: dict[str, Callable[..., None]] = {"after": after, "write": write, "unseen": unseen, "network": network, "like": like,
                                            "compare": compare, "near": near, "words": words, "raw": raw, "quiz": quiz,
                                            "map": map_of_words}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit(f"python main.py COMMAND, where COMMAND is one of: {', '.join(COMMANDS)}. See README.md.")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        COMMANDS[sys.argv[1]](*sys.argv[2:])
    except NotImplementedError as e:
        print(f"\nnot written yet: {e}")
