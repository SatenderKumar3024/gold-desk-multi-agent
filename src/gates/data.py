"""Gate 0 checks clocks, publication times, bar completeness and the futures cross-check."""

from datetime import timedelta
from statistics import median


def check(s, now, c):
    times = [b.time for b in s.prices.spot]
    if not 0 <= (now - s.asof).total_seconds() <= c.max_age:
        raise ValueError("stale or future snapshot")
    if (
        times != [s.asof - timedelta(minutes=5 * i) for i in reversed(range(31))]
        or times != [b.time for b in s.prices.gc]
        or len(s.macro.dxy) != 31
        or len(s.macro.tips) != 31
    ):
        raise ValueError("misaligned series")
    if any(not 0 <= (s.asof - n.time).total_seconds() <= c.max_age for n in s.news):
        raise ValueError("invalid publication time")
    if not {"CPI", "NFP", "FOMC", "PCE"} <= {e.name for e in s.calendar if e.high}:
        raise ValueError("calendar incomplete")
    basis = [g.close - p.close for g, p in zip(s.prices.gc, s.prices.spot)]
    if max(abs(x - median(basis)) for x in basis) > c.basis_jump:
        raise ValueError("spot and futures disagree")
    return "five healthy feeds, aligned UTC bars"
