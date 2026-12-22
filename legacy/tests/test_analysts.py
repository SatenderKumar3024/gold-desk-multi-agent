import asyncio
import unittest
from datetime import datetime, timedelta
from src.data.replay import config
from src.mcp_client.client import fetch
from src.observability.audit import Audit
from src.agents.analysts import (
    news_agent, red_agent, quant_agent, probability_agent, price_agent,
)


class AnalystTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        audit = Audit()
        try:
            cls.snapshot = asyncio.run(fetch(
                39, datetime.fromisoformat(config("settings")["asof"]), 300, audit))
        finally:
            audit.close()

    def test_reports(self):
        s = self.snapshot
        reports = (news_agent(s.news, s.calendar), red_agent(s.prices, s.calendar),
                   quant_agent(s.prices, s.macro), probability_agent(s.prices),
                   price_agent(s.prices))
        self.assertEqual(len({r.role for r in reports}), 5)
        for r in reports:
            self.assertEqual(type(r).model_validate_json(r.model_dump_json()), r)
        p = reports[3]
        self.assertAlmostEqual(p.up + p.down + p.flat, 1)
        self.assertGreater(reports[4].atr, 0)

    def test_spread_veto(self):
        s = self.snapshot
        prices = s.prices.model_copy(update={"spread": 2.0})
        self.assertEqual(red_agent(prices, s.calendar).rules[0].status, "BREACHED")

    def test_event_veto(self):
        s = self.snapshot
        event = s.calendar.events[0].model_copy(update={"time": s.asof, "high": True})
        calendar = s.calendar.model_copy(update={"events": (event,)})
        self.assertEqual(news_agent(s.news, calendar).risk, "HIGH")
        self.assertEqual(red_agent(s.prices, calendar).rules[1].status, "BREACHED")

    def test_deterministic(self):
        s = self.snapshot
        self.assertEqual(quant_agent(s.prices, s.macro), quant_agent(s.prices, s.macro))
        self.assertEqual(probability_agent(s.prices), probability_agent(s.prices))
