"""Serve matched spot and futures bars and simulated GLD net flows."""

from src.data.replay import tape


def get_prices(index: int) -> dict[str, object]:
    rows = tape()[index - 20 : index + 1]
    return dict(
        asof=rows[-1]["spot"]["time"],
        spot=[r["spot"] for r in rows],
        gc=[r["gc"] for r in rows],
        spread=0.2,
    )


def get_etf_flows(index: int) -> dict[str, object]:
    return dict(asof=tape()[index]["spot"]["time"], gld_tonnes=1.4)
