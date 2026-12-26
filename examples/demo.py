"""Run the demo: solve the bundled fictional instances."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from satsolver.cli import main

if __name__ == "__main__":
    sys.exit(main(["demo"]))
