"""Tests for the DPLL solver: propagation, pure literals, backtracking."""

from satsolver.formula import Formula
from satsolver.solver import solve


def test_trivially_sat():
    result = solve(Formula.from_clauses([(1,)]))
    assert result.sat
    assert result.assignment == {1: True}


def test_trivially_unsat():
    result = solve(Formula.from_clauses([(1,), (-1,)]))
    assert not result.sat
    assert result.assignment is None


def test_empty_formula_is_sat():
    result = solve(Formula(n_vars=0, clauses=()))
    assert result.sat
    assert result.assignment == {}


def test_unit_propagation_forces_chain():
    # x1 -> x2 -> x3: with x1 true, propagation alone settles everything.
    formula = Formula.from_clauses([(1,), (-1, 2), (-2, 3)])
    result = solve(formula)
    assert result.sat
    assert result.assignment == {1: True, 2: True, 3: True}
    assert result.stats.decisions == 0
    assert result.stats.propagations == 3


def test_pure_literal_elimination():
    # x2 occurs only positively, x3 only negatively: both are pure.
    formula = Formula.from_clauses([(1, 2), (-1, -3), (2, -3)])
    result = solve(formula)
    assert result.sat
    assert result.assignment is not None
    assert result.assignment[2] is True
    assert result.assignment[3] is False
    assert result.stats.pure_assignments >= 2


def test_backtracking_recovers_from_bad_decision():
    # x1 occurs most often, so it is decided first, True before False.
    # x1=True forces x2 both ways (clauses 1 and 2) -> conflict; the
    # solver must backtrack to x1=False, which forces x2=x3=True.
    formula = Formula.from_clauses(
        [(-1, 2), (-1, -2), (1, 2), (1, 3)]
    )
    result = solve(formula)
    assert result.sat
    assert formula.verify(result.assignment)
    assert result.assignment[1] is False
    assert result.stats.backtracks >= 1
    assert result.stats.conflicts >= 1
    assert any(event.startswith("backtrack") for event in result.trace)


def test_unsat_needs_full_search():
    # All four sign combinations over two variables: UNSAT.
    formula = Formula.from_clauses(
        [(1, 2), (1, -2), (-1, 2), (-1, -2)]
    )
    result = solve(formula)
    assert not result.sat
    assert result.stats.conflicts >= 1
    assert result.trace[-1].startswith("UNSAT")


def test_sat_trace_ends_with_verification():
    result = solve(Formula.from_clauses([(1, 2), (-1, 2)]))
    assert result.sat
    assert result.trace[-1] == "SAT: assignment verified clause by clause"


def test_unconstrained_variables_default_false():
    # x3 never appears in a clause that needs it; the assignment is
    # still complete and deterministic.
    formula = Formula(n_vars=3, clauses=((1,),))
    result = solve(formula)
    assert result.sat
    assert result.assignment == {1: True, 2: False, 3: False}


def test_determinism_same_trace_twice():
    formula = Formula.from_clauses(
        [(1, 2, 3), (-1, -2), (-2, 3), (-3, 4), (1, -4), (2, 4)]
    )
    first = solve(formula)
    second = solve(formula)
    assert first.sat == second.sat
    assert first.assignment == second.assignment
    assert first.trace == second.trace
    assert first.stats == second.stats
