"""Generate a deterministic synthetic hourly tape. Only the broker sees the next bar."""

import random
import json
from datetime import datetime, timedelta
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]


def config(name):
    return yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text())


def tape():
    return json.loads((ROOT / "data/sample/gold.json").read_text())["rows"]


def generate():
    cfg = config("settings")
    rng = random.Random(cfg["seed"])
    origin = datetime.fromisoformat(cfg["asof"]) - timedelta(hours=39)
    rows = []
    p = 2620.0
    for i in range(49):
        time = (origin + timedelta(hours=i)).isoformat()
        change = (
            rng.choice([1.2, 1.5, -0.8, 0.1, 1.8, 1.1, -0.5])
            if i < 40
            else [-1, 2, -3, 1, -4, -2, 1, 3, -1][i - 40]
        )
        q = round(p + change, 2)

        def bar(offset):
            return dict(
                time=time,
                open=p + offset,
                close=q + offset,
                high=max(p, q) + 0.6 + offset,
                low=min(p, q) - 0.6 + offset,
                volume=rng.randint(500, 1200),
            )

        rows.append(
            dict(
                spot=bar(0),
                gc=bar(6),
                macro=dict(
                    time=time,
                    dxy=105 - i * 0.02 + rng.random() * 0.01,
                    tips=2.2 - i * 0.002,
                    treasury=4.5 - i * 0.001,
                ),
            )
        )
        p = q
    (ROOT / "data/sample/gold.json").write_text(
        json.dumps(
            dict(
                description="Synthetic paired hourly OHLCV, DXY and yields in percent. Index 39 is demo close.",
                rows=rows,
            ),
            indent=1,
        )
        + "\n"
    )


if __name__ == "__main__":
    generate()
