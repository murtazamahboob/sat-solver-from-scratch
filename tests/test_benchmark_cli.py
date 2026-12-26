"""Tests for the benchmark gates and the CLI."""

import pathlib

from satsolver.benchmark import run_benchmark
from satsolver.cli import main
from satsolver.instances import colouring_formula


def test_benchmark_all_gates_pass():
    lines, ok = run_benchmark()
    assert ok
    assert lines[-1] == "6/6 gates PASS"
    assert all("[FAIL]" not in line for line in lines)


def test_cli_demo(capsys):
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "colouring3" in out
    assert "sudoku" in out
    assert "UNSAT" in out


def test_cli_benchmark(capsys):
    assert main(["benchmark"]) == 0
    assert "6/6 gates PASS" in capsys.readouterr().out


def test_cli_list(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    for key in ("colouring3", "colouring2", "sudoku", "pigeonhole43"):
        assert key in out


def test_cli_solve_sat_instance(capsys):
    assert main(["solve", "--instance", "colouring3"]) == 0
    out = capsys.readouterr().out
    assert "verdict=SAT" in out
    assert "true variables" in out


def test_cli_solve_unsat_instance(capsys):
    assert main(["solve", "--instance", "pigeonhole43"]) == 1
    assert "verdict=UNSAT" in capsys.readouterr().out


def test_cli_solve_with_trace(capsys):
    assert main(["solve", "--instance", "colouring2", "--trace"]) == 1
    out = capsys.readouterr().out
    assert "trace:" in out
    assert "UNSAT: search exhausted" in out


def test_cli_solve_dimacs_file(tmp_path: pathlib.Path, capsys):
    path = tmp_path / "colouring3.cnf"
    path.write_text(colouring_formula(3).to_dimacs(), encoding="utf-8")
    assert main(["solve", "--dimacs", str(path)]) == 0
    assert "verdict=SAT" in capsys.readouterr().out
