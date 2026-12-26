"""Bundled fictional problem families with known answers.

Three classic encodings, all invented in code (no real-world data):

- **graph colouring** of an invented six-region map — 3 colours is SAT,
  2 colours is UNSAT (the map contains triangles);
- a **4x4 Sudoku** encoded to CNF — SAT, with a known solution grid the
  givens are taken from;
- **pigeonhole** instances — UNSAT by the pigeonhole principle, the
  textbook hard case for resolution-style solvers.

Plus a seeded random-CNF generator used to cross-check the solver
against the brute-force oracle.
"""

from __future__ import annotations

import random

from .formula import Assignment, Clause, Formula

# --------------------------------------------------------------------------
# Graph colouring of an invented map
# --------------------------------------------------------------------------

REGIONS = ("Alder", "Birch", "Cedar", "Dune", "Elm", "Firth")
COLOUR_NAMES = ("red", "green", "blue", "amber")
# Adjacency of the invented map.  Two triangles (Alder-Birch-Cedar and
# Dune-Elm-Firth) make 2 colours impossible; 3 colours suffice.
EDGES = (
    (0, 1), (1, 2), (2, 0),   # Alder-Birch-Cedar triangle
    (2, 3), (3, 4), (4, 5), (5, 3),  # Dune-Elm-Firth triangle + Cedar-Dune
    (0, 5),                   # Alder-Firth
)


def _colour_var(region: int, colour: int, colours: int) -> int:
    return region * colours + colour + 1


def colouring_formula(colours: int = 3) -> Formula:
    """CNF for colouring the invented map with ``colours`` colours."""
    if colours < 1:
        raise ValueError("colours must be positive")
    clauses: list[Clause] = []
    for region in range(len(REGIONS)):
        clauses.append(
            tuple(_colour_var(region, c, colours) for c in range(colours))
        )
        for c1 in range(colours):
            for c2 in range(c1 + 1, colours):
                clauses.append(
                    (
                        -_colour_var(region, c1, colours),
                        -_colour_var(region, c2, colours),
                    )
                )
    for a, b in EDGES:
        for c in range(colours):
            clauses.append(
                (-_colour_var(a, c, colours), -_colour_var(b, c, colours))
            )
    return Formula.from_clauses(clauses)


def decode_colouring(assignment: Assignment, colours: int = 3) -> dict[str, str]:
    """Turn a satisfying assignment into region -> colour name."""
    result: dict[str, str] = {}
    for region, name in enumerate(REGIONS):
        chosen = [
            c
            for c in range(colours)
            if assignment.get(_colour_var(region, c, colours))
        ]
        if len(chosen) != 1:
            raise ValueError(f"region {name} has {len(chosen)} colours")
        result[name] = COLOUR_NAMES[chosen[0]]
    return result


def check_colouring(colouring: dict[str, str]) -> bool:
    """True when every region is coloured and neighbours differ."""
    if set(colouring) != set(REGIONS):
        return False
    return all(
        colouring[REGIONS[a]] != colouring[REGIONS[b]] for a, b in EDGES
    )


# --------------------------------------------------------------------------
# 4x4 Sudoku encoded to CNF
# --------------------------------------------------------------------------

SUDOKU_SIZE = 4
SUDOKU_SOLUTION = (
    (1, 2, 3, 4),
    (3, 4, 1, 2),
    (2, 1, 4, 3),
    (4, 3, 2, 1),
)
# Givens of the bundled puzzle, taken from the solution grid above:
# (row, col) -> digit, all zero-based except the digit.
SUDOKU_GIVENS = {
    (0, 0): 1,
    (0, 2): 3,
    (1, 1): 4,
    (2, 0): 2,
    (2, 3): 3,
    (3, 2): 2,
}


def _sudoku_var(row: int, col: int, digit: int) -> int:
    """Variable for "cell (row, col) holds digit+1" (digit is 0-based)."""
    return (row * SUDOKU_SIZE + col) * SUDOKU_SIZE + digit + 1


def _exactly_one(clauses: list[Clause], variables: list[int]) -> None:
    clauses.append(tuple(variables))
    for i, a in enumerate(variables):
        for b in variables[i + 1:]:
            clauses.append((-a, -b))


def sudoku_formula() -> Formula:
    """CNF for the bundled 4x4 Sudoku puzzle (64 variables)."""
    n = SUDOKU_SIZE
    clauses: list[Clause] = []
    # Each cell holds exactly one digit.
    for r in range(n):
        for c in range(n):
            _exactly_one(clauses, [_sudoku_var(r, c, d) for d in range(n)])
    # Each digit appears exactly once in every row, column and 2x2 box.
    for d in range(n):
        for r in range(n):
            _exactly_one(clauses, [_sudoku_var(r, c, d) for c in range(n)])
        for c in range(n):
            _exactly_one(clauses, [_sudoku_var(r, c, d) for r in range(n)])
        for br in (0, 2):
            for bc in (0, 2):
                _exactly_one(
                    clauses,
                    [
                        _sudoku_var(br + dr, bc + dc, d)
                        for dr in range(2)
                        for dc in range(2)
                    ],
                )
    # The givens.
    for (r, c), digit in SUDOKU_GIVENS.items():
        clauses.append((_sudoku_var(r, c, digit - 1),))
    return Formula.from_clauses(clauses)


def decode_sudoku(assignment: Assignment) -> tuple[tuple[int, ...], ...]:
    """Turn a satisfying assignment into the 4x4 grid of digits."""
    grid: list[tuple[int, ...]] = []
    for r in range(SUDOKU_SIZE):
        row: list[int] = []
        for c in range(SUDOKU_SIZE):
            chosen = [
                d + 1
                for d in range(SUDOKU_SIZE)
                if assignment.get(_sudoku_var(r, c, d))
            ]
            if len(chosen) != 1:
                raise ValueError(f"cell ({r}, {c}) has {len(chosen)} digits")
            row.append(chosen[0])
        grid.append(tuple(row))
    return tuple(grid)


def check_sudoku(grid: tuple[tuple[int, ...], ...]) -> bool:
    """True when the grid obeys Sudoku rules and respects the givens."""
    n = SUDOKU_SIZE
    want = set(range(1, n + 1))
    if len(grid) != n or any(len(row) != n for row in grid):
        return False
    for (r, c), digit in SUDOKU_GIVENS.items():
        if grid[r][c] != digit:
            return False
    for r in range(n):
        if set(grid[r]) != want:
            return False
    for c in range(n):
        if {grid[r][c] for r in range(n)} != want:
            return False
    for br in (0, 2):
        for bc in (0, 2):
            box = {
                grid[br + dr][bc + dc] for dr in range(2) for dc in range(2)
            }
            if box != want:
                return False
    return True


# --------------------------------------------------------------------------
# Pigeonhole (known UNSAT)
# --------------------------------------------------------------------------


def pigeonhole_formula(pigeons: int, holes: int) -> Formula:
    """CNF for putting ``pigeons`` pigeons into ``holes`` holes, one each.

    UNSAT whenever ``pigeons > holes`` — the pigeonhole principle.
    """
    if pigeons < 1 or holes < 1:
        raise ValueError("pigeons and holes must be positive")

    def var(pigeon: int, hole: int) -> int:
        return pigeon * holes + hole + 1

    clauses: list[Clause] = []
    for p in range(pigeons):
        clauses.append(tuple(var(p, h) for h in range(holes)))
    for h in range(holes):
        for p1 in range(pigeons):
            for p2 in range(p1 + 1, pigeons):
                clauses.append((-var(p1, h), -var(p2, h)))
    return Formula.from_clauses(clauses)


# --------------------------------------------------------------------------
# Seeded random CNF (for oracle cross-checks)
# --------------------------------------------------------------------------


def random_cnf(
    n_vars: int, n_clauses: int, clause_len: int = 3, seed: int = 0
) -> Formula:
    """A deterministic random CNF: same seed, same formula, every run."""
    if not 1 <= clause_len <= n_vars:
        raise ValueError("clause_len must be between 1 and n_vars")
    rng = random.Random(seed)
    clauses: list[Clause] = []
    for _ in range(n_clauses):
        variables = rng.sample(range(1, n_vars + 1), clause_len)
        clauses.append(
            tuple(v if rng.random() < 0.5 else -v for v in variables)
        )
    return Formula(n_vars=n_vars, clauses=tuple(clauses))


# --------------------------------------------------------------------------
# Named instances for the CLI / demo
# --------------------------------------------------------------------------

INSTANCES = {
    "colouring3": ("Graph colouring, invented map, 3 colours (SAT)",
                   lambda: colouring_formula(3)),
    "colouring2": ("Graph colouring, invented map, 2 colours (UNSAT)",
                   lambda: colouring_formula(2)),
    "sudoku": ("4x4 Sudoku encoded to CNF (SAT)", sudoku_formula),
    "pigeonhole43": ("Pigeonhole, 4 pigeons in 3 holes (UNSAT)",
                     lambda: pigeonhole_formula(4, 3)),
    "pigeonhole54": ("Pigeonhole, 5 pigeons in 4 holes (UNSAT)",
                     lambda: pigeonhole_formula(5, 4)),
}
