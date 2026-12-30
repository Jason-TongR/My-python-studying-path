from sat import parse, nnf, cnf, dpll


def test00000():
    # Setting x9 false satisfies its negation.
    assert dpll(cnf(nnf(parse("N9"))))


def test00001():
    # The two units require x9 to be both true and false.
    assert not dpll(cnf(nnf(parse("K9N9"))))


def test00002():
    # Either x0 or its negation holds under every assignment.
    assert dpll(cnf(nnf(parse("A0N0"))))


def test00003():
    # No value of x0 satisfies both opposing units.
    assert not dpll(cnf(nnf(parse("K0N0"))))


def test00004():
    # Double negation leaves x3, so setting x3 true works.
    assert dpll(cnf(nnf(parse("NN3"))))


def test00005():
    # Double negation forces x3 true, contradicting the negative unit.
    assert not dpll(cnf(nnf(parse("KNN3N3"))))


def test00006():
    # Setting the smallest symbol x0 true satisfies the formula.
    assert dpll(cnf(nnf(parse("0"))))


def test00007():
    # Setting the largest symbol x9 true satisfies the formula.
    assert dpll(cnf(nnf(parse("9"))))


def test00008():
    # Setting x1 true and x2 false satisfies both the negated AND and the AND.
    assert dpll(cnf(nnf(parse("KNK12K1N2"))))


def test00009():
    # The negated OR forces x3 false, contradicting the positive unit.
    assert not dpll(cnf(nnf(parse("KNA343"))))


def test00010():
    # True x5 and x6 make the nested conjunction true, violating its negation.
    assert not dpll(cnf(nnf(parse("KNK5A67K56"))))


def test00011():
    # After distribution, the clause x1 OR x4 conflicts with both negative units.
    assert not dpll(cnf(nnf(parse("KAK12K34KN1N4"))))


def test00012():
    # In the nested OR, setting x3 and x4 true satisfies the last alternative.
    assert dpll(cnf(nnf(parse("AAK1N1K2N2K34"))))


def test00013():
    # Repeating x8 still forces it true, contradicting the negative unit.
    assert not dpll(cnf(nnf(parse("KA88N8"))))


def test00014():
    # The complementary pair covers the OR. Set x7 and x8 false for the units.
    assert dpll(cnf(nnf(parse("KAA7N78KN7N8"))))


def test00015():
    # Unit propagation forces x2, x5, x7, x8 and x9 true in order.
    assert dpll(cnf(nnf(parse("K2KAN25KAN57KAN78AN89"))))


def test00016():
    # The implication chain forces x9 true, contradicting the last unit.
    assert not dpll(cnf(nnf(parse("K2KAN25KAN57KAN78KAN89N9"))))


def test00017():
    # True x1 forces both signs of x4. False x1 with true x6 and x8 works.
    assert dpll(cnf(nnf(parse("KAN14KAN1N4KA16AN68"))))


def test00018():
    # Either branch on x2 forces conflicting values of x5.
    assert not dpll(cnf(nnf(parse("KA25KAN25KA2N5AN2N5"))))


def test00019():
    # A triangle cannot have different Boolean values at every adjacent pair.
    assert not dpll(cnf(nnf(parse("KA13KAN1N3KA36KAN3N6KA61AN6N1"))))


def test00020():
    # Setting all ten symbols true satisfies every positive unit.
    assert dpll(cnf(nnf(parse("K9K0K7K1K8K2K6K3K54"))))


def test00021():
    # Among the ten symbols, x5 occurs as two opposing units.
    assert not dpll(cnf(nnf(parse("K9K0K7K1K8K2K6K3K5K4N5"))))


def test00022():
    # Two alternations from true x4 give false x5 and true x6 as required.
    assert dpll(cnf(nnf(parse("K4KAN4N5KAN5N6KA45KA566"))))


def test00023():
    # Two alternations force x6 true, contradicting the negative unit.
    assert not dpll(cnf(nnf(parse("K4KAN4N5KAN5N6KA45KA56N6"))))


def test00024():
    # Three alternations from true x4 give false x7 as required.
    assert dpll(cnf(nnf(parse("K4KAN4N5KAN5N6KAN6N7KA45KA56KA67N7"))))


def test00025():
    # Three alternations force x7 false, contradicting the positive unit.
    assert not dpll(cnf(nnf(parse("K4KAN4N5KAN5N6KAN6N7KA45KA56KA677"))))


def test00026():
    # Four alternations force x8 true, contradicting the negative unit.
    assert not dpll(cnf(nnf(parse("K4KAN4N5KAN5N6KAN6N7KAN7N8KA45KA56KA67KA78N8"))))


def test00027():
    # The OR is a tautology. False x3 and true x9 satisfy the two units.
    assert dpll(cnf(nnf(parse("KA3N3KN39"))))


def test00028():
    # True x0 empties the repeated clause. False x0 and true x9 work.
    assert dpll(cnf(nnf(parse("KAN0N0A09"))))


def test00029():
    # True x0 empties the repeated clause. False x0 forces both signs of x9.
    assert not dpll(cnf(nnf(parse("KAN0N0KA09A0N9"))))


def test00030():
    # Setting x0 false satisfies both copies of the negative unit.
    assert dpll(cnf(nnf(parse("KN0N0"))))


def test00031():
    # Negating the tautology involving x0 yields a contradiction.
    assert not dpll(cnf(nnf(parse("NAN00"))))


def test00032():
    # For the nested negation, true x1 and x3 with false x2 make the OR false.
    assert dpll(cnf(nnf(parse("KNAK12N31"))))


def test00033():
    # The final AND forces x1 and x2 true, violating the negated OR.
    assert not dpll(cnf(nnf(parse("KNAK12N3K12"))))
