"""Reject invalid probability vectors and mutable or invalid price bars."""

import unittest
from src.schemas import Odds, Bar


class Contracts(unittest.TestCase):
    def test_odds(self):
        for p in (-1, 0.2, float("nan"), 2):
            with self.assertRaises(ValueError):
                Odds(up=p, down=0.4, flat=0.1)

    def test_bar(self):
        b = Bar(time="2026-01-01T00:00Z", open=2, high=3, low=1, close=2, volume=1)
        with self.assertRaises(ValueError):
            b.high = 4
        for change in (
            {"close": 4},
            {"volume": 0},
            {"time": "2026-01-01"},
            {"other": 0},
        ):
            with self.assertRaises(ValueError):
                Bar(**(b.model_dump() | change))
