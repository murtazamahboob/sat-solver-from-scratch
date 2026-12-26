"""Tests for the bundled instances: colouring, Sudoku, pigeonhole."""

from satsolver.instances import (
    REGIONS,
    SUDOKU_GIVENS,
    SUDOKU_SOLUTION,
    check_colouring,
    check_sudoku,
    colouring_formula,
    decode_colouring,
    decode_sudoku,
    pigeonhole_formula,
    sudoku_formula,
)
from satsolver.solver import solve


def test_colouring_3_colours_sat_and_valid():
    result = solve(colouring_formula(3))
    assert result.sat
    colouring = decode_colouring(result.assignment, 3)
    assert set(colouring) == set(REGIONS)
    assert check_colouring(colouring)


def test_colouring_2_colours_unsat():
    result = solve(colouring_formula(2))
    assert not result.sat


def test_colouring_4_colours_sat():
    result = solve(colouring_formula(4))
    assert result.sat
    assert check_colouring(decode_colouring(result.assignment, 4))


def test_sudoku_sat_grid_valid_and_matches_solution():
    result = solve(sudoku_formula())
    assert result.sat
    grid = decode_sudoku(result.assignment)
    assert check_sudoku(grid)
    assert grid == SUDOKU_SOLUTION


def test_sudoku_respects_givens():
    result = solve(sudoku_formula())
    grid = decode_sudoku(result.assignment)
    for (r, c), digit in SUDOKU_GIVENS.items():
        assert grid[r][c] == digit


def test_sudoku_formula_shape():
    formula = sudoku_formula()
    assert formula.n_vars == 64
    assert len(formula.clauses) > 300


def test_pigeonhole_4_in_3_unsat():
    assert not solve(pigeonhole_formula(4, 3)).sat


def test_pigeonhole_5_in_4_unsat():
    assert not solve(pigeonhole_formula(5, 4)).sat


def test_pigeonhole_equal_numbers_sat():
    # 3 pigeons, 3 holes: a perfect matching exists.
    formula = pigeonhole_formula(3, 3)
    result = solve(formula)
    assert result.sat
    assert formula.verify(result.assignment)


def test_pigeonhole_search_grows_with_size():
    # Honest reporting: the bigger UNSAT instance takes more decisions.
    small = solve(pigeonhole_formula(4, 3))
    big = solve(pigeonhole_formula(5, 4))
    assert big.stats.decisions > small.stats.decisions
