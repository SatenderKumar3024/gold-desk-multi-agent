"""Return exactly 31 completed five-minute bars for both markets."""

import json
from pathlib import Path
from functools import lru_cache


@lru_cache
def tape():
    return json.loads(Path("data/sample/bars.json").read_text())


def window(index):
    if not 30 <= index < len(tape()):
        raise ValueError("outside fixture")
    return tape()[index - 30 : index + 1]


def get_prices(index: int) -> dict:
    rows = window(index)
    return dict(
        spot=[r["spot"] for r in rows],
        gc=[r["gc"] for r in rows],
        spread=rows[-1]["spread"],
    )


def get_etf_flows(index: int) -> float:
    return 1.2 if index < 44 else -1.5
