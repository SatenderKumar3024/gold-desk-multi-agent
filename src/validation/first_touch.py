"""Estimate which bracket line is touched first by resampling the closed bars.

The scenario EV in the memo treats "the next bar usually rises" as "the target is
hit". This check does not. It replays shuffled five-minute bars from the decision
window until the stop, the target or the time limit is reached. The window's own
drift is only believed after subtracting a number of standard errors, because the
desk trades exactly when recent drift looks large.
"""

from itertools import pairwise
from random import Random
from statistics import mean, stdev
from src.schemas import Touch


def simulate(steps, loss, gain, horizon, paths, rng):
    """Steps are (close, adverse, favorable) moves signed toward the trade."""
    hits = stops = 0
    drifted = 0.0
    for _ in range(paths):
        at = 0.0
        for _ in range(horizon):
            close, adverse, favorable = rng.choice(steps)
            if at + adverse <= -loss:
                stops += 1
                break
            if at + favorable >= gain:
                hits += 1
                break
            at += close
        else:
            drifted += at
    return hits / paths, stops / paths, drifted / paths


def estimate(m, s, c) -> Touch:
    sign = 1 if m.action == "BUY" else -1
    steps = []
    for a, b in pairwise(s.prices.spot):
        ends = sign * (b.low - a.close), sign * (b.high - a.close)
        steps.append((sign * (b.close - a.close), min(ends), max(ends)))
    moves = [x[0] for x in steps]
    seen = mean(moves)
    kept = max(0.0, seen - c.drift_errors * stdev(moves) / len(moves) ** 0.5)
    shift = kept - seen
    steps = [(x + shift, y + shift, z + shift) for x, y, z in steps]
    loss, gain = abs(m.entry - m.stop), abs(m.target - m.entry)
    target, stop, drifted = simulate(
        steps, loss, gain, c.horizon, c.paths, Random(c.index)
    )
    cost = s.prices.spread + 2 * c.slippage
    return Touch(
        target=target,
        stop=stop,
        timeout=1 - target - stop,
        ev=target * gain - stop * loss + drifted - cost,
        drift=kept,
        observed_drift=seen,
    )
