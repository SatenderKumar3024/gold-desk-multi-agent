"""Print a human-readable decision, all reached gates, and an audit receipt."""

import argparse
import json
from src.data import config
from src.observability.audit import Audit, verify
from src.observability.reconcile import reconcile
from src.backtest import replay


def approve(m):
    print(m.model_dump_json(indent=2))
    return input("Type APPROVE for this paper order > ") == "APPROVE"


def main(steps=1):
    parser = argparse.ArgumentParser()
    parser.add_argument("--stdio", action="store_true")
    parser.add_argument("--index", type=int)
    args = parser.parse_args()
    c = config()
    if args.index is not None:
        c = type(c)(**(c.model_dump() | {"index": args.index}))
    with Audit() as log:
        out, stats = replay(c, log, steps, args.stdio, approve)
    print("GOLD DESK  /  SYNTHETIC ONLY  /  LAST DECISION")
    if out["memo"]:
        print(out["memo"].model_dump_json(indent=2))
    for g in out["gates"]:
        print("G" + str(g["gate"]), "PASS" if g["passed"] else "FAIL", g["reason"])
    print("FINAL", out["decision"], out["order"] or "No order")
    print(json.dumps(stats, indent=2))
    print("Audit", log.path, verify(log.path, log.head))
    print("Reconciled", reconcile(log.path, log.head))


if __name__ == "__main__":
    main()
