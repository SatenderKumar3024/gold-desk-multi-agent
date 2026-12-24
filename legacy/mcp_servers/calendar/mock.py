"""Publish a synthetic high-impact schedule known before the replay."""

from src.data.replay import tape


def get_calendar(index: int) -> dict[str, object]:
    return dict(
        asof=tape()[index]["spot"]["time"],
        events=[
            dict(time=f"2026-01-{day:02d}T13:30:00Z", name=n, high=True)
            for n, day in zip(["CPI", "NFP", "PCE", "FOMC"], [8, 9, 15, 28])
        ],
    )
