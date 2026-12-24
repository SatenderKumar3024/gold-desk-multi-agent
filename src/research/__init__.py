"""Does the desk's promised edge survive markets it has never seen?

Every tape runs through the real pipeline, gates and settlement. The two-standard-error
haircut was chosen on seeds 1000 to 1149. A pilot used seeds 5000 to 5099. The published
study uses seeds from 20000 upward, which nothing had seen before.
"""

from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stderr
from functools import partial
from io import StringIO
from random import Random
from statistics import mean
from src.backtest import replay
from src.data import config
from src.execution.paper import settle, touch
from src.research.markets import BARS, KINDS, provider, tape
from src.schemas import Bar

FIRST_SEED = 20000
TAPES = 400


def coin(rows, i, bracket, c, rng):
    """Same entry time, same distances, side chosen by a fair coin. USD per ounce."""
    entry, sign = rows[i]["spot"]["close"], rng.choice((-1, 1))
    loss = abs(bracket["entry"] - bracket["stop"])
    gain = abs(bracket["target"] - bracket["entry"])
    side = "BUY" if sign > 0 else "SELL"
    o = dict(side=side, oz=1, entry=entry)
    o |= dict(stop=entry - sign * loss, target=entry + sign * gain)
    cost = rows[i]["spread"] + 2 * c.slippage
    bars = [Bar(**r["spot"]) for r in rows[i + 1 : i + 1 + c.horizon]]
    last = next((b for b in bars if touch(o, b)), bars[-1])
    return settle(o, last, cost)["pnl"]


def trades(kind, gated, seed):
    """Run one tape and return one row per completed trade."""
    c = config().model_copy(update={"first_touch": gated, "index": 30})
    rows, found, held = tape(kind, seed), [], {}
    rng = Random(f"coin-{kind}-{seed}")

    def log(event, data):
        if event in ("memo", "first_touch", "paper_order"):
            held[event] = data
            if event == "paper_order":
                held["entry"] = {k: held.get(k) for k in ("memo", "first_touch")}
                held["entry"]["order"] = data
        elif event == "settlement":
            o = held["entry"]["order"]
            odds = held["entry"]["first_touch"] if gated else None
            found.append(
                dict(
                    promised=held["entry"]["memo"]["ev"],
                    expected=odds["ev"] if odds else None,
                    target=odds["target"] if odds else None,
                    earned=data["pnl"] / o["oz"],
                    reason=data["reason"],
                    coin=coin(rows, data["at"], o, c, rng),
                )
            )

    with redirect_stderr(StringIO()):
        steps = BARS - c.index - c.horizon
        replay(c, log, steps, rows=rows, provider=provider(rows))
    return found


def interval(groups, rng, draws=1000):
    """95% range for the mean, resampling whole tapes because trades share one."""
    groups = [g for g in groups if g]
    means = []
    for _ in range(draws):
        pick = [x for _ in groups for x in rng.choice(groups)]
        means.append(sum(pick) / len(pick))
    means.sort()
    return [round(means[int(q * draws)], 2) for q in (0.025, 0.975)]


def summary(kind, gated, groups):
    flat = [t for g in groups for t in g]
    if not flat:
        return dict(market=kind, gate=gated, trades=0)
    hit = [t["reason"] in ("target", "opening target") for t in flat]
    out = dict(
        market=kind,
        gate=gated,
        trades=len(flat),
        promised=round(mean(t["promised"] for t in flat), 2),
        earned=round(mean(t["earned"] for t in flat), 2),
        earned_range=interval([[t["earned"] for t in g] for g in groups], Random(1)),
        coin_flip=round(mean(t["coin"] for t in flat), 2),
        target_hit=round(mean(hit), 3),
    )
    if gated:
        out["expected"] = round(mean(t["expected"] for t in flat), 2)
        out["target_forecast"] = round(mean(t["target"] for t in flat), 3)
        out["brier"] = round(mean((t["target"] - h) ** 2 for t, h in zip(flat, hit)), 3)
    return out


def study(tapes=TAPES, kinds=KINDS):
    seeds, results = range(FIRST_SEED, FIRST_SEED + tapes), []
    with ProcessPoolExecutor() as pool:
        for kind in kinds:
            for gated in (False, True):
                job = partial(trades, kind, gated)
                groups = list(pool.map(job, seeds, chunksize=5))
                results.append(summary(kind, gated, groups))
    c = config()
    return dict(
        first_seed=FIRST_SEED,
        tapes_per_market=tapes,
        horizon_bars=c.horizon,
        drift_errors=c.drift_errors,
        cost_per_oz=0.3,
        results=results,
    )
