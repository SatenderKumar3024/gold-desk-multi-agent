"""Exercise real simulated fills, blocks, reflection and stop-first policy."""

import unittest
from src.backtest import replay, settle
from src.data import config
from src.schemas import Bar


class Replay(unittest.TestCase):
    def test_walk(self):
        events = []
        out, one = replay(config(), lambda k, v: events.append(k))
        self.assertEqual(out["decision"], "BUY")
        self.assertIn("reflection", events)
        self.assertEqual(one["trades"], 1)
        _, stats = replay(config(), lambda *a: None, 49)
        self.assertGreater(stats["trades"], 1)
        self.assertIn("4", stats["blocked"])
        self.assertEqual(stats["equity"], 100000 + stats["net_usd"])

    def test_stop_first(self):
        b = Bar(time="2026-01-01T00:00Z", open=5, low=2, high=8, close=6, volume=5)
        for side in ("BUY", "SELL"):
            stop = 4 if side == "BUY" else 6
            self.assertEqual(
                settle(
                    dict(side=side, oz=1, entry=5, stop=stop, target=10 - stop), b, 0.3
                )["pnl"],
                -1.3,
            )
