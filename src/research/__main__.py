"""Rerun the study, or check that one market still gives the published numbers.

python -m src.research                 about eight minutes on two cores
python -m src.research --check revert  compare one market with results.json
"""

import argparse
import json
import sys
from pathlib import Path
from src.research import study
from src.research.markets import KINDS

FILE = Path("docs/research/results.json")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", choices=KINDS)
    args = parser.parse_args()
    if args.check:
        fresh = study(kinds=(args.check,))["results"]
        old = json.loads(FILE.read_text())["results"]
        same = fresh == [r for r in old if r["market"] == args.check]
        print(args.check, "matches" if same else "DIFFERS FROM", FILE)
        sys.exit(not same)
    FILE.write_text(json.dumps(study(), indent=1) + "\n")
    print("Wrote", FILE)
