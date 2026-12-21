"""Refuse unsafe inputs before they enter the desk."""

import unittest
from src.schemas.models import Bar, Account


class Models(unittest.TestCase):
    def test_bar(self):
        with self.assertRaises(ValueError):
            Bar(time="2026-01-01T00:00Z", open=1, close=2, high=1, low=1, volume=1)

    def test_equity(self):
        with self.assertRaises(ValueError):
            Account(equity=float("nan"))
