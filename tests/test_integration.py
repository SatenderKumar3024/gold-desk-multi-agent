"""Verify SDK parity, time integrity, account updates and end-to-end vetoes."""

import asyncio
from copy import deepcopy
import unittest
from unittest.mock import patch
from contextlib import redirect_stderr
from io import StringIO
from datetime import timedelta
from src.mcp_client import pull, mock
from src.data import config
from src.backtest import replay
from src.pipeline import run
from src.execution.paper import order
from src.gates.data import check
from src.schemas import Snapshot
from mcp_servers.market_data import tape
from test_agents import case


def silent(*args):
    pass


class Integration(unittest.TestCase):
    def test_transport(self):
        self.assertEqual(
            asyncio.run(pull(config(), silent, stdio=True)),
            asyncio.run(pull(config(), silent)),
        )

    def test_boundaries(self):
        s, c, _ = case()
        check(s, s.asof + timedelta(seconds=300), c)
        for offset in (-1, 301):
            with self.assertRaises(ValueError):
                check(s, s.asof + timedelta(seconds=offset), c)

    def test_nested_bad_feed(self):
        s, c, _ = case()
        for key in ("prices", "news", "macro", "calendar", "gld_tonnes"):
            d = s.model_dump()
            del d[key]
            with self.assertRaises(ValueError):
                Snapshot(**d)
        for field in ("gc", "spot"):
            d = s.model_dump()
            d["prices"][field][-1]["time"] += timedelta(seconds=1)
            with self.assertRaises(ValueError):
                check(Snapshot(**d), s.asof, c)

    def test_no_lookahead(self):
        first = run(config(), silent, order)
        rows = deepcopy(tape())
        rows[31]["spot"]["close"] += 800
        with patch("mcp_servers.market_data.tape", return_value=rows):
            self.assertEqual(first, run(config(), silent, order))

    def test_bad_tool(self):
        for tool in (
            "get_prices",
            "get_macro_series",
            "get_news",
            "get_etf_flows",
            "get_calendar",
        ):

            def broken(n, i):
                return mock(n, i) if n != tool else {}

            events = []
            with redirect_stderr(StringIO()):
                o = run(config(), lambda k, v: events.append(k), order, provider=broken)
            self.assertEqual(o["decision"], "HOLD")
            self.assertEqual(events[-2:], ["alert", "decision"])
            self.assertNotIn("paper_order", events)

    def test_veto(self):
        with redirect_stderr(StringIO()):
            o, _ = replay(config().model_copy(update={"index": 36}), silent)
        self.assertEqual(o["memo"].action, "BUY")
        self.assertEqual(o["decision"], "HOLD")
        self.assertEqual(o["gates"][-1]["gate"], 4)

    def test_approval(self):
        c = config().model_copy(update={"require_approval": True})
        with redirect_stderr(StringIO()):
            self.assertIsNone(run(c, silent, order)["order"])
        self.assertIsNotNone(run(c, silent, order, approve=lambda m: True)["order"])

    def test_version_one_settings_still_reproduce(self):
        events = []
        with redirect_stderr(StringIO()):
            _, stats = replay(
                config().model_copy(update=dict(horizon=1, first_touch=False)),
                lambda k, v: events.append((k, v)),
                49,
            )
        self.assertEqual(stats["trades"], 20)
        self.assertEqual(stats["net_usd"], 316.75)
        self.assertEqual(
            {v for k, v in events if k == "decision"}, {"HOLD", "BUY", "SELL"}
        )
        self.assertEqual(
            [k for k, v in events if k in ("paper_order", "settlement", "reflection")],
            ["paper_order", "settlement", "reflection"] * 20,
        )

    def test_report_contracts(self):
        _, _, r = case()
        for report in r.values():
            for field in (
                "role",
                "vote",
                "confidence",
                "rationale",
                "sources",
                "invalidation",
            ):
                d = report.model_dump()
                del d[field]
                with self.assertRaises(ValueError):
                    type(report)(**d)
