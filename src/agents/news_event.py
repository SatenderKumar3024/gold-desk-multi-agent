"""Aggregate pre-scored headlines and physical demand without executing feed text."""

from statistics import mean
from datetime import timedelta
from src.schemas import NewsView, News
from .base_agent import direction


def analyze(v: NewsView, minutes: float) -> News:
    score = max(
        -1,
        min(
            1,
            mean(n.sentiment for n in v.news)
            + 0.01 * v.buying_tonnes
            + 0.03 * v.gld_tonnes,
        ),
    )
    dt = timedelta(minutes=minutes)
    windows = tuple((e.time - dt, e.time + dt) for e in v.calendar if e.high)
    return News(
        role="news_event",
        vote=direction(score, 0.1),
        confidence=0.55 + 0.35 * abs(score),
        rationale=f"Wire and demand score {score:.3f} across {len(v.news)} stories",
        sources=(
            "news",
            "calendar",
            "GLD",
            "official buying",
        ),
        invalidation=(
            "Revised wire",
            "Event time changed",
        ),
        sentiment=score,
        events=v.calendar,
        risk="HIGH" if any(a <= v.asof <= b for a, b in windows) else "NORMAL",
        windows=windows,
    )
