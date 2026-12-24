"""Aligned synthetic dollar, real yield and policy series."""

from .market_data import window


def get_macro_series(index: int) -> dict:
    rows = window(index)
    return dict(
        dxy=[r["dxy"] for r in rows],
        tips=[r["tips"] for r in rows],
        treasury=4.25,
        buying_tonnes=3.0,
    )
