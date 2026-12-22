"""Prequential three-class Dirichlet model with clipped normal marginal bands."""

from itertools import pairwise
from math import sqrt
from src.schemas import View, Probability, Odds
from .base_agent import direction


def analyze(v: View) -> Probability:
    counts = [1, 1, 1]
    scores = []
    for a, b in pairwise(v.spot):
        y = 0 if b.close - a.close > 0.15 else 1 if b.close - a.close < -0.15 else 2
        scores.append(
            sum((x / sum(counts) - (i == y)) ** 2 for i, x in enumerate(counts))
        )
        counts[y] += 1
    n = sum(counts)
    u, d, f = [x / n for x in counts]

    def interval(p):
        w = 1.96 * sqrt(p * (1 - p) / (n + 1))
        return max(0, p - w), min(1, p + w)

    return Probability(
        role="probability",
        vote=direction(u - d, 0.08),
        confidence=max(u, d, f),
        rationale=f"Posterior counts {counts}, flat band ±0.15 USD",
        sources=("XAUUSD",),
        invalidation=(
            "Distribution change",
            "Band change",
        ),
        odds=Odds(up=u, down=d, flat=f),
        trend=abs(u - d),
        range_bound=1 - abs(u - d),
        intervals=(interval(u), interval(d), interval(f)),
        brier=sum(scores) / len(scores),
    )
