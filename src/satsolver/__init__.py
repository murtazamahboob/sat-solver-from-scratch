"""SAT solver built from scratch.

A DPLL solver over CNF formulas — unit propagation, pure-literal
elimination, chronological backtracking with a fixed variable
ordering, and a decision/propagation trace — cross-checked against a
brute-force oracle on bundled fictional instances (graph colouring of
an invented map, a 4x4 Sudoku encoded to CNF, pigeonhole UNSAT
instances), with DIMACS-style text input/output.  Standard library
only, fully offline, no external solver, no real-world data.
"""

from .formula import Assignment, Clause, Formula
from .instances import (
    INSTANCES,
    check_colouring,
    check_sudoku,
    colouring_formula,
    decode_colouring,
    decode_sudoku,
    pigeonhole_formula,
    random_cnf,
    sudoku_formula,
)
from .oracle import brute_force, verdicts_agree
from .solver import SolveResult, Stats, solve

__all__ = [
    "Assignment",
    "Clause",
    "Formula",
    "INSTANCES",
    "SolveResult",
    "Stats",
    "brute_force",
    "check_colouring",
    "check_sudoku",
    "colouring_formula",
    "decode_colouring",
    "decode_sudoku",
    "pigeonhole_formula",
    "random_cnf",
    "solve",
    "sudoku_formula",
    "verdicts_agree",
]

__version__ = "1.0.0"
