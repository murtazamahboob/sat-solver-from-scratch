"""Command-line interface: ``satsolve demo|benchmark|solve|list``."""

from __future__ import annotations

import argparse
import pathlib
import sys

from .benchmark import run_benchmark
from .formula import Formula
from .instances import (
    INSTANCES,
    check_colouring,
    check_sudoku,
    decode_colouring,
    decode_sudoku,
)
from .report import format_grid, format_result
from .solver import solve


def _demo() -> int:
    print("SAT Solver from Scratch — demo (all instances fictional)")
    print()

    name, make = INSTANCES["colouring3"]
    formula = make()
    result = solve(formula)
    print(format_result(f"colouring3: {name}", formula, result))
    if result.sat and result.assignment is not None:
        colouring = decode_colouring(result.assignment, 3)
        print("  " + ", ".join(f"{r}={c}" for r, c in colouring.items()))
        print(f"  colouring valid: {check_colouring(colouring)}")
    print()

    name, make = INSTANCES["sudoku"]
    formula = make()
    result = solve(formula)
    print(format_result(f"sudoku: {name}", formula, result))
    if result.sat and result.assignment is not None:
        grid = decode_sudoku(result.assignment)
        for row in format_grid(grid).splitlines():
            print(f"  {row}")
        print(f"  grid valid, givens kept: {check_sudoku(grid)}")
    print()

    for key in ("colouring2", "pigeonhole43", "pigeonhole54"):
        name, make = INSTANCES[key]
        formula = make()
        result = solve(formula)
        print(format_result(f"{key}: {name}", formula, result))
        print()
    return 0


def _benchmark() -> int:
    lines, ok = run_benchmark()
    for line in lines:
        print(line)
    return 0 if ok else 1


def _solve(args: argparse.Namespace) -> int:
    if args.dimacs:
        text = pathlib.Path(args.dimacs).read_text(encoding="utf-8")
        formula = Formula.parse_dimacs(text)
        label = f"DIMACS file {args.dimacs}"
    else:
        name, make = INSTANCES[args.instance]
        formula = make()
        label = f"{args.instance}: {name}"
    result = solve(formula)
    print(format_result(label, formula, result))
    if result.sat and result.assignment is not None:
        true_vars = [v for v, val in sorted(result.assignment.items()) if val]
        print(f"  true variables: {true_vars}")
    if args.trace:
        print("  trace:")
        for event in result.trace:
            print(f"    {event}")
    return 0 if result.sat else 1


def _list() -> int:
    for key, (name, _make) in INSTANCES.items():
        print(f"{key}: {name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="satsolve",
        description="DPLL SAT solver from scratch over CNF formulas "
        "(offline, standard library only, fictional bundled instances).",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="solve the bundled instances")
    sub.add_parser("benchmark", help="run the correctness gates")
    sub.add_parser("list", help="list the bundled instances")
    solve_parser = sub.add_parser("solve", help="solve one instance")
    group = solve_parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--instance", choices=sorted(INSTANCES))
    group.add_argument("--dimacs", metavar="PATH", help="DIMACS CNF file")
    solve_parser.add_argument(
        "--trace", action="store_true", help="print the decision trace"
    )

    args = parser.parse_args(argv)
    if args.command == "demo":
        return _demo()
    if args.command == "benchmark":
        return _benchmark()
    if args.command == "list":
        return _list()
    return _solve(args)


if __name__ == "__main__":
    sys.exit(main())
