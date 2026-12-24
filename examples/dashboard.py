"""Build the standalone dashboard from a sealed replay, the study and the drills."""

import json
from pathlib import Path
from src.data import config
from src.drills import exercise
from src.observability.audit import Audit
from src.observability.reconcile import reconcile
from src.backtest import replay


def build():
    with Audit() as log:
        _, stats = replay(config(), log, 49)
    reconcile(log.path, log.head)
    frames = []
    for line in log.path.read_text().splitlines():
        row = json.loads(line)
        k, v = row["event"], row["data"]
        if k == "start":
            frames.append(
                dict(
                    time=v["clock"][11:16],
                    reports=[],
                    gates=[],
                    equity=v["account"]["equity"],
                )
            )
        elif k == "report":
            frames[-1]["reports"].append(v)
        elif k == "gate":
            frames[-1]["gates"].append(v)
        elif k == "snapshot":
            frames[-1]["prices"] = [b["close"] for b in v["prices"]["spot"]]
        elif k in ("memo", "decision", "first_touch"):
            frames[-1][k] = v
        elif k == "settlement":
            frames[v["at"] - config().index][k] = v
    study = json.loads(Path("docs/research/results.json").read_text())
    data = json.dumps(
        dict(frames=frames, stats=stats, study=study, drills=exercise()),
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    page = Path("examples/viewer.template").read_text().replace("REPLAY_DATA", data)
    for target in ("examples/desk.html", "docs/desk.html"):
        Path(target).write_text(page)


if __name__ == "__main__":
    build()
