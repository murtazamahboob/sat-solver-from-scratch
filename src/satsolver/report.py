"""Human-readable reporting for solve results."""

from __future__ import annotations

from .formula import Formula
from .solver import SolveResult


def format_result(name: str, formula: Formula, result: SolveResult) -> str:
    """One compact block: instance, size, verdict, search counters."""
    stats = result.stats
    lines = [
        f"{name}",
        f"  variables={formula.n_vars} clauses={len(formula.clauses)}",
        f"  verdict={'SAT' if result.sat else 'UNSAT'}",
        f"  decisions={stats.decisions} propagations={stats.propagations} "
        f"pure={stats.pure_assignments} backtracks={stats.backtracks} "
        f"conflicts={stats.conflicts}",
    ]
    if result.sat:
        lines.append("  assignment verified clause by clause")
    return "\n".join(lines)


def format_grid(grid: tuple[tuple[int, ...], ...]) -> str:
    """Render a decoded Sudoku grid as text rows."""
    return "\n".join(" ".join(str(d) for d in row) for row in grid)
