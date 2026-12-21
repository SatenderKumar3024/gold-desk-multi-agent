"""Exercise real MCP transport and freshness failures."""

import asyncio
import unittest
from datetime import datetime, timedelta
from src.observability.audit import Audit, verify
from src.mcp_client.client import fetch
from src.data.replay import config

clock = datetime.fromisoformat(config("settings")["asof"])


class FeedTest(unittest.TestCase):
    def test_transport(self):
        a = Audit()
        self.assertEqual(
            asyncio.run(fetch(39, clock, 300, a)),
            asyncio.run(fetch(39, clock, 300, a, True)),
        )
        a.close()
        self.assertEqual(verify(a.path), a.head)

    def test_clock(self):
        a = Audit()
        for d in [-1, 301]:
            with self.assertRaises(ValueError):
                asyncio.run(fetch(39, clock + timedelta(seconds=d), 300, a))
        a.close()
