"""The study must be repeatable, blind to the future, and match its published file."""

import json
import unittest
from pathlib import Path
from src.data import config
from src.research import FIRST_SEED, TAPES, summary, trades
from src.research.markets import KINDS, provider, tape


class Research(unittest.TestCase):
    def test_tapes(self):
        for kind in KINDS:
            self.assertEqual(tape(kind, 3), tape(kind, 3))
            self.assertNotEqual(tape(kind, 3), tape(kind, 4))
        with self.assertRaises(ValueError):
            tape("lucky", 1)

    def test_provider_hides_the_future(self):
        rows = tape("null", 3)
        before = provider(rows)("get_prices", 40)
        rows[41]["spot"]["close"] += 500
        self.assertEqual(before, provider(rows)("get_prices", 40))

    def test_no_trend_has_no_built_in_drift(self):
        ends = [tape("null", s)[-1]["spot"]["close"] - 2640 for s in range(400)]
        self.assertLess(abs(sum(ends) / 400), 3 * 0.72 * 110**0.5 / 400**0.5)

    def test_published_file(self):
        d = json.loads(Path("docs/research/results.json").read_text())
        self.assertEqual((d["first_seed"], d["tapes_per_market"]), (FIRST_SEED, TAPES))
        self.assertEqual(d["drift_errors"], config().drift_errors)
        self.assertEqual(len(d["results"]), 2 * len(KINDS))

    def test_repeatable(self):
        once = [trades("trend", True, s) for s in (1, 2)]
        self.assertEqual(once, [trades("trend", True, s) for s in (1, 2)])
        self.assertGreater(summary("trend", True, once)["trades"], 0)
        self.assertEqual(summary("null", True, [[]])["trades"], 0)
