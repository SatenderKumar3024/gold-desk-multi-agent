"""Perturb every numeric memo field and reject inconsistent models."""

import unittest
from test_agents import case
from src.agents.manager import synthesize
from src.schemas import Account, Odds
from src.validation.math_checks import validate


class Math(unittest.TestCase):
    def test_recompute(self):
        s, c, r = case()
        a = Account()
        m = synthesize(r, c, a, {}, s.prices.spread)

        def check(x):
            return validate(x, s, a, c, lambda *args: None)

        self.assertTrue(check(m))
        for name in (
            "entry",
            "stop",
            "target",
            "size",
            "ev",
            "rr",
            "kelly",
            "var95",
            "stop_atr",
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                check(m.model_copy(update={name: getattr(m, name) + 1}))
        for patch in ({"odds": Odds(up=0.7, down=0.2, flat=0.1)}, {"action": "SELL"}):
            with self.assertRaises(ValueError):
                check(m.model_copy(update=patch))
