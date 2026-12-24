"""Specialists must agree on the fixture timestamp and remain deterministic."""

import unittest
import asyncio
from src.agents import team
from src.mcp_client import pull
from src.data import config


def case():
    c = config()
    s = asyncio.run(pull(c, lambda *a: None))
    return s, c, team(s, c)


class Agents(unittest.TestCase):
    def test_team(self):
        s, c, r = case()
        self.assertEqual(len(r), 5)
        self.assertEqual(r, team(s, c))
        self.assertEqual(r["news_event"].events, s.calendar)
        self.assertLess(r["quant"].correlation, 0)
