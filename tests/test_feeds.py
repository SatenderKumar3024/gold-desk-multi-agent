"""Gate zero refuses outages and damaged feeds."""

import asyncio
import unittest
from src.mcp_client import pull, mock
from src.data import config


class Feeds(unittest.TestCase):
    def test_good(self):
        self.assertEqual(len(asyncio.run(pull(config(), print_silent)).prices.spot), 31)

    def test_bad(self):
        for patch in (
            dict(healthy=False),
            dict(data=None),
            dict(time="2020-01-01T00:00Z"),
            dict(tool="other"),
        ):
            with self.assertRaises(ValueError):
                asyncio.run(
                    pull(config(), print_silent, lambda n, i: mock(n, i) | patch)
                )


def print_silent(*args):
    return None
