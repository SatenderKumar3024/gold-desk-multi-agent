"""Synthetic gold news with signed annotations."""

from src.data.replay import tape


def get_news(index: int) -> dict[str, object]:
    t = tape()[index]["spot"]["time"]
    return dict(
        asof=t,
        stories=[
            dict(time=t, headline=h, tone=s)
            for h, s in [
                ("Policy easing expectations rise", 0.5),
                ("Geopolitical tension lifts safe-haven demand", 0.7),
            ]
        ],
    )
