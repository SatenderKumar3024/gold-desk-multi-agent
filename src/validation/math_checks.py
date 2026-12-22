"""Independent recomputation from the source tape and signed order geometry."""

from statistics import stdev, NormalDist
from math import isclose, floor
from itertools import pairwise
from src.schemas import Memo, Numbers, Odds


def recompute(m: Memo, s, a, c) -> Numbers:
    bars = s.prices.spot
    if m.action == "HOLD" or m.entry != bars[-1].close:
        raise ValueError("no executable quote")
    sign = 1 if m.action == "BUY" else -1
    loss = sign * (m.entry - m.stop)
    gain = sign * (m.target - m.entry)
    ranges = [
        max(y.high - y.low, abs(y.high - x.close), abs(y.low - x.close))
        for x, y in pairwise(bars[-15:])
    ]
    atr = sum(ranges) / 14
    if (
        loss <= 0
        or gain <= 0
        or not isclose(loss, 1.5 * atr)
        or not isclose(gain, 3 * atr)
    ):
        raise ValueError("bracket mismatch")
    moves = [y.close - x.close for x, y in pairwise(bars)]
    up = (1 + sum(d > 0.15 for d in moves)) / (len(moves) + 3)
    down = (1 + sum(d < -0.15 for d in moves)) / (len(moves) + 3)
    if m.odds != Odds(
        up=up,
        down=down,
        flat=(1 + sum(abs(d) <= 0.15 for d in moves)) / (len(moves) + 3),
    ):
        raise ValueError("posterior mismatch")
    pw, pl = (up, down) if sign > 0 else (down, up)
    if pw <= pl:
        raise ValueError("direction contradicts odds")
    fee = s.prices.spread + 2 * c.slippage
    net = gain - fee
    if net <= 0:
        raise ValueError("cost exceeds target")
    ev = pw * gain - pl * loss - fee
    # Clear positive denominators in the three-state log-growth derivative.
    # The smaller root is the optimum in [0, 1) when initial growth is positive.
    b, d = net / (loss + fee), fee / (loss + fee)
    pf = m.odds.flat
    linear = -pw * b * (1 + d) - pl * (b - d) - pf * d * (b - 1)
    constant = ev / (loss + fee)
    k = 0.0
    if constant > 0:
        discriminant = linear**2 - 4 * b * d * constant
        k = min(c.kelly_cap, 2 * constant / (-linear + discriminant**0.5))
    qty = min(c.max_oz, floor(min(k, c.risk) * a.equity / (loss + fee)))
    sigma = stdev([(y.close / x.close) - 1 for x, y in pairwise(bars)])
    return Numbers(
        ev=ev,
        rr=net / (loss + fee),
        size=qty,
        kelly=k,
        var95=NormalDist().inv_cdf(0.95) * m.entry * qty * sigma,
        stop_atr=loss / atr,
    )


def validate(m, s, a, c, log):
    calculated = recompute(m, s, a, c)
    log("recomputed", calculated.model_dump())
    for name, value in calculated.model_dump().items():
        if not isclose(value, getattr(m, name), abs_tol=1e-8, rel_tol=1e-8):
            raise ValueError(name + " mismatch")
    if (
        calculated.size < 1
        or calculated.ev <= 0
        or calculated.rr < c.rr
        or not c.min_atr <= calculated.stop_atr <= c.max_atr
    ):
        raise ValueError("insufficient payoff, size or ATR")
    return "independent recomputation matched"
