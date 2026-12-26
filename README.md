# SAT Solver from Scratch — DPLL over CNF, Verified Against a Brute-Force Oracle

A SAT solver built from scratch in pure Python (standard library only,
no external solver, no API key, fully offline): the classic **DPLL**
procedure over boolean formulas in conjunctive normal form (CNF) —
unit propagation, pure-literal elimination, chronological backtracking
with a fixed variable-ordering heuristic, and a full
decision/propagation trace for every solve.

Every bundled instance is **fictional and generated in code**: graph
colouring of an invented six-region map, a 4x4 Sudoku encoded to CNF,
and pigeonhole instances that are UNSAT by the pigeonhole principle.
The search is deterministic — the same formula always produces the
same verdict, the same assignment and the same trace.

## Why this project is different

- **Every verdict is proven, not just printed.** A brute-force oracle
  enumerates all assignments for small formulas, and the benchmark
  checks that DPLL agrees with it on every bundled small instance and
  on seeded random 3-CNFs (16/16 agreement). A satisfying assignment
  is verified clause by clause before it is reported.
- **Three classic encodings, decoded back.** The solver does not stop
  at SAT/UNSAT: the colouring assignment is decoded to region colours
  and checked against the map's adjacency, and the Sudoku assignment
  is decoded to a grid and checked against the Sudoku rules and the
  givens.
- **Honest search counters.** Pigeonhole is the textbook hard case for
  DPLL without clause learning, and the numbers show it: UNSAT for
  4 pigeons in 3 holes takes 10 decisions, 5-in-4 takes 46. The
  benchmark prints both instead of hiding the growth.
- **DIMACS in and out.** Formulas serialise to and parse from the
  standard DIMACS CNF text format, so instances can be inspected,
  saved, and re-solved from a file.
- **A trace you can read.** `satsolve solve --trace` prints every
  decision, unit propagation, pure-literal assignment, conflict and
  backtrack, in order.

## Quick start

```bash
pip install -r requirements.txt   # test-only: pytest; runtime is stdlib-only
python examples/demo.py           # solve the bundled instances
python examples/benchmark.py      # run the correctness gates
python -m satsolver list          # list bundled instances (needs src on PYTHONPATH)
```

With the package installed (`pip install .`), the CLI is `satsolve`:

```bash
satsolve demo
satsolve solve --instance sudoku --trace
satsolve solve --dimacs my-formula.cnf
```

## Demo output

```text
SAT Solver from Scratch — demo (all instances fictional)

colouring3: Graph colouring, invented map, 3 colours (SAT)
  variables=18 clauses=48
  verdict=SAT
  decisions=2 propagations=16 pure=0 backtracks=0 conflicts=0
  assignment verified clause by clause
  Alder=red, Birch=green, Cedar=blue, Dune=green, Elm=red, Firth=blue
  colouring valid: True

sudoku: 4x4 Sudoku encoded to CNF (SAT)
  variables=64 clauses=454
  verdict=SAT
  decisions=0 propagations=64 pure=0 backtracks=0 conflicts=0
  assignment verified clause by clause
  1 2 3 4
  3 4 1 2
  2 1 4 3
  4 3 2 1
  grid valid, givens kept: True

colouring2: Graph colouring, invented map, 2 colours (UNSAT)
  variables=12 clauses=28
  verdict=UNSAT
  decisions=2 propagations=14 pure=0 backtracks=2 conflicts=2

pigeonhole43: Pigeonhole, 4 pigeons in 3 holes (UNSAT)
  variables=12 clauses=22
  verdict=UNSAT
  decisions=10 propagations=37 pure=3 backtracks=10 conflicts=6

pigeonhole54: Pigeonhole, 5 pigeons in 4 holes (UNSAT)
  variables=20 clauses=45
  verdict=UNSAT
  decisions=46 propagations=165 pure=18 backtracks=46 conflicts=24
```

Benchmark: **6/6 gates PASS** — 3-colouring SAT with a valid decoded
colouring, 2-colouring UNSAT, Sudoku SAT with a valid grid, pigeonhole
UNSAT at both sizes, oracle agreement 16/16, and determinism (two
Sudoku solves, identical assignment and 65-event trace).

## How it works

- `formula.py` — the CNF representation: validation, clause-by-clause
  verification of a complete assignment, DIMACS parse/serialise.
- `solver.py` — DPLL: unit propagation and pure-literal elimination to
  a fixpoint, then branch on the unassigned variable occurring most
  often in unsatisfied clauses (ties: lowest variable number, `True`
  before `False`), backtracking chronologically on conflict. Every
  step appends to the trace; counters track decisions, propagations,
  pure assignments, backtracks and conflicts.
- `oracle.py` — brute-force enumeration over all `2 ** n` assignments
  (capped at 22 variables), the ground truth for the test suite.
- `instances.py` — the bundled fictional families (map colouring,
  4x4 Sudoku, pigeonhole) plus a seeded random-CNF generator.
- `benchmark.py` / `cli.py` / `report.py` — the six correctness gates
  and the `satsolve` command line.

## Honest limitations

- DPLL's worst case is **exponential** in the number of variables;
  this solver makes no polynomial claim. It has **no clause learning**
  (it is not CDCL), no watched literals and no restarts — modern
  solvers are orders of magnitude faster on hard instances.
- It is a teaching solver for small instances: the bundled ones top
  out at 64 variables / 454 clauses, and the oracle cross-check is
  limited to 22 variables by design.
- All instances are fictional and generated in code. Nothing here
  solves real-world planning, verification or scheduling problems,
  and no real data is used anywhere.

## Tests

47 tests, all deterministic, no network, no wall-clock dependence:

```bash
python -m pytest
```

Covering DIMACS round-trips and error cases, unit propagation,
pure-literal elimination, backtracking recovery, the three bundled
families (including UNSAT verdicts and decoded-answer validity),
oracle agreement on bundled and seeded random CNFs (3-CNF and 2-CNF,
sparse and dense), the six benchmark gates, and the CLI.

## License

MIT — see `LICENSE`.
