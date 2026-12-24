"""Reject outages before analysis, and verify complete or truncated audit records."""

import unittest
import tempfile
from pathlib import Path
from src.observability.audit import Audit, verify
from src.pipeline import run
from src.data import config


class Pipeline(unittest.TestCase):
    def test_trace(self):
        with tempfile.TemporaryDirectory() as d:
            with Audit(d) as log:
                out = run(config(), log, lambda m: {"oz": m.size})
            self.assertEqual(len(out["gates"]), 6)
            self.assertEqual(verify(log.path), log.head)
            p = Path(d) / "changed"
            for change in (
                log.path.read_text().replace("memo", "altered"),
                log.path.read_text().splitlines()[0],
            ):
                p.write_text(change)
                with self.assertRaises(ValueError):
                    verify(p)

    def test_down(self):
        out = run(config(), lambda *a: None, self.fail, provider=lambda *a: {})
        self.assertIsNone(out["order"])
        self.assertEqual(len(out["gates"]), 1)
