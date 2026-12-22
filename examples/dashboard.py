"""Build a standalone replay viewer from a verified synthetic audit log."""

import json
from pathlib import Path
from src.data import config
from src.observability.audit import Audit, verify
from src.backtest import replay


def build():
    with Audit() as log:
        _, stats = replay(config(), log, 49)
    verify(log.path, log.head)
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
        elif k in ("memo", "decision", "settlement"):
            frames[-1][k] = v
    data = json.dumps(dict(frames=frames, stats=stats), separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    Path("examples/desk.html").write_text(
        Path("examples/viewer.template").read_text().replace("REPLAY_DATA", data)
    )


if __name__ == "__main__":
    build()
