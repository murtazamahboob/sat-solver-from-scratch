"""A DPLL SAT solver built from scratch.

The solver decides satisfiability of a CNF formula with the classic
DPLL procedure:

- **unit propagation** — a clause with exactly one unassigned literal
  and all others false forces that literal;
- **pure-literal elimination** — a variable occurring with only one
  polarity in the still-unsatisfied clauses can be set to satisfy them;
- **chronological backtracking** — decisions are undone in reverse
  order when a conflict (a clause with every literal false) is hit;
- a **fixed variable-ordering heuristic** — branch on the unassigned
  variable occurring most often in unsatisfied clauses (ties broken by
  the lowest variable number), trying ``True`` before ``False``.

Every step is recorded in a text trace, and the search is fully
deterministic: the same formula always produces the same verdict, the
same assignment and the same trace.  DPLL's worst case is exponential
in the number of variables — this solver makes no polynomial claim,
and it has no clause learning (it is not CDCL).  It is a teaching
solver for the small bundled instances in :mod:`satsolver.instances`.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .formula import Assignment, Formula


@dataclass
class Stats:
    """Search counters for one solve."""

    decisions: int = 0
    propagations: int = 0
    pure_assignments: int = 0
    backtracks: int = 0
    conflicts: int = 0


@dataclass
class SolveResult:
    """Outcome of a solve: verdict, assignment (if SAT), stats, trace."""

    sat: bool
    assignment: Assignment | None
    stats: Stats
    trace: list[str] = field(default_factory=list)


def _clause_state(formula: Formula, assignment: Assignment) -> tuple[bool, bool]:
    """Return ``(all_satisfied, has_conflict)`` for the current assignment."""
    all_satisfied = True
    for clause in formula.clauses:
        satisfied = False
        unassigned = False
        for lit in clause:
            value = assignment.get(abs(lit))
            if value is None:
                unassigned = True
            elif value == (lit > 0):
                satisfied = True
                break
        if satisfied:
            continue
        all_satisfied = False
        if not unassigned:
            return False, True
    return all_satisfied, False


def _propagate(
    formula: Formula, assignment: Assignment, stats: Stats, trace: list[str]
) -> bool:
    """Run unit propagation + pure-literal elimination to a fixpoint.

    Mutates ``assignment``.  Returns ``False`` on conflict.
    """
    while True:
        all_satisfied, conflict = _clause_state(formula, assignment)
        if conflict:
            stats.conflicts += 1
            trace.append("conflict")
            return False
        if all_satisfied:
            return True

        # Unit clauses: exactly one unassigned literal, the rest false.
        forced: list[int] = []
        for clause in formula.clauses:
            unassigned = [
                lit for lit in clause if abs(lit) not in assignment
            ]
            satisfied = any(
                assignment.get(abs(lit)) == (lit > 0) for lit in clause
            )
            if not satisfied and len(unassigned) == 1:
                forced.append(unassigned[0])
        if forced:
            for lit in forced:
                var = abs(lit)
                if var in assignment:
                    continue
                assignment[var] = lit > 0
                stats.propagations += 1
                trace.append(f"unit x{var}={lit > 0}")
            continue

        # Pure literals: one polarity only, across unsatisfied clauses.
        polarity: dict[int, set[bool]] = {}
        for clause in formula.clauses:
            if any(assignment.get(abs(lit)) == (lit > 0) for lit in clause):
                continue
            for lit in clause:
                if abs(lit) not in assignment:
                    polarity.setdefault(abs(lit), set()).add(lit > 0)
        pure = [
            (var, next(iter(pols)))
            for var, pols in sorted(polarity.items())
            if len(pols) == 1
        ]
        if pure:
            for var, value in pure:
                assignment[var] = value
                stats.pure_assignments += 1
                trace.append(f"pure x{var}={value}")
            continue

        return True


def _choose_variable(formula: Formula, assignment: Assignment) -> int | None:
    """Fixed ordering: most occurrences in unsatisfied clauses wins."""
    counts: dict[int, int] = {}
    for clause in formula.clauses:
        if any(assignment.get(abs(lit)) == (lit > 0) for lit in clause):
            continue
        for lit in clause:
            if abs(lit) not in assignment:
                counts[abs(lit)] = counts.get(abs(lit), 0) + 1
    if not counts:
        return None
    return min(counts, key=lambda v: (-counts[v], v))


def _search(
    formula: Formula,
    assignment: Assignment,
    stats: Stats,
    trace: list[str],
    depth: int,
) -> Assignment | None:
    if not _propagate(formula, assignment, stats, trace):
        return None
    all_satisfied, _ = _clause_state(formula, assignment)
    if all_satisfied:
        # Remaining variables are unconstrained; fix them to False so the
        # returned assignment is complete and deterministic.
        for var in range(1, formula.n_vars + 1):
            assignment.setdefault(var, False)
        return assignment
    var = _choose_variable(formula, assignment)
    if var is None:  # every variable assigned but a clause is unsatisfied
        return None
    for value in (True, False):
        stats.decisions += 1
        trace.append(f"decide x{var}={value} (depth {depth})")
        branch = dict(assignment)
        branch[var] = value
        result = _search(formula, branch, stats, trace, depth + 1)
        if result is not None:
            return result
        stats.backtracks += 1
        trace.append(f"backtrack x{var} (depth {depth})")
    return None


def solve(formula: Formula) -> SolveResult:
    """Decide satisfiability of ``formula`` with DPLL.

    A satisfying assignment is verified clause by clause before it is
    reported; if verification somehow failed the verdict would be
    reported as UNSAT rather than returning a wrong assignment.
    """
    stats = Stats()
    trace: list[str] = []
    assignment = _search(formula, {}, stats, trace, depth=1)
    if assignment is not None and formula.verify(assignment):
        trace.append("SAT: assignment verified clause by clause")
        return SolveResult(sat=True, assignment=assignment, stats=stats, trace=trace)
    if assignment is not None:  # pragma: no cover - defensive, never expected
        trace.append("internal error: assignment failed verification")
    trace.append("UNSAT: search exhausted")
    return SolveResult(sat=False, assignment=None, stats=stats, trace=trace)
