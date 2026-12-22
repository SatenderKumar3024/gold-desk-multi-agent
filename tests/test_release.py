"""Regression coverage for sizing, strict feed parsing and the replay clock."""

import unittest
import asyncio
from copy import deepcopy
from unittest.mock import patch
from src.agents.manager import capped_kelly, synthesize
from src.schemas import Account
from src.validation.math_checks import recompute
from src.data import config
from src.mcp_client import pull, mock
from src.backtest import replay
from mcp_servers.market_data import tape
from test_agents import case


class Release(unittest.TestCase):
    def test_three_payoffs(self):
        self.assertAlmostEqual(capped_kelly(0.6, 0.4, 0, 1, 0, 1), 0.2)
        self.assertEqual(capped_kelly(0.2, 0.7, 0.1, 1, 0.2, 0.1), 0)
        self.assertEqual(capped_kelly(0.6, 0.4, 0, 1, 0, 0.01), 0.01)
        s, c, r = case()
        c = c.model_copy(update={"kelly_cap": 1.0})
        m = synthesize(r, c, Account(), {}, s.prices.spread)
        self.assertTrue(0.01 < m.kelly < 1)
        self.assertAlmostEqual(recompute(m, s, Account(), c).kelly, m.kelly)

    def test_feed_coercion(self):
        for invalid in ("0", True, None):

            def provider(n, i):
                response = mock(n, i)
                if n == "get_etf_flows":
                    response["data"] = invalid
                return response

            with self.assertRaises(ValueError):
                asyncio.run(pull(config(), lambda *a: None, provider))

    def test_bad_settlement(self):
        rows = deepcopy(tape())
        rows[31]["spot"]["time"] = rows[30]["spot"]["time"]
        with (
            patch("src.backtest.tape", return_value=rows),
            self.assertRaisesRegex(ValueError, "settlement"),
        ):
            replay(config(), lambda *a: None)

    def test_regime(self):
        p = case()[2]["probability"]
        for patch_data in (dict(trend=1), dict(intervals=((0, 0),) * 3)):
            with self.assertRaises(ValueError):
                type(p)(**(p.model_dump() | patch_data))
