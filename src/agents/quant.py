"""Illustrative linear factor score and two-sided exact sign test of bar changes."""

from statistics import stdev, correlation, mean
from math import comb
from itertools import pairwise
from src.schemas import Factors, Quant
from .base_agent import direction


def analyze(v: Factors) -> Quant:
    p = [x.close for x in v.spot]
    m = v.macro
    r = [b / a - 1 for a, b in pairwise(p)]
    d = [b / a - 1 for a, b in pairwise(m.dxy)]
    vol = stdev(r)
    carry = (v.gc[-1].close / p[-1] - 1) / 288
    alpha = (
        mean(r[-8:])
        - 0.5 * mean(d[-8:])
        - 0.001 * (m.tips[-1] - m.tips[-9]) / 8
        - carry
    )
    k = min(sum(x > 0 for x in r), sum(x < 0 for x in r))
    n = sum(x != 0 for x in r)
    prob = min(1, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n)
    return Quant(
        role="quant",
        vote=direction(alpha, 0.1 * vol),
        confidence=0.55 + 0.3 * (1 - prob),
        rationale=f"Factor return {alpha:.6f}, sign p={prob:.3f}, basis drag {carry:.6f}",
        sources=(
            "GC",
            "XAUUSD",
            "DXY",
            "TIPS",
        ),
        invalidation=(
            "Factor sign flip",
            "Unstable basis",
        ),
        alpha=alpha,
        expected_return=alpha,
        volatility=vol,
        correlation=correlation(r, d) if vol and stdev(d) else 0,
        p_value=prob,
    )
