"""Tests for the CNF representation, verification and DIMACS format."""

import pytest

from satsolver.formula import Formula


def test_from_clauses_infers_n_vars():
    formula = Formula.from_clauses([(1, -2), (3,)])
    assert formula.n_vars == 3
    assert formula.clauses == ((1, -2), (3,))


def test_literal_zero_rejected():
    with pytest.raises(ValueError):
        Formula(n_vars=1, clauses=((0,),))


def test_literal_beyond_n_vars_rejected():
    with pytest.raises(ValueError):
        Formula(n_vars=2, clauses=((3,),))


def test_empty_clause_rejected():
    with pytest.raises(ValueError):
        Formula(n_vars=1, clauses=((),))


def test_satisfies_and_first_failing_clause():
    formula = Formula.from_clauses([(1, 2), (-1, 2), (-2, 3)])
    assert formula.satisfies({1: False, 2: True, 3: True})
    assert formula.first_failing_clause({1: False, 2: True, 3: True}) is None
    assert formula.first_failing_clause({1: True, 2: False, 3: False}) == 1


def test_verify_requires_complete_assignment():
    formula = Formula.from_clauses([(1, 2)])
    assert formula.verify({1: True, 2: False})
    assert not formula.verify({1: True})  # incomplete
    assert not formula.verify({1: False, 2: False})  # complete but failing


def test_dimacs_round_trip():
    formula = Formula.from_clauses([(1, -2, 3), (-1,), (2, -3)])
    parsed = Formula.parse_dimacs(formula.to_dimacs())
    assert parsed == formula


def test_dimacs_parses_comments_and_wrapped_clauses():
    text = "c a comment\np cnf 3 2\n1 -2\n3 0 -1 0\n"
    formula = Formula.parse_dimacs(text)
    assert formula.n_vars == 3
    assert formula.clauses == ((1, -2, 3), (-1,))


def test_dimacs_rejects_unterminated_clause():
    with pytest.raises(ValueError):
        Formula.parse_dimacs("p cnf 1 1\n1\n")


def test_dimacs_rejects_wrong_clause_count():
    with pytest.raises(ValueError):
        Formula.parse_dimacs("p cnf 1 2\n1 0\n")


def test_dimacs_without_header_infers_size():
    formula = Formula.parse_dimacs("1 0\n-2 3 0\n")
    assert formula.n_vars == 3
    assert formula.clauses == ((1,), (-2, 3))
