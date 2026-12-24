"""Keep documentation, exports and executable scenarios synchronized."""

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
import re


class Docs(unittest.TestCase):
    def test_assets(self):
        readme = Path("README.md").read_text()
        sources = list(Path("docs/architecture").glob("*.mmd"))
        self.assertEqual(len(sources), 6)
        for file in sources:
            self.assertIn(file.read_text(), readme)
            self.assertTrue(
                ET.parse(file.with_suffix(".svg")).getroot().tag.endswith("svg")
            )
        for asset in re.findall(r"\]\(([^)]+)\)", readme):
            if "://" not in asset:
                self.assertTrue(Path(asset).exists(), asset)

    def test_readme_quotes_the_study(self):
        readme = Path("README.md").read_text()
        rows = json.loads(Path("docs/research/results.json").read_text())["results"]
        old = {r["market"]: r for r in rows if not r["gate"]}
        new = {r["market"]: r for r in rows if r["gate"]}
        for market in ("null", "revert", "trend"):
            self.assertIn(f"+${old[market]['promised']:.2f}/oz", readme)
            self.assertIn(f"${abs(old[market]['earned']):.2f}/oz", readme)
            counts = f"{old[market]['trades']:,} → {new[market]['trades']:,}"
            self.assertIn(counts, readme)
