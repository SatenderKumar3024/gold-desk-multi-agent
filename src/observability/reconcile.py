"""Rebuild every paper fill and the final equity from a sealed log alone.

    python -m src.observability.reconcile runs/FILE.jsonl --receipt DIGEST

The replay's own totals are treated as claims. Orders and settlement bars are the
evidence. This module shares no settlement code with the paper broker on purpose.
"""

import argparse
import json
from math import isclose
from pathlib import Path
from src.observability.audit import verify


def exit_price(order, bar):
    long = order["side"] == "BUY"
    stop, target = order["stop"], order["target"]
    if bar["open"] <= stop if long else bar["open"] >= stop:
        return bar["open"]
    if bar["open"] >= target if long else bar["open"] <= target:
        return target
    if bar["low"] <= stop if long else bar["high"] >= stop:
        return stop
    if bar["high"] >= target if long else bar["low"] <= target:
        return target
    return None


def reconcile(path, receipt=None):
    verify(path, receipt)
    held, trades, equity, cost, slip = None, 0, None, 0.0, 0.0
    bars: list[dict] = []
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        kind, data = row["event"], row["data"]
        if kind == "start":
            equity = data["account"]["equity"] if equity is None else equity
            slip = data["config"]["slippage"]
            if not isclose(data["account"]["equity"], equity, abs_tol=0.005):
                raise ValueError("account does not follow from earlier fills")
        elif kind == "snapshot":
            cost = data["prices"]["spread"] + 2 * slip
        elif kind == "paper_order":
            if held:
                raise ValueError("second order while a bracket was open")
            held, bars = dict(data, cost=cost), []
        elif kind == "settlement_feed":
            bars.append(data)
        elif kind == "settlement":
            if not held or not bars:
                raise ValueError("settlement without an order or a price")
            if any(exit_price(held, b) is not None for b in bars[:-1]):
                raise ValueError("bracket stayed open after a touch")
            touched = exit_price(held, bars[-1])
            price = bars[-1]["close"] if touched is None else touched
            sign = 1 if held["side"] == "BUY" else -1
            pnl = (sign * (price - held["entry"]) - held["cost"]) * held["oz"]
            if not isclose(pnl, data["pnl"], abs_tol=0.005 + 1e-9):
                raise ValueError("fill does not follow from recorded prices")
            equity, held, trades = round(equity + data["pnl"], 2), None, trades + 1
        elif kind == "performance":
            if equity is None or data["trades"] != trades or data["equity"] != equity:
                raise ValueError("reported totals do not match the fills")
    return dict(trades=trades, equity=equity)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("log")
    parser.add_argument("--receipt")
    args = parser.parse_args()
    print("RECONCILED", reconcile(args.log, args.receipt))
