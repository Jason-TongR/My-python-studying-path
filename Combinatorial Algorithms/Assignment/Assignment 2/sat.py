from typing import Literal

# Propositional formulas
# 'N' represents negation, 'K' conjunction, and 'A' disjunction.

type Prop = int  # A propositional variable (a positive integer)

type Not  = tuple[Literal['N'], Form]
type And  = tuple[Literal['K'], Form, Form]
type Or   = tuple[Literal['A'], Form, Form]

type Form = Prop | Not | tuple[Literal['A', 'K'], Form, Form]

# Normal forms
# A positive literal p represents a proposition,
# while a negative literal -p represents its negation.

type Lit = int

type NNF = Lit | tuple[Literal['A', 'K'], NNF, NNF]
type DNF = list[list[Lit]]  # A disjunction of conjunctions
type CNF = list[list[Lit]]  # A conjunction of disjunctions

def parse(phi: str) -> Form:
    """Build and return the parse tree of a formula in Polish notation.

    Args:
        phi: A string representing a formula in Polish notation.

    Returns:
        The parse tree of phi, where each symbol d is represented
        by the integer d + 1.
    """
    
    # require: phi is a valid formula in Polish notation with
    #          connectives 'N', 'K', 'A' and symbols '0'..'9'
    # ensure: the result is the parse tree of phi, preserving the
    #         order of operands and representing each symbol d by d + 1

    # Scan from right to left so that operands are available
    # on the stack before their connective is processed.
    stack: list[Form] = []

    for symbol in reversed(phi):
        if symbol == "N":
            stack.append(("N", stack.pop()))
        
        # The first operand popped is the left operand.
        elif symbol in {"K", "A"}:
            stack.append((symbol, stack.pop(), stack.pop()))
        else:
            # Shift each digit by one so that zero is never
            # used as a literal and negation can use the sign.
            stack.append(int(symbol) + 1)

    return stack[0]


def eval(phi: Form, v: set) -> int:
    """Evaluate a parse tree under a truth assignment.

    Args:
        phi: A formula represented by its parse tree.
        v: The set of original proposition digits assigned true.

    Returns:
        The integer 1 if the formula is true under v, otherwise 0.
    """
    # require: phi is a valid parse tree and v contains the
    #           original digit indices assigned true
    # ensure: the result is the truth value of phi under v, as 0 or 1

    # Decode the internal symbol before checking the assignment.
    if isinstance(phi, int):
        return int(phi - 1 in v)
    
    # Negation exchanges the truth values 0 and 1.
    if phi[0] == "N":
        return 1 - eval(phi[1], v)

    connective, left, right = phi
    
    # For truth values in {0, 1}, min represents conjunction
    # and max represents disjunction.
    if connective == "K":
        return min(eval(left, v), eval(right, v))
    return max(eval(left, v), eval(right, v))


def nnf(phi: Form, bit: bool = True) -> NNF:
    """Convert a formula or its negation into negation normal form.

    Args:
        phi: The parse tree of a formula.
        bit: True to convert phi, False to convert its negation.

    Returns:
        An equivalent formula in negation normal form, with
        negations represented by negative integers.
    """

    # require: phi is the parse tree of a valid formula
    # ensure: the result is in negation normal form and is logically
    #         equivalent to phi if bit is True, or to its negation
    #         if bit is False

    # Encode the negation of a proposition by a negative integer.
    if isinstance(phi, int):
        return phi if bit else -phi

    # Each negation reverses the current polarity.
    if phi[0] == "N":
        return nnf(phi[1], not bit)

    connective, left, right = phi

    # Apply De Morgan's laws when the formula is negated.
    if not bit:
        connective = "A" if connective == "K" else "K"

    # Pass the current polarity to both operands.
    return (connective, nnf(left, bit), nnf(right, bit))


def cnf(phi: NNF) -> CNF:
    """Convert a formula into conjunctive normal form.

    Args:
        phi: A formula in negation normal form.

    Returns:
        A list of clauses representing a CNF logically equivalent
        to phi.
    """

    # require: phi is in negation normal form
    # ensure: the result is logically equivalent to phi
    #         a conjunction concatenates the two lists of clauses
    #         a disjunction produces all concatenations s + t,
    #         where s ranges over the clauses of the left operand
    #         and t ranges over those of the right operand,
    #         with s in the outer loop and t in the inner loop

    return _normal_form(phi, "K")


def dnf(phi: NNF) -> DNF:
    """Convert a formula in negation normal form to disjunctive normal form.

    Args:
        phi: A formula in negation normal form.

    Returns:
        A list of terms whose disjunction is equivalent to phi.
    """

    # require: phi is in negation normal form
    # ensure: a disjunction concatenates the term lists, and a conjunction
    #         pairs every left term with every right term in that order
    #         the resulting DNF is logically equivalent to phi

    return _normal_form(phi, "A")


def _normal_form(phi: NNF, outer: Literal["K", "A"]) -> list[list[Lit]]:
    """Distribute the inner connective over the outer connective.

    Args:
        phi: A formula in negation normal form.
        outer: The connective between clauses ("K") or terms ("A").

    Returns:
        The ordered clauses or terms of an equivalent formula.
    """

    # require: phi is in negation normal form and outer is "K" or "A"
    # ensure: the result is the equivalent CNF for "K" or DNF for "A"
    #         each product visits left rows first, then right rows

    # A literal forms a single clause or term.
    if isinstance(phi, int):
        return [[phi]]

    connective, left, right = phi

    # Recursively convert both operands.
    left_rows = _normal_form(left, outer)
    right_rows = _normal_form(right, outer)

    # The outer connective joins the two lists.
    if connective == outer:
        return left_rows + right_rows

    # Distribute by combining every left row with every right row.
    result = []

    for s in left_rows:
        for t in right_rows:
            result.append(s + t)

    return result


def sat2(phi: DNF) -> bool:
    """Decide whether a DNF contains a satisfiable term.

    Args:
        phi: A list of terms, each a conjunction of literals.

    Returns:
        True if at least one term contains no complementary pair.
    """

    # require: phi is a DNF represented as a list of lists of literals
    # ensure: the result is True exactly when phi is satisfiable,
    #         including False for [] and True for a DNF containing []

    for term in phi:
        satisfiable = True

        # A term containing complementary literals is unsatisfiable.
        for literal in term:
            if -literal in term:
                satisfiable = False
                break

        # A single satisfiable term makes the entire DNF satisfiable.
        if satisfiable:
            return True

    # All terms are unsatisfiable, or the DNF is empty.
    return False


def simplify(phi: CNF, l: Lit) -> CNF:
    """Simplify a CNF by setting a literal to true.

    Args:
        phi: A formula in conjunctive normal form.
        l: The literal to be set to true.

    Returns:
        A new CNF obtained by removing satisfied clauses and
        all occurrences of the opposite literal.
    """

    # require: true
    # ensure: all clauses containing l are removed
    #         all occurrences of -l are removed from the remaining clauses
    #         the order of clauses and literals is preserved
    #         phi and its clauses are not modified

    result: CNF = []

    for clause in phi:
        # A clause containing l is already satisfied.
        if l in clause:
            continue

        # Remove every occurrence of the false literal -l.
        new_clause = []

        for literal in clause:
            if literal != -l:
                new_clause.append(literal)

        # Keep empty clauses, since they indicate a contradiction.
        result.append(new_clause)

    return result


def unit(phi: CNF) -> Lit | None:
    """Find the unit literal with the smallest proposition symbol.

    Args:
        phi: A formula in conjunctive normal form.

    Returns:
        The unit literal with the smallest absolute value,
        preferring the positive literal in case of a tie,
        or None if no unit clause exists.
    """

    # require: true
    # ensure: the result is None exactly when phi has no unit clause
    #         otherwise the result is the literal of a unit clause
    #         with the smallest absolute value, preferring the
    #         positive literal when both signs occur as units

    candidate = None

    for clause in phi:
        # Only unit clauses determine a forced literal.
        if len(clause) != 1:
            continue

        literal = clause[0]

        # Initialize the candidate with the first unit literal.
        if candidate is None:
            candidate = literal

        # Prefer the smallest proposition symbol.
        elif abs(literal) < abs(candidate):
            candidate = literal

        # Break ties in favor of the positive literal.
        elif abs(literal) == abs(candidate) and literal > 0:
            candidate = literal

    return candidate


def propagate(phi: CNF) -> CNF:
    """Apply unit propagation repeatedly to a CNF.

    Args:
        phi: A formula in conjunctive normal form.

    Returns:
        An equisatisfiable CNF that either contains an empty
        clause or has no remaining unit clauses.
    """

    # require: true
    # ensure: the result is satisfiable exactly when phi is satisfiable
    #         the result contains an empty clause or has no unit clauses
    #         phi and its clauses are not modified

    result = phi

    # An empty clause indicates a contradiction.
    while [] not in result:
        literal = unit(result)

        # Stop when no unit clauses remain.
        if literal is None:
            break

        # A unit literal must be true in every satisfying assignment.
        result = simplify(result, literal)

    return result


def choose(phi: CNF) -> Lit:
    """Select the smallest proposition symbol for splitting.

    Args:
        phi: A nonempty CNF containing no empty clauses.

    Returns:
        The positive literal corresponding to the smallest
        proposition symbol occurring in phi.
    """

    # require: phi contains at least one clause and no clause is empty
    # ensure: the result is the positive literal whose absolute value
    #         is the smallest among all literals occurring in phi

    # Ignore the signs of literals when comparing proposition symbols.
    candidate = abs(phi[0][0])

    for clause in phi:
        for literal in clause:
            if abs(literal) < candidate:
                candidate = abs(literal)

    return candidate


def dpll(phi: CNF) -> bool:
    """Decide the satisfiability of a CNF using the DPLL algorithm.

    Args:
        phi: A formula in conjunctive normal form.

    Returns:
        True if phi is satisfiable, and False otherwise.
    """

    # require: true
    # ensure: the result is True exactly when phi is satisfiable
    #         phi and its clauses are not modified

    # Apply unit propagation before branching.
    result = propagate(phi)

    # An empty clause indicates a contradiction.
    if [] in result:
        return False

    # An empty CNF means that all clauses have been satisfied.
    if not result:
        return True

    # Select a proposition symbol for branching.
    x = choose(result)

    # First, try assigning x to true.
    if dpll(simplify(result, x)):
        return True

    # If the first branch fails, try assigning x to false.
    return dpll(simplify(result, -x))