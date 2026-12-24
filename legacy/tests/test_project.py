"""Check the published dependency contract."""

import unittest
import tomllib
from pathlib import Path


class Project(unittest.TestCase):
    def test_lock(self):
        for dep in tomllib.loads(Path("pyproject.toml").read_text())["project"][
            "dependencies"
        ]:
            self.assertIn(dep.lower(), Path("requirements.txt").read_text().lower())
