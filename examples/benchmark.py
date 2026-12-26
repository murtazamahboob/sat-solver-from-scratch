"""Run the benchmark gates: every verdict checked against ground truth."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from satsolver.cli import main

if __name__ == "__main__":
    sys.exit(main(["benchmark"]))
