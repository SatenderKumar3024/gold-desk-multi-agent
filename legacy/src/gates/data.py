"""G0 rejects stale, future, sparse or misaligned observations."""

from datetime import timedelta


def check(feed, clock, age):
    if not 0 < age or not 0 <= (clock - feed.asof).total_seconds() <= age:
        raise ValueError("stale or future feed")
    for field in ("spot", "gc", "series"):
        if hasattr(feed, field):
            rows = getattr(feed, field)
            if len(rows) != 21 or any(
                r.time != feed.asof - timedelta(hours=20 - i)
                for i, r in enumerate(rows)
            ):
                raise ValueError("missing or unsynchronized bars")
    if hasattr(feed, "stories") and any(
        not 0 <= (feed.asof - r.time).total_seconds() <= 3600 for r in feed.stories
    ):
        raise ValueError("news timestamp")
    if hasattr(feed, "events") and {e.name for e in feed.events} != {
        "CPI",
        "NFP",
        "FOMC",
        "PCE",
    }:
        raise ValueError("calendar incomplete")
