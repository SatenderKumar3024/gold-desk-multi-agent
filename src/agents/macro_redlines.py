"""Evaluate policy constraints independently of discretionary forecasts."""

from src.schemas import Lines, Red, Rule
from src.data import Config
from .price_action import atr


def rules(v: Lines, c: Config):
    m = v.macro

    def limit(name, x, cap):
        return Rule(
            name=name,
            status="BREACHED" if x >= cap else "WARNING" if x >= 0.8 * cap else "CLEAR",
            reason=f"{x:.6g} vs {cap:g}",
        )

    delta = min(
        (abs((e.time - v.asof).total_seconds()) / 60 for e in v.calendar if e.high),
        default=1e9,
    )
    return (
        Rule(
            name="calendar",
            status="BREACHED"
            if delta <= c.minutes
            else "WARNING"
            if delta <= 2 * c.minutes
            else "CLEAR",
            reason=f"nearest high impact {delta:g} minutes",
        ),
        limit("spread", v.spread, c.spread),
        limit("volatility", atr(v.spot) / v.spot[-1].close, c.volatility),
        limit("USD", abs(m.dxy[-1] / m.dxy[-2] - 1) * 100, c.usd_pct),
        limit("real yield", abs(m.tips[-1] - m.tips[-2]) * 100, c.real_bp),
        Rule(name="outage", status="CLEAR", reason="Gate 0 verified feed coverage"),
    )


def analyze(v: Lines, c: Config) -> Red:
    r = rules(v, c)
    return Red(
        role="macro_redlines",
        vote="HOLD",
        confidence=1,
        rationale=", ".join(x.name + " " + x.status for x in r),
        sources=(
            "calendar",
            "prices",
            "DXY",
            "TIPS",
        ),
        invalidation=("Refresh on every bar",),
        rules=r,
    )
