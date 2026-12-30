# Programming Assignment 2: The SAT Problem and the DPLL Algorithm
### Combinatorial Algorithms
### Guangdong Technion Israel Institute of Technology

## 🧩 Problem

In this assignment you will complete the file `sat.py` that we started in class and implement the **DPLL algorithm** (Davis, Putnam, Logemann, Loveland): the search for a model of a formula in conjunctive normal form (CNF) by **unit propagation** and **splitting**. You will build it from **small, independent functions** that you can test one by one, you will explain how it works by **tracing its execution** on concrete inputs, and you will write a **test suite** that checks the whole pipeline from the text of a formula to the answer.

The pipeline is the following. A formula arrives as a string in Polish notation. `parse` builds its parse tree, `nnf` pushes the negations down to the symbols, `cnf` distributes the disjunctions over the conjunctions, and `dpll` decides whether the resulting set of clauses is satisfiable:

```python
dpll(cnf(nnf(parse(phi))))
```

> **Groups.** This assignment must be completed in groups. All members of the group must be able to present and defend the project and the design and implementation choices they made.

> **Specifications, traces and tests.** Every function carries its specification as `# require:` and `# ensure:` comments, the report explains the code by **execution traces**, and the quality of your own tests is graded (see the sections on tests and on the submission).

## 🏗️ Design: functions and layers

The functions of `sat.py` that you write are organized in **layers**, listed below from top to bottom. A function may call only functions in the rows **below** it, never those above it.

| Layer | Function | Responsibility |
|---|---|---|
| search | `dpll` | decide satisfiability: propagate, stop on success or conflict, otherwise split |
| propagation | `propagate`, `choose` | apply unit propagation until no unit clause is left; pick the symbol to split on |
| selection | `unit` | find the literal of a unit clause |
| simplification | `simplify` | set one literal to true in a set of clauses |
| translation (given, repaired by you) | `parse`, `nnf`, `cnf` | from the string of a formula to a set of clauses |

The following rules are part of the assignment, and they are graded.

- **One responsibility per function.** If you need the word "and" to describe what a function does, split it. Small helper functions with descriptive names are encouraged; a function should fit on one screen (about 20 lines).
- **Pure functions.** No function prints, reads input, uses global variables, or modifies its arguments. In particular, a CNF is a list of lists, and the branches of `dpll` share the same CNF: if `simplify` modified a clause in place, the second branch would start from a corrupted formula.
- **No duplicated logic.** For example, setting a literal to true is done once, in `simplify`, and every function that needs it calls `simplify`.
- **Each function can be tested alone**, without the functions above it.
- **Specification first.** Write the `# require:` and `# ensure:` comments of a function before its body, and write the body so that the specification is true.

## 📐 Algorithms

**Representation.** The following conventions are part of the assignment.

- A **formula** is written in Polish notation with the connectives `N` (not), `K` (and) and `A` (or), and the proposition symbols `0`, `1`, …, `9`. For example, `KA01KAN01A0N1` is `(0 ∨ 1) ∧ ((¬0 ∨ 1) ∧ (0 ∨ ¬1))`.
- A **literal** is a non-zero integer. The symbol written `d` in a string is the integer `d + 1`, and its negation is `-(d + 1)`. So the symbols `0, …, 9` are the integers `1, …, 10`, and the literals are `±1, …, ±10`. The shift by one is necessary: `0` has no negation, so the symbol `0` could never occur negated.
- A **clause** is a list of literals, and a **CNF** is a list of clauses. A CNF with no clauses (`[]`) is true: it has every assignment as a model. A CNF that contains the **empty clause** (`[]` as an element, as in `[[]]`) is false: no assignment satisfies a clause without literals.
- A clause may contain a literal twice, or a literal and its negation (for example `[1, -1, 2]`); `cnf` can produce them, and your functions must handle them.

### Repairs to the given file: `parse`, `cnf`

The file `sat.py` that we wrote in class contains two slips that make the pipeline wrong. You must find them with the examples below and repair them. They are small changes: the specifications of these functions do not change.

```python
def parse(phi: str) -> Form:
    # require: phi is a formula in Polish notation, with symbols in '0'..'9'
    # ensure: the result is the parse tree of phi; the symbol d is the integer d + 1

def cnf(phi: NNF) -> CNF:
    # require: phi is in negation normal form
    # ensure: the result is equivalent to phi; the clauses of a conjunction are the clauses of the
    #         conjuncts, and the clauses of a disjunction are all the concatenations s + t
    #         of a clause s of the first disjunct and a clause t of the second, in this order
```

**Examples:**
- `parse('N0')` gives `('N', 1)`, and `nnf(parse('N0'))` gives `-1`.
- `parse('KA01KAN01A0N1')` gives `('K', ('A', 1, 2), ('K', ('A', ('N', 1), 2), ('A', 1, ('N', 2))))`.
- `nnf(parse('NK1A2N1'))` gives `('A', -2, ('K', -3, 2))`.
- `cnf(nnf(parse('AK01K23')))` gives `[[1, 3], [1, 4], [2, 3], [2, 4]]`.
- `cnf(nnf(parse('KA01KAN01A0N1')))` gives `[[1, 2], [-1, 2], [1, -2]]`.

Even though it is not used in this assignment, the function `dnf` has the same slip as `cnf`, same with `eval`. Repairing them is recommended but not required.

> **Beware.** The translation by distribution can be exponentially large: the CNF of a disjunction of `k` conjunctions of two symbols has `2^k` clauses. Keep this in mind when you design your tests.

### Setting a literal: `simplify`

```python
def simplify(phi: CNF, l: Lit) -> CNF:
    # require: true
    # ensure: no clause of the result contains l, and -l is removed from the other clauses;
    #         the clauses keep their order, and the literals of a clause keep their order
```

The result is a **new** CNF: `phi` and its clauses are not modified. Setting `l` to true satisfies every clause that contains `l`, so these clauses disappear; a clause that contains `-l` loses that literal, because `-l` is now false. A clause that loses its last literal becomes the empty clause, which is a **conflict**.

**Examples,** with `phi = [[1, 2], [-1, 3], [-1, -2, 4], [2, -3]]`:
- `simplify(phi, 1)` gives `[[3], [-2, 4], [2, -3]]`.
- `simplify(phi, -1)` gives `[[2], [2, -3]]`.
- `simplify(phi, 5)` gives a CNF equal to `phi`, because the symbol 5 does not occur.
- `simplify([[1]], 1)` gives `[]`, and `simplify([[1]], -1)` gives `[[]]`.

### Unit clauses: `unit`, `propagate`

```python
def unit(phi: CNF) -> Lit | None:
    # require: true
    # ensure: the result is None exactly when no clause of phi has exactly one literal;
    #         otherwise it is the literal of a unit clause whose symbol is the smallest,
    #         the positive literal first when both l and -l are units

def propagate(phi: CNF) -> CNF:
    # require: true
    # ensure: the result is satisfiable exactly when phi is;
    #         the result contains the empty clause, or it has no unit clause
```

A **unit clause** `[l]` forces `l` to be true: a model must satisfy the clause, and a clause with one literal is satisfied only by that literal. **Unit propagation** repeats the following step: while the CNF has no empty clause and has a unit clause, set the literal of that clause with `simplify`. Setting a unit literal can create new unit clauses, so the loop goes on until none is left, or until a conflict appears.

**Examples:**
- `unit([[2, -1], [3]])` gives `3`, and `unit([[-3], [2, 3], [1]])` gives `1`.
- `unit([[-2], [2]])` gives `2`, and `unit([[1, 2]])` and `unit([])` give `None`.
- `propagate([[1], [-1, 2], [-2, 3], [-3, 4]])` gives `[]`: the four units `1, 2, 3, 4` are set one after the other, and every clause disappears.
- `propagate([[1], [-1, 2], [-2, 3], [-3, 4], [-4]])` gives `[[]]`: the same chain ends in a conflict.
- `propagate([[1], [2, 3]])` gives `[[2, 3]]`, and `propagate([[1, 2], [-1, 2]])` gives its argument unchanged.

### Splitting: `choose`, `dpll`

```python
def choose(phi: CNF) -> Lit:
    # require: phi has a clause, and no clause of phi is empty
    # ensure: the result is the positive literal of the smallest symbol that occurs in phi

def dpll(phi: CNF) -> bool:
    # require: true
    # ensure: dpll(phi) is True exactly when phi is satisfiable
```

This is the algorithm of the lectures, without the pure literal rule. To decide `phi`:

1. Apply unit propagation to `phi`.
2. If the result contains the empty clause, return `False` (a **conflict**).
3. If the result has no clauses, return `True` (**success**: every clause has been satisfied).
4. Otherwise take `x = choose(...)` and **split**: return `True` if the CNF obtained by setting `x` to true is satisfiable, or else if the CNF obtained by setting `x` to false is.

The splitting is correct because of the **splitting lemma**: a model of a CNF `F` makes `x` true or false, and then it satisfies `F` with `x` set to true, or `F` with `x` set to false; conversely, a model of one of them, together with the value of `x`, satisfies `F`. The second branch is tried **only if the first returns `False`**.

**Determinism.** Two choices are fixed by the specifications, so that every correct solution makes the **same sequence of calls**: among several unit clauses `unit` takes the one with the smallest symbol (the positive literal first), and `choose` takes the smallest symbol that occurs, which `dpll` sets **true first**. Other choices give other searches that decide the same question, but you must follow these.

**Examples:**
- `dpll([])` gives `True`, `dpll([[]])` gives `False`, `dpll([[1], [-1]])` gives `False`, and `dpll([[1, -1]])` gives `True`.
- The table gives the answer and the **number of calls** of `dpll` (the first call and every recursive call) for the formulas below, through the whole pipeline `dpll(cnf(nnf(parse(phi))))`. You count the calls on a temporary copy of your code, never in the submitted code.

| `phi` | clauses | symbols | answer | calls |
|---|---|---|---|---|
| `KA01KAN01A0N1` | 3 | 2 | satisfiable | 2 |
| `KA01KA0N1KAN01AN0N1` | 4 | 2 | unsatisfiable | 3 |
| `KAN0AN1N2KAN0AN12KAN0A1N2KAN0A12KA0AN1N2KA0AN12KA0A1N2A0A12` | 8 | 3 | unsatisfiable | 7 |
| `KKA01AN0N1KKA12AN1N2KKA23AN2N3KKA34AN3N4KA40AN4N0` | 10 | 5 | unsatisfiable | 3 |
| `K0KAN01KAN12KAN23KAN34KAN45KAN56KAN67KAN78KAN89N9` | 11 | 10 | unsatisfiable | 1 |

The first formula is `(0 ∨ 1) ∧ (¬0 ∨ 1) ∧ (0 ∨ ¬1)`. The last one says that `0` holds, that every symbol implies the next, and that `9` does not hold. The fourth says that the five vertices of a cycle can be coloured with two colours so that neighbours differ, which is impossible.

## ⚠️ Constraints

| Item | Constraint |
|---|---|
| Python | Version 3.12 or later (the file uses `type` declarations and `match`); standard library only |
| Files | You complete `sat.py`: you keep the given definitions and the names and signatures of the given functions, and you replace the two stubs `simplify` and `dpll`. Your helper functions go in the same file |
| Imports | Inside `sat.py`, only `typing`. `testing.py` may import `sat` and any standard module |
| Not allowed | SAT-solving libraries (`pysat`, `z3`, …); and, inside `dpll` and its helpers, trying all the assignments (a truth table), for example with `itertools.product` |
| Inputs | Assume all inputs are valid and in the right format; no need to perform checks |
| Strategy | Exactly the rules of `unit`, `choose` and `dpll`: smallest symbol, positive literal first, true branch first |
| Representation | A literal is a non-zero `int`, a clause is a `list` of literals, a CNF is a `list` of clauses; no classes |
| Output | `print` nowhere in the submitted code |
| Purity | No function modifies its arguments, reads input, or uses global variables |
| Execution traces | Produced from **your** code, with your own names (see the report requirements) |

## 🧪 Tests: `testing.py`

You must submit a file `testing.py`, which is run with `pytest`. It is **part of the assignment and it is graded**: a submission without it is incomplete.

```
pytest testing.py
```

**The form of a test.** The file starts with `from sat import parse, nnf, cnf, dpll`, and every test has the form

```python
def test00000():
    assert dpll(cnf(nnf(parse('KA01KAN01A0N1'))))

def test00001():
    assert not dpll(cnf(nnf(parse('KA01KA0N1KAN01AN0N1'))))
```

- The tests are numbered consecutively, from `test00000`, with five digits.
- Each test has **one** assertion on the string of a formula `phi` in Polish notation with the connectives `N`, `K`, `A` and symbols in `0..9`. A test for a **satisfiable** formula asserts `dpll(...)`, and a test for an **unsatisfiable** formula asserts `not dpll(...)`. Without the second kind, a `dpll` that always returns `True` (which is what the stub does) would pass every test.
- A one-line comment after the `def` says **what the test checks** and **why the expected answer is right**.
- Write the strings as literals. Helper functions are allowed in the file, but a test must not compute its expected answer with `dpll` itself, which would be circular.

**How to know the expected answer.** Not by running your own `dpll`. Argue by hand, with a truth table, or write a small brute-force evaluator of your own **in a scratch file** (try all the `2^k` assignments of the `k` symbols of `phi`) and use it to check your expected answers. A test whose expected answer is wrong **fails on a correct implementation**, and it costs you points.

**What the suite must contain.** At least **30 tests**, at least **10 expecting `True`** and at least **10 expecting `False`**, covering the following. Each row is a kind of fault that a real implementation can have; a good test is one that would **fail** on an implementation with that fault.

| Kind of test | What it must catch |
|---|---|
| single symbols and negated symbols, including `0` and `9` | the encoding of literals; the symbol `0` negated |
| contradictions and tautologies; double negation | the answers on the smallest formulas |
| negation over `K` and over `A`, also nested | De Morgan in `nnf` |
| a chain of units that is satisfiable and one that ends in a conflict | unit propagation; conflict detection after a propagation |
| a satisfiable CNF **in which the first branch of the split fails** | backtracking: trying the second branch |
| an unsatisfiable CNF **with no unit clause**, in which both branches fail | `or` instead of `and`; stopping after the first branch |
| formulas that are not in CNF and need the distribution (`A` of `K`s, nested) | `cnf` on disjunctions |
| a formula with a repeated literal or a clause with a literal and its negation | clauses that are not ordinary |
| formulas that use all ten symbols | the range of the encoding |
| at least one family of formulas of your own | your search on structured formulas |

Two further requirements. Keep every test small enough that `cnf` does not explode: the whole file must run in **less than 1 minute**, and a test that does not finish within that time counts as failing. And the **tests must be your own**: you cannot reuse the strings of this document.

**How the tests are graded.**.

- Against the **instructors' correct implementation**: every test must pass.
- Against **your own** `sat.py`: every test must pass.

## 🧱 File Structure

There may be other files, but at least you should have:

```
.
├── sat.py          ← the given file, repaired and completed
├── testing.py      ← your test suite, run with: pytest testing.py
└── report.pdf      ← written report (see below)
```

## 📦 Submission

Submit a single `.zip` file containing **all three** of the items above.

### 1. Source Code

Your Python implementation must run on a standard Unix system with the standard library only. Beyond correctness, the following are required:

- The code must follow the layered design above and the modularization rules (one responsibility per function, pure functions, no duplicated logic).
- Every function must have a header comment describing its purpose, arguments and return value, followed by its `# require:` and `# ensure:` comments.
- Use clear, descriptive names for functions and variables.
- Include all files necessary to run the code and the tests.

**You will lose points if any of the above is not satisfied.**

### 2. Tests

The file `testing.py`, as described above.

### 3. Report (PDF)

Submit a PDF report covering the following items. **We will not grade a submission without a report.**

- **Team members.** A list of names and student IDs, with a description of each member's contribution to the project.
- **Design.** The call diagram of your solution (which function calls which), and one or two sentences on the responsibility of each function and why it sits where it does. Mention any helper you added and the reason.
- **Repairs.** The two slips that you found in the given file: for each, the input on which the pipeline gave a wrong result, what it gave, what it should have given, and why the repair fixes it.
- **Specifications.** The `require` and `ensure` clauses of every function (a table is fine), and for **each clause** a justification of why you added it. For every `require` clause, say what would go wrong without it (an input for which the function fails or returns a wrong result). For every `ensure` clause, say why it is needed: which other function relies on it, or which property of DPLL it expresses. Do not just restate the clause: explain it.
- **Explanation.** A description of how and why each algorithm works. Explain in particular: why setting a literal is `simplify` and what the empty clause and the empty CNF mean; why unit propagation preserves satisfiability; the **splitting lemma**, in your own words; why `dpll` terminates (what gets smaller at every recursive call); why the second branch of the split can be skipped when the first returns `True`; and why the number of calls is at most `2^(n+1) − 1` for `n` symbols, with an example in which unit propagation makes it much smaller.
- **Test report.** A table with one row per test: its number, the formula, the expected answer, the kind of test (from the table above), and the **justification** of the expected answer (your truth table, or your argument). Then explain, for **three** of your tests, a faulty implementation that this test would catch and one that it would not.
- **Execution traces.** This is the core of the report; see below.
- **Reflection.** A brief explanation of: why `dpll` is exponential in the worst case although it is much faster than a truth table on structured formulas (use your own example).

Do not include the full source code listing in the report. You may include short excerpts where they help explain a specific implementation detail. Clear presentation matters: **you will lose points if any of the above is not covered.**

#### Execution traces: what is required

An **execution trace** shows, step by step, **how your implementation of a function works** on a concrete input: the values of the variables of your code at each iteration of a loop or at each recursive call, together with a sentence explaining **what the step does, why, and which line or idea of your code is responsible**. A list of printed values without explanation is **not** a trace and will not be graded as one.

Every trace must satisfy the following.

- It is produced from **your code**, using **your variable and function names**. You can get the values from a debugger or from temporary prints, which you must remove from the submitted code.
- It states the **call** (function and arguments) and the **returned value**, and checks the returned value against the `ensure` clause.
- You **justify your choice of inputs**: say what each input is meant to show.

You must include traces for the following.

1. **`simplify`** on a CNF with at least four clauses, one of which contains `l`, one contains `-l` with other literals, one has `-l` as its only literal (so it becomes empty), and one contains neither: the result clause by clause.
2. **`unit` and `propagate`** on a CNF in which setting a unit creates the next unit, with at least four units in the chain: for each iteration of the loop, the unit literal found, and the CNF after `simplify`.
3. **`dpll`** on a **satisfiable** CNF in which the first branch of the split fails: a table with one row per call, with the CNF on entry, the CNF after `propagate`, the splitting literal, and the result, and the sequence of calls drawn as a tree.
4. **`dpll`** on an **unsatisfiable** CNF with no unit clause and at least three symbols: the call tree, with the reason why every leaf is a conflict.

**An example of the style of a trace** (for an input that you may *not* use in your report). We trace `dpll(phi)` for `phi = [[1, 2], [-1, 3], [-1, -3], [-2, 3]]`. This is a CNF over three symbols with no unit clause, in which the first branch of the split fails.

| call | depth | CNF on entry | after `propagate` | what happens | returns |
|---|---|---|---|---|---|
| 1 | 0 | `[[1, 2], [-1, 3], [-1, -3], [-2, 3]]` | the same | no unit clause; `choose` gives `1`; first branch: `simplify(…, 1)` | `True` |
| 2 | 1 | `[[3], [-3], [-2, 3]]` | `[[]]` | `unit` gives `3`; `simplify(…, 3)` turns `[-3]` into `[]` | `False` |
| 3 | 1 | `[[2], [-2, 3]]` | `[]` | second branch: `simplify(phi, -1)`; `unit` gives `2`, then `3` | `True` |

*Call 1 has only clauses of two literals, so `propagate` leaves the CNF as it is; `choose` takes the smallest symbol, `1`, and the first branch sets `1` to true, which removes `[1, 2]` and shortens the other clauses that contained `-1`, giving `[[3], [-3], [-2, 3]]`. In call 2 the two units `3` and `-3` have the same symbol, so the positive one is taken; setting `3` empties `[-3]`, and the loop of `propagate` stops at the first empty clause, so the call returns `False` without a split. Because the first branch returned `False`, call 1 tries the second one: setting `-1` removes `[-1, 3]` and `[-1, -3]` and shortens `[1, 2]` to `[2]`, and the chain of units `2`, then `3` empties the CNF, so call 3 returns `True` and so does call 1, with 3 calls in total. This is the specification at work: `dpll(phi)` is `True` exactly when `phi` is satisfiable, and `phi` is satisfied by `1 = False`, `2 = True`, `3 = True`, which can be checked clause by clause.*

## 📄 License

This project is part of the 2026 edition of the Combinatorial Algorithms course at the Guangdong Technion Israel Institute of Technology.

copyright (C) 2026 Valentin Cassano
