"""Publish aligned USD and yield history plus simulated official purchases."""

from src.data.replay import tape


def get_macro_series(index: int) -> dict[str, object]:
    series = [r["macro"] for r in tape()[index - 20 : index + 1]]
    return dict(asof=series[-1]["time"], series=series, central_bank_tonnes=8)
