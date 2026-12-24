"""Guard the offline runtime and packaging contract."""

import unittest
import tomllib
from pathlib import Path
import pydantic
import yaml


class Setup(unittest.TestCase):
    def test_runtime(self):
        self.assertEqual(
            tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"],
            "0.2.0",
        )
        self.assertEqual(pydantic.VERSION.split(".")[0], "2")
        self.assertTrue(yaml.safe_load("true"))
