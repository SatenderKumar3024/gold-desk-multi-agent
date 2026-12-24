"""Illustrative schedule known at the start of replay, never actual release times."""


def get_calendar(index: int) -> list:
    return [
        dict(name=name, time=f"2026-01-{day:02}T13:30:00Z", high=True)
        for day, name in enumerate(("CPI", "NFP", "FOMC", "PCE"), 7)
    ]
