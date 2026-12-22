"""Keep documentation, exports and executable scenarios synchronized."""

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
