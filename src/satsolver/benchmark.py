"""Benchmark gates: every bundled verdict checked against ground truth.

Gates (each prints PASS/FAIL with the numbers behind it):

1. the invented map is 3-colourable and the decoded colouring is valid;
2. the same map is not 2-colourable (UNSAT);
3. the 4x4 Sudoku solves to a valid grid respecting the givens;
4. pigeonhole 4-in-3 and 5-in-4 are UNSAT;
5. DPLL verdicts match the brute-force oracle on the small bundled
   instances and on seeded random small CNFs, with every SAT
   assignment verified clause by clause;
6. determinism — solving the Sudoku twice gives identical traces.

Search counters (decisions, backtracks) are reported honestly for each
instance; pigeonhole is the classic hard case for DPLL without clause
learning, and the counters show it.
"""

from __future__ import annotations

from .instances import (
    check_colouring,
    check_sudoku,
    colouring_formula,
    decode_colouring,
    decode_sudoku,
    pigeonhole_formula,
    random_cnf,
    sudoku_formula,
)
from .oracle import verdicts_agree
from .solver import solve


def run_benchmark() -> tuple[list[str], bool]:
    """Run all gates; return the report lines and the overall verdict."""
    lines: list[str] = []
    gates: list[bool] = []

    # Gate 1: 3-colouring SAT + valid decoded colouring.
    formula = colouring_formula(3)
    result = solve(formula)
    ok = result.sat and result.assignment is not None
    if ok:
        ok = check_colouring(decode_colouring(result.assignment, 3))
    gates.append(ok)
    lines.append(
        f"[{'PASS' if ok else 'FAIL'}] colouring3 SAT, colouring valid "
        f"(decisions={result.stats.decisions}, "
        f"backtracks={result.stats.backtracks})"
    )

    # Gate 2: 2-colouring UNSAT.
    result = solve(colouring_formula(2))
    gates.append(not result.sat)
    lines.append(
        f"[{'PASS' if not result.sat else 'FAIL'}] colouring2 UNSAT "
        f"(decisions={result.stats.decisions}, "
        f"backtracks={result.stats.backtracks})"
    )

    # Gate 3: Sudoku SAT + valid grid.
    result = solve(sudoku_formula())
    ok = result.sat and result.assignment is not None
    if ok:
        ok = check_sudoku(decode_sudoku(result.assignment))
    gates.append(ok)
    lines.append(
        f"[{'PASS' if ok else 'FAIL'}] sudoku SAT, grid valid, givens kept "
        f"(decisions={result.stats.decisions}, "
        f"propagations={result.stats.propagations})"
    )

    # Gate 4: pigeonhole UNSAT at both bundled sizes.
    small = solve(pigeonhole_formula(4, 3))
    big = solve(pigeonhole_formula(5, 4))
    ok = not small.sat and not big.sat
    gates.append(ok)
    lines.append(
        f"[{'PASS' if ok else 'FAIL'}] pigeonhole UNSAT 4-in-3 and 5-in-4 "
        f"(decisions {small.stats.decisions} -> {big.stats.decisions}: "
        f"the known hard case for DPLL without clause learning)"
    )

    # Gate 5: oracle agreement on small bundled + seeded random CNFs.
    checked = 0
    agreed = 0
    small_instances = [
        colouring_formula(3),
        colouring_formula(2),
        pigeonhole_formula(4, 3),
        pigeonhole_formula(3, 2),
    ]
    for inst in small_instances:
        checked += 1
        agreed += verdicts_agree(inst)
    for seed in range(1, 13):
        inst = random_cnf(n_vars=9, n_clauses=30, clause_len=3, seed=seed)
        checked += 1
        agreed += verdicts_agree(inst)
    ok = agreed == checked
    gates.append(ok)
    lines.append(
        f"[{'PASS' if ok else 'FAIL'}] oracle agreement {agreed}/{checked} "
        f"(bundled small instances + seeded random 3-CNFs, "
        f"assignments verified clause by clause)"
    )

    # Gate 6: determinism — identical traces across two runs.
    first = solve(sudoku_formula())
    second = solve(sudoku_formula())
    ok = (
        first.sat == second.sat
        and first.assignment == second.assignment
        and first.trace == second.trace
    )
    gates.append(ok)
    lines.append(
        f"[{'PASS' if ok else 'FAIL'}] determinism: two Sudoku solves, "
        f"identical assignment and {len(first.trace)}-event trace"
    )

    lines.append(f"{sum(gates)}/{len(gates)} gates PASS")
    return lines, all(gates)
