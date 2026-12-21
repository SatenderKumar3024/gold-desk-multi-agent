import asyncio
import unittest
from datetime import datetime

from src.agents.portfolio_manager import analyze, evaluate, propose, quarter_kelly
from src.data.replay import config
from src.mcp_client.client import fetch
from src.observability.audit import Audit
from src.schemas.models import Account, Memo


class PortfolioTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cfg = config("settings")
        audit = Audit()
        try:
            clock = datetime.fromisoformat(cfg["asof"])
            cls.s = asyncio.run(fetch(39, clock, cfg["max_age_seconds"], audit))
            cls.r = analyze(cls.s)
        finally:
            audit.close()

    def test_replay(self):
        m = evaluate(self.s, Account())
        self.assertEqual(m, Memo.model_validate_json(m.model_dump_json()))
        self.assertEqual((m.side, m.size, m.agreement), ("BUY", 37, 1))
        self.assertAlmostEqual(m.ev, 2.235714285714)
        self.assertAlmostEqual(m.var95, 97.52142857143)
        self.assertAlmostEqual(m.rr, 2)
        self.assertAlmostEqual(m.stop_atr, 1)

    def test_short(self):
        s = self.s
        bars = tuple(
            b.model_copy(update={"close": 2600 - i, "open": 2601 - i,
                                 "high": 2602 - i, "low": 2599 - i})
            for i, b in enumerate(s.prices.spot)
        )
        prices = s.prices.model_copy(update={"spot": bars})
        m = evaluate(s.model_copy(update={"prices": prices}), Account())
        self.assertEqual((m.side, m.agreement), ("SELL", 0.75))
        self.assertAlmostEqual(m.win, 21 / 23)
        self.assertAlmostEqual(m.ev, (21 * 6 - 3) / 23 - 0.2)
        self.assertAlmostEqual(m.var95, m.size * 0.2)
        self.assertGreater(m.stop, m.entry)
        self.assertLess(m.target, m.entry)

    def test_vetoes(self):
        s = self.s
        wide = s.prices.model_copy(update={"spread": 1.01})
        event = s.calendar.events[0].model_copy(update={"time": s.asof})
        calendar = s.calendar.model_copy(update={"events": (event,)})
        for change in ({"calendar": calendar}, {"prices": wide}):
            m = evaluate(s.model_copy(update=change), Account())
            self.assertEqual((m.side, m.size, m.var95), ("HOLD", 0, 0))

    def test_budgets(self):
        for a in (Account(drawdown=0.1), Account(daily_loss=2000),
                  Account(exposure=100000), Account(equity=100)):
            m = evaluate(self.s, a)
            self.assertEqual((m.side, m.size), ("HOLD", 0))
        self.assertEqual(evaluate(self.s, Account(daily_loss=1994)).size, 2)
        self.assertEqual(evaluate(self.s, Account(exposure=97000)).size, 1)

    def test_split_vote_and_cost(self):
        r = self.r
        split = r.model_copy(update={
            "news": r.news.model_copy(update={"bias": "SELL"}),
            "quant": r.quant.model_copy(update={"bias": "SELL"}),
        })
        self.assertEqual(propose(split, Account(), 0.2).side, "HOLD")
        small = r.price.model_copy(update={"target": r.price.entry + 1})
        candidate = r.model_copy(update={"price": small})
        self.assertGreater(propose(candidate, Account(), 0).ev, 0)
        m = propose(candidate, Account(), 0.2)
        self.assertLess(m.ev, 0)
        self.assertEqual((m.side, m.size, m.kelly), ("HOLD", 0, 0))

    def test_kelly_and_invalid_inputs(self):
        self.assertAlmostEqual(quarter_kelly(((0.6, 1), (0.4, -1)), 1), 0.05)
        for spread in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                propose(self.r, Account(), spread)
        wrong = self.r.price.model_copy(update={"stop": self.r.price.target})
        with self.assertRaises(ValueError):
            propose(self.r.model_copy(update={"price": wrong}), Account(), 0)
