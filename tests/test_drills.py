"""Every attack must end where the design says, and settlement must reconcile."""

import unittest
from contextlib import redirect_stderr
from io import StringIO
from tempfile import TemporaryDirectory
from src.backtest import replay
from src.data import config
from src.drills import exercise
from src.execution.paper import touch
from src.observability.audit import Audit
from src.observability.reconcile import exit_price, reconcile
from src.schemas import Bar


class Drills(unittest.TestCase):
    def test_all(self):
        for r in exercise():
            with self.subTest(r["attack"]):
                self.assertTrue(r["as_designed"], r)

    def test_reconcile_every_mode(self):
        for update in ({}, dict(horizon=1, first_touch=False), dict(horizon=3)):
            with TemporaryDirectory() as d, redirect_stderr(StringIO()):
                with Audit(d) as log:
                    _, stats = replay(config().model_copy(update=update), log, 49)
                self.assertEqual(
                    reconcile(log.path, log.head),
                    dict(trades=stats["trades"], equity=stats["equity"]),
                )

    def test_two_exit_rules_agree(self):
        prices = (92, 95, 100, 105, 108)
        for side, stop, target in (("BUY", 95, 105), ("SELL", 105, 95)):
            o = dict(side=side, stop=stop, target=target, entry=100, oz=1)
            for start in prices:
                for low in prices:
                    for high in prices:
                        if not low <= start <= high or low == high:
                            continue
                        bar = Bar(
                            time="2026-01-01T00:00Z",
                            open=start,
                            low=low,
                            high=high,
                            close=start,
                            volume=1,
                        )
                        found = touch(o, bar)
                        self.assertEqual(
                            found[0] if found else None,
                            exit_price(o, bar.model_dump()),
                        )

    def test_one_position_at_a_time(self):
        events = []
        with redirect_stderr(StringIO()):
            replay(config(), lambda k, v: events.append(k), 49)
        pairs = [k for k in events if k in ("paper_order", "settlement")]
        self.assertEqual(pairs, ["paper_order", "settlement"] * (len(pairs) // 2))
