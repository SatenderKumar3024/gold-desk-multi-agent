"""The first-touch estimate must match known mathematics and stay cautious."""

import unittest
from random import Random
from test_agents import case
from src.agents.manager import synthesize
from src.schemas import Account
from src.validation.first_touch import estimate, simulate


class FirstTouch(unittest.TestCase):
    def memo(self):
        s, c, r = case()
        return synthesize(r, c, Account(), {}, s.prices.spread), s, c

    def test_fair_walk(self):
        # With no drift the chance of reaching the target first is L / (L + G).
        steps = [(1.0, 0.0, 1.0), (-1.0, -1.0, 0.0)]
        for loss, gain in ((3, 3), (3, 6), (2, 6)):
            hit, stop, left = simulate(steps, loss, gain, 2000, 6000, Random(7))
            self.assertAlmostEqual(hit, loss / (loss + gain), delta=0.025)
            self.assertAlmostEqual(hit + stop, 1, delta=0.001)
            self.assertAlmostEqual(left, 0, delta=0.01)

    def test_tie_goes_to_stop(self):
        self.assertEqual(simulate([(0, -9, 9)], 2, 2, 5, 50, Random(1))[:2], (0, 1))

    def test_deterministic_and_complete(self):
        m, s, c = self.memo()
        t = estimate(m, s, c)
        self.assertEqual(t, estimate(m, s, c))
        self.assertAlmostEqual(t.target + t.stop + t.timeout, 1)
        self.assertLess(t.drift, t.observed_drift)

    def test_haircut_only_lowers_ev(self):
        m, s, c = self.memo()
        evs = [
            estimate(m, s, c.model_copy(update=dict(drift_errors=k))).ev
            for k in (0.0, 1.0, 2.0, 4.0, 50.0)
        ]
        self.assertEqual(evs, sorted(evs, reverse=True))
        # With the drift removed only luck and costs remain.
        self.assertLess(evs[-1], 0.1)
