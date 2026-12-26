"""Tests for the brute-force oracle and DPLL/oracle agreement."""

import pytest

from satsolver.formula import Formula
from satsolver.instances import (
    colouring_formula,
    pigeonhole_formula,
    random_cnf,
)
from satsolver.oracle import MAX_ORACLE_VARS, brute_force, verdicts_agree


def test_brute_force_finds_assignment():
    formula = Formula.from_clauses([(1, 2), (-1, 2), (-2, 3)])
    assignment = brute_force(formula)
    assert assignment is not None
    assert formula.verify(assignment)


def test_brute_force_unsat_returns_none():
    formula = Formula.from_clauses([(1,), (-1,)])
    assert brute_force(formula) is None


def test_brute_force_refuses_large_formulas():
    formula = Formula(n_vars=MAX_ORACLE_VARS + 1, clauses=((1,),))
    with pytest.raises(ValueError):
        brute_force(formula)


def test_random_cnf_is_deterministic():
    assert random_cnf(8, 20, seed=7) == random_cnf(8, 20, seed=7)
    assert random_cnf(8, 20, seed=7) != random_cnf(8, 20, seed=8)


def test_oracle_agrees_on_bundled_small_instances():
    for formula in (
        colouring_formula(3),
        colouring_formula(2),
        pigeonhole_formula(4, 3),
        pigeonhole_formula(3, 2),
        pigeonhole_formula(3, 3),
    ):
        assert verdicts_agree(formula)


def test_oracle_agrees_on_seeded_random_cnfs():
    for seed in range(1, 13):
        formula = random_cnf(n_vars=9, n_clauses=30, clause_len=3, seed=seed)
        assert verdicts_agree(formula), f"seed {seed}"


def test_oracle_agrees_on_denser_random_cnfs():
    # More clauses per variable pushes instances towards UNSAT.
    for seed in range(21, 27):
        formula = random_cnf(n_vars=8, n_clauses=45, clause_len=3, seed=seed)
        assert verdicts_agree(formula), f"seed {seed}"


def test_oracle_agrees_on_2cnf():
    for seed in range(31, 36):
        formula = random_cnf(n_vars=10, n_clauses=25, clause_len=2, seed=seed)
        assert verdicts_agree(formula), f"seed {seed}"
