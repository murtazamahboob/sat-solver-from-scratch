"""CNF formula representation, verification and DIMACS text format.

A formula is a conjunction of clauses; a clause is a disjunction of
literals.  Variables are positive integers ``1..n_vars``; a literal is a
non-zero integer whose sign is the polarity (``3`` means "x3 is true",
``-3`` means "x3 is false").  An assignment maps every variable to a
boolean.  Everything here is deterministic and standard-library only.
"""

from __future__ import annotations

from dataclasses import dataclass

Clause = tuple[int, ...]
Assignment = dict[int, bool]


@dataclass(frozen=True)
class Formula:
    """A boolean formula in conjunctive normal form."""

    n_vars: int
    clauses: tuple[Clause, ...]

    def __post_init__(self) -> None:
        if self.n_vars < 0:
            raise ValueError("n_vars must be non-negative")
        for clause in self.clauses:
            if not clause:
                raise ValueError("empty clause is not allowed")
            for lit in clause:
                if lit == 0:
                    raise ValueError("literal 0 is the DIMACS terminator, not a literal")
                if abs(lit) > self.n_vars:
                    raise ValueError(
                        f"literal {lit} exceeds n_vars={self.n_vars}"
                    )

    @classmethod
    def from_clauses(cls, clauses: list[Clause] | tuple[Clause, ...]) -> "Formula":
        """Build a formula, inferring ``n_vars`` from the largest literal."""
        n_vars = 0
        for clause in clauses:
            for lit in clause:
                n_vars = max(n_vars, abs(lit))
        return cls(n_vars=n_vars, clauses=tuple(tuple(c) for c in clauses))

    def satisfies(self, assignment: Assignment) -> bool:
        """True when every clause has at least one true literal."""
        return self.first_failing_clause(assignment) is None

    def first_failing_clause(self, assignment: Assignment) -> int | None:
        """Index of the first clause no literal satisfies, else ``None``.

        Unassigned variables count as not satisfying their literals, so a
        partial assignment can be checked clause by clause too.
        """
        for idx, clause in enumerate(self.clauses):
            for lit in clause:
                value = assignment.get(abs(lit))
                if value is not None and value == (lit > 0):
                    break
            else:
                return idx
        return None

    def verify(self, assignment: Assignment) -> bool:
        """True when the assignment is complete and satisfies every clause."""
        if set(assignment) != set(range(1, self.n_vars + 1)):
            return False
        return self.satisfies(assignment)

    def to_dimacs(self) -> str:
        """Serialise in DIMACS CNF text format."""
        lines = [f"p cnf {self.n_vars} {len(self.clauses)}"]
        for clause in self.clauses:
            lines.append(" ".join(str(lit) for lit in clause) + " 0")
        return "\n".join(lines) + "\n"

    @classmethod
    def parse_dimacs(cls, text: str) -> "Formula":
        """Parse DIMACS CNF text (comments, header, 0-terminated clauses)."""
        n_vars: int | None = None
        n_clauses: int | None = None
        tokens: list[int] = []
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("p"):
                parts = line.split()
                if len(parts) != 4 or parts[1] != "cnf":
                    raise ValueError(f"bad DIMACS header: {raw!r}")
                n_vars, n_clauses = int(parts[2]), int(parts[3])
                continue
            tokens.extend(int(tok) for tok in line.split())
        clauses: list[Clause] = []
        current: list[int] = []
        for tok in tokens:
            if tok == 0:
                if not current:
                    raise ValueError("empty clause in DIMACS input")
                clauses.append(tuple(current))
                current = []
            else:
                current.append(tok)
        if current:
            raise ValueError("unterminated clause in DIMACS input")
        if n_vars is None:
            return cls.from_clauses(clauses)
        if n_clauses is not None and n_clauses != len(clauses):
            raise ValueError(
                f"DIMACS header says {n_clauses} clauses, found {len(clauses)}"
            )
        return cls(n_vars=n_vars, clauses=tuple(clauses))
