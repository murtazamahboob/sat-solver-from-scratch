"""A brute-force oracle: the ground truth the DPLL solver is checked against.

For small formulas every one of the ``2 ** n_vars`` assignments can be
enumerated, so the SAT/UNSAT verdict is known exactly.  The test suite
and benchmark use this oracle to prove the DPLL solver's verdicts on
every bundled small instance and on seeded random small CNFs.
"""

from __future__ import annotations

from .formula import Assignment, Formula
from .solver import solve

MAX_ORACLE_VARS = 22


def brute_force(formula: Formula) -> Assignment | None:
    """Return a satisfying assignment by enumeration, or ``None`` if UNSAT.

    Assignments are enumerated in a fixed order (variable 1 is the most
    significant bit), so the result is deterministic.
    """
    if formula.n_vars > MAX_ORACLE_VARS:
        raise ValueError(
            f"brute force is limited to {MAX_ORACLE_VARS} variables, "
            f"got {formula.n_vars}"
        )
    for mask in range(1 << formula.n_vars):
        assignment = {
            var: bool((mask >> (formula.n_vars - var)) & 1)
            for var in range(1, formula.n_vars + 1)
        }
        if formula.satisfies(assignment):
            return assignment
    return None


def verdicts_agree(formula: Formula) -> bool:
    """True when DPLL and brute force agree, and any SAT assignment verifies."""
    oracle_assignment = brute_force(formula)
    result = solve(formula)
    if result.sat != (oracle_assignment is not None):
        return False
    if result.sat:
        assert result.assignment is not None
        return formula.verify(result.assignment)
    return True
