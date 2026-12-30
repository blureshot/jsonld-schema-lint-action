import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def run_file(self, data, expected, ext="html", options=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("sample input." + ext)
            path.write_text(data, encoding="utf8")
            out = Path(tmp) / "outputs"
            result = subprocess.run(
                [sys.executable, str(ROOT / "check.py"), *options, str(path)],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, "GITHUB_OUTPUT": str(out)},
            )
            self.assertEqual(
                result.returncode, int(bool(expected)), result.stdout + result.stderr
            )
            self.assertEqual(out.read_text().strip(), f"errors={expected}")

    def test_valid(self):
        self.run_file((ROOT / "tests/sample.html").read_text(), 0)

    def test_empty(self):
        self.run_file("", 1)

    def test_graph(self):
        self.run_file(
            '{"@context":"https://schema.org","@graph":[{"@type":"Product","name":"Hat"}]}',
            1,
            "json",
        )

    def test_article(self):
        self.run_file('{"@context":"https://schema.org","@type":"Article"}', 3, "json")

    def test_malformed(self):
        self.run_file("{", 1, "json")

    def test_absent(self):
        self.run_file("<html></html>", 1)

    def test_array(self):
        self.run_file(
            '[{"@context":"https://schema.org","@type":"Person","name":"Alex"}]',
            0,
            "json",
        )
