"""A single dissent may change weighting but never bypass bracket alignment."""

import unittest
from test_agents import case
from src.agents.manager import synthesize
from src.schemas import Account


class Manager(unittest.TestCase):
    def test_manager(self):
        s, c, r = case()

        def draft(h):
            return synthesize(r, c, Account(), h, s.prices.spread)

        m = draft({})
        self.assertEqual(m.action, "BUY")
        self.assertTrue(all(k in m.rationale for k in r))
        r["price_action"] = r["price_action"].model_copy(update={"vote": "SELL"})
        self.assertEqual(draft({}).size, 0)
        self.assertLess(
            draft({"price_action": (10, 10)}).agreement, draft({}).agreement
        )
