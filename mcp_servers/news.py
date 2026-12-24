"""Fictional, pre-scored wire stories for the current bar."""

from .market_data import window


def get_news(index: int) -> list:
    t = window(index)[-1]["spot"]["time"]
    return [
        dict(
            time=t,
            headline="Safe-haven demand on policy tensions"
            if index < 44
            else "Diplomacy cools safe-haven demand",
            sentiment=0.6 if index < 44 else -0.7,
        )
    ]
